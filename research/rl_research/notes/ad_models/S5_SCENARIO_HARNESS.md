# S5 场景语义 / ScenarioRunner 代码级检查

更新：2026-12-11  
范围：官方 `carla-simulator/scenario_runner` v0.9.16、LEAD `3rd_party/leaderboard/expert/scenario_runner`、carla_garage `scenario_runner_autopilot`。只读源码；未跑 CARLA。  
结论先行：**官方 ScenarioRunner 的 `ConstructionObstacle` 不会写入 `CarlaDataProvider.active_scenarios`；LEAD/PDM-Lite 的施工区绕行依赖修改版 ScenarioRunner 的 `ActiveScenario` 对象。** 手动摆锥桶或只用官方 ScenarioRunner，都会让专家“看不见”施工区场景。

---

## 1. 官方 ScenarioRunner v0.9.16 的事实

- 仓库：`carla-simulator/scenario_runner`，tag `v0.9.16`，commit `94ff3b8a`，MIT。
- `ConstructionObstacle` 类在：
  - `srunner/scenarios/construction_crash_vehicle.py`，line 48
  - `ConstructionObstacleTwoWays` 在 line 270
- 关键参数（`ConstructionObstacle.__init__`）：
  - `distance`：默认 **100 m**（从触发点到施工区）
  - `speed`：默认 **60**（场景速度参数）
  - `direction`：`right` / `left`，默认 `right`
  - `_trigger_distance = 30`、`_end_distance = 50`、`timeout=60`
- 行为：
  - `_spawn_side_prop()` 在触发点侧车道放 `static.prop.warningconstruction`
  - `_create_construction_setup()` 在 `reference_waypoint.next(distance)` 处放锥桶/警告牌
  - 通过 `CarlaDataProvider.request_new_actor(...)` 生成 actor
- **官方版本不会 append `CarlaDataProvider.active_scenarios`**（grep 无结果）；`CarlaDataProvider` 也没有 `get_current_scenario_memory()` / `ActiveScenario`。
- `RouteScenario` 会从 route XML 的 `<scenario type="ConstructionObstacle">` 构建该类；但它只负责触发/行为树，不负责给 expert 暴露“场景记忆”。

**推论：** 只用官方 v0.9.16 + 手动摆 props，LEAD/PDM-Lite 的 `_solve_obstacle_scenarios()` 看不到 active scenario，不会触发绕行。  
**XML schema**：`<scenario type="ConstructionObstacle">` 的合法字段（`trigger_point`、`distance value`、`speed value`、`direction value`）见 `S5_ROUTE_XML_SCHEMA.md`。

> **实际 S5 runtime_route 的重要修正（2026-12-11，第 20 轮更新）**：现有 S5 运行产物（S5-0003/0004/0006/0007/0017/0020/0023）的 `runtime_route.xml` 场景类型是 **`S5BatchTemporaryLaneShift`**，不是 `ConstructionObstacle`；场景自己 spawn 锥桶/护栏 `other_actor`，并带 `work_start_s_m`/`temporary_shift_direction` 等参数。LEAD expert 和 PDM-Lite 都原生支持 `InvadingTurn` 的 `shift_route_for_invading_turn()`，但该函数**固定右移**（`abs(offset)`），只适用于 obstacle=left（ego 右移）；obstacle=right（S5-0007/0023）需用 `ConstructionObstacle`。因此**直接用 S5 runtime XML 不会触发场景分支**；首选按 obstacle side 注册 `InvadingTurn`/`ConstructionObstacle`。详见 `S5_RUNTIME_ROUTE_BRIDGE.md` 4d/4e。

---

## 2. LEAD 修改版 ScenarioRunner 的事实

LEAD 自带一份修改版：
`3rd_party/leaderboard/expert/scenario_runner/`（另有 standard/fail2drive/bench2drive 变体）。

### 2.1 `ActiveScenario` 类

`carla_data_provider.py` 中：

```python
class ActiveScenario:
    def __init__(self, name, first_actor=None, last_actor=None, metadata=None,
                 changed_route=False, from_index=1e9, to_index=1e9,
                 path_clear=False, scenario_id=None, trigger_location=None,
                 meta=None, extra_meta=None):
        self.name = name
        self.first_actor = first_actor
        self.last_actor = last_actor
        self.metadata = metadata
        ...
        self.meta = self._initialize_meta_for_scenario_type(name, scenario_id)
        if extra_meta:
            self.meta.update(extra_meta)
```

- `CarlaDataProvider.active_scenarios: list[ActiveScenario]`
- `current_active_scenario_type()` → `active_scenarios[0].name`
- `get_current_scenario_memory()` → `active_scenarios[0].meta`
- `clean_current_active_scenario()` → 弹出队首，保存到 `previous_active_scenario`

### 2.2 `ConstructionObstacle` 的注册

LEAD 修改版 `construction_crash_vehicle.py` 在 `_initialize_actors()` 末尾：

```python
traffic_warning = self.other_actors[1]
last_cone = self.other_actors[-2]
side_lane_wp = ...
scenario_name = 'ConstructionObstacle' if ... else 'ConstructionObstacleTwoWays'
CarlaDataProvider.active_scenarios.append(
    ActiveScenario(
        type(self).__name__,
        first_actor=traffic_warning,
        last_actor=last_cone,
        metadata=self._direction,
        scenario_id=id(self),
        trigger_location=config.trigger_points[0].location,
        extra_meta={
            "obstacles": self.other_actors,
            "first_actor": traffic_warning,
            "last_actor": last_cone,
            "direction": self._direction,
            "changed_route": False,
            "from_index": 1e9,
            "to_index": 1e9,
            "path_clear": False,
        },
    ),
)
```

- `ActiveScenario._initialize_meta_for_scenario_type()` 对 `ConstructionObstacle` 预置：
  - `id`, `source_lane`, `target_lane`, `adversarial_actors`, `changed_route`, `from_index`, `dangerous_adversarial_actor_ids`, `safe_adversarial_actors_ids`, `ignored_adversarial_actors_ids`, `obstacles`
  - 再被 `extra_meta` 覆盖/补充：`first_actor`, `last_actor`, `direction`, `changed_route`, `from_index`, `to_index`, `path_clear`
- `ConstructionObstacleTwoWays` 也会 append，并在 `_create_behavior()` 里使用 `ChangeOppositeBehavior` 处理借道。
- LEAD 修改版给 `_initialize_actors` 增加了 `add_scenario_type=True` 参数；`ConstructionObstacleTwoWays` 调用 `super()._initialize_actors(config, add_scenario_type=False)` 避免重复注册，再注册自己的 `ConstructionObstacleTwoWays`。官方 v0.9.16 没有这个参数，直接混用会不兼容。

### 2.2b `InvadingTurn` 的注册（源码已确认）

LEAD 修改版 `invading_turn.py` 的 `_initialize_actors()` 末尾实际代码：

```python
first_cone = self.other_actors[-1]
last_cone = self.other_actors[0]
from srunner.scenariomanager.carla_data_provider import ActiveScenario
CarlaDataProvider.active_scenarios.append(
    ActiveScenario(
        type(self).__name__,
        first_actor=first_cone,
        last_actor=last_cone,
        metadata=self._true_offset,
        scenario_id=id(self),
        trigger_location=config.trigger_points[0].location,
        extra_meta={
            "obstacles": self.other_actors,
            "first_cone": first_cone,
            "last_cone": last_cone,
            "offset": self._true_offset,
        },
    ),
)
```

- `ActiveScenario._initialize_meta_for_scenario_type("InvadingTurn")` 默认只给 `{"id", "obstacles"}`；**必须**通过 `extra_meta` 补 `first_cone` / `last_cone` / `offset`，否则 expert 读取时 KeyError。
- `first_actor` / `last_actor` 也设为同一对 cone，供 `get_actors_from_memory()` / scenario sorter 使用。
- LEAD 自己的 `first_cone = other_actors[-1]`、`last_cone = other_actors[0]` 是它 spawn 顺序决定的；**S5 bridge 不要照抄索引**，应按 route 的 upstream/downstream 选实际 cone（`plan_s5_bridge.py` 已按 arc length 选好）。
- `metadata=self._true_offset` 只是标量；expert 的 `InvadingTurn` 分支读的是 `memory["offset"]`，但两者保持一致最安全。

### 2.3 LEAD expert 如何消费

`src/lead/expert/driving/path_planning.py`：

```python
if len(CarlaDataProvider.active_scenarios) != 0:
    if self.current_active_scenario_type == "InvadingTurn":
        memory = CarlaDataProvider.get_current_scenario_memory()
        first_cone, last_cone, offset = [memory[k] for k in ["first_cone", "last_cone", "offset"]]
        if first_cone.get_location().distance(ego_location) < default_max_distance_to_process_scenario:
            self.privileged_route_planner.shift_route_for_invading_turn(first_cone, last_cone, offset)
            CarlaDataProvider.clean_current_active_scenario()
    elif self.current_active_scenario_type in ["Accident", "ConstructionObstacle", "ParkedObstacle"]:
        first_actor, last_actor, direction = [
            CarlaDataProvider.get_current_scenario_memory()[k]
            for k in ["first_actor", "last_actor", "direction"]
        ]
        horizontal_distance = geometry.get_horizontal_distance(self.ego_vehicle, first_actor)
        ...
        self.privileged_route_planner.shift_route_around_actors(...)
        ...
        CarlaDataProvider.get_current_scenario_memory().update({...})
```

- 只有 `active_scenarios` 非空、且类型匹配，才会进入绕行分支。
- `InvadingTurn` 分支：`shift_route_for_invading_turn()` **固定右移**（`abs(offset)`），只适用于 obstacle=left（ego 右移）；obstacle=right（S5-0007/0023）不能用，需 `ConstructionObstacle`。
- `ConstructionObstacle` 分支：`direction` 是障碍侧（right→ego 左移），`changed_route` 用于防重复。
- 绕行完成后 `clean_current_active_scenario()` 弹出，避免重复处理。

---

## 3. carla_garage / PDM-Lite 的差异

`autonomousvision/carla_garage` 的 `scenario_runner_autopilot` 也修改了 ScenarioRunner，但格式不同：

```python
# carla_garage invading_turn.py
first_cone = self.other_actors[-1]
last_cone = self.other_actors[0]
CarlaDataProvider.active_scenarios.append(
    ("InvadingTurn", [first_cone, last_cone, self._true_offset])
)

# carla_garage construction_crash_vehicle.py
CarlaDataProvider.active_scenarios.append(
    (scenario_name, [traffic_warning, last_cone, self._direction, False, 1e9, 1e9, False])
)
```

- 它是 **tuple 列表**，不是 `ActiveScenario` 对象；`CarlaDataProvider` 只有 `active_scenarios = []`，没有 `get_current_scenario_memory()`。
- PDM-Lite 的 `team_code/autopilot.py` 确实按 tuple 消费：
  - `for (_, scenario_data) in CarlaDataProvider.active_scenarios`；
  - `scenario_type, scenario_data = active_scenarios[0]`；
  - `InvadingTurn` 分支取 `first_cone, last_cone, offset`，调用 `shift_route_for_invading_turn()`，然后弹出队首；
  - `ConstructionObstacle` 分支取 `scenario_data[:3] = first_actor, last_actor, direction`，调用 `shift_route_around_actors()`，处理后 `active_scenarios = active_scenarios[1:]`。
- **`InvadingTurn` tuple 只适用于 obstacle=left（固定右移）**；obstacle=right 用 `ConstructionObstacle` tuple。
- PDM-Lite 使用 carla_garage 的 tuple 格式；LEAD 使用自己的 `ActiveScenario` 格式。
- **不要把两者混用**：
  - 用 LEAD expert + 官方/carla_garage scenario_runner → `get_current_scenario_memory()` 不存在或格式不对；
  - 用 PDM-Lite + LEAD scenario_runner → tuple/对象格式不匹配。
- 选择：
  - **LEAD expert → 用 LEAD 的 `3rd_party/leaderboard/expert/scenario_runner`**；
  - PDM-Lite → 用 carla_garage 的 `scenario_runner_autopilot`，或既有 cone sidecar。

---

## 4. S5 harness 最小配方（下一轮执行）

### 4.1 推荐路线：LEAD 修改版 + `ConstructionObstacle` route XML（obstacle=right / 通用）

1. 用 CARLA 0.9.16 + LEAD `3rd_party/leaderboard/expert/scenario_runner` + `leaderboard/expert`（或 LEAD 的入口）。
2. 构造 route XML，在 S5 work zone 前 ~30m 放 trigger：
   ```xml
   <scenario name="ConstructionObstacle_1" type="ConstructionObstacle">
     <trigger_point x="..." y="..." z="..." yaw="..."/>
     <distance value="30"/>   <!-- 施工区距 trigger 的实际距离；按 S5 几何调 -->
     <speed value="60"/>
     <direction value="right"/> <!-- 障碍在右 → ego 左移；按 S5 几何调 -->
   </scenario>
   ```
   - `distance` 是 `_reference_waypoint.next(distance)` 的米数；官方默认 100，S5 应按 `work_start_s - trigger_s` 设置。
   - `direction` 决定障碍侧；obstacle=right 时传 `right`（ego 左移），obstacle=left 时传 `left`（ego 右移）。
3. `ConstructionObstacle` 会自己 spawn 警告牌/锥桶，并 append `ActiveScenario`；不要手动重复 spawn 同一组 props。
4. 启动 LEAD expert，检查：
   - `current_active_scenario_type == "ConstructionObstacle"`；
   - `get_current_scenario_memory()` 含 `first_actor/last_actor/direction`；
   - 在 work zone 前 `shift_route_around_actors` 被调用；
   - `changed_route=True`，通过后 `clean_current_active_scenario()`。

### 4.1b `InvadingTurn` route XML（obstacle=left / ego 右移）

官方 v0.9.16 的 `RouteScenario.get_all_scenario_classes()` 会按 `type` 动态导入场景类，`RouteParser` 会把 `<offset value>` 存进 `other_parameters`；因此可以直接写：

```xml
<scenario name="InvadingTurn_1" type="InvadingTurn">
  <trigger_point x="..." y="..." z="..." yaw="..."/>
  <distance value="30"/>   <!-- 锥桶/入侵车起点距 trigger -->
  <offset value="0.25"/>   <!-- 入侵量；符号/大小按 S5 几何调 -->
</scenario>
```

- 这条路线让 `InvadingTurn` 自己 spawn 锥桶/入侵车；只适合 sanity check，不适合复用 S5 实际 props。
- `InvadingTurn` 的 `shift_route_for_invading_turn()` 固定右移，因此只适合 obstacle=left（ego 右移，多数 S5）。
- trigger 不要和 S5 原有 props 重叠；否则会重复。

### 4.2 手动 props fallback

如果必须复用手动锥桶几何：

**obstacle=left（ego 右移，推荐 `InvadingTurn`）**：

```python
from srunner.scenariomanager.carla_data_provider import ActiveScenario, CarlaDataProvider
first_cone = upstream_cones[0]      # 按 route arc 选上游第一锥
last_cone = downstream_cones[-1]    # 按 route arc 选下游最后一锥
offset = 2.0                        # 距离；符号不决定方向，fence 逻辑会用到
CarlaDataProvider.active_scenarios.append(
    ActiveScenario(
        "InvadingTurn",
        first_actor=first_cone,
        last_actor=last_cone,
        metadata=offset,
        scenario_id=id(scenario),
        trigger_location=trigger_loc,
        extra_meta={
            "obstacles": cone_list,     # 实际 actor 句柄，不是 rolename
            "first_cone": first_cone,
            "last_cone": last_cone,
            "offset": offset,
        },
    )
)
```

**obstacle=right（ego 左移，用 `ConstructionObstacle`）**：

```python
CarlaDataProvider.active_scenarios.append(
    ActiveScenario(
        "ConstructionObstacle",
        first_actor=warning_prop,
        last_actor=last_cone,
        metadata="right",
        scenario_id=id(scenario),
        trigger_location=trigger_loc,
        extra_meta={
            "obstacles": cone_list,
            "first_actor": warning_prop,
            "last_actor": last_cone,
            "direction": "right",
            "changed_route": False,
            "from_index": 1e9,
            "to_index": 1e9,
            "path_clear": False,
        },
    )
)
```

- 必须使用 LEAD 的 `ActiveScenario` 类；用 carla_garage 的 tuple 不行。
- 必须保证 `first_actor`/`last_actor`/`first_cone`/`last_cone` 是 `carla.Actor`，且 `get_horizontal_distance` / `get_location` 能正常工作。
- `obstacles` 也必须是 actor 句柄列表；`plan_s5_bridge.py` 输出的 rolename 只用于查表。
- 完成后调用 `clean_current_active_scenario()`；否则队列残留会污染后续场景。
- `InvadingTurn` 分支不写 `changed_route`；`ConstructionObstacle` 分支才看 `changed_route`。

### 4.3 官方 ScenarioRunner 只用于“有类、无记忆”的对照

- 官方 v0.9.16 可以运行 `ConstructionObstacle` 的 actor/behavior，但不会给 expert 记忆；只能验证“锥桶/场景本身是否正常”，不能验证 LEAD 绕行。
- 如果只有官方版本，需自己 patch `ConstructionObstacle._initialize_actors` 末尾 append `ActiveScenario`，并引入 LEAD 的 `ActiveScenario`/`get_current_scenario_memory`；这是最小 patch，但要小心版本冲突。

---

## 5. 对 S5 调试的含义

| 现象 | 可能原因 | 检查 |
|---|---|---|
| LEAD 在施工区前停车 | 没有 `active_scenarios` / 类型不匹配 / `first_actor` 距离太远 | 打印 `current_active_scenario_type`、`get_current_scenario_memory()`、`horizontal_distance` |
| `get_current_scenario_memory` AttributeError | 用了官方或 carla_garage 的 data provider | 换成 LEAD 修改版 |
| `active_scenarios` 是 tuple | 用了 carla_garage 版本 | 换 LEAD `ActiveScenario` |
| 绕行后不恢复 | 没调用 `clean_current_active_scenario()` | 检查 `changed_route`/队列 |
| 施工区位置不对 | `distance`/`direction` 参数错 | 用 S5 `work_start_s`/lateral 重新算 |
| 手动 props 不触发 | 没有注册 `ActiveScenario` | 按 4.2 注入 |

---

## 6. 参考

- 官方 ScenarioRunner v0.9.16：<https://github.com/carla-simulator/scenario_runner/tree/v0.9.16>
  - `srunner/scenarios/construction_crash_vehicle.py`
- LEAD 修改版：<https://github.com/kesai-labs/lead/tree/main/3rd_party/leaderboard/expert/scenario_runner>
  - `srunner/scenariomanager/carla_data_provider.py`（`ActiveScenario`）
  - `srunner/scenarios/construction_crash_vehicle.py`
  - `srunner/scenarios/invading_turn.py`
- LEAD expert：<https://github.com/kesai-labs/lead/blob/main/src/lead/expert/driving/path_planning.py>
- carla_garage 修改版：<https://github.com/autonomousvision/carla_garage/tree/leaderboard_2/scenario_runner_autopilot>
  - `srunner/scenarios/construction_crash_vehicle.py`
- 本地参考：
  - `repos/ad_models/scenario_runner_0916/`（官方 v0.9.16）
  - `repos/ad_models/carla_garage/scenario_runner_autopilot/`（carla_garage 修改版）
  - `repos/ad_models/lead_scenario_runner_src/`（LEAD 3 个源码快照）
