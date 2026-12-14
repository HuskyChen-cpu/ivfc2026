# LEAD S5 construction 类型 patch：让 25–50m 减速分支能触发

更新：2026-12-13  
来源：`PCLA/pcla_agents/transfuserv6/lead/expert/expert_base.py`（只读）、`experiments/ad_models/lead_construction_proxy.patch`。只读/CPU patch 校验；未跑 CARLA/GPU。  
结论先行：S5 的 `trafficcone01/02` + `streetbarrier` 不在 LEAD `distance_to_construction_site` 的原生类型里，导致 `distance_to_scenario_obstacle=inf`、25–50m 减速不触发。patch 把 S5 类型映射到 cone/warning 两类，保留原生类型和“两类都出现才返回距离”的规则；CPU/AST 校验通过。**只改 teacher fork，不改主 agent/官方 SDK。**

> **第 102 轮修正（2026-12-13）**：patch 只解决 distance 类型；目标速度受 `speed_limit` 分支影响。S5 城市 30/50 km/h 走 **25–40m → 6.75 m/s**，不是 10.0；10.0 只在 >25 m/s（>90 km/h）。运行时打印 `speed_limit`/distance/target speed，不要只检查是否等于 10。详见 `LEAD_TARGET_SPEED_BRANCH.md`。

---

## 1. 原逻辑

```python
if static.type_id == "static.prop.constructioncone":
    num_cones += 1
elif static.type_id == "static.prop.trafficwarning":
    num_warning_traffic_signs += 1
...
if num_cones > 0 and num_warning_traffic_signs > 0:
    return mean(distances)
return inf
```

S5 类型：

```text
static.prop.trafficcone01
static.prop.streetbarrier
```

都不匹配，所以返回 `inf`。

---

## 2. Patch

`lead_construction_proxy.patch`：

```python
if static.type_id in (
    "static.prop.constructioncone",
    "static.prop.trafficcone01",
    "static.prop.trafficcone02",
):
    num_cones += 1
elif static.type_id in (
    "static.prop.trafficwarning",
    "static.prop.streetbarrier",
):
    num_warning_traffic_signs += 1
```

- 保留 `constructioncone`/`trafficwarning`；
- 新增 `trafficcone01/02` 和 `streetbarrier`；
- 仍然是“cone 和 warning 都出现”才返回均值，否则 `inf`；
- 不改 prop 名字、不改 123D 标签、不改 BEV 语义。

---

## 3. CPU-only 校验

```text
OK: LEAD S5 construction-type proxy patch (CPU only).
  patch applies cleanly to expert_base.py; +7 lines
  S5: trafficcone01/02 -> cone; streetbarrier -> warning
  native constructioncone/trafficwarning preserved
  both classes required; only cone or only warning -> inf
  non-ConstructionObstacle scenario -> inf
  => teacher fork can trigger 25-50m slowdown; CARLA runtime still needed
```

测试：

- S5 cone+barrier 30/40m → 35m；
- `trafficcone02` 也支持；
- 原生 constructioncone+trafficwarning → 35m；
- 只有 cone / 只有 warning → `inf`；
- `InvadingTurn` 场景 → `inf`（该函数只处理 ConstructionObstacle/TwoWays）。

`patch -p1` 从 PCLA 根目录应用；测试在临时副本上执行，未修改 PCLA 工作树。

---

## 4. 集成边界

1. 只应用到 **LEAD teacher fork**；
2. 不修改主 agent、主训练、官方 SDK、评测代码；
3. 不修改 S5 route XML 的 prop 类型；
4. 不修改 `expert_py123d.py` 的 123D 映射；
5. 如果 BEV 语义也要 cone/barrier，另扩 `constants.CONSTRUCTION_MESHES`，不要混在本 patch；
6. 仍需 CARLA 打印 `distance_to_scenario_obstacle` / `target_speed` 确认 25–50m 触发。

---

## 5. 限制

- 这是 CPU 逻辑/patch 校验，不是 CARLA 运行时；
- 实际 `static_inside_bev` 过滤、`speed_limit`、actor 距离可能影响触发；
- 只解决 distance 类型窄判断，不解决 BEV 语义标签；
- 需要 teacher fork，不能进提交镜像。

---

## 6. 参考

- `PCLA/pcla_agents/transfuserv6/lead/expert/expert_base.py`
- `experiments/ad_models/lead_construction_proxy.patch`
- `experiments/ad_models/test_lead_construction_patch.py`
- `S5_CONSTRUCTION_PROXY.md`、`S5_PROP_TYPE_COMPAT.md`
