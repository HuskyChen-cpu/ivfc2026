# -*- coding: utf-8 -*-
"""Shared data contracts for the IVFC 2026 agent framework.

Every module (sensors, BEV, model backends, controller, policy) codes against
these dataclasses.  They contain no torch dependency and can be imported by the
lightweight `python:3.10-slim` algorithm image.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Protocol, runtime_checkable

import numpy as np


# ---------------------------------------------------------------------------
# Sensor / observation layer
# ---------------------------------------------------------------------------
@dataclass
class SensorSample:
    """One decoded sensor sample from `request['sensors'][sensor_id]`."""

    sensor_id: str
    kind: str
    data: np.ndarray | None
    valid: bool
    frame_id: int
    timestamp: float
    age: float = 0.0
    stale: bool = False


@dataclass
class Observation:
    """A normalized view of one Step request.

    Cameras are RGB uint8 arrays with shape (H, W, 3).  The SDK sends BGRA;
    `sensors.py` is responsible for dropping alpha and reversing the channels.
    """

    frame_id: int
    simulation_time: float
    dt: float
    cameras: dict[str, np.ndarray] = field(default_factory=dict)
    lidar: np.ndarray | None = None          # (N, 4) x, y, z, intensity (sensor frame)
    radars: dict[str, np.ndarray] = field(default_factory=dict)  # (N, 4) depth, altitude, azimuth, velocity
    gps: np.ndarray | None = None            # (3,) lat, lon, alt
    imu: np.ndarray | None = None            # (7,) ax, ay, az, gx, gy, gz, compass
    speed: float = 0.0                       # m/s
    gps_valid: bool = False
    imu_valid: bool = False
    speed_valid: bool = False
    lidar_valid: bool = False
    task: dict[str, Any] = field(default_factory=dict)
    history_available: int = 0
    sensor_samples: dict[str, SensorSample] = field(default_factory=dict)
    stale: bool = False


@dataclass
class EgoState:
    """Fused ego state in the CARLA world frame (metres, radians)."""

    x: float
    y: float
    z: float
    yaw: float
    speed: float
    yaw_rate: float
    accel: float
    timestamp: float
    valid: bool
    route_index: int = 0
    route_s: float = 0.0
    gps: np.ndarray | None = None


# ---------------------------------------------------------------------------
# BEV layer
# ---------------------------------------------------------------------------
@dataclass
class BEVConfig:
    """LiDAR / radar bird's-eye-view grid.

    Defaults match the AutoMoT BEV encoder (`GlobalConfig`):
    +/-32 m, 4 px/m, 256x256, one LiDAR height channel.
    """

    min_x: float = -32.0
    max_x: float = 32.0
    min_y: float = -32.0
    max_y: float = 32.0
    pixels_per_meter: float = 4.0
    hist_max_per_pixel: int = 5
    split_height: float = 0.2
    # AutoMoT's `max_height_lidar` is 100 m, i.e. keep every LiDAR return.
    # The 2.2 m obstacle corridor is enforced separately by the safety monitor.
    max_height: float = 100.0
    use_ground_plane: bool = False
    radar_alpha: float = 0.0
    radar_channels: int = 1
    # IVFC 6ch 预计算 BEV 开关：由 ``IVFC_BEV_MODE=6ch`` 打开。
    # 默认 False，保持官方 1ch LiDAR 路径与现有行为完全一致。
    use_ivfc_bev: bool = False
    # 预计算 ``.pt`` 目录（离线闭环回放）；为空表示不读取 .pt。
    ivfc_bev_pt_dir: str = ''

    @property
    def width(self) -> int:
        return int(round((self.max_x - self.min_x) * self.pixels_per_meter))

    @property
    def height(self) -> int:
        return int(round((self.max_y - self.min_y) * self.pixels_per_meter))

    @property
    def channels(self) -> int:
        return 2 if self.use_ground_plane else 1


# ---------------------------------------------------------------------------
# Model layer
# ---------------------------------------------------------------------------
@dataclass
class ModelInput:
    """Everything a driving backend may consume for one inference call."""

    frame_idx: int
    timestamp: float
    rgb_sequence: list[np.ndarray] = field(default_factory=list)  # oldest -> newest, RGB uint8
    bev_rgb: np.ndarray | None = None       # current front RGB, full resolution (for BEV encoder)
    lidar_bev: np.ndarray | None = None     # (C, H, W) float32
    ego_features: np.ndarray | None = None  # (17,) float32, optional ego-status encoder input
    target_point: np.ndarray = field(default_factory=lambda: np.zeros(2, np.float32))
    next_target_point: np.ndarray = field(default_factory=lambda: np.zeros(2, np.float32))
    speed: float = 0.0
    route_ego: np.ndarray = field(default_factory=lambda: np.zeros((0, 2), np.float32))
    # 采集专用：官方 dense route 的世界坐标（x, y），PDM-Lite 建 planner 用。
    # 提交镜像里没有任何代码读它，不影响纯感知/控制路径。
    route_world: np.ndarray = field(default_factory=lambda: np.zeros((0, 2), np.float32))
    command: str = 'LANEFOLLOW'
    task: dict[str, Any] = field(default_factory=dict)
    ego_pose: tuple[float, float, float] = (0.0, 0.0, 0.0)  # world x, y, yaw
    remaining_distance: float = 1e9  # 到路线终点的剩余距离（米），用于终点停车
    # IVFC 6ch 预计算 BEV（相机 3 + LiDAR 1 + 雷达 2），与训练侧
    # ``precompute_automot_features.py`` 的 ``bev_grid`` 同布局。为 None 时
    # 后端退回旧的 ``lidar_bev`` 分支（向后兼容/灰度发布）。
    ivfc_bev_grid: np.ndarray | None = None  # (6,256,256) float32
    bev_channel_names: list[str] | None = None  # 与 ivfc_bev_grid 通道顺序一一对应


@dataclass
class TrajectoryPrediction:
    """Backend output, expressed in the ego frame at `ego_pose`."""

    traj: np.ndarray                       # (6, 2) cumulative [forward, right], 0.5 s spacing
    route: np.ndarray                      # (20, 2) [forward, right]
    decision: str = ''
    source: str = 'unknown'
    frame_idx: int = 0
    timestamp: float = 0.0
    ego_pose: tuple[float, float, float] = (0.0, 0.0, 0.0)  # world x, y, yaw
    latency_s: float = 0.0
    meta: dict[str, Any] = field(default_factory=dict)


@runtime_checkable
class DrivingBackend(Protocol):
    """Minimal interface implemented by rule / AutoMoT / future backends."""

    name: str

    def load(self) -> None:
        ...

    def infer(self, model_input: ModelInput) -> TrajectoryPrediction:
        ...

    def close(self) -> None:
        ...


class BackendUnavailable(RuntimeError):
    """Raised when an optional backend cannot be loaded; caller falls back."""


# ---------------------------------------------------------------------------
# Safety layer
# ---------------------------------------------------------------------------
@dataclass
class SafetyVerdict:
    ok: bool
    reason: str = ''
    override: dict[str, Any] | None = None
    degraded: bool = False
