# S5 / ScenarioRunner route XML schema 核对

更新：2026-12-11  
来源：官方 `scenario_runner` v0.9.16 `RouteParser` / `routes_training.xml` / `construction_crash_vehicle.py`；只读，未跑 CARLA。  
用途：S5 bridge 的“方案 B”（把 runtime route 转成官方 `ConstructionObstacle`）需要生成合法 route XML；本文记录解析器实际接受的字段。

---

## 1. 顶层结构

```xml
<routes>
  <route id="75000004" town="Town03_Opt">
    <waypoints>
      <position x="..." y="..." z="..."/>
      ...
    </waypoints>
    <scenarios>
      <scenario name="ConstructionObstacle_1" type="ConstructionObstacle">
        <trigger_point x="..." y="..." z="..." yaw="..."/>
        <distance value="30"/>
        <speed value="50"/>
        <direction value="right"/>
      </scenario>
    </scenarios>
    <weathers>
      <weather route_percentage="0" .../>
    </weathers>
  </route>
</routes>
```

官方 `RouteParser.parse_routes_file()` 实际读取：

- `route.attrib['id']`、`route.attrib['town']`；
- `route.find('waypoints').iter('position')` → `carla.Location(x,y,z)`；
- `route.find('scenarios').iter('scenario')`：
  - `scenario.attrib['name']`、`scenario.attrib['type']`；
  - `trigger_point` → `convert_elem_to_transform()`；
  - `other_actor` → `ActorConfigurationData.parse_from_node()`；
  - 其他子元素 → `scenario_config.other_parameters[elem.tag] = elem.attrib`。

---

## 2. `ConstructionObstacle` 参数读取

`construction_crash_vehicle.py`：

```python
def get_value_parameter(config, name, p_type, default):
    if name in config.other_parameters:
        return p_type(config.other_parameters[name]['value'])
    return default
```

因此 XML 必须写：

```xml
<distance value="30"/>
<speed value="50"/>
<direction value="right"/>
```

- `distance`：从 `trigger_point` 的 reference waypoint 到施工区的米数；默认 100。
- `speed`：场景速度参数；默认 60。
- `direction`：障碍所在侧，`right` / `left`；默认 `right`。
- `frequency` 可写（官方示例有），但 `ConstructionObstacle` 不读它；`ConstructionObstacleTwoWays` 也主要用 distance/direction。

---

## 3. 触发点/路线过滤

- `RouteParser.is_scenario_at_route(trigger_transform, route)` 会检查 trigger 与 route 的距离；trigger 必须在 route 附近，否则 `RouteScenario._filter_scenarios()` 会丢弃该 scenario。
- 因此 bridge 方案 B 生成 trigger 时，必须从 dense route 上取 `work_start_s - distance` 对应的 `x/y/z/yaw`，不要用任意世界坐标。
- `route.find('waypoints')` 的 `position` 列表就是路线关键点；`RouteScenario` 会再插值。

---

## 4. 方案 B 的最小模板（S5）

```xml
<routes>
  <route id="S5-0004-bridge" town="Town03_Opt">
    <waypoints>
      <!-- 直接复制 S5 runtime_route.xml 的 waypoints 或 route_variants.dense.world -->
      <position x="..." y="..." z="..."/>
      ...
    </waypoints>
    <scenarios>
      <scenario name="ConstructionObstacle_1" type="ConstructionObstacle">
        <!-- trigger = dense route at (work_start_s - distance) -->
        <trigger_point x="..." y="..." z="..." yaw="..."/>
        <distance value="30"/>
        <speed value="50"/>
        <direction value="right"/>  <!-- 由实际 barrier/cone 的横向符号决定 -->
      </scenario>
    </scenarios>
  </route>
</routes>
```

注意：
- 方案 B 会让 `ConstructionObstacle` **自己 spawn** 一套 warning/cone；如果环境已经 spawn 了 S5 的 `other_actor`，会重复。只适合 sanity check，不作为正式 S5 数据。
- 方案 A（推荐）保留 S5 真实 props，只注册 `ActiveScenario`/tuple；不需要这个 XML。
- `direction` 是障碍侧（right→ego 左移），不是 `temporary_shift_direction`；用 `plan_s5_bridge.py` 的 obstacle side 结果。

---

## 5. 离线校验建议

- 不跑 CARLA 时，可用 `xml.etree.ElementTree` 检查：
  - route 有 `id`/`town`；
  - waypoints 非空；
  - scenario 有 `type`；
  - `trigger_point` 有 x/y/z/yaw；
  - `distance/speed/direction` 有 `value`。
- 真正跑 ScenarioRunner 前，先用 `RouteParser.parse_routes_file()`（需要 CARLA Python API）验证一遍。

---

## 6. 参考

- 官方 `scenario_runner` v0.9.16：`srunner/tools/route_parser.py`、`srunner/data/routes_training.xml`、`srunner/scenarios/construction_crash_vehicle.py`
- 实际 S5 runtime route：`S5-0004/.../evaluation/case/runtime_route.xml`
- `S5_RUNTIME_ROUTE_BRIDGE.md`、`experiments/ad_models/plan_s5_bridge.py`
