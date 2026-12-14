# PDM-Lite `active_scenarios` tuple 路径核对

更新：2026-12-11  
来源：`repos/ad_models/carla_garage/scenario_runner_autopilot/` + `PCLA/pcla_agents/simlingo/autopilot.py`（carla_garage-derived）。只读，未跑 CARLA。  
结论先行：PDM-Lite 不只有 `ConstructionObstacle` tuple，也原生支持 **`InvadingTurn` tuple**。两者都是 `(scenario_type, scenario_data)`，但字段不同；`InvadingTurn` 固定右移，只适用于 obstacle=left。

---

## 1. `InvadingTurn` tuple（obstacle=left）

carla_garage `scenario_runner_autopilot/srunner/scenarios/invading_turn.py`：

```python
first_cone = self.other_actors[-1]
last_cone = self.other_actors[0]
CarlaDataProvider.active_scenarios.append(
    ("InvadingTurn", [first_cone, last_cone, self._true_offset])
)
```

PDM-Lite `autopilot.py` 消费：

```python
scenario_type, scenario_data = CarlaDataProvider.active_scenarios[0]
if scenario_type == "InvadingTurn":
    first_cone, last_cone, offset = scenario_data
    if first_cone.get_location().distance(ego_location) < max_distance_to_process:
        self._waypoint_planner.shift_route_for_invading_turn(first_cone, last_cone, offset)
        CarlaDataProvider.active_scenarios = CarlaDataProvider.active_scenarios[1:]
```

要点：

- `scenario_data` 是 **3 元素 list**：`[first_cone, last_cone, offset]`。
- `offset` 是标量；`shift_route_for_invading_turn()` 内部用 `abs(offset)`，**符号不决定左右，方向固定右移**。
- 因此只适用于 obstacle=left（ego 右移）；obstacle=right（S5-0007/0023）不能用。
- LEAD 自己的 `first_cone=other_actors[-1]`、`last_cone=other_actors[0]` 是 spawn 顺序；S5 bridge 应按 route arc 选 upstream/downstream cone。

---

## 2. `ConstructionObstacle` tuple（obstacle=right / 通用）

carla_garage `scenario_runner_autopilot/srunner/scenarios/construction_crash_vehicle.py`：

```python
scenario_name = "ConstructionObstacle" if side_lane_wp.lane_id * construction_wp.lane_id > 0 else "ConstructionObstacleTwoWays"
CarlaDataProvider.active_scenarios.append((
    scenario_name,
    [traffic_warning, last_cone, self._direction, False, 1e9, 1e9, False],
))
```

PDM-Lite `autopilot.py` 消费：

```python
elif scenario_type in ["Accident", "ConstructionObstacle", "ParkedObstacle"]:
    first_actor, last_actor, direction = scenario_data[:3]
    if get_horizontal_distance(self._vehicle, first_actor) < max_distance_to_process:
        _, _ = self._waypoint_planner.shift_route_around_actors(
            first_actor, last_actor, direction, transition_length)
        CarlaDataProvider.active_scenarios = CarlaDataProvider.active_scenarios[1:]
```

- `scenario_data` 是 7 元素 list：`[first_actor, last_actor, direction, changed_route, from_index, to_index, path_clear]`；前三个用于单侧绕行。
- `direction` 是**障碍侧**：`"right"` → ego 左移；`"left"` → ego 右移。
- `traffic_warning = other_actors[1]` 实际是 **debris**（warning_sign 是 index 0）；`last_cone = other_actors[-2]`。
- `ConstructionObstacleTwoWays` 也走 7 元素 tuple，但会检查 `changed_route` 并处理借对向车道。
- 给 S5 做 bridge 时，把 `first_actor/last_actor` 换成实际上游/下游 cone/barrier，不要机械复用 `other_actors[1]/[-2]`。

---

## 3. 与项目内既有 cone sidecar 路径的关系

项目已有：

- `Open_Docker/sdk/examples/pdm_cone_bridge.py`：读 CARLA 锥桶/护栏，写 `/output/pdm_cones.json`；
- `review_code/official_host_pattern/pdm_lite_backend.py`：`_ConeStub` + `shift_route_for_invading_turn()`，不经过 `active_scenarios`。

因此 PDM-Lite 有三条可行路径：

| 路径 | 是否走 active_scenarios | 适用 | 备注 |
|---|---|---|---|
| cone sidecar + `shift_route_for_invading_turn()` | 否 | obstacle=left | 项目内已跑通，日志 `shift=2.00`、非零 `route_y` |
| `("InvadingTurn", [first,last,offset])` | 是 | obstacle=left | 最接近 carla_garage 原生；方向固定右移 |
| `("ConstructionObstacle", [first,last,direction,...])` | 是 | obstacle=left/right 都行 | `direction` 是障碍侧；first/last 的 `extent.x` 会扩展 shift |

建议：

- 只采 PDM-Lite 的 obstacle=left 数据：优先复用既有 sidecar 路径；
- 要统一到 `active_scenarios`：obstacle=left 用 `InvadingTurn` tuple，obstacle=right 用 `ConstructionObstacle` tuple；
- 不要混用 LEAD `ActiveScenario` 与 PDM-Lite tuple。

---

## 4. 参考

- `repos/ad_models/carla_garage/scenario_runner_autopilot/srunner/scenarios/invading_turn.py`
- `repos/ad_models/carla_garage/scenario_runner_autopilot/srunner/scenarios/construction_crash_vehicle.py`
- `PCLA/pcla_agents/simlingo/autopilot.py`（同 carla_garage `team_code/autopilot.py`）
- `S5_RUNTIME_ROUTE_BRIDGE.md` 4d
- `S5_SCENARIO_HARNESS.md` 3
