# -*- coding: utf-8 -*-
"""AutoMoT 官方 agent 架构移植版（数据流对齐）。

把 AutoMoT release 里 ``MOTAgent`` 的数据流搬进 IVFC agent：

    tick(input_data) -> input_data[CAM_FRONT/GPS/IMU/SPEED/LIDAR/...]
        -> _build_obs_dict() -> InterleaveInferencer -> pred_traj / route_pred
        -> control_pid(route_pred, speed, pred_traj) -> steer/throttle/brake

依赖的 CARLA / srunner / CarlaDataProvider 在比赛 agent 里不可用，全部改成
从官方 ModelInput 取值；模型推理复用本目录已移植的 ``AutomotBackend``。
PID 控制器按 AutoMoT ``team_code/nav_planner.py`` 原样移植。
"""
from __future__ import annotations

import os
from collections import deque

import numpy as np

from ..contracts import ModelInput, TrajectoryPrediction
from ..controller import estimate_traj_speed, interpolate_route
from .automot_backend import AutomotBackend


def _official_interpolate_route(route: np.ndarray) -> np.ndarray:
    """开源 agent 官方 mot_b2d_agent.py:855-887 的 interpolate_waypoints。

    补 ego 原点、累计弧长加 1e-4 保证严格单调，再用 PchipInterpolator
    按 0.1m 采样。PCHIP 保形，拐角不产生折线，理论上减少 steer 抖动。
    返回点列从 0m 开始，兼容本移植版 index=lookahead/0.1 的索引方式。
    scipy 缺失/插值异常时退回线性插值，永不抛异常。
    """
    pts = np.asarray(route, dtype=np.float64).reshape(-1, 2)
    if pts.shape[0] < 2:
        return pts.astype(np.float32)
    try:
        from scipy.interpolate import PchipInterpolator
        pts = np.vstack((np.zeros((1, 2), dtype=np.float64), pts))
        shift = np.roll(pts, 1, axis=0)
        shift[0] = shift[1]
        dists = np.linalg.norm(pts - shift, axis=1)
        dists = np.cumsum(dists)
        dists += np.arange(0, len(dists)) * 1e-4
        interp = PchipInterpolator(dists, pts, axis=0)
        sample_s = np.arange(0.0, float(dists[-1]), 0.1)
        dense = np.asarray(interp(sample_s), dtype=np.float32)
        return dense if dense.shape[0] else pts[-1:].astype(np.float32)
    except Exception:
        return interpolate_route(pts, 0.1).astype(np.float32)


class _PIDController:
    """AutoMoT team_code.automot_utils.PIDController 原样移植。"""

    def __init__(self, k_p=1.0, k_i=0.0, k_d=0.0, n=20):
        self.k_p, self.k_i, self.k_d = k_p, k_i, k_d
        self._window = deque([0.0] * n, maxlen=n)

    def step(self, error: float) -> float:
        self._window.append(float(error))
        integral = sum(self._window) / len(self._window)
        derivative = (self._window[-1] - self._window[-2]) if len(self._window) >= 2 else 0.0
        return self.k_p * error + self.k_i * integral + self.k_d * derivative


class _LateralPIDController:
    """AutoMoT team_code.nav_planner.LateralPIDController 原样移植。"""

    def __init__(self, k_p=3.118, k_d=1.378, k_i=0.641,
                 speed_scale=0.9755, speed_offset=1.915, default_lookahead=24,
                 n=6, inference_mode=True):
        self.k_p, self.k_d, self.k_i = k_p, k_d, k_i
        self.speed_scale = speed_scale
        self.speed_offset = speed_offset
        self.default_lookahead = default_lookahead
        self.n = n
        self.inference_mode = inference_mode
        self._window = deque(maxlen=n)

    def step(self, route_np: np.ndarray, current_speed: float,
             dynamic_lookahead: bool = False,
             lookahead_range: tuple[float, float] | None = None,
             lookahead_m: float | None = None,
             route_step_m: float = 0.1) -> float:
        """横向 PID 一步。

        默认走 AutoMoT 原公式（``speed_scale*v_kph + speed_offset``）；
        ``dynamic_lookahead=True`` 时改用 TF++ 公开的 ``0.097*v_kph + 0.692``，
        并用 IVFC_LOOKAHEAD_MIN/MAX 夹住，与本地控制器的预瞄解释保持一致。
        ``lookahead_m`` 显式给定时按米取点（route_step_m 为点间距），用于
        修正模型 route 近端噪声导致的预瞄过短；默认 None 保持官方行为。
        """
        speed_kph = max(0.0, float(current_speed)) * 3.6
        route_np = np.asarray(route_np, dtype=np.float32)
        if route_np.ndim != 2 or route_np.shape[0] == 0:
            return 0.0
        if lookahead_m is not None and float(lookahead_m) > 0.0:
            idx = int(round(float(lookahead_m) / max(1e-6, float(route_step_m))))
        elif dynamic_lookahead:
            lo, hi = lookahead_range or (1.0, 105.0)
            d = 0.097 * speed_kph + 0.692
            idx = int(min(max(float(d), float(lo)), min(float(hi), len(route_np) - 1)))
        else:
            idx = int(min(
                np.clip(self.speed_scale * speed_kph + self.speed_offset,
                        self.default_lookahead, 105), len(route_np) - 1))
        # 显式 lookahead_m 分支也必须夹到末点：路线末端可能不足 10m，
        # 否则 idx=100 会在 100 点数组上越界，触发 rule fallback。
        idx = max(0, min(idx, len(route_np) - 1))
        target = route_np[idx]
        # 调试：确认 lookahead 索引没有因数组过短被截断到末点。
        if os.environ.get('IVFC_DEBUG_LOOKAHEAD', '0') == '1':
            print('[debug_lookahead] raw_d=%.2f idx=%d/%d target=(%.2f,%.2f)'
                  % (self.speed_scale * speed_kph + self.speed_offset,
                     idx, len(route_np), float(target[0]), float(target[1])), flush=True)
        yaw = np.arctan2(float(target[1]), float(target[0]))
        err = (yaw % (2 * np.pi))
        if err >= np.pi:
            err -= 2 * np.pi
        err = err * 180.0 / np.pi / 90.0
        self._window.append(err)
        integral = float(np.mean(self._window))
        derivative = (self._window[-1] - self._window[-2]) if len(self._window) >= 2 else 0.0
        return float(np.clip(self.k_p * err + self.k_d * derivative + self.k_i * integral, -1.0, 1.0))


class AutomotAgentBackend(AutomotBackend):
    """MOTAgent 式 agent 后端：AutoMoT 推理 + AutoMoT control_pid。"""

    name = 'automot_agent'

    def load(self) -> None:
        super().load()
        # MOTAgent.setup 的参数（team_code/mot_b2d_agent.py:179-194）
        # 官方 MOTAgent.setup: inference_mode=False，配合 control_pid 里先
        # interpolate_route(route, 0.1) 把模型 1m 点插值成 0.1m 专家尺度。
        self.turn_controller = _LateralPIDController(
            k_p=3.118, speed_offset=1.195, default_lookahead=24, inference_mode=False)
        self.speed_controller = _PIDController(k_p=1.75, k_i=1.0, k_d=2.0, n=20)
        self.brake_speed = 0.4
        self.brake_ratio = 1.1
        self.clip_delta = 1.0
        self.clip_throttle = 1.0
        self._tick_data = {}
        self._brake_debug_count = 0
        # 未配置控制参数时保持原样（selftest / 直接实例化）。
        self.control_settings = None

    def configure_control(self, control_settings, safety_settings=None) -> None:
        """把 AgentConfig.control 注入后端，使闭环搜索参数真正生效。

        以前 control_pid 的 desired_speed、brake 判据、油门上限全部写死，
        RL 搜索里的 IVFC_MAX_SPEED / IVFC_TARGET_SPEED / IVFC_MAX_THROTTLE /
        IVFC_AUTOMOT_BRAKE_* 等 env 完全无法影响 automot_agent 后端。
        runtime 创建后端后调用本方法；未调用时行为与旧版一致（向后兼容）。
        """
        self.control_settings = control_settings
        self.safety_settings = safety_settings

    def tick(self, model_input: ModelInput) -> dict:
        """对齐 AutoMoT ``input_data`` 的键名（tick_data）。"""
        front = model_input.rgb_sequence[-1] if model_input.rgb_sequence else None
        self._tick_data = {
            'CAM_FRONT': front,
            'rgb_sequence': list(model_input.rgb_sequence or []),
            'GPS': model_input.ego_pose[:2],
            'IMU': None,  # IVFC 已从 IMU 解算 yaw，保留键名占位
            'SPEED': {'speed': float(model_input.speed)},
            'LIDAR_BEV': model_input.ivfc_bev_grid
            if model_input.ivfc_bev_grid is not None else model_input.lidar_bev,
            'theta': float(model_input.ego_pose[2]),
            'target_point': np.asarray(model_input.target_point, dtype=np.float32).reshape(-1),
            'next_target_point': np.asarray(model_input.next_target_point, dtype=np.float32).reshape(-1),
        }
        return self._tick_data

    def control_pid(self, route_pred: np.ndarray, speed: float,
                    pred_traj: np.ndarray,
                    global_route: np.ndarray | None = None) -> tuple[float, float, bool]:
        """MOTAgent.control_pid 的 IVFC 版：保留 PID 结构，修掉刹死与参数不可达。

        1. temporal traj 速度用 6 点间距中位数还原（与 TrajectoryController 共用
           ``estimate_traj_speed``），避免首点抖动把 desired_speed 拉到 0 而触发
           ``desired_speed < brake_speed`` 的永久刹车；
        2. desired_speed 受 IVFC_MAX_SPEED / IVFC_TARGET_SPEED 约束，这两个搜索
           维度现在真正影响后端（原来只影响旁路、未被 automot_agent 使用）；
        3. brake_ratio 判据增加死区且要求车已经在动，防止与 SafetyMonitor 的
           front_obstacle 刹车叠加后把车锁死；
        4. 油门上限取 IVFC_MAX_THROTTLE，动态预瞄可选 TF++ 公式。
        """
        route_np = np.asarray(route_pred, dtype=np.float32).reshape(-1, 2)
        traj_np = np.asarray(pred_traj, dtype=np.float32).reshape(-1, 2)
        # 横向路线来源：默认跟模型预测 route；global 模式直接跟全局路线
        # route_ego（已按 target_pose_alpha 混合位姿），避免模型 route
        # 近端噪声/滞后主导转向。
        steer_route_np = route_np
        steer_mode = os.environ.get(
            'IVFC_STEER_ROUTE_MODE', 'model').strip().lower()
        if steer_mode == 'global' and global_route is not None:
            candidate = np.asarray(global_route, dtype=np.float32).reshape(-1, 2)
            if (candidate.shape[0] >= 2
                    and np.all(np.isfinite(candidate))):
                steer_route_np = candidate
        ctrl = getattr(self, 'control_settings', None)

        def cfg(name: str, default: float) -> float:
            value = getattr(ctrl, name, default) if ctrl is not None else default
            try:
                value = float(value)
            except (TypeError, ValueError):
                return float(default)
            return value if value == value and abs(value) != float('inf') else float(default)

        max_speed = max(0.0, cfg('max_speed', float('inf')))
        target_speed = max(0.0, cfg('target_speed', 0.0))
        brake_speed = max(0.0, cfg('automot_brake_speed',
                                   getattr(self, 'brake_speed', 0.4)))
        brake_ratio = max(1.0, cfg('automot_brake_ratio',
                                   getattr(self, 'brake_ratio', 1.1)))
        deadband = max(0.0, cfg('speed_deadband', 0.0))
        max_throttle = min(1.0, max(0.0, cfg(
            'max_throttle', getattr(self, 'clip_throttle', 1.0))))

        speed = max(0.0, float(speed))
        # A/B 开关：一键切回官方 MOTAgent.control_pid 纯控制律，用于验证
        # “为补偿旧预瞄 bug 引入的偏离（速度上限裁剪 / brake 死区 / 线性插值）”
        # 在 P0 修复后是否反而有害。默认 0 保持现有行为，可随时回退。
        official = os.environ.get('IVFC_OFFICIAL_CONTROL', '') == '1'
        if official:
            # 官方 mot_b2d_agent.py:829-832：traj[1]-traj[0] 两点法 ×2。
            if traj_np.shape[0] >= 2:
                desired_speed = float(np.linalg.norm(
                    traj_np[1] - traj_np[0])) * 2.0
            else:
                desired_speed = 0.0
            # 官方第 835 行：无 speed>0.10 门槛、无 deadband 死区。
            brake = bool(
                desired_speed < brake_speed
                or (speed / max(desired_speed, 1e-5)) > brake_ratio
            )
        else:
            desired_speed = min(estimate_traj_speed(traj_np), max_speed)
            if target_speed > 0.0:
                desired_speed = min(desired_speed, target_speed)
            # “想停车”必须车已经在动；超速必须同时越过 ratio 与死区。
            want_stop = desired_speed <= brake_speed and speed > 0.10
            overspeed = (speed > desired_speed * brake_ratio
                         and speed - desired_speed > deadband)
            brake = bool(want_stop or overspeed)
        if brake and os.environ.get('IVFC_DEBUG_AUTOMOT_BRAKE', '') == '1':
            self._brake_debug_count = getattr(self, '_brake_debug_count', 0) + 1
            if self._brake_debug_count % 20 == 1:
                print('[debug_automot_brake] speed=%.2f desired=%.2f want_stop=%s '
                      'overspeed=%s ratio=%.2f' %
                      (speed, desired_speed, want_stop, overspeed, brake_ratio), flush=True)

        delta = float(np.clip(desired_speed - speed, 0.0, self.clip_delta))
        throttle = float(np.clip(self.speed_controller.step(delta), 0.0, max_throttle))
        throttle = 0.0 if brake else throttle

        dynamic = bool(getattr(ctrl, 'dynamic_lookahead', False)) if ctrl is not None else False
        lookahead_m = cfg('automot_lookahead_m', 0.0)
        lookahead_range = None
        if ctrl is not None:
            lookahead_range = (float(getattr(ctrl, 'lookahead_min', 6.0)),
                               float(getattr(ctrl, 'lookahead_max', 18.0)))
        # 官方 control_pid: route_waypoints(1m) -> interpolate_waypoints(0.1m)
        # -> LateralPIDController(inference_mode=False) 按弧长索引。
        # 动态预瞄分支(TF++)保持 1m 点列，公式 d=0.097v+0.692 本身就是米。
        if dynamic:
            steer_route = steer_route_np  # TF++ 动态预瞄公式本身按米，保持 1m 点列
        elif official:
            steer_route = _official_interpolate_route(steer_route_np)
        else:
            steer_route = interpolate_route(steer_route_np, 0.1)
        steer = self.turn_controller.step(
            steer_route, speed, dynamic_lookahead=dynamic,
            lookahead_range=lookahead_range,
            lookahead_m=(lookahead_m if lookahead_m > 0.0 else None),
            route_step_m=(1.0 if dynamic else 0.1))
        # 官方 MOTAgent.control_pid 对 steer 做 3 位小数取整后下发；
        # 对齐以避免浮点尾数造成的高频微抖动。
        steer = round(float(steer), 3)
        return steer, throttle, brake

    @staticmethod
    def apply_official_speed_limit(speed_mps: float, throttle: float,
                                   brake: bool) -> tuple[float, bool]:
        """官方 MOTAgent.run_step 的 35 km/h 限速（m/s → km/h）。

        IVFC_OFFICIAL_SPEED_LIMIT=0 只用于 A/B，默认保持官方限速。
        """
        if os.environ.get('IVFC_OFFICIAL_SPEED_LIMIT', '1').strip() == '0':
            return float(throttle), bool(brake)
        if float(speed_mps) * 3.6 > 35.0:
            return 0.0, True
        return float(throttle), bool(brake)

    def infer(self, model_input: ModelInput) -> TrajectoryPrediction:
        self.tick(model_input)
        pred = super().infer(model_input)
        traj = np.asarray(pred.traj, dtype=np.float32).reshape(-1, 2)
        route = np.asarray(pred.route, dtype=np.float32).reshape(-1, 2)
        steer, throttle, brake = self.control_pid(
            route, float(model_input.speed), traj,
            global_route=getattr(model_input, 'route_ego', None))
        # 官方 MOTAgent.run_step: 车速 >35 km/h 时 throttle=0, brake=1。
        # 这是官方自带限速；SafetyLayer 不再重复实现 12m/s 限速。
        throttle, brake = self.apply_official_speed_limit(
            float(model_input.speed), throttle, brake)
        meta = dict(pred.meta or {})
        meta['direct_control'] = {
            'throttle': throttle, 'brake': brake, 'steer': steer,
            'reverse': False, 'hand_brake': False,
        }
        meta['agent_architecture'] = 'automot_mot_agent_ported'
        # 写进 meta 供 telemetry 核对：temporal traj 还原出的速度（未加配置上限）。
        meta['traj_speed'] = float(estimate_traj_speed(traj))
        # 把模型真实输出的 route/traj 透传到 telemetry（policy.py 会把
        # meta['expert_arrays'] 写进 agent_events 的 prediction 字段）。
        # 用途：(1) 实证模型是否真的在做路径规划（而非退化成直线）；
        #       (2) 专家相似度成本函数需要“同输入下模型输出 vs 专家输出”。
        # 注意 telemetry._jsonable 会把 np.ndarray 压成 {min,max,mean,shape}，
        # 所以这里转成 Python list（逐元素经 np.generic.item() 保留原值），
        # 才能拿到逐点原始坐标用于可视化。不改变任何控制行为，仅记录。
        meta['expert_arrays'] = {'route': route.tolist(), 'traj': traj.tolist()}
        return TrajectoryPrediction(
            traj=pred.traj, route=pred.route, decision=pred.decision,
            source=self.name, frame_idx=pred.frame_idx, timestamp=pred.timestamp,
            ego_pose=pred.ego_pose, latency_s=pred.latency_s, meta=meta)
