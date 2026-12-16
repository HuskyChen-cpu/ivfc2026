# -*- coding: utf-8 -*-
"""Configuration for the IVFC 2026 agent framework.

Everything is overridable through environment variables so the same image can
run the lightweight rule backend or the full AutoMoT backend without rebuilding.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field

from .contracts import BEVConfig


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None:
        return default
    return raw.strip().lower() in ('1', 'true', 'yes', 'on')


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    try:
        return int(raw)
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    try:
        return float(raw)
    except ValueError:
        return default


def _env_list(name: str, default: tuple[str, ...]) -> tuple[str, ...]:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    return tuple(part.strip() for part in raw.split(',') if part.strip())


@dataclass
class SensorSettings:
    """Sensor decoding / buffering knobs."""

    # Only `front` is consumed by the current AutoMoT checkpoint.  Set
    # IVFC_CAMERA_IDS=front,front_left,... to decode all six cameras.
    camera_ids: tuple[str, ...] = ('front',)
    radar_ids: tuple[str, ...] = (
        'radar_front', 'radar_front_left', 'radar_front_right',
        'radar_rear_left', 'radar_rear_right',
    )
    # Model input size used by Qwen3-VL's vision path (official code resizes to
    # 512x256).  The full-resolution frame is kept separately for the BEV encoder.
    model_image_size: tuple[int, int] = (512, 256)  # (width, height)
    # AutoMoT UE 消费 4 帧；训练侧 precompute_automot_features.py 默认
    # --stride 10（20Hz 下 0.5 s 间隔），运行时必须与之对齐。
    history_frames: int = 4          # AutoMoT UE consumes 4 RGB frames
    history_stride: int = 10         # 10 steps @20Hz = 0.5 s，与训练一致
    # IVFC_HISTORY_STRIDE=5 可回退到旧的 0.25 s 行为（向后兼容开关）。
    max_sensor_age: float = 0.50     # seconds before a sample is considered stale
    max_gps_age: float = 1.00
    use_request_history: bool = True
    # 官方 MOTAgent 的 UKF 位姿平滑：默认关闭以保持现有行为，IVFC_USE_UKF=1 开启。
    use_ukf: bool = False
    # 定位漂移处理模式：
    #   raw           原始 GPS（默认，兼容旧行为）
    #   ukf           官方 4D UKF
    #   ukf_map       4D UKF + 路线横向地图观测
    #   ukf_bias      6D UKF（含 GPS 偏置状态）
    #   ukf_bias_map  6D UKF + 地图观测（推荐）
    #   blend         不做滤波，仅 target_point 用 target_pose_alpha 混合
    drift_mode: str = 'raw'
    # GPS 新息卡方门限；0=关闭。超过时把 R 膨胀 gps_gate_inflate 倍。
    gps_gate_chi2: float = 0.0
    gps_gate_inflate: float = 10.0
    # 地图匹配观测：路线横向偏移的标准差/门限。
    map_sigma_m: float = 0.30
    map_gate_m: float = 3.0
    map_gate_chi2: float = 0.0
    # IMU 零偏在线估计低通系数；0=关闭（后续阶段）。
    imu_bias_alpha: float = 0.0
    # 官方两帧 LiDAR 拼接（上一帧点云用相对位姿对齐到当前帧）。默认关闭。
    use_lidar_fusion: bool = False


@dataclass
class ModelSettings:
    """Backend selection and cadence."""

    backend: str = 'auto'            # auto | rule | automot | remote
    # remote：本机跑完整 Agent，工作站只跑 AutoMoT 模型推理服务。
    remote_endpoint: str = 'http://127.0.0.1:50052/infer'
    remote_timeout: float = 60.0     # 秒；单次推理超时
    model_period_steps: int = 2      # AE runs every 2 steps = 10 Hz
    # 遗留字段：官方 mot_b2d_agent.py:1247 直接传 frame_idx=self.step，
    # UE/AE 节奏由 InterleaveInferencer 内部处理，本字段不参与帧计数。
    slow_update_steps: int = 2
    warmup_steps: int = 5            # hold brake for the first few steps
    device: str = 'cuda:0'
    automot_src: str = '/app/automot_src'
    automot_model_path: str = '/app/weights/automot'
    qwen3vl_path: str = ''
    max_num_tokens: int = 16384
    use_lidar_history: bool = False  # IVFC LiDAR is a full 360 scan at 20 Hz
    lidar_history_frames: int = 1
    fallback_on_error: bool = True
    max_consecutive_errors: int = 20


@dataclass
class ControlSettings:
    """Longitudinal / lateral controller limits."""
    max_speed: float = 6.0           # 降低最高速度
    # 试点用：模型轨迹首点给出“低速但非停车”时，用该下限脱离低速吸引子；
    # 0 = 关闭（默认，保持已提交 1ch 行为）。真停车（traj_speed≈0）不覆盖。
    min_target_speed: float = 0.0
    min_speed: float = 0.0
    target_speed: float = 6.0        # 放开限速：恢复官方默认巡航 6.0 m/s（约 22 km/h）
    lookahead_min: float = 6.0       # 增大最小预瞄距离（防止近处画龙）
    lookahead_max: float = 18.0
    lookahead_gain: float = 0.8      # 降低预瞄增益
    steer_kp: float = 0.65           # 大幅降低转向 P 增益，防止猛打方向
    steer_ki: float = 0.02           # 降低积分
    steer_kd: float = 0.15           # 略微提高微分，增加阻尼
    throttle_kp: float = 0.30
    throttle_ki: float = 0.05
    brake_kp: float = 0.80           # 大幅提高刹车 P 增益，确保能及时刹停
    max_throttle: float = 0.75
    max_brake: float = 1.0
    speed_deadband: float = 0.35
    max_accel: float = 2.0
    max_decel: float = 6.0
    # 舒适纵向控制：目标加速度/jerk 限幅与巡航上限（IVFC_COMFORT_ENABLED=0 可关闭）
    comfort_enabled: bool = True
    comfort_accel_max: float = 1.8
    comfort_decel_max: float = 2.8
    comfort_jerk_max: float = 2.5
    comfort_cruise_speed: float = 4.8
    # At standstill the CARLA vehicle has a short engagement delay; if the
    # normal feed-forward (neutral ~0.49 + a_cmd/9.7 ~0.68) is applied during
    # that delay, the first motion lurches at 4-6 m/s^2.  Keep throttle near
    # 0.45 until the car is moving, then release the cap.
    comfort_launch_speed: float = 1.0
    comfort_launch_throttle_max: float = 0.45
    # ---- AutoMoT control_pid 移植参数 ----
    # TF++ / TransFuser 公开控制器默认值；供 AutomotAgentBackend.control_pid 使用。
    # 之前这些量写死在后端里，闭环搜索改 env 完全无效；现在由配置/环境驱动。
    automot_brake_speed: float = 0.4    # m/s；desired_speed 低于该值即认为要停车
    automot_brake_ratio: float = 1.1    # speed / desired_speed 超过该值才刹车
    # TF++ 动态预瞄 d = 0.097*v(km/h) + 0.692 (m)；默认关闭保持 AutoMoT 原行为。
    dynamic_lookahead: bool = False
    # AutoMoT LateralPID 的固定预瞄（米）。0 = 官方公式（0.1m 点列下约 2.4~10.5m）。
    # 模型 route 首点在 2.5m 左右且近端横向噪声大，官方 2.4m 预瞄会看不到
    # 后续弯道；需要时可显式设为 6~10m 做 A/B，不改变默认行为。
    automot_lookahead_m: float = 0.0
    # 导航目标点的位姿混合系数：1.0=原始 GPS（会被 S7 漂移带偏），
    # 0.0=路线吸附点（忽略漂移，依赖视觉保持车道），0.5=折中。
    # ego 位姿本身仍用原始 GPS；该系数只影响 target_point。
    target_pose_alpha: float = 1.0
    # 目标点横向“漂移分量”限幅（米）；0=关闭。只限制 raw/snap 目标点
    # 的横向差，不限制路线自身曲率，用于 L5 等大漂移场景防过冲。
    target_lateral_clamp_m: float = 0.0
    # 模型 prompt/v_target_point 的 current/next 目标点距离。
    # 官方 RoutePlanner(min_distance=7.5) 的 target 约 8.5m，next 约 9.5m；
    # 移植版旧值 10/20 把 next 放远了约 10m，属于输入语义错位。
    target_near_m: float = 10.0
    target_far_m: float = 20.0
    # 横向控制使用的路线来源：model=模型预测 route（旧行为），
    # global=全局路线 route_ego（直接控全局横向误差）。
    steer_route_mode: str = 'model'
    # 官方停车脱困/force_move：默认关闭，IVFC_USE_PARKING_ESCAPE=1 开启。
    # 官方 MOTAgent.run_step 默认包含 stuck/force_move/parking escape；
    # 单层合并后由 ParkingEscape 负责这部分，不再由 safety 重复实现。
    use_parking_escape: bool = True


@dataclass
class SafetySettings:
    """Runtime safety monitors."""

    max_prediction_age: float = 1.00
    # GPS 中断后仍允许用 compass + speed 航位推算的最长时间（秒）。
    # S9 场景会出现 GPS 时间戳冻结，过短会导致车辆永久刹停。
    max_gps_age: float = 15.0
    front_obstacle_distance: float = 5.0
    front_corridor_half_width: float = 1.6
    front_corridor_max_height: float = 2.2
    # 碰撞锥：真正用于 emergency/TTC 的走廊半宽不能是固定 1.6m。
    # 固定宽走廊会把与自车并行的墙/护栏在 x≈0 处当成“正前方障碍”，
    # 也会把车顶雷达的自车点当成障碍。这里用随纵向距离增长的锥形：
    #   half(x) = min(front_corridor_half_width,
    #                 ego_half_width + corridor_cone_slope * x)
    # 并丢弃 ego 系 x < min_forward_distance 的车体自点。
    #
    # 注意：runtime 注入的 lidar_ego/radar_ego 以车辆 Actor 原点为原点，
    # 不是以保险杠为原点。MKZ 半车长约 2.465m，因此前保险杠在 ego 系
    # x≈2.465m；所有 x 小于该值的点都在自车足迹内。安全距离阈值
    # （emergency/front_obstacle）按“保险杠前 gap”解释，所以本层统一
    # 返回 gap = x - min_forward_distance，而不是原始 x。
    min_forward_distance: float = 2.465  # 米；ego 系前保险杠 x（自车点边界）
    ego_half_width: float = 0.95        # 米；碰撞锥起始半宽（车宽一半）
    corridor_cone_slope: float = 0.10   # 半宽随纵向距离增长的斜率
    emergency_brake_distance: float = 2.5
    # SafetyLayer（规则安全层）阈值；与 CE 决策头解耦。
    ttc_threshold: float = 0.8          # 秒；TTC 小于该值全力刹车
    ttc_min_speed: float = 0.5          # m/s；低于该速度不算 TTC
    static_ttc_margin: float = 0.1      # 秒；静态障碍阈值放宽量
    dynamic_closing_min: float = 2.0    # m/s；动态车辆 AEB 最低接近速度
    dynamic_aeb_distance: float = 20.0  # 米；动态 AEB 最远触发距离
    dynamic_aeb_min_ttc: float = 0.0    # 秒；0=不限制动态 AEB 的最小 TTC
    dynamic_speed_epsilon: float = 0.3  # m/s；雷达速度“显著”下限
    vehicle_min_width: float = 1.0      # 米；LiDAR 簇判为车辆的宽度下限
    vehicle_min_height: float = 0.8     # 米；LiDAR 簇判为车辆的高度下限
    vehicle_max_length: float = 8.0     # 米；LiDAR 簇判为车辆的长度上限
    already_brake_threshold: float = 0.8  # 模型已刹车阈值；高于它不再叠加
    max_ttc_distance: float = 30.0      # 米；TTC 最远扫描距离
    corridor_slow_brake: float = 0.5    # 前视走廊障碍减速量
    corridor_min_speed: float = 1.0     # m/s；走廊减速的最低车速


@dataclass
class LogSettings:
    """JSONL telemetry written to the mounted /output directory."""

    log_dir: str = '/output'
    dataflow: bool = True
    log_every_n: int = 1
    print_every_n: int = 20
    flush: bool = True


@dataclass
class AgentConfig:
    bev: BEVConfig = field(default_factory=BEVConfig)
    sensors: SensorSettings = field(default_factory=SensorSettings)
    model: ModelSettings = field(default_factory=ModelSettings)
    control: ControlSettings = field(default_factory=ControlSettings)
    safety: SafetySettings = field(default_factory=SafetySettings)
    log: LogSettings = field(default_factory=LogSettings)

    @classmethod
    def from_env(cls) -> 'AgentConfig':
        cfg = cls()
        cfg.bev.radar_alpha = _env_float('IVFC_RADAR_ALPHA', cfg.bev.radar_alpha)
        cfg.bev.use_ground_plane = _env_bool('IVFC_BEV_GROUND', cfg.bev.use_ground_plane)
        # 6ch BEV 模式：只有显式 ``IVFC_BEV_MODE=6ch`` 才尝试本地实时构造，
        # 默认 1ch 时 Agent 的行为与训练成果接入前完全一致。
        bev_mode = os.environ.get('IVFC_BEV_MODE', '1ch').strip().lower()
        cfg.bev.use_ivfc_bev = (bev_mode == '6ch')
        cfg.bev.ivfc_bev_pt_dir = os.environ.get(
            'IVFC_BEV_PT_DIR', cfg.bev.ivfc_bev_pt_dir).strip()

        cfg.sensors.camera_ids = _env_list('IVFC_CAMERA_IDS', cfg.sensors.camera_ids)
        # 训练/推理范式对齐：默认 stride=10（0.5 s）；旧行为用
        # IVFC_HISTORY_STRIDE=5 回退。非法值保持默认，0/负数收敛到 1。
        cfg.sensors.history_stride = max(
            1, _env_int('IVFC_HISTORY_STRIDE', cfg.sensors.history_stride))
        cfg.sensors.max_sensor_age = _env_float('IVFC_MAX_SENSOR_AGE', cfg.sensors.max_sensor_age)
        cfg.sensors.max_gps_age = _env_float('IVFC_MAX_GPS_AGE', cfg.sensors.max_gps_age)
        cfg.sensors.use_request_history = _env_bool(
            'IVFC_USE_REQUEST_HISTORY', cfg.sensors.use_request_history)
        cfg.sensors.use_ukf = _env_bool('IVFC_USE_UKF', cfg.sensors.use_ukf)
        cfg.sensors.drift_mode = os.environ.get(
            'IVFC_DRIFT_MODE', cfg.sensors.drift_mode).strip().lower()
        cfg.sensors.gps_gate_chi2 = _env_float(
            'IVFC_GPS_GATE_CHI2', cfg.sensors.gps_gate_chi2)
        cfg.sensors.gps_gate_inflate = _env_float(
            'IVFC_GPS_GATE_INFLATE', cfg.sensors.gps_gate_inflate)
        cfg.sensors.map_sigma_m = _env_float(
            'IVFC_MAP_SIGMA_M', cfg.sensors.map_sigma_m)
        cfg.sensors.map_gate_m = _env_float(
            'IVFC_MAP_GATE_M', cfg.sensors.map_gate_m)
        cfg.sensors.map_gate_chi2 = _env_float(
            'IVFC_MAP_GATE_CHI2', cfg.sensors.map_gate_chi2)
        cfg.sensors.imu_bias_alpha = _env_float(
            'IVFC_IMU_BIAS_ALPHA', cfg.sensors.imu_bias_alpha)
        cfg.sensors.use_lidar_fusion = _env_bool(
            'IVFC_USE_LIDAR_FUSION', cfg.sensors.use_lidar_fusion)

        cfg.model.backend = os.environ.get('IVFC_BACKEND', cfg.model.backend).strip().lower()
        cfg.model.remote_endpoint = os.environ.get(
            'IVFC_MODEL_ENDPOINT', cfg.model.remote_endpoint).strip()
        cfg.model.remote_timeout = _env_float(
            'IVFC_MODEL_TIMEOUT', cfg.model.remote_timeout)
        cfg.model.model_period_steps = max(
            1, _env_int('IVFC_MODEL_PERIOD_STEPS', cfg.model.model_period_steps))
        cfg.model.slow_update_steps = max(
            1, _env_int('IVFC_SLOW_UPDATE_STEPS', cfg.model.slow_update_steps))
        cfg.model.warmup_steps = max(0, _env_int('IVFC_WARMUP_STEPS', cfg.model.warmup_steps))
        cfg.model.max_consecutive_errors = max(
            1, _env_int('IVFC_MODEL_MAX_ERRORS', cfg.model.max_consecutive_errors))
        cfg.model.device = os.environ.get('IVFC_DEVICE', cfg.model.device)
        cfg.model.automot_src = os.environ.get('AUTOMOT_SRC', cfg.model.automot_src)
        cfg.model.automot_model_path = os.environ.get(
            'AUTOMOT_MODEL_PATH', cfg.model.automot_model_path)
        cfg.model.qwen3vl_path = os.environ.get(
            'QWEN3VL_PATH', cfg.model.qwen3vl_path or cfg.model.automot_model_path)
        cfg.model.max_num_tokens = _env_int('IVFC_MAX_NUM_TOKENS', cfg.model.max_num_tokens)
        cfg.model.use_lidar_history = _env_bool(
            'IVFC_USE_LIDAR_HISTORY', cfg.model.use_lidar_history)
        # 历史遗留别名：文档里的 IVFC_USE_LIDAR_HISTORY 实际应控制双帧融合，
        # 旧实现把它写进未被消费的 model.use_lidar_history，导致按文档设置
        # 完全无效。这里显式映射为 fusion 开关，兼容两种写法。
        if 'IVFC_USE_LIDAR_HISTORY' in os.environ:
            cfg.sensors.use_lidar_fusion = cfg.model.use_lidar_history

        cfg.control.max_speed = _env_float('IVFC_MAX_SPEED', cfg.control.max_speed)
        cfg.control.min_target_speed = max(0.0, _env_float(
            'IVFC_MIN_TARGET_SPEED', cfg.control.min_target_speed))
        cfg.control.target_speed = _env_float('IVFC_TARGET_SPEED', cfg.control.target_speed)
        cfg.control.max_throttle = _env_float('IVFC_MAX_THROTTLE', cfg.control.max_throttle)
        # 横向/纵向控制增益与预瞄：供闭环参数搜索使用（未设置时保持默认值）。
        cfg.control.lookahead_min = _env_float('IVFC_LOOKAHEAD_MIN', cfg.control.lookahead_min)
        cfg.control.lookahead_max = _env_float('IVFC_LOOKAHEAD_MAX', cfg.control.lookahead_max)
        cfg.control.lookahead_gain = _env_float('IVFC_LOOKAHEAD_GAIN', cfg.control.lookahead_gain)
        cfg.control.steer_kp = _env_float('IVFC_STEER_KP', cfg.control.steer_kp)
        cfg.control.steer_ki = _env_float('IVFC_STEER_KI', cfg.control.steer_ki)
        cfg.control.steer_kd = _env_float('IVFC_STEER_KD', cfg.control.steer_kd)
        cfg.control.brake_kp = _env_float('IVFC_BRAKE_KP', cfg.control.brake_kp)
        cfg.control.speed_deadband = _env_float('IVFC_SPEED_DEADBAND', cfg.control.speed_deadband)
        cfg.control.comfort_enabled = _env_bool(
            'IVFC_COMFORT_ENABLED', cfg.control.comfort_enabled)
        cfg.control.comfort_accel_max = _env_float(
            'IVFC_COMFORT_ACCEL_MAX', cfg.control.comfort_accel_max)
        cfg.control.comfort_decel_max = _env_float(
            'IVFC_COMFORT_DECEL_MAX', cfg.control.comfort_decel_max)
        cfg.control.comfort_jerk_max = _env_float(
            'IVFC_COMFORT_JERK_MAX', cfg.control.comfort_jerk_max)
        cfg.control.comfort_cruise_speed = _env_float(
            'IVFC_COMFORT_CRUISE_SPEED', cfg.control.comfort_cruise_speed)
        cfg.control.comfort_launch_speed = _env_float(
            'IVFC_COMFORT_LAUNCH_SPEED', cfg.control.comfort_launch_speed)
        cfg.control.comfort_launch_throttle_max = _env_float(
            'IVFC_COMFORT_LAUNCH_THROTTLE_MAX',
            cfg.control.comfort_launch_throttle_max)
        # AutoMoT control_pid 参数：原先写死，闭环调参不可达。
        cfg.control.automot_brake_speed = _env_float(
            'IVFC_AUTOMOT_BRAKE_SPEED', cfg.control.automot_brake_speed)
        cfg.control.automot_brake_ratio = _env_float(
            'IVFC_AUTOMOT_BRAKE_RATIO', cfg.control.automot_brake_ratio)
        cfg.control.dynamic_lookahead = _env_bool(
            'IVFC_DYNAMIC_LOOKAHEAD', cfg.control.dynamic_lookahead)
        cfg.control.automot_lookahead_m = _env_float(
            'IVFC_AUTOMOT_LOOKAHEAD_M', cfg.control.automot_lookahead_m)
        cfg.control.target_pose_alpha = _env_float(
            'IVFC_TARGET_POSE_ALPHA', cfg.control.target_pose_alpha)
        cfg.control.target_lateral_clamp_m = _env_float(
            'IVFC_TARGET_LATERAL_CLAMP_M', cfg.control.target_lateral_clamp_m)
        cfg.control.target_near_m = _env_float(
            'IVFC_TARGET_NEAR_M', cfg.control.target_near_m)
        cfg.control.target_far_m = _env_float(
            'IVFC_TARGET_FAR_M', cfg.control.target_far_m)
        cfg.control.steer_route_mode = os.environ.get(
            'IVFC_STEER_ROUTE_MODE', cfg.control.steer_route_mode).strip().lower()
        cfg.control.use_parking_escape = _env_bool(
            'IVFC_USE_PARKING_ESCAPE', cfg.control.use_parking_escape)

        cfg.safety.max_prediction_age = _env_float(
            'IVFC_MAX_PREDICTION_AGE', cfg.safety.max_prediction_age)
        cfg.safety.max_gps_age = _env_float(
            'IVFC_SAFETY_MAX_GPS_AGE', cfg.safety.max_gps_age)
        cfg.safety.front_obstacle_distance = _env_float(
            'IVFC_FRONT_OBSTACLE_DISTANCE', cfg.safety.front_obstacle_distance)
        cfg.safety.emergency_brake_distance = _env_float(
            'IVFC_EMERGENCY_BRAKE_DISTANCE', cfg.safety.emergency_brake_distance)
        cfg.safety.front_corridor_half_width = _env_float(
            'IVFC_FRONT_CORRIDOR_HALF_WIDTH', cfg.safety.front_corridor_half_width)
        cfg.safety.front_corridor_max_height = _env_float(
            'IVFC_FRONT_CORRIDOR_MAX_HEIGHT', cfg.safety.front_corridor_max_height)
        cfg.safety.min_forward_distance = _env_float(
            'IVFC_MIN_FORWARD_DISTANCE', cfg.safety.min_forward_distance)
        cfg.safety.ego_half_width = _env_float(
            'IVFC_EGO_HALF_WIDTH', cfg.safety.ego_half_width)
        cfg.safety.corridor_cone_slope = _env_float(
            'IVFC_CORRIDOR_CONE_SLOPE', cfg.safety.corridor_cone_slope)
        cfg.safety.ttc_threshold = _env_float(
            'IVFC_TTC_THRESHOLD', cfg.safety.ttc_threshold)
        cfg.safety.ttc_min_speed = _env_float(
            'IVFC_TTC_MIN_SPEED', cfg.safety.ttc_min_speed)
        cfg.safety.static_ttc_margin = _env_float(
            'IVFC_STATIC_TTC_MARGIN', cfg.safety.static_ttc_margin)
        cfg.safety.dynamic_closing_min = _env_float(
            'IVFC_DYNAMIC_CLOSING_MIN', cfg.safety.dynamic_closing_min)
        cfg.safety.dynamic_aeb_distance = _env_float(
            'IVFC_DYNAMIC_AEB_DISTANCE', cfg.safety.dynamic_aeb_distance)
        cfg.safety.dynamic_aeb_min_ttc = _env_float(
            'IVFC_DYNAMIC_AEB_MIN_TTC', cfg.safety.dynamic_aeb_min_ttc)
        cfg.safety.dynamic_speed_epsilon = _env_float(
            'IVFC_DYNAMIC_SPEED_EPS', cfg.safety.dynamic_speed_epsilon)
        cfg.safety.vehicle_min_width = _env_float(
            'IVFC_VEHICLE_MIN_WIDTH', cfg.safety.vehicle_min_width)
        cfg.safety.vehicle_min_height = _env_float(
            'IVFC_VEHICLE_MIN_HEIGHT', cfg.safety.vehicle_min_height)
        cfg.safety.vehicle_max_length = _env_float(
            'IVFC_VEHICLE_MAX_LENGTH', cfg.safety.vehicle_max_length)
        cfg.safety.already_brake_threshold = _env_float(
            'IVFC_ALREADY_BRAKE_THRESHOLD', cfg.safety.already_brake_threshold)
        cfg.safety.max_ttc_distance = _env_float(
            'IVFC_MAX_TTC_DISTANCE', cfg.safety.max_ttc_distance)
        cfg.safety.corridor_slow_brake = _env_float(
            'IVFC_CORRIDOR_SLOW_BRAKE', cfg.safety.corridor_slow_brake)
        cfg.safety.corridor_min_speed = _env_float(
            'IVFC_CORRIDOR_MIN_SPEED', cfg.safety.corridor_min_speed)

        log_dir = os.environ.get('IVFC_LOG_DIR', cfg.log.log_dir)
        if not os.path.isdir(log_dir) or not os.access(log_dir, os.W_OK):
            log_dir = '/tmp/ivfc_agent'
        cfg.log.log_dir = log_dir
        cfg.log.dataflow = _env_bool('IVFC_DATAFLOW', cfg.log.dataflow)
        cfg.log.log_every_n = max(1, _env_int('IVFC_LOG_EVERY_N', cfg.log.log_every_n))
        cfg.log.print_every_n = max(1, _env_int('IVFC_PRINT_EVERY_N', cfg.log.print_every_n))
        return cfg
