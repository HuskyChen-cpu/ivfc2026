# -*- coding: utf-8 -*-
"""规则式安全层（与 CE 决策头解耦）。

设计目标：无论 AutoMoT/CE 决策头当前输出什么，都必须经过本层才会下发到
SDK。本层只依赖 ``request``、模型给出的 ``proposed_control`` 和可选的
``prediction``，不读写任何模型内部状态，也不要求修改官方协议。

介入顺序（见 runtime.run_step）：

    policy.step(...)
      -> sanitize_control(...)          # 保证五字段合法
      -> SafetyLayer(request, control, prediction)
      -> SDK 返回

实现的安全规则（优先级从高到低）：

1. ``ttc_brake`` / ``aeb_brake``：前向碰撞时间 TTC < ``ttc_threshold``
   （默认 0.8s）时强制 ``brake=1.0, throttle=0``；静态障碍阈值略宽，
   动态车辆只有接近速度 > ``dynamic_closing_min``（默认 2m/s）才 AEB，
   同速跟车不触发；
2. ``emergency_brake``：碰撞锥（随 x 展宽）内障碍距离小于
   ``emergency_brake_distance``；并行墙体与 ego 足迹内的自车点不计入；
3. ``front_corridor``：走廊内有障碍且自车在移动时减速（部分刹车）；
4. 输入有效性：GPS 失效超过 ``gps_max_age`` 或预测过期超过
   ``prediction_max_age`` 时停车。

**已删除的重复功能**（官方 MOTAgent 已自带，见
``third_party/AutoMoT-release/leaderboard/team_code/mot_b2d_agent.py``）：

* 红灯：官方 fixed-rig request 没有 traffic light API，本层不再实现；
* 卡死倒车/蠕行：由官方 ``ParkingEscape``（stuck_detector + force_move）
  负责，本层不再重复；
* 12m/s 硬限速：官方 ``run_step`` 的 35km/h 限速由 AutoMoT backend 执行。

避免双重刹车：安全层介入时若模型 ``brake`` 已大于
``already_brake_threshold``（默认 0.8），只记录 ``already_braking`` 而不再
叠加覆盖，防止模型与安全层双重刹车导致车辆卡死。

所有覆盖都记录到 :attr:`SafetyLayer.last_telemetry` / :attr:`events`，并在
挂载 ``EventLogger`` 后写入 ``agent_events.jsonl``，事件固定带
``source='safety_layer'`` 和触发原因。``IVFC_SAFETY_LAYER=0`` 可整层直通，
用于 A/B 对照（直通路径仍然规整控制量为合法五字段）。

本模块只依赖 numpy 与同包内已有模块，不导入 torch，不访问 CARLA。
"""
from __future__ import annotations

import math
import os
from collections import deque
from dataclasses import dataclass
from typing import Any

import numpy as np

from .controller import CONTROL_KEYS, sanitize_control

# 事件里的固定标识，便于在遥测中区分规则覆盖与模型输出。
SOURCE = 'safety_layer'
_LAYER_ENV = 'IVFC_SAFETY_LAYER'

# 覆盖原因的优先级（数字越小优先级越高）。
_REASON_ORDER = {
    'gps_invalid': 0,
    'prediction_stale': 0,
    'ttc_brake': 1,
    'aeb_brake': 2,
    'emergency_brake': 3,
    'front_corridor': 4,
}
# 已经刹车的阈值：模型输出高于该值时安全层不再叠加覆盖。
_ALREADY_BRAKE_THRESHOLD = 0.8
# 前雷达在 ego 系 x 方向约 2.0184m 处；用于扣除静止目标的径向速度分量。
_RADAR_FRONT_MOUNT_X = 2.0184


def _finite_float(value: Any, default: float = 0.0) -> float:
    try:
        out = float(value)
    except (TypeError, ValueError):
        return float(default)
    if not math.isfinite(out):
        return float(default)
    return out


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    return raw.strip().lower() in ('1', 'true', 'yes', 'on')


def _env_float(name: str, default: float) -> float:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw)
    except ValueError:
        return default


@dataclass
class SafetyLayerConfig:
    """安全层阈值；默认值均为保守值，可通过配置对象或环境变量覆盖。"""

    enabled: bool = True
    # TTC 刹车：ttc < ttc_threshold 时全力刹车。自车速度低于
    # ttc_min_speed 时不算 TTC（避免静止时邻居障碍物导致误刹）。
    ttc_threshold: float = 0.8
    ttc_min_speed: float = 0.5
    # 静态障碍（速度≈0 的点云簇 / 雷达点）的 TTC 阈值放宽量（秒）。
    static_ttc_margin: float = 0.1
    # 动态车辆只有接近速度 > dynamic_closing_min 才触发 AEB；同速跟车不触发。
    dynamic_closing_min: float = 2.0
    # 动态 AEB 的最远触发距离（米）：高接近速度但距离远时不提前刹停。
    dynamic_aeb_distance: float = 20.0
    # 可选：要求动态 AEB 的 TTC 不小于该值才提前介入；默认 0 表示不限制
    # （动态车辆仍由“接近速度 > 2m/s”这一条 gating）。
    dynamic_aeb_min_ttc: float = 0.0
    # 雷达径向速度绝对值大于该值才认为“速度显著”；单位 m/s。
    dynamic_speed_epsilon: float = 0.3
    # LiDAR 簇的“车辆形状”判据：宽 / 高 / 长（米）。用于识别同速跟车。
    vehicle_min_width: float = 1.0
    vehicle_min_height: float = 0.8
    vehicle_max_length: float = 8.0
    # 模型已在该刹车阈值以上时不再叠加安全层覆盖。
    already_brake_threshold: float = _ALREADY_BRAKE_THRESHOLD
    # TTC 的最远扫描距离；高速时按 speed * ttc_threshold 动态扩展。
    max_ttc_distance: float = 30.0
    # 前向走廊与紧急距离。
    # 1.2m 过短：1.5m 的贴脸障碍不会触发硬刹，存在安全风险；这里恢复到
    # 2.0m（仍比旧值 2.5m 保守，避免远处静态障碍把车锁在原地）。
    emergency_brake_distance: float = 2.0
    front_obstacle_distance: float = 2.5
    front_corridor_half_width: float = 1.6
    front_corridor_max_height: float = 2.2
    # 碰撞锥：用于 emergency/TTC 的实际半宽随 x 增长：
    #   half(x) = min(front_corridor_half_width,
    #                 ego_half_width + corridor_cone_slope * x)
    # 固定半宽会把并行墙体/护栏在 x≈0 处误判为正前方障碍。
    # ego 系 x 小于该值视为自车足迹内的点。runtime 注入的 lidar_ego /
    # radar_ego 以车辆 Actor 原点为原点；MKZ 半车长约 2.465m，前保险杠
    # 在 ego 系 x≈2.465m。距离阈值按“保险杠前 gap”解释，返回 gap。
    min_forward_distance: float = 2.465
    ego_half_width: float = 0.95        # 米；锥形起始半宽
    corridor_cone_slope: float = 0.10   # 半宽随 x 增长斜率
    # ---- 输入有效性（原 SafetyMonitor 的 GPS/预测规则）----
    gps_max_age: float = 15.0           # 秒；GPS 失效后的航位推算容差
    prediction_max_age: float = 1.0     # 秒；预测过期
    corridor_slow_brake: float = 0.5
    corridor_min_speed: float = 1.0
    # LiDAR 地面剔除：走廊内 z 分位数作为地面高度，仅保留高出地面
    # ground_clearance 且低于 ground_clearance + max_height 的点。
    min_obstacle_points: int = 5
    # 雷达-only 静态回波最少点数。实测 S3/S6/S7/S1/S2/S8 等场景中，
    # 雷达在地面/路缘/护栏产生 1-15 点（距离 2.4-4.3m）静态杂波，
    # 若直接按 static TTC 会周期性硬刹；将阈值提高到 32 点并把抑制窗口
    # 从 4.2m 放宽到 4.8m（覆盖 4.8m/s * 0.9s 的 4.32m 触发边界），
    # 仅保留 LiDAR 确认或超密集回波（<0.8m 紧急制动仍保留）。
    static_radar_min_points: int = 32
    # A LiDAR obstacle only confirms a radar-only static return when it is at
    # a comparable range.  S7 shows dense radar ghosts at 2.5-3.8 m while the
    # LiDAR sees the real dynamic lead vehicle around 4.6-5 m; a 1.5 m band
    # still let the ghost count as confirmed and caused periodic full-brake
    # pulses.  Keep same-object confirmation tight (0.5 m); real LiDAR static
    # obstacles still produce their own TTC from the LiDAR branch.
    radar_lidar_confirm_margin_m: float = 0.5
    ground_clearance: float = 0.5
    ground_z_percentile: float = 20.0
    # 内存中保留的最近事件条数。
    max_events: int = 512

    @classmethod
    def from_config(cls, config: Any = None) -> 'SafetyLayerConfig':
        """从 AgentConfig / SafetySettings / dict / None 构造阈值。

        优先读取传入配置，再用环境变量覆盖。这样既兼容现有
        ``AgentConfig.safety``（已含 emergency / corridor 阈值），也允许
        独立使用本模块而无需改配置类。
        """
        out = cls()
        if config is None:
            source: Any = None
        elif isinstance(config, dict):
            source = config.get('safety', config)
        else:
            source = getattr(config, 'safety', config)

        mapping = (
            ('enabled', ('enabled',), bool),
            ('ttc_threshold', ('ttc_threshold',), float),
            ('ttc_min_speed', ('ttc_min_speed',), float),
            ('static_ttc_margin', ('static_ttc_margin',), float),
            ('dynamic_closing_min', ('dynamic_closing_min',), float),
            ('dynamic_aeb_distance', ('dynamic_aeb_distance',), float),
            ('dynamic_aeb_min_ttc', ('dynamic_aeb_min_ttc',), float),
            ('dynamic_speed_epsilon', ('dynamic_speed_epsilon',), float),
            ('vehicle_min_width', ('vehicle_min_width',), float),
            ('vehicle_min_height', ('vehicle_min_height',), float),
            ('vehicle_max_length', ('vehicle_max_length',), float),
            ('brake_hysteresis', ('brake_hysteresis',), float),
            ('stuck_release_time', ('stuck_release_time',), float),
            ('stuck_release_ramp', ('stuck_release_ramp',), float),
            ('stuck_speed', ('stuck_speed',), float),
            ('already_brake_threshold', ('already_brake_threshold',), float),
            ('max_ttc_distance', ('max_ttc_distance',), float),
            ('emergency_brake_distance', ('emergency_brake_distance',), float),
            ('front_obstacle_distance', ('front_obstacle_distance',), float),
            ('front_corridor_half_width', ('front_corridor_half_width',), float),
            ('front_corridor_max_height', ('front_corridor_max_height',), float),
            ('min_forward_distance', ('min_forward_distance',), float),
            ('ego_half_width', ('ego_half_width',), float),
            ('corridor_cone_slope', ('corridor_cone_slope',), float),
            ('gps_max_age', ('max_gps_age', 'gps_max_age'), float),
            ('prediction_max_age', ('max_prediction_age', 'prediction_max_age'), float),
            ('corridor_slow_brake', ('corridor_slow_brake',), float),
            ('corridor_min_speed', ('corridor_min_speed',), float),
            ('min_obstacle_points', ('min_obstacle_points',), int),
            ('static_radar_min_points', ('static_radar_min_points',), int),
            ('radar_lidar_confirm_margin_m',
             ('radar_lidar_confirm_margin_m',), float),
            ('ground_clearance', ('ground_clearance',), float),
            ('ground_z_percentile', ('ground_z_percentile',), float),
            ('max_events', ('max_events',), int),
        )
        for field_name, aliases, kind in mapping:
            value = None
            if isinstance(source, dict):
                for alias in aliases:
                    if alias in source:
                        value = source[alias]
                        break
            else:
                for alias in aliases:
                    if hasattr(source, alias):
                        value = getattr(source, alias)
                        break
            if value is None:
                continue
            try:
                if kind is bool:
                    setattr(out, field_name, _env_bool_val(value))
                elif kind is int:
                    setattr(out, field_name, int(value))
                else:
                    setattr(out, field_name, float(value))
            except (TypeError, ValueError):
                pass

        out.enabled = _env_bool(_LAYER_ENV, out.enabled)
        out.ttc_threshold = max(0.0, _env_float('IVFC_TTC_THRESHOLD', out.ttc_threshold))
        out.ttc_min_speed = max(0.0, _env_float('IVFC_TTC_MIN_SPEED', out.ttc_min_speed))
        out.static_ttc_margin = max(
            0.0, _env_float('IVFC_STATIC_TTC_MARGIN', out.static_ttc_margin))
        out.dynamic_closing_min = max(
            0.0, _env_float('IVFC_DYNAMIC_CLOSING_MIN', out.dynamic_closing_min))
        out.dynamic_aeb_distance = max(
            0.0, _env_float('IVFC_DYNAMIC_AEB_DISTANCE', out.dynamic_aeb_distance))
        out.dynamic_aeb_min_ttc = max(
            0.0, _env_float('IVFC_DYNAMIC_AEB_MIN_TTC', out.dynamic_aeb_min_ttc))
        out.dynamic_speed_epsilon = max(
            0.0, _env_float('IVFC_DYNAMIC_SPEED_EPS', out.dynamic_speed_epsilon))
        out.vehicle_min_width = max(
            0.0, _env_float('IVFC_VEHICLE_MIN_WIDTH', out.vehicle_min_width))
        out.vehicle_min_height = max(
            0.0, _env_float('IVFC_VEHICLE_MIN_HEIGHT', out.vehicle_min_height))
        out.vehicle_max_length = max(
            0.0, _env_float('IVFC_VEHICLE_MAX_LENGTH', out.vehicle_max_length))
        out.already_brake_threshold = min(1.0, max(0.0, _env_float(
            'IVFC_ALREADY_BRAKE_THRESHOLD', out.already_brake_threshold)))
        out.max_ttc_distance = max(
            0.0, _env_float('IVFC_MAX_TTC_DISTANCE', out.max_ttc_distance))
        out.emergency_brake_distance = max(
            0.0, _env_float('IVFC_EMERGENCY_BRAKE_DISTANCE', out.emergency_brake_distance))
        out.front_obstacle_distance = max(
            0.0, _env_float('IVFC_FRONT_OBSTACLE_DISTANCE', out.front_obstacle_distance))
        out.front_corridor_half_width = abs(
            _env_float('IVFC_FRONT_CORRIDOR_HALF_WIDTH', out.front_corridor_half_width))
        out.front_corridor_max_height = max(
            0.0, _env_float('IVFC_FRONT_CORRIDOR_MAX_HEIGHT', out.front_corridor_max_height))
        out.min_forward_distance = max(
            0.0, _env_float('IVFC_MIN_FORWARD_DISTANCE', out.min_forward_distance))
        out.ego_half_width = max(
            0.0, _env_float('IVFC_EGO_HALF_WIDTH', out.ego_half_width))
        out.corridor_cone_slope = max(
            0.0, _env_float('IVFC_CORRIDOR_CONE_SLOPE', out.corridor_cone_slope))
        out.gps_max_age = max(
            0.0, _env_float('IVFC_SAFETY_MAX_GPS_AGE', out.gps_max_age))
        out.prediction_max_age = max(
            0.0, _env_float('IVFC_MAX_PREDICTION_AGE', out.prediction_max_age))
        out.corridor_slow_brake = min(1.0, max(
            0.0, _env_float('IVFC_CORRIDOR_SLOW_BRAKE', out.corridor_slow_brake)))
        out.corridor_min_speed = max(
            0.0, _env_float('IVFC_CORRIDOR_MIN_SPEED', out.corridor_min_speed))
        out.min_obstacle_points = max(1, _env_int(
            'IVFC_SAFETY_MIN_OBSTACLE_POINTS', out.min_obstacle_points))
        out.static_radar_min_points = max(1, _env_int(
            'IVFC_STATIC_RADAR_MIN_POINTS', out.static_radar_min_points))
        out.radar_lidar_confirm_margin_m = max(0.0, _env_float(
            'IVFC_RADAR_LIDAR_CONFIRM_MARGIN_M',
            out.radar_lidar_confirm_margin_m))
        return out


def _env_bool_val(value: Any) -> bool:
    if isinstance(value, str):
        return value.strip().lower() in ('1', 'true', 'yes', 'on')
    return bool(value)


@dataclass
class _Override:
    reason: str
    brake: float
    hard: bool
    detail: str = ''


class SafetyLayer:
    """模型输出之后的规则安全覆盖层。

    ``__call__(request, proposed_control, prediction)`` 永远返回一组合法的
    五字段控制量，永不抛异常。``prediction`` 可为 ``None``：本层的安全规则
    不依赖模型轨迹，只在其 ``meta`` 里可选地查找信号灯信息。
    """

    def __init__(self, config: Any = None, logger: Any = None):
        self.config = SafetyLayerConfig.from_config(config)
        self.logger = logger
        self.events: deque[dict[str, Any]] = deque(maxlen=max(1, self.config.max_events))
        self.last_telemetry: dict[str, Any] = self._empty_telemetry()
        self._signal_warning_logged = False
        self._error_logged = False
        self._already_braking_logged = False
        self._trace_logger = None
        self._last_obstacle_lateral = None
        self._last_obstacle_source = ''
        self._last_ground_points = None
        self._last_raw_distance = None
        self._last_delay_compensation = 0.0
        self._last_lidar_age = 0.0
        self._last_radar_age = 0.0
        self._reset_brake_state()

    def set_logger(self, logger: Any) -> None:
        """挂载 ``EventLogger``；未挂载时覆盖原因仍写入 ``last_telemetry``。"""
        self.logger = logger

    def set_trace_logger(self, logger: Any) -> None:
        """挂载独立的 ``SafetyTraceLogger``；只写文件，不影响控制。"""
        self._trace_logger = logger

    def reset(self) -> None:
        """新 episode 时清空告警去重标记、时钟与刹车迟滞状态。"""
        self._signal_warning_logged = False
        self._error_logged = False
        self._already_braking_logged = False
        self._reset_brake_state()
        self.last_telemetry = self._empty_telemetry()

    def _reset_brake_state(self) -> None:
        """兼容旧调用；当前层不再维护迟滞/蠕行锁存。"""
        pass

    @property
    def enabled(self) -> bool:
        """每次调用都读取环境变量，允许进程内 A/B 开关即时生效。"""
        raw = os.environ.get(_LAYER_ENV)
        if raw is not None and raw.strip():
            # 环境变量显式设置时始终以它为准，允许进程内 A/B 来回切换。
            return raw.strip().lower() not in ('0', 'false', 'no', 'off')
        return bool(self.config.enabled)

    # ------------------------------------------------------------------
    # 主入口
    # ------------------------------------------------------------------
    def __call__(
        self,
        request: Any,
        proposed_control: Any,
        prediction: Any = None,
    ) -> dict:
        base = sanitize_control(proposed_control)
        telemetry = self._empty_telemetry(request, base)
        control = base
        trace = self._trace_base(request, base)
        speed = 0.0
        speed_known = False
        distance = None
        overrides: list[_Override] = []
        try:
            if not self.enabled:
                # A/B 关闭后立即清除锁存，重新打开时不会延续旧的刹车状态。
                self._reset_brake_state()
                telemetry['reason'] = 'disabled'
                telemetry['enabled'] = False
                return base

            speed = self._ego_speed(request)
            speed_known = self._speed_known(request)
            telemetry['speed'] = speed if speed_known else None
            trace['input']['speed'] = float(speed) if speed_known else None

            # ---- 输入有效性（原 SafetyMonitor 规则，合并到这里）----
            gps_valid = bool(request.get('gps_valid', True)) \
                if isinstance(request, dict) else True
            gps_age = request.get('gps_age') if isinstance(request, dict) else None
            try:
                gps_age_f = float(gps_age) if gps_age is not None else None
            except (TypeError, ValueError):
                gps_age_f = None
            telemetry['gps_valid'] = gps_valid
            trace['input']['gps_valid'] = gps_valid
            trace['input']['gps_age'] = gps_age_f
            if (not gps_valid
                    and (gps_age_f is None or gps_age_f > self.config.gps_max_age)):
                overrides.append(_Override(
                    'gps_invalid', 1.0, True,
                    'gps invalid, age=%s > %.1fs' % (
                        'unknown' if gps_age_f is None else '%.2fs' % gps_age_f,
                        self.config.gps_max_age)))

            pred_valid = bool(request.get('prediction_valid', True)) \
                if isinstance(request, dict) else True
            pred_age = request.get('prediction_age') if isinstance(request, dict) else None
            try:
                pred_age_f = float(pred_age) if pred_age is not None else None
            except (TypeError, ValueError):
                pred_age_f = None
            telemetry['prediction_valid'] = pred_valid
            trace['input']['prediction_valid'] = pred_valid
            trace['input']['prediction_age'] = pred_age_f
            if (not pred_valid
                    or (pred_age_f is not None
                        and pred_age_f > self.config.prediction_max_age)):
                overrides.append(_Override(
                    'prediction_stale', 1.0, True,
                    'prediction invalid/stale, age=%s > %.2fs' % (
                        'unknown' if pred_age_f is None else '%.2fs' % pred_age_f,
                        self.config.prediction_max_age)))

            (distance, point_count, ttc, closing,
             obstacle_kind) = self._front_obstacle_ex(request, speed)
            delay_comp = float(getattr(self, '_last_delay_compensation', 0.0) or 0.0)
            telemetry['obstacle_distance'] = distance
            telemetry['obstacle_distance_raw'] = getattr(
                self, '_last_raw_distance', None)
            telemetry['delay_compensation_m'] = delay_comp
            telemetry['lidar_age_s'] = float(
                getattr(self, '_last_lidar_age', 0.0) or 0.0)
            telemetry['radar_age_s'] = float(
                getattr(self, '_last_radar_age', 0.0) or 0.0)
            telemetry['obstacle_points'] = point_count
            telemetry['ttc'] = ttc
            telemetry['closing_speed'] = closing
            telemetry['obstacle_kind'] = obstacle_kind
            telemetry['obstacle_lateral_m'] = self._last_obstacle_lateral
            telemetry['obstacle_source'] = getattr(
                self, '_last_obstacle_source', '')
            fixed_distance = self._fixed_corridor_distance(request)
            telemetry['fixed_corridor_distance'] = fixed_distance
            telemetry['fixed_would_brake'] = bool(
                fixed_distance is not None
                and fixed_distance < self.config.emergency_brake_distance)
            trace['input']['obstacle'] = {
                'distance': distance,
                'raw_distance': getattr(self, '_last_raw_distance', None),
                'delay_compensation_m': delay_comp,
                'lidar_age_s': float(getattr(self, '_last_lidar_age', 0.0) or 0.0),
                'radar_age_s': float(getattr(self, '_last_radar_age', 0.0) or 0.0),
                'points': point_count,
                'lateral': self._last_obstacle_lateral,
                'kind': obstacle_kind,
                'source': getattr(self, '_last_obstacle_source', ''),
                'ttc': ttc,
                'closing': closing,
            }
            trace['input']['fixed_corridor_distance'] = fixed_distance
            trace['input']['fixed_would_brake'] = telemetry['fixed_would_brake']

            if ttc is not None:
                limit = self.config.ttc_threshold
                if obstacle_kind == 'static':
                    limit += self.config.static_ttc_margin
                # 动态车辆同速跟车（接近速度不高）不触发 AEB，避免误刹。
                if (0.0 <= ttc < limit
                        and (obstacle_kind != 'dynamic'
                             or closing > self.config.dynamic_closing_min)):
                    overrides.append(_Override(
                        'ttc_brake', 1.0, True, 'ttc=%.2fs < %.2fs (%s%s)' % (
                            ttc, limit, obstacle_kind,
                            ', age_comp=%.2fm' % delay_comp
                            if delay_comp > 0.0 else '')))
            if (obstacle_kind == 'dynamic' and distance is not None
                    and closing > self.config.dynamic_closing_min
                    and distance <= self.config.dynamic_aeb_distance
                    and ttc is not None
                    and ttc >= self.config.dynamic_aeb_min_ttc):
                # 高相对速度的前车急刹：即使 TTC 尚未到 0.8s 也提前接管。
                overrides.append(_Override(
                    'aeb_brake', 1.0, True,
                    'dynamic obstacle closing=%.2fm/s > %.2fm/s at %.2fm' % (
                        closing, self.config.dynamic_closing_min, distance)))

            if distance is not None:
                if distance < self.config.emergency_brake_distance:
                    overrides.append(_Override(
                        'emergency_brake', 1.0, True,
                        'obstacle %.2fm < %.2fm' % (
                            distance, self.config.emergency_brake_distance)))
                elif (distance < self.config.front_obstacle_distance
                      and speed > self.config.corridor_min_speed):
                    overrides.append(_Override(
                        'front_corridor', self.config.corridor_slow_brake, False,
                        'obstacle %.2fm in front corridor' % distance))

            # ---- 官方 ParkingEscape / force_move 优先 ----
            # 官方 MOTAgent 的 parking escape / force_move 会主动给油、松刹，
            # 目的就是顶开/脱离当前卡住位置。如果我们的静态障碍 safety 再次
            # 压 brake=1，官方的脱困会被完全抵消。因此 parking/force_move
            # 激活时，只保留 GPS/预测和动态目标 AEB，静态障碍规则让位。
            parking = request.get('parking') if isinstance(request, dict) else None
            parking = parking if isinstance(parking, dict) else {}
            parking_active = bool(parking.get('active') or parking.get('force_move'))
            yielded = False
            if parking_active and overrides:
                kept: list[_Override] = []
                for item in overrides:
                    if item.reason in ('gps_invalid', 'prediction_stale'):
                        kept.append(item)
                    elif item.reason in ('ttc_brake', 'aeb_brake') \
                            and obstacle_kind == 'dynamic':
                        kept.append(item)
                yielded = len(kept) != len(overrides)
                overrides = kept
            telemetry['parking_active'] = parking_active
            telemetry['safety_yielded_to_parking'] = yielded

            # ---- 最终决策 ----
            if overrides:
                primary = sorted(
                    overrides, key=lambda item: _REASON_ORDER.get(item.reason, 99))[0]
                brake = max(0.0, min(1.0, max(item.brake for item in overrides)))
                hard = any(item.hard for item in overrides)
                if base['brake'] > self.config.already_brake_threshold:
                    # 模型已经在刹车：不再叠加安全层覆盖，避免双重刹车卡死。
                    # 注意：这个分支会让第二层看不到上游的固定走廊判断；
                    # trace 里会同时记录 fixed_corridor / cone 两个 would-be 结果。
                    telemetry['already_braking'] = True
                    telemetry['applied'] = False
                    telemetry['reason'] = 'already_braking'
                    telemetry['reasons'] = [
                        'already_braking'] + [item.reason for item in overrides]
                    telemetry['details'] = ['base brake=%.2f > %.2f, skip stacking' % (
                        base['brake'], self.config.already_brake_threshold)]
                    telemetry['details'].extend(item.detail for item in overrides)
                    telemetry['brake'] = float(base['brake'])
                    if not self._already_braking_logged:
                        telemetry['_force_log'] = True
                        self._already_braking_logged = True
                    control = base
                else:
                    telemetry['applied'] = True
                    telemetry['reason'] = primary.reason
                    telemetry['reasons'] = [item.reason for item in overrides]
                    telemetry['details'] = [item.detail for item in overrides]
                    telemetry['brake'] = brake
                    control = self._brake_override(base, brake, hard)
            else:
                control = base
        except Exception as exc:  # noqa: BLE001 - 安全层的异常不能中断 Step
            telemetry['warnings'].append('safety_layer_error:%s' % type(exc).__name__)
            telemetry['_force_log'] = True
            if not self._error_logged:
                self._error_logged = True
            trace['error'] = '%s: %s' % (type(exc).__name__, exc)
            control = base
        finally:
            self._publish(telemetry)
            self._write_trace(trace, telemetry, control)
        return control

    # ------------------------------------------------------------------
    # 前向障碍 / TTC
    # ------------------------------------------------------------------
    @staticmethod
    def _speed_candidates(request: Any) -> list[Any]:
        if not isinstance(request, dict):
            return []
        candidates: list[Any] = [request.get('speed'), request.get('ego_speed')]
        sensors = request.get('sensors')
        if isinstance(sensors, dict):
            sample = sensors.get('speed')
            if isinstance(sample, dict):
                candidates.append(sample.get('data'))
            else:
                candidates.append(getattr(sample, 'data', None))
        return candidates

    @classmethod
    def _ego_speed(cls, request: Any) -> float:
        for candidate in cls._speed_candidates(request):
            if candidate is None:
                continue
            try:
                arr = np.asarray(candidate, dtype=np.float64)
            except (TypeError, ValueError):
                continue
            if arr.size == 0:
                continue
            value = _finite_float(arr.reshape(-1)[0], float('nan'))
            if math.isfinite(value):
                return max(0.0, value)
        return 0.0

    @classmethod
    def _speed_known(cls, request: Any) -> bool:
        """是否真的拿到了车速：区分“车速为 0”与“根本没有速度数据”。"""
        for candidate in cls._speed_candidates(request):
            if candidate is None:
                continue
            try:
                arr = np.asarray(candidate, dtype=np.float64)
            except (TypeError, ValueError):
                continue
            if arr.size == 0:
                continue
            if math.isfinite(_finite_float(arr.reshape(-1)[0], float('nan'))):
                return True
        return False

    @staticmethod
    def _delay_comp_enabled(request: Any) -> bool:
        """延迟补偿只对 news8 启用；其它场景默认完全不变。"""
        if not isinstance(request, dict):
            return False
        flag = request.get('sensor_delay_compensation')
        if flag is not None:
            return bool(flag)
        task_id = str(request.get('task_id') or '')
        if not task_id:
            task = request.get('task')
            if isinstance(task, dict):
                task_id = str(task.get('task_id') or '')
        return task_id.strip().lower().startswith('news8-')

    @staticmethod
    def _sample_get(sample: Any, key: str, default: Any = None) -> Any:
        if isinstance(sample, dict):
            return sample.get(key, default)
        return getattr(sample, key, default)

    @classmethod
    def _front_sensor_ages(cls, request: Any) -> tuple[float, float]:
        """取（lidar_age_s, radar_age_s）；非 news8 或数据缺失返回 0。"""
        if not isinstance(request, dict) or not cls._delay_comp_enabled(request):
            return 0.0, 0.0

        def _age(value):
            try:
                out = float(value)
            except (TypeError, ValueError):
                return None
            return out if math.isfinite(out) and out > 0.0 else None

        lidar_age = _age(request.get('lidar_age'))
        radar_age = _age(request.get('radar_age'))
        ages = request.get('sensor_ages')
        if isinstance(ages, dict):
            if lidar_age is None:
                found = [_age(v) for k, v in ages.items()
                         if 'lidar' in str(k).lower()]
                found = [v for v in found if v is not None]
                if found:
                    lidar_age = max(found)
            if radar_age is None:
                found = [_age(v) for k, v in ages.items()
                         if 'radar' in str(k).lower()
                         and 'front' in str(k).lower()]
                found = [v for v in found if v is not None]
                if not found:
                    found = [_age(v) for k, v in ages.items()
                             if 'radar' in str(k).lower()]
                    found = [v for v in found if v is not None]
                if found:
                    radar_age = max(found)
        # 离线/直接调用安全层时，可从原始传感器 timestamp 推算 age。
        sensors = request.get('sensors')
        sim_time_raw = request.get('simulation_time')
        if isinstance(sensors, dict) and sim_time_raw is not None:
            try:
                sim_time = float(sim_time_raw)
            except (TypeError, ValueError):
                sim_time = None
            if sim_time is not None and math.isfinite(sim_time):
                if lidar_age is None:
                    sample = sensors.get('lidar')
                    if sample is not None and bool(
                            cls._sample_get(sample, 'valid', False)):
                        stamp = cls._sample_get(sample, 'timestamp', None)
                        try:
                            stamp_f = float(stamp)
                        except (TypeError, ValueError):
                            stamp_f = None
                        if stamp_f is not None and math.isfinite(stamp_f):
                            lidar_age = _age(sim_time - stamp_f)
                if radar_age is None:
                    for sid, sample in sensors.items():
                        if 'radar' not in str(sid).lower() \
                                or 'front' not in str(sid).lower():
                            continue
                        if not bool(cls._sample_get(sample, 'valid', False)):
                            continue
                        stamp = cls._sample_get(sample, 'timestamp', None)
                        try:
                            stamp_f = float(stamp)
                        except (TypeError, ValueError):
                            stamp_f = None
                        if stamp_f is not None and math.isfinite(stamp_f):
                            radar_age = _age(sim_time - stamp_f)
                        break
        return float(lidar_age or 0.0), float(radar_age or 0.0)

    def _front_obstacle_ex(
        self, request: Any, speed: float
    ) -> tuple[float | None, int, float | None, float, str]:
        """返回 (最近障碍距离, 障碍点数, TTC, 接近速度, 障碍类别)。

        类别 ``static`` / ``dynamic`` / ``unknown``：

        * LiDAR 簇外形像车辆（宽/高足够、长度合理）判为 ``dynamic``，用于
          识别同速跟车，此时即使 TTC 很短也不刹车；
        * 雷达径向速度绝对值显著（>= ``dynamic_speed_epsilon``）判为
          ``dynamic``，只有接近速度 > ``dynamic_closing_min`` 才 AEB；
        * 速度≈0 的雷达点、非车辆形状的 LiDAR 簇判为 ``static``；
        * 拿不到速度信息时保守按 ``static`` 处理，但 TTC 阈值仍为默认
          0.8s（不凭空放宽到旧的 2.5s，也不误判为高相对速度）。
        """
        cfg = self.config
        self._last_obstacle_lateral = None
        self._last_obstacle_source = ''
        # 供有界绕障使用的、已做地面过滤的全宽度 LiDAR 点（不是仅走廊内）。
        self._last_ground_points = None
        self._last_raw_distance = None
        self._last_delay_compensation = 0.0
        lidar_age_s, radar_age_s = self._front_sensor_ages(request)
        self._last_lidar_age = lidar_age_s
        self._last_radar_age = radar_age_s
        # LiDAR 扫描距离随车速扩展：必须覆盖 speed*(ttc+静态余量) 这段
        # “TTC 判据内”的距离，否则高速时远处障碍落在走廊之外，ttc 遥测为
        # None，既影响判据也丢失安全事件记录。例如 10m/s、ttc=0.8s、
        # 静态余量 0.1s 时需看到 9m 以上的障碍。陈旧点云还要额外覆盖
        # 延迟期间自车已行驶的距离，这样补偿后的有效 gap 才在扫描范围内。
        lidar_scan = max(
            cfg.front_obstacle_distance,
            min(cfg.max_ttc_distance,
                speed * (cfg.ttc_threshold + cfg.static_ttc_margin)
                + max(cfg.emergency_brake_distance, cfg.front_obstacle_distance)
                + speed * lidar_age_s),
        )
        # 雷达可回波远至 max_ttc_distance：必须按接近速度全量程扫描，
        # 否则 20m 外的高速接近目标（前车急刹）完全看不到。
        radar_scan = max(cfg.front_obstacle_distance, cfg.max_ttc_distance,
                         cfg.dynamic_aeb_distance)
        points = self._ego_points(request)
        radar_points, radar_velocity, radar_in_ego = self._radar_front(request)
        distance: float | None = None
        point_count = 0
        closing = 0.0
        nearest_source = ''
        lidar_count = 0
        lidar_distance: float | None = None
        lidar_raw_distance: float | None = None
        vehicle_like = False
        radar_speed_abs = 0.0
        radar_has_velocity = False

        if points is not None and points.shape[0] >= 3:
            try:
                xyz = np.asarray(points, dtype=np.float64)
            except (TypeError, ValueError):
                xyz = np.zeros((0, 3), dtype=np.float64)
            if xyz.ndim == 2 and xyz.shape[0] > 0 and xyz.shape[1] >= 3:
                x, y, z = xyz[:, 0], xyz[:, 1], xyz[:, 2]
                # 锥形走廊：近处只覆盖车宽，远处才放宽到 front_corridor。
                # 并行墙体在 x≈0 处 |y|≈1.5m，旧实现会把它当成 0m 正前方
                # 障碍并永久 emergency_brake；锥形半宽在 x≈0 只有 ~0.95m，
                # 可以正确忽略，而 x=2.4m、y=0.9m 的杆子仍会保留。
                cone_half = np.minimum(
                    cfg.front_corridor_half_width,
                    cfg.ego_half_width + cfg.corridor_cone_slope * x)
                corridor = (
                    np.isfinite(x) & np.isfinite(y) & np.isfinite(z)
                    & (x > cfg.min_forward_distance)
                    & (x < cfg.min_forward_distance + lidar_scan)
                    & (np.abs(y) < cone_half)
                )
                if np.any(corridor):
                    corridor_z = z[corridor]
                    if corridor_z.size >= 8:
                        ground_z = float(np.percentile(
                            corridor_z, cfg.ground_z_percentile))
                    else:
                        ground_z = float(np.min(corridor_z))
                    obstacle = (
                        corridor
                        & (z > ground_z + cfg.ground_clearance)
                        & (z < ground_z + cfg.ground_clearance + cfg.front_corridor_max_height)
                    )
                    # 全宽度地面过滤点：绕障模块需要看到车道两侧的空隙，
                    # 不能只用当前锥形走廊内的点。
                    ground_keep = (
                        np.isfinite(x) & np.isfinite(y) & np.isfinite(z)
                        & (x > cfg.min_forward_distance)
                        & (x < cfg.min_forward_distance + lidar_scan)
                        & (z > ground_z + cfg.ground_clearance)
                        & (z < ground_z + cfg.ground_clearance
                           + cfg.front_corridor_max_height)
                    )
                    if np.any(ground_keep):
                        self._last_ground_points = np.column_stack(
                            (x[ground_keep], y[ground_keep], z[ground_keep]))
                    count = int(np.count_nonzero(obstacle))
                    if count >= cfg.min_obstacle_points:
                        # 阈值统一按“前保险杠前 gap”解释；x 是 Actor 原点
                        # 起算的 ego 坐标，必须减掉前保险杠偏移。
                        lidar_raw_distance = float(
                            np.min(x[obstacle]) - cfg.min_forward_distance)
                        distance = lidar_raw_distance
                        if lidar_age_s > 0.0 and speed > 0.0:
                            comp = float(speed) * lidar_age_s
                            distance = max(0.0, distance - comp)
                            self._last_delay_compensation = max(
                                self._last_delay_compensation, comp)
                        lidar_distance = distance
                        point_count = count
                        lidar_count = count
                        nearest_source = 'lidar'
                        ox, oy, oz = x[obstacle], y[obstacle], z[obstacle]
                        span_y = float(np.max(oy) - np.min(oy))
                        span_z = float(np.max(oz) - np.min(oz))
                        span_x = float(np.max(ox) - np.min(ox))
                        # 最近障碍点的 ego 横向坐标：+y = CARLA 右侧；供 runtime 做
                        # 有界 target 横向偏移。仅用于诊断/避障，不伪造障碍。
                        nearest_local_lidar = int(np.argmin(ox))
                        self._last_obstacle_lateral = float(oy[nearest_local_lidar])
                        vehicle_like = (
                            span_y >= cfg.vehicle_min_width
                            and span_z >= cfg.vehicle_min_height
                            and span_x <= cfg.vehicle_max_length
                        )

        # 雷达不受 LiDAR 地面高度过滤影响：前向雷达本就只回波目标。
        radar_closing = 0.0
        radar_distance: float | None = None
        radar_raw_distance: float | None = None
        radar_speed_known = False
        radar_dynamic = False
        if radar_points is not None and radar_points.shape[0] > 0:
            rx = radar_points[:, 0]
            ry = radar_points[:, 1]
            rz = radar_points[:, 2] if radar_points.shape[1] >= 3 \
                else np.zeros_like(rx)
            # radar_ego 与 lidar_ego 一样以 Actor 原点为原点；raw 雷达
            # depth 已经以雷达面为起点，不能再减保险杠偏移。
            radar_base = cfg.min_forward_distance if radar_in_ego else 0.0
            radar_cone_half = np.minimum(
                cfg.front_corridor_half_width,
                cfg.ego_half_width + cfg.corridor_cone_slope * rx)
            radar_corridor = (
                np.isfinite(rx) & np.isfinite(ry) & np.isfinite(rz)
                & (rx > radar_base)
                & (rx <= radar_base + radar_scan)
                & (np.abs(ry) < radar_cone_half)
                # 雷达高度过滤：剔除地面/车顶杂波，避免把静止回波当车辆。
                & (rz > -1.0) & (rz < 3.0)
            )
            if np.any(radar_corridor):
                velocity = radar_velocity[radar_corridor] \
                    if radar_velocity is not None else None
                # 先按过滤后的下标取最近点，再用同一局部下标取速度，
                # 否则走廊外的回波会让速度取错索引（甚至越界）。
                filtered_rx = rx[radar_corridor]
                filtered_ry = ry[radar_corridor]
                if filtered_rx.size > 0:
                    # 防御：速度数组长度必须与过滤后的点一一对应；
                    # 不一致时放弃速度（保守按 static/TTC）而不是越界。
                    if velocity is not None and velocity.size != filtered_rx.size:
                        velocity = None
                    nearest_local = int(np.argmin(filtered_rx))
                    radar_raw_distance = float(
                        filtered_rx[nearest_local] - radar_base)
                    radar_distance = radar_raw_distance
                    point_count += int(filtered_rx.size)
                    radar_has_velocity = velocity is not None and velocity.size > 0
                    if radar_has_velocity and 0 <= nearest_local < velocity.size:
                        # CARLA 雷达径向速度正值为远离，负值为接近。
                        raw = _finite_float(velocity[nearest_local], 0.0)
                        radar_speed_known = True
                        radar_closing = max(0.0, -raw)
                        # 静止目标在自车前进时径向速度≈-speed*cosθ。只有
                        # 扣掉这部分自车贡献后仍显著的才是真正运动目标，
                        # 否则路侧/地面静止回波会被误判 dynamic 并周期性 AEB。
                        if radar_in_ego:
                            sensor_dx = (float(filtered_rx[nearest_local])
                                         - _RADAR_FRONT_MOUNT_X)
                        else:
                            sensor_dx = float(filtered_rx[nearest_local])
                        sensor_dx = max(sensor_dx, 0.0)
                        sensor_dist = math.hypot(
                            sensor_dx, float(filtered_ry[nearest_local]))
                        cos_radial = (sensor_dx / sensor_dist
                                      if sensor_dist > 1e-6 else 1.0)
                        static_expected = -float(speed) * cos_radial
                        excess = raw - static_expected
                        radar_speed_abs = abs(excess)
                        radar_dynamic = (
                            radar_speed_abs >= cfg.dynamic_speed_epsilon)
                    if radar_age_s > 0.0:
                        comp_speed = max(
                            float(speed),
                            radar_closing if radar_speed_known else 0.0)
                        if comp_speed > 0.0:
                            comp = comp_speed * radar_age_s
                            radar_distance = max(0.0, radar_distance - comp)
                            self._last_delay_compensation = max(
                                self._last_delay_compensation, comp)
                    if distance is None or radar_distance < distance:
                        distance = radar_distance
                        nearest_source = 'radar'
                        self._last_obstacle_lateral = float(
                            filtered_ry[nearest_local])

        if distance is None:
            return None, point_count, None, 0.0, 'unknown'

        if nearest_source == 'lidar':
            # raw 雷达 depth 以雷达面为起点、LiDAR 以 Actor 原点为起点；
            # 比较距离时补上安装偏移，避免同一目标被判定为相距 2.5m。
            radar_offset = 0.0 if radar_in_ego else cfg.min_forward_distance
            radar_near = (radar_distance is not None
                          and radar_distance <= distance + radar_offset + 1.0)
            if not radar_near:
                radar_dynamic = False
            if radar_near and radar_speed_known:
                closing = radar_closing
            else:
                closing = 0.0
            kind = 'dynamic' if (vehicle_like or radar_dynamic) else 'static'
        else:
            closing = radar_closing
            kind = 'dynamic' if (vehicle_like or radar_dynamic) else 'static'

        self._last_obstacle_source = nearest_source
        self._last_raw_distance = (
            lidar_raw_distance if nearest_source == 'lidar' else radar_raw_distance)
        # 雷达-only 静态杂波抑制：真实静态障碍应由 LiDAR 点云确认。
        # 实测 S3/S6/S7/S1/S2/S8 中雷达在地面/路缘/金属护栏产生 1-100+
        # 点的静态回波（2.4-4.3m），仅凭雷达 TTC 会导致周期性 TTC 硬刹。
        # LiDAR 在线时，未经 LiDAR 确认的雷达-only static 不再触发 TTC/AEB
        # （但保留返回 distance 供极近 emergency_brake 兜底，<0.8m 的 TTC
        # 亦保留）；LiDAR 缺失时退回点数阈值过滤（兼容无 LiDAR 分支）。
        lidar_present = points is not None and points.shape[0] >= 3
        lidar_confirms = (
            lidar_distance is not None
            and lidar_count >= cfg.min_obstacle_points
            and abs(float(lidar_distance) - float(distance))
            <= max(0.1, float(cfg.radar_lidar_confirm_margin_m)))
        unconfirmed_radar_static = (
            nearest_source == 'radar' and kind == 'static'
            and distance is not None and distance > 0.8
            and ((lidar_present and not lidar_confirms) or (
                (not lidar_present)
                and int(point_count) < cfg.static_radar_min_points
                and distance <= 4.8)))
        if unconfirmed_radar_static:
            # Keep telemetry kind as static for diagnostics, but no TTC/AEB.
            self._last_obstacle_source = nearest_source
            return distance, point_count, None, 0.0, 'static'

        # 动态目标用相对接近速度 closing；静态/同速跟车用自车速度。
        if kind == 'dynamic' and closing > 0.0:
            ttc_speed = closing
        else:
            ttc_speed = speed
        if ttc_speed <= cfg.ttc_min_speed:
            return distance, point_count, None, closing, kind
        return distance, point_count, distance / ttc_speed, closing, kind

    def _ego_points(self, request: Any) -> np.ndarray | None:
        """优先取 runtime 注入的 ego 系 LiDAR，否则退回原始 LiDAR。"""
        if not isinstance(request, dict):
            return None
        for key in ('lidar_ego', '_lidar_ego', 'safety_lidar_ego'):
            if key in request and request[key] is not None:
                arr = np.asarray(request[key], dtype=np.float64)
                if arr.ndim == 2 and arr.shape[0] > 0 and arr.shape[1] >= 3:
                    return arr
        sensors = request.get('sensors')
        if not isinstance(sensors, dict):
            return None
        sample = sensors.get('lidar')
        if isinstance(sample, dict):
            raw = sample.get('data')
            if not sample.get('valid', True):
                return None
        else:
            raw = getattr(sample, 'data', None)
        if raw is None:
            return None
        try:
            points = np.asarray(raw, dtype=np.float64)
        except (TypeError, ValueError):
            return None
        if points.ndim == 1:
            points = points.reshape(1, -1)
        if points.ndim != 2 or points.shape[0] == 0 or points.shape[1] < 3:
            return None
        xyz = points[:, :3]
        spec = self._lidar_spec(request)
        if spec is None:
            # 没有外参就无法保证 x 是 Actor 原点起算的 ego 坐标；
            # 不能拿传感器坐标直接减保险杠偏移，否则会误刹/漏刹。
            # 生产路径由 runtime 注入 lidar_ego，本分支只影响无标定离线调用。
            return None
        try:
            from .bev import sensor_xyz_to_ego
            return np.asarray(sensor_xyz_to_ego(xyz, spec), dtype=np.float64)
        except Exception:  # noqa: BLE001
            return xyz

    @staticmethod
    def _lidar_spec(request: dict) -> dict | None:
        for key in ('sensor_specs', 'sensors_spec', 'sensor_calibration', 'rig'):
            specs = request.get(key)
            if isinstance(specs, dict) and isinstance(specs.get('lidar'), dict):
                return specs['lidar']
        return None

    @staticmethod
    def _radar_front(
        request: Any,
    ) -> tuple[np.ndarray | None, np.ndarray | None, bool]:
        """把 front 雷达转成 ego 系 (x, y, z) + velocity + 是否 ego 系。

        优先使用 runtime 注入的 ``radar_ego``（已应用 RADAR_FRONT 外参，
        以 Actor 原点为原点）。直接读 raw depth 时 x 已经以雷达面为起点，
        调用方不能再减前保险杠偏移；raw 分支只保留给无外参的离线测试。
        """
        if not isinstance(request, dict):
            return None, None, False
        radar_ego = request.get('radar_ego')
        if radar_ego is not None:
            try:
                arr = np.asarray(radar_ego, dtype=np.float64)
            except (TypeError, ValueError):
                arr = None
            if arr is not None and arr.ndim == 2 and arr.shape[0] > 0 \
                    and arr.shape[1] >= 3:
                velocity = arr[:, 3] if arr.shape[1] >= 4 else None
                return arr[:, :3], velocity, True
        sensors = request.get('sensors')
        if not isinstance(sensors, dict):
            return None, None, False
        sample = sensors.get('radar_front')
        if isinstance(sample, dict):
            raw = sample.get('data')
            if not sample.get('valid', True):
                return None, None, False
        else:
            raw = getattr(sample, 'data', None)
        if raw is None:
            return None, None, False
        try:
            arr = np.asarray(raw, dtype=np.float64)
        except (TypeError, ValueError):
            return None, None, False
        if arr.ndim == 1:
            arr = arr.reshape(1, -1)
        if arr.ndim != 2 or arr.shape[0] == 0 or arr.shape[1] < 3:
            return None, None, False
        depth = arr[:, 0]
        altitude = arr[:, 1]
        azimuth = arr[:, 2]
        cos_alt = np.cos(altitude)
        xyz = np.column_stack((
            depth * cos_alt * np.cos(azimuth),
            depth * cos_alt * np.sin(azimuth),
            depth * np.sin(altitude),
        ))
        velocity = arr[:, 3] if arr.shape[1] >= 4 else None
        return xyz, velocity, False

    @staticmethod
    def _brake_override(control: dict, brake: float, hard: bool) -> dict:
        out = sanitize_control(control)
        out['throttle'] = 0.0
        out['brake'] = float(max(0.0, min(1.0, brake)))
        out['reverse'] = False
        out['hand_brake'] = False
        if hard:
            out['steer'] = 0.0
        return out

    # ------------------------------------------------------------------
    # 旧固定走廊 would-be（只写 trace）
    # ------------------------------------------------------------------
    def _fixed_corridor_distance(self, request: Any) -> float | None:
        """旧 SafetyMonitor 的固定 1.6m 走廊 would-be 距离；只写 trace，不参与控制。"""
        points = self._ego_points(request)
        if points is None:
            return None
        try:
            xyz = np.asarray(points, dtype=np.float64)
        except (TypeError, ValueError):
            return None
        if xyz.ndim != 2 or xyz.shape[0] == 0 or xyz.shape[1] < 3:
            return None
        cfg = self.config
        x, y, z = xyz[:, 0], xyz[:, 1], xyz[:, 2]
        corridor = (
            np.isfinite(x) & np.isfinite(y) & np.isfinite(z)
            & (x > 0.0) & (x < cfg.front_obstacle_distance)
            & (np.abs(y) < cfg.front_corridor_half_width)
        )
        if not np.any(corridor):
            return None
        corridor_z = z[corridor]
        ground_z = float(np.percentile(corridor_z, 20)) if corridor_z.size >= 8 \
            else float(np.min(corridor_z))
        obstacle = (
            corridor
            & (z > ground_z + cfg.ground_clearance)
            & (z < ground_z + cfg.ground_clearance + cfg.front_corridor_max_height)
        )
        if int(np.count_nonzero(obstacle)) < cfg.min_obstacle_points:
            return None
        return float(np.min(x[obstacle]))

    @staticmethod
    def _trace_base(request: Any, base: dict) -> dict[str, Any]:
        req = request if isinstance(request, dict) else {}
        return {
            'type': 'step',
            'layer': 'unified_safety',
            'frame_id': req.get('frame_id'),
            'step_index': req.get('step_index'),
            'simulation_time': req.get('simulation_time'),
            'video_time_s': req.get('simulation_time'),
            'episode_id': req.get('episode_id'),
            'input': {
                'base_control': {k: base.get(k) for k in CONTROL_KEYS},
                'speed': None,
                'gps_valid': None,
                'gps_age': None,
                'prediction_valid': None,
                'prediction_age': None,
                'obstacle': None,
                'fixed_corridor_distance': None,
                'fixed_would_brake': None,
                'parking': req.get('parking'),
            },
            'decision': {},
            'shadow': {},
        }

    def _write_trace(self, trace: dict[str, Any], telemetry: dict[str, Any],
                     control: dict) -> None:
        """Write one trace record; never let logging affect the control path."""
        if self._trace_logger is None:
            return
        try:
            trace['decision'] = {
                'applied': bool(telemetry.get('applied')),
                'reason': telemetry.get('reason'),
                'reasons': list(telemetry.get('reasons') or []),
                'control': {k: control.get(k) for k in CONTROL_KEYS},
                'brake': float(control.get('brake', 0.0) or 0.0),
            }
            trace['shadow'] = {
                'already_braking': bool(telemetry.get('already_braking')),
                'parking_active': bool(telemetry.get('parking_active', False)),
                'safety_yielded_to_parking': bool(
                    telemetry.get('safety_yielded_to_parking', False)),
                'fixed_corridor_would_brake': bool(
                    telemetry.get('fixed_would_brake', False)),
                'cone_would_brake': bool(
                    telemetry.get('obstacle_distance') is not None
                    and telemetry.get('obstacle_distance')
                    < self.config.emergency_brake_distance),
            }
            self._trace_logger.write(trace)
        except Exception:  # noqa: BLE001 - trace must never break driving
            pass

    @staticmethod
    def _empty_telemetry(request: Any = None, control: dict | None = None) -> dict[str, Any]:
        frame_id = None
        sim_time = None
        if isinstance(request, dict):
            try:
                frame_id = int(request.get('frame_id'))
            except (TypeError, ValueError):
                pass
            sim_time = request.get('simulation_time')
        return {
            'type': 'safety_layer',
            'source': SOURCE,
            'enabled': True,
            'frame_id': frame_id,
            'simulation_time': None if sim_time is None else _finite_float(sim_time, 0.0),
            'applied': False,
            'reason': '',
            'reasons': [],
            'details': [],
            'warnings': [],
            'speed': None,
            'obstacle_distance': None,
            'obstacle_distance_raw': None,
            'delay_compensation_m': 0.0,
            'lidar_age_s': 0.0,
            'radar_age_s': 0.0,
            'obstacle_points': 0,
            'ttc': None,
            'closing_speed': 0.0,
            'obstacle_kind': 'unknown',
            'obstacle_lateral_m': None,
            'fixed_corridor_distance': None,
            'fixed_would_brake': False,
            'gps_valid': None,
            'prediction_valid': None,
            'already_braking': False,
            'brake': None if control is None else float(control['brake']),
            '_force_log': False,
        }

    def _publish(self, telemetry: dict[str, Any]) -> None:
        """更新可观测状态；只在覆盖或首次告警时写 JSONL，避免 20Hz 刷屏。"""
        force = bool(telemetry.pop('_force_log', False))
        self.last_telemetry = telemetry
        self.events.append(dict(telemetry))
        if self.logger is None or not (telemetry['applied'] or force):
            return
        try:
            self.logger.write(dict(telemetry))
        except Exception:  # noqa: BLE001 - 遥测失败不能影响驾驶
            pass

    @property
    def applied(self) -> bool:
        """最近一帧是否发生了安全覆盖。"""
        return bool(self.last_telemetry.get('applied'))


__all__ = ['SafetyLayer', 'SafetyLayerConfig', 'SOURCE', 'CONTROL_KEYS']
