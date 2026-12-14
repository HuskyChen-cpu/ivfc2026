# B2D 0.0.4 + Fail2Drive parser 兼容性：220/220 与 200/200 可读；F2D 31 条 Base 空 scenarios

更新：2026-12-15  
来源：真实 `carla_garage` `RouteParser` + CARLA stub；B2D 0.0.4 val XML、F2D 200 split XML。CPU-only；未跑 CARLA/GPU。  
结论先行：同一个 `RouteParser.parse_routes_file()` 能读 **B2D 0.0.4 val 220/220**（10,258 keypoints、220 scenario configs、12 towns）和 **F2D 200/200**（每条 2 keypoints；scenario entries 179）。但 F2D 有 **31 条 Base 路由 `<scenarios/>` 为空**，其 Gen 对照（id+1000）才添加 hazard（如 FullyBlocked→RoadBlocked）；因此 **31/100 的 Base→Gen 不是同类型属性 shift，而是“无 scenario → 添加 hazard”**。F2D custom scenario type 仍只是字符串，运行时仍需 F2D scenario classes/assets。

---

## 1. 测试方式

- 脚本：`experiments/ad_models/test_b2d_f2d_parser.py`
- 真实：
  - `carla_garage/leaderboard_autopilot/leaderboard/utils/route_parser.py`
  - `scenario_runner_autopilot/srunner/scenarioconfigs/*`
- Stub：`carla.Location/Rotation/Transform/WeatherParameters`、`RoadOption`；
- 输入：
  - `bench2drive_004/bench2drive_0.0.4_val.xml`
  - `fail2drive/fail2drive_split/*.xml`（200）
- 无 CARLA/GPU。

---

## 2. B2D 0.0.4 val

| 项 | 数值 |
|---|---:|
| routes | **220** |
| keypoints/route | 17–68 |
| total keypoints | **10,258** |
| scenario configs | **220** |
| towns | Town12 130, Town13 41, Town15 10, Town11 10, Town04/03/05 6 each, Town06/07 3 each, Town01/Town10HD 2 each, Town02 1 |

- B2D 0.0.4 val 全部可被 carla_garage RouteParser 读取；
- 每条 route 至少 17 keypoints，scenario config 数合计 220（不等于每 route 1 个，只是总数恰好 220）。

---

## 3. Fail2Drive

| 项 | 数值 |
|---|---:|
| routes | **200**（1 route/file） |
| keypoints/route | **2** |
| total keypoints | 400 |
| scenario count distribution | **0:31, 1:159, 2:10** |
| total scenario entries | **179** |
| split | Base 100, Gen 100 |
| scenario types | 31 |
| weathers | 200/200 非空 |

### 31 条 Base 空 scenarios

| 族 | 空 Base 数 |
|---|---:|
| FullyBlocked | 5 |
| OppositeConstruction | 5 |
| PassableObstacles | 5 |
| PedestriansOnRoad | 5 |
| RightConstruction | 5 |
| Wall | 5 |
| PedestrianCrowd | 1 |
| **合计** | **31** |

- 这些 Base XML 是 `<scenarios/>` 空元素；parser 返回 0 个 scenario_configs（不是解析失败）；
- 对应 Gen（id+1000）至少 1 个 scenario，例如 `Base_FullyBlocked_0030` 空 → `Generalization_FullyBlocked_1030` `RoadBlocked`；
- 10 条双 scenario：
  - Base_Animals 6 条（`VehicleTurningRoutePedestrian`/`PedestrianCrossing` + `PriorityAtJunction`）；
  - Gen_PedestrianCrowd 4 条（`VehicleOpensDoorTwoWays`/`ParkingExit`/`ConstructionObstacle(+TwoWays)` + `PedestrianCrowd`）。

### 解读影响

- F2D 的 Base/Gen gap 有两类：
  1. **同类型/同族 scenario 属性 shift**（如 ConstructionObstacle → ConstructionObstaclePedestrian）；
  2. **Base 无 scenario → Gen 添加 hazard**（31 条，如 FullyBlocked → RoadBlocked）；
- 不能把 31 条 Base 的高分都当“同场景泛化失败”，它们本来没有 hazard；
- F2D 的 scenario type 只是 route parser 的字符串；运行时仍需 `fail2drive_scenario_runner`/assets 提供对应类。

---

## 4. 对 S7/S5 的判断

**S7：**

- B2D 0.0.4 和 F2D 的 route config 都能被 carla_garage parser 读取；
- 但 F2D 仍需 F2D simulator/scenario_runner；
- 31 条 Base 空 scenario 意味着 F2D Base 分数不能直接当作“有 hazard 的 in-distribution”；
- 仍需要真实 CARLA 运行时验证 route 起点/场景触发/assets。

**S5：**

- 31 条空 Base 中包含 FullyBlocked/Wall/RightConstruction 等施工/障碍族；
- 这些族的 Base 是“无障碍路线”，Gen 才加障碍；S5 回归应优先看 Gen，不要把 Base 当施工场景；
- 对 S5 训练/教师无直接影响。

---

## 5. CPU-only 校验

```text
OK: B2D 0.0.4 + Fail2Drive parser compatibility (CPU only).
  B2D val: 220 routes; keypoints (17, 68) total 10258
  B2D scenarios total 220 towns {...}
  F2D: 200 routes; keypoints all 2; scenario counts {1: 159, 2: 10, 0: 31}
  F2D 31 Base empty scenarios; Gen counterparts add scenario
  F2D split {'Base': 100, 'Generalization': 100} types 31 weathers >=1 True
  stub CARLA only; no GPU/CARLA
```

测试：`experiments/ad_models/test_b2d_f2d_parser.py`。  
快照：`repos/ad_models/bench2drive_004/bench2drive_0.0.4_val.xml`、`repos/ad_models/fail2drive/fail2drive_split/`。

---

## 6. 限制

- Stub CARLA 只验证 route config 解析，不执行 RouteScenario/GlobalRoutePlanner；
- 未验证 F2D custom scenario classes/assets 在 CARLA 0.9.15 上运行；
- 未跑 CARLA/GPU；
- 未修改 B2D/F2D 代码。

---

## 7. 参考

- `carla_garage/leaderboard_autopilot/leaderboard/utils/route_parser.py`
- `repos/ad_models/bench2drive_004/bench2drive_0.0.4_val.xml`
- `repos/ad_models/fail2drive/fail2drive_split/`
- `experiments/ad_models/test_b2d_f2d_parser.py`
- `FAIL2DRIVE_NOTE.md`
