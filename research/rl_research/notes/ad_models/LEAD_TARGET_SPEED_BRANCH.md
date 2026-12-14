# LEAD S5 target-speed 分支：S5 城市限速下是 6.75 m/s，不是 10.0

更新：2026-12-13  
来源：`PCLA/pcla_agents/transfuserv6/lead/expert/{expert.py,expert_base.py,config_expert.py}`。只读/CPU 校验；未跑 CARLA/GPU。  
结论先行：S5 construction patch 让 `distance_to_scenario_obstacle` 变成有限值，但 **目标速度取决于 `speed_limit`**。LEAD 的 `speed_limit` 是 **m/s**（CARLA `get_speed_limit()` 的 km/h 除以 3.6）。S5 城市场景 30/50 km/h = 8.33/13.89 m/s，走的是 **else 分支：25–40m → 6.75 m/s**，不是 10.0。**10.0 m/s 只在 `speed_limit > 25 m/s`（>90 km/h）时出现**。

---

## 1. 单位

`expert_base.py`：

```python
ret = self.ego_vehicle.get_speed_limit()  # CARLA km/h
ret /= 3.6                                 # -> m/s
```

`max_speed_limit_route()` 也是 `max(speed_limits) / 3.6`。所以 `self.speed_limit` 单位是 **m/s**。

`config_expert.py`：

```python
min_target_speed_limit = 6.75  # m/s
```

---

## 2. 三个分支

`expert.py` 的 `ConstructionObstacle`/`Accident` 分支：

| `speed_limit` | 距离窗口 | target speed |
|---|---|---:|
| **> 25 m/s**（>90 km/h） | 25 < d < 50 | **10.0 m/s** |
| **> 20 m/s**（>72 km/h） | 25 < d < 45 | **7.5 m/s** |
| **else**（≤20 m/s，城市 30/50 km/h） | 25 < d < 40 | **6.75 m/s** |

- 50 km/h = 13.89 m/s → else → 25–40m → 6.75；
- 30 km/h = 8.33 m/s → else → 25–40m → 6.75；
- 90 km/h = 25 m/s 不满足 `>25`，也不满足 `>20`？25 > 20，所以走 7.5 分支；只有 **>90 km/h** 才是 10.0。

---

## 3. 对 S5 的影响

- 之前“35m → target 10”的 CPU 测试假设 `speed_limit=50` **m/s**（180 km/h），不是 S5 城市限速；
- S5 城市场景应预期 **6.75 m/s**；
- 如果 `distance_to_scenario_obstacle` 初始是 49.7m（S5-0017），在 50 km/h 下 **不在 25–40m 窗口**；ego 继续接近到 <40m 才会触发 6.75 减速；
- 运行时必须打印 `speed_limit`、`distance_to_scenario_obstacle`、`target_speed`，不能只检查“是否等于 10”；
- 类型 patch 仍然必要：没有 patch，distance=`inf`，任何分支都不触发。

---

## 4. CPU-only 校验

```text
OK: LEAD S5 target-speed branch check (CPU only).
  speed_limit is m/s (get_speed_limit km/h / 3.6)
  >25 m/s: 25-50m -> 10.0; >20 m/s: 25-45m -> 7.5
  urban 30/50 km/h: 25-40m -> 6.75 (min_target_speed_limit)
  S5 50 km/h + 35m -> 6.75, not 10.0
  => runtime must print speed_limit/distance/target_speed; 10.0 is highway-only
```

测试覆盖：

- 30/50 km/h + 35m → 6.75；
- 50 km/h + 45m/25m/40m → 不触发（开区间/超出 40m）；
- 30 m/s + 35m → 10.0；55m/25m/50m → 不触发；
- 22 m/s + 35m → 7.5；46m → 不触发。

测试：`experiments/ad_models/test_lead_target_speed_branch.py`。

---

## 5. 限制

- 只读/CPU 逻辑，不是 CARLA 运行时；
- 实际 S5 场景的 `speed_limit` 由 CARLA 路标/landmark 决定，可能随路段变化；
- 25–40m 窗口意味着“接近到 40m 内才减速”，不是一进入 50m 就减速；
- 仍需 CARLA 打印 distance/target speed 确认。

---

## 6. 参考

- `PCLA/pcla_agents/transfuserv6/lead/expert/expert.py`
- `PCLA/pcla_agents/transfuserv6/lead/expert/expert_base.py`
- `PCLA/pcla_agents/transfuserv6/lead/expert/config_expert.py`
- `LEAD_CONSTRUCTION_PATCH.md`、`S5_CONSTRUCTION_PROXY.md`
