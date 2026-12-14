# LEAD `ActiveScenario` / `InvadingTurn` 源码核对

更新：2026-12-11  
来源：`kesai-labs/lead` main 的 `3rd_party/leaderboard/expert/scenario_runner`（raw 文件；本地快照在 `repos/ad_models/lead_scenario_runner_src/`）。  
结论先行：上一轮“待运行时确认”的 `ActiveScenario` / `InvadingTurn` 字段已从源码确认；`InvadingTurn` 的 `extra_meta` 必须包含 `first_cone` / `last_cone` / `offset`，`ConstructionObstacle` 则是 `first_actor` / `last_actor` / `direction` / `changed_route`。`InvadingTurn` 仍然只能右移（`abs(offset)`），obstacle=right 不能用。

---

## 1. `ActiveScenario` 构造签名

`carla_data_provider.py`：

```python
class ActiveScenario:
    def __init__(self, name, first_actor=None, last_actor=None, metadata=None,
                 changed_route=False, from_index=1e9, to_index=1e9,
                 path_clear=False, scenario_id=None, trigger_location=None,
                 meta=None, extra_meta=None):
        ...
        self.meta = self._initialize_meta_for_scenario_type(name, scenario_id)
        if extra_meta is not None:
            self.meta.update(extra_meta)
```

- `CarlaDataProvider.active_scenarios: list[ActiveScenario]`
- `current_active_scenario_type()` → `active_scenarios[0].name`
- `get_current_scenario_memory()` → `active_scenarios[0].meta`
- `clean_current_active_scenario()` → 弹出队首并保存到 `previous_active_scenario`
- `remove_scenario()` 只移除指定对象

`_initialize_meta_for_scenario_type()` 的默认值：

- `InvadingTurn` / `BlockedIntersection`：`{"id": scenario_id, "obstacles": []}`
- `ConstructionObstacle` 等：`{"id", "source_lane", "target_lane", "adversarial_actors", "changed_route", "from_index", "dangerous_adversarial_actor_ids", "safe_adversarial_actors_ids", "ignored_adversarial_actor_ids", "obstacles"}`

所以 **`extra_meta` 是场景特定字段的来源**，不传就会缺字段。

---

## 2. `InvadingTurn` 的注册

`invading_turn.py` `_initialize_actors()` 末尾：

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

要点：

- `first_actor` / `last_actor` 与 `first_cone` / `last_cone` 是同一对 actor；前者供 `get_actors_from_memory()` / sorter 使用，后者供 expert 的 `_solve_obstacle_scenarios()` 读取。
- LEAD 自己的 `first_cone = other_actors[-1]`、`last_cone = other_actors[0]` 是其 spawn 顺序导致的，**S5 bridge 不要照抄索引**；按 route arc 选 upstream/downstream cone（`plan_s5_bridge.py`）。
- `metadata` 是标量 `self._true_offset`；expert 读的是 `memory["offset"]`，两者保持一致最安全。
- `_true_offset` 在原场景里 `*= -1 # Cause left direction`；但 `shift_route_for_invading_turn()` 用 `abs(adjusted_offset)`，所以**方向固定右移，符号不决定左右**。

---

## 3. `ConstructionObstacle` 的注册

`construction_crash_vehicle.py`：

```python
traffic_warning = self.other_actors[1]
last_cone = self.other_actors[-2]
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

- `traffic_warning = other_actors[1]` 实际是 **debris**（`warning_sign` 是 index 0，debris 是 index 1）；`last_cone = other_actors[-2]`。
- `direction` 是障碍侧：`right` → ego 左移；与 `InvadingTurn` 的固定右移相反。
- `changed_route` 是 expert 防重复的标志；`InvadingTurn` 分支不使用它。

---

## 4. expert 消费方式

`expert.py` `_solve_obstacle_scenarios()`：

- `InvadingTurn` 分支：
  - `first_cone, last_cone, offset = memory["first_cone"], memory["last_cone"], memory["offset"]`
  - `first_cone.get_location().distance(ego_location) < default_max_distance_to_process_scenario`（50m）时调用 `shift_route_for_invading_turn()`，随后 `clean_current_active_scenario()`。
- `ConstructionObstacle` 分支：
  - `first_actor, last_actor, direction = memory[...]`
  - 距离/`changed_route` 满足时调用 `shift_route_around_actors()`，并更新 memory 的 `changed_route/from_index/to_index/path_clear`。

---

## 5. 对 S5 bridge 的结论

- **obstacle=left（ego 右移）**：注册 name=`InvadingTurn` 的 `ActiveScenario`，`extra_meta` 必带 `first_cone`/`last_cone`/`offset`/`obstacles`；只适用于多数 S5（S5-0003/0004/0006/0017/0020）。
- **obstacle=right（ego 左移，S5-0007/0023）**：注册 name=`ConstructionObstacle` 的 `ActiveScenario`，`direction="right"`；不能用 `InvadingTurn`。
- 官方 v0.9.16 支持 `<scenario type="InvadingTurn"><offset value="..."/></scenario>`（`RouteParser` 存 `other_parameters`，`RouteScenario` 动态导入），但官方场景不写 `active_scenarios`，只适合验证场景本身，不适合 LEAD expert 绕行验证。

---

## 6. Runtime stub 校验（CPU only）

`experiments/ad_models/test_lead_active_scenario_runtime.py` 用 stub 版 `carla`/`beartype`/`GlobalRoutePlanner` 直接 import 下载的 LEAD `carla_data_provider.py`，不需要 CARLA/GPU。

已验证：

- `ActiveScenario("InvadingTurn", first_actor=..., last_actor=..., metadata=2.0, extra_meta={obstacles, first_cone, last_cone, offset})`：
  - `meta` keys：`first_cone` / `last_cone` / `offset` / `obstacles` / `id`；
  - `CarlaDataProvider.current_active_scenario_type()` 返回 `InvadingTurn`；
  - `get_current_scenario_memory()` 返回该 `meta`；
  - `clean_current_active_scenario()` 把对象移到 `previous_active_scenario` 并清空队列。
- `ActiveScenario("ConstructionObstacle", ... extra_meta={first_actor,last_actor,direction,changed_route,...})`：
  - `meta` 含 `first_actor` / `last_actor` / `direction` / `changed_route` / `source_lane` / `target_lane` / `obstacles` 等；
  - 队列/清理行为同上。

这说明 S5 bridge 只要填对这些字段，LEAD 的 `ActiveScenario`/`CarlaDataProvider` 就能正确排队和消费；剩余问题只在 CARLA 运行时 actor 创建/距离/route 几何。

---

## 7. 参考

- 本地快照：`repos/ad_models/lead_scenario_runner_src/{carla_data_provider,invading_turn,construction_crash_vehicle}.py`
- 上游：<https://github.com/kesai-labs/lead>（`3rd_party/leaderboard/expert/scenario_runner`）
- `S5_SCENARIO_HARNESS.md` 2.1/2.2b
- `S5_RUNTIME_ROUTE_BRIDGE.md` 4e
