# PCLA-Bridge：不启动 CARLA server 的 PCLA agent 跨域运行/离线回放桥（arXiv 2610.28696v1，代码级 CPU 检查）

更新：2026-12-15  
来源：arXiv **2610.28696v1**（2026-10-20，cs.SE/cs.RO）、论文 PDF/abs、GitHub `MasoudJTehrani/PCLA` commit `da66f8f7` 的 `pcla_bridge/` 子目录 snapshot。只读/CPU；用 stub `carla`/PCLA 模块实际执行了 bridge 代码；未启动 CARLA、未跑模型推理、未下载权重/artifacts。  
结论先行：PCLA-Bridge 是 PCLA 仓库里的**部署/回放工具，不是新驾驶模型**。它让 **sensor-only** 的 PCLA agent 从任意传感器源接收输入、输出 throttle/steer/brake 控制，**无需运行 CARLA server**；内部负责 agent 独立加载/依赖隔离、CARLA wire format marshalling（BGR/BGRA 相机、LiDAR、GNSS、IMU、speed）、GPS 路线设置和合成时钟。论文在 CARLA 记录 + nuScenes 真值日志离线回放，并在 **MetaDrive / AWSIM / AlpaSim** 三个外部模拟器上让 8 个 sensor-only agent 无修改闭环运行。代码级检查发现：需要 PCLA 根目录（`agents.json`、`pcla_functions`、`leaderboard_codes`）、`carla` Python 类型包和每个 agent 自己的环境；**相机只做 BGR→BGRA/alpha，不转 RGB、不 resize、不检查 FOV/位置/频率**；不注入 K/外参；**不能运行 privileged agent**（PlanT/PlanT2/CaRL/Roach 等 `plant`/`plant2`/`carl` 家族被拒）和 `autoware`；`bridge_sample.py` 把单路前视视频复用到所有非前视相机并补零 LiDAR，只是 demo，不能当 6V 回放器。对 S7：可作为 sensor-only PCLA agent（ORION/MindDrive/SimLingo 等）的**离线/跨模拟器运行壳**参考，但不能解决 S7 fixed-rig FOV/K/6V 标定、10Hz/控制接口或 S5 特权教师问题；不替代 CARLA 实时评测。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **PCLA-Bridge: A Framework for Cross-Domain Deployment of CARLA Agents** |
| arXiv / 类型 | **2610.28696v1**（2026-10-20，cs.SE；cs.RO），arXiv preprint；相关 ASE 2026 extended abstract “PCLA-Bridge: The Reusability of CARLA-Trained Autonomous Driving Agents beyond the CARLA Simulator” |
| 作者/单位 | Masoud Jamshidiyan Tehrani, Jinhan Kim, Paolo Tonella；Università della Svizzera italiana（USI），Lugano |
| 论文 license | **CC BY 4.0** |
| 代码 | **不是独立仓库/pip 包**，位于现有 PCLA 仓库 `MasoudJTehrani/PCLA` 的 `pcla_bridge/` 子目录；根 repo **Apache-2.0**，commit `da66f8f775e762ca70d93dd89f78883bc9c6eef9`（2026-12-09T09:04:55Z，Merge PR #15 PlanT skip trigger volumes），repo ~363 MB/102 stars |
| 关键文件 | `pcla_bridge.py` 22,144B（`PCLAAgentBridge`）、`bridge_sample.py` 3,459B、`make_sensor_packs.py` 20,493B、`pcla_bridge/README.md`、`samples/sensor_packs/`（含 ORION/MindDrive/SimLingo 等真实 sensor spec/pack） |
| 产物 | HF dataset `MasoudJTehrani/pcla-bridge-evaluations`（未下载）；demo video `Z0uGPAGPR8c`；论文 PDF 中链接里的 `pcla bridge` 是空格排版问题，实际路径 `pcla_bridge` |
| 第三方许可 | PCLA repo vendor 大量 agent（DeepSight/Qwen/SimLingo/MindDrive/ORION 等）各自保留 upstream 许可；根 Apache-2.0 不覆盖第三方模型/数据条款 |

---

## 2. 方法/工具功能

- **抽象契约**：`control = agent.run_step(input_data, timestamp, vehicle=None)`；`input_data` 为 `{sensor_id: (frame_int, array)}`，`carla` 包只用于数据类型（`VehicleControl`/`Transform`/`Location`），**不需要 CARLA server/world ticking**。
- **PCLAAgentBridge**：
  - 构造时解析 `agents.json` 中的 agent/config 路径，隔离加载 agent 模块；
  - `sensor_layout()` 返回 agent 自己 `sensors()` 的规格；
  - `set_route(gps_waypoints, commands=None)` 用首个航点做局部等距圆柱投影，生成 `global_plan_gps`（`{"lat","lon","z"}`）和 `global_plan_world`（`carla.Transform`），默认命令 `RoadOption.LANEFOLLOW`，支持每航点显式命令；
  - `step(sensors, dt=0.05)` 检查已设路线 → `_marshal` 转 CARLA wire format → 推进合成 `GameTime` → 调 `agent.run_step(input_data, timestamp, vehicle=None)` → 返回 `carla.VehicleControl`，并强制 `manual_gear_shift=False`；
  - 输出是**低层 throttle/steer/brake**（不是轨迹/6×2）；安全层、执行器映射、GPS/路线/相机帧一致性由集成方负责。
- **可移植分类**：
  - **Sensor-only（可跑）**：`tt`、`minddrive`、`orion`、`simlingo`、`lmdrive`、`interfuser`、`neat*`、`lav*`、`tfv3/4/5/6`、`wor`、`lbc`；
  - **Privileged（代码拒绝）**：`plant`（→`plant2`）、`carl` 家族（含 `roach`/CaRL/PlanT/PlanT2 等变体），因依赖仿真器真值 ego pose/BEV map；代码集合 `PRIVILEGED_AGENTS={"plant","plant2","carl"}`；
  - **Unsupported**：`autoware`（外部 ROS 2 栈，不是 `run_step` 模型）。
- **论文实验**：8 个 sensor-only agent（camera-only：TFv4 aim、LBC、NEAT、SimLingo；camera+LiDAR：TFv4 lav、TFv5、ThinkTwice、InterFuser）：
  - 离线回放：CARLA 记录（可沿路线跟踪）+ 真实 nuScenes 日志（前视真实图像 + ego pose；能左转但在真实图像上 throttle 近零，域差表现为过度保守）；
  - live sim-to-sim：MetaDrive（Python/Panda3D）、AWSIM（Unity/ROS2/Autoware）、AlpaSim（NuRec 3DGS gRPC；agent 在另一台机器通过 SSH tunnel 与渲染器通信）；缺 LiDAR 的源会自动补零通道，支持缺失模态降级；
  - 路线覆盖（on-route distance m，场景 A/B）示例：TFv4 lav MetaDrive 195/197、AWSIM 40/39、AlpaSim 80/40；SimLingo 130/73、0/11、80/39；NEAT 42/18、0/9、26/38；没有单一 agent 在所有模拟器占优；
  - 集成只需三块 glue：control-output translation（例如 AlpaSim 将 steer/油门/刹车转成轨迹点）、frame calibration（GPS 轴反向/朝向/转向符号）、sensor mapping。

---

## 3. 代码级契约与发现（CPU stub 实测）

在 `test_pcla_bridge_contract.py` 中，用 stub `carla`/`pcla_functions`/`leaderboard_codes` 和 fake sensor-only agent 实际 import/执行 `pcla_bridge.py` 快照（未启动 CARLA、未加载模型）：

| 项 | 实测/源码事实 |
|---|---|
| 加载依赖 | `import carla`（仅类型）；`__init__` 需要 `pcla_functions.give_path/clear_agent_modules`、`leaderboard_codes.timer.GameTime` 和 PCLA 根目录 `agents.json`；因此仍需 PCLA 环境/agent 自身依赖，不是单文件零依赖 |
| 输入格式 | `_marshal` 把普通读数转为 `{id: (frame_int, value)}`；注意 `_marshal` 在 `_frame += 1` 前执行，首帧 packet frame=0，之后 1,2…；合成 `GameTime` 时间从 `dt` 开始（默认 0.05s = 20Hz） |
| 相机 | 接受 `HxWx3` BGR 或 `HxWx4` BGRA；3 通道时**仅追加 alpha=255** 并转 BGRA uint8；**不做 RGB→BGR 转换**（传 RGB 会静默交换通道）、**不 resize**、不检查 width/height/FOV/位置/采样率；错误通道数抛 ValueError |
| LiDAR | 输入任意 `Nx4` 数组（或可 reshape 成 -1,4）转 float32；缺失报错（除非 agent 不声明） |
| GNSS/IMU/speed | GNSS `[lat,lon,alt]` float64；IMU 7-vector float64；speed 包装为 `{"speed": np.float64(value)}`（同时支持 `.item()` 与 float 检查）；`bridge_sample.py` 中 LiDAR `np.zeros((1,4))` 是 sample 行为，不是 bridge 自动补零 |
| Radar/可选传感器 | 缺失检查跳过 id=`bev` 及类型前缀 `sensor.opendrive_map` / `sensor.collision`；额外传感器忽略。**例外**：当 `agent.training_config.use_radar_detection is False`（如 `tfv6_noradar`/`visiononly`），bridge 自动补 `np.zeros((0,4),float32)` 空 radar；已提供 radar 则保留。`tfv6_regnet` 等雷达启用变体缺 radar 会 KeyError |
| 路线 | `set_route` 默认全部 `LANEFOLLOW`；实测 3 个 GPS 航点局部投影 y≈0.00045×111319≈50.09m、x≈0.0003×111319×cos(52.52°)≈20.3m；显式 `Right/Left/LANEFOLLOW` 命令原样传给 `set_global_plan`；GNSS guard 处理符号但**仍需集成方验证 GPS/路线/相机帧一致** |
| 时钟/vehicle | `step` 用合成 `GameTime` 按 `dt` 递增；`vehicle=None`；返回 `VehicleControl` 且 `manual_gear_shift=False`；未先 `set_route` 调 `step` 抛 RuntimeError |
| 拒绝策略 | 实测 `carl_roach_0`/`carl_carl_0`/`plant2_plant2_0` 在加载前 ValueError（privileged）；`autoware_v1` ValueError（非 sensor-in 模型） |
| Sensor pack 实测 | ORION/MindDrive 共享 6 相机 1600×900，前/左/右/后左/后右 FOV70、后视 FOV110 + IMU/GPS/SPEED；SimLingo `rgb_0` 1024×512 FOV110 + IMU/GPS/SPEED；spec 只有 x/y/z/roll/pitch/yaw/width/height/fov，**无 K/intrinsics/外参标定字段** |
| Sample 限制 | `bridge_sample.py` 把同一 `video.mp4` 帧 resize 后喂所有相机，非前视相机复用前视图并打印 note；LiDAR 补零；日志仅 `route.json + video.mp4 + telemetry.jsonl`，**不是 6V/多视角回放器** |
| 已知论文/代码小点 | 文档说“不伪造缺失传感器”，但代码对 `use_radar_detection=False` 的 tfv6 雷达是明确自动补零例外；`bev`/map/collision 为可选；文档声明 sensor-only 列表与 `sensor_packs/README` 一致 |

---

## 4. 对 S7/S5 的判断

**S7：可选离线/跨模拟器运行壳，不是模型/6V 适配方案。**

- 可用来在没有 CARLA server 的环境下跑 **sensor-only PCLA agent**（ORION/MindDrive/SimLingo/TFv4-6/ThinkTwice/NEAT/LBC 等）做离线日志回放或外部模拟器测试；但需要 PCLA 根环境 + `carla` Python 类型包 + agent 自己的模型环境；
- **不解决 fixed-rig S7 标定/FOV**：bridge 只按 agent 自己的 `sensors()` 规格喂数据，不注入 K/lidar2img/lidar2cam；ORION/MindDrive 6V FOV70/110/1600×900 与 S7 fixed-rig FOV64.56/89.34/K/位置不同；SimLingo 单前视 FOV110；
- **相机色彩/尺寸陷阱**：S7 服务若给 RGB，bridge 不转换，静默错通道；需要调用方明确 BGR/BGRA；也不自动 resize 到 agent 规格；
- **输出不是 6×2**：只返回低层 throttle/steer/brake；S7 现有 controller/轨迹 adapter、安全层仍需自己的服务链；
- **Sample 不能当 6V 回放**：`bridge_sample.py` 复用前视图+零 LiDAR；
- 与 live CARLA 相比不是必需（live CARLA 已有 agent runner），但可用于**无 CARLA 的本地/离线回归**或跨模拟器一致性测试；
- 不改变 S7 6V 顺序（AlignDrive primary → SparseDriveV2 conditional → HiP-AD hold）。

**S5：不能替代特权教师运行。**

- PCLA-Bridge 明确拒绝 privileged agent（`plant`/`plant2`/`carl` 家族），因此不能用来跑 LEAD/PDM-Lite 类特权 S5 教师/S5 scenario 专家；
- 只对 sensor-only 学生策略的离线回放有参考价值；无 work-zone 评测；不改变 S5 教师/采集路线。

---

## 5. CPU-only 校验

`test_pcla_bridge_contract.py` 已运行通过（实际执行 bridge 源码 + stub carla/PCLA 模块，CPU only）：

```text
OK: PCLA-Bridge paper/code/license/contract check (CPU only).
  arXiv 2610.28696v1 (CC BY 4.0); PCLA repo Apache-2.0 commit da66f8f7; pcla_bridge/ subdirectory
  runs sensor-only agents without CARLA server; needs carla types + PCLA root + agent env
  camera BGR/BGRA -> BGRA uint8, no RGB conversion/resize/FOV check; lidar/gnss/imu/speed marshalled
  blocks privileged plant/plant2/carl(roach) and autoware; tfv6 noradar auto-zero radar
  sample script reuses front video + zero LiDAR; not 6V; no K/extrinsics; not S7 calibration adapter
```

事实文件：`repos/ad_models/pcla_bridge/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2610.28696v1、CC BY 4.0、作者/单位、相关 ASE 2026 extended abstract；
- PCLA repo Apache-2.0、commit `da66f8f7`、`pcla_bridge/` 文件/大小/非独立包；
- 实际执行了 bridge 源码的加载/marshal/route/clock/block 逻辑（stub 环境）：首帧 frame=0、BGR→BGRA alpha=255、不转 RGB/resize、LiDAR reshape/float32、GNSS/IMU/speed 格式、可选 bev 跳过、缺失报错、tfv6 无雷达自动补零、privileged/autoware 拒绝；
- ORION/MindDrive 6V 1600×900 FOV70/110 与 SimLingo 1024×512 FOV110 的 PCLA sensor pack spec；无 K/标定字段；
- 论文 8 agents × 3 simulators route coverage 表和离线回放结论。

### 没证明

- 真实 PCLA agent 加载/权重推理/GPU 显存/延迟；
- 真实 CARLA server 或 MetaDrive/AWSIM/AlpaSim 闭环运行；
- S7 fixed-rig 6V 经 bridge 的驾驶表现（FOV/K/相机位置不匹配）；
- S5 特权教师运行（被代码拒绝）；
- 所有权重/artifacts 下载与 license 核验。

---

## 7. 参考

- <https://arxiv.org/abs/2610.28696>
- <https://github.com/MasoudJTehrani/PCLA/tree/main/pcla_bridge>（commit `da66f8f7`）
- <https://huggingface.co/datasets/MasoudJTehrani/pcla-bridge-evaluations>（未下载）
- `repos/ad_models/pcla_bridge/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,pcla_bridge/,samples/}`
- `experiments/ad_models/test_pcla_bridge_contract.py`
