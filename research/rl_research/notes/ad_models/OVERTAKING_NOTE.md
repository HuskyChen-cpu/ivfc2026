# Autoware Highway Overtaking（TUM；MOBIL+/MOBIL/FSM 高速超车决策层：Autoware Universe 0.51/Core 1.8 ROS2 Jazzy C++ 节点，10Hz；速度差门控/目标跟踪/连续目标交接/30s 超时/持久路线走廊；174 仿真运行/42 配置/11 场景族 + 真实德国高速 12.5km 卡车超车 84→>100km/h；paper arXiv nonexclusive-distrib 1.0；GitHub TUM-AVS/TUM-Autoware-Highway-Overtaking Apache-2.0，1 commit，18 文件/184,197B 全部保留，无权重/数据；S7/S5 超车/换道决策层与规划器分工 watchlist）

更新：2026-12-18  
来源：arXiv **2612.26305v1**（提交 2026-12-16；cs.RO；无 comments/journal ref；HTML **5 图/4 表**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；作者 Marvin Seegert、Lukas Lüdemann、Korbinian Moller、Johannes Betz；单位 Professorship of Autonomous Vehicle Systems, TUM School of Engineering and Design, Technical University of Munich, 85748 Garching, Germany；Munich Institute of Robotics and Machine Intelligence (MIRMI)；无项目页；论文代码链接 `https://github.com/TUM-AVS/TUM-Autoware-Highway-Overtaking`；GitHub **`TUM-AVS/TUM-Autoware-Highway-Overtaking`** main commit **`1f6472f511b4972060832314f6f4119ef8473636`**（2026-11-13T12:42:56Z \"Initial release\"；created 2026-11-13T12:33:55Z；pushed 2026-11-13T12:43:57Z；API size 52KB；0 stars/0 forks；**Apache-2.0** LICENSE 11,358B Copyright 2026 Technical University of Munich；1 commit；0 releases；tree **24 entries/18 blobs/184,197B raw**）。Curated snapshot 6 根文件 + `code/` **18 文件/184,197B**（5 hpp；5 cpp；2 xml；1 yaml；1 md；1 txt；LICENSE；.gitignore；.clang-format）；全部 18 blob 保留；无权重/数据/checkpoint/图片/PDF。

结论先行：多车道高速超车要求 AV 决定何时离原车道、速度优势缩小时是否继续、何时回原车道，同时保持路线。MOBIL 只看单次换道、不考虑持续超车过程；FSM 固定阶段序列。**Highway Overtaking Module** 是 Autoware Universe 0.51 / Core 1.8（ROS 2 Jazzy）C++ 决策节点（10Hz），只决定“何时换道”，**不规划/不执行换道**：订阅 lanelet 地图、路线、里程计、预测对象、operation mode、reroute availability（`behavior_path_planner` 的 `is_reroute_available`）与可选 shift number；调用 `manual_lane_change_handler/set_preferred_lane` 服务，将前方路线段的 preferred lane 平移一车道（同 UUID/goal），由原生 `lane_change_left/right` 模块做路径规划与安全/cancel/abort 检查；节点检测 ego 到请求车道走廊且 planner 释放后完成。状态机 IDLE→REQUEST_PENDING→EXECUTING→IDLE，拒绝/超时/take-over/高速出口→COOLDOWN/RECOVERING/ABORTING（请求 AUTO），仅在 `is_reroute_available` 为真时发请求；持久走廊/目标身份超越局部 300m 搜索范围，跟踪走廊 500m 初始种子沿路线延长；请求超时 25s、abort cooldown 3s、重试 1s、服务响应 2s。三策略：`mobil`（经典 MOBIL，靠右/不右侧超车不对称规则、7 连续 approval cycles、safe_braking 3）、`fsm`（headway 状态机 approach 150m/10s、overtake/follower 4s/0.8s、dwell 0.2/5s）、`hybrid` = **MOBIL+ 默认**（MOBIL + speed-deficit gate `minimum_diff_to_speed_limit` 2.77 m/s≈10km/h；跟踪被超目标，需超过目标且尾部间距 d_pass 20m 或 30s passing timeout 才回右；右侧慢车在 d_search 80m 内则保持左道继续超；连续目标交接；hold 5s）。公共门控：motorway lanelet 或限速≥27.7m/s、同向邻道、距下一交通灯/人行横道/路口≥200m、目标车道剩余路线≥1000m（每左移一车道×1.2）；IDM a1.5/b2/T1/s0 3/δ4，max_vel 33.33m/s。仿真：Autoware Universe 0.51.0 planning simulation 四车道单向高速 120km/h，**非反应**预设速度他车（约 300m 内），180s 运行，10Hz；**174 runs/42 configurations/11 场景族**；指标 completion t_C（需回原车道且有保险杠间距持续 2s）、time outside original lane t_A、mean positive speed deficit Δv、executed lane changes N_LC。结果（论文 HTML v1，**未实测**）：Pulse-120（目标短暂加速 5/8/12/16/20s）FSM 15/15 49.6/39.6/1.68/2.00、MOBIL 15/15 62.0/33.7/4.27/3.87、**MOBIL+ 15/15 48.8/36.9/1.82/2.00**（持续超车 15/15 vs MOBIL 14/15 回原道再发起第二次超车；临时加速时比 MOBIL 少 21% 完成时间；8–20s matched pulses 全更早、5s mixed）；Recovery FSM 0/3、MOBIL 3/3 9.3/12.0、MOBIL+ 3/3 38.6/41.2（等待 30s timeout）；Stall-120 FSM 0/9、MOBIL 9/9 11.7/14.3、MOBIL+ 6/9 39.1/83.8（timeout 延迟导致 3/9 请求在 ~94m 间隙不可执行；planner probes 80/90km/h 需≥100m、120km/h 需≥120m）；Slow-pass FSM 2/2 59.1、MOBIL 2/2 51.5、MOBIL+ 2/2 51.9；Target-speed FSM 5/5 50.8、MOBIL 5/5 43.6、MOBIL+ 4/5 45.0（speed-deficit gate 延迟/无法完成 110km/h 目标）；Follower 全 5/5 FSM 42.6/MOBIL 42.7/MOBIL+ 50.4；Successive 全 5/5 FSM 41.6/MOBIL 44.2/MOBIL+ 47.3（目标交接在 5 配置全发生但无效率收益）；Lane-leader FSM 3/5 58.5、MOBIL 5/5 86.3、MOBIL+ 5/5 94.4（3 配置用第三车道）；No-target 全在原道无请求；共 7 个未执行请求，无 footprint overlap/驶离车道；真实车部署（TUM 研究车，改造 Autoware Universe 0.51.0，MOBIL+）：德国公共高速四车道，路线 12.5km（10.8km 自主，最高 105km/h，干燥晴天自由流），安全员监督但报告片段无干预；跟随卡车 84km/h，在目标中心距 51m 请求左换道（t=0），planner 0.2s 批准、15s 完成（横向约 6s、峰值横向加速<0.7m/s²），加速至 105km/h，t=35s 超过目标；t=41.6s 目标在 rear axle 后 20m 时请求返回，0.5s 后批准，约 56s 完成；摘要：84→>100km/h 完全自主卡车超车无安全员干预。局限：结果限于配置策略、非反应他车及共享 planner；pulses 短于测试的 30s passing timeout；timeout 敏感性与 speed-deficit gate 单独效应、route-distance 边界、连续目标交接优势均未评估；仅选定配置 3 次重复；无总体成功率/安全保证；speed-deficit gate 引入延迟/导致 Target-speed 110 失败；MOBIL+ 等待 timeout 可能错失可执行返回（Stall-120 6/9）；目标过滤仅用当前位姿（无预测路径）；`hasHighwayLikeTag()` 在不同地图约定未全部验证；不支持 rviz 手工换道面板并发使用；handler 可能先返回 success 而 mission planner 尚未接受（Route UUID mismatch），超时后回退；返回可能被 Autoware 轨迹可行/安全检查持续阻塞；无权重/数据/checkpoint；本地无 ROS2/Autoware/colcon/gtest/C++ 构建栈，包构建与 12 gtest 未运行；仅决策层，无路径规划/控制/感知，无相机/LiDAR/radar，无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD。**S7/S5 高速超车/换道决策层与规划器分工 watchlist**，不是策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Overtaking at Highway Speed: A Maneuver-Aware Decision Layer for Autoware** |
| arXiv/状态 | **2612.26305v1**（2026-12-16；cs.RO；无 comments/journal ref；HTML 5 图/4 表；PDF 未下载；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Marvin Seegert、Lukas Lüdemann、Korbinian Moller、Johannes Betz；TUM School of Engineering and Design, Professorship of Autonomous Vehicle Systems；MIRMI |
| 代码/许可 | GitHub `TUM-AVS/TUM-Autoware-Highway-Overtaking` main commit `1f6472f511b4972060832314f6f4119ef8473636`（2026-11-13；1 commit；0 releases；API 52KB；0 stars/0 forks；**Apache-2.0** LICENSE 11,358B；tree 24 entries/18 blobs/184,197B raw）；snapshot 6 根文件+`code/` 18 文件/184,197B（5 hpp/5 cpp/2 xml/1 yaml/1 md/1 txt/LICENSE/.gitignore/.clang-format）；无权重/数据/checkpoint/图片/PDF |
| 方法/评测 | Autoware Universe 0.51/Core 1.8 ROS2 Jazzy 决策节点；`manual_lane_change_handler` service 平移 preferred lane，原生 `behavior_path_planner` 执行；MOBIL/FSM/hybrid MOBIL+；10Hz；174 仿真 runs/42 配置/11 场景族（非反应他车，四车道 120km/h，180s）；真实德国高速 12.5km 卡车超车 |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **代码/参数**：`package.xml`/`CMakeLists.txt`（autoware_cmake、ament_cmake_auto、rclcpp_components；ament_cmake_gtest 注册 `test_maneuver_recovery`）；`config/highway_lane_change.param.yaml` update_rate 10.0、require_autonomous_mode true、service_response_timeout 2.0、request_retry_interval 1.0、rejected_request_cooldown 2.0、highway_exit_reset_cycles 10、max_vel 33.33；highway_lane_change decision_logic hybrid、minimum_speed_limit_for_highway 27.7、regulatory element 200、search 300/300、overtaken corridor 500/150、minimum_distance_to_trailing_vehicle 20、maximum_distance_to_leading_vehicle 80、target lane length 1000、overtaking_risk_factor 1.2、stopped_object_velocity_threshold 1.0、lane_change_timeout 25、passing_timeout 30、abort_cooldown_duration 3；IDM a1.5/b2/T1/s0 3/δ4、desired ego33.33/fast22.2/slow2.0；MOBIL safe_braking3、acc_threshold .08、acc_bias .14、politeness .5、min_approval_cycles 7；FSM approach 150/10、overtake/follower 4/0.8、state hold .2、return hold 5、min relative speed .5；hybrid minimum_diff_to_speed_limit 2.77。`include/tum_highway_overtaking/data_structs.hpp` DecisionLogic {MOBIL,FSM,HYBRID}、Direction {NONE,LEFT,RIGHT}；`decider.cpp` MOBIL/FSM/hybrid（overtaken_object、passing_timeout、speed gate）；`highway_lane_change_node.cpp` 订阅/服务/状态机；`test/test_maneuver_recovery.cpp` 12 gtest cases（5 decider+7 node）。
- **结果**：见上（Table I/II/III/IV 与正文/真实车部署全部数值已核）；核心数字：Pulse-120 MOBIL+ 15/15 48.8 vs MOBIL 62.0（21% 更短）；MOBIL+ Recovery 3/3 38.6 vs MOBIL 9.3；Stall-120 MOBIL+ 6/9 vs MOBIL 9/9；Target-speed MOBIL+ 4/5 vs MOBIL 5/5；真实高速卡车超车 84→>100km/h 无干预、51m 请求左换道、0.2s 批准、15s 完成、35s 超越、41.6s 请求返回、~56s 完成。
- **局限**：见上（非反应他车/共享 planner/配置策略；timeout/gate/route boundary/handover 未单独评估；3 次重复有限；无安全保证；speed gate 延迟/失败；Stall-120 timeout 失返回；当前位姿过滤；地图标签未全验证；无并发 rviz；handler success 先于 mission planner；返回可被 planner 安全阻塞；无权重/数据；ROS2/Autoware 栈未运行）。

---

## 3. 代码/许可/边界

1. **许可**：仓库 Apache-2.0（LICENSE 11,358B Copyright 2026 Technical University of Munich；package.xml Apache-2.0）；paper arXiv nonexclusive-distrib 1.0；Autoware Universe/Core/lanelet2/tier4/Autoware 消息外部许可；无第三方 vendored 代码；无权重/数据商用声明。
2. **CPU-only 审计（2026-12-18）**：1 YAML safe_load、2 XML parse 通过；静态检查 CMake/package/README/config/source/test/license 通过；静态识别 12 个 gtest 用例；本地无 ROS2/Autoware/colcon/gtest/C++ 构建，包构建与 12 tests 未运行；无 GPU/CUDA/CARLA；无 Python 文件；无 `__pycache__`/`.pyc`；`test_overtaking_contract.py` 通过且 `cpu_check_output.txt` 与 stdout 一致。
3. **边界**：仅决策节点，不规划/控制换道，依赖原生 Autoware planner 安全/可行性检查；输入仅 map/route/odom/predicted objects/operation mode/reroute；无 camera/LiDAR/radar；仿真他车非反应；单一真实车记录；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：高速超车/换道决策层与规划器分工 watchlist，不是部署候选/教师。**
- 可借鉴：决策与原生 planner 责任分工（只平移 preferred lane、planner 做安全/路径）、MOBIL+/MOBIL/FSM 对比、speed-deficit gate、被超目标跟踪/连续目标 handover、passing timeout、持久路线走廊与 COOLDOWN/RECOVERING/ABORTING 恢复、174 runs/42 configs 场景族设计、真实车部署与失败模式清单。
- 不可直接用于 S7/S5：需 Autoware Universe 0.51/Core 1.8 + ROS2 Jazzy + lanelet2 + external map/route/objects/planner；本地无构建/测试；仿真仅非反应他车 + 单次真实高速记录；无 camera/LiDAR/radar、非 CARLA0.9.16/B2D0.0.4/fixed-rig6V+5 radar/S5 work-zone/LEAD；仅决策节点非完整策略/教师；**不改 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_overtaking_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- 快照 6 根文件 + `code/` 18 文件/184,197B；全部 18 blob 保留；无 `__pycache__`/`.pyc`/权重/图片/PDF/data；`cpu_check_output.txt` 与测试 stdout 完全一致。
- 事实文件：`repos/ad_models/overtaking/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.26305v1（2026-12-16，cs.RO，无 comments/journal ref，HTML 5 图/4 表，paper arXiv nonexclusive-distrib 1.0，4 作者 TUM/MIRMI）；GitHub TUM-AVS/TUM-Autoware-Highway-Overtaking commit 1f6472f...（Apache-2.0，1 commit，0 releases，18 blobs/184,197B raw，snapshot 18 文件全部保留）；1 YAML/2 XML 与静态源码/配置检查通过。
- 方法（决策-only、preferred-lane 服务、MOBIL+/FSM/MOBIL、状态机/恢复）、Tables I–IV 数值、真实车高速卡车超车、局限与保守 watchlist 边界；未实测。

### 没证明

- ROS2/Autoware 包构建与 12 gtest、174 仿真运行/42 配置复现、Autoware 0.51/Core1.8/planning simulation/lanelet2 地图、真实车 12.5km 部署、Tables I–IV/图1–5 复现、CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移、安全保证/总体成功率；**未实测**。
