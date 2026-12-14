# S7 route/GPS 契约：fixed-rig ModelInput vs ORION/MindDrive/PCLA bridge

更新：2026-12-11  
来源：`Open_Docker/sdk/examples/ivfc_agent/contracts.py`、`PCLA/pcla_bridge/pcla_bridge.py`、`PCLA/pcla_agents/{orion,minddrive}`。只读，未跑 CARLA/GPU。  
结论先行：**fixed-rig SDK 不提供 GPS 经纬度/IMU compass，只提供 `route_ego` / `route_world` / `ego_pose` / `speed` / `command`(str)**；ORION/MindDrive 的 `tick()` 需要 `input_data['GPS']`、`IMU`、`SPEED`，并通过 GPS 全局计划求 `lat_ref/lon_ref`。因此不能把 `route_world` 直接塞给 PCLA bridge；要么合成 GPS，要么走 AutoMoT 的 `route_ego` 路径。

---

## 1. fixed-rig `ModelInput` 字段

`contracts.py`：

```python
route_ego: (N,2) [forward, lateral]  # +y = CARLA right; contracts.py 的 "left" 是旧注释
route_world: (N,2) world x,y
target_point / next_target_point: (2,)
speed: float
command: str  # 'LANEFOLLOW' 等
ego_pose: (x, y, yaw)
```

没有 `gps_lat/lon`、没有 `compass`、没有 `IMU 7-vector`。

---

## 2. ORION/MindDrive 需要什么

`tick()`：

```python
gps = input_data['GPS'][1][:2]          # [lat, lon]
speed = input_data['SPEED'][1]['speed']
compass = input_data['IMU'][1][-1]
...
pos = self.gps_to_location(gps)
(_, curr_command), (near_node, near_command) = self._route_planner.run_step(pos)
```

`_init()`：

```python
locx, locy = self._global_plan_world_coord[0][0].location.x, ...y
lon, lat = self._global_plan[0][0]['lon'], self._global_plan[0][0]['lat']
# fsolve 求 lat_ref, lon_ref
self._route_planner = RoutePlanner(..., lat_ref, lon_ref)
self._route_planner.set_route(self._global_plan, True)
```

`gps_to_location()` 用 Mercator 公式把 `[lat,lon]` 映射到局部 `x,y`。

因此：

- 只给 `route_world` / `target_point` 不够；
- 必须给 **GPS 全局计划**（`_global_plan`，list of `{lat,lon,z}` + command）和 **世界坐标计划**（`_global_plan_world_coord`，CARLA Transform），让 `_init()` 求 `lat_ref/lon_ref`；
- 每帧还要给 `GPS`/`IMU`/`SPEED`。

---

## 3. PCLA bridge 的假设

`pcla_bridge.set_route(gps_waypoints)`：

- 输入 **WGS84 (lat,lon)**；
- 用局部等距圆柱投影生成 `global_plan_world`：
  ```python
  x = (lon - lon0) * m_per_deg_lon
  y = (lat - lat0) * m_per_deg_lat
  ```
- 然后 `agent.set_global_plan(global_plan_gps, global_plan_world)`。

注意：bridge 的 world 是**相对第一个 GPS waypoint 的局部米制**，不是 fixed-rig 的 `route_world`（CARLA 绝对坐标）。二者不能直接混用。

bridge 的相机输入也明确要求 **BGR/BGRA**（RGB 需先转 BGR），见 `S7_RGB_BGR_CONTRACT.md`。

---

## 4. 可行路线

### A. 合成 GPS（standalone PCLA agent smoke）

1. 选一个本地原点 `lat0/lon0`（例如 42.0/2.0）和 `lat_ref/lon_ref`；
2. 用 `gps_to_location()` 的逆 Mercator 把 `route_world` 转成 GPS waypoints；
3. `bridge.set_route(gps_waypoints)`；
4. 每帧用 `ego_pose` 逆变换生成 live `GPS`，`compass = ego_pose.yaw` 的约定值，`SPEED = ModelInput.speed`；
5. 在车辆静止/已知点验证 `agent.gps_to_location(live_gps)` 落在期望局部坐标，再闭环。

CPU-only 测试 `test_s7_gps_contract.py` 已证明：同一 Mercator 公式下，`world -> GPS -> world` 最大误差 **1.4e-9 m**，所以合成 GPS 是可行的。

### B. 直接注入 agent plan（更贴近 fixed-rig 世界）

不调用 `bridge.set_route`，而是：

```python
agent.set_global_plan(gps_plan, world_plan)
```

其中 `world_plan` 用 fixed-rig `route_world` 构造 `carla.Transform`，`gps_plan` 用逆 Mercator 合成；然后仍需给每帧 `GPS`/`IMU`/`SPEED`。这要求 `world_plan` 与 live GPS 的 `lat_ref/lon_ref` 自洽，必须在 CARLA 里做静止点验证。

### C. 走 AutoMoT backend（推荐 S7 正式路径）

AutoMoT 的 `ModelInput` 直接有 `route_ego` / `target_point` / `command`，不需要 GPS；S7 应优先把 ORION/MindDrive 输出适配成 AutoMoT 的 `TrajectoryPrediction`，而不是强行复刻 ORION 的 GPS route planner。

---

## 5. command 映射

`ModelInput.command` 是字符串；ORION/MindDrive `command2hot()` 期望整数（CARLA `RoadOption` 值）。实际值来自 `RoadOption` 枚举：

```python
command_map = {
    "LEFT": 1,
    "RIGHT": 2,
    "STRAIGHT": 3,
    "LANEFOLLOW": 4,
    "CHANGELANELEFT": 5,
    "CHANGELANERIGHT": 6,
    # VOID = -1（command2hot 会把它当 LANEFOLLOW=4）
}
```

`command2hot()` 内部是 `command -= 1; one_hot[command] = 1`，所以 one-hot 索引是：

| command | RoadOption | one-hot index |
|---|---:|---:|
| LEFT | 1 | 0 |
| RIGHT | 2 | 1 |
| STRAIGHT | 3 | 2 |
| LANEFOLLOW | 4 | 3 |
| CHANGELANELEFT | 5 | 4 |
| CHANGELANERIGHT | 6 | 5 |

**注意**：旧笔记曾写 `LANEFOLLOW=1`，这是错的；它会被 `command2hot` 解释成 LEFT（index 0）。直接传字符串会触发 `TypeError`。CPU-only 校验见 `test_command_mapping.py`。

---

## 6. 复现

`experiments/ad_models/test_s7_gps_contract.py`：

```text
world -> GPS -> world max error (m): 1.4e-9
OK: synthetic GPS route round-trips through agent gps_to_location();
    fixed-rig ModelInput.command needs string->int mapping.
```

---

## 7. 参考

- `Open_Docker/sdk/examples/ivfc_agent/contracts.py`（`ModelInput`）
- `PCLA/pcla_bridge/pcla_bridge.py`（`set_route` / `step` / camera BGR）
- `PCLA/pcla_agents/orion/orion_agent.py`（`_init` / `gps_to_location` / `tick`）
- `PCLA/pcla_agents/minddrive/minddrive_agent.py`（同 ORION）
- `experiments/ad_models/test_s7_gps_contract.py`
- `experiments/ad_models/test_command_mapping.py`（RoadOption/one-hot 全表校验）
