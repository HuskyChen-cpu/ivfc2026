# -*- coding: utf-8 -*-
"""官方 MOTAgent UKF 的无依赖 NumPy 实现（P0-2 回补件，尚未接入 runtime）。

状态 ``[x, y, yaw, speed]``，观测同维度（GPS→CARLA xy、罗盘 yaw、速度计 speed）。
运动学参数与 ``review_code/automot_official_agent/leaderboard/team_code/ukf_utils.py``
逐值一致；角度均值/残差用 atan2(Σw sin, Σw cos) 与 [-π,π] 归一化，
避免 yaw 跨 ±π 时协方差爆炸。模块只依赖 numpy，可在轻量算法镜像中使用。
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any

import numpy as np

# 官方自行车模型参数（World on Rails 调校值）
_FRONT_WB = -0.090769015
_REAR_WB = 1.4178275
_STEER_GAIN = 0.36848336
_BRAKE_ACCEL = -4.952399
_THROTTLE_ACCEL = 0.5633837


def normalize_angle(x: float) -> float:
    """把弧度角归一到 (-π, π]（与官方 normalize_angle 同语义）。"""
    value = float(x) % (2.0 * math.pi)
    return value - 2.0 * math.pi if value > math.pi else value


def bicycle_model_forward(
    x: np.ndarray, dt: float, steer: float, throttle: float, brake: bool
) -> np.ndarray:
    """运动学自行车模型；speed 用 Fast-ReLU 防止倒退。"""
    state = np.asarray(x, dtype=float).reshape(4)
    px, py, yaw, speed = state
    accel = _BRAKE_ACCEL if brake else _THROTTLE_ACCEL * float(throttle)
    wheel = _STEER_GAIN * float(steer)
    beta = math.atan(_REAR_WB / (_FRONT_WB + _REAR_WB) * math.tan(wheel))
    return np.array([
        px + speed * math.cos(yaw + beta) * dt,
        py + speed * math.sin(yaw + beta) * dt,
        yaw + speed / _REAR_WB * math.sin(beta) * dt,
        max(0.0, speed + accel * dt),
    ], dtype=float)


def state_mean(states: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """加权均值；yaw 分量用 sin/cos 平均，避免角度回绕。"""
    arr = np.asarray(states, dtype=float)
    wm = np.asarray(weights, dtype=float).reshape(-1)
    mean = np.zeros(4, dtype=float)
    mean[0] = float(np.dot(arr[:, 0], wm))
    mean[1] = float(np.dot(arr[:, 1], wm))
    mean[2] = math.atan2(float(np.dot(np.sin(arr[:, 2]), wm)),
                         float(np.dot(np.cos(arr[:, 2]), wm)))
    mean[3] = float(np.dot(arr[:, 3], wm))
    return mean


def residual(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """状态/观测残差；角度分量归一到 [-π, π]。"""
    out = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    out[2] = normalize_angle(out[2])
    return out


def state_mean_6d(states: np.ndarray, weights: np.ndarray) -> np.ndarray:
    """6D 加权均值；yaw 在索引 2，偏置分量线性平均。"""
    arr = np.asarray(states, dtype=float)
    wm = np.asarray(weights, dtype=float).reshape(-1)
    mean = np.zeros(6, dtype=float)
    mean[0] = float(np.dot(arr[:, 0], wm))
    mean[1] = float(np.dot(arr[:, 1], wm))
    mean[2] = math.atan2(float(np.dot(np.sin(arr[:, 2]), wm)),
                         float(np.dot(np.cos(arr[:, 2]), wm)))
    mean[3] = float(np.dot(arr[:, 3], wm))
    mean[4] = float(np.dot(arr[:, 4], wm))
    mean[5] = float(np.dot(arr[:, 5], wm))
    return mean


def residual_6d(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """6D 残差；只归一化 yaw。"""
    out = np.asarray(a, dtype=float) - np.asarray(b, dtype=float)
    out[2] = normalize_angle(out[2])
    return out


@dataclass
class UKF4D:
    """Merwe 缩放无迹卡尔曼滤波（4 维状态、4 维观测、线性观测方程）。"""

    dt: float = 0.05
    alpha: float = 1e-5
    beta: float = 2.0
    kappa: float = 0.0
    x: np.ndarray = field(default_factory=lambda: np.zeros(4))
    P: np.ndarray = field(default_factory=lambda: np.diag([0.5, 0.5, 1e-6, 1e-6]))
    Q: np.ndarray = field(default_factory=lambda: np.diag([1e-4, 1e-4, 1e-3, 1e-3]))
    R: np.ndarray = field(default_factory=lambda: np.diag([0.5, 0.5, 1e-15, 1e-15]))
    R_map: float = 0.09
    last_map_innovation: float = field(default=0.0, init=False)
    last_map_mahalanobis: float = field(default=0.0, init=False)
    last_map_used: bool = field(default=False, init=False)
    _w: tuple[np.ndarray, np.ndarray] | None = field(default=None, init=False, repr=False)
    initialized: bool = field(default=False, init=False)

    def __post_init__(self) -> None:
        self.x = np.asarray(self.x, dtype=float).reshape(4).copy()
        self.P = np.asarray(self.P, dtype=float).reshape(4, 4).copy()
        self.Q = np.asarray(self.Q, dtype=float).reshape(4, 4).copy()
        self.R = np.asarray(self.R, dtype=float).reshape(4, 4).copy()
        n = 4
        lam = self.alpha ** 2 * (n + self.kappa) - n
        wm = np.full(2 * n + 1, 1.0 / (2.0 * (n + lam)), dtype=float)
        wc = wm.copy()
        wm[0] = lam / (n + lam)
        wc[0] = wm[0] + 1.0 - self.alpha ** 2 + self.beta
        self._w = (wm, wc)
        self._lambda = lam

    def initialize(self, z: Any) -> None:
        """用第一次观测初始化状态（官方做法：P0 与 R 暂用先验）。"""
        self.x = np.asarray(z, dtype=float).reshape(4).copy()
        self.x[2] = normalize_angle(self.x[2])
        self.initialized = True

    def _sigma_points(self) -> np.ndarray:
        """生成 2n+1 个 sigma 点：列向量为状态扰动。"""
        scale = (4.0 + self._lambda) * self.P
        try:
            sqrt = np.linalg.cholesky(scale + 1e-18 * np.eye(4))
        except np.linalg.LinAlgError:
            vals, vecs = np.linalg.eigh(scale)
            sqrt = vecs @ np.diag(np.sqrt(np.maximum(vals, 0.0))) @ vecs.T
        pts = [self.x]
        for col in sqrt.T:
            pts.append(self.x + col)
            pts.append(self.x - col)
        return np.stack(pts, axis=0)

    def predict(self, control: Any = None) -> None:
        """用上一帧控制量做自行车模型预测并更新协方差。"""
        if not self.initialized:
            return
        steer, throttle, brake = 0.0, 0.0, False
        if control is not None:
            if isinstance(control, dict):
                steer = float(control.get('steer', 0.0))
                throttle = float(control.get('throttle', 0.0))
                brake = bool(control.get('brake', False))
            else:
                steer, throttle, brake = float(control[0]), float(control[1]), bool(control[2])
        wm, wc = self._w  # type: ignore[misc]
        sigmas = self._sigma_points()
        propagated = np.stack(
            [bicycle_model_forward(s, self.dt, steer, throttle, brake) for s in sigmas]
        )
        mean = state_mean(propagated, wm)
        centered = np.stack([residual(s, mean) for s in propagated])
        self.P = (centered * wc[:, None]).T @ centered + self.Q
        self.x = mean

    def update(self, z: Any) -> None:
        """用 GPS/罗盘/速度计观测做线性量测更新。"""
        if not self.initialized:
            return
        z = np.asarray(z, dtype=float).reshape(4).copy()
        z[2] = normalize_angle(z[2])
        wm, wc = self._w  # type: ignore[misc]
        sigmas = self._sigma_points()
        zmean = state_mean(sigmas, wm)
        dz = np.stack([residual(s, zmean) for s in sigmas])
        Pzz = (dz * wc[:, None]).T @ dz + self.R
        dx = np.stack([residual(s, self.x) for s in sigmas])
        Pxz = (dx * wc[:, None]).T @ dz
        try:
            gain = np.linalg.solve(Pzz.T, Pxz.T).T
        except np.linalg.LinAlgError:
            gain = (np.linalg.pinv(Pzz.T) @ Pxz.T).T
        innovation = residual(z, zmean)
        self.x = self.x + gain @ innovation
        self.x[2] = normalize_angle(self.x[2])
        self.P = self.P - gain @ Pzz @ gain.T
        self.P = 0.5 * (self.P + self.P.T)

    def update_map(self, map_fn, z: float = 0.0,
                   r: float | None = None,
                   gate_chi2: float | None = None,
                   inflate: float = 10.0) -> float | None:
        """4D 标量地图观测；无偏置状态，仅把 x/y 拉向路线。"""
        if not self.initialized:
            return None
        wm, wc = self._w  # type: ignore[misc]
        sigmas = self._sigma_points()
        zpts = np.asarray([map_fn(s) for s in sigmas], dtype=float)
        if not np.all(np.isfinite(zpts)):
            self.last_map_used = False
            return None
        zmean = float(np.dot(zpts, wm))
        dx = np.stack([residual(s, self.x) for s in sigmas])
        innovation = float(z) - zmean

        def _solve(r_val):
            pzz = float(np.dot(wc, (zpts - zmean) ** 2)) + float(r_val)
            pxz = (dx * (wc * (zpts - zmean))[:, None]).sum(axis=0)
            gain = pxz / max(pzz, 1e-12)
            d2 = innovation * innovation / max(pzz, 1e-12)
            return pzz, gain, d2

        r_val = self.R_map if r is None else float(r)
        pzz, gain, d2 = _solve(r_val)
        if gate_chi2 is not None and d2 > float(gate_chi2):
            pzz, gain, d2 = _solve(r_val * float(inflate))
        self.x = self.x + gain * innovation
        self.x[2] = normalize_angle(self.x[2])
        self.P = self.P - np.outer(gain, gain) * pzz
        self.P = 0.5 * (self.P + self.P.T)
        self.last_map_innovation = innovation
        self.last_map_mahalanobis = d2
        self.last_map_used = True
        return d2


@dataclass
class UKF6D:
    """6D UKF：``[x, y, yaw, speed, b_x, b_y]``。

    ``b_x/b_y`` 是 GPS 位置偏置（世界系，慢变随机游走）。没有地图/车道
    绝对观测时，位置与偏置不可观测；配合 :meth:`update_map` 的路线横向
    约束后，偏置可由“GPS 说偏了、地图说在车道内”的残差估计出来。
    """

    dt: float = 0.05
    alpha: float = 1e-5
    beta: float = 2.0
    kappa: float = 0.0
    x: np.ndarray = field(default_factory=lambda: np.zeros(6))
    P: np.ndarray = field(
        default_factory=lambda: np.diag([0.5, 0.5, 1e-6, 1e-6, 1.0, 1.0]))
    Q: np.ndarray = field(
        default_factory=lambda: np.diag([1e-4, 1e-4, 1e-3, 1e-3, 1e-4, 1e-4]))
    R_gps: np.ndarray = field(
        default_factory=lambda: np.diag([0.5, 0.5, 1e-15, 1e-15]))
    R_map: float = 0.09
    initialized: bool = field(default=False, init=False)
    last_gps_innovation: np.ndarray = field(
        default_factory=lambda: np.zeros(4), init=False)
    last_gps_mahalanobis: float = field(default=0.0, init=False)
    last_gps_gated: bool = field(default=False, init=False)
    last_map_innovation: float = field(default=0.0, init=False)
    last_map_mahalanobis: float = field(default=0.0, init=False)
    last_map_used: bool = field(default=False, init=False)
    _w: tuple[np.ndarray, np.ndarray] | None = field(
        default=None, init=False, repr=False)
    _lambda: float = field(default=0.0, init=False, repr=False)

    def __post_init__(self) -> None:
        self.x = np.asarray(self.x, dtype=float).reshape(6).copy()
        self.P = np.asarray(self.P, dtype=float).reshape(6, 6).copy()
        self.Q = np.asarray(self.Q, dtype=float).reshape(6, 6).copy()
        self.R_gps = np.asarray(self.R_gps, dtype=float).reshape(4, 4).copy()
        n = 6
        lam = self.alpha ** 2 * (n + self.kappa) - n
        wm = np.full(2 * n + 1, 1.0 / (2.0 * (n + lam)), dtype=float)
        wc = wm.copy()
        wm[0] = lam / (n + lam)
        wc[0] = wm[0] + 1.0 - self.alpha ** 2 + self.beta
        self._w = (wm, wc)
        self._lambda = lam

    def initialize(self, z: Any) -> None:
        """用第一次 GPS/罗盘/速度观测初始化；偏置先验为 0。"""
        self.x = np.zeros(6, dtype=float)
        self.x[:4] = np.asarray(z, dtype=float).reshape(4)
        self.x[2] = normalize_angle(self.x[2])
        self.initialized = True

    def _sigma_points(self) -> np.ndarray:
        wm, _ = self._w  # type: ignore[misc]
        n = 6
        scale = (n + self._lambda) * self.P
        try:
            sqrt = np.linalg.cholesky(scale + 1e-18 * np.eye(n))
        except np.linalg.LinAlgError:
            vals, vecs = np.linalg.eigh(scale)
            sqrt = vecs @ np.diag(np.sqrt(np.maximum(vals, 0.0))) @ vecs.T
        pts = [self.x]
        for col in sqrt.T:
            pts.append(self.x + col)
            pts.append(self.x - col)
        return np.stack(pts, axis=0)

    def _process(self, state: np.ndarray, control: Any) -> np.ndarray:
        steer, throttle, brake = 0.0, 0.0, False
        if control is not None:
            if isinstance(control, dict):
                steer = float(control.get('steer', 0.0))
                throttle = float(control.get('throttle', 0.0))
                brake = bool(control.get('brake', False))
            else:
                steer, throttle, brake = (
                    float(control[0]), float(control[1]), bool(control[2]))
        base = bicycle_model_forward(
            state[:4], self.dt, steer, throttle, brake)
        return np.array([
            base[0], base[1], base[2], base[3], state[4], state[5],
        ], dtype=float)

    def predict(self, control: Any = None) -> None:
        if not self.initialized:
            return
        wm, wc = self._w  # type: ignore[misc]
        sigmas = self._sigma_points()
        propagated = np.stack([self._process(s, control) for s in sigmas])
        mean = state_mean_6d(propagated, wm)
        centered = np.stack([residual_6d(s, mean) for s in propagated])
        self.P = (centered * wc[:, None]).T @ centered + self.Q
        self.x = mean

    def update_gps(self, z: Any, gate_chi2: float | None = None,
                   inflate: float = 10.0) -> float:
        """GPS/罗盘/速度更新；``h(s)=[x+b_x, y+b_y, yaw, speed]``。

        返回马氏距离；超过 ``gate_chi2`` 时膨胀 R（自适应抗野值）。
        """
        if not self.initialized:
            return 0.0
        z = np.asarray(z, dtype=float).reshape(4).copy()
        z[2] = normalize_angle(z[2])
        wm, wc = self._w  # type: ignore[misc]
        sigmas = self._sigma_points()
        zpts = np.stack([
            np.array([s[0] + s[4], s[1] + s[5], s[2], s[3]])
            for s in sigmas
        ])
        zmean = state_mean(zpts, wm)
        dz = np.stack([residual(s, zmean) for s in zpts])
        dx = np.stack([residual_6d(s, self.x) for s in sigmas])
        innovation = residual(z, zmean)

        def _solve(r_mat):
            pzz = (dz * wc[:, None]).T @ dz + r_mat
            pxx = (dx * wc[:, None]).T @ dz
            try:
                gain = np.linalg.solve(pzz.T, pxx.T).T
            except np.linalg.LinAlgError:
                gain = (np.linalg.pinv(pzz.T) @ pxx.T).T
            try:
                d2 = float(innovation @ np.linalg.solve(pzz, innovation))
            except np.linalg.LinAlgError:
                d2 = float(innovation @ np.linalg.pinv(pzz) @ innovation)
            return pzz, gain, d2

        pzz, gain, d2 = _solve(self.R_gps)
        gated = bool(gate_chi2 is not None and d2 > float(gate_chi2))
        if gated:
            pzz, gain, d2 = _solve(self.R_gps * float(inflate))
        self.x = self.x + gain @ innovation
        self.x[2] = normalize_angle(self.x[2])
        self.P = self.P - gain @ pzz @ gain.T
        self.P = 0.5 * (self.P + self.P.T)
        self.last_gps_innovation = innovation
        self.last_gps_mahalanobis = d2
        self.last_gps_gated = gated
        return d2

    def update_map(self, map_fn, z: float = 0.0,
                   r: float | None = None,
                   gate_chi2: float | None = None,
                   inflate: float = 10.0) -> float | None:
        """标量地图匹配观测：``map_fn(state)`` 返回路线横向偏移。

        期望车辆在车道中心时偏移为 0；``map_fn`` 返回 NaN 表示该帧
        无有效地图约束（无投影/非 LANEFOLLOW/偏移过大），跳过更新。
        """
        if not self.initialized:
            return None
        wm, wc = self._w  # type: ignore[misc]
        sigmas = self._sigma_points()
        zpts = np.asarray([map_fn(s) for s in sigmas], dtype=float)
        if not np.all(np.isfinite(zpts)):
            self.last_map_used = False
            return None
        zmean = float(np.dot(zpts, wm))
        dx = np.stack([residual_6d(s, self.x) for s in sigmas])
        innovation = float(z) - zmean

        def _solve(r_val):
            pzz = float(np.dot(wc, (zpts - zmean) ** 2)) + float(r_val)
            pxz = (dx * (wc * (zpts - zmean))[:, None]).sum(axis=0)
            gain = pxz / max(pzz, 1e-12)
            d2 = innovation * innovation / max(pzz, 1e-12)
            return pzz, gain, d2

        r_val = self.R_map if r is None else float(r)
        pzz, gain, d2 = _solve(r_val)
        gated = bool(gate_chi2 is not None and d2 > float(gate_chi2))
        if gated:
            pzz, gain, d2 = _solve(r_val * float(inflate))
        self.x = self.x + gain * innovation
        self.x[2] = normalize_angle(self.x[2])
        self.P = self.P - np.outer(gain, gain) * pzz
        self.P = 0.5 * (self.P + self.P.T)
        self.last_map_innovation = innovation
        self.last_map_mahalanobis = d2
        self.last_map_used = True
        return d2


__all__ = [
    'UKF4D', 'UKF6D', 'normalize_angle', 'bicycle_model_forward',
    'state_mean', 'residual', 'state_mean_6d', 'residual_6d',
]
