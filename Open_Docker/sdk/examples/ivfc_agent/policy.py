# -*- coding: utf-8 -*-
"""异步推理策略（UE 低频 / AE 高频）。

AutoMoT 的两个专家节奏不同：理解专家（UE）以 ``slow_update_steps`` 为周期
刷新 KV cache，动作专家（AE）以 ``model_period_steps`` 为周期输出轨迹。
IVFC 侧没有真正的双 experts 进程，改为：每 N 步调用一次模型并把预测缓存，
控制层每步用缓存轨迹；模型输出时记录 ego 位姿，控制前再把轨迹变换到当前
ego 系，等价于跨帧缓存对齐。

安全兜底：任何模型异常都会切换到规则后端；连续异常超过阈值后永久切换。
"""
from __future__ import annotations

import os
from typing import Any

import numpy as np

from .config import ControlSettings, ModelSettings
from .contracts import ModelInput, Observation, TrajectoryPrediction
from .controller import (
    TrajectoryController, estimate_traj_speed, make_stop_control,
    sanitize_control,
)
from .geometry import transform_points


class AsyncPolicy:
    """缓存模型预测、跨帧对齐并执行安全拦截的策略层。"""

    def __init__(
        self,
        backend,
        controller: TrajectoryController,
        safety: Any | None,
        settings: ModelSettings,
        control_settings: ControlSettings,
    ):
        self.backend = backend
        self.controller = controller
        self.safety = safety
        self.settings = settings
        self.control_settings = control_settings
        self.reset()

    # ------------------------------------------------------------------
    # 状态
    # ------------------------------------------------------------------
    def reset(self) -> None:
        self._step = 0
        self._prediction: TrajectoryPrediction | None = None
        self._model_calls = 0
        self._fallback_calls = 0
        self._consecutive_errors = 0
        self._permanent_fallback = False
        self._rule_backend = None
        self._brake_conflict_logged = False
        self.controller.reset()
        if self.safety is not None:
            self.safety.reset()

    # ------------------------------------------------------------------
    # 主入口
    # ------------------------------------------------------------------
    def step(
        self,
        model_input: ModelInput,
        ego,
        obs: Observation,
        lidar_ego: np.ndarray | None,
        dt: float,
    ) -> tuple[dict, dict]:
        """返回 ``(control, telemetry)``；永不抛异常。"""
        self._step += 1
        telemetry: dict[str, Any] = {
            'source': 'unknown',
            'latency_s': 0.0,
            'prediction_age_s': None,
            'route_points': 0,
            'target_speed': 0.0,
            'degraded': False,
            'reason': '',
            'model_calls': self._model_calls,
            'fallback_calls': self._fallback_calls,
            'prediction_valid': False,
        }

        # 预热：官方前若干步先刹车，给 UKF / 传感器一点稳定时间。
        warmup = max(0, int(getattr(self.settings, 'warmup_steps', 0) or 0))
        if self._step <= warmup:
            telemetry['source'] = 'warmup'
            telemetry['degraded'] = True
            telemetry['prediction_valid'] = False
            return make_stop_control(), telemetry

        try:
            return self._step_impl(model_input, ego, obs, lidar_ego, dt, telemetry)
        except Exception as exc:  # noqa: BLE001 - Step 绝不能抛异常
            telemetry['source'] = 'error'
            telemetry['degraded'] = True
            telemetry['reason'] = '%s: %s' % (type(exc).__name__, exc)
            return make_stop_control(), telemetry

    def _step_impl(
        self,
        model_input: ModelInput,
        ego,
        obs: Observation,
        lidar_ego: np.ndarray | None,
        dt: float,
        telemetry: dict[str, Any],
    ) -> tuple[dict, dict]:
        period = max(1, int(getattr(self.settings, 'model_period_steps', 2) or 2))
        need_infer = (self._prediction is None
                      or (self._step - 1) % period == 0)
        # 永久降级后仍然要周期性调用规则后端；否则缓存轨迹会越来越旧，
        # safety 会把它判成 prediction_stale 并一直刹车。
        if need_infer:
            self._infer(model_input, telemetry)
        telemetry['model_calls'] = self._model_calls
        telemetry['fallback_calls'] = self._fallback_calls

        prediction = self._prediction
        if prediction is None:
            telemetry['source'] = 'no_prediction'
            telemetry['degraded'] = True
            telemetry['reason'] = 'prediction_stale'
            telemetry['prediction_valid'] = False
            return make_stop_control(), telemetry

        # 可选的 LiDAR 点云采样记录（仅手动可视化测试用，默认关闭）。
        # 用 list 而非 ndarray，避免 telemetry._jsonable 把点压成统计摘要。
        if os.environ.get('IVFC_RECORD_LIDAR_SAMPLE', '') == '1' and lidar_ego is not None:
            try:
                _pts = np.asarray(lidar_ego, dtype=np.float64)
                if _pts.ndim == 2 and _pts.shape[0] >= 3 and _pts.shape[1] >= 3:
                    _stride = max(1, int(_pts.shape[0]) // 1500)
                    telemetry['lidar_ego_sample'] = _pts[::_stride][:1500, :3].tolist()
            except (TypeError, ValueError):
                pass

        # 跨帧对齐：把预测从推理时的 ego 位姿变到当前 ego 位姿。
        cur_pose = (float(ego.x), float(ego.y), float(ego.yaw))
        route_cur = transform_points(prediction.route, prediction.ego_pose, cur_pose)
        traj_cur = transform_points(prediction.traj, prediction.ego_pose, cur_pose)

        now = float(model_input.timestamp)
        age_raw = now - float(prediction.timestamp)
        age_finite = bool(np.isfinite(age_raw))
        age = float(age_raw) if age_finite else 1e9
        telemetry['prediction_age_s'] = float(age)
        telemetry['prediction_valid'] = age_finite
        telemetry['source'] = prediction.source
        telemetry['latency_s'] = float(prediction.latency_s)
        telemetry['route_points'] = int(len(route_cur))
        meta = prediction.meta if isinstance(prediction.meta, dict) else {}
        telemetry['target_speed'] = float(meta.get('target_speed', 0.0) or 0.0)
        # remote AutomotBackend 的 meta 不一定含 traj_speed；用本地对齐后的
        # 轨迹补算，避免遥测长期为 0 误导诊断。
        traj_speed = meta.get('traj_speed')
        if traj_speed is None:
            traj_speed = estimate_traj_speed(traj_cur)
        telemetry['traj_speed'] = float(traj_speed or 0.0)
        # 把后端真实输出的 20 个空间点 / 6 个时序点也写进事件日志，
        # 供 collect_sft.py 直接提取专家标签（避免被规则近似覆盖）。
        _pred_arrays = meta.get('expert_arrays') or {}
        telemetry['prediction'] = {
            'source': prediction.source,
            'latency_s': float(prediction.latency_s),
            'route_points': int(len(route_cur)),
            'frame_idx': int(prediction.frame_idx),
            'route_ego': _pred_arrays.get('route'),
            'future_3s_waypoints': _pred_arrays.get('traj'),
            # 模型原始文本决策（Qwen reasoning output）。仅记录，不参与控制。
            'decision': str(prediction.decision or ''),
            'prompt': str(meta.get('prompt') or ''),
            # 官方 navigation 给出的目标点（相对 ego，[forward, right]；+y=右侧）。
            # 用 list 而非 ndarray，避免 telemetry._jsonable 把它们压成统计摘要。
            'target_point': np.asarray(model_input.target_point, dtype=np.float32).reshape(-1).tolist(),
            'next_target_point': np.asarray(model_input.next_target_point, dtype=np.float32).reshape(-1).tolist(),
        }

        # 移植版 AutoMoT agent 自带 control_pid，后端给出 direct_control 时优先使用，
        # 避免轨迹再被另一个控制器二次解算（数据流对齐的关键）。
        direct = meta.get('direct_control')
        if os.environ.get('IVFC_DEBUG_DIRECT_CONTROL', '') == '1' and self._step % 20 == 1:
            print('[debug_direct] step=%d src=%s has_direct=%s direct=%s' %
                  (self._step, prediction.source, isinstance(direct, dict), direct), flush=True)
        if isinstance(direct, dict) and set(direct) >= {'throttle', 'brake', 'steer', 'reverse', 'hand_brake'}:
            # direct_control 来自推理时刻的 ego 状态；跨帧缓存时最多滞后
            # model_period_steps 步。不二次解算（避免破坏官方链路），但在
            # telemetry 中如实标记，便于闭环数据分析识别控制滞后。
            if age > 0.05:
                telemetry['direct_control_stale'] = True
                telemetry['direct_control_age_s'] = float(age)
            control = sanitize_control(direct)
            telemetry['control_mode'] = 'direct_control'
        else:
            # 横向控制路线来源：model=模型预测 route（旧行为），
            # global=官方 dense route（直接压全局横向误差，防右漂/越车道）。
            # 只在 global 且官方 route 有效时切换，异常自动回退 model。
            steer_route = route_cur
            mode = str(getattr(self.control_settings, 'steer_route_mode',
                               'model') or 'model').strip().lower()
            global_route = getattr(model_input, 'route_ego', None)
            if mode == 'global' and global_route is not None:
                try:
                    candidate = np.asarray(global_route, dtype=np.float64)
                except (TypeError, ValueError):
                    candidate = None
                if (candidate is not None and candidate.ndim == 2
                        and candidate.shape[0] >= 2 and candidate.shape[1] >= 2
                        and np.all(np.isfinite(candidate[:2, :2]))):
                    steer_route = candidate
            telemetry['steer_route_mode'] = mode
            control = self.controller.control(
                steer_route, traj_cur, float(ego.speed), dt,
                float(getattr(ego, 'accel', 0.0) or 0.0))
            telemetry['control_mode'] = 'trajectory_controller'
            telemetry['controller_decision'] = dict(
                getattr(self.controller, 'last_decision', {}) or {})
        # 安全决策统一由 runtime 的 SafetyLayer 执行；policy 只负责控制，
        # 避免 SafetyMonitor / SafetyLayer 两层重复刹车与 already_braking 冲突。
        return sanitize_control(control), telemetry

    def _infer(self, model_input: ModelInput, telemetry: dict[str, Any]) -> None:
        """调用后端；异常时降级到规则后端。

        降级分两级：
        1. 单次异常：立即用规则后端生成当前帧轨迹，保持车辆可控；
        2. 连续异常超过阈值：永久切换到规则后端，不再尝试重型模型。
        """
        if self._permanent_fallback:
            self._switch_to_rule_backend()
            self._infer_rule(model_input, telemetry)
            return

        try:
            prediction = self.backend.infer(model_input)
            self._model_calls += 1
            self._consecutive_errors = 0
            if prediction is not None:
                self._prediction = prediction
            return
        except Exception as exc:  # noqa: BLE001 - 交给降级处理
            reason = '%s: %s' % (type(exc).__name__, exc)
            if not bool(getattr(self.settings, 'fallback_on_error', True)):
                raise
            self._consecutive_errors += 1
            self._fallback_calls += 1
            telemetry['degraded'] = True
            telemetry['reason'] = 'backend_error:' + reason

        max_errors = max(1, int(getattr(self.settings, 'max_consecutive_errors', 5) or 5))
        if self._consecutive_errors >= max_errors:
            self._permanent_fallback = True
            print('[policy] backend failed %d times; permanent rule fallback'
                  % self._consecutive_errors, flush=True)
            self._switch_to_rule_backend()
            self._infer_rule(model_input, telemetry)
        else:
            # 单次异常只临时用规则后端生成本帧轨迹，不关闭/替换原 backend；
            # 下一次模型周期仍会重试，避免一次网络抖动整局静默降级。
            self._infer_rule(model_input, telemetry,
                             backend=self._get_rule_backend())

    def _get_rule_backend(self):
        if self._rule_backend is None:
            from .models.rule_backend import RuleBackend
            self._rule_backend = RuleBackend(self.settings)
        return self._rule_backend

    def _switch_to_rule_backend(self) -> None:
        """切到规则后端；先释放重型模型占用的 GPU 显存。"""
        if type(self.backend).__name__ == 'RuleBackend':
            self._rule_backend = self.backend
            return
        try:
            self.backend.close()
        except Exception:
            pass
        from .models.rule_backend import RuleBackend
        self.backend = RuleBackend(self.settings)
        self._rule_backend = self.backend

    def _infer_rule(self, model_input: ModelInput, telemetry: dict[str, Any],
                    backend: Any | None = None) -> None:
        """用规则后端生成兜底轨迹；极端情况下给零轨迹（刹停）。"""
        rule_backend = backend if backend is not None else self._get_rule_backend()
        try:
            self._prediction = rule_backend.infer(model_input)
        except Exception as exc:  # 规则后端理论上不会失败；仍保证有轨迹
            self._prediction = TrajectoryPrediction(
                traj=np.zeros((6, 2), dtype=np.float32),
                route=np.zeros((20, 2), dtype=np.float32),
                source='emergency',
                timestamp=float(model_input.timestamp),
                ego_pose=tuple(model_input.ego_pose),
                meta={'target_speed': 0.0},
            )
            telemetry['degraded'] = True
            prior = str(telemetry.get('reason') or '')
            telemetry['reason'] = (prior + ';' if prior else '') + (
                'rule_failed:%s' % type(exc).__name__)


__all__ = ['AsyncPolicy']
