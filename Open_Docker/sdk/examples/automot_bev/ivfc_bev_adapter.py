# -*- coding: utf-8 -*-
"""BEVEncoderBackbone 的 IVFC 输入适配层。

两件事：

1. :class:`IVFCBEVEncoderAdapter` 包装原生 ``BEVEncoderBackbone``，允许从配置
   覆盖 ``lidar_seq_len`` / 输入通道数，而不修改原类源码、不改变默认行为。
   官方 checkpoint 的输入是 1 通道 LiDAR 直方图；接入 3 通道融合 BEV 后，
   **首层 shape 不匹配，必须 SFT 重训 BEV encoder 首层**。

2. :func:`crop_ivfc_front_rgb` 用 fixed-rig-v1 标定信息说明 6V 图像如何
   resize / 归一化，并复用官方 crop 语义（顶部 384 行 + 水平居中 1024 列）。
   这里不实现复杂的多相机投影/Lift-Splat；TODO 见函数内注释。

本模块 import 时不加载 torch；torch 只在构造真实 backbone / patch stem 时
lazy import。无 torch 环境下配置规划与图像裁剪都可直接用 numpy 测试。
"""
from __future__ import annotations

import copy
import importlib.util
import os
from pathlib import Path
from typing import Any

import numpy as np

VIDEO_ARCHITECTURES = ('video_resnet18', 'video_swin_tiny')
OFFICIAL_BEV_CHANNELS = 1          # use_ground_plane=False 时官方 LiDAR 输入通道
RADAR_EXTRA_CHANNELS = 2           # occupancy + velocity
CAMERA_BEV_CHANNELS = 3            # occupancy + depth + valid（ivfc_camera_bev）
IVFC_ENCODER_BEV_CHANNELS = 6      # 3 camera + 1 lidar + 2 radar（默认布局）
IVFC_ENCODER_BEV_CHANNEL_NAMES = (
    'camera_occupancy', 'camera_depth', 'camera_valid',
    'lidar_occupancy', 'radar_occupancy', 'radar_velocity',
)
DEFAULT_CROP_HEIGHT = 384
DEFAULT_CROP_WIDTH = 1024
_IMAGENET_MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
_IMAGENET_STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)

_FUSION_MODULE = None
_CAMERA_MODULE = None


def _camera_bev():
    """拿到同目录的 ivfc_camera_bev（同样兼容按文件加载的无 torch 测试）。"""
    global _CAMERA_MODULE
    if _CAMERA_MODULE is not None:
        return _CAMERA_MODULE
    try:
        from . import ivfc_camera_bev as module  # type: ignore
    except Exception:
        path = Path(__file__).resolve().with_name('ivfc_camera_bev.py')
        spec = importlib.util.spec_from_file_location('ivfc_camera_bev', path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
    _CAMERA_MODULE = module
    return module


def _fusion():
    """拿到同目录的 ivfc_fusion；兼容无 torch 的按文件加载测试方式。"""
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
# 配置规划（纯 Python，无 torch）
# ---------------------------------------------------------------------------
def expected_backbone_in_channels(config: Any) -> int:
    """按原生 BEVEncoderBackbone 的规则计算 LiDAR 分支首层输入通道数。

    与 ``bev_encoder.py`` 一致：

    * ``video_resnet18`` / ``video_swin_tiny``：首层固定为 1 + use_ground_plane；
    * 其他（默认 ``regnety_032``）：首层为 ``lidar_seq_len * (1 + use_ground_plane)``。
    """
    use_ground_plane = bool(getattr(config, 'use_ground_plane', False))
    per_frame = OFFICIAL_BEV_CHANNELS + int(use_ground_plane)
    architecture = str(getattr(config, 'lidar_architecture', ''))
    if architecture in VIDEO_ARCHITECTURES:
        return per_frame
    return per_frame * max(1, int(getattr(config, 'lidar_seq_len', 1)))


def plan_ivfc_channels(config: Any, *, lidar_seq_len: int | None = None,
                       input_channels: int | None = None,
                       use_ground_plane: bool | None = None,
                       radar_channels: int = 0) -> tuple[Any, dict]:
    """返回 ``(配置副本, 计划信息)``，不修改传入的 config。

    对默认的 2D LiDAR backbone（如 regnety_032），``lidar_seq_len`` 正好就是
    首层通道数，且 ``forward`` 不 reshape 时间维，因此 3 通道融合 BEV 可以
    直接通过 ``lidar_seq_len=3`` 适配，无需替换卷积层。对 video backbone，
    ``lidar_seq_len`` 被 forward 用来 reshape 时间帧，不能用它表达额外通道，
    需要走 ``need_stem_patch=True``（替换首层 conv，SFT 重训）。
    """
    planned = copy.deepcopy(config)
    if use_ground_plane is not None:
        planned.use_ground_plane = bool(use_ground_plane)
    if lidar_seq_len is not None:
        planned.lidar_seq_len = max(1, int(lidar_seq_len))

    original = expected_backbone_in_channels(planned)
    per_frame = OFFICIAL_BEV_CHANNELS + int(bool(getattr(planned, 'use_ground_plane', False)))
    architecture = str(getattr(planned, 'lidar_architecture', ''))

    if input_channels is None:
        input_channels = original + int(radar_channels)
    input_channels = int(input_channels)
    if input_channels < 1:
        raise ValueError('input_channels 必须 >= 1')

    if architecture in VIDEO_ARCHITECTURES:
        need_patch = input_channels != per_frame
        strategy = 'stem_patch' if need_patch else 'none'
        planned_seq = max(1, int(getattr(planned, 'lidar_seq_len', 1)))
    elif input_channels % per_frame == 0:
        planned_seq = max(1, input_channels // per_frame)
        need_patch = False
        strategy = 'lidar_seq_len' if planned_seq != getattr(planned, 'lidar_seq_len', 1) else 'none'
    else:
        # 无法用 lidar_seq_len 整除表达（例如 ground-plane=2 通道 + 2 radar = 4
        # 是可行的；非整除时需要直接换首层 conv）。
        planned_seq = max(1, int(getattr(planned, 'lidar_seq_len', 1)))
        need_patch = True
        strategy = 'stem_patch'

    planned.lidar_seq_len = planned_seq
    info = {
        'original_in_channels': original,
        'input_channels': input_channels,
        'lidar_seq_len': planned_seq,
        'need_stem_patch': need_patch,
        'strategy': strategy,
        'architecture': architecture,
    }
    return planned, info


def plan_ivfc_encoder_channels(config: Any, *, include_camera: bool = True,
                               include_radar: bool = True,
                               use_ground_plane: bool | None = None) -> tuple[Any, dict]:
    """规划 6V 相机 + LiDAR + 5R 雷达的完整 BEV 编码器输入通道。

    默认 ``1 lidar + 2 radar + 3 camera = 6`` 通道；与
    :func:`build_ivfc_encoder_bev` 的默认输出布局一致。返回结构与
    :func:`plan_ivfc_channels` 相同（配置副本 + 计划信息）。
    """
    ground = (bool(use_ground_plane) if use_ground_plane is not None
              else bool(getattr(config, 'use_ground_plane', False)))
    lidar_channels = OFFICIAL_BEV_CHANNELS + int(ground)
    input_channels = (lidar_channels
                      + (RADAR_EXTRA_CHANNELS if include_radar else 0)
                      + (CAMERA_BEV_CHANNELS if include_camera else 0))
    return plan_ivfc_channels(config, input_channels=input_channels,
                              use_ground_plane=use_ground_plane)


def load_config(source: Any) -> Any:
    """接受配置对象或配置目录（目录读取逻辑与 backbone_extractor 一致）。"""
    if not isinstance(source, (str, os.PathLike)):
        return source
    config_dir = Path(source)
    config_file = config_dir / 'bev_config.json'
    if not config_file.is_file():
        config_file = config_dir / 'config.json'

    import jsonpickle  # lazy：无 torch 的轻量环境不需要这些依赖
    import jsonpickle.ext.numpy as jsonpickle_numpy
    jsonpickle_numpy.register_handlers()
    from mot.modeling.bev_encoder.config import GlobalConfig  # noqa: E402

    with open(config_file, 'rt', encoding='utf-8') as handle:
        loaded = jsonpickle.decode(handle.read())
    config = GlobalConfig()
    payload = loaded if isinstance(loaded, dict) else vars(loaded)
    config.__dict__.update(payload)
    return config


def _default_backbone_factory(config: Any) -> Any:
    from mot.modeling.bev_encoder.bev_encoder import BEVEncoderBackbone  # lazy
    return BEVEncoderBackbone(config)


def _patch_lidar_stem(encoder: Any, in_channels: int) -> Any:
    """替换 LiDAR encoder 的第一个 conv，使其接受 ``in_channels``。

    仅处理分组=1 的 Conv2d/Conv3d；旧权重按通道前缀拷贝（多出的 radar
    通道为随机初始化）。**这不是官方权重兼容路径**：扩展后的首层必须通过
    SFT 重新训练。
    """
    try:
        import torch
        from torch import nn
    except Exception as exc:  # pragma: no cover - 取决于环境
        raise ImportError('patch BEV encoder 首层需要 PyTorch') from exc

    parent = None
    attr = None
    module = None
    for name in ('conv1', 'stem_conv', 'stem'):
        candidate = getattr(encoder, name, None)
        if isinstance(candidate, (nn.Conv2d, nn.Conv3d)):
            parent, attr, module = encoder, name, candidate
            break
    if module is None:
        # 官方 BEVEncoderBackbone 的首层在 lidar_encoder.stem.conv（stem 是
        # Sequential，conv 是其子模块）；也支持 patch_embed.proj 布局。
        stem = getattr(encoder, 'stem', None)
        conv = getattr(stem, 'conv', None)
        if isinstance(conv, (nn.Conv2d, nn.Conv3d)):
            parent, attr, module = stem, 'conv', conv
        if module is None:
            # 也可能是 backbone.lidar_encoder.stem.conv
            lidar_encoder = getattr(encoder, 'lidar_encoder', None)
            stem2 = getattr(lidar_encoder, 'stem', None)
            conv2 = getattr(stem2, 'conv', None)
            if isinstance(conv2, (nn.Conv2d, nn.Conv3d)):
                parent, attr, module = stem2, 'conv', conv2
    if module is None:
        patch_embed = getattr(encoder, 'patch_embed', None)
        proj = getattr(patch_embed, 'proj', None)
        if isinstance(proj, (nn.Conv2d, nn.Conv3d)):
            parent, attr, module = patch_embed, 'proj', proj
    if module is None:
        # 兜底：递归找 encoder 下第一个 in_channels==1 的 Conv，直接替换。
        # timm RegNet 的 stem 路径可能是 stem.conv / stem_0 / conv1 等。
        for name, candidate in encoder.named_modules():
            if isinstance(candidate, (nn.Conv2d, nn.Conv3d)) and hasattr(candidate, 'weight'):
                in_ch = int(tuple(candidate.weight.shape)[1])
                if in_ch in (1, 2):
                    parts = name.split('.')
                    parent_mod = encoder
                    for part in parts[:-1]:
                        parent_mod = getattr(parent_mod, part)
                    parent, attr, module = parent_mod, parts[-1], candidate
                    break
    if module is None:
        raise RuntimeError('找不到 LiDAR encoder 的首层 conv，无法扩展通道数')
    if module.groups != 1:
        raise RuntimeError('分组卷积 stem 不支持自动扩展通道，请手工替换并做 SFT')

    replacement = type(module)(
        int(in_channels), module.out_channels,
        kernel_size=module.kernel_size, stride=module.stride,
        padding=module.padding, dilation=module.dilation,
        groups=1, bias=module.bias is not None,
        padding_mode=getattr(module, 'padding_mode', 'zeros'),
    )
    with torch.no_grad():
        keep = min(module.in_channels, int(in_channels))
        replacement.weight.zero_()
        replacement.weight[:, :keep].copy_(module.weight[:, :keep])
        if module.bias is not None:
            replacement.bias.copy_(module.bias)
    setattr(parent, attr, replacement)
    return replacement


class IVFCBEVEncoderAdapter:
    """包装 ``BEVEncoderBackbone``，覆盖输入通道数而不改原类默认行为。

    用法（SFT 场景）::

        adapter = IVFCBEVEncoderAdapter(config, radar_channels=2)
        bev = adapter(rgb=rgb_tensor, lidar_bev=fused_3ch_tensor)
        # SFT 时把 backbone 放进 nn.Module 并冻结/放开需要的层

    不传任何覆盖参数时，配置保持原样，构造出来的就是原生 backbone。
    """

    def __init__(self, config: Any, *, lidar_seq_len: int | None = None,
                 input_channels: int | None = None,
                 use_ground_plane: bool | None = None,
                 radar_channels: int = 0,
                 include_camera: bool = False,
                 backbone_factory: Any | None = None,
                 patch_first_conv: bool = True):
        base_config = load_config(config)
        if input_channels is None and include_camera:
            # 完整 IVFC 布局：camera 3 + lidar 1/2 + radar 2 = 6/7 通道。
            ground = (bool(use_ground_plane) if use_ground_plane is not None
                      else bool(getattr(base_config, 'use_ground_plane', False)))
            input_channels = (OFFICIAL_BEV_CHANNELS + int(ground)
                              + radar_channels + CAMERA_BEV_CHANNELS)
        planned, info = plan_ivfc_channels(
            base_config,
            lidar_seq_len=lidar_seq_len,
            input_channels=input_channels,
            use_ground_plane=use_ground_plane,
            radar_channels=radar_channels,
        )
        self.base_config = base_config
        self.config = planned
        self.plan = info
        self.input_channels = info['input_channels']
        self.include_camera = bool(include_camera)
        factory = backbone_factory if backbone_factory is not None else _default_backbone_factory
        self.backbone = factory(planned)
        self.stem = None
        if info['need_stem_patch']:
            if not patch_first_conv:
                raise ValueError(
                    '当前配置需要替换 LiDAR 首层 conv（%d -> %d 通道）；'
                    '请允许 patch_first_conv=True 并做 SFT' %
                    (info['original_in_channels'], info['input_channels'])
                )
            encoder = getattr(self.backbone, 'lidar_encoder', None)
            if encoder is None:
                raise RuntimeError('backbone 没有 lidar_encoder，无法扩展输入通道')
            self.stem = _patch_lidar_stem(encoder, self.input_channels)

    @property
    def expected_in_channels(self) -> int:
        """plan 之后 backbone 实际期望的 LiDAR 输入通道数。"""
        return self.input_channels

    def forward(self, rgb: Any, lidar_bev: Any) -> Any:
        """两种 backbone（BEVEncoderBackbone / ...Extractor）都接受两个位置参数。"""
        return self.backbone(rgb, lidar_bev)

    __call__ = forward

    def build_bev(self, *args: Any, **kwargs: Any) -> Any:
        """便捷入口：生成与该 adapter 通道数一致的融合 BEV 张量。"""
        return build_ivfc_encoder_bev(
            *args, include_camera=self.include_camera, **kwargs
        )


# ---------------------------------------------------------------------------
# 6V 相机图像 -> BEV encoder 的图像分支
# ---------------------------------------------------------------------------
def _resize_nearest(image: np.ndarray, size: tuple[int, int]) -> np.ndarray:
    """无 PIL 时的最近邻 resize，形状 ``(H, W, C)``。"""
    height, width = size
    src_h, src_w = image.shape[:2]
    rows = np.linspace(0, src_h - 1, height).astype(np.int64)
    cols = np.linspace(0, src_w - 1, width).astype(np.int64)
    return image[rows[:, None], cols[None, :]]


def _resize_image(image: np.ndarray, size: tuple[int, int]) -> np.ndarray:
    """优先 PIL 双线性插值，缺失时用 numpy 最近邻（保持无第三方依赖可用）。"""
    try:
        from PIL import Image  # lazy
    except Exception:
        return _resize_nearest(image, size)
    return np.asarray(
        Image.fromarray(np.ascontiguousarray(image, dtype=np.uint8))
        .resize((size[1], size[0]), Image.Resampling.BILINEAR),
        dtype=np.uint8,
    )


def _resolve_camera_spec(rig: Any, sensor_id: str) -> dict:
    """从 FixedRigCalibration / rig JSON / spec 字典中取相机标定。"""
    if rig is None:
        return {}
    if hasattr(rig, 'camera_specs'):
        return dict(rig.camera_specs.get(sensor_id) or {})
    if isinstance(rig, (str, os.PathLike)):
        rig = _fusion().FixedRigCalibration.load(rig)
        return dict(rig.camera_specs.get(sensor_id) or {})
    if isinstance(rig, dict):
        if 'sensors' in rig:
            parsed = _fusion().FixedRigCalibration(rig)
            return dict(parsed.camera_specs.get(sensor_id) or {})
        if 'x' in rig or 'location' in rig or 'actor_location_m' in rig:
            return dict(rig)
        return dict(rig.get(sensor_id) or {})
    return {}


def crop_ivfc_front_rgb(rgb: np.ndarray, *,
                        config: Any | None = None,
                        rig: Any | None = None,
                        sensor_id: str = 'front',
                        target_size: tuple[int, int] | None = None,
                        apply_rectified_crop: bool = False,
                        to_chw: bool = False,
                        normalize: bool = False) -> np.ndarray:
    """把 fixed-rig-v1 的一路相机图裁剪成 AutoMoT BEV encoder 的图像输入。

    默认行为与官方 ``bev_encoder_utils.crop_array`` 完全一致：取顶部 384 行、
    水平居中 1024 列；尺寸不足时 resize。返回 HWC uint8；``to_chw=True`` 返回
    CHW float32（可选按 ImageNet 均值/方差归一化）。

    ``rig`` 用于说明/对齐 fixed-rig 标定：

    * ``CAM_*`` 的 ``camera.output_image_size`` 是输出分辨率（1600x900），
      ``target_intrinsic_k`` 是目标针孔内参；
    * ``camera.rectified.raw_image_size`` (1660x1004) 与
      ``source_pixel_offset_xy`` 描述了从原始渲染图到目标分辨率的裁切偏移；
      ``apply_rectified_crop=True`` 时按该偏移先裁再走官方 384x1024 crop。
    * 归一化由 BEVEncoderBackbone.forward 内的 ``normalize_imagenet`` 执行，
      因此这里 ``normalize`` 默认 False，避免重复归一化。

    TODO（明确未实现的部分）：

    * 6V 相机（front / front_right / rear_right / rear / rear_left /
      front_left）目前只把 **front** 一路喂给 BEV encoder，与官方单目图像
      分支一致；真正的 6V->BEV 投影（LSS / depth distribution / transformer）
      尚未实现，需要新增模型结构并 SFT。
    * Qwen 视觉路径仍使用 4 帧 RGB 序列（512x256 resize），与这里的 crop 是
      两条独立输入；不要把 6V 拼接后直接塞给官方 Qwen 分支。

    参数 ``sensor_id`` 可切成其他相机，但官方 checkpoint 只在 front 上训练过。
    """
    image = np.asarray(rgb)
    if image.ndim == 2:
        image = image[..., None]
    if image.ndim != 3:
        raise ValueError('rgb 必须是 (H,W,C) 或 (H,W)')

    if target_size is None and config is not None and not getattr(config, 'crop_image', True):
        target_size = (image.shape[0], image.shape[1])
    if target_size is None:
        target_size = (
            int(getattr(config, 'cropped_height', DEFAULT_CROP_HEIGHT)),
            int(getattr(config, 'cropped_width', DEFAULT_CROP_WIDTH)),
        )
    target_h, target_w = int(target_size[0]), int(target_size[1])

    spec = _resolve_camera_spec(rig, sensor_id)
    if apply_rectified_crop and spec:
        raw_w = int(spec.get('render_width') or 0)
        raw_h = int(spec.get('render_height') or 0)
        offset = spec.get('source_pixel_offset_xy') or [0.0, 0.0]
        out_w = int(spec.get('width') or 0)
        out_h = int(spec.get('height') or 0)
        if raw_h > 0 and raw_w > 0 and image.shape[0] >= raw_h and image.shape[1] >= raw_w:
            left = int(round(float(offset[0])))
            top = int(round(float(offset[1])))
            image = image[top:top + out_h, left:left + out_w]
        # 原始渲染图更大时先裁到 output_image_size，再走官方 384x1024 crop。

    height, width = image.shape[:2]
    if height < target_h or width < target_w:
        cropped = _resize_image(image, (target_h, target_w))
    else:
        side = (width - target_w) // 2
        cropped = image[0:target_h, side:width - side]
        if cropped.shape[1] != target_w:
            cropped = cropped[:, :target_w]

    if to_chw or normalize:
        chw = np.ascontiguousarray(np.transpose(cropped, (2, 0, 1)), dtype=np.float32)
        if normalize:
            chw = (chw / 255.0 - _IMAGENET_MEAN[:, None, None]) / _IMAGENET_STD[:, None, None]
        else:
            chw = chw / 255.0
        return np.ascontiguousarray(chw, dtype=np.float32)
    return np.ascontiguousarray(cropped, dtype=np.uint8)


def build_ivfc_encoder_bev(lidar_sensor: np.ndarray | None = None,
                           radars_sensor: Any | None = None,
                           camera_images: Any | None = None,
                           camera_specs: Any | None = None,
                           rig: Any | None = None,
                           include_camera: bool = True,
                           *,
                           rig_path: Any | None = None,
                           config: Any | None = None,
                           grid: tuple[int, int] | None = None,
                           ppm: float = 4.0,
                           extent: float = 32.0,
                           cameras: Any = 'all',
                           gate: Any | None = None,
                           learned_gate: bool = False) -> np.ndarray:
    """生成 BEV encoder 的完整输入：6V camera BEV + LiDAR + 5R radar。

    默认输出 6 通道 ``(6, 256, 256)`` float32，布局：:

        ch 0  camera occupancy   （图像下半区地面纹理灰度，0..1）
        ch 1  camera depth       （相机到地面点距离 / max_depth，0..1）
        ch 2  camera valid       （投影命中掩膜 0/1）
        ch 3  LiDAR occupancy    （官方 checkpoint 所在通道）
        ch 4  radar occupancy    （5 路合并，min(count,5)/5）
        ch 5  radar velocity     （clip(v_mean/20, -1, 1)）

    ``use_ground_plane=True`` 时 LiDAR 占 2 通道，输出变为 7 通道
    ``[camera×3, lidar_ground, lidar_above, radar_occ, radar_vel]``。
    ``include_camera=False`` 时退化为原有的 3/4 通道 LiDAR+radar 路径。

    ``camera_specs=None`` 时从 ``rig`` / ``rig_path`` 读取 fixed-rig 标定；
    两者都 None 则按 ``IVFC_RIG_JSON`` / 工作区默认布局定位。
    网格与 LiDAR/radar BEV 对齐：默认取融合 BEV 的 H/W，ppm/extent 仍为
    4 px/m、±32 m（与 ``ivfc_agent.contracts.BEVConfig`` 一致）。
    """
    fusion = _fusion()
    base = fusion.build_ivfc_fused_bev(
        lidar_sensor=lidar_sensor, radars_sensor=radars_sensor,
        rig=rig, rig_path=rig_path, config=config,
        gate=gate, learned_gate=learned_gate,
    )
    if not include_camera:
        return np.ascontiguousarray(base, dtype=np.float32)
    if not camera_images:
        raise ValueError('include_camera=True 时必须提供 camera_images')

    if camera_specs is None:
        camera_specs = _camera_bev().load_fixed_rig_specs(rig_path, rig=rig)
    target_grid = (int(base.shape[1]), int(base.shape[2])) if grid is None else grid
    camera_bev = _camera_bev().camera_images_to_bev(
        camera_images, camera_specs, grid=target_grid, ppm=ppm, extent=extent,
        cameras=cameras,
    )
    if camera_bev.shape[1:] != base.shape[1:]:
        camera_bev = np.stack([
            _resize_nearest(channel, base.shape[1:]) for channel in camera_bev
        ])
    fused = np.concatenate((camera_bev, base), axis=0)
    return np.ascontiguousarray(fused, dtype=np.float32)


__all__ = [
    'IVFCBEVEncoderAdapter',
    'IVFC_ENCODER_BEV_CHANNELS',
    'IVFC_ENCODER_BEV_CHANNEL_NAMES',
    'CAMERA_BEV_CHANNELS',
    'build_ivfc_encoder_bev',
    'crop_ivfc_front_rgb',
    'expected_backbone_in_channels',
    'load_config',
    'plan_ivfc_channels',
    'plan_ivfc_encoder_channels',
]
