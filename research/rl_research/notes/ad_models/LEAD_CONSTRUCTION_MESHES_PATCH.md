# LEAD S5 CONSTRUCTION_MESHES patch：让锥桶/护栏进入语义增强

更新：2026-12-13  
来源：`PCLA/pcla_agents/transfuserv6/lead/common/constants.py`、`expert/expert_data.py`。只读/CPU patch 校验；未跑 CARLA/GPU。  
结论先行：S5 的 `trafficcone01/02` + `streetbarrier` 不在 LEAD `CONSTRUCTION_MESHES`，因此不会进入 `ConeAndTrafficWarning` 语义分割增强。patch 把 S5 类型加入集合，保留原生 `constructioncone`/`trafficwarning`，其他 mesh 集合不变；CPU/AST 校验通过。**只改 teacher fork。**

---

## 1. 原逻辑

`common/constants.py`：

```python
CONSTRUCTION_MESHES = {"static.prop.constructioncone", "static.prop.trafficwarning"}
```

`expert/expert_data.py`：

```python
construction_meshes_id_map = match_unreal_engine_ids_to_carla_bounding_boxes_ids(
    self.ego_matrix,
    CarlaSemanticSegmentationClass.Dynamic,
    [
        box
        for box in input_data["bounding_boxes"]
        if box.get("type_id") in constants.CONSTRUCTION_MESHES
    ],
    input_data["semantics_camera_pc_all"],
)
```

S5 类型不在集合里，语义增强不会给它们打 `ConeAndTrafficWarning` 标签。

---

## 2. Patch

`lead_construction_meshes.patch`：

```python
CONSTRUCTION_MESHES = {
    "static.prop.constructioncone",
    "static.prop.trafficwarning",
    "static.prop.trafficcone01",
    "static.prop.trafficcone02",
    "static.prop.streetbarrier",
}
```

- 保留原生两类；
- 新增 S5 cone/barrier；
- `EMERGENCY_MESHES`/`BIKER_MESHES` 不变；
- 不改 prop 名字/123D 标签/route XML。

---

## 3. CPU-only 校验

```text
OK: LEAD S5 CONSTRUCTION_MESHES patch (CPU only).
  patch applies cleanly to common/constants.py; +6 lines
  CONSTRUCTION_MESHES = native + trafficcone01/02 + streetbarrier
  EMERGENCY_MESHES / BIKER_MESHES unchanged
  expert_data.py still uses constants.CONSTRUCTION_MESHES
  => S5 props can enter ConeAndTrafficWarning semantics; CARLA runtime still needed
```

测试：

- patch 干净应用，+6 行；
- `CONSTRUCTION_MESHES` 集合精确匹配 5 类；
- `EMERGENCY_MESHES`/`BIKER_MESHES` 与原文一致；
- `expert_data.py` 仍然消费 `constants.CONSTRUCTION_MESHES`。

`patch -p1` 从 PCLA 根目录应用；测试在临时副本上执行，未修改 PCLA 工作树。

---

## 4. 与 distance patch 的关系

| Patch | 解决问题 | 不解决 |
|---|---|---|
| `lead_construction_proxy.patch` | `distance_to_construction_site` 类型窄判断 → 25–40m 减速 | BEV 语义标签 |
| `lead_construction_meshes.patch` | `ConeAndTrafficWarning` 语义增强 | 距离/减速 |
| `LEAD_TARGET_SPEED_BRANCH.md` | 目标速度分支（城市 6.75） | 类型/语义 |

三者独立；建议 teacher fork 同时应用两个 patch，但分别验证。

---

## 5. 限制

- CPU/AST 校验，不是 CARLA 运行时；
- 语义增强还依赖 `semantics_camera_pc_all`/`bounding_boxes` 是否包含 S5 actor；
- 实际标签效果需 CARLA 可视化确认；
- 不改 123D 标签（`expert_py123d.py` 已含 S5 类型）；
- 需要 teacher fork，不能进提交镜像。

---

## 6. 参考

- `PCLA/pcla_agents/transfuserv6/lead/common/constants.py`
- `PCLA/pcla_agents/transfuserv6/lead/expert/expert_data.py`
- `experiments/ad_models/lead_construction_meshes.patch`
- `experiments/ad_models/test_lead_construction_meshes_patch.py`
- `S5_PROP_TYPE_COMPAT.md`、`LEAD_CONSTRUCTION_PATCH.md`
