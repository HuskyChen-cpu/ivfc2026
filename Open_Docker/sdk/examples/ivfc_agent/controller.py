# -*- coding: utf-8 -*-
"""轨迹跟踪控制器。

输入轨迹统一使用 ego 坐标系 ``[forward, lateral]``。``lateral`` 的正方向
与官方 ``inverse_conversion_2d`` 一致，即 CARLA 世界坐标的 ``+y``（车辆
右侧），因此 ``steer > 0`` 对应向右打方向。

横向控制：
    1. 把 route 按弧长线性插值到 0.1 m；
    2. 根据当前速度计算前视距离，取前视点；
    3. ``heading_error = atan2(y, x)``，再用带积分限幅和微分低通的 PID
       计算转向。

纵向控制：
    1. 由预测轨迹前两个点（间隔 0.5 s）估计目标速度；
    2. 速度误差经过 P/PI 与死区后给出油门或刹车；
    3. 油门、刹车分别按 ``max_accel`` / ``max_decel`` 做斜率限制。

本模块只依赖 numpy 与标准库，不导入 torch。
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np

from .config import ControlSettings


# 控制器输出必须且只能包含这五个字段。
CONTROL_KEYS = ('throttle', 'brake', 'steer', 'reverse', 'hand_brake')

# route 插值步长（米）。
_ROUTE_STEP_M = 0.1
# 微分项低通时间常数（秒）。
_DERIVATIVE_TAU_S = 0.20
# 前视点缺失或退化时使用的默认值。
_EPS = 1e-6


def _finite_float(value: Any, default: float = 0.0) -> float:
    """把任意输入转成有限 float；失败或 NaN/Inf 时返回 default。"""
    try:
        out = float(value)
    except (TypeError, ValueError):
        return float(default)
    if not math.isfinite(out):
        return float(default)
    return out


def _clip(value: float, low: float, high: float) -> float:
    return float(min(max(value, low), high))


def make_stop_control() -> dict:
    """返回一组“全刹车”控制量，用作 warmup / 异常兜底。"""
    return {
        'throttle': 0.0,
        'brake': 1.0,
        'steer': 0.0,
        'reverse': False,
        'hand_brake': False,
    }


def sanitize_control(control: Any) -> dict:
    """把任意控制字典规整成官方要求的五字段格式。

    - 缺失字段使用安全默认值；
    - 数值字段强制转成 Python ``float`` 并裁剪到合法范围；
    - 非有限值按保守策略处理（brake 视为 1，其余视为 0）；
    - ``reverse`` / ``hand_brake`` 强制为 Python ``bool``。
    """
    if not isinstance(control, dict):
        return make_stop_control()

    throttle = _finite_float(control.get('throttle', 0.0), 0.0)
    # brake 字段存在但为 NaN/Inf 时按最大刹车处理；字段缺失时按 0 处理。
    brake_default = 0.0 if 'brake' not in control else 1.0
    brake = _finite_float(control.get('brake', 0.0), brake_default)
    steer = _finite_float(control.get('steer', 0.0), 0.0)

    return {
        'throttle': _clip(throttle, 0.0, 1.0),
        'brake': _clip(brake, 0.0, 1.0),
        'steer': _clip(steer, -1.0, 1.0),
        'reverse': bool(control.get('reverse', False)),
        'hand_brake': bool(control.get('hand_brake', False)),
    }


def _as_points(array: Any) -> np.ndarray:
    """转成 (N, 2) float64 点集，过滤非有限行与非法形状。"""
    if array is None:
        return np.zeros((0, 2), dtype=np.float64)
    try:
        points = np.asarray(array, dtype=np.float64)
    except (TypeError, ValueError):
        return np.zeros((0, 2), dtype=np.float64)
    if points.ndim != 2 or points.shape[1] < 2:
        return np.zeros((0, 2), dtype=np.float64)
    points = points[:, :2]
    if points.shape[0] == 0:
        return points
    finite = np.all(np.isfinite(points), axis=1)
    return points[finite]


def estimate_traj_speed(traj: Any, step_s: float = 0.5) -> float:
    """从 6 个 temporal waypoints 还原目标速度（m/s）。

    AutoMoT AE 的 6 个点按 0.5 s 间隔输出。对齐官方 ``control_pid`` 的
    ``|traj[1]-traj[0]| * 2``（即前两点间距 / 0.5s）估计口径。

    防抖兜底：首点间距易被模型抖动/缓存跨帧变换污染（实测 0.02~2.0 m
    波动）。若两点法结果明显低于全序列中位数（< 0.5 倍）或低于 0.1 m/s，
    则退回中位数，避免一次异常把 desired_speed 拉到 0 触发紧急刹车。
    后端与控制器共用本函数，保证两处对 temporal traj 的解释一致。
    """
    pts = _as_points(traj)
    if pts.shape[0] < 2:
        return 0.0
    dt = _finite_float(step_s, 0.5)
    if dt <= 0.0:
        dt = 0.5
    dists = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    dists = dists[np.isfinite(dists) & (dists > 0.0)]
    if dists.size == 0:
        return 0.0
    official_speed = float(dists[0]) / dt
    median_speed = float(np.median(dists)) / dt
    if official_speed < 0.1 or official_speed < 0.5 * median_speed:
        return median_speed
    return official_speed


def interpolate_route(route: np.ndarray, step: float = _ROUTE_STEP_M) -> np.ndarray:
    """按弧长把 route 线性插值成间距约 ``step`` 米的点列。

    - 自动去掉相邻重复点；
    - 若 route 第一个点不在自车原点，则补一个 ``(0, 0)``；
    - 最大生成 20000 个点（2 km），避免异常输入耗尽内存。
    """
    points = _as_points(route)
    if points.shape[0] == 0:
        return points
    if not math.isfinite(step) or step <= 0.0:
        step = _ROUTE_STEP_M

    # 去掉相邻重复点，否则累计弧长会出现零长度区间。
    keep = [0]
    for idx in range(1, points.shape[0]):
        if float(np.linalg.norm(points[idx] - points[keep[-1]])) > _EPS:
            keep.append(idx)
    points = points[keep]

    # 模型输出的 route 通常从自车前方开始；补上原点保证前视距离从自车算起。
    if float(np.linalg.norm(points[0])) > _EPS:
        points = np.vstack((np.zeros((1, 2), dtype=np.float64), points))

    if points.shape[0] < 2:
        return points

    segments = np.linalg.norm(np.diff(points, axis=0), axis=1)
    cumulative = np.concatenate(([0.0], np.cumsum(segments)))
    total = float(cumulative[-1])
    if total <= _EPS:
        return points[:1]

    count = int(math.floor(total / step)) + 1
    count = min(max(count, 2), 20000)
    sample_s = np.arange(count, dtype=np.float64) * step
    sample_s = np.clip(sample_s, 0.0, total)

    xs = np.interp(sample_s, cumulative, points[:, 0])
    ys = np.interp(sample_s, cumulative, points[:, 1])
    dense = np.column_stack((xs, ys))

    # 保证终点被包含，便于短 route 时也能取到最后一个点。
    if total - sample_s[-1] > _EPS:
        dense = np.vstack((dense, points[-1]))
    return dense


class TrajectoryController:
    """基于前视点的横向 PID + 速度误差纵向控制。"""

    def __init__(self, settings: ControlSettings):
        self.settings = settings
        self.reset()

    # ------------------------------------------------------------------
    # 状态管理
    # ------------------------------------------------------------------
    def reset(self) -> None:
        """清空 PID 状态与上一帧执行器状态。"""
        self._steer_integral = 0.0
        self._prev_heading_error: float | None = None
        self._filtered_derivative = 0.0
        self._speed_integral = 0.0
        self._last_throttle = 0.0
        self._last_brake = 0.0
        # 舒适纵向控制器状态（加速度/jerk 限幅）。
        self._comfort_a_cmd = 0.0
        self._comfort_a_filt = 0.0
        self._comfort_prev_speed = None
        self._comfort_mode = 'coast'
        self._comfort_drive_time = 0.0
        # 转向低通 / 速率限幅用的上一帧输出（S5 绕障防画龙）。
        self._last_steer = 0.0
        # 最近一帧纵向/兜底判定摘要；runtime 在变化时写 decision 日志。
        self.last_decision = {'mode': 'init', 'reason': ''}

    # ------------------------------------------------------------------
    # 主入口
    # ------------------------------------------------------------------
    def control(
        self,
        route_ego: np.ndarray,
        traj_ego: np.ndarray,
        speed: float,
        dt: float,
        accel: float | None = None,
    ) -> dict:
        """计算一帧控制量。

        Args:
            route_ego: (N, 2) ego 系路线点 ``[forward, lateral]``。
            traj_ego: (6, 2) ego 系预测轨迹，点间隔 0.5 s。
            speed: 当前车速（m/s）。
            dt: 控制周期（s）。

        Returns:
            dict，包含 throttle / brake / steer / reverse / hand_brake。
        """
        try:
            return self._control(route_ego, traj_ego, speed, dt, accel)
        except Exception as exc:  # noqa: BLE001 - 控制层必须永不抛出
            # 任何未预期异常都退化为全刹车。
            self._last_throttle = 0.0
            self._last_brake = 1.0
            self.last_decision = {
                'mode': 'error', 'reason': '%s: %s' % (type(exc).__name__, exc),
                'throttle': 0.0, 'brake': 1.0,
            }
            return make_stop_control()

    def _control(
        self,
        route_ego: np.ndarray,
        traj_ego: np.ndarray,
        speed: float,
        dt: float,
        accel: float | None = None,
    ) -> dict:
        dt_eff = _finite_float(dt, 0.05)
        if dt_eff <= 0.0:
            dt_eff = 0.05
        speed = max(0.0, _finite_float(speed, 0.0))

        route = interpolate_route(route_ego)
        if route.shape[0] == 0:
            # 空 route / 全为非有限值：直接全刹车。
            self._last_throttle = 0.0
            self._last_brake = 1.0
            self.last_decision = {
                'mode': 'stop_empty_route', 'reason': 'route_empty',
                'target_speed': 0.0, 'speed': round(speed, 3),
                'throttle': 0.0, 'brake': 1.0,
            }
            return make_stop_control()

        traj = _as_points(traj_ego)
        if traj.shape[0] < 2:
            # 没有可用轨迹时无法估计目标速度，保守刹车。
            self._last_throttle = 0.0
            self._last_brake = 1.0
            self.last_decision = {
                'mode': 'stop_empty_traj', 'reason': 'traj_unavailable',
                'target_speed': 0.0, 'speed': round(speed, 3),
                'throttle': 0.0, 'brake': 1.0,
            }
            return make_stop_control()

        steer = self._lateral_control(route, speed, dt_eff)

        # ---- 转向低通 + 速率限幅（防画龙终极手段）----
        # 先做 0.7/0.3 一阶低通，再限制每个控制周期最多变化 0.05。
        steer_smoothed = 0.7 * steer + 0.3 * self._last_steer
        max_delta = 0.05  # 每个 0.05s 周期最多转 0.05 弧度
        steer = float(np.clip(steer_smoothed,
                              self._last_steer - max_delta,
                              self._last_steer + max_delta))
        steer = float(np.clip(steer, -1.0, 1.0))
        self._last_steer = steer

        # ---- 纵向目标速度 ----
        # 保持用户“放开曲率限速”的决定：正常行驶用默认巡航速度。
        # 但轨迹速度接近 0（rule 后端终点压缩点间距 / 障碍前停车）时必须
        # 用轨迹估计值，否则 _target_speed() 成为死代码、车会冲过终点。
        traj_speed = estimate_traj_speed(traj)
        stop_speed = _finite_float(
            getattr(self.settings, 'automot_brake_speed',
                    getattr(self.settings, 'brake_speed', 0.4)), 0.4)
        if traj_speed <= max(0.05, stop_speed):
            # 试点开关：模型给出“低速但非停车”（>0.10 m/s）时抬到下限，
            # 避免从 0 起步后一直预测 slow 的低速吸引子。真停车
            # （traj_speed≈0）不覆盖，保证停止线/终点仍能刹停。
            floor = max(0.0, _finite_float(
                getattr(self.settings, 'min_target_speed', 0.0), 0.0))
            if floor > 0.0 and traj_speed > 0.10:
                target = max(traj_speed, floor)
            else:
                target = traj_speed
        else:
            target = self._curvature_target_speed(traj)
        throttle, brake = self._longitudinal_control(
            traj, speed, dt_eff, target_speed_override=target, accel=accel)
        if target <= 0.05:
            mode = 'stop_target'
        elif throttle > brake and throttle > 0.05:
            mode = 'accelerate'
        elif brake > throttle and brake > 0.05:
            mode = 'decelerate'
        elif throttle <= 0.02 and brake <= 0.02:
            mode = 'coast'
        else:
            mode = 'hold'
        self.last_decision = {
            'mode': mode,
            'target_speed': round(float(target), 3),
            'speed': round(float(speed), 3),
            'error': round(float(target - speed), 3),
            'throttle': round(float(throttle), 3),
            'brake': round(float(brake), 3),
        }

        return sanitize_control({
            'throttle': throttle,
            'brake': brake,
            'steer': steer,
            'reverse': False,
            'hand_brake': False,
        })

    # ------------------------------------------------------------------
    # 横向
    # ------------------------------------------------------------------
    def _lookahead_point(self, route: np.ndarray, speed: float) -> np.ndarray:
        """按速度选取前视点，返回 ego 系坐标。

        ``IVFC_DYNAMIC_LOOKAHEAD=1`` 时改用 TF++ 公开的动态预瞄公式
        ``d = 0.097 * v(km/h) + 0.692``（米），再用 IVFC_LOOKAHEAD_MIN/MAX 夹住；
        默认关闭，保持 ``gain * speed`` 的旧行为，向后兼容。
        """
        s = self.settings
        if bool(getattr(s, 'dynamic_lookahead', False)):
            d = 0.097 * (max(0.0, speed) * 3.6) + 0.692
            lookahead = _clip(
                d,
                _finite_float(s.lookahead_min, 4.0),
                _finite_float(s.lookahead_max, 18.0),
            )
        else:
            lookahead = _clip(
                _finite_float(s.lookahead_gain, 1.1) * speed,
                _finite_float(s.lookahead_min, 4.0),
                _finite_float(s.lookahead_max, 18.0),
            )
        index = int(round(lookahead / _ROUTE_STEP_M))
        index = max(0, min(index, route.shape[0] - 1))
        return route[index]

    def _lateral_control(self, route: np.ndarray, speed: float, dt: float) -> float:
        """前视点航向误差 PID，返回 [-1, 1] 的转向量。"""
        target = self._lookahead_point(route, speed)
        x = float(target[0])
        y = float(target[1])
        if math.hypot(x, y) < _EPS:
            heading_error = 0.0
        else:
            # lateral 正方向为 CARLA +y（车辆右侧），因此 y>0 表示需要右转。
            heading_error = math.atan2(y, x)

        # 积分限幅，避免长时间弯道导致积分饱和。
        self._steer_integral += heading_error * dt
        self._steer_integral = _clip(self._steer_integral, -0.5, 0.5)

        # 微分项做一阶低通，抑制预测点抖动带来的转向抖动。
        if self._prev_heading_error is None:
            raw_derivative = 0.0
        else:
            raw_derivative = (heading_error - self._prev_heading_error) / dt
        alpha = _DERIVATIVE_TAU_S / (_DERIVATIVE_TAU_S + dt)
        self._filtered_derivative = (
            alpha * self._filtered_derivative + (1.0 - alpha) * raw_derivative
        )
        self._prev_heading_error = heading_error

        s = self.settings
        steer = (
            _finite_float(s.steer_kp, 1.15) * heading_error
            + _finite_float(s.steer_ki, 0.04) * self._steer_integral
            + _finite_float(s.steer_kd, 0.12) * self._filtered_derivative
        )
        return _clip(steer, -1.0, 1.0)

    # ------------------------------------------------------------------
    # 纵向：由预测轨迹反推目标速度，再做 PI 油门/P 刹车 + 斜率限制
    # ------------------------------------------------------------------
    def _curvature_target_speed(self, traj: np.ndarray) -> float:
        """按未来 6 个轨迹点的横向偏移率决定弯道目标速度。

        lateral_ratio = |y| / max(x, 1)，取所有点中的最大值作为弯道急迫程度。
        保留曲率检测与平滑逻辑，但不再压低车速：两种情形都返回官方默认巡航速度。
        """
        pts = _as_points(traj)
        cruise = _finite_float(self.settings.target_speed, 6.0)
        if pts.shape[0] == 0:
            return cruise
        ratio = np.abs(pts[:, 1]) / np.maximum(pts[:, 0], 1.0)
        max_ratio = float(np.max(ratio)) if ratio.size else 0.0
        if not math.isfinite(max_ratio):
            max_ratio = 0.0
        # 不再强制 2.0 m/s 的低速限制（用户要求放开限速）。
        return cruise

    def _target_speed(self, traj: np.ndarray) -> float:
        """由轨迹前两个点估计目标速度（点间隔 0.5 s）。

        这是整个控制链路的关键约定：后端输出的 6 个时序点必须按
        ``spacing = 目标速度 * 0.5`` 生成，否则这里还原出的目标速度会失真，
        直接导致车速异常（例如恒定 0.75 油门却只跑 0.5 m/s）。
        """
        # 与 AutoMoT control_pid 共用同一个稳健估计，避免两处解释不一致。
        target = estimate_traj_speed(traj)
        max_speed = max(0.0, _finite_float(self.settings.max_speed, 8.0))
        return _clip(target, 0.0, max_speed)

    def _comfort_longitudinal_control(
        self, target_speed: float, speed: float, dt: float,
        accel: float | None = None,
    ) -> tuple[float, float]:
        """加速度/jerk 限幅的纵向控制，降低起步/制动冲击。"""
        s = self.settings
        a_max = max(0.2, _finite_float(getattr(s, 'comfort_accel_max', 1.7), 1.7))
        d_max = max(0.2, _finite_float(getattr(s, 'comfort_decel_max', 2.8), 2.8))
        j_max = max(0.1, _finite_float(getattr(s, 'comfort_jerk_max', 2.4), 2.4))
        cap = _finite_float(getattr(s, 'comfort_cruise_speed', 5.0), 5.0)
        if cap > 0.0 and target_speed > 0.05:
            target_speed = min(target_speed, cap)
        max_throttle = _clip(_finite_float(s.max_throttle, 0.75), 0.0, 1.0)
        max_brake = _clip(_finite_float(s.max_brake, 1.0), 0.0, 1.0)

        # 实测加速度优先用 IMU/EgoState；没有时用速度差分低通估计。
        a_raw = None
        if accel is not None:
            try:
                val = float(accel)
            except (TypeError, ValueError):
                val = float('nan')
            if math.isfinite(val):
                a_raw = val
        if a_raw is None:
            if self._comfort_prev_speed is not None and dt > 1e-6:
                a_raw = (speed - self._comfort_prev_speed) / dt
            else:
                a_raw = 0.0
        self._comfort_prev_speed = speed
        alpha = min(1.0, dt / (0.10 + max(dt, 0.0)))
        self._comfort_a_filt += alpha * (a_raw - self._comfort_a_filt)
        a_meas = self._comfort_a_filt

        stop = target_speed <= 0.05
        if stop and speed <= 0.06:
            self._comfort_a_cmd = 0.0
            self._comfort_mode = 'hold'
            throttle = 0.0
            brake = _clip(0.25, 0.0, max_brake)
            self._last_throttle = throttle
            self._last_brake = brake
            return throttle, brake

        if stop:
            a_des = -min(d_max, max(0.9, 0.7 * speed + 0.5))
        else:
            error = target_speed - speed
            if abs(error) <= 0.08:
                a_des = 0.0
            else:
                a_des = 1.1 * error
            a_des = _clip(a_des, -d_max, a_max)

        step = j_max * dt
        self._comfort_a_cmd += _clip(a_des - self._comfort_a_cmd, -step, step)
        a_cmd = self._comfort_a_cmd

        # 驾驶模式滞回：避免在零加速度附近来回切油门/刹车。
        if stop:
            mode = 'brake'
        elif a_cmd > 0.08:
            mode = 'drive'
        elif a_cmd < -0.15:
            mode = 'brake'
        else:
            mode = self._comfort_mode if self._comfort_mode in ('drive', 'brake') else 'coast'
        self._comfort_mode = mode

        if mode != 'drive':
            self._comfort_drive_time = 0.0

        if mode == 'drive':
            # 稳定油门-加速度拟合：a ≈ -4.7888 + 9.7017*thr + 0.513*v - 0.0705*v^2
            neutral_thr = (4.7888 - 0.513 * speed + 0.0705 * speed * speed) / 9.7017
            thr_ff = neutral_thr + a_cmd / 9.7017
            # 小幅加速度反馈抑制车型/坡度误差；低通加速度减少噪声放大。
            throttle_target = thr_ff + 0.012 * (a_cmd - a_meas)
            throttle_target = _clip(throttle_target, 0.0, max_throttle)
            # CARLA 在从制动切到驱动后约 0.7–0.8s 才真正输出动力；按旧前馈
            # 斜坡会在动力接合瞬间以 ~0.68 油门起步，实测 lon_acc 4–6 m/s²。
            # 低速阶段限制在 0.45，让起步加速度落在官方 2.4 m/s² 内；若
            # 长时间未起步（坡道/负载）则缓慢放宽上限，避免卡死。
            launch_speed = max(0.0, _finite_float(
                getattr(s, 'comfort_launch_speed', 1.0), 1.0))
            launch_cap = _finite_float(
                getattr(s, 'comfort_launch_throttle_max', 0.45), 0.45)
            if launch_speed > 0.0 and speed < launch_speed and launch_cap > 0.0:
                if self._comfort_drive_time > 1.5:
                    launch_cap = min(
                        max_throttle,
                        launch_cap + 0.15 * min(
                            1.0, self._comfort_drive_time - 1.5))
                throttle_target = min(throttle_target, max(0.0, launch_cap))
            self._comfort_drive_time += max(0.0, float(dt))
            brake_target = 0.0
        elif mode == 'brake':
            d_cmd = max(0.0, -a_cmd)
            decel_meas = max(0.0, -a_meas)
            brake_target = d_cmd / 10.0 + 0.012 * (d_cmd - decel_meas)
            brake_target = _clip(brake_target, 0.0, max_brake)
            throttle_target = 0.0
        else:
            # 接近目标速度的巡航/滑行：跟随中立油门，维持匀速不抖。
            if speed <= target_speed:
                neutral_thr = (4.7888 - 0.513 * speed
                               + 0.0705 * speed * speed) / 9.7017
                throttle_target = _clip(neutral_thr, 0.0, max_throttle)
            else:
                throttle_target = 0.0
            brake_target = 0.0

        # 执行器仍需斜率限制；保持既有 throttle/brake 不并存约束。
        max_throttle_step = max(0.0, _finite_float(s.max_accel, 2.0)) * dt
        max_brake_step = max(0.0, _finite_float(s.max_decel, 6.0)) * dt
        if brake_target > 0.0:
            throttle = 0.0
            brake = min(brake_target, self._last_brake + max_brake_step)
        else:
            throttle = min(throttle_target,
                           self._last_throttle + max_throttle_step)
            brake = max(0.0, self._last_brake - max_brake_step)
        throttle = _clip(throttle, 0.0, 1.0)
        brake = _clip(brake, 0.0, 1.0)
        self._last_throttle = throttle
        self._last_brake = brake
        return throttle, brake

    def _longitudinal_control(
        self, traj: np.ndarray, speed: float, dt: float,
        target_speed_override: float | None = None,
        accel: float | None = None,
    ) -> tuple[float, float]:
        """速度误差 -> 油门/刹车，并做斜率限制。"""
        s = self.settings
        # 曲率限速优先；否则由 traj 前两点反推目标速度。
        if target_speed_override is None:
            target_speed = self._target_speed(traj)
        else:
            target_speed = _clip(_finite_float(target_speed_override, 0.0), 0.0,
                                 max(0.0, _finite_float(s.max_speed, 6.0)))
        if bool(getattr(s, 'comfort_enabled', False)):
            return self._comfort_longitudinal_control(
                target_speed, speed, dt, accel=accel)
        error = target_speed - speed
        deadband = max(0.0, _finite_float(s.speed_deadband, 0.35))
        max_throttle = _clip(_finite_float(s.max_throttle, 0.75), 0.0, 1.0)
        max_brake = _clip(_finite_float(s.max_brake, 1.0), 0.0, 1.0)

        # 目标速度接近 0（终点/障碍物前）时直接全力制动，不再经过
        # 速度误差 P 控制，避免 6~7 m/s 时刹车建立过慢而冲过终点。
        if target_speed <= 0.05:
            self._speed_integral = 0.0
            throttle = 0.0
            brake = max_brake if speed > 0.20 else min(0.20, max_brake)
            self._last_throttle = throttle
            self._last_brake = brake
            return throttle, brake

        if error > deadband:
            # 需要加速：PI 控制，积分项只累积正误差并限幅。
            self._speed_integral += error * dt
            self._speed_integral = _clip(self._speed_integral, 0.0, 1.0)
            throttle_target = (
                _finite_float(s.throttle_kp, 0.30) * error
                + _finite_float(s.throttle_ki, 0.05) * self._speed_integral
            )
            throttle_target = _clip(throttle_target, 0.0, max_throttle)
            brake_target = 0.0
        elif error < -deadband:
            # 超速：P 控制刹车，同时清空加速积分。
            self._speed_integral = 0.0
            throttle_target = 0.0
            brake_target = _clip(
                _finite_float(s.brake_kp, 0.35) * (-error), 0.0, max_brake
            )
        else:
            # 接近目标速度：小油门维持；若目标就是停车则轻踩刹车。
            self._speed_integral *= max(0.0, 1.0 - dt)
            if target_speed <= 0.10 and speed <= 0.10:
                throttle_target = 0.0
                brake_target = min(0.20, max_brake)
            elif speed > target_speed:
                # 已经高于目标速度：deadband 内只滑行，不再给油蠕行。
                throttle_target = 0.0
                brake_target = 0.0
            else:
                throttle_target = min(0.10, max_throttle)
                brake_target = 0.0

        # 斜率限制：max_accel / max_decel 表示每秒允许的归一化变化量。
        max_throttle_step = max(0.0, _finite_float(s.max_accel, 2.5)) * dt
        max_brake_step = max(0.0, _finite_float(s.max_decel, 6.0)) * dt

        if brake_target > 0.0:
            # 刹车时油门立即归零，禁止 throttle/brake 同时非零。
            throttle = 0.0
            brake = min(brake_target, self._last_brake + max_brake_step)
        else:
            throttle = min(throttle_target, self._last_throttle + max_throttle_step)
            brake = max(0.0, self._last_brake - max_brake_step)

        throttle = _clip(throttle, 0.0, 1.0)
        brake = _clip(brake, 0.0, 1.0)
        self._last_throttle = throttle
        self._last_brake = brake
        return throttle, brake
