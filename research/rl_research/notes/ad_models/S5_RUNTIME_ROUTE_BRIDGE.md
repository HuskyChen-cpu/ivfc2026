# S5 实际 runtime_route 与 expert bridge

更新：2026-12-11  
来源：现有 S5-0004 / S5-0003 / S5-0006 / S5-0007 运行产物（只读，未跑 CARLA）。  
结论先行：**S5 的运行时场景类型是 `S5BatchTemporaryLaneShift`，不是官方 `ConstructionObstacle`。** 它语义上是“锥桶/护栏定义的单侧借道”：obstacle=left（ego 右移）更像 `InvadingTurn`，obstacle=right（ego 左移）只能用 `ConstructionObstacle`。LEAD/PDM-Lite 都支持这两类场景，但必须把实际锥桶/护栏注册成它们认识的 `ActiveScenario`/tuple，或把场景转成官方场景；否则专家不会绕行。

---

## 1. 实际 S5 runtime_route.xml 事实

以 S5-0004（`autopilot_collect/runs/high-quality-s2-expand/038_S5-0004/.../evaluation/case/runtime_route.xml`）为例：

```xml
<route id="75000004" town="Town03_Opt">
  <waypoints> ... 304 dense points ... </waypoints>
  <scenarios>
    <scenario name="S5Batch_town03_road67_east_L2_clear_day_none_seed0000"
              type="S5BatchTemporaryLaneShift">
      <trigger_point x="232.483398" y="108.363800" z="0.818739" yaw="91.393204"/>
      <!-- 大量 other_actor：static.prop.streetbarrier / trafficcone01 -->
      <temporary_shift_direction value="right"/>
      <work_start_s_m value="67.71358986210964"/>
      <work_end_s_m value="122.71358986210964"/>
      <return_end_s_m value="162.71358986210964"/>
      <barrier_lateral_m value="-0.30000000000000004"/>
      <closed_outer_lateral_m value="-2.85"/>
      <temporary_lane_center_offset_m value="1.2"/>
      <transition_length_m value="40.0"/>
      <temporary_offset_length_m value="55.0"/>
      <cone_spacing_m value="4.0"/>
      <ego_start_s_m value="27.713589862109643"/>
      <first_cone_distance_from_spawn_m value="40.0"/>
      <route_goal_s_m value="268.1059009719911"/>
    </scenario>
  </scenarios>
</route>
```

其他 S5 案例：
- work_start_s 有 67.7136 / 68.6696 两种；
- barrier_lateral_m 有 -0.7 / -0.3 / +0.5；
- 但 scenario type 都是 `S5BatchTemporaryLaneShift`；
- 场景自身已经 spawn 了完整的锥桶/护栏 `other_actor` 列表。

**关键：** 这类 XML 不是 `scenario_runner` 的官方 `ConstructionObstacle` 配置；`S5BatchTemporaryLaneShift` 类不在公开 repo（在环境镜像里），我们没有找到它 append `CarlaDataProvider.active_scenarios` 的代码。

---

## 2. 为什么 LEAD/PDM-Lite 不会绕行

LEAD expert：
- `path_planning.py` 只在 `CarlaDataProvider.active_scenarios` 非空且
  `current_active_scenario_type in ["Accident","ConstructionObstacle","ParkedObstacle"]`
  时进入施工区绕行；
- `S5BatchTemporaryLaneShift` 不在这个列表里。

PDM-Lite：
- `autopilot.py` 也解包 `(scenario_type, scenario_data)`，只处理
  `ConstructionObstacle` / `ConstructionObstacleTwoWays` 等；
- `S5BatchTemporaryLaneShift` 同样不在列表里。

即使 scenario_runner 是 LEAD 修改版，只要场景类型是 `S5BatchTemporaryLaneShift`，expert 也不会进入施工区分支。

---

## 3. Bridge 方案

### 方案 A（推荐）：运行时注册为 `ConstructionObstacle`

在 S5 场景 spawn 完锥桶/护栏后，找到第一个和最后一个施工 actor，按 expert 格式 append：

**LEAD（`ActiveScenario`）**：

```python
from srunner.scenariomanager.carla_data_provider import ActiveScenario, CarlaDataProvider

first_actor = ...  # 例如 s5b_gate_upstream_01 或 barrier_001
last_actor = ...   # 例如 s5b_gate_downstream_03 或 barrier_last
direction = "right"  # temporary_shift_direction

CarlaDataProvider.active_scenarios.append(
    ActiveScenario(
        "ConstructionObstacle",
        first_actor=first_actor,
        last_actor=last_actor,
        metadata=direction,
        scenario_id=id(scenario),
        trigger_location=scenario.trigger_location,
        extra_meta={
            "obstacles": cones_and_barriers,
            "first_actor": first_actor,
            "last_actor": last_actor,
            "direction": direction,
            "changed_route": False,
            "from_index": 1e9,
            "to_index": 1e9,
            "path_clear": False,
        },
    )
)
```

**PDM-Lite（tuple）**：

```python
# obstacle=left（ego 右移）：InvadingTurn 3 元素 tuple
CarlaDataProvider.active_scenarios.append(
    ("InvadingTurn", [first_cone, last_cone, offset])
)

# obstacle=right（ego 左移）：ConstructionObstacle 7 元素 tuple
CarlaDataProvider.active_scenarios.append(
    ("ConstructionObstacle",
     [first_actor, last_actor, direction, False, 1e9, 1e9, False])
)
```

注意：
- `InvadingTurn` tuple 的 `scenario_data` 是 `[first_cone, last_cone, offset]`；PDM-Lite 直接调用 `shift_route_for_invading_turn()`，**固定右移**，只适用于 obstacle=left。
- `ConstructionObstacle` tuple 的 `scenario_data[:3]` 是 `first_actor, last_actor, direction`；`direction` 是障碍侧（right→ego 左移）。
- `first_actor` 应是上游第一锥/护栏，`last_actor` 是下游最后锥/护栏；LEAD/PDM-Lite 的 `shift_route_around_actors()` 会用它们找 route index：
  - `shift_start = first_idx - (first_actor.extent.x + transition_length + extra_before)`
  - `shift_end = last_idx + (last_actor.extent.x + transition_length + extra_after)`
  - **顺序反了会导致 shift 区间为空或方向错误**。
- `obstacle_direction` 的语义是 **障碍所在侧**，不是 ego 的变道方向：
  - `obstacle_direction="right"` → `shift_to_left_lane=True`（ego 向左借道）；
  - `obstacle_direction="left"` → ego 向右借道。
  - S5 的 `temporary_shift_direction` 是 **ego 临时车道方向**，不能盲目传给 `obstacle_direction`；应从实际锥桶/护栏相对 route 切线的横向符号计算：
    - 障碍在右 → 传 `"right"`（ego 左移）；
    - 障碍在左 → 传 `"left"`（ego 右移）。
  - 以 S5-0004 为例，`barrier_lateral_m=-0.3`，但按 route 切线计算 barrier 的横向符号可能为 +0.33（取决于 yaw/right 向量约定）；**必须在运行时用实际 actor 位置计算，不能靠 manifest 符号猜**。
- 不再让官方 `ConstructionObstacle` spawn 一套 props，避免重复；只注册语义。
- 完成后调用 `clean_current_active_scenario()`（LEAD）或 `pop(0)`（PDM-Lite）。

### 方案 B：把 runtime_route.xml 转成官方 `ConstructionObstacle`

- 按 `work_start_s - distance` 选 trigger，`distance` 设为施工区长度前的位置，`direction=right`；
- 让 `ConstructionObstacle` 自己 spawn 锥桶/护栏；
- 但会与 S5 原有 props 重复，且几何与 `s5b_*` 不完全一致；只适合“验证 expert 是否会绕行”，不适合作为正式 S5 教师数据。

### 方案 C：扩展 `S5BatchTemporaryLaneShift` 类

- 在环境镜像的 S5 场景类里直接 append `ActiveScenario`/tuple；
- 这是最干净的长期方案，但需要改环境镜像/场景代码；当前约束下不做，只在独立 harness/bridge 里做。

---

## 4. 最小验证步骤

1. 在 S5-0004 环境里 spawn 完 props 后，用方案 A 注册 LEAD `ActiveScenario`。
2. 检查：
   - `CarlaDataProvider.active_scenarios[0].name == "ConstructionObstacle"`；
   - `get_current_scenario_memory()["first_actor"]` 是有效 actor；
   - `get_current_scenario_memory()["direction"] == "right"`；
   - LEAD `_solve_obstacle_scenarios` 在 work zone 前调用 `shift_route_around_actors`。
3. 若 LEAD 绕行，记录 `expert.jsonl`；若失败，检查 `first_actor` 距离/方向/route 索引。
4. PDM-Lite 用 tuple 做同样 sanity check，注意不要与 LEAD 对象混用。

---

## 4b. `ConstructionObstacle` actor 顺序与 extent 影响

官方/LEAD `_create_construction_setup()` 的 `other_actors` 顺序：

1. `warning_sign`（`static.prop.trafficwarning`）→ index 0
2. `debris`（`static.prop.dirtdebris02`）→ index 1
3. 后续 cones（`static.prop.constructioncone`）→ index 2..N

LEAD 注册时：

```python
traffic_warning = self.other_actors[1]   # 注意：按这个顺序其实是 debris，不是 warning_sign
last_cone = self.other_actors[-2]        # 倒数第二个 cone
```

`shift_route_around_actors()` 用：

```python
shift_start = first_idx - (first_actor.bounding_box.extent.x + transition_length + extra_before)
shift_end   = last_idx  + (last_actor.bounding_box.extent.x  + transition_length + extra_after)
```

含义：
- `first_actor`/`last_actor` 的 **bounding box extent.x 会改变 shift 起止范围**；
- 用大 barrier（`static.prop.streetbarrier`）当 first/last，extent 较大，shift 会提前/延后，可能过度绕行；
- 对 S5 bridge，优先选 **上游第一个 cone** 和 **下游最后一个 cone**（例如 `s5b_gate_upstream_01` / `s5b_gate_downstream_03`），不要直接拿第一个/最后一个 barrier；
- 如果必须用 barrier，先检查 `bounding_box.extent.x`，必要时用一个小 proxy actor 或 cone 代替，避免 shift 过早。

> 这也是为什么不能简单把 S5 的 `other_actor` 列表按时间顺序传给 expert；要按“施工区上游/下游的锥桶”选 actor。

---

## 4c. 离线 bridge plan 结果（CPU only）

用 `experiments/ad_models/plan_s5_bridge.py` 对现有 7 条 S5 runtime route 做离线计算（只解析 XML，不跑 CARLA）：

| case | first gate (arc m) | last gate (arc m) | work_start–end | obstacle side | temp shift | barrier lateral |
|---|---:|---:|---:|---|---|---:|
| S5-0003 | 49.1 | 76.3 | 67.7–97.7 | left | right | -0.70 |
| S5-0017 | 49.7 | 79.5 | 68.7–98.7 | left | right | -0.70 |
| S5-0004 | 39.1 | 88.4 | 67.7–122.7 | left | right | -0.295 |
| S5-0006 | 39.1 | 88.4 | 67.7–122.7 | left | right | -0.295 |
| S5-0020 | 39.8 | 95.4 | 68.7–123.7 | left | right | -0.300 |
| S5-0007 | 29.1 | 107.0 | 67.7–152.7 | right | right | +0.504 |
| S5-0023 | 29.8 | 115.3 | 68.7–153.7 | right | right | +0.500 |

观察：
- **obstacle side 不固定**：大多数 case 是 left（ego 右移），S5-0007/0023 是 right（ego 左移）；必须逐 case 计算，不能写死 `temporary_shift_direction`。
- **bridge 推荐按 obstacle side 分流**：left → `InvadingTurn`（`shift_route_for_invading_turn()` 固定右移）；right → `ConstructionObstacle` + `direction="right"`（ego 左移）。见 4e。
- `first gate` 都在 work_start 前；`last gate` 都在 work_start 后，但**都早于 work_end**（gate 只覆盖锥桶/收窄段；实际 shift 还要靠 `transition_length` 延伸）。bridge 用 first/last gate 是合理的，不要用 work_end 当 last actor。
- `barrier lateral` 与 `temp shift` 的关系符合“障碍在左 → ego 右移”的直觉；但仍要按 route 切线计算，不能只看 manifest 符号。

脚本输出：`experiments/ad_models/plan_s5_bridge.py`（可作为 S5 bridge 的 actor 选择/方向预计算工具）。

---

## 4d. 项目内已有的 PDM-Lite S5 路径（避免重复实现）

检查 `Open_Docker` / `review_code` 后发现：PDM-Lite 在 S5 上**已经有一条跑通的采集路径**，它不走 `active_scenarios` / `ConstructionObstacle` tuple，而是直接调用 PDM-Lite 原生的 `shift_route_for_invading_turn()`：

- sidecar：`Open_Docker/sdk/examples/pdm_cone_bridge.py`
  - 在 env 容器网络命名空间里读 CARLA 的 cone/barrier actor（`static.prop.construction*`、`*cone*`、`*barrier*`）；
  - 原子写 `/output/pdm_cones.json`（`cones` 世界坐标 + `ego` + `stale`）。
- 后端：`review_code/official_host_pattern/pdm_lite_backend.py`
  - 从 `/output/pdm_cones.json` 读 cone 世界坐标，构造最小 `_ConeStub`（只有 `get_location()`）；
  - 用 `get_closest_route_index()` 排序，取首/尾 cone，调用一次
    `planner.shift_route_for_invading_turn(cones[0], cones[-1], SHIFT)`；
  - 默认 `SHIFT=2.0`，之后重新 `run_step()`；
  - 日志已出现 `[pdm] cone shift applied shift=2.00`、`route_y` 非零（见 `docs/pdm_fix_log.md`）。
- 这条路径与 `docs/pdm_fix_log.md` 的“成功证据”一致，是 **PDM-Lite 采集的既有实现**；若只是采 S5 数据，不必再写一套 tuple bridge。
- PDM-Lite 也有原生 `active_scenarios` 路径：obstacle=left 用 `("InvadingTurn", [first_cone, last_cone, offset])`，obstacle=right 用 `ConstructionObstacle` 7 元素 tuple；详见 `PDM_LITE_TUPLE_PATHS.md`。
- 注意方向（重要）：`shift_route_for_invading_turn()` 内部用
  `shift_vector = [[0,-1],[1,0]] @ route_dir`，再乘 `abs(adjusted_offset)`；在 CARLA 的 x-forward/y-right 坐标下，这个法向固定指向 **ego 右侧**。`lateral_offset` 的符号**不决定左右**，只影响 fence/shoulder 的 `adjusted_offset` 逻辑。也就是说：**`InvadingTurn` 只能“向右借道”**，只适用于 obstacle=left（ego 右移）的 case；S5-0007/0023 是 obstacle=right（ego 左移），不能用 `InvadingTurn`，应改用 `ConstructionObstacle` 的 `shift_route_around_actors(obstacle_direction="right")` 或自定义左移实现。项目内 PDM-Lite 后端默认 `SHIFT=+2.0` 也只覆盖 obstacle=left 的 case。
- 另一条独立规则专家：`review_code/official_host_pattern/s5_expert_sidecar.py`，按锥桶簇在 ego 坐标的 `lat_max` 选空侧（`lat_max>0` → side=-1 左移），并生成 ±2m 偏移路线；它是手写规则，不是 LEAD/PDM-Lite，可作对照，不作为新方法。

### carla_garage tuple 的真实形式（若走 tuple bridge）

`repos/ad_models/carla_garage/scenario_runner_autopilot/srunner/scenarios/invading_turn.py`：

```python
first_cone = self.other_actors[-1]
last_cone = self.other_actors[0]
CarlaDataProvider.active_scenarios.append(
    ("InvadingTurn", [first_cone, last_cone, self._true_offset])
)
```

`construction_crash_vehicle.py` 则是：

```python
CarlaDataProvider.active_scenarios.append((
    scenario_name,
    [traffic_warning, last_cone, self._direction, False, 1e9, 1e9, False],
))
```

- `scenario_name` 由 `side_lane_wp.lane_id * construction_wp.lane_id` 的符号决定：同向 → `ConstructionObstacle`，对向 → `ConstructionObstacleTwoWays`。
- `traffic_warning = self.other_actors[1]` 实际是 **debris**（`_create_construction_setup` 先 warning_sign、再 debris、再 cones），不是 warning sign；`last_cone = self.other_actors[-2]`。
- PDM-Lite 的 `autopilot.py` 把 `scenario_data[:3]` 当作 `first_actor, last_actor, direction`，所以 tuple 的语义是“起点 actor / 终点 actor / 障碍侧”；给 S5 做 bridge 时，应换成实际上游第一个 cone/barrier 和下游最后一个 cone/barrier，而不是机械复用 `other_actors[1]` / `[-2]`。
- **`InvadingTurn` tuple 是 PDM-Lite 的另一条原生路径**：`("InvadingTurn", [first_cone, last_cone, offset])`，PDM-Lite `autopilot.py` 会直接调用 `shift_route_for_invading_turn()`；同样只适用于 obstacle=left（固定右移）。
- LEAD 的 `ActiveScenario` 与 carla_garage tuple **不能混用**；PDM-Lite 用 tuple，LEAD 用对象。

**建议**：S5 教师主线仍用 LEAD `ActiveScenario`；PDM-Lite 只做对照/补数据，优先复用上述 sidecar + `shift_route_for_invading_turn` 路径，不重复造第二套 bridge。

---

## 4e. `InvadingTurn` 路径（仅 obstacle=left；LEAD 也原生支持）

进一步检查 LEAD expert 后发现：它不只有 `ConstructionObstacle` 分支，**`InvadingTurn` 是同一套 `_solve_obstacle_scenarios()` 的第一分支**（`PCLA/pcla_agents/transfuserv6/lead/expert/expert.py` 约 1026–1051 行）：

```python
if self.current_active_scenario_type == "InvadingTurn":
    memory = CarlaDataProvider.get_current_scenario_memory() or {}
    first_cone, last_cone, offset = [memory[k] for k in ["first_cone", "last_cone", "offset"]]
    if first_cone.get_location().distance(ego_location) < self.config_expert.default_max_distance_to_process_scenario:
        self.privileged_route_planner.shift_route_for_invading_turn(
            first_cone, last_cone, offset,
        )
        CarlaDataProvider.clean_current_active_scenario()
```

这意味着 S5 的 `S5BatchTemporaryLaneShift`（锥桶/护栏定义的临时借道）在 **obstacle=left（ego 右移）** 时可以直接注册成 `InvadingTurn`，不必伪装成 `ConstructionObstacle`；**obstacle=right（ego 左移）则不适用**。

| 方案 | ActiveScenario name | memory 必需字段 | 适用 |
|---|---|---|---|
| InvadingTurn（仅 obstacle=left） | `"InvadingTurn"` | `first_cone`、`last_cone`、`offset`、`obstacles` | 锥桶/护栏排定义的单侧借道，且 ego 必须**右移**；与 PDM-Lite 既有 `shift_route_for_invading_turn()` 完全同源 |
| ConstructionObstacle（更通用） | `"ConstructionObstacle"` | `first_actor`、`last_actor`、`direction`、`changed_route=False`、`obstacles` | 需要 warning sign/debris、两侧绕行（含 ego 左移）时 |

> **S5 props 类型兼容性（重要）**：S5 实际用 `static.prop.trafficcone01` + `static.prop.streetbarrier`；LEAD `distance_to_construction_site` 只统计 `static.prop.constructioncone` + `static.prop.trafficwarning`。因此 `ConstructionObstacle` bridge 仍能触发 `shift_route_around_actors()`（用 `first_actor` 距离），但 `distance_to_scenario_obstacle` 会是 `inf`，**25–50m 减速和 one-way adversarial actors 逻辑不会触发**。详见 `S5_PROP_TYPE_COMPAT.md`。

`InvadingTurn` 的关键点：

- **方向固定向右**：`shift_route_for_invading_turn()` 的横向向量是 `[[0,-1],[1,0]] @ route_dir`，在 CARLA x-forward/y-right 坐标下始终指向 ego 右侧；`lateral_offset` 只通过 `np.abs(adjusted_offset)` 控制平移距离，**符号不决定左右**（只影响 fence/shoulder 的 `adjusted_offset`）。
  - S5 obstacle=left（ego 右移）→ 可用 `InvadingTurn`；
  - S5 obstacle=right（ego 左移）→ **不能用 `InvadingTurn`**，改用 `ConstructionObstacle` 的 `shift_route_around_actors(..., obstacle_direction="right")` 或自定义左移。
- `first_cone` / `last_cone` 用实际上游第一个 cone 和下游最后一个 cone；`shift_route_for_invading_turn()` 自己会向前 15m、向后 10m 扩展，不需要像 `ConstructionObstacle` 那样处理 `extent.x`。
- `offset` 起始值可用 2.0m（与项目 PDM 后端一致），但要按实际 lane width / 障碍横向距离调；若右侧是 shoulder，`fence_avoidance_margin_invading_turn` 会改变实际 magnitude。
- `scenario_obstacles` 属性会读 `memory["obstacles"]`（见 `expert_base.py` 的 `scenario_obstacles`），所以 `ActiveScenario` 的 `extra_meta` 里要带 `obstacles=[...]`，否则某些 BEV/可见性逻辑可能 KeyError。`obstacles` 必须是**实际 actor 句柄**列表（不是 rolename）；`plan_s5_bridge.py` 输出的 rolename 只用于查表/记录。
- **源码已确认**（`kesai-labs/lead` 的 `3rd_party/leaderboard/expert/scenario_runner/srunner/scenarios/invading_turn.py`）：LEAD 修改版 `InvadingTurn._initialize_actors()` 实际构造为
  ```python
  first_cone = self.other_actors[-1]
  last_cone = self.other_actors[0]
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
  `ActiveScenario._initialize_meta_for_scenario_type("InvadingTurn")` 默认只给 `{"id", "obstacles"}`，所以 **`extra_meta` 必须补 `first_cone`/`last_cone`/`offset`**，否则 expert 读取时 KeyError。
- LEAD 自己的 `first_cone = other_actors[-1]`、`last_cone = other_actors[0]` 是它 spawn 顺序决定的；S5 bridge 不要照抄索引，应按 route 的 upstream/downstream 选实际 cone（`plan_s5_bridge.py` 已按 arc length 选好）。
- `metadata` 是标量 `self._true_offset`；expert 的 `InvadingTurn` 分支读的是 `memory["offset"]`，但两者保持一致最安全。
- 官方 v0.9.16 `RouteParser` 也支持 `<scenario type="InvadingTurn"><offset value="..."/></scenario>`：`offset` 存在 `other_parameters`，`RouteScenario` 按 `type` 动态导入场景类；但官方场景不写 `active_scenarios`，只适合验证场景本身。
- `InvadingTurn` 分支不检查 `changed_route`，也不写 `changed_route`；验证时看 `active_scenarios[0].name`、memory 三个字段、以及 route 几何/日志，而不是等 `changed_route=True`。
- 如果 S5 的锥桶排跨越对向车道、需要“借对向车道”语义，仍可回退到 `ConstructionObstacleTwoWays` / `ConstructionObstacle`。

**建议的 S5 bridge 顺序改为（按 obstacle side 分流）**：

1. **obstacle=left（ego 右移，多数 case）**：先试 name=`InvadingTurn` 的 `ActiveScenario`，memory 里放 `first_cone=上游第一锥`、`last_cone=下游最后一锥`、`offset`（距离，符号不影响方向）、`obstacles=[...]`；
2. **obstacle=right（ego 左移，S5-0007/0023）**：直接用 `ConstructionObstacle` + `first_actor/last_actor/direction="right"`（障碍在右 → ego 左移），不要用 `InvadingTurn`；
3. 若 `ConstructionObstacle` 也不适用，再考虑 `ConstructionObstacleTwoWays` 或自定义左移；
4. PDM-Lite 对照：obstacle=left 可复用 `pdm_cone_bridge.py` + `shift_route_for_invading_turn()`；obstacle=right 必须走 `ConstructionObstacle` tuple 或自定义左移。

---

## 4f. gate actor / 50m 处理阈值检查（CPU only）

`plan_s5_bridge.py` 进一步输出 `first_model` / `last_model` / `first_last_are_cones` / `first_arc_margin_to_process_m`：

- 7 条 S5 的 first/last gate **全部是 `static.prop.trafficcone01`**，不是 barrier；`first_last_are_cones=True`，所以 `extent.x` 不会像大 barrier 那样把 shift 拉得过早/过晚。
- first gate 的 arc 距离 29.1–49.7m；LEAD/PDM-Lite 的 `default_max_distance_to_process_scenario` 都是 **50m**：
  - S5-0017 只有 **0.31m** margin，S5-0003 0.88m；
  - 其余 10m+。
- 这不是硬 blocker（场景开始时 first gate 已在 50m 内，会触发），但 S5-0017/0003 的 margin 很小；运行时 `first_cone.get_location().distance(ego_location)` 与 route arc 可能有差异，建议在 CARLA 里打印实际距离确认。
- 如果选择非 gate 的 first actor（例如更上游的 barrier），可能超过 50m；不要这样做。

---

## 4g. bridge plan 校验（CPU only）

`experiments/ad_models/test_s5_bridge_plan.py` 已运行通过：对 7 条 S5 runtime route 调用 `plan_s5_bridge.plan_one()`，检查：

- obstacle=left → `recommended_bridge=InvadingTurn`；obstacle=right → `ConstructionObstacle`；
- first/last actor 都是 cone（`first_last_are_cones=True`）；
- first gate 在 50m process 阈值内（margin >0）；
- LEAD `InvadingTurn` 字段：`first_cone`/`last_cone`/`offset_m`/`obstacle_rolenames`，`applicable` 只在 left；
- PDM-Lite `InvadingTurn` tuple 是 3 元素；
- LEAD `ConstructionObstacle` 字段：`first_actor`/`last_actor`/`direction`；
- PDM-Lite `ConstructionObstacle` tuple 是 7 元素。

输出摘要：

```text
S5-0003/0017/0004/0020/0006: obstacle=left  -> InvadingTurn
S5-0007/0023:               obstacle=right -> ConstructionObstacle
OK: 7 S5 bridge plans match LEAD/PDM-Lite field contracts.
```

这只是字段/几何校验，不是 CARLA 闭环结果。

---

## 5. 对 S5 结论的修正

之前的结论“用 LEAD 修改版 scenario_runner + `ConstructionObstacle`”需要更新：

- **S5 实际 runtime_route 不是 `ConstructionObstacle`**；它是 `S5BatchTemporaryLaneShift`，语义上是“锥桶/护栏定义的单侧借道”。其中 **obstacle=left（ego 右移）更像 `InvadingTurn`**；**obstacle=right（ego 左移）不能用 `InvadingTurn`**（其内部固定右移），应用 `ConstructionObstacle`。
- LEAD expert 和 PDM-Lite 都支持 `InvadingTurn` 的 `shift_route_for_invading_turn()`，也支持 `ConstructionObstacle` 的 `shift_route_around_actors()`；bridge 应按 `plan_s5_bridge.py` 算出的 obstacle side 分流：
  - obstacle=left → 首选 name=`InvadingTurn` 的 `ActiveScenario`（memory: `first_cone`/`last_cone`/`offset`/`obstacles`）；
  - obstacle=right → 首选 `ConstructionObstacle`（`first_actor`/`last_actor`/`direction="right"`）。
- 直接用官方/自定义 S5 runtime XML 跑 LEAD/PDM-Lite，**不会**触发场景分支；必须做 **scenario type bridge**（注册 `InvadingTurn` / `ConstructionObstacle`）或转成官方场景。
- `ConstructionObstacle` 也适合需要 warning sign/debris、两侧绕行或 `first_actor/last_actor/direction` 语义的场景。
- 这也解释了为什么“手动摆锥桶/自定义 S5 场景”对 LEAD/PDM-Lite 不够：它们需要 `active_scenarios` 里的场景类型和字段；PDM-Lite 的既有 cone sidecar 路径可绕过 `active_scenarios`，但默认实现同样只右移，只适用于 obstacle=left。

---

## 6. 参考

- S5-0004 runtime route：`Open_Docker/autopilot_collect/runs/high-quality-s2-expand/038_S5-0004/0001-S5-0004/evaluation/case/runtime_route.xml`
- S5-0003/0006/0007 runtime routes（同类型，参数略不同）
- LEAD `path_planning.py` / `carla_data_provider.py`
- LEAD `invading_turn.py` / `construction_crash_vehicle.py`（本地快照 `repos/ad_models/lead_scenario_runner_src/`）
- 官方 v0.9.16 `srunner/tools/route_parser.py` / `srunner/scenarios/route_scenario.py`
- PDM-Lite `carla_garage/team_code/autopilot.py`
- `PDM_LITE_TUPLE_PATHS.md`（PDM-Lite tuple 路径核对）
- `S5_PROP_TYPE_COMPAT.md`（S5 props 类型 vs LEAD ConstructionObstacle）
- `S5_SCENARIO_HARNESS.md`
