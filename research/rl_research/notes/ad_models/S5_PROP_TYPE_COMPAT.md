# S5 props 与 LEAD `ConstructionObstacle` 类型兼容性

更新：2026-12-11  
来源：7 条 S5 `runtime_route.xml` + `PCLA/pcla_agents/transfuserv6/lead/expert/expert_base.py` / `expert.py`。只读，未跑 CARLA。  
结论先行：S5 的施工 props 是 **`static.prop.trafficcone01` + `static.prop.streetbarrier`**，不是 LEAD `distance_to_construction_site` 期望的 **`static.prop.constructioncone` + `static.prop.trafficwarning`**。因此 `ConstructionObstacle` bridge 虽然仍能触发 route shift，但 **`distance_to_scenario_obstacle` 会是 `inf`，25–50m 减速逻辑和 one-way adversarial actors 逻辑不会触发**。

---

## 1. S5 props 实际类型

7 条 S5 runtime route 的 `other_actor model` 统计：

| case | streetbarrier | trafficcone01 | 其他 |
|---|---:|---:|---|
| S5-0003 | 25 | 38 | 无 |
| S5-0017 | 25 | 38 | 无 |
| S5-0004 | 45 | 34 | 无 |
| S5-0006 | 45 | 34 | 无 |
| S5-0020 | 45 | 34 | 无 |
| S5-0007 | 69 | 38 | 无 |
| S5-0023 | 69 | 38 | 无 |

即 S5 没有 `static.prop.constructioncone`，也没有 `static.prop.trafficwarning`。

---

## 2. LEAD 的类型检查

`expert_base.py::distance_to_construction_site`：

```python
if self.current_active_scenario_type in [
    "ConstructionObstacle", "ConstructionObstacleTwoWays",
] or self.previous_active_scenario_type in [...]:
    for static in self.static_inside_bev:
        if static.type_id == "static.prop.constructioncone":
            num_cones += 1
        elif static.type_id == "static.prop.trafficwarning":
            num_warning_traffic_signs += 1
    if num_cones > 0 and num_warning_traffic_signs > 0:
        return mean(distances)
return float("inf")
```

对 S5：

- `static.prop.trafficcone01` 不匹配 `constructioncone`；
- `static.prop.streetbarrier` 不匹配 `trafficwarning`；
- 因此 `distance_to_construction_site = inf`；
- `distance_to_scenario_obstacle = min(accident, construction, parked, door) = inf`。

`expert.py` 的 `ConstructionObstacle` 减速逻辑：

```python
elif self.current_active_scenario_type in ["Accident", "ConstructionObstacle"]:
    if self.speed_limit > 25:
        if 25 < self.distance_to_scenario_obstacle < 50:
            target_speed = min(target_speed, 10.0)
    ...
```

`inf` 不在区间内，所以**不会减速**。`adversarial_actors_ids` 的 one-way 分支也用 `min([...]) <= 40`，同样不会触发。

---

## 3. 什么仍然可用

- `_solve_obstacle_scenarios()` 的 `ConstructionObstacle` 分支直接用 `first_actor.get_location()` 计算 `horizontal_distance`，**不依赖 type_id**；因此 route shift（`shift_route_around_actors`）仍会触发。
- `scenario_obstacles` 属性直接读 `memory["obstacles"]`，S5 props 是 `carla.Actor`，可用。
- `expert_py123d.py` 已经映射 `streetbarrier` → `BARRIER`、`trafficcone01` → `TRAFFIC_CONE`，说明 123D 数据记录本身认识 S5 props；问题只在 `distance_to_construction_site` 的窄类型判断。

结论：`ConstructionObstacle` bridge 对 S5-0007/0023 是“能绕但可能不减速”；作为 sanity check 可以接受，作为正式教师数据需要补类型兼容。

补充：数据记录侧 `expert_data.py` 仍会保存所有距离 ego < `bb_save_radius` 的 static actor（包括 S5 props），只是 `trafficwarning`/`constructioncone` 的 **bbox size override** 不适用于 `trafficcone01`/`streetbarrier`；`expert_py123d.py` 已为这两种 S5 类型提供 123D label 映射。因此“标签缺失”不是主要问题，主要问题是 `distance_to_construction_site` + 减速/adversarial 逻辑。

---

## 4. 处理方案（教师侧，不改主 agent）

| 方案 | 做法 | 优点 | 风险 |
|---|---|---|---|
| A. 教师侧 patch `distance_to_construction_site` | 把 `static.prop.trafficcone01` 计入 cone，`static.prop.streetbarrier` 计入 warning sign | 最小改动，复用现有 S5 props | 需要维护 LEAD teacher fork；不要进提交镜像 |
| B. spawn 语义 proxy | 在 S5 work zone 附近额外 spawn 1 个 `static.prop.constructioncone` + 1 个 `static.prop.trafficwarning` | 不改 LEAD 代码 | 多 props 可能影响场景/碰撞/数据标签；需要 CARLA |
| C. 自定义左移 `InvadingTurn` | 复制 `shift_route_for_invading_turn`，把法向取反/按 side 选 | 不依赖 ConstructionObstacle 类型检查 | 需要改 route planner 的 teacher fork |
| D. 只用 `InvadingTurn` | obstacle=left 的 5 条 S5 可用 | 无类型依赖 | obstacle=right 的 S5-0007/0023 不能用（固定右移） |

建议：

1. 先用 **InvadingTurn** 跑 S5-0004（left）做 route-shift sanity check；
2. 对 S5-0007（right），先接受“route shift 但可能不减速”，或直接上方案 A 的 teacher patch；
3. 不要把 S5 的 `trafficcone01`/`streetbarrier` 改名为 `constructioncone`/`trafficwarning` 来骗类型检查；这会影响 123D 标签和场景语义。

---

## 5. 语义分割/数据标签也受同一类型集影响

除了距离/减速逻辑，`expert_data.py` 还会用 `constants.CONSTRUCTION_MESHES` 给语义分割补 `ConeAndTrafficWarning` 标签：

```python
construction_meshes_id_map = match_unreal_engine_ids_to_carla_bounding_boxes_ids(
    ...,
    [box for box in input_data["bounding_boxes"]
     if box.get("type_id") in constants.CONSTRUCTION_MESHES],
    ...
)
```

而 `common/constants.py`：

```python
CONSTRUCTION_MESHES = {"static.prop.constructioncone", "static.prop.trafficwarning"}
```

S5 的 `static.prop.trafficcone01` / `static.prop.streetbarrier` **不在这个集合**，所以：

- `enhance_semantics_segmentation(... ConeAndTrafficWarning)` 不会覆盖 S5 锥桶/护栏；
- BEV 语义里它们可能是 `Dynamic` / 未标注，而不是 cone/warning；
- `expert_py123d.py` 的 3D box 映射是另一条路径，已经包含 `streetbarrier` → `BARRIER`、`trafficcone01` → `TRAFFIC_CONE`，所以 **3D bbox 标签有，BEV 语义标签可能缺**；
- `expert_data.py` 的 bbox size override 也只对 `trafficwarning`/`constructioncone` 生效，S5 类型用 CARLA 默认 extent。

### 教师侧最小 patch 建议

如果 S5 教师数据要用于 BEV 语义/学生模型，建议在 teacher fork 里做两处小改：

1. `common/constants.py`：
   ```python
   CONSTRUCTION_MESHES = {
       "static.prop.constructioncone",
       "static.prop.trafficwarning",
       "static.prop.trafficcone01",
       "static.prop.trafficcone02",
       "static.prop.streetbarrier",
   }
   ```
2. `expert_base.py::distance_to_construction_site`：把 `trafficcone01`/`trafficcone02` 计入 cone，`streetbarrier` 计入 warning sign。

这两处都只在 teacher harness，不要进提交镜像；不要改主 agent/官方 SDK。

---

## 6. 复现

`experiments/ad_models/plan_s5_bridge.py` 新增：

- `prop_types`：各 `model` 计数；
- `construction_type_compatible`：是否同时含 `constructioncone` + `trafficwarning`；
- `construction_type_note`：说明 LEAD 只会统计这两种类型。

7 条 S5 全部 `construction_type_compatible=False`。

---

## 7. 参考

- `PCLA/pcla_agents/transfuserv6/lead/expert/expert_base.py`（`distance_to_construction_site`）
- `PCLA/pcla_agents/transfuserv6/lead/expert/expert.py`（减速分支）
- `PCLA/pcla_agents/transfuserv6/lead/expert/expert_data.py`（`CONSTRUCTION_MESHES` 语义增强）
- `PCLA/pcla_agents/transfuserv6/lead/common/constants.py`（`CONSTRUCTION_MESHES`）
- `PCLA/pcla_agents/transfuserv6/lead/expert/expert_py123d.py`（S5 props 的 123D 映射）
- `experiments/ad_models/plan_s5_bridge.py`
- `S5_RUNTIME_ROUTE_BRIDGE.md` 4e
