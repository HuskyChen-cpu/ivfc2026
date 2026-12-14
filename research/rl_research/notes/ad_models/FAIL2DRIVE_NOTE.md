# Fail2Drive：200 条配对长尾路线，IROS 2026，plugin 可直接接 B2D

更新：2026-12-14  
来源：arXiv **2604.08535**、`autonomousvision/fail2drive` main/plugin、HF `SimonGer/fail2drive`、200 条本地 route XML、B2D 0.0.4 val XML。只读/CPU；未下载 12.78 GB simulator、未跑 CARLA/GPU。  
**范围说明**：第 42/43 轮已做过 Fail2Drive 文献/README/Toolbox 检查；本文件不重复那部分，只补 **200 条 route 全量解析、与 B2D 的 schema 对比、plugin 接入、license、已发表 F2D 结果**。  
结论先行：Fail2Drive 不是模型，而是一个 **CARLA 0.9.15 / Leaderboard2 的闭环泛化 benchmark**：**200 条 route = 100 对 Base/Generalization**，17 个长尾场景族，全部在 **Town13**。它的 **plugin 分支明确支持已有 Bench2Drive/leaderboard 工程**，因此可以作为 S7 fixed-rig 6V 的 held-out 长尾评测，也可作为 S5 施工/障碍场景的补充测试集；但 simulator 是 12.78 GB 的定制 CARLA，HF 资产没有 license card，且 B2D-only agent 需要处理 `get_metric_info()`。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| Benchmark | **Fail2Drive: Benchmarking Closed-Loop Driving Generalization** |
| 论文 | arXiv **2604.08535**（2026-04-09） |
| 会议 | **IROS 2026** |
| 代码 | `autonomousvision/fail2drive`（main，**MIT**） |
| Plugin | `plugin` 分支，面向已有 Bench2Drive/leaderboard 工程 |
| Simulator | HF `SimonGer/fail2drive`（**12,783,415,657 B / 11.91 GiB**） |
| HF license | **无 card/license 声明**（`cardData` 缺失，tags 无 license） |
| 场景资产 | 30 个新资产（动物、视觉噪声、对抗障碍物等） |
| 评测规模 | 200 routes / 100 pairs / 17 scenario families |

---

## 2. 路线结构（本地 200 XML 全量解析）

| 项 | 数值 |
|---|---:|
| route XML 文件 | **200** |
| Base / Generalization | **100 / 100** |
| 每文件 route 数 | 1 |
| 每条 route 的 waypoint | **2 个 keypoint** |
| 有 `<weathers>` | **200/200** |
| town | **Town13 ×200** |
| route id | Base 0–99；Generalization 1000–1099 |
| 配对几何一致 | **100/100**（town+waypoints 完全相同） |
| 唯一 waypoint 集合 | 99 |

关键点：

- 每个 XML 只有 **一个 route**，B2D 0.0.4 val 是 **一个 XML 220 条 route**；
- Fail2Drive 只存 **2 个稀疏 keypoint**；B2D val 的 waypoint 数是 **17–68（中位约 52）**，且 211/220 带 `road_id`；
- 两者都是 Leaderboard2 route XML；标准 `route_parser` 只读 keypoint，后续由 RouteScenario/GlobalRoutePlanner 展开（**展开未实测**）；
- 200 条全部 **Town13**：不是跨 town 的泛化，而是 Town13 内的 appearance/layout/behavior/robustness shift。

---

## 3. 17 个场景族与配对 shift

每个 split 100 条，族计数：

| 场景族 | 每 split | 场景族 | 每 split |
|---|---:|---|---:|
| Animals | 10 | BadParking | 10 |
| CustomObstacles | 10 | ConstructionPedestrian | 5 |
| ConstructionPermutations | 5 | FullyBlocked | 5 |
| HardBrake | 5 | ImageOnObject | 5 |
| ObscuredStop | 5 | OppositeConstruction | 5 |
| PassableObstacles | 5 | PedestrianCrowd | 5 |
| PedestrianOtherBlocker | 5 | PedestriansOnRoad | 5 |
| RightConstruction | 5 | RightOfWay | 5 |
| Wall | 5 | | |

配对示例（Base → Generalization）：

- `ConstructionObstacle` → `ConstructionObstaclePedestrian`（加入行人）；
- `DynamicObjectCrossing` 的 `walker.pedestrian.*` → `walker.animal.*`；
- `ConstructionObstacle` → `ConstructionObstacleRightLane` / `OppositeLane`；
- `FullyBlocked` → `RoadBlocked`（HGV 横在路中）；
- `ObscuredStopSign` 加 `static.prop.snow` 遮挡。

**S5 相关**：按族名统计，ConstructionPedestrian 5 + ConstructionPermutations 5 + OppositeConstruction 5 + RightConstruction 5 = **20 对/split（40 条）**；再加上 FullyBlocked 5 + Wall 5 + PassableObstacles 5 + CustomObstacles 10，合计 **45 对/split（90 条）** 属于施工/障碍/封路类。比 B2D 220 的随机覆盖更集中，适合做 S5 回归。

### 3.1 31 条 Base 路由 `<scenarios/>` 为空（Round 169 实际 parser 补检）

实际 `carla_garage` `RouteParser` 全量解析 200 条 F2D XML 后，scenario 数分布：

| scenario 数 | 路由数 | 说明 |
|---:|---:|---|
| 0 | **31** | 全部是 Base；`<scenarios/>` 空 |
| 1 | 159 | Base 63 + Gen 96 |
| 2 | 10 | Base 6 + Gen 4 |
| **合计** | **200** | scenario entries 179 |

- 31 条 Base 空 scenarios 的族：FullyBlocked 5、OppositeConstruction 5、PassableObstacles 5、PedestriansOnRoad 5、RightConstruction 5、Wall 5、PedestrianCrowd 1；
- 每条空 Base 都有 Gen 对照（id+1000），Gen 至少 1 个 scenario（如 `FullyBlocked` Base 空 → Gen `RoadBlocked`）；
- 10 条双 scenario：Base_Animals 6 条（`VehicleTurningRoutePedestrian`/`PedestrianCrossing` + `PriorityAtJunction`）和 Gen_PedestrianCrowd 4 条；
- 含义：**31/100 的 Base→Gen 不是“同类型 scenario 属性 shift”，而是“无 scenario → 添加 hazard”**；解释 F2D Base/Gen gap 时要区分两类配对；
- 这 31 条 Base 的 `<scenarios/>` 是空元素，parser 返回 0 个 scenario_configs；不是解析失败。

---

## 4. 与 B2D 0.0.4 val 的 schema 对比

| 项 | Fail2Drive | B2D 0.0.4 val |
|---|---:|---:|
| route 数 | 200（每 XML 1 条） | 220（单 XML） |
| waypoint/route | **2 keypoint** | 17–68 |
| `road_id` | 0/200 | 211/220 |
| `<weathers>` | 200/200 | 216/220 |
| scenario type 数 | **31** | **42** |
| 交集 | **13** | |
| F2D-only | **18** | |
| B2D-only | — | 29 |

F2D-only 类型包括 `ConstructionObstaclePedestrian`、`ConstructionObstacleRightLane`、`ConstructionObstacleOppositeLane`、`PermutedConstructionObstacle(+TwoWays)`、`CustomObstacle(+TwoWays)`、`RoadBlocked`、`ObscuredStopSign`、`BadParkingObstacle(+TwoWays)`、`HardBrakeNoLights`、`ImageOnObject`、`PedestriansOnRoad`、`PedestrianCrowd` 等。

**结论**：route XML 结构仍是 Leaderboard2 家族，但 **scenario 类型和资产是 Fail2Drive 私有扩展**；未打补丁的 B2D scenario_runner 没有这些类，`_build_scenarios` 会捕获异常并**跳过未知类型**——路线可能能跑，但场景失效。必须用 Fail2Drive 的 `SCENARIO_RUNNER_ROOT`/assets 或 plugin。

---

## 5. 环境

`environment.yml` + `team_code/requirements.txt`：

- Python **3.10.15**；
- `carla==0.9.15`；
- `torch==2.5.0`、`torchvision==0.20.0`；
- conda env 名 `fail2drive`；
- bundled TF++ baseline：**1× RGB 1024×512 FOV110 + LiDAR z=2.5**，20 FPS，裁剪 1024×384。

**不是 fixed-rig 6V**：benchmark 本身对传感器是 agent-defined；baseline 是 1V+LiDAR。我们的 fixed-rig 6V agent 可以保留自己的传感器，只要 evaluator/agent wrapper 能对接。

---

## 6. Plugin 接入路径（代码级）

`plugin` 分支 README 明确写：

1. 已有 **Bench2Drive 或原版 leaderboard + scenario_runner** 的工程，不需要额外包；
2. 下载 Fail2Drive 定制 CARLA simulator（`fail2drive_simulator.tar.gz`，12.78 GiB）；
3. 覆盖环境变量：
   ```bash
   export F2D_DIR=/path/to/fail2drive
   export CARLA_ROOT=$F2D_DIR/f2d_carla
   export LEADERBOARD_ROOT=$F2D_DIR/fail2drive_leaderboard
   export SCENARIO_RUNNER_ROOT=$F2D_DIR/fail2drive_scenario_runner
   export PYTHONPATH=$CARLA_ROOT/PythonAPI/carla:$LEADERBOARD_ROOT:$SCENARIO_RUNNER_ROOT:$PYTHONPATH
   ```
4. 用 `leaderboard_evaluator.py --routes ... --agent ... --agent-config ...` 跑。

已知坑：

- B2D-only agent 可能没有 `get_metric_info()`；plugin README 建议注释相关调用（SimLingo 例子是 792–798 行）；
- plugin README 示例写 `Generalization_PedestriansOnRoad_185.xml`，但发布的 split 实际是 **`_1085.xml`**（Generalization id = Base + 1000）；照抄会 file not found；
- plugin 分支目录名是 `fail2drive_leaderboard` / `fail2drive_scenario_runner`，不是 main 的 `leaderboard` / `scenario_runner`；
- 替换 `LEADERBOARD_ROOT`/`SCENARIO_RUNNER_ROOT` 后，B2D 的 metric/route 协议不再生效，得到的是 Fail2Drive 的 Base/Generalization 指标；
- simulator 必须用 F2D 版本，普通 CARLA 0.9.15 缺少自定义资产。

**未实测**：没有下载 simulator，也没有把 S7 agent 接进去跑。

---

## 7. 指标

`f2d_result_parser.py`：

- 读 `score_composed`（DS）、`score_route`（RC）；
- Success = 除 `min_speed_infractions`、`outside_route_lanes` 外没有任何 infraction；
- 分别汇总 Base / Generalization，再算 harmonic mean；
- 报告 Gen 相对 Base 的百分比变化；
- 可选 `--b2d-score` 把 B2D 分数作为第二列，但 **F2D 分数不是 B2D 220 DS**。

论文报告：评测模型平均 **SR 下降 22.8%**；这是论文结果，不是本地实测。

BridgeDrive README（2026-06-12 更新，3 seeds 平均，非本地实测）已给出 F2D 结果：

| 方法 | In-Dist DS | In-Dist SR | In-Dist HM | Gen DS | Gen SR | Gen HM |
|---|---:|---:|---:|---:|---:|---:|
| HiP-AD | 74.1 | 70.7 | 72.4 | **67.1** | **56.7** | **61.5** |
| SimLingo | 82.6 | 79.3 | 80.9 | **71.7** | **55.0** | **62.2** |
| TFv6 | 90.2 | 93.3 | 91.7 | **79.5** | **70.7** | **74.8** |
| BridgeDrive | 91.6 | 95.0 | 93.3 | **81.9** | **75.0** | **78.3** |

对 S7 的含义：

- HiP-AD 和 SimLingo 是 S7 候选，F2D Gen SR 只有 **56.7 / 55.0**，比 B2D 220 的 SR 低很多，说明长尾泛化仍是硬缺口；
- TFv6 的 Gen SR 70.7、BridgeDrive 75.0，明显更强，但两者都不是 fixed-rig 6V；
- 这些数字来自 BridgeDrive 的复现表，**不是本地 F2D 实测**，不能直接当 S7 结论。

---

## 8. License 边界

- 代码 repo：**MIT**（root LICENSE，版权 2026 Simon Gerstenecker / Katrin Renz / Andreas Geiger）；
- HF simulator：**没有 license card**（`cardData` 缺失，tags 只有 `region:us`）；
- scenario hub：**未声明 license**；
- README 说 “open-source all code, data, and tools”，但资产/模拟器的再分发授权没有单独文本；
- 结论：代码可按 MIT 用；**simulator/assets 再分发/进提交镜像前需作者书面确认**；内部评测先按保守处理。

---

## 9. 对 S5/S7 的判断

**S5：值得作为施工/长尾补充测试集。**

- 施工相关 20 对/split（40 条），施工+障碍+封路 45 对/split（90 条）；
- 有 `ConstructionObstaclePedestrian`、`RightLane`、`OppositeLane`、`Permuted`、`RoadBlocked` 等比 B2D 更集中的变体；
- 但不是 S5 教师：没有施工语义/特权接口，只是评测环境和 scenario 定义。

**S7：可作为 held-out 泛化评测，不是训练集。**

- plugin 支持已有 B2D 工程，fixed-rig 6V 不需要改传感器定义；
- 200 条全部 Town13，不能替代 B2D 220 的跨 town 覆盖；
- 需要 12.78 GB simulator + F2D leaderboard/scenario_runner；
- B2D-only agent 要处理 `get_metric_info`；
- 指标是 Base/Gen 配对，不是 B2D DS，不能和 AlignDrive/SparseDriveV2 的 220 分数直接横比。

---

## 10. CPU-only 校验

```text
OK: Fail2Drive benchmark/route contract (CPU only).
  IROS 2026; 200 routes = 100 Base + 100 Generalization; all Town13
  17 families; 31 scenario types; 13 shared with B2D val, 18 F2D-only
  100/100 pairs share town+waypoints; each route has 2 keypoints
  custom CARLA 0.9.15 simulator 12.78 GB; HF card has no license
  plugin supports existing Bench2Drive/leaderboard; not run locally
```

事实文件：`repos/ad_models/fail2drive/FACTS.json`、`route_index.json`。  
测试：`experiments/ad_models/test_fail2drive_contract.py`。

---

## 11. 证明了什么 / 没证明什么

### 证明

- IROS 2026、arXiv 2604.08535、repo MIT、plugin 分支存在；
- 200 routes / 100 pairs / 17 families / 31 scenario types；
- 100/100 配对 town+waypoints 完全一致；全部 Town13；每条 2 keypoint；
- 与 B2D 0.0.4 val：13 个 scenario type 交集、18 个 F2D-only；
- simulator 12,783,415,657 B；HF 无 license card；
- 环境 Python 3.10.15 / torch 2.5.0 / carla 0.9.15；baseline 1V FOV110+LiDAR；
- plugin README 明确支持已有 Bench2Drive 工程，并给出 `get_metric_info` 坑。

### 没证明

- 本地 CARLA/F2D simulator 可启动；
- S7 fixed-rig 6V agent 能直接通过 F2D evaluator；
- route keypoint 展开、scenario 触发、自定义资产在 0.9.15 上无冲突；
- 任何 F2D DS/SR 本地结果；
- simulator/assets 的再分发 license；
- 与 B2D 220 分数的可比性。

---

## 12. 参考

- <https://arxiv.org/abs/2604.08535>
- <https://github.com/autonomousvision/fail2drive>
- <https://github.com/autonomousvision/fail2drive/tree/plugin>
- <https://huggingface.co/datasets/SimonGer/fail2drive>
- <https://github.com/SimonGer/fail2drive_scenario_hub>
- `repos/ad_models/fail2drive/{FACTS.json,route_index.json,README.md,LICENSE,README_plugin.md}`
- `repos/ad_models/fail2drive/fail2drive_split/`（200 XML）
- `experiments/ad_models/test_fail2drive_contract.py`
