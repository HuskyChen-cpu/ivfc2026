# S5 construction 类型代理：距离/减速逻辑可用，但仍需 CARLA 验证

更新：2026-12-12  
来源：`PCLA/pcla_agents/transfuserv6/lead/expert/expert_base.py`、`expert.py`、7 条 S5 `runtime_route.xml`。只读/CPU 计算；未跑 CARLA/GPU。  
结论先行：S5 的 `static.prop.trafficcone01` + `static.prop.streetbarrier` 只要在 teacher fork 的 `distance_to_construction_site()` 里按 cone/warning 两类计入，就能让 `distance_to_scenario_obstacle` 从 `inf` 变成有效距离，25–50m 减速分支会触发。**不需要改 prop 名字，也不应改 123D 标签**；但这是 CPU 逻辑验证，仍需 CARLA 确认实际 actor 距离和触发。

> **第 102 轮修正（2026-12-13）**：目标速度取决于 `speed_limit`（m/s）。S5 城市 30/50 km/h = 8.33/13.89 m/s，走 **else 分支：25–40m → 6.75 m/s**，不是 10.0；**10.0 只在 >25 m/s（>90 km/h）出现**。运行时必须打印 `speed_limit`/distance/target speed。详见 `LEAD_TARGET_SPEED_BRANCH.md`。

---

## 1. 类型映射

S5：

```text
static.prop.trafficcone01   -> cone
static.prop.streetbarrier    -> warning
```

LEAD 原生：

```text
static.prop.constructioncone -> cone
static.prop.trafficwarning   -> warning
```

代理集合：

```python
CONE_TYPES = {
    "static.prop.constructioncone",
    "static.prop.trafficcone01",
    "static.prop.trafficcone02",
}
WARNING_TYPES = {
    "static.prop.trafficwarning",
    "static.prop.streetbarrier",
}
```

`distance_to_construction_site()`：

```python
cones = [d for t, d in zip(types, distances) if t in CONE_TYPES]
warnings = [d for t, d in zip(types, distances) if t in WARNING_TYPES]
if cones and warnings:
    return mean(cones + warnings)
return inf
```

---

## 2. 减速逻辑

LEAD：

```python
if speed_limit > 25:
    if 25 < distance_to_scenario_obstacle < 50:
        target_speed = min(target_speed, 10.0)
```

CPU-only 校验：

```text
OK: S5 construction proxy (CPU only).
  S5 types: trafficcone01 + streetbarrier
  mean 35m -> speed_limit 50 -> target 10
  only cones -> inf -> no slowdown
  20m/60m/25m/50m outside open interval (25,50) -> no slowdown
  => teacher-side type mapping is sufficient for distance/slowdown; CARLA still needed
```

- 35m 在 (25,50) 内，target speed 10；
- 20m/60m/25m/50m 不触发；
- 只有 cone 或只有 warning -> `inf` -> 不减速。

---

## 3. 集成建议

1. 只在 **LEAD teacher fork** 的 `distance_to_construction_site()` 加 S5 类型；
2. 不要改 S5 prop 的 `model` 名字；
3. 不要改 `expert_py123d.py` 的 123D 映射（`trafficcone01`/`streetbarrier` 已有标签）；
4. 不要改主 agent/官方 SDK；
5. 仍要用 CARLA 打印 `distance_to_scenario_obstacle` 和 `target_speed` 确认触发；
6. 如果 BEV 语义也需要 cone/warning，再单独扩 `CONSTRUCTION_MESHES`，不要混在距离 patch 里。

---

## 4. 限制

- 这是 CPU 逻辑验证，不是 CARLA 运行时；
- 实际 S5 actor 距离、`static_inside_bev` 过滤、`speed_limit` 可能影响触发；
- 只解决 `distance_to_construction_site` 的类型窄判断，不解决 123D/BEV 语义标签；
- 需要 teacher fork，不能进提交镜像。

---

## 5. 参考

- `PCLA/pcla_agents/transfuserv6/lead/expert/expert_base.py`
- `PCLA/pcla_agents/transfuserv6/lead/expert/expert.py`
- `PCLA/pcla_agents/transfuserv6/lead/expert/expert_py123d.py`
- `experiments/ad_models/test_s5_construction_proxy.py`
- `S5_PROP_TYPE_COMPAT.md`、`S5_RUNTIME_ROUTE_BRIDGE.md`
