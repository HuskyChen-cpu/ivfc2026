# AutoMoT 官方 release 自带 agent 架构 / 算法 / 数据流（中文阅读笔记）

> **信息来源与边界**：本文全部结论来自对源码的逐行阅读，源码只读拷贝自工作站
> `/home/root1/桌面/autocar/Open_Docker/third_party/AutoMoT-release/` 到本机
> `/home/husky/IdeaProjects/ivfc2026/review_code/automot_official_agent/`。
> 没有运行仿真、没有读取官方权重文件、没有复现任何指标。凡代码里看不到、或拷贝中没有的文件/数据，一律写 `null`，不做推测。
> 阅读时间：2026-12-03。拷贝时工作站上的相关源码文件日期为 7 月 15 日；`Automot/mot` 目录内还含工作站本机的 IVFC 适配文件，本文只把官方 agent 调用到的接口作为事实描述。

---

## 1. 官方 agent 是什么，入口怎么注册

官方 release 中的参赛 agent 是 `leaderboard/team_code/mot_b2d_agent.py` 里的
`class MOTAgent(autonomous_agent.AutonomousAgent)`。它把相机、LiDAR、GNSS、IMU、速度计数据
接入 AutoMoT（Qwen3-VL 系 MoT 模型 + BEV encoder），输出未来 3 秒轨迹、20 点 route 和动作决策，
再用 PID 转成 `carla.VehicleControl` 驾驶 CARLA 里的 ego 车。

入口注册方式（代码事实）：

```python
# team_code/mot_b2d_agent.py
def get_entry_point():
    return 'MOTAgent'
```

`leaderboard/leaderboard_evaluator.py:375-384` 的处理是：

```python
agent_class_name = getattr(self.module_agent, 'get_entry_point')()
agent_class_obj = getattr(self.module_agent, agent_class_name)
self.agent_instance = agent_class_obj(args.host, args.port, args.debug)
self.agent_instance.set_global_plan(gps_route, route)
self.agent_instance.setup(args.agent_config)
```

也就是说：提交模块的**模块级函数** `get_entry_point()` 返回类名字符串，评测器用 `getattr` 找类并实例化；
返回的字符串必须与类名一致，否则加载不到 agent。`self.track = Track.SENSORS` 在 `setup()` 里设置，
`validate_sensor_configuration()` 会校验传感器种类/数量/外参半径。

---

## 2. 拷贝目录结构（本机只读副本）

```
review_code/automot_official_agent/
├── leaderboard/                        # 工作站完整 leaderboard（原目录结构）
│   ├── team_code/
│   │   ├── mot_b2d_agent.py            # 官方 agent 主体（已加中文注释）
│   │   ├── nav_planner.py              # RoutePlanner / LateralPIDController / PIDController（已加中文注释）
│   │   ├── automot_utils.py            # 模型加载、prompt、坐标/几何、PIDController
│   │   ├── bev_data_utils.py           # LiDAR -> 2-bin 直方图 BEV
│   │   ├── lidar_utils.py              # LiDAR ego 化 / 两帧对齐
│   │   ├── ukf_utils.py                # 自行车模型 + UKF 均值/残差函数
│   │   ├── render.py                   # 自车框/航点俯视图绘制
│   │   └── display_interface.py        # pygame 可视化面板
│   ├── leaderboard/
│   │   ├── autoagents/
│   │   │   ├── autonomous_agent.py     # 基类（已加中文注释）
│   │   │   └── agent_wrapper.py        # 传感器 spawn / 校验 / __call__ 转发
│   │   ├── envs/sensor_interface.py    #传感器数据缓冲与 get_data
│   │   ├── leaderboard_evaluator.py    # get_entry_point / setup / set_global_plan 调用点
│   │   └── utils/...                   # 路线、统计等
│   ├── data/                           # CARLA routes XML（原始拷贝）
│   └── run_leaderboard.sh / requirements.txt / scripts/
└── Automot/                            # README 引用到的少量模型侧文件
    ├── evaluation/inference.py         # InterleaveInferencer
    ├── mot/modeling/bev_encoder/...    # GlobalConfig / backbone / crop_array 等
    ├── mot/modeling/automot/...        # AutoMoT 模型定义（工作站版本）
    └── preprocess/generate_lidar_bev_b2d.py  # generate_lidar_bev_images
```

---

## 3. 整体架构（文字版调用链）

```
评测器 leaderboard_evaluator
  │  get_entry_point() -> 'MOTAgent'
  │  MOTAgent(host, port, debug) -> set_global_plan(gps_route, route) -> setup(conf)
  ▼
AgentWrapper.__call__()                         # leaderboard/autoagents/agent_wrapper.py
  └─> MOTAgent.__call__()                       # 继承自 AutonomousAgent
        ├─ sensor_interface.get_data(GameTime.get_frame())
        │    └─ 数据来自 sensors() 声明的传感器回调（AgentWrapper.setup_sensors 时 spawn/listen）
        │       input_data = {sensor_id: (frame_id, data)}
        ├─ timestamp = GameTime.get_time()
        └─> MOTAgent.run_step(input_data, timestamp)    # team_code/mot_b2d_agent.py
              ├─ _init()（首帧）：OpenDRIVE geoReference -> lat_ref/lon_ref
              │                   -> RoutePlanner(min=7.5m, max=50m).set_route(world_coord, gps=False)
              ├─ tick(input_data)                       # 感知/ UKF / 坐标变换 / target point
              │    ├─ CAM_FRONT BGR->RGB (512,1024,3)
              │    ├─ LIDAR -> ego 点云 -> 两帧拼接 -> BEV (3,448,448)
              │    ├─ GPS -> CARLA xy；IMU compass -> CARLA yaw；SPEED -> m/s
              │    ├─ UKF.predict(上一帧 control) / update([x,y,yaw,speed])
              │    └─ RoutePlanner.run_step -> target_point / next_target_point（ego 坐标）
              ├─ 31 帧预热（只刹车不推理），之后：
              ├─ 历史缓冲 -> _build_obs_dict()          # 4 帧 RGB + 1 帧 LiDAR BEV
              ├─ build_cleaned_prompt_and_modes([speed, tp_x, tp_y, ntp_x, ntp_y])
              ├─ BEVEncoderBackboneExtractor(rgb, lidar_bev)
              │    └─ bev_feature (1,1512,8,8)
              ├─ InterleaveInferencer(...)              # Automot/evaluation/inference.py
              │    └─ text / traj (1,6,2) / route (1,20,2)
              ├─ control_pid(route, speed, traj)        # steer / throttle / brake
              ├─ 停车脱困覆盖 / force_move / >35km/h 限速强制刹车
              ├─ carla.VehicleControl(steer, throttle, brake)
              ├─ save(tick_data)（仅 SAVE_PATH） + render/_hic.run_interface（可视化）
              └─ return control
```

注意：`setup()`/`sensors()`/`set_global_plan()` 都在进入 route 前由评测器调用；
`run_step()` 每 tick 调一次。`destroy()` 由评测器在结束时调用，只清空 CUDA 缓存；
传感器 actor 的销毁在 `AgentWrapper.cleanup()` 里。

---

## 4. 关键类 / 方法逐项说明

### 4.1 `get_entry_point()` 与 `setup(path_to_conf_file)`

- `get_entry_point()` 固定返回 `'MOTAgent'`，见第 1 节。
- `setup()` 是一次性初始化：
  - `self.track = Track.SENSORS`；`IS_BENCH2DRIVE` 为真时用 `'+'` 拆配置串为 `<config>+<save_name>`，否则用时间戳生成保存名。
  - `HfArgumentParser((ModelArguments, InferenceArguments)).parse_args_into_dataclasses(args=[])`：用空参数列表取 dataclass 默认值（模型路径可由 `AUTOMOT_MODEL_PATH`、`QWEN3VL_PATH` 等环境变量覆盖）。
  - `load_model_mot(device)` 载入 MoT；`AutoTokenizer.from_pretrained(qwen3vl_path)` + `add_special_tokens()` 后挂到 `language_model.tokenizer`；构造 `InterleaveInferencer(model, tokenizer, vit_transform=None, new_token_ids, max_num_tokens=...)`。
  - 用 `safe_open(..., framework='pt', device='cpu')` 从 `model.safetensors` 里只取 `'bev_encoder.'` 前缀权重（去掉前缀），构造 `BEVEncoderBackboneExtractor(config_path, device='cuda:0', state_dict=...)`，冻结并转 `bfloat16`。
  - 控制器：`LateralPIDController(inference_mode=False, k_p=3.118, speed_offset=1.195, default_lookahead=24)` 与 `t_u.PIDController(k_p=1.75, k_i=1.0, k_d=2.0, n=20)`。
  - 控制阈值：`carla_fps=20, wp_dilation=1, data_save_freq=5, brake_speed=0.4, brake_ratio=1.1, clip_delta=1.0, clip_throttle=1.0, stuck_threshold=300, stuck_helper_threshold=100, creep_duration=14, creep_throttle=0.4`。
  - UKF（`USE_UKF=True`）：`MerweScaledSigmaPoints(n=4, alpha=1e-5, beta=2, kappa=0)` + `UnscentedKalmanFilter(dim_x=4, dim_z=4, dt=1/20, fx=bicycle_model_forward, hx=measurement_function_hx)`，`P/R/Q` 按代码中的对角阵设置。
  - `SAVE_PATH` 存在时建 `<SAVE_PATH>/<save_name>/{rgb_front,meta,bev,lidar_bev}`。
  - 多帧观测 deque 容量 `obs_horizon*10 = 40`（代码注释写“31 帧”，实际 `maxlen=4*10`；`run_step` 里的 `BUFFER_PHASE=31` 是独立的热启动阈值）。
  - 停车脱困状态变量：死锁窗口 1500 帧 / 位移阈值 5m / 快照间隔 200 帧，开局停车检测在第 `31+200` 帧、阈值 6m，冷却 2400 帧。

### 4.2 `sensors()` 定义的传感器

| id | 类型 | 外参 / 属性 | 用途 |
|---|---|---|---|
| `CAM_FRONT` | `sensor.camera.rgb` | `(-1.50, 0, 2.0)`, yaw=0, 1024×512, FOV=110 | MoT 的 4 帧 RGB 输入、BEV encoder RGB 支路、可视化 |
| `LIDAR` | `sensor.lidar.ray_cast` | `(0,0,2.5)`, yaw=-90；wrapper 里固定 64 通道、600000 pts/s、range=85 | 生成 LiDAR BEV、BEV encoder 直方图支路 |
| `IMU` | `sensor.other.imu` | `(0,0,0)`, sensor_tick=0.05 | compass（yaw 来源） |
| `GPS` | `sensor.other.gnss` | `(0,0,0)`, sensor_tick=0.01 | 经纬度 -> CARLA xy |
| `SPEED` | `sensor.speedometer` | reading_frequency=20（伪传感器，不 spawn） | 当前速度 m/s，UKF 与 prompt/控制共用 |
| `bev` | `sensor.camera.rgb` | `(0,0,50)`, pitch=-90, 512×512, FOV=`5*10.0` | **仅 `IS_BENCH2DRIVE` 为真时申请**，用于 `tick_data['bev']` 可视化/存档 |

传感器由 `AgentWrapper.setup_sensors()` spawn 并 `listen(CallBack(id, type, sensor, sensor_interface))`；
`validate_sensor_configuration()` 会按 `Track.SENSORS` 限制数量（最多 8 相机、2 LiDAR、1 GNSS/IMU/speedometer）。

### 4.3 `tick(input_data)`：传感器数据如何进 `tick_data`

1. `self.step += 1`；`CAM_FRONT[1][:, :, :3]` BGR→RGB，得 `rgb_front`。
2. `LIDAR[1][:, :3]` 经 `lidar_to_ego_coordinate()`（yaw=-90°，平移 z=2.5）转到 ego/CARLA 坐标；若有上一帧，用 UKF 位姿算相对平移/旋转，`algin_lidar()` 把上一帧点云转到当前帧后 `concatenate`。
3. 拼接点云送 `generate_lidar_bev_images(..., img_height=448, img_width=448)`，得到 `(448,448,3)` uint8，再 `permute(2,0,1).float()/255` → `(3,448,448)` float。
4. `GPS[1] = [lat, lon, altitude]` 经 `RoutePlanner.convert_gps_to_carla()` 投影到 CARLA xy；`IMU[1][-1]` 是 compass，NaN 时强制 0；`t_u.preprocess_compass()` 做 `normalize_angle(compass - 90°)` 得到 CARLA yaw；`SPEED[1]['speed']` 是 m/s。
5. UKF 首帧用 `[gps_x, gps_y, compass, speed]` 初始化；每帧 `predict(steer=self.control.steer, throttle=..., brake=...)` + `update([gps_x,gps_y,compass,speed])`；滤波结果写入 `gps_filtered` / `compass_filtered`。
6. BEV encoder 支路：RGB 先经 `cv2.imencode('.jpg')/imdecode` 模拟训练时的 jpg 压缩，再 `crop_array(config)`（config: `cropped_height=384, cropped_width=1024, crop_image=True`）→ `(1,3,384,1024)`；LiDAR 同样对齐前后半帧后 `lidar_to_bev_histogram()` → `(1,1,256,256)`（`min/max=±32m`、`pixels_per_meter=4`、`use_ground_plane=False`）。
7. `result` 字典键：`rgb_front, lidar_bev, gps, speed, compass, bev, bev_encoder_rgb, bev_encoder_lidar_bev`。
8. `RoutePlanner.run_step(np.append(gps_filtered, gps_pos[2]))` 取 `waypoint_route[1]` 为 `target_point`、`[2]` 为 `next_target_point`；点数不足时沿 ego→TP 方向虚拟外推；`commands` deque 保存最近 2 个导航命令，`next_command = commands[-2]` 故意延迟一拍。
9. `target_point` / `next_target_point` 用 `t_u.inverse_conversion_2d(point, gps, compass)` 从 CARLA 世界坐标转到 ego 坐标 `[x_forward, y_left]`；`theta = compass_filtered`。

### 4.4 `_build_obs_dict()`：多帧观测怎么组

```python
rgb_list = [rgb_history_list[-1 - i*5] for i in range(4) if -1 - i*5 >= -len(rgb_history_list)]
rgb_list = rgb_list[::-1]                       # 时间正序：t-15, t-10, t-5, t0
rgb_stacked = torch.stack(rgb_list, dim=0).unsqueeze(0)   # (1,4,3,512,1024)
lidar_last = lidar_history_list[-1]             # (3,448,448)
```

`run_step()` 随后把 `rgb_stacked` 逐帧转成 PIL（`(C,H,W)`→`(H,W,C)`×255），
把 `lidar_last` 也转成一张 PIL，再交给 `InterleaveInferencer`。
注意：MoT 的 RGB 用**全分辨率前视相机**（512×1024），crop 到 384 高只发生在 BEV encoder 支路。

### 4.5 `InterleaveInferencer` 的输入输出

定义文件：`Automot/evaluation/inference.py`。

**agent 侧实际调用参数：**

```python
output = self.inferencer(
    image=rgb_pil_list,             # 4 张 PIL，源尺寸 (1024,512)
    front=[rgb_pil_list[-1]],       # 最新一帧
    lidar=lidar_pil_list,           # 1 张 PIL，(448,448)
    text=prompt_cleaned,            # 自然语言 prompt
    understanding_output=understanding_output,   # False
    reasoning_output=reasoning_output,           # True
    max_think_token_n=inference_args.max_num_tokens,
    v_target_point=target_point_speed,           # (1,5) = [speed, tp_x, tp_y, ntp_x, ntp_y]
    bev_encoder_feature=bev_encoder_bev_feature, # (1,1512,8,8)
    do_sample=False, text_temperature=0.0, frame_idx=self.step)
```

**内部行为（代码事实）：**

- `__call__()` 把 `image` 中每张图 resize 到 `(512,256)` 放进 `input_list`，末尾追加 text；`front`/`lidar` 在 `_run_kv_cache_inference` 路径里未被拆包使用。
- `frame_idx % 2 == 0` 或首次时重建 text/image 的 KV cache（`_update_text_image_cache`）；否则复用 `_cached_gen_context`（慢路径每 2 帧一次）。
- `kv_cache_inference()` 把 BEV feature 投影为 64 个 1512 维 token（`_project_bev_encoder_feature` 校验 `(B,1512,8,8)` 或 `(B,64,1512)`），`v_target_point` 拆成 `velocity=v[0]`、`target_points=v[1:5].reshape(1,2,2)`，再填入推理 query：`reasoning_query_tokens`、`route_query_tokens`（20 个）、`waypoint_query_tokens`（6 个）。
- 输出：`text`（解码后的决策字符串）、`route = route_head(...).view(-1,20,2)`、`traj = waypoints_head(...).reshape(-1,6,2).cumsum(dim=1)`（**累计**位移）。

**输出消费：** `pred_traj (1,6,2)` 给纵向速度控制，`pred_route (1,20,2)` 给横向转向；`pred_decision` 经 `parse_decision_sequence()` 切成 1s/2s/3s 三个动作显示在 UI 上。

### 4.6 `control_pid()` / `interpolate_waypoints()`：traj / route 怎么变控制量

- `speed_waypoints = pred_traj.float()`。traj 点间隔 0.5s，取 index 0 和 1 的欧氏距离 ×2 → `desired_speed`（m/s）。
- `brake = desired_speed < 0.4 or speed/max(desired_speed,1e-5) > 1.1`。
- `delta = clip(desired_speed - speed, 0, 1)`；`throttle = clip(speed_controller.step(delta), 0, 1)`；若 brake 则 throttle=0。
- `route_interp = interpolate_waypoints(route_waypoints_np)`：先补 ego 原点，按累计弧长（加 `1e-4` 保证单调）用 `PchipInterpolator` 每 0.1m 采一点。
- `steer = turn_controller.step(route_interp, speed)`：横向 PID 按车速选 lookahead 点，算其方位角误差（→ `[-π,π]` → ×180/π/90），PID 输出后 clip 到 `[-1,1]` 并 `round(...,3)`。
- 返回 `(steer, throttle, brake)`；`target_point` 参数保留仅为 API 兼容，实际转向用的是 `route_pred`。
- 之后还有兜底：车速 `<0.1` 累加 `stuck_detector`，`>0.2` 清零；连续超时（且非停车起步）设置 `force_move=14`，强制 `throttle>=0.4`、取消刹车；车速 `>35 km/h` 强制 `throttle=0, brake=1`。

### 4.7 `RoutePlanner` 的作用

`team_code/nav_planner.py` 的 `RoutePlanner(min_distance=7.5, max_distance=50, lat_ref, lon_ref)`：

- `_init()` 从 OpenDRIVE 的 `geoReference` 读 `+lat_0/+lon_0`（失败时用前两个 route 点 + `fsolve` 反解，再失败则 0/0）。
- `set_route(self._global_plan_world_coord, gps=False)`：接收评测器 `set_global_plan()` 下采样（间隔 50）后的 CARLA 世界坐标点，预计算相邻点距离。
- `run_step(gps)`：在 50m 内找“最远但距离 ego ≥7.5m”的 route 点（变道指令放宽到 2×min_distance），弹出之前已走过的点；返回的 deque 中 `[0]` 是当前附近点，`[1]`/`[2]` 被 agent 用作 TP/NTP。
- `convert_gps_to_carla()` 负责 GNSS→CARLA 的投影（经纬度 + 高度）。

### 4.8 停车脱困 `ParkingEscape` 逻辑

1. **开局停车检测**（一次性）：预热结束后再等 200 帧，若相对起点位移 `<6m`，标记 `parking_start_detected=True`，禁用通用 `force_move`。
2. **死锁检测**：`_update_pos_snapshots()` 每 200 帧存一次 GPS 位置；窗口 1500 帧（75s）内最大位移 `<5m` 则判定死锁；冷却 2400 帧内不触发。
3. **激活**：`_activate_parking_escape()` 进入 phase 1，记录锚点与朝向，固定向左脱困，route 最多弹掉 5 个点让 TP 更远，清零 stuck/force_move。
4. **模型输入覆盖**：`_get_escape_target_points()` 在 phase 1 返回 ego 坐标 `(fwd=3.0, lat=+1*(5.0+1.5*attempt))` 作为新 TP/NTP，只替换 prompt 的速度+目标点，**不改** PID 用的原始 TP。
5. **控制覆盖**：phase 1 直接令 `steer = -d*0.65`（CARLA 正 steer 向右，d=+1 向左即负 steer）、`throttle=0.45`、`brake=False`。
6. **退出**：timer 40 帧到 0、位移 `>6m` 或朝向变化 `>25°` 时 `_end_parking_escape()`，进入冷却。代码中 phase 2（merge）注释存在，但 `_get_escape_target_points()` 只对 phase 1 返回覆盖点，其他 phase 返回 `(None,None)`。

### 4.9 UKF 定位平滑

`team_code/ukf_utils.py`：

- 状态 `x = [x, y, yaw, speed]`，观测量同维度（GPS→CARLA xy、IMU compass、速度计 speed）。
- `bicycle_model_forward()`：参数来自 World on Rails（前/后轴距、steer_gain、刹车/油门加速度），用上一帧 `steer/throttle/brake` 外推；速度做 Fast-ReLU 防止倒退。
- `state_mean` / `measurement_mean` 用 `atan2(Σw·sin(yaw), Σw·cos(yaw))` 处理角度均值；`residual_state_x` / `residual_measurement_h` 对角度差做 `[-π,π]` 归一化。
- agent 里 `P=diag([0.5,0.5,1e-6,1e-6])`，`R=diag([0.5,0.5,1e-15,1e-15])`，`Q=diag([1e-4,1e-4,1e-3,1e-3])`（照抄代码数值）。
- 滤波后的位置/朝向不仅进入 `tick_data`，还用于两帧 LiDAR 对齐（普通 LiDAR 和 BEV encoder LiDAR 各有一套 buffer）。

### 4.10 `render` / `save` 可视化

- `render_self_car / render_waypoints`（`team_code/render.py`）叠加自车框（黄）、MoT traj（绿）、MoT route（红），resize 到 200×200 成为 `tick_data['predicted_trajectory']`。
- `_draw_trajectory_on_bev()`：按 BEV 相机（z=50m、FOV=50°、512×512）算 `meters_per_pixel≈0.093`，把 ego 坐标 `[x_forward,y_left]` 映射到图像列/行（forward→上，left→右）；画 traj 绿线+渐变点、route 橙线蓝点、TP 青色、NTP 品红、ego 黄色。
- `tick_data` 还补充 `rgb_raw/rgb(800×600)`、三项动作决策、speed/control/language/time 文本，送 `DisplayInterface.run_interface()` 形成 1200×600 pygame 面板。
- `save()`（仅 `SAVE_PATH` 存在时）逐帧写 `rgb_front/%04d.png`、`bev/%04d.png`（带轨迹）、`lidar_bev/%04d.png`、`meta/%04d.json`，并在每帧覆写 `metric_info.json`。

---

## 5. 数据流格式与坐标约定

| 阶段 | 变量 / 键 | 形状（代码可读出） | 坐标系 / 单位 |
|---|---|---|---|
| 输入 | `input_data[id]` | `(frame_id, data)` 二元组 | 传感器原始坐标系 |
| 相机 | `CAM_FRONT[1][:,:,:3]` | `(512,1024,3)` uint8 BGR→RGB | 相机图像 |
| 点云 | `LIDAR[1][:,:3]` | `(N,3)`，N=null（动态点数） | LiDAR 系 → ego 化后为 ego/CARLA 系 |
| GNSS | `GPS[1]` | `(3,)` | `[lat, lon, altitude]` → CARLA `[x,y,z]` |
| IMU | `IMU[1][-1]` | 标量 | compass(rad) → `normalize_angle(compass-90°)` = CARLA yaw |
| 速度 | `SPEED[1]['speed']` | 标量 | m/s |
| LiDAR BEV（MoT 用） | `tick_data['lidar_bev']` | `(3,448,448)` float∈[0,1] | BEV 俯视（密度/高度/强度） |
| BEV encoder RGB | `bev_encoder_rgb` | `(1,3,384,1024)` bfloat16 | 裁剪后的前视 RGB |
| BEV encoder LiDAR | `bev_encoder_lidar_bev` | `(1,1,256,256)` float（`use_ground_plane=False`） | ±32m、4 px/m 直方图 |
| BEV 特征 | `bev_encoder_bev_feature` | `(1,1512,8,8)` | 64 个 token 后供 MoT 投影 |
| 多帧 RGB | `rgb_stacked` | `(1,4,3,512,1024)` → inferencer 内 resize 每张到 `(512,256)` | 时间顺序 t-15,t-10,t-5,t0（stride=5 帧） |
| Prompt 数值 | `target_point_speed` | `(1,5)` = `[speed, tp_x, tp_y, ntp_x, ntp_y]` | ego `[x_forward,y_left]`，m / m/s |
| 模型轨迹 | `pred_traj` | `(1,6,2)`，累计位移；点间隔 0.5s，共 3s | ego `[x_forward,y_left]`，m |
| 模型路线 | `pred_route` | `(1,20,2)` | ego `[x_forward,y_left]`，m |
| 插值 route | `route_interp` | `(M,2)`，M 由弧长决定，间距 0.1m | ego |
| 控制输出 | `carla.VehicleControl` | `steer∈[-1,1], throttle∈[0,1], brake∈{0,1}` | CARLA 控制量 |

**ego 坐标系约定（来自代码）**：`t_u.inverse_conversion_2d(point, translation, yaw) = R(yaw)^T @ (point - translation)`，
即模型输入/输出均为 **x 向前、y 向左**（单位米）；BEV 图像渲染时把 y 取反转换成“右为正”的像素列。
`traj` 是 `cumsum(dim=1)` 后的累计位置，不是增量。
世界坐标为 CARLA `x/y/z`，`compass` 已减 90° 转为 CARLA yaw（`[-π,π]`）。

> 关于任务描述里提到的 `lidar_bev (6,256,256)`：这是 **IVFC 比赛侧** `ModelInput.ivfc_bev_grid`
> 的布局（相机 3 + LiDAR 1 + 雷达 2 通道，见 `sdk/examples/ivfc_agent/contracts.py`），
> 官方 agent 代码里并没有这个张量；官方走的是 `(3,448,448)` LiDAR BEV 和 `(1,1,256,256)` BEV-encoder 直方图。
> 两者不能混为一谈。

---

## 6. 与移植版 `sdk/examples/ivfc_agent/models/automot_agent_backend.py` 的对应关系

本机移植版文件：`/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/examples/ivfc_agent/models/automot_agent_backend.py`（225 行）。

| 官方 `MOTAgent` | IVFC 移植版 | 说明 |
|---|---|---|
| `get_entry_point()` → `MOTAgent` | `models/factory.py` 按配置构造 `AutomotAgentBackend` | IVFC 是 `Agent.reset/run_step/close` 生命周期，不用 Leaderboard 入口 |
| `setup()` 内 `load_model_mot` + tokenizer/Inferencer | `AutomotBackend.load()` → `AutomotAgentBackend.load()` 调 `super().load()` | 模型栈在后端基类完成 |
| `sensors()` 申请 6 类 CARLA 传感器 | `ModelInput` 由 SDK 从固定传感器配置构造 | 算法侧不再 spawn 传感器 |
| `tick(input_data)` | `AutomotAgentBackend.tick(model_input)` | 只对齐键名：`CAM_FRONT/GPS/IMU/SPEED/LIDAR_BEV/theta/target_point/...`；**无 UKF、无两帧点云拼接** |
| `_build_obs_dict()`（4 帧 RGB，stride=5） | `model_input.rgb_sequence`（SDK history） | 比赛手册写历史最多 2 帧，不能照搬 4 帧采样逻辑 |
| `generate_lidar_bev_images` + BEV encoder 支路 | `model_input.ivfc_bev_grid` `(6,256,256)` 或旧 `lidar_bev` | 用预计算 IVFC BEV 喂 BEV encoder（后端有 adapter 分支） |
| `build_cleaned_prompt_and_modes` + `InterleaveInferencer` | `AutomotBackend.infer(model_input)` | 输出 `traj=(6,2)`、`route=(20,2)` 的 `TrajectoryPrediction` |
| `control_pid(route, speed, traj)` | `AutomotAgentBackend.control_pid(...)`（numpy 版，公式一致） | 写入 `meta['direct_control']`，由 `policy.py:148-153` 优先采用，避免二次解算 |
| `carla.VehicleControl` | `{throttle, brake, steer, reverse, hand_brake}` 五字段 dict | `policy.py` 再加安全层 `SafetyVerdict` 覆盖 |
| 停车脱困 / force_move / UKF / `_hic` / `save()` | **null**（移植版 backend 中没有这些逻辑） | 对应功能在 IVFC 侧不存在或未实现 |

**为什么不能原样用于 IVFC 比赛（代码事实）：**

1. **依赖不可用**：官方 agent 顶部 `import carla`、`srunner...CarlaDataProvider`、`agents.navigation.local_planner.RoadOption`、`preprocess.generate_lidar_bev_b2d` 等；比赛手册明确“车辆、传感器、地图与仿真时钟由环境管理，算法通过 SDK 获取数据，**禁止直接访问 CARLA 端口**”（`docs/参赛者手册v2.0.zh-CN.md` 第 3 节）。算法镜像里没有这些依赖。
2. **生命周期不同**：Leaderboard 是 `get_entry_point → setup/sensors/set_global_plan → __call__ → destroy`；IVFC 是 gRPC 服务里的 `Agent.reset(request) → run_step(request) → close()`，同一进程要支持多回合自检和驾驶。
3. **输入不同**：官方 1 路 1024×512 前视相机 + 64 线 LiDAR + GNSS/IMU/速度计；IVFC `fixed-rig-v1` 是 6 路 1600×900 BGRA 相机、5 路雷达、LiDAR `(N,4)`、GPS/IMU/Speed 固定 ID，并且每帧只带最多 2 条历史观测。
4. **输出协议不同**：官方返回 `carla.VehicleControl`；比赛要求五个有限 Python 标量的字典， steer 归一化到 `[-1,1]`，反向/手刹必须显式给出。
5. **地图/定位不同**：官方 `_init()` 通过 `CarlaDataProvider.get_map().to_opendrive()` 取 geoReference；IVFC 在 `reset` 请求里收到地图内容，不能调用 CARLA API。

---

## 7. 未确认项（null，不推测）

| 项目 | 状态 |
|---|---|
| 官方模型权重文件 / checkpoint 实际内容 | null（工作站 `Automot/checkpoints` 是指向外部磁盘的软链，未拷贝、未读取） |
| 官方评测指标（分数、成功率、延迟基准） | null（源码里没有这类数字，也从未运行评测） |
| 模型训练数据、超参来源、`max_num_tokens` 之外的最优配置 | null |
| 官方 release 的 README / 文档正文 | null（拷贝目录中没有对应文档文件） |
| 本 README 所述流程的运行验证 | null（只做静态代码阅读 + AST 语法检查，未启动任何仿真/进程） |
| `tick_data['bev']` 在非 `IS_BENCH2DRIVE` 场景下的可用性 | 代码事实：`tick()` 无条件读 `input_data['bev'][1]`，而 `sensors()` 只在 `IS_BENCH2DRIVE` 为真时申请该相机；未运行验证其后果（写 null） |
| `IS_BENCH2DRIVE` 与 `agent_wrapper.py` 里用 `SAVE_PATH` 当可视化开关的差异是否造成问题 | 未验证（null）；两者在代码中确实用的是不同环境变量 |

---

## 8. 已加中文注释的文件（本机副本）

| 文件 | 注释重点 |
|---|---|
| `review_code/automot_official_agent/leaderboard/team_code/mot_b2d_agent.py` | `get_entry_point`、`MOTAgent.setup`、`sensors`、`tick`、`_build_obs_dict`、`run_step`、`control_pid`、`interpolate_waypoints`、`_activate_parking_escape`、`_get_escape_target_points`、`save`、`destroy` 及关键中间步骤 |
| `review_code/automot_official_agent/leaderboard/team_code/nav_planner.py` | `PIDController`、`LateralPIDController`、`RoutePlanner`（含 `run_step` 内联说明） |
| `review_code/automot_official_agent/leaderboard/leaderboard/autoagents/autonomous_agent.py` | `sensors`、`run_step`、`__call__` |

注释只新增中文说明（普通注释与 docstring 内容），未修改任何逻辑、数值或原有注释；已用 `diff -u` 对工作站原始文件核对（无删除/改动行），三个文件均通过 `ast.parse` 语法检查。
