# Longest6 parser integration：36/36 split 可被实际 carla_garage parser 读取，combined XML 失败

更新：2026-12-15  
来源：`carla_garage/leaderboard_autopilot/leaderboard/utils/route_parser.py` + `longest6_split/*.xml`；CPU-only，stub `carla`。  
结论先行：用**实际** `RouteParser.parse_routes_file()`（只替换 CARLA 类为最小 stub）跑了全部 36 个 split XML：**36/36 解析成功**，合计 **1466 keypoints / 429 scenarios**；每个文件的 keypoints/scenarios 数与 XML 一致，weather 列表非空。对 combined `longest6.xml` 调用同一 parser 得到 **`AttributeError: 'NoneType' object has no attribute 'iter'`**，因为旧格式没有 `<waypoints>`/`<scenarios>`。这从代码层确认 Round 161 的 schema 结论：**必须用 split 文件，不能用 combined XML**。

---

## 1. 测试方式

- 脚本：`experiments/ad_models/test_longest6_parser.py`
- 载入真实：
  - `carla_garage/leaderboard_autopilot/leaderboard/utils/route_parser.py`
  - `carla_garage/scenario_runner_autopilot/srunner/scenarioconfigs/{route_scenario_configuration,scenario_configuration}.py`
- Stub：
  - `carla.Location/Rotation/Transform/WeatherParameters`（仅保存字段，不连接 CARLA）
  - `agents.navigation.local_planner.RoadOption`（enum 常量）
- 对每个 `longest6_split/longest6_XX.xml` 调用 `RouteParser.parse_routes_file(f)`；
- 对 `longest6.xml` 同样调用，捕获异常；
- 无 CARLA、无 GPU、无模型推理。

---

## 2. 结果

| 项 | 数值 |
|---|---:|
| split files | **36** |
| parsed | **36/36** |
| total keypoints | **1466** |
| total scenarios | **429** |
| per-file keypoints match | 36/36 |
| per-file scenarios match | 36/36 |
| weather list non-empty | 36/36 |
| combined `longest6.xml` | **失败** |

Combined 失败信息：

```text
AttributeError: 'NoneType' object has no attribute 'iter'
```

原因：

```python
for position in route.find('waypoints').iter('position'):
...
for scenario in route.find('scenarios').iter('scenario'):
```

`longest6.xml` 是旧格式（直接 `<waypoint>`、单数 `<weather>`、无 `<scenarios>`），`route.find('waypoints')` / `route.find('scenarios')` 都是 `None`。

---

## 3. 对 S7/S5 的判断

**S7：**

- Longest6 v2 评测的 route 输入应使用 `longest6_split/*.xml`；
- 实际 `RouteParser` 能解析 36/36，共 1466 keypoints/429 scenarios；
- 若误用 `leaderboard/data/longest6.xml`，parser 会直接抛 `AttributeError`，不是“0 scenarios”静默；
- 仍然需要真实 CARLA 0.9.15 运行时验证 route 起点/场景触发/天气；
- 未证明 S7 fixed-rig 6V 在 Longest6 上的表现。

**S5：**

- Longest6 的 6 种 observed scenario 里没有施工区类型；
- 该检查只验证 route parser，不改变 S5 判断。

---

## 4. 限制

- Stub CARLA 只验证解析逻辑，不是 CARLA 运行时；
- WeatherParameters stub 只保留字段，不验证真实天气数值范围；
- `RouteParser` 只解析 route config，不执行 `RouteScenario`/GlobalRoutePlanner；
- 未跑 CARLA/GPU；
- 没有修改 carla_garage 代码。

---

## 5. 输出

```text
OK: Longest6 v2 parser integration (CPU only).
  split files parsed: 36/36; keypoints=1466; scenarios=429
  combined longest6.xml failed as expected: AttributeError: 'NoneType' object has no attribute 'iter'
  stub CARLA only; no GPU/CARLA
```

测试：`experiments/ad_models/test_longest6_parser.py`。  
相关：`LONGEST6_NOTE.md`、`repos/ad_models/longest6/`。

---

## 6. 参考

- `carla_garage/leaderboard_autopilot/leaderboard/utils/route_parser.py`
- `carla_garage/scenario_runner_autopilot/srunner/scenarioconfigs/route_scenario_configuration.py`
- `repos/ad_models/longest6/{longest6.xml,longest6_split/}`
- `experiments/ad_models/test_longest6_parser.py`
