# -*- coding: utf-8 -*-
"""纯几何规则后端。

这个后端不依赖 torch / transformers / 任何模型权重，只使用 NumPy 做
“沿 route 取点”的几何跟踪，保证在轻量算法镜像里也始终可用。它的输出
格式与 AutoMoT 完全一致，因此 policy / controller 不需要区分后端。

坐标约定
--------
``ModelInput.route_ego``、``TrajectoryPrediction.traj``、``route`` 均为
ego 系二维点 ``[forward, lateral]``。这里沿用 AutoMoT 官方
``inverse_conversion_2d`` 的旋转方式：

    local = R(yaw).T @ (world - ego_xy)

因此 lateral 的正方向与官方一致（CARLA 世界坐标的 +y 方向）。
"""
from __future__ import annotations

import math
import time
from typing import TYPE_CHECKING, Any

import numpy as np

from ..contracts import ModelInput, TrajectoryPrediction

if TYPE_CHECKING:  # 仅用于类型标注，避免运行时把 config 拉进来
    from ..config import ModelSettings

# 输出维度：AutoMoT route head 20 个点，waypoint head 6 个点。
_N_ROUTE = 20
_N_TRAJ = 6
_TRAJ_DT = 0.5                  # 秒
_MIN_SPEED = 1.5                # m/s，静止时也给出一点前向趋势
_MIN_ROUTE_LENGTH = 20.0        # m，route 太短时沿最后方向外推
_MAX_TARGET_SPEED = 8.0         # m/s，与 ControlSettings.max_speed 默认值一致
_MIN_TARGET_SPEED = 1.5
_LATERAL_ACCEL = 1.2            # m/s^2，曲率限速用的保守侧向加速度
_END_ZONE_M = 8.0               # 进入终点减速区的距离
_STOP_DISTANCE_M = 0.6          # 小于该距离直接输出零速轨迹
_MIN_CREEP_SPEED = 0.4          # 终点前的最低爬行速度，避免提前停死


def _as_points(values: Any) -> np.ndarray:
    """把任意输入整理成 (N, 2) float64 点列，并去掉 NaN / 重合点。"""
    if values is None:
        return np.zeros((0, 2), dtype=np.float64)

    try:
        arr = np.asarray(values, dtype=np.float64)
    except (TypeError, ValueError):
        return np.zeros((0, 2), dtype=np.float64)

    if arr.size == 0:
        return np.zeros((0, 2), dtype=np.float64)
    if arr.ndim == 1:
        if arr.size < 2:
            return np.zeros((0, 2), dtype=np.float64)
        arr = arr.reshape(1, -1)
    if arr.ndim != 2 or arr.shape[1] < 2:
        return np.zeros((0, 2), dtype=np.float64)

    arr = arr[:, :2]
    arr = arr[np.isfinite(arr).all(axis=1)]
    if len(arr) <= 1:
        return arr

    # 连续重复点会让弧长参数化为 0，先清理掉。
    keep = [0]
    for i in range(1, len(arr)):
        if np.linalg.norm(arr[i] - arr[keep[-1]]) > 1e-6:
            keep.append(i)
    return arr[keep]


def _prepend_origin(points: np.ndarray) -> np.ndarray:
    """如果 route 从 ego 前方开始，补一个 (0, 0)，避免轨迹起点被截断。"""
    if len(points) == 0:
        return points
    first = points[0]
    if first[0] > 0.1 and np.linalg.norm(first) > 0.5:
        return np.vstack((np.zeros((1, 2), dtype=np.float64), points))
    return points


def _seed_route(model_input: ModelInput) -> np.ndarray:
    """取得用于几何跟踪的 route；为空时用 target_point 造直线。"""
    route = _prepend_origin(_as_points(getattr(model_input, 'route_ego', None)))
    if len(route) >= 2:
        return route

    target = _as_points([getattr(model_input, 'target_point', None)])
    endpoint = None
    if len(target) >= 1:
        endpoint = target[0]
    elif len(route) == 1:
        endpoint = route[0]

    if endpoint is not None and np.linalg.norm(endpoint) > 0.5:
        return np.vstack((np.zeros((1, 2), dtype=np.float64),
                          endpoint.reshape(1, 2)))

    # target_point 也为空 / 与 ego 重合：默认朝正前方，给一条 20 m 直线。
    return np.array([[0.0, 0.0], [_MIN_ROUTE_LENGTH, 0.0]], dtype=np.float64)


def _arc_length(points: np.ndarray) -> np.ndarray:
    """返回每个点的累计弧长，shape (N,)。"""
    if len(points) == 0:
        return np.zeros((0,), dtype=np.float64)
    if len(points) == 1:
        return np.zeros((1,), dtype=np.float64)
    seg_len = np.linalg.norm(np.diff(points, axis=0), axis=1)
    return np.concatenate(([0.0], np.cumsum(seg_len)))


def _interpolate(points: np.ndarray, s: np.ndarray, queries: np.ndarray) -> np.ndarray:
    """按弧长 s 对折线做线性插值；越界时沿首/末段方向外推。"""
    queries = np.asarray(queries, dtype=np.float64).reshape(-1)
    if len(points) == 1:
        return np.repeat(points, len(queries), axis=0)

    idx = np.searchsorted(s, queries, side='right') - 1
    idx = np.clip(idx, 0, len(points) - 2)
    seg_len = np.maximum(s[idx + 1] - s[idx], 1e-9)
    t = (queries - s[idx]) / seg_len
    return points[idx] + t[:, None] * (points[idx + 1] - points[idx])


def _resample_route(points: np.ndarray, n: int = _N_ROUTE,
                    min_length: float = _MIN_ROUTE_LENGTH) -> np.ndarray:
    """把折线按弧长均分重采样为 n 个点；长度不足时沿最后方向外推。"""
    pts = _as_points(points)
    if len(pts) == 0:
        pts = np.array([[0.0, 0.0], [min_length, 0.0]], dtype=np.float64)
    elif len(pts) == 1:
        p = pts[0]
        if np.linalg.norm(p) < 0.5:
            pts = np.array([[0.0, 0.0], [min_length, 0.0]], dtype=np.float64)
        else:
            pts = np.vstack((np.zeros((1, 2), dtype=np.float64), p.reshape(1, 2)))

    s = _arc_length(pts)
    total = float(s[-1])
    if total < min_length:
        # 最后一段方向；sanitize 后不会出现零长度段。
        seg = np.diff(pts, axis=0)
        seg_len = np.linalg.norm(seg, axis=1)
        if len(seg_len) == 0 or seg_len[-1] < 1e-9:
            last_dir = np.array([1.0, 0.0], dtype=np.float64)
        else:
            last_dir = seg[-1] / seg_len[-1]
        pts = np.vstack((pts, pts[-1] + last_dir * (min_length - total)))
        s = np.concatenate((s, [min_length]))
        total = min_length

    queries = np.linspace(0.0, total, n, dtype=np.float64)
    return _interpolate(pts, s, queries)


def _sample_trajectory(route: np.ndarray, speed: float) -> np.ndarray:
    """按 0.5 s 间隔沿 route 取 6 个点；越界沿最后方向外推。"""
    s = _arc_length(route)
    v = max(float(speed), _MIN_SPEED)
    distances = v * _TRAJ_DT * np.arange(1, _N_TRAJ + 1, dtype=np.float64)
    return _interpolate(route, s, distances)


def _target_speed_from_route(route: np.ndarray) -> float:
    """按 route 曲率给一个保守目标速度，写入 meta 供 policy 参考。"""
    if len(route) < 3:
        return _MAX_TARGET_SPEED

    seg = np.diff(route, axis=0)
    seg_len = np.linalg.norm(seg, axis=1)
    valid = seg_len > 1e-6
    if valid.sum() < 2:
        return _MAX_TARGET_SPEED

    headings = np.arctan2(seg[valid, 1], seg[valid, 0])
    dtheta = np.diff(headings)
    dtheta = (dtheta + np.pi) % (2.0 * np.pi) - np.pi
    curvature = np.abs(dtheta) / np.maximum(seg_len[valid][1:], 1e-6)
    if curvature.size == 0:
        return _MAX_TARGET_SPEED

    # 用 90 分位而不是最大值，避免单个噪声点把速度压得过低。
    k = float(np.percentile(curvature, 90))
    if k < 1e-6:
        return _MAX_TARGET_SPEED
    v = math.sqrt(_LATERAL_ACCEL / k)
    return float(np.clip(v, _MIN_TARGET_SPEED, _MAX_TARGET_SPEED))


def _safe_float(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return default
    if not math.isfinite(out):
        return default
    return out


def _ego_pose(model_input: ModelInput) -> tuple[float, float, float]:
    pose = getattr(model_input, 'ego_pose', (0.0, 0.0, 0.0))
    try:
        vals = tuple(float(v) for v in pose)
    except (TypeError, ValueError):
        return (0.0, 0.0, 0.0)
    if len(vals) < 3:
        return (0.0, 0.0, 0.0)
    return (vals[0], vals[1], vals[2])


class RuleBackend:
    """沿 route 做纯几何跟踪的基线后端。"""

    name = 'rule'

    def __init__(self, settings: 'ModelSettings | None' = None) -> None:
        self.settings = settings
        self._loaded = False

    def load(self) -> None:
        # 规则后端没有权重，load 是显式的 no-op。
        self._loaded = True

    def infer(self, model_input: ModelInput) -> TrajectoryPrediction:
        t0 = time.perf_counter()

        speed = max(0.0, _safe_float(getattr(model_input, 'speed', 0.0), 0.0))
        route_src = _seed_route(model_input)
        route_out = _resample_route(route_src, _N_ROUTE, _MIN_ROUTE_LENGTH)
        # 轨迹点按“期望速度”而不是当前速度生成：控制器通过
        # norm(traj[1]-traj[0])*2 反推目标车速，因此这里必须给出巡航速度，
        # 否则静止时会一直把 1.5 m/s 当作目标，车辆几乎不加速。
        target_speed = _target_speed_from_route(route_out)
        traj = _sample_trajectory(route_src, target_speed)

        # 快到终点时减速停车：官方任务要求到达目的地后停稳，仅沿路线
        # 冲过终点会被判 task_failed。控制器通过 traj 前两点反推目标速度，
        # 因此终点附近要直接压低轨迹点间距。
        remaining = _safe_float(getattr(model_input, 'remaining_distance', 1e9), 1e9)
        if remaining < _END_ZONE_M:
            if remaining < _STOP_DISTANCE_M:
                traj = np.zeros((_N_TRAJ, 2), dtype=np.float64)
                target_speed = 0.0
            else:
                # 不把距离裁剪到 remaining：轨迹点间距是控制器反推目标速度
                # 的唯一依据，裁剪会让车在离终点 1.5m 处就提前停稳。
                v = max(_MIN_CREEP_SPEED, min(target_speed, remaining * 0.5))
                distances = v * _TRAJ_DT * np.arange(1, _N_TRAJ + 1, dtype=np.float64)
                traj = _interpolate(route_src, _arc_length(route_src), distances)
                target_speed = float(v)

        latency = time.perf_counter() - t0
        return TrajectoryPrediction(
            traj=np.asarray(traj, dtype=np.float32),
            route=np.asarray(route_out, dtype=np.float32),
            decision='rule',
            source=self.name,
            frame_idx=int(getattr(model_input, 'frame_idx', 0) or 0),
            timestamp=_safe_float(getattr(model_input, 'timestamp', 0.0), 0.0),
            ego_pose=_ego_pose(model_input),
            latency_s=float(latency),
            meta={
                'target_speed': float(target_speed),
                'route_length': float(_arc_length(route_out)[-1]) if len(route_out) else 0.0,
                'speed': float(speed),
            },
        )

    def close(self) -> None:
        # 幂等清理；规则后端没有资源需要释放。
        self._loaded = False
