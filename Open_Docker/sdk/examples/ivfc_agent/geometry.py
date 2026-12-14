# -*- coding: utf-8 -*-
"""二维/三维几何工具。

坐标系约定与 AutoMoT 官方实现保持一致：

* CARLA 世界系：x 向前、y 向右、z 向上，yaw 为绕 z 轴的角度（弧度）。
* 自车系：``[forward, lateral]``，其中 lateral 的数学符号与官方
  ``inverse_conversion_2d`` 完全一致。官方注释把它写作 y_left，但 CARLA
  的 +y 实际指向车辆右侧，这里不修改官方数学，只按官方公式实现。

本模块只依赖标准库与 numpy，不读取文件、不访问网络。
"""
from __future__ import annotations

import math

import numpy as np


_EPS = 1e-12


# ---------------------------------------------------------------------------
# 基础角度与旋转
# ---------------------------------------------------------------------------
def wrap_angle(a: float) -> float:
    """把角度归一化到 ``[-pi, pi]``。"""
    value = float(a)
    if not math.isfinite(value):
        return 0.0
    # atan2(sin, cos) 对大角度也稳定，且返回值天然落在 [-pi, pi]。
    return math.atan2(math.sin(value), math.cos(value))


def rotation_matrix_2d(yaw: float) -> np.ndarray:
    """返回二维旋转矩阵 ``R(yaw)``，形状 (2, 2)。"""
    c = math.cos(float(yaw))
    s = math.sin(float(yaw))
    return np.array([[c, -s], [s, c]], dtype=np.float64)


def _as_point_array(points, min_dim: int = 2) -> np.ndarray:
    """把输入转成 float64 数组，并检查最后一维至少包含 min_dim 个分量。"""
    arr = np.asarray(points, dtype=np.float64)
    if arr.ndim == 0 or arr.shape[-1] < min_dim:
        raise ValueError('points must have shape (..., >=%d)' % min_dim)
    return arr


# ---------------------------------------------------------------------------
# 世界系 <-> 自车系
# ---------------------------------------------------------------------------
def world_to_ego(points: np.ndarray, x: float, y: float, yaw: float) -> np.ndarray:
    """世界坐标 -> 自车坐标 ``[forward, lateral]``。

    与 AutoMoT 官方 ``inverse_conversion_2d`` 完全一致::

        forward = cos(yaw) * dx + sin(yaw) * dy
        lateral = -sin(yaw) * dx + cos(yaw) * dy

    ``points`` 支持 (2,) 或 (N, 2)。若最后一维大于 2（例如 (N, 3)），
    仅变换前两维，其余列原样保留。
    """
    arr = _as_point_array(points, 2)
    c = math.cos(float(yaw))
    s = math.sin(float(yaw))
    out = arr.copy()
    dx = arr[..., 0] - float(x)
    dy = arr[..., 1] - float(y)
    out[..., 0] = c * dx + s * dy
    out[..., 1] = -s * dx + c * dy
    return out


def ego_to_world(points: np.ndarray, x: float, y: float, yaw: float) -> np.ndarray:
    """自车坐标 ``[forward, lateral]`` -> 世界坐标，是 world_to_ego 的逆。"""
    arr = _as_point_array(points, 2)
    c = math.cos(float(yaw))
    s = math.sin(float(yaw))
    out = arr.copy()
    forward = arr[..., 0]
    lateral = arr[..., 1]
    out[..., 0] = float(x) + c * forward - s * lateral
    out[..., 1] = float(y) + s * forward + c * lateral
    return out


def transform_points(points: np.ndarray,
                     src_pose: tuple[float, float, float],
                     dst_pose: tuple[float, float, float]) -> np.ndarray:
    """把 src 自车系下的点先转到世界系，再转到 dst 自车系。

    ``src_pose`` / ``dst_pose`` 均为 ``(x, y, yaw)``。
    """
    if len(src_pose) < 3 or len(dst_pose) < 3:
        raise ValueError('poses must be (x, y, yaw)')
    world = ego_to_world(points, src_pose[0], src_pose[1], src_pose[2])
    return world_to_ego(world, dst_pose[0], dst_pose[1], dst_pose[2])


# ---------------------------------------------------------------------------
# 折线投影 / 重采样
# ---------------------------------------------------------------------------
def project_point_to_polyline(point: np.ndarray,
                              polyline: np.ndarray,
                              hint: int | None = None,
                              window: int = 80) -> tuple[int, float, float, np.ndarray]:
    """把点投影到折线上。

    返回 ``(segment_index, t, distance, closest_point)``：

    * ``segment_index``：线段起点索引，范围 ``[0, N-2]``；
    * ``t``：线段参数，已裁剪到 ``[0, 1]``；
    * ``distance``：点到最近点的欧氏距离；
    * ``closest_point``：折线上的最近点，形状 (2,)。

    ``hint`` 给定时只在 ``[hint-window, hint+window]`` 条线段内搜索，
    用于避免定位噪声让投影跳到相邻车道或回头路。
    """
    poly = np.asarray(polyline, dtype=np.float64)
    if poly.ndim != 2 or poly.shape[1] < 2:
        raise ValueError('polyline must have shape (N, >=2)')
    if len(poly) == 0:
        raise ValueError('polyline must not be empty')

    p = np.asarray(point, dtype=np.float64).reshape(-1)
    if p.size < 2:
        raise ValueError('point must contain two coordinates')
    p = p[:2]

    if len(poly) == 1:
        d = float(np.linalg.norm(p - poly[0, :2]))
        return 0, 0.0, d, poly[0, :2].copy()

    n_seg = len(poly) - 1
    lo, hi = 0, n_seg - 1
    if hint is not None:
        try:
            h = int(hint)
        except (TypeError, ValueError):
            h = 0
        try:
            w = max(0, int(window))
        except (TypeError, ValueError):
            w = 0
        lo = max(0, h - w)
        hi = min(n_seg - 1, h + w)
        if lo > hi:  # 理论上不会发生，兜底回退到全局搜索
            lo, hi = 0, n_seg - 1

    p0 = poly[lo:hi + 1, :2]
    seg = poly[lo + 1:hi + 2, :2] - p0
    denom = np.einsum('ij,ij->i', seg, seg)
    rel = p[None, :] - p0
    safe_denom = np.maximum(denom, _EPS)
    t = np.einsum('ij,ij->i', rel, seg) / safe_denom
    # 退化线段（长度为 0）固定取起点，避免除零产生 NaN。
    t = np.where(denom > _EPS, t, 0.0)
    t = np.clip(t, 0.0, 1.0)
    closest = p0 + t[:, None] * seg
    diff = p[None, :] - closest
    d2 = np.einsum('ij,ij->i', diff, diff)
    k = int(np.argmin(d2))
    return (int(lo + k), float(t[k]), float(math.sqrt(max(float(d2[k]), 0.0))),
            closest[k].copy())


def polyline_arc_length(polyline: np.ndarray) -> np.ndarray:
    """返回每个折线点的累计弧长，形状 (N,)，首项为 0。

    弧长按 xy 平面计算；若输入是 (N, 3)，z 不参与弧长。
    """
    poly = np.asarray(polyline, dtype=np.float64)
    if poly.ndim != 2 or poly.shape[1] < 2:
        raise ValueError('polyline must have shape (N, >=2)')
    n = len(poly)
    if n == 0:
        return np.zeros(0, dtype=np.float64)
    if n == 1:
        return np.zeros(1, dtype=np.float64)
    step = np.linalg.norm(np.diff(poly[:, :2], axis=0), axis=1)
    return np.concatenate(([0.0], np.cumsum(step))).astype(np.float64)


def _sample_with_arc(poly: np.ndarray, arc: np.ndarray, s_values) -> np.ndarray:
    """已知累计弧长时批量取点，内部辅助函数。"""
    n = len(poly)
    if n == 0:
        return np.zeros((0, poly.shape[1]), dtype=np.float64)
    if n == 1:
        s_arr = np.atleast_1d(np.asarray(s_values, dtype=np.float64))
        return np.repeat(poly[:1], len(s_arr), axis=0)

    s_arr = np.atleast_1d(np.asarray(s_values, dtype=np.float64))
    total = float(arc[-1])
    s_clip = np.clip(np.nan_to_num(s_arr, nan=0.0, posinf=total, neginf=0.0),
                     0.0, total)

    # searchsorted(..., 'right') - 1 保证 s == total 时落在最后一段。
    idx = np.searchsorted(arc, s_clip, side='right') - 1
    idx = np.clip(idx, 0, n - 2)
    seg_len = arc[idx + 1] - arc[idx]
    t = np.where(seg_len > _EPS, (s_clip - arc[idx]) / np.maximum(seg_len, _EPS), 0.0)
    t = np.clip(t, 0.0, 1.0)
    return poly[idx] + t[:, None] * (poly[idx + 1] - poly[idx])


def sample_polyline(polyline: np.ndarray, s) -> np.ndarray:
    """按弧长取点；``s`` 为标量时返回 ``(2,)``，数组时返回 ``(M, 2)``。"""
    poly = np.asarray(polyline, dtype=np.float64)
    if poly.ndim != 2 or poly.shape[1] < 2:
        raise ValueError('polyline must have shape (N, >=2)')
    scalar = np.isscalar(s)
    s_arr = np.atleast_1d(np.asarray(s, dtype=np.float64))
    if len(poly) == 0:
        return np.zeros((0, 2), dtype=np.float64)
    if len(poly) == 1:
        out = np.repeat(poly[:1, :2], len(s_arr), axis=0)
        return out[0] if scalar else out
    arc = polyline_arc_length(poly)
    out = _sample_with_arc(poly, arc, s_arr)[:, :2]
    return out[0] if scalar else out


def resample_polyline(polyline: np.ndarray,
                      step: float,
                      max_points: int | None = None) -> np.ndarray:
    """按固定弧长间隔重采样折线。

    * ``step`` 必须为正；
    * 未给 ``max_points`` 时，从起点每 ``step`` 取一点，并保证包含终点；
    * 给 ``max_points`` 时，若按 step 取点会超限，则改为在整条折线上
      等弧长取 ``max_points`` 个点（仍包含首尾）。
    """
    poly = np.asarray(polyline, dtype=np.float64)
    if poly.ndim != 2 or poly.shape[1] < 2:
        raise ValueError('polyline must have shape (N, >=2)')
    if len(poly) <= 1:
        return poly.copy()

    step = float(step)
    if not math.isfinite(step) or step <= 0.0:
        raise ValueError('step must be a positive finite number')

    arc = polyline_arc_length(poly)
    total = float(arc[-1])
    if total <= _EPS:
        return poly[:1].copy()

    n = int(math.floor(total / step + 1e-9)) + 1
    if max_points is not None:
        try:
            max_points = int(max_points)
        except (TypeError, ValueError):
            max_points = None
    if max_points is not None and max_points > 0:
        if max_points == 1:
            return poly[:1].copy()
        if n > max_points:
            s_values = np.linspace(0.0, total, max_points, dtype=np.float64)
            return _sample_with_arc(poly, arc, s_values)
    elif max_points is not None and max_points <= 0:
        raise ValueError('max_points must be positive')

    s_values = np.arange(n, dtype=np.float64) * step
    if s_values[-1] < total - 1e-9:
        s_values = np.concatenate((s_values, [total]))
    return _sample_with_arc(poly, arc, s_values)


def curvature(polyline: np.ndarray, window: int = 5) -> np.ndarray:
    """逐点曲率，单位 1/m，形状 (N,)。

    用前后各 ``window`` 个点构成的弦方向作为该点切向，再对相邻切向
    做中心差分并除以对应弧长。直线返回 0；左转（逆时针）为正。
    """
    poly = np.asarray(polyline, dtype=np.float64)
    if poly.ndim != 2 or poly.shape[1] < 2:
        raise ValueError('polyline must have shape (N, >=2)')
    n = len(poly)
    if n < 3:
        return np.zeros(n, dtype=np.float64)

    try:
        w = max(1, int(window))
    except (TypeError, ValueError):
        w = 5
    arc = polyline_arc_length(poly)

    i0 = np.clip(np.arange(n) - w, 0, n - 1)
    i1 = np.clip(np.arange(n) + w, 0, n - 1)
    delta = poly[i1, :2] - poly[i0, :2]
    theta = np.arctan2(delta[:, 1], delta[:, 0])

    dtheta = np.empty(n, dtype=np.float64)
    dtheta[1:-1] = np.array([wrap_angle(theta[i + 1] - theta[i - 1])
                             for i in range(1, n - 1)])
    dtheta[0] = wrap_angle(theta[1] - theta[0])
    dtheta[-1] = wrap_angle(theta[-1] - theta[-2])

    ds = np.empty(n, dtype=np.float64)
    ds[1:-1] = arc[2:] - arc[:-2]
    ds[0] = arc[1] - arc[0]
    ds[-1] = arc[-1] - arc[-2]
    ds = np.maximum(ds, 1e-6)
    return dtheta / ds


# ---------------------------------------------------------------------------
# 传感器局部系 -> 自车系
# ---------------------------------------------------------------------------
def _spec_float(spec: dict, key: str, default: float = 0.0) -> float:
    try:
        value = float(spec.get(key, default))
        return value if math.isfinite(value) else default
    except (TypeError, ValueError, AttributeError):
        return default


def sensor_to_ego(points: np.ndarray,
                  spec: dict,
                  use_full_rotation: bool = True) -> np.ndarray:
    """把传感器局部点云变换到自车车体系。

    ``spec`` 包含 ``x, y, z, roll, pitch, yaw``（平移单位为米，旋转单位
    为度）。完整旋转顺序为 ``Rz(yaw) @ Ry(pitch) @ Rx(roll)``，再平移。
    ``use_full_rotation=False`` 时只使用 yaw（AutoMoT LiDAR 对齐的旧行为）。

    ``points`` 支持 (N, 3) 或 (N, 4)；第 4 列（intensity 等）原样保留。
    """
    arr = np.asarray(points, dtype=np.float64)
    if arr.ndim == 0 or arr.shape[-1] < 3:
        raise ValueError('points must have shape (N, 3) or (N, 4)')

    yaw = math.radians(_spec_float(spec, 'yaw'))
    # CARLA 的 pitch/roll 与右手 ZYX 约定相反；赛题标定矩阵
    # T_actor_from_sensor_carla = Rz(yaw) Ry(-pitch) Rx(-roll)。
    pitch = -math.radians(_spec_float(spec, 'pitch'))
    roll = -math.radians(_spec_float(spec, 'roll'))
    tx = _spec_float(spec, 'x')
    ty = _spec_float(spec, 'y')
    tz = _spec_float(spec, 'z')

    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cr, sr = math.cos(roll), math.sin(roll)

    rz = np.array([[cy, -sy, 0.0],
                   [sy, cy, 0.0],
                   [0.0, 0.0, 1.0]], dtype=np.float64)
    if use_full_rotation:
        ry = np.array([[cp, 0.0, sp],
                       [0.0, 1.0, 0.0],
                       [-sp, 0.0, cp]], dtype=np.float64)
        rx = np.array([[1.0, 0.0, 0.0],
                       [0.0, cr, -sr],
                       [0.0, sr, cr]], dtype=np.float64)
        rot = rz @ ry @ rx
    else:
        rot = rz

    xyz = arr[..., :3]
    transformed = xyz @ rot.T
    transformed = transformed + np.array([tx, ty, tz], dtype=np.float64)
    if arr.shape[-1] > 3:
        transformed = np.concatenate((transformed, arr[..., 3:]), axis=-1)
    return transformed


__all__ = [
    'wrap_angle',
    'rotation_matrix_2d',
    'world_to_ego',
    'ego_to_world',
    'transform_points',
    'project_point_to_polyline',
    'polyline_arc_length',
    'resample_polyline',
    'sample_polyline',
    'curvature',
    'sensor_to_ego',
]
