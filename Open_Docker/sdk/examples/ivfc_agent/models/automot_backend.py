# -*- coding: utf-8 -*-
"""AutoMoT 重后端：严格复刻官方推理链路。

``infer`` 的输入输出与 :class:`~ivfc_agent.models.rule_backend.RuleBackend`
完全一致，但内部执行官方 ``InterleaveInferencer.__call__``：

* RGB 序列（4 帧，0.5 s 间隔，与训练 stride=10 对齐）作为 ``image``；
* 当前 front 全分辨率图裁剪成 384x1024 作为 BEV encoder 的图像分支；
* LiDAR 直方图 BEV 作为 BEV encoder 的点云分支；若请求带 6ch 预计算 BEV
  (``model_input.ivfc_bev_grid``)，则优先用它喂 BEV encoder（部署了 BEV adapter
  权重时才有意义），否则退回旧 ``lidar_bev`` 分支（灰度发布/向后兼容）；
* prompt 与 ``v_target_point`` 均由 ``prompt.py`` 按官方格式构造；
* ``frame_idx`` 使用**模型调用计数**，使 UE 的 KV cache 每 2 次 AE 调用
  才刷新一次（与官方 ``slow_update_interval=2`` 对齐）。
"""
from __future__ import annotations

import os
import time

import numpy as np

from ..contracts import BackendUnavailable, ModelInput, TrajectoryPrediction
from .prompt import build_prompt, target_point_tensor_values
from .remote_backend import IVFC_BEV_SHAPE  # 协议形状常量共用，避免两端漂移


def _jpeg_roundtrip_bgr(rgb: np.ndarray) -> np.ndarray:
    """复刻官方 BEV encoder 的 BGR→JPEG→BGR→RGB 预处理。

    官方 ``mot_b2d_agent.py`` 在 crop 前对 ``CAM_FRONT`` 做 ``cv2.imencode``/
    ``imdecode``，因为训练数据是 JPEG 压缩的。移植版早期直接喂原始 RGB，
    与训练分布有偏移；这里按官方顺序补回，缺少 cv2 时原样返回。
    """
    try:
        import cv2
        arr = np.ascontiguousarray(np.asarray(rgb)[..., :3], dtype=np.uint8)
        bgr = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
        ok, encoded = cv2.imencode('.jpg', bgr)
        if not ok:
            return rgb
        decoded = cv2.imdecode(encoded, cv2.IMREAD_UNCHANGED)
        if decoded is None:
            return rgb
        return cv2.cvtColor(decoded, cv2.COLOR_BGR2RGB)
    except Exception:
        return rgb


# 官方 BEV encoder 的训练裁剪尺寸（顶部 384 行、水平居中 1024 列）。
_BEV_CROP_HEIGHT = 384
_BEV_CROP_WIDTH = 1024


class AutomotBackend:
    """调用 AutoMoT checkpoint 输出 3 秒轨迹与 20 点路线。"""

    name = 'automot'

    def __init__(self, settings):
        self.settings = settings
        self.runtime = None
        self.call_index = 0
        self._closed = False

    # ------------------------------------------------------------------
    def load(self) -> None:
        if self.runtime is not None:
            return
        from .automot_loader import load_automot
        self.runtime = load_automot(self.settings)
        print('[automot] model ready on %s' % self.runtime.device, flush=True)

    # ------------------------------------------------------------------
    def infer(self, model_input: ModelInput) -> TrajectoryPrediction:
        if self.runtime is None:
            raise BackendUnavailable('AutomotBackend.load() was not called')
        import torch  # 延迟导入；轻量镜像中本类不会被实例化

        t0 = time.perf_counter()
        runtime = self.runtime
        device = runtime.device

        target = np.asarray(model_input.target_point, dtype=np.float32).reshape(-1)
        next_target = np.asarray(model_input.next_target_point, dtype=np.float32).reshape(-1)
        speed = float(model_input.speed)
        tp_values = target_point_tensor_values(speed, target, next_target)
        v_target = torch.tensor([tp_values], dtype=torch.float32, device=device)
        prompt = build_prompt(speed, target, next_target)

        # Qwen 侧图像：官方 __call__ 内部会 resize 到 512x256，这里直接 PIL 即可。
        from PIL import Image
        pil_images = []
        for rgb in model_input.rgb_sequence or []:
            arr = np.asarray(rgb)
            if arr.ndim == 3 and arr.shape[2] >= 3:
                pil_images.append(Image.fromarray(np.ascontiguousarray(arr[..., :3], dtype=np.uint8)))
        if not pil_images:
            # 完全没有图像时给一张中性灰图，避免模型输入为空。
            pil_images.append(Image.new('RGB', (256, 512), (128, 128, 128)))

        # BEV encoder 图像分支：官方 crop_array 取顶部 384 行、左右各裁到 1024 宽。
        rgb = model_input.bev_rgb
        if (rgb is not None and isinstance(rgb, np.ndarray) and rgb.ndim == 3
                and os.environ.get('IVFC_BEV_JPEG', '1') != '0'):
            rgb = _jpeg_roundtrip_bgr(rgb)
        if rgb is None or not isinstance(rgb, np.ndarray) or rgb.ndim != 3:
            rgb_crop = np.zeros((_BEV_CROP_HEIGHT, _BEV_CROP_WIDTH, 3), dtype=np.uint8)
        else:
            h, w = rgb.shape[:2]
            if h >= _BEV_CROP_HEIGHT and w >= _BEV_CROP_WIDTH:
                side = (w - _BEV_CROP_WIDTH) // 2
                rgb_crop = rgb[0:_BEV_CROP_HEIGHT,
                              side:side + _BEV_CROP_WIDTH, :3]
            else:
                rgb_crop = np.asarray(
                    Image.fromarray(np.ascontiguousarray(rgb[..., :3], dtype=np.uint8))
                    .resize((_BEV_CROP_WIDTH, _BEV_CROP_HEIGHT),
                            Image.Resampling.BILINEAR), dtype=np.uint8)
        rgb_tensor = torch.from_numpy(
            np.ascontiguousarray(np.transpose(rgb_crop, (2, 0, 1)), dtype=np.float32)
        ).unsqueeze(0).to(device=device, dtype=torch.bfloat16)

        # BEV 点云分支：优先使用 6ch 预计算 BEV（训练侧同一份 bev_grid），
        # 缺失时退回旧的 1ch LiDAR 直方图，保证老客户端/老服务端行为不变。
        ivfc_grid = getattr(model_input, 'ivfc_bev_grid', None)
        if ivfc_grid is not None:
            bev_grid = np.ascontiguousarray(np.asarray(ivfc_grid), dtype=np.float32)
            if bev_grid.shape != IVFC_BEV_SHAPE:
                raise BackendUnavailable(
                    'ivfc_bev_grid shape mismatch: expected %s, got %s'
                    % (list(IVFC_BEV_SHAPE), list(bev_grid.shape)))
            bev_source = 'ivfc_bev_grid'
        else:
            lidar_bev = model_input.lidar_bev
            if lidar_bev is None:
                lidar_bev = np.zeros((1, 256, 256), dtype=np.float32)
            bev_grid = np.asarray(lidar_bev, dtype=np.float32)
            if bev_grid.ndim == 2:
                bev_grid = bev_grid[None, ...]
            bev_grid = np.ascontiguousarray(bev_grid, dtype=np.float32)
            bev_source = 'lidar_bev'
        lidar_tensor = torch.from_numpy(
            bev_grid
        ).unsqueeze(0).to(device=device, dtype=torch.bfloat16)

        # 测试/回放里的 torch 替身可能只提供 no_grad，甚至两者都没有；
        # 用可回退的上下文管理器，避免 mock 缺字段导致 infer 直接抛异常。
        infer_ctx = getattr(torch, 'inference_mode', None)
        if infer_ctx is None:
            infer_ctx = getattr(torch, 'no_grad', None)
        if infer_ctx is None:
            import contextlib
            infer_ctx = contextlib.nullcontext
        with infer_ctx():
            bev_out = runtime.bev_encoder(rgb=rgb_tensor, lidar_bev=lidar_tensor)
            bev_feature = bev_out['bev_feature']
            out = runtime.inferencer(
                image=pil_images,
                text=prompt,
                v_target_point=v_target,
                bev_encoder_feature=bev_feature,
                frame_idx=self.call_index,
            )

        if 'traj' not in out or 'route' not in out:
            raise BackendUnavailable(
                'AutoMoT output missing traj/route keys: %s' % sorted(out.keys()))
        traj = out['traj'][0].float().detach().cpu().numpy()
        route = out['route'][0].float().detach().cpu().numpy()
        traj = np.ascontiguousarray(traj, dtype=np.float32).reshape(-1, 2)[:6]
        route = np.ascontiguousarray(route, dtype=np.float32).reshape(-1, 2)[:20]
        decision = str(out.get('text', '') or '')

        # 调试开关：打印模型输出的未来轨迹点 / 路线点，排查“转向恒为 0”。
        if os.environ.get('IVFC_DEBUG_TRAJ', '0') == '1' \
                and self.call_index % 20 == 0:
            print('[debug_traj] frame=%d traj=%s route=%s decision=%s'
                  % (self.call_index,
                     [[round(float(x), 3), round(float(y), 3)] for x, y in traj],
                     [[round(float(x), 3), round(float(y), 3)] for x, y in route[:6]],
                     decision[:80]), flush=True)

        self.call_index += 1
        return TrajectoryPrediction(
            traj=traj,
            route=route,
            decision=decision,
            source=self.name,
            frame_idx=self.call_index - 1,
            timestamp=float(model_input.timestamp),
            ego_pose=tuple(float(v) for v in model_input.ego_pose),
            latency_s=float(time.perf_counter() - t0),
            meta={
                'prompt': prompt,
                'bev_shape': list(bev_grid.shape),
                'bev_source': bev_source,
                'bev_channel_names': list(model_input.bev_channel_names)
                if getattr(model_input, 'bev_channel_names', None) else None,
            },
        )

    # ------------------------------------------------------------------
    def close(self) -> None:
        """幂等释放模型引用与 CUDA 缓存（降级到 rule 时很重要）。"""
        if self._closed:
            return
        self._closed = True
        self.runtime = None
        try:
            import gc
            import torch
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
        except Exception:
            # 轻量镜像没有 torch 时直接跳过。
            pass


__all__ = ['AutomotBackend']
