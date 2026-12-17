# -*- coding: utf-8 -*-
"""官方 Step 请求的传感器解码与 RGB 帧缓冲。

SDK 通过 gRPC 传来的是 BGRA ``uint8`` 相机图、``float32`` 点云/雷达、
``float64`` GPS/IMU。这里把它们统一转成：

* 相机：RGB ``uint8``，形状 ``(H, W, 3)``；``front`` 保留全分辨率供 BEV
  encoder 使用，模型输入尺寸由 :class:`ObservationBuffer` 负责缩放。
* LiDAR：``(N, 4)``（传感器局部坐标 x,y,z,intensity）。
* Radar：``(N, 4)``（depth, altitude, azimuth, velocity；SDK 已翻转顺序）。
* GPS：``(3,)`` lat/lon/alt；IMU：``(7,)``；speed：标量 m/s。

所有解码失败都表现为 ``valid=False``，绝不抛异常中断 gRPC Step。
"""
from __future__ import annotations

from collections import deque
from typing import Any
import warnings

import numpy as np

from .contracts import Observation, SensorSample


# 官方仿真固定 20 Hz；Step 请求里的 simulation_dt 由 runtime 覆盖。
DEFAULT_DT = 0.05



def bgra_to_rgb(bgra: np.ndarray) -> np.ndarray:
    """把 SDK 的 BGRA 图转成 RGB。

    优先使用 PIL 的 ``BGRX`` raw 解码（在 C 层同时完成通道重排和去掉
    alpha），比 ``np.ascontiguousarray(bgra[..., 2::-1])`` 快约 2.5 倍；
    PIL 不可用时回退到 NumPy 切片。
    """
    arr = np.asarray(bgra)
    if arr.ndim != 3 or arr.shape[2] < 3:
        return np.zeros((max(1, arr.shape[0]), max(1, arr.shape[1]), 3), dtype=np.uint8)
    if arr.dtype != np.uint8:
        arr = arr.astype(np.uint8, copy=False)
    try:
        from PIL import Image
        if not arr.flags['C_CONTIGUOUS']:
            arr = np.ascontiguousarray(arr)
        height, width = arr.shape[:2]
        image = Image.frombuffer('RGB', (width, height), arr, 'raw', 'BGRX', 0, 1)
        return np.asarray(image, dtype=np.uint8)
    except Exception:
        return np.ascontiguousarray(arr[..., 2::-1])


def resize_rgb(rgb: np.ndarray, size: tuple[int, int]) -> np.ndarray:
    """把 RGB 图缩放到 ``size=(width, height)``。

    优先使用 PIL 的双线性插值；PIL 不可用时退化为 NumPy 最近邻。
    """
    image = np.asarray(rgb)
    if image.ndim != 3 or image.shape[2] < 3:
        return np.zeros((int(size[1]), int(size[0]), 3), dtype=np.uint8)
    width, height = max(1, int(size[0])), max(1, int(size[1]))
    try:
        from PIL import Image
        pil = Image.fromarray(np.ascontiguousarray(image[..., :3], dtype=np.uint8))
        resized = pil.resize((width, height), Image.Resampling.BILINEAR)
        return np.asarray(resized, dtype=np.uint8)
    except Exception:
        src_h, src_w = image.shape[:2]
        rows = np.linspace(0, src_h - 1, height).astype(np.int64)
        cols = np.linspace(0, src_w - 1, width).astype(np.int64)
        return np.ascontiguousarray(image[rows[:, None], cols[None, :], :3], dtype=np.uint8)


class SensorRegistry:
    """从 Reset 请求的 ``sensors`` 规格列表中建立 ID 索引。"""

    def __init__(self, specs: list[dict] | None = None):
        self.specs: dict[str, dict] = {}
        self.camera_ids: list[str] = []
        self.radar_ids: list[str] = []
        self.lidar_id: str | None = None
        self.gps_id: str | None = None
        self.imu_id: str | None = None
        self.speed_id: str | None = None
        for raw in specs or []:
            if not isinstance(raw, dict):
                continue
            sid = raw.get('id')
            if not sid:
                continue
            self.specs[sid] = raw
            kind = str(raw.get('type', ''))
            if 'camera' in kind:
                self.camera_ids.append(sid)
            elif 'radar' in kind:
                self.radar_ids.append(sid)
            elif 'lidar' in kind:
                self.lidar_id = sid
            elif 'gnss' in kind or 'gps' in kind:
                self.gps_id = sid
            elif 'imu' in kind:
                self.imu_id = sid
            elif 'speedometer' in kind:
                self.speed_id = sid


class ObservationBuffer:
    """按时间保存模型尺寸的 RGB 帧，供 UE 低频专家构造 4 帧序列。"""

    def __init__(self, model_image_size=(512, 256), max_frames: int = 64):
        self.size = (int(model_image_size[0]), int(model_image_size[1]))
        self.max_frames = max(1, int(max_frames))
        self._frames: deque[np.ndarray] = deque(maxlen=self.max_frames)
        # 最近一次选帧的状态；runtime 用它写 history_degraded 遥测。
        self.last_history_indices: tuple[int, ...] = ()
        self.last_history_requested: int = 0
        self.last_history_degraded: bool = False
        self._degraded_warned: bool = False

    def push(self, obs: Observation) -> None:
        rgb = None
        if isinstance(obs.cameras, dict):
            rgb = obs.cameras.get('front')
        if rgb is None:
            return
        self._frames.append(resize_rgb(rgb, self.size))

    def rgb_sequence(self, count: int = 4, stride: int = 10) -> list[np.ndarray]:
        """按训练侧 stride 选帧，时间从旧到新，默认 10 步（0.5 s）间隔。

        训练侧 ``precompute_automot_features.py`` 先 ``rows[::stride]`` 再取
        连续 ``count`` 帧，等价于从最新帧往回每隔 ``stride`` 步取一帧。
        缓存帧数足够时索引与训练完全一致；warmup 期官方最多只给 2 帧
        history，凑不齐训练窗口时保留最新可用真实帧（oldest→newest），并在
        **最旧一侧**用最旧真实帧重复填充到 count 帧（例如只有 2 帧时返回
        ``[f0, f0, f0, f1]``），保证 Base 模型输入恒为 count 帧且不会因缺帧
        瞎输出。降级状态写入 :attr:`last_history_degraded` 和一次 warning，
        由 runtime 记录遥测。
        """
        count = max(1, int(count))
        stride = max(1, int(stride))
        self.last_history_indices = ()
        self.last_history_requested = count
        self.last_history_degraded = False
        if not self._frames:
            return []
        frames = list(self._frames)
        newest = len(frames) - 1
        # 训练窗口：最新帧及之前 count-1 个 stride 间隔的真实帧。
        ideal = [newest - (count - 1 - i) * stride for i in range(count)]
        if ideal[0] >= 0:
            indices = [int(raw) for raw in ideal]
            self.last_history_indices = tuple(indices)
            self.last_history_degraded = len(set(indices)) < count
            if self.last_history_degraded and not self._degraded_warned:
                self._degraded_warned = True
                warnings.warn(
                    'IVFC history 降级：stride=%d 去重后只有 %d 个不同帧；'
                    '已用最旧帧补齐到 %d 帧，history_degraded=true。'
                    % (stride, len(set(indices)), count),
                    RuntimeWarning, stacklevel=2,
                )
            return [frames[i] for i in indices]

        # 时序不足：保留最新可用真实帧，在最旧一侧用最旧真实帧重复填充。
        # 例如只有 2 帧时返回 [f0, f0, f0, f1]，不会退化成 4 份当前帧。
        real_count = min(count, len(frames))
        real_indices = list(range(len(frames) - real_count, len(frames)))
        pad = count - real_count
        indices = [real_indices[0]] * pad + real_indices
        self.last_history_indices = tuple(indices)
        self.last_history_degraded = True
        if not self._degraded_warned:
            self._degraded_warned = True
            warnings.warn(
                'IVFC history 降级：需要 %d 帧、stride=%d，当前只有 %d 帧；'
                '保留 %d 个真实帧并在最旧侧重复最旧帧填充到 %d 帧，'
                'history_degraded=true。'
                % (count, stride, len(frames), real_count, count),
                RuntimeWarning, stacklevel=2,
            )
        return [frames[i] for i in indices]

    def clear(self) -> None:
        """清空缓存并复位选帧状态（新 episode 允许再次发出降级 warning）。"""
        self._frames.clear()
        self.last_history_indices = ()
        self.last_history_requested = 0
        self.last_history_degraded = False
        self._degraded_warned = False

    def __len__(self) -> int:
        return len(self._frames)


def _sample_field(sample: Any, key: str, default: Any = None) -> Any:
    if isinstance(sample, dict):
        return sample.get(key, default)
    return getattr(sample, key, default)


def _norm_array(value: Any, shape: tuple[int, ...] | None = None, dtype=None):
    """转成合法 ndarray；形状不符或非有限时返回 ``None``。"""
    if value is None:
        return None
    try:
        arr = np.asarray(value)
    except Exception:
        return None
    if dtype is not None:
        try:
            arr = arr.astype(dtype, copy=False)
        except (TypeError, ValueError):
            return None
    if shape is not None and tuple(arr.shape) != tuple(shape):
        return None
    if arr.dtype.kind == 'f' and arr.size and not np.all(np.isfinite(arr)):
        arr = np.nan_to_num(arr, nan=0.0, posinf=0.0, neginf=0.0)
    return arr


def decode_observation(
    request: dict,
    registry: SensorRegistry,
    settings,
) -> Observation:
    """把一个 Step 请求解码成 :class:`Observation`。"""
    sim_time = float(request.get('simulation_time', 0.0) or 0.0)
    frame_id = int(request.get('frame_id', 0) or 0)
    obs = Observation(
        frame_id=frame_id,
        simulation_time=sim_time,
        dt=DEFAULT_DT,
        task=request.get('task') or {},
        history_available=int(request.get('history_available', 0) or 0),
    )
    raw_sensors = request.get('sensors') or {}
    if not isinstance(raw_sensors, dict):
        return obs

    max_age = float(getattr(settings, 'max_sensor_age', 0.5) or 0.5)

    def _decode_one(sid: str, kind: str):
        sample = raw_sensors.get(sid)
        if sample is None:
            obs.sensor_samples[sid] = SensorSample(sid, kind, None, False, frame_id, sim_time)
            return None
        valid = bool(_sample_field(sample, 'valid', False))
        sfid = int(_sample_field(sample, 'frame_id', frame_id) or 0)
        stamp_raw = _sample_field(sample, 'timestamp', None)
        if stamp_raw is None:
            # 回退：用 delivery_frame_id 与源 frame_id 的差推算延迟。
            stamp = float(sim_time)
            delivery_fid = _sample_field(sample, 'delivery_frame_id', None)
            if delivery_fid is not None and sfid > 0:
                try:
                    age_frames = max(0, int(delivery_fid) - sfid)
                    stamp = float(sim_time) - age_frames * DEFAULT_DT
                except (TypeError, ValueError):
                    pass
        else:
            stamp = float(stamp_raw or 0.0)
        age = max(0.0, float(sim_time) - stamp)
        flagged_stale = bool(_sample_field(sample, 'stale', False))
        sample_stale = flagged_stale or age > max_age
        data = _sample_field(sample, 'data', None)
        if not valid or data is None:
            obs.sensor_samples[sid] = SensorSample(
                sid, kind, None, False, sfid, stamp, age, sample_stale)
            return None
        if sample_stale:
            obs.stale = True
        obs.sensor_samples[sid] = SensorSample(
            sid, kind, data, True, sfid, stamp, age, sample_stale)
        return data

    # 相机：BGRA -> RGB，front 保留全分辨率。
    for sid in getattr(settings, 'camera_ids', ()) or ():
        if sid not in registry.camera_ids:
            continue
        data = _decode_one(sid, 'camera')
        if data is None:
            continue
        image = _norm_array(data, dtype=np.uint8)
        if image is None or image.ndim != 3 or image.shape[2] < 4 \
                or image.shape[0] < 16 or image.shape[1] < 16:
            sample = obs.sensor_samples.get(sid)
            if sample is not None:
                obs.sensor_samples[sid] = SensorSample(
                    sid, 'camera', None, False, sample.frame_id, sample.timestamp)
            continue
        obs.cameras[sid] = bgra_to_rgb(image)

    # LiDAR。
    if registry.lidar_id:
        data = _decode_one(registry.lidar_id, 'lidar')
        lidar = _norm_array(data, dtype=np.float32)
        if lidar is not None and lidar.ndim == 2 and lidar.shape[1] >= 3:
            obs.lidar = lidar
            obs.lidar_valid = True

    # 雷达。
    for sid in getattr(settings, 'radar_ids', ()) or ():
        if sid not in registry.radar_ids:
            continue
        data = _decode_one(sid, 'radar')
        radar = _norm_array(data, dtype=np.float32)
        if radar is not None and radar.ndim == 2 and radar.shape[1] >= 4:
            obs.radars[sid] = radar

    # GPS。
    if registry.gps_id:
        data = _decode_one(registry.gps_id, 'gps')
        gps = _norm_array(data, dtype=np.float64)
        if gps is not None and gps.size >= 2:
            obs.gps = gps.reshape(-1)[:3]
            sample = obs.sensor_samples.get(registry.gps_id)
            age = sim_time - sample.timestamp if sample is not None else 0.0
            obs.gps_valid = age <= float(getattr(settings, 'max_gps_age', 1.0) or 1.0)

    # IMU。
    if registry.imu_id:
        data = _decode_one(registry.imu_id, 'imu')
        imu = _norm_array(data, dtype=np.float64)
        if imu is not None and imu.size >= 7:
            obs.imu = imu.reshape(-1)[:7]
            obs.imu_valid = True

    # 速度（SDK 的 speed 为长度 1 的 m/s 数组）。
    if registry.speed_id:
        data = _decode_one(registry.speed_id, 'speed')
        speed = _norm_array(data, dtype=np.float64)
        if speed is not None and speed.size >= 1:
            value = float(speed.reshape(-1)[0])
            if np.isfinite(value):
                obs.speed = max(0.0, value)
                obs.speed_valid = True
    return obs


def decode_history_rgb(
    request: dict,
    registry: SensorRegistry,
    settings,
) -> list[tuple[int, float, np.ndarray]]:
    """从 ``request['history']`` 解码 front 相机，返回 ``[(frame, ts, rgb)]``。

    官方约定 ``oldest_to_newest``；同时兼容单帧里直接是 ``sensors`` 字典的
    写法，以及 ``history`` 为空（check-only）的情形。
    """
    front_id = 'front' if 'front' in registry.camera_ids else (
        registry.camera_ids[0] if registry.camera_ids else None)
    if front_id is None:
        return []
    size = (int(getattr(settings, 'model_image_size', (512, 256))[0]),
            int(getattr(settings, 'model_image_size', (512, 256))[1]))
    out: list[tuple[int, float, np.ndarray]] = []
    history = request.get('history') or []
    if not isinstance(history, list):
        return out
    for entry in history:
        if not isinstance(entry, dict):
            continue
        sensors = entry.get('sensors', entry)
        if not isinstance(sensors, dict):
            continue
        sample = sensors.get(front_id)
        if sample is None:
            continue
        if isinstance(sample, dict) and not sample.get('valid', False):
            continue
        data = _sample_field(sample, 'data', None)
        image = _norm_array(data, dtype=np.uint8)
        if image is None or image.ndim != 3 or image.shape[2] < 4:
            continue
        rgb = bgra_to_rgb(image)
        fid = int(_sample_field(sample, 'frame_id', entry.get('frame_id', 0)) or 0)
        ts = float(_sample_field(sample, 'timestamp', entry.get('simulation_time', 0.0)) or 0.0)
        out.append((fid, ts, resize_rgb(rgb, size)))
    return out


__all__ = [
    'SensorRegistry', 'ObservationBuffer', 'bgra_to_rgb', 'resize_rgb',
    'decode_observation', 'decode_history_rgb',
]
