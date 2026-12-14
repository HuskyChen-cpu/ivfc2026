# CARLA RL / 评测环境笔记

更新：2026-12-11  
范围：Roach、CIRL、CARLA-Gym/gym-carla、Leaderboard、ScenarioRunner、PDM-Lite。  
结论先行：**这些环境大多不能直接用于 IVFC fixed-rig 0.9.16 闭环**；最有价值的是 ScenarioRunner v0.9.16（S5 场景语义）和 PDM-Lite/CaRL（教师/对照）。

---

## 1. Roach

- 论文：<https://arxiv.org/abs/2108.08265>（ICCV 2021）
- 代码：<https://github.com/zhejz/carla-roach>，commit `00d6f552`，**CC-BY-NC 4.0**
- CARLA：0.9.10.1（作者明确说 0.9.11 更易崩）
- 结构：
  - `agents/rl_birdview`：特权 BEV PPO coach（`config/agent/ppo/obs_configs/birdview.yaml`）；
  - `agents/cilrs`：CILRS + DAgger，单目相机 IL student；
  - `carla_gym`：自定义 gym wrapper；
  - 权重：W&B（`iccv21-roach/trained-models`）。
- 观测/动作：BEV + speed/route → 连续 steer/throttle/brake；IL student 用前视 RGB。
- 数据：NoCrash / Leaderboard 1.0；旧版 CARLA。
- 适配：
  - 不能直接接 0.9.16/fixed-rig；API/资源/地图都旧。
  - 可借鉴“特权 RL coach → DAgger 蒸馏”的范式；CaRL 已在 LB2 上复现并改进（longest6v2 Roach DS 22 vs CaRL 73）。
  - **不作为 S5 专家**。

## 2. CIRL

- 论文：<https://arxiv.org/abs/1807.03776>（ECCV 2018）
- 官方代码：无现代仓库；有 TensorFlow 复现（如 `HubFire/Muti-branch-DDPG-CARLA`）。
- CARLA：0.8.x；单前视 RGB；连续控制；imitation + RL 联合。
- 适配：仅历史参考；不建议投入。

## 3. CARLA-Gym / gym-carla

- 代码：<https://github.com/cjy1992/gym-carla>，MIT，commit `c01ae77d`
- CARLA：**0.9.6**，Python 3.6；旧 gym API。
- 观测：`obs['camera']` 前视 RGB、`obs['lidar']` BEV 点云、`obs['birdeye']` 语义 BEV、`obs['state']`（横向误差/航向误差/速度/前车标志）。
- 动作：连续（steer/throttle/brake）或按需改离散。
- Reward：速度 - 碰撞/越界/超速/大转向/大横向加速度；termination：碰撞/出界/到达/超时。
- 适配：
  - 版本太旧，不能直接接 0.9.16；`carla` API 与 Python 版本差异大。
  - 可借鉴 observation/reward/termination 的组织方式；不要把它当 fixed-rig 环境。
- **不作为新方法**。

## 4. CARLA Leaderboard

- 代码：<https://github.com/carla-simulator/leaderboard>，MIT，master commit `aec81319`（还有 ue58-dev 等分支）
- 作用：路线、场景、agent 协议、指标（DS/RC/IS/comfort 等）、评测循环。
- 0.9.16：仓库有对应分支/tag 体系；使用前确认 `CARLA_ROOT`、`leaderboard`、`scenario_runner` 三者版本一致。
- 与 IVFC：
  - fixed-rig-v1 是自定义传感器契约；Leaderboard 的 sensor suite/agent wrapper 不能直接套。
  - 可复用：路线格式、场景执行、指标定义、`CarlaDataProvider` 场景记忆。
- 注意：Leaderboard 2.0 的 SENSORS/MAP track 与 IVFC 的“固定 rig + 1ch BEV”不同；不要混用协议。

## 5. ScenarioRunner

- 代码：<https://github.com/carla-simulator/scenario_runner>，MIT，master commit `94ff3b8a`
- **v0.9.16 tag**：<https://github.com/carla-simulator/scenario_runner/releases/tag/v0.9.16>（2025-09-29）
- 作用：场景定义/执行；`ConstructionObstacle`、`RouteObstacle`、`ParkedObstacle` 等。
- **重要区别（第 5 轮核实）**：
  - 官方 v0.9.16 的 `ConstructionObstacle` 在 `construction_crash_vehicle.py`，但**不写** `CarlaDataProvider.active_scenarios`，也没有 `get_current_scenario_memory()`；
  - LEAD 的修改版 `3rd_party/leaderboard/expert/scenario_runner` 才有 `ActiveScenario` / `active_scenarios` / `get_current_scenario_memory()`；
  - carla_garage/PDM-Lite 的修改版 append 的是 tuple，与 LEAD 的 `ActiveScenario` 格式不同，不能混用。
- 对 IVFC 的价值：
  - S5 施工区的**场景语义**来源，但必须用与 expert 匹配的修改版；
  - LEAD 路线：LEAD modified scenario_runner + `ConstructionObstacle`；
  - PDM-Lite 路线：carla_garage `scenario_runner_autopilot`；
  - 实际 S5 runtime 场景类型是 `S5BatchTemporaryLaneShift`，不是 `ConstructionObstacle`；需要运行时 bridge。详见 `S5_SCENARIO_HARNESS.md` / `S5_RUNTIME_ROUTE_BRIDGE.md`。
- 适配：
  - 需要把 S5 manifest 的 `work_start_s`/`work_end_s`/lateral 参数映射到 ScenarioRunner 场景参数；
  - 或者手动注入场景记忆（见 `EXPERT_ROUTES.md` 方案 B）。
- **本轮最值得投入的基础设施**。

## 6. PDM-Lite

- 代码：
  - <https://github.com/OpenDriveLab/DriveLM/tree/DriveLM-CARLA/pdm_lite>（Apache-2.0）
  - <https://github.com/autonomousvision/carla_garage>（MIT；`team_code/autopilot.py` 等）
- 论文/报告：DriveLM（<https://arxiv.org/abs/2312.14150>）附带 PDM-Lite 技术报告。
- CARLA：0.9.15 / 0.9.16（carla_garage LB2；LEAD 用 0.9.16 采集）。
- 能力：规则特权专家，IDM + 运动学自行车 + 场景处理；覆盖 LB2 38 场景；longest6v2 DS 73 / RC 100。
- 观测/动作：特权 BEV/场景状态；连续控制；传感器主要用于记录。
- 已用过；**只做 baseline/对照**：
  - 用 PDM-Lite 验证 S5 harness 是否正确（注入场景语义后是否能绕行）；
  - 不要把它作为“新 S5 方法”。
- 代码检查（`carla_garage/team_code/autopilot.py`）：PDM-Lite 直接解包 `(scenario_type, scenario_data)`；`InvadingTurn` 取 `first_cone/last_cone/offset`（固定右移，仅 obstacle=left），`ConstructionObstacle` 取 `first_actor/last_actor/direction`，调用 `shift_route_around_actors()`，处理后弹出队首。因此它需要 carla_garage 的 **tuple**，不是 LEAD 的 `ActiveScenario` 对象。
- 注意：PDM-Lite 的施工区逻辑同样依赖 ScenarioRunner 场景元数据；手动摆锥桶不会触发。

## 7. 版本/兼容性矩阵

| 环境 | CARLA | Python | 依赖特点 | 能否直接接 0.9.16 | 建议 |
|---|---|---|---|---|---|
| Roach | 0.9.10.1 | 3.7 | 旧 gym/wandb | 否 | 只借鉴范式 |
| CIRL | 0.8.x | 2/3 | TensorFlow | 否 | 历史 |
| gym-carla | 0.9.6 | 3.6 | 旧 gym | 否 | 只借鉴 reward/obs |
| Leaderboard | 0.9.16 分支 | 3.7/3.8 | 赛事协议 | 部分 | 路线/指标/场景 |
| ScenarioRunner | v0.9.16 | 3.7/3.8 | 场景 | 是（同版本） | **S5 场景语义** |
| PDM-Lite | 0.9.15/0.9.16 | 3.8/3.10 | LB2 | 部分 | 教师 baseline |
| CaRL | 0.9.15 | 3.10 | LB2/custom leaderboard | 需移植 | S5 第二教师 |

## 8. 最小工作建议

1. **先不要移植 Roach/CIRL/gym-carla**；收益低、风险高。
2. **先做 ScenarioRunner v0.9.16 + S5 ConstructionObstacle**；这是 LEAD/PDM-Lite/CaRL 能否绕行的共同前提。
3. **用 PDM-Lite 做 harness sanity check**；如果它不绕，先修场景语义，不要换模型。
4. **再上 LEAD expert**；通过后再批量采 S5。
5. CaRL 0.9.16 移植放第二优先级；先确认 0.9.15 能跑通。

## 9. 传感器契约补充

- Leaderboard 2.0 只规定 **0–8 RGB / 0–2 LiDAR / 0–4 radar / 0–1 GNSS/IMU/speed** 的预算，没有统一 rig；每个 agent 自己声明传感器。
- fixed-rig-v1 是自定义契约：6 相机 1600×900、1 LiDAR 70m、**5 radar**（超出 LB2 的 0–4 预算）、GNSS/IMU/speed。
- 因此“能在 Bench2Drive 跑”不等于“能直接接 fixed-rig”；ORION/MindDrive、TFv6、SimLingo 的适配必须按各自 `sensors()` 逐项对齐。
- 详见 `SENSOR_CONTRACTS.md`。

## 10. 参考链接

- Roach：<https://github.com/zhejz/carla-roach> · <https://arxiv.org/abs/2108.08265>
- CIRL：<https://arxiv.org/abs/1807.03776>
- gym-carla：<https://github.com/cjy1992/gym-carla>
- Leaderboard：<https://github.com/carla-simulator/leaderboard>
- ScenarioRunner：<https://github.com/carla-simulator/scenario_runner> · v0.9.16 release
- PDM-Lite：<https://github.com/OpenDriveLab/DriveLM/tree/DriveLM-CARLA/pdm_lite>
- carla_garage：<https://github.com/autonomousvision/carla_garage>
