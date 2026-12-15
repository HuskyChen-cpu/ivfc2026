# CarDreamer：CARLA0.9.15 上的世界模型 RL 自动驾驶平台/任务套件（BEV/相机/LiDAR 占据/意图共享；DreamerV2/V3；15 任务；非商业许可；环境兼容性检查 watchlist）

更新：2026-12-16  
来源：arXiv **2405.09111v2**（v2 2024-07-25，v1 2024-05-15；cs.RO/cs.AI；paper **CC BY-NC-SA 4.0**；发表于 **IEEE Internet of Things Journal**，DOI 10.1109/JIOT.2024.3479088；README 称 2024-10 accepted IEEE IoT；DynaDreamer 引文 vol.12 no.3 pp.2866–2875 2025）；作者 Dechen Gao*、Shuangyu Cai*、Hanchu Zhou*、Hang Wang*（共同一作）、Iman Soltani、Junshan Zhang；公开 repo **`ucd-dare/CarDreamer`** commit **`160132436aeda1de54956f9910e56f3970a565aa`**（2025-12-12T00:51:39Z "Fix"；repo pushed_at 2026-11-30T18:52:40Z；179 files/1.3MB；**root LICENSE 为 UC Regents/UC Davis 自定义非商业研究/教育许可**，GitHub API license NOASSERTION；vendored DreamerV2/V3 MIT）；snapshot 完整代码（147 Python AST 通过、YAML 解析、动作映射 CPU 测试）；HF `ucd-dare/CarDreamer` task checkpoints 未下载；CARLA0.9.15/资产/权重未下载；无 GPU/CARLA 运行；任务/平台数值（未实测）。  
结论先行：CarDreamer 是 **CARLA 0.9.15 上的开源世界模型 RL 自动驾驶学习平台/环境**（非 S7 固定 rig 6V 感知规划器，也非 S5 施工区场景）：三部分——① 解耦的 **DreamerV2/DreamerV3** 世界模型骨干，通过标准 Gym 接口与任务通信；② 内置 **15 个具体驾驶任务**（`tasks.yaml` 共 16 块含 base anchor `carla_wpt`；任务含 navigation、four_lane、overtake、right_turn_simple/medium/hard/random、left_turn_simple/medium/hard、roundabout、lane_merge、traffic_lights、stop_sign、follow；Town03/Town04；默认 town Town04，fixed_delta0.1s=10Hz，time_limit500步=50s，desired_speed4–5m/s，out_lane_thres3/5/6）；③ 任务开发套件/可定制 Observer-Handler 观测（BEV、相机、LiDAR、collision、spectator、intention-sharing message）与 Flask 网页监控。默认观测（common.yaml）：**BEV 128×128×3**（obs_range32m、ego_offset12、sight_fov150、obs full/recursive_fov/fov、waypoint visible/neighbor/all，entities roadmap/waypoints/ego/background vehicles/traffic lights/stop signs；含 `birdeye_wpt_with_errors` error_rate0.2 传输错误）、**相机 RGB 128×128 FOV120°**（x1.5,z2.0）、**LiDAR ray_cast 32ch range32 →128×128×3 占据图**（z2.1）、collision 标量、spectator512×512 FOV90；**无 radar handler**。动作默认 **discrete=True**：`discrete_acc=[-2,0,2]` × `discrete_steer=[-0.6,-0.2,0,0.2,0.6]` = **15 动作**；可切连续 acc[-3,3]/steer[-1,1]；`CarlaBaseEnv.get_vehicle_control` 将 acc 映射 throttle/brake=clip(±acc/3)，并做 `steer=float(-steer)` **符号反转**（CPU stub 测试通过：discrete action0→throttle0/brake0.6667/steer+0.6；action14→0.6667/0/-0.6；continuous [3,1]→1/0/-1；[-3,-1]→0/1/+1）。依赖：Python3.10 conda+flit、`carla==0.9.15`、`gym==0.12.5`、numpy1.24.3、flask3.0.3、opencv4.9–<5、ruamel.yaml/networkx3.1/Shapely1.8.4/pyyaml6.0.1；README 单张 4090 训练 DreamerV3 显存 **10–20GB+3GB CARLA**。许可/边界：root 代码仅允许**非营利教育/研究机构非商业使用**（不可进商业提交镜像，需联系作者）；paper CC BY-NC-SA 4.0；vendored DreamerV2/V3 为 MIT；CARLA0.9.15 而非 S7/LEAD 的 0.9.16；无 6×2 waypoint 输出/route XML/B2D leaderboard 评测/固定 rig 6V 1600×900+LiDAR+radar/S5 work-zone/LEAD 场景；**CARLA0.9.15 世界模型 RL 环境/任务套件 watchlist**（DynaDreamer 的基础环境；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **CarDreamer: Open-Source Learning Platform for World Model based Autonomous Driving** |
| arXiv/状态 | **2405.09111v2**（v2 2024-07-25，v1 2024-05-15；cs.RO/cs.AI；paper **CC BY-NC-SA 4.0**；发表于 **IEEE Internet of Things Journal**，DOI 10.1109/JIOT.2024.3479088） |
| 作者/单位 | Dechen Gao*、Shuangyu Cai*、Hanchu Zhou*、Hang Wang*、Iman Soltani、Junshan Zhang（*共同一作）；repo/pyproject 邮箱显示 UC Davis 与清华大学；root license 为 UC Regents/UC Davis |
| 代码/权重 | **公开 repo** `ucd-dare/CarDreamer` commit `160132436aeda1de54956f9910e56f3970a565aa`（2025-12-12T00:51:39Z "Fix"；179 files/1.3MB；root **自定义 UC Regents UC Davis 非商业研究/教育许可**，GitHub API NOASSERTION；vendored DreamerV2/V3 MIT）；HF `ucd-dare/CarDreamer` 任务 checkpoints 链接未下载；无权重/CARLA资产入库 |
| 依赖 | Python3.10 conda + flit；`carla==0.9.15`、`gym==0.12.5`、flask3.0.3、opencv-python>=4.9<5、numpy1.24.3、ruamel.yaml0.18.6、typing_extensions4.5.0、networkx3.1、Shapely1.8.4、pyyaml6.0.1；DreamerV2/V3 模型依赖独立；CARLA0.9.15/上游条款独立 |

---

## 2. 环境/代码事实与 CPU 检查

- **结构**：`car_dreamer/` 环境（`CarlaBaseEnv`+`carla_follow/four_lane/lane_merge/left_turn/navigation/overtake/right_turn/right_turn_random/roundabout/stop_sign/traffic_lights/wpt/wpt_fixed`），`toolkit/carla_manager`（WorldManager/VehicleManager/utils，Client 127.0.0.1:2000、TrafficManager），`toolkit/observer` handlers（camera/lidar/collision/spectator/birdeye/message/simple，BirdeyeRenderer/MapRenderer），`toolkit/planner` navigation controllers，`toolkit/monitor` Flask web server；`dreamerv2/` 与 `dreamerv3/` 完整 vendored 实现；`configs/common.yaml`、`configs/tasks.yaml`；`docs/`；`train_dm3.sh`/`train_dm2.sh`/`eval_dm3.sh`。
- **任务**：`tasks.yaml` 16 块 = base `carla_wpt` + **15 个具体任务**；`common.yaml` 默认 `town=Town04`、`fixed_delta_seconds=0.1`（10Hz）、`actor_active_distance=100`、`auto_lane_change=True`、`tm_seed=2024`；turn/roundabout/follow/traffic_lights 用 Town03，lane_merge/stop_sign 用 Town04；base reward desired_speed4–5m/s、time_limit500（50s）、out_lane_thres3/5/6、reward scales waypoint/speed/collision30/out_of_lane3/destination20（overtake 等另有 exceeding/overtake/early_lane_change/stay_same_lane）；无 work-zone/施工区任务。
- **观测**：见上；BEV obs_range32m、ego_offset12、sight_fov150、sight_range32；相机128×128 FOV120 tick0.1；LiDAR32ch range32 tick0.1；spectator512×512 FOV90；intention-sharing message n_commands3、error_rate0.2；**无 radar**；未验证与 S7 fixed-rig 6V 1600×900+5radar+LiDAR 相机/雷达契约。
- **动作/控制**：默认离散 15 动作；`get_vehicle_control` 的 throttle=clip(acc/3)、brake=clip(-acc/3)、steer=-steer 已用 stub `carla.VehicleControl` CPU 测试通过；无 6×2 waypoint/控制输出协议。
- **CPU 检查**：179 files，147 Python AST 解析通过；PyYAML 解析 common/tasks 配置（观测键/动作默认/任务/城镇）；root LICENSE 与 vendored 许可文本验证；动作映射测试；`cpu_check_output.txt` 存输出；`test_cardreamer_contract.py` 重跑（`sys.dont_write_bytecode` 无 pycache）；无 CARLA/GPU/权重/数据。

---

## 3. 许可/边界

1. **Licensing**：root LICENSE 写明 CarDreamer 为 The Regents of the University of California（UC Davis）专有财产 ©2024，**仅允许非营利教育/研究机构非商业使用/再分发**（保留版权/免责声明、不得用商标背书；GitHub API NOASSERTION）；paper CC BY-NC-SA 4.0；vendored `dreamerv2/LICENSE`（MIT Danijar Hafner 2020）与 `dreamerv3/LICENSE`（MIT DreamerV3 2023 + CuriousReplay MIT）独立。**不可进入商业提交镜像**；HF checkpoints 未下载、条款未核。
2. **环境限制**：CARLA **0.9.15**（非 LEAD/S7 常用 0.9.16）；Python3.10/Gym0.12.5/flit 栈；DreamerV3 单 4090 需 10–20GB+3GB CARLA 显存；低维/特权 BEV 与 128×128 相机/LiDAR 占据图；离散/2D连续 acc+steer；固定 Town03/04 城市任务；无固定 rig 6V/LiDAR/radar、无 route XML/leaderboard/B2D、无 S5 work-zone/LEAD 语义；README 无数值表（仅图示）。
3. **平台定位**：世界模型 RL 开发/评测平台，适合做世界模型/RL、可观测性（full/FOV/recursive FOV）、意图共享与传输错误消融；不是 S7 部署模型/教师。

---

## 4. 对 S7/S5 的判断

**S7/S5：CARLA0.9.15 世界模型 RL 环境/任务套件 watchlist（DynaDreamer 基础环境），不是部署候选/教师。**
- 可借鉴：① Gym 接口 + Observer-Handler 可插拔观测设计，可对 BEV/相机/LiDAR/意图消息做观测与鲁棒性消融；② 多任务 YAML 配置与任务开发套件；③ 意图共享 transmission error 建模与部分可观测（FOV/recursive FOV）设置；④ 与 DynaDreamer 的动力学上下文/跨底盘实验配套。
- 不可直接用于 S7/S5：非商业许可；CARLA0.9.15；低维特权 BEV/128×128 相机/LiDAR 占据、无 fixed-rig6V+radar；无 6×2 waypoint/route XML/B2D 评测；无 S5 work-zone/LEAD；checkpoints 未下载；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_cardreamer_contract.py` 已运行通过（读 snapshot/论文/代码事实 + 147 Python AST + YAML 解析 + stub 动作映射测试，CPU only，无 GPU/CARLA/权重/数据）：

```text
OK: CarDreamer repo/environment/action-mapping contract check (CPU only).
  arXiv 2405.09111v2 (2024-07-25; IEEE IoT J DOI 10.1109/JIOT.2024.3479088; paper CC BY-NC-SA 4.0; UC Davis/Tsinghua)
  repo ucd-dare/CarDreamer commit 1601324 (2025-12-12, 179 files/1.3MB, 147 Python AST-parsed; NOASSERTION custom UC Regents NONCOMMERCIAL license; vendored DreamerV2/V3 MIT)
  env CARLA0.9.15 Python3.10/Gym0.12.5/flit; BEV128x128x3+camera128x128 FOV120+LiDAR32ch->128x128 3ch+collision/spectator/messages; no radar
  tasks 16 YAML blocks=base carla_wpt+15 concrete (turns/roundabout/lane_merge/overtake/navigation/four_lane/traffic_lights/stop_sign/follow) Town03/Town04; dt0.1 500-step limits; no work-zone
  action default discrete 3 acc x5 steer=15 actions / continuous acc[-3,3] steer[-1,1]; stub-tested mapping throttle=clip(acc/3)/brake, steer sign inverted
  checkpoints HF not downloaded; no CARLA/GPU/weights/data; noncommercial license; not S7 fixed-rig6V/6x2 waypoint/S5 teacher; world-model RL env watchlist; 未实测
```

事实/代码文件：`repos/ad_models/cardreamer/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,repo_tree.txt,cpu_check_output.txt,code/...}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2405.09111v2、IEEE IoT DOI、paper CC BY-NC-SA、作者、repo commit 1601324/179 files/147 Python AST、root 非商业许可与 vendored MIT 许可；
- CARLA0.9.15/Python3.10/Gym0.12.5 依赖、观测配置、15 任务/Town03/04、默认 15 离散动作/连续动作与 throttle/brake/steer 符号映射；
- 无雷达/fixed-rig6V/6×2 waypoint/B2D/S5 work-zone；HF 权重未下载、无 CARLA/GPU 运行。

### 没证明

- CARLA0.9.15 环境运行/任务渲染/DreamerV2/V3 训练评测/checkpoint 性能；真实 VRAM/延迟；与 S7 fixed-rig 6V 或 S5 work-zone 的兼容；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2405.09111>
- <https://github.com/ucd-dare/CarDreamer>
- <https://ucd-dare.github.io/cardreamer.github.io/>
- `repos/ad_models/cardreamer/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/...}`
- `experiments/ad_models/test_cardreamer_contract.py`
