# -*- coding: utf-8 -*-
"""6V 相机 -> ego 地面 BEV（逆投影 / 单应采样），纯 numpy 实现。

设计要点
--------
1. **只用 numpy，不依赖 CARLA**：输入是已经解码好的图像字典（RGB 或 BGRA），
   标定来自 fixed-rig-v1 JSON 或 Reset 下发的 specs；不启动仿真、不加载权重。
2. **坐标约定与 IVFC 对齐**：安装坐标已是 Actor 局部系，X 前 / Y 右 / Z 上，
   本模块**不翻转 Y、不叠加后轴偏移**。相机局部系为 +X 光轴、+Y 图像右、
   +Z 图像上（front 相机的 ``T_actor_from_sensor_carla`` 近似单位阵），
   因此针孔逆投影为 ``u = cx + fx·Yc/Xc``、``v = cy - fy·Zc/Xc``。
   外参通过 ``ivfc_agent.geometry.sensor_to_ego`` 复用（CARLA 角度约定：
   ``R = Rz(yaw)·Ry(-pitch)·Rx(-roll)``），不在此重写旋转数学。
3. **地面单应**：只对 ``z=ground_z``（默认 0，即 ego 地面）平面做逆投影；
   把 BEV 网格中心反投到每路相机图像，取图像**下半区**的采样值。
   这是 Lift-Splat 的地面平面特例（homography），不是完整 3D 深度分布。
4. **6 路融合**：各路都先变换到 ego 同一网格再融合；重叠区域 occupancy /
   valid 取 max、depth 取 min（最近观测胜出），也可用 ``fusion_mode='mean'``。

输出 3 通道（float32，``(C, H, W)``，H=y、W=x，与 LiDAR/radar BEV 一致）：

=====  ============================================================
ch 0   camera occupancy：采样灰度（0..1）作为地面纹理/车道线的占据代理
ch 1   camera depth：相机到该地面点的距离 / ``max_depth``（截断 0..1）
ch 2   camera valid：至少一路相机在图像下半区投影命中的掩膜（0/1）
=====  ============================================================

``ch 0`` 不是物理占据概率（没有深度网络），只是可被 SFT 学习的影像证据。
"""
from __future__ import annotations

import importlib.util
import os
import warnings
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np

# 与 ivfc_fusion.CAMERA_CHANNELS 保持一致的顺序（逻辑名 -> SDK ID 由 rig 解析）。
CAMERA_NAMES: tuple[str, ...] = (
    'front', 'front_right', 'rear_right', 'rear', 'rear_left', 'front_left',
)
CAMERA_BEV_CHANNELS = 3
CAMERA_BEV_CHANNEL_NAMES: tuple[str, ...] = (
    'camera_occupancy', 'camera_depth', 'camera_valid',
)

_FUSION_MODULE = None


def _fusion():
    """拿到同目录的 ivfc_fusion；兼容按文件路径加载的无 torch 测试方式。"""
    global _FUSION_MODULE
    if _FUSION_MODULE is not None:
        return _FUSION_MODULE
    try:
        from . import ivfc_fusion as module  # type: ignore
    except Exception:
        path = Path(__file__).resolve().with_name('ivfc_fusion.py')
        spec = importlib.util.spec_from_file_location('ivfc_fusion', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    _FUSION_MODULE = module
    return module


# ---------------------------------------------------------------------------
# 标定加载（rig JSON / Reset specs）
# ---------------------------------------------------------------------------
def load_fixed_rig_specs(path: str | os.PathLike | None = None,
                         *, rig: Any | None = None) -> dict[str, dict]:
    """返回 ``{逻辑相机名: 相机 spec}``，供 :func:`camera_images_to_bev` 直接使用。

    ``path`` 可以是 fixed-rig-v1 JSON 路径；``rig`` 可以是
    ``FixedRigCalibration``、rig JSON 字典、或已经是 ``{相机名: spec}`` 的
    Reset specs。两者都不给时按 ``IVFC_RIG_JSON`` / 工作区默认布局定位。

    spec 内含 ``intrinsic``（3×3）、``width/height`` 与 ``x/y/z/roll/pitch/yaw``，
    与 ``ivfc_fusion.FixedRigCalibration.camera_specs`` 完全同源。
    """
    fusion = _fusion()
    source = rig if rig is not None else path
    if hasattr(source, 'camera_specs'):
        return dict(source.camera_specs)
    if source is None:
        calib = fusion.FixedRigCalibration.load()
        return dict(calib.camera_specs)
    if isinstance(source, (str, os.PathLike)):
        calib = fusion.FixedRigCalibration.load(source)
        return dict(calib.camera_specs)
    if isinstance(source, Mapping):
        if 'sensors' in source:
            calib = fusion.FixedRigCalibration(source)
            return dict(calib.camera_specs)
        # Reset specs：已经是逻辑名 -> spec 的字典。
        return {name: dict(source[name]) for name in CAMERA_NAMES
                if name in source and isinstance(source[name], Mapping)}
    raise TypeError('无法从 %s 解析相机标定' % type(source).__name__)


def _intrinsic_matrix(spec: Mapping[str, Any], image: np.ndarray) -> np.ndarray:
    """从 spec / Reset 字段构造 3×3 内参 K（float64）。

    支持 ``intrinsic``/``K`` 的 3×3、长度 9 扁平、或 ``fx/fy/cx/cy`` 字典。
    缺失内参时按 ``fx≈width``、``cx=width/2``、``cy=height/2`` 兜底
    （与 fixed-rig front/rear 的 FOV 近似一致），并发出警告。
    """
    raw = spec.get('intrinsic', spec.get('K'))
    matrix = None
    if isinstance(raw, Mapping):
        fx = float(raw.get('fx', raw.get('focal_x', 0.0)))
        fy = float(raw.get('fy', raw.get('focal_y', fx)))
        height = float(spec.get('height') or image.shape[0])
        width = float(spec.get('width') or image.shape[1])
        cx = float(raw.get('cx', raw.get('principal_x', width / 2.0)))
        cy = float(raw.get('cy', raw.get('principal_y', height / 2.0)))
        if fx > 0 and fy > 0:
            matrix = np.array([[fx, 0.0, cx], [0.0, fy, cy], [0.0, 0.0, 1.0]])
    elif raw is not None:
        arr = np.asarray(raw, dtype=np.float64)
        if arr.shape == (3, 3):
            matrix = arr.copy()
        elif arr.size == 9:
            matrix = arr.reshape(3, 3).copy()
    if matrix is None:
        fx = float(spec.get('fx', 0.0))
        fy = float(spec.get('fy', fx))
        cx = float(spec.get('cx', 0.0))
        cy = float(spec.get('cy', 0.0))
        if fx > 0 and fy > 0:
            matrix = np.array([[fx, 0.0, cx], [0.0, fy, cy], [0.0, 0.0, 1.0]])
    if matrix is None:
        height = int(spec.get('height') or image.shape[0])
        width = int(spec.get('width') or image.shape[1])
        warnings.warn('相机 %s 缺少内参，使用 fx=width 的近似 K' %
                      spec.get('rig_sensor_id', spec.get('id', 'unknown')),
                      RuntimeWarning, stacklevel=2)
        matrix = np.array([[float(width), 0.0, width / 2.0],
                           [0.0, float(width), height / 2.0],
                           [0.0, 0.0, 1.0]], dtype=np.float64)
    return matrix


def _image_size(spec: Mapping[str, Any], image: np.ndarray) -> tuple[int, int]:
    height = int(spec.get('height') or image.shape[0])
    width = int(spec.get('width') or image.shape[1])
    return height, width


def _gray_image(image: np.ndarray) -> np.ndarray:
    """BGRA/RGB -> 归一化灰度 float32（0..1），只取图像内容，不改尺寸。"""
    arr = np.asarray(image)
    if arr.ndim == 2:
        gray = arr.astype(np.float32)
    elif arr.ndim == 3:
        if arr.shape[-1] == 4:
            rgb = arr[..., [2, 1, 0]]  # SDK 发 BGRA
        elif arr.shape[-1] >= 3:
            rgb = arr[..., :3]
        else:
            rgb = np.repeat(arr, 3, axis=-1)
        gray = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])
    else:
        raise ValueError('camera image 必须是 (H,W)、RGB (H,W,3) 或 BGRA (H,W,4)')
    if np.issubdtype(arr.dtype, np.integer):
        info = np.iinfo(arr.dtype)
        gray = gray / float(max(1, info.max))
    return np.clip(np.ascontiguousarray(gray, dtype=np.float32), 0.0, 1.0)


def _camera_to_ego(spec: Mapping[str, Any]) -> tuple[np.ndarray, np.ndarray]:
    """返回 ``(R, t)`` 使 ``p_ego = R @ p_cam + t``。

    优先复用 ``ivfc_agent.geometry.sensor_to_ego``（由 ivfc_fusion 定位 SDK），
    用基向量求出旋转和平移；SDK 不可用时退回 rig JSON 自带的
    ``T_actor_from_sensor_carla``（同一外参的 4×4 形式），不复制旋转数学。
    """
    try:
        sdk = _fusion().get_sdk_modules()
        basis = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0],
                          [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]], dtype=np.float64)
        out = sdk.geometry.sensor_to_ego(basis, dict(spec))
        translation = out[0]
        rotation = np.column_stack((out[1] - translation,
                                    out[2] - translation,
                                    out[3] - translation))
        return rotation, translation
    except ImportError:
        matrix = spec.get('T_actor_from_sensor_carla')
        if matrix is None:
            raise
        matrix = np.asarray(matrix, dtype=np.float64).reshape(4, 4)
        return matrix[:3, :3].copy(), matrix[:3, 3].copy()


def _bilinear_sample(image: np.ndarray, u: np.ndarray, v: np.ndarray
                     ) -> tuple[np.ndarray, np.ndarray]:
    """双线性采样，返回 ``(sampled, inside_mask)``；越界处置零。"""
    height, width = image.shape
    u0 = np.floor(u).astype(np.int64)
    v0 = np.floor(v).astype(np.int64)
    du = (u - u0).astype(np.float32)
    dv = (v - v0).astype(np.float32)
    inside = (u0 >= 0) & (v0 >= 0) & (u0 < width - 1) & (v0 < height - 1)
    sampled = np.zeros(u.shape, dtype=np.float32)
    mask = np.zeros(u.shape, dtype=np.float32)
    idx = np.flatnonzero(inside)
    if idx.size == 0:
        return sampled, mask
    iu, iv = u0[idx], v0[idx]
    fu, fv = du[idx], dv[idx]
    values = (image[iv, iu] * (1.0 - fu) * (1.0 - fv)
              + image[iv, iu + 1] * fu * (1.0 - fv)
              + image[iv + 1, iu] * (1.0 - fu) * fv
              + image[iv + 1, iu + 1] * fu * fv)
    sampled[idx] = values
    mask[idx] = 1.0
    return sampled, mask


def _resolve_cameras(cameras: Any, images: Mapping[str, np.ndarray],
                     specs: Mapping[str, Any]) -> list[str]:
    if cameras in (None, 'all'):
        selected = [name for name in CAMERA_NAMES
                    if name in images and name in specs]
    elif isinstance(cameras, str):
        selected = [cameras]
    elif isinstance(cameras, Sequence):
        selected = list(cameras)
    else:
        raise TypeError('cameras 必须是 "all"/"front" 或相机名序列')
    available = [name for name in selected if name in images and name in specs]
    missing = [name for name in selected if name not in available]
    if missing:
        warnings.warn('相机 BEV 跳过缺失相机: %s' % missing, RuntimeWarning, stacklevel=2)
    if not available:
        raise ValueError('没有可用相机（请求 %s；图像 %s；标定 %s）' %
                         (selected, sorted(images), sorted(specs)))
    return available


def camera_images_to_bev(images: Mapping[str, np.ndarray],
                        specs: Mapping[str, Mapping[str, Any]],
                        grid: tuple[int, int] = (256, 256),
                        ppm: float = 4.0,
                        extent: float = 32.0,
                        *,
                        cameras: Any = 'all',
                        ground_z: float = 0.0,
                        min_depth: float = 1.0,
                        max_depth: float = 40.0,
                        ground_row_fraction: float = 0.5,
                        fusion_mode: str = 'max') -> np.ndarray:
    """6V 图像下方地面区域逆投影到 ego BEV，返回 ``(3, H, W)`` float32。

    参数
    ----
    images: ``{相机名: (H,W,3|4) uint8/float}``；支持 RGB 与 SDK 的 BGRA。
    specs: ``{相机名: spec}``；可用 :func:`load_fixed_rig_specs` 生成。
    grid: ``(H, W)``；H 对应 y 轴、W 对应 x 轴（与 LiDAR BEV 一致）。
    ppm / extent: 每米像素数 / 半边长（米），网格中心为
        ``-extent + (i+0.5)/ppm``。
    cameras: ``'all'``（默认，6 路全用）或 ``'front'``（旧单目前向行为，
        也支持相机名列表）。
    ground_z: 地面平面高度（ego 系，米），默认 0。
    min_depth / max_depth: 光轴深度下限与 depth 通道归一化上限（米）。
    ground_row_fraction: 只取图像下方该比例的行（默认 0.5，即下半幅）。
    fusion_mode: ``'max'``（occ/valid 取 max、depth 取最近）或 ``'mean'``。

    返回通道见模块 docstring：``[camera_occupancy, camera_depth, camera_valid]``。
    """
    height, width = int(grid[0]), int(grid[1])
    if height < 1 or width < 1:
        raise ValueError('grid 必须为 (H>=1, W>=1)')
    ppm = float(ppm)
    extent = float(extent)
    if ppm <= 0 or extent <= 0:
        raise ValueError('ppm / extent 必须为正')
    max_depth = float(max_depth)
    if max_depth <= 0:
        raise ValueError('max_depth 必须为正')
    if fusion_mode not in ('max', 'mean'):
        raise ValueError("fusion_mode 只能是 'max' 或 'mean'")

    selected = _resolve_cameras(cameras, images, specs)
    xs = -extent + (np.arange(width, dtype=np.float64) + 0.5) / ppm
    ys = -extent + (np.arange(height, dtype=np.float64) + 0.5) / ppm
    gx, gy = np.meshgrid(xs, ys)  # (H, W)：行为 y、列为 x
    points_ego = np.stack((gx.ravel(), gy.ravel(),
                           np.full(gx.size, float(ground_z))), axis=-1)

    occ_sum = np.zeros(gx.size, dtype=np.float32)
    # max 模式下 depth 取最近观测，初值必须是“最大值”，否则 min 永远为 0。
    depth_acc = np.full(gx.size, 1.0 if fusion_mode == 'max' else 0.0,
                        dtype=np.float32)
    valid_sum = np.zeros(gx.size, dtype=np.float32)
    hit_count = np.zeros(gx.size, dtype=np.float32)

    for name in selected:
        spec = specs[name] or {}
        image = _gray_image(images[name])
        img_h, img_w = _image_size(spec, images[name])
        if image.shape[:2] != (img_h, img_w):
            # spec 尺寸与图像实际尺寸不一致时以实际图像为准（Reset 常见）。
            img_h, img_w = image.shape[:2]
        K = _intrinsic_matrix(spec, images[name])
        fx, fy = float(K[0, 0]), float(K[1, 1])
        cx, cy = float(K[0, 2]), float(K[1, 2])
        if fx <= 0 or fy <= 0:
            raise ValueError('相机 %s 内参 fx/fy 必须为正' % name)

        rotation, translation = _camera_to_ego(spec)
        points_cam = (points_ego - translation) @ rotation  # p_cam = R^T (p_ego - t)
        forward = points_cam[:, 0]
        with np.errstate(divide='ignore', invalid='ignore'):
            u = cx + fx * points_cam[:, 1] / forward
            v = cy - fy * points_cam[:, 2] / forward
        range_m = np.linalg.norm(points_ego - translation, axis=1)

        valid = ((forward > float(min_depth))
                 & (v >= float(ground_row_fraction) * img_h)
                 & np.isfinite(u) & np.isfinite(v))
        sampled, inside = _bilinear_sample(
            image, np.nan_to_num(u, nan=-1.0), np.nan_to_num(v, nan=-1.0))
        valid = valid & (inside > 0)

        if fusion_mode == 'max':
            np.maximum(occ_sum, sampled * valid, out=occ_sum)
            np.maximum(valid_sum, valid.astype(np.float32), out=valid_sum)
            candidate = np.where(valid, np.clip(range_m / max_depth, 0.0, 1.0), 1.0)
            np.minimum(depth_acc, candidate, out=depth_acc)
        else:
            occ_sum += sampled * valid
            depth_acc += np.where(valid, np.clip(range_m / max_depth, 0.0, 1.0), 0.0)
            valid_sum += valid.astype(np.float32)
        hit_count += valid.astype(np.float32)

    if fusion_mode == 'mean':
        np.divide(occ_sum, np.maximum(hit_count, 1.0), out=occ_sum)
        np.divide(depth_acc, np.maximum(hit_count, 1.0), out=depth_acc)
        valid_sum = np.minimum(valid_sum, 1.0)

    depth = np.where(valid_sum > 0.0, depth_acc, 0.0)
    occ = np.clip(occ_sum, 0.0, 1.0)
    bev = np.stack((occ, depth, valid_sum), axis=0).reshape(
        CAMERA_BEV_CHANNELS, height, width)
    return np.ascontiguousarray(bev, dtype=np.float32)


__all__ = [
    'CAMERA_NAMES',
    'CAMERA_BEV_CHANNELS',
    'CAMERA_BEV_CHANNEL_NAMES',
    'camera_images_to_bev',
    'load_fixed_rig_specs',
]
