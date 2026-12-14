# S5 教师/专家路线深挖

更新：2026-12-11  
目标：找 S5（施工区）**真正不同**的成功专家，替代 PCLA TFv4/NEAT、PDM-Lite、BasicAgent/pure_pursuit/teleop 这些已走过或不再算新方法的路线。  
边界：本文只做代码/论文分析；未跑 CARLA。所有“会绕行/不会绕行”的判断都需下一轮实测确认。

---

## 0. 已知事实与根因假设

### 0.1 PCLA 的事实

来自 `Open_Docker/tools/review_videos/pcla_s5_pilot/README.md`：

- PCLA 环境、agent 加载、原生传感器、控制输出都正常。
- TFv4-LAV：626 行 expert，无碰撞，arc_end=34.7m（路线 268.1m），施工区从 67.7m 开始 → **没到施工区就停了**；模型 target speed 输出到 0。
- NEAT aim2dsem：约 30m 停住。
- **关闭施工 props 后 TFv4-LAV 仍在 ~34.7m 停住** → 不只是锥桶检测；是策略/传感器/车辆 rig 的分布外问题。
- 结论：PCLA 是可用的“新专家家族”，但 base checkpoint 不能过 S5。

### 0.2 本轮新增假设（待验证）

PDM-Lite / LEAD 的施工区绕行不是纯几何避障，而是**场景管理器驱动**：

- LEAD `src/lead/expert/driving/path_planning.py` 的 `_solve_obstacle_scenarios()` 读取 `self.current_active_scenario_type`，只有当类型是 `ConstructionObstacle` / `ConstructionObstacleTwoWays` / `ParkedObstacle` 等时才调用 `shift_route_around_actors()`。
- 它依赖 `CarlaDataProvider.active_scenarios`、`CarlaDataProvider.get_current_scenario_memory()`、`clean_current_active_scenario()`。
- PCLA 的 S5 pilot 是“按 manifest 手动 spawn 锥桶”，没有 ScenarioRunner 的 active scenario 记录；因此即使专家/策略有绕行能力，也可能不会触发。
- 这解释了为什么“关掉 props 也停”：模型/策略本身已经在分布外，场景语义也没有提供“这里该绕行”的信号。

**验证优先级高于继续换 checkpoint。** 先用最小场景语义注入验证 LEAD expert 是否能过 S5。

---

## 1. LEAD privileged expert（S5 第一优先）

### 1.1 基本信息

- 仓库：<https://github.com/kesai-labs/lead>（由 `autonomousvision/lead` 迁移而来），MIT，`main` commit `ec2e2533`（2026-12-02）。
- 论文：<https://arxiv.org/abs/2512.20563>（CVPR 2026）。
- CARLA：0.9.16（数据采集必需；评估也支持 0.9.15）。
- 代码位置（main）：
  - `src/lead/expert/expert_agent.py`
  - `src/lead/expert/driving/path_planning.py`
  - `src/lead/expert/driving/speed_planning.py`
  - `src/lead/expert/world_state/*`
  - `src/lead/config/expert/*`
- 传感器 rig（`sensor_rig_config.py`）：
  - 2× LiDAR（前后各一，z=2.5，yaw -90/-270）
  - 6× RGB 384×384 FOV60°（front-left/front/front-right/rear-right/rear/rear-left）
  - 4× radar（front-left/front/front-right/rear，90°×0.1°）
  - 另有 depth/semantic/instance 记录（数据采集用）

### 1.2 控制循环（`expert_agent.py`）

`run_step()` 六阶段：

1. `_plan_basic_path()`：推进特权路线 planner；
2. `tick(input_data)`：收集传感器/检测（记录用）；
3. `_collect_detections()`：收集 actor/静态物；
4. `_plan_target_speed_limit()`；
5. `_solve_obstacle_scenarios(target_speed_limit)`：**施工区/停靠车/借道绕行**；
6. `_plan_target_speed(...)` + `get_control(...)`：输出 `carla.VehicleControl`；
7. `_write_data(...)`：写 123D 数据（控制、route、传感器、meta）。

关键：**控制主体依赖特权 route/actor/scenario**，相机/LiDAR/radar 主要用于记录；但部分弱势参与者/可见性逻辑（如 `walkers_inside_bev`、相机可见性投影）会读 BEV/相机字段。用 fixed-rig 替代记录传感器时，需确认这些字段仍由特权 actor 状态填充，或至少不会因缺失导致异常。这是它适合做 IVFC 教师的核心原因，但不是“完全不需要传感器”。

### 1.3 施工区逻辑（`path_planning.py`）

`_solve_obstacle_scenarios()` 的关键分支（源码阅读）：

- 若 `len(CarlaDataProvider.active_scenarios) != 0`：
  - `InvadingTurn`：读 memory `first_cone`/`last_cone`/`offset`/`obstacles`，调用 `shift_route_for_invading_turn()`；该函数**固定右移**（`abs(offset)`），只适用于 obstacle=left（ego 右移）；
  - `ConstructionObstacle` / `ParkedObstacle` / `Accident` / `VehicleOpensDoor` 等：根据 `horizontal_distance` 和 `changed_route` 标志，调用 `shift_route_around_actors(...)`；`direction` 是障碍侧（right→ego 左移）；
  - 参数：`add_before_construction_obstacle`、`add_after_construction_obstacle`、`transition_smoothness_factor_construction_obstacle`、`lane_transition_factor`；
  - two-way 场景还会检查对向车道是否 clear（`is_two_ways_overtaking_path_clear`）。
- **S5 props 类型坑**：S5 是 `static.prop.trafficcone01` + `static.prop.streetbarrier`；LEAD `distance_to_construction_site` 只统计 `constructioncone` + `trafficwarning`，因此 `ConstructionObstacle` bridge 可能只 route shift、不触发 25–50m 减速/one-way adversarial 逻辑；`constants.CONSTRUCTION_MESHES` 也不含 S5 类型，BEV 语义可能缺 cone/barrier 标签（3D bbox 标签仍由 `expert_py123d.py` 映射）。详见 `S5_PROP_TYPE_COMPAT.md`。
- 若没有 active scenario：不会进入这些分支。

### 1.4 S5 最小验证方案（不训练）

**目标**：回答“LEAD expert 在 S5 是否会在施工区前绕行，而不是停车？”

建议在隔离目录/独立 CARLA 实例做，先与主训练协调 GPU/CARLA 空闲窗口。不要动 PID 590025。

步骤：

> **先注意**：现有 S5 `runtime_route.xml` 的场景类型是 `S5BatchTemporaryLaneShift`，不是 `ConstructionObstacle`；直接跑不会触发 LEAD/PDM-Lite。必须先做运行时 bridge（见 `S5_RUNTIME_ROUTE_BRIDGE.md`），或把场景转成官方 `ConstructionObstacle`。

1. **必须用 LEAD 修改版 `3rd_party/leaderboard/expert/scenario_runner`**，不要用官方 v0.9.16：
   - 官方 `ConstructionObstacle` 不写 `CarlaDataProvider.active_scenarios`；
   - LEAD 修改版在 `_initialize_actors()` 里 append `ActiveScenario(..., extra_meta={first_actor,last_actor,direction,changed_route,from_index,to_index,path_clear})`；
   - `get_current_scenario_memory()` 返回 `active_scenarios[0].meta`。
2. 构造 route XML：
   - `<scenario name="ConstructionObstacle_1" type="ConstructionObstacle">`；
   - `distance = work_start_s - trigger_s`（官方默认 100m，S5 按几何调）；
   - `direction` 按封闭侧（right/left）；
   - trigger 放在 work zone 前。
3. 让 LEAD expert 以 fixed-rig 作为记录 rig（或先用它原生 6V/2L/4R 跑通，再换 fixed-rig）。
4. 记录：control、future ego trajectory（20Hz 积分）、route、`current_active_scenario_type`、`get_current_scenario_memory()`、是否变道/绕行、是否碰撞。
5. 判定：
   - 通过：`active_scenarios` 非空，`shift_route_around_actors()` 被调用，在 work zone 前完成绕行，arc 覆盖 > work_end；
   - 失败：在 work zone 前停车/无变道 → 记录 blocker（场景语义、`first_actor` 距离、`direction`、route 参数）。
6. 若 LEAD modified `ConstructionObstacle` 通过，再做 S5 真实几何（manifest 的 `physical_guidance_geometry`）的语义注入。
7. 手动 props fallback：必须构造 LEAD `ActiveScenario` 并 append；不能复用 carla_garage tuple。详见 `S5_SCENARIO_HARNESS.md`。

### 1.5 与 fixed-rig 的差异

| 项 | LEAD expert | IVFC fixed-rig-v1 | 影响 |
|---|---|---|---|
| 相机 | 6× 384² FOV60° | 6× 1600×900 FOV≈64.5° | 记录/可见性逻辑用；学生训练需重映射 |
| LiDAR | 2×（前后） | 1× 70m | 记录/学生需补；教师控制主体不依赖 |
| Radar | 4× | 5× | 记录/学生需选 4 路 |
| 频率 | 20Hz | 20Hz | 一致 |
| 场景 | ScenarioRunner LB2 | IVFC 自定义 S5 | 需注入场景语义 |
| 控制 | steer/throttle/brake | 同 | 可直接记录/转 traj |

### 1.6 适配结论

- **教师采集：强烈推荐**（MIT、0.9.16、显式 ConstructionObstacle、控制主体不依赖 raw sensor；但需确认 BEV/可见性字段）。
- **学生部署：不直接**；TFv6 学生需要 6V+2L+4R，改造量大。
- **最小风险验证**：先跑 1 条 S5，确认绕行；不要先投入训练。

---

## 2. CaRL v1.1（S5 第二优先）

### 2.1 基本信息

- 仓库：<https://github.com/autonomousvision/CaRL>，Civil-M（MIT + 民用条款），`main` commit `2677d147`。
- 论文：<https://arxiv.org/abs/2504.17838>（CoRL 2025）。
- CARLA：0.9.15 + Leaderboard 2.0；`CARLA/README.md` 说明训练用 custom leaderboard（RL 优化），评测用 original leaderboard。
- 权重：`CARLA/results/`，CaRL Python 2 seeds + C++ 1 seed；Roach 5 seeds。
- 性能（longest6v2，CaRL README）：

| 方法 | 类型 | DS | RC | Ped | Veh | MS | Time |
|---|---|---:|---:|---:|---:|---:|---:|
| PDM-Lite | Rule | 73 | 100 | 0.00 | 0.18 | 7.67 | 18 |
| PlanT | IL | 62 | 96 | 0.07 | 0.43 | 3.18 | 18 |
| Think2Drive | RL | 7 | 39 | 0.97 | 2.55 | 18.05 | 6 |
| Roach | RL | 22 | 77 | 0.45 | 2.42 | 7.12 | 7 |
| CaRL v1.0 | RL | 64 | 82 | 0.01 | 0.36 | 1.71 | 8 |
| **CaRL v1.1** | RL | **73** | 83 | **0.01** | **0.17** | **1.67** | 8 |

### 2.2 代码级事实（`CARLA/team_code/eval_agent.py`）

- `get_entry_point()` → `EvalAgent`；`self.track = Track.MAP`。
- `sensors()` **返回空列表**：`return []`。
- 观测：`bev_semantics`（15ch 192×192，来自 `birds_eye_view` 的 `ObsManager`/`ObsManager2`，用 CARLA world/map 渲染）+ `measurements`（8 维）+ `value_measurements`（3/4 维）。
- 动作空间：`Box(-1, 1, shape=(2,))`；`action[0]=steer`，`action[1]=accel`；`accel>0` throttle，`accel<0` brake。
- 频率：训练 10Hz，评测 20Hz；`action_repeat=1`。
- 依赖：`leaderboard`、`srunner`、`CarlaDataProvider`、`birds_eye_view`、`nav_planner`、`reward.roach_reward`/`simple_reward`。
- 训练：PPO 10M timesteps；config `total_timesteps=10000000`；模型是 CNN + LSTM + Beta 分布；world-model decoder 仅辅助 loss。
- 0.9.15 → 0.9.16：核心 `carla` API（VehicleControl、get_velocity、get_speed_limit、get_wheel_steer_angle）稳定；主要风险在 leaderboard/scenario_runner 版本、`CarlaDataProvider` 字段、custom CARLA build。需静态 diff + 一条路线 smoke。

### 2.3 为什么它是“真正不同”的路线

- 不是 IL/规则专家，而是 **PPO RL planner**；奖励简单、可扩展；在 LB2 上和 PDM-Lite 同 DS（73），但 RC 低（83 vs 100）、MS 更低（1.67 vs 7.67）。
- 无 sensor 依赖 → 教师采集时不需要重映射相机/LiDAR；fixed-rig 只做记录。
- 但它**不能直接部署**到 fixed-rig：推理需要渲染 15ch 特权 BEV（world/map），不是传感器输入。

### 2.4 S5 验证方案

1. 先按 README 在 CARLA 0.9.15 + original leaderboard 跑 `results/CaRL_PY_00`（或 v1.1）1 条 debug route，确认环境和权重可加载。
2. 把 S5 路线/施工区转成 LB2 route + `ConstructionObstacle` 场景；确认 CaRL 是否绕行。
3. 若 0.9.15 通过，再评估 0.9.16 移植；不要直接上 0.9.16 调参。
4. 记录：DS/RC/是否碰撞/是否停车/动作曲线；与 LEAD expert 对比。

### 2.5 适配结论

- **教师：推荐**（第二选择；无 sensor、权重开源、RL 路线不同）。
- **部署：不可**；只输出特权 BEV 下的 2D 动作。
- **风险**：0.9.15、custom leaderboard、施工区仍依赖场景语义；若 S5 场景没有 `ConstructionObstacle` 元数据，可能同样不会绕行。

---

## 3. PDM-Lite（baseline，不作为新方法）

- 代码：<https://github.com/OpenDriveLab/DriveLM/tree/DriveLM-CARLA/pdm_lite>（Apache-2.0）；`autonomousvision/carla_garage`（MIT）。
- 能力：规则特权专家，覆盖 LB2 38 场景；longest6v2 DS 73 / RC 100。
- 已用过；**只作为 harness 正确性对照**：
  - 如果 PDM-Lite 在“注入 ConstructionObstacle 语义”后能绕行，说明 S5 harness 对了；
  - 如果 PDM-Lite 仍停，说明场景/路线/车辆 rig 还有问题，不要继续换模型。
- 施工区逻辑同样依赖 `CarlaDataProvider` 场景记忆；手动摆 props 不会触发。

---

## 4. 三条路线的对比与选择

| 维度 | LEAD expert | CaRL v1.1 | PDM-Lite |
|---|---|---|---|
| 类型 | 规则/特权专家 | RL planner | 规则/特权专家 |
| License | MIT | Civil-M（MIT+民用） | Apache-2.0 / MIT |
| CARLA | 0.9.16（采集）/0.9.15（评估） | 0.9.15 | 0.9.15 / 0.9.16 |
| 输入 | 特权状态 + 场景类型；传感器记录 | 15ch 192² 特权 BEV + 8 measurements | 特权状态 + 场景类型 |
| 动作 | 20Hz 连续 control | 10/20Hz 2D continuous | 连续 control |
| 权重 | 代码即专家（无需训练） | 有（2+1 seeds） | 代码即专家 |
| 施工区 | 显式 ConstructionObstacle 分支 | 依赖场景/奖励，需验证 | 显式场景分支 |
| 优势 | 0.9.16、MIT、控制主体不依赖 raw sensor | RL、权重、无 sensor | 成熟、全场景 |
| 风险 | 场景语义、0.9.16 依赖 | 0.9.15 移植、场景语义 | 已用过、非新方法 |
| 结论 | **S5 首选教师** | **S5 第二教师** | baseline/对照 |

**建议顺序：**
1. 先用 PDM-Lite 在“注入场景语义”的 S5 harness 上做 sanity check（如果它都不绕，先修 harness）。
2. 再用 LEAD expert 采集 S5；MIT、0.9.16，最贴合项目。
3. 若 LEAD 在 0.9.16/场景上阻塞，转 CaRL v1.1（0.9.15）做第二路线。
4. 不要把 PCLA checkpoint 继续当 S5 主路线；它已证明分布外。

---

## 5. 场景语义注入的最小实现建议（下一轮）

> 只写设计，不在本轮执行；需要 CARLA/GPU 时先协调。

方案 A（首选）：官方 ScenarioRunner `ConstructionObstacle`
- 用 `scenario_runner` v0.9.16 的 `ConstructionObstacle`/`RouteObstacle` 场景，按 S5 manifest 的 work_start/work_end/lateral 参数生成；
- 让 expert/agent 通过 leaderboard 正常注册；
- 优点：场景语义、障碍 actor、评测都正规；缺点：需要把 S5 几何映射到 ScenarioRunner 参数。

方案 B：手动注入 `CarlaDataProvider` 场景记忆
- 在 fixed-rig harness 里手动 spawn 锥桶后，设置：
  - `CarlaDataProvider.active_scenarios = [scenario]`（或等价字段）；
  - `CarlaDataProvider.get_current_scenario_memory()` 返回包含 `changed_route`、障碍 actor/id、work_start/end 的 dict；
  - `current_active_scenario_type = 'ConstructionObstacle'`。
- 需要读 LEAD/PDM-Lite 的 `_solve_obstacle_scenarios` 具体字段，避免只设类型不设 memory。
- 优点：不改 S5 几何；缺点：容易漏字段，必须用 PDM-Lite 做 sanity check。

方案 C：直接给 expert 一个“绕行目标路线”
- 若场景注入太难，可先把 S5 的 route 在 work zone 段替换为人工绕行折线，让 expert 跟踪；这会把“决策”变成“跟踪”，不再是真正的专家采集，需明确标注。
- 仅作为数据采集 fallback，不作为方法结论。

---

## 6. 参考链接

- LEAD：<https://github.com/kesai-labs/lead> · <https://arxiv.org/abs/2512.20563>
- LEAD expert 代码：<https://github.com/kesai-labs/lead/tree/main/src/lead/expert>
- CaRL：<https://github.com/autonomousvision/CaRL> · <https://arxiv.org/abs/2504.17838>
- CaRL CARLA README：<https://github.com/autonomousvision/CaRL/tree/main/CARLA>
- PDM-Lite：<https://github.com/OpenDriveLab/DriveLM/tree/DriveLM-CARLA/pdm_lite>
- ScenarioRunner v0.9.16：<https://github.com/carla-simulator/scenario_runner/releases/tag/v0.9.16>
- PCLA S5 记录：`Open_Docker/tools/review_videos/pcla_s5_pilot/README.md`
