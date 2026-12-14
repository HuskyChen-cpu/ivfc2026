# S5 teacher patch 集成：distance + CONSTRUCTION_MESHES + target-speed 可共存

更新：2026-12-13  
来源：`lead_construction_proxy.patch`、`lead_construction_meshes.patch`、`PCLA/.../lead/expert/{expert.py,expert_base.py,config_expert.py}`。只读/CPU 校验；未跑 CARLA/GPU。  
结论先行：两个 patch 同时应用到 teacher fork 后，S5 `trafficcone01 + streetbarrier` 的 distance 为 35m，`CONSTRUCTION_MESHES` 为 5 类，目标速度分支在 50 km/h 下为 6.75、>25 m/s 下为 10.0、22 m/s 下为 7.5。三块逻辑兼容，可以一起做 S5 运行时验证。

---

## 1. 集成内容

| 文件 | Patch | 作用 |
|---|---|---|
| `expert/expert_base.py` | `lead_construction_proxy.patch` | S5 cone/barrier 计入 distance |
| `common/constants.py` | `lead_construction_meshes.patch` | S5 类型进入 `CONSTRUCTION_MESHES` |
| `expert/expert.py` | 无 patch（源码分支） | 25–40m/45m/50m 目标速度 |

两个 patch 都从 PCLA 根目录 `patch -p1` 应用；测试在临时副本上执行，未修改 PCLA 工作树。

---

## 2. CPU-only 校验

```text
OK: LEAD S5 teacher patch integration (CPU only).
  distance: S5 cone+barrier 30/40m -> 35m; only one class -> inf
  meshes: native + trafficcone01/02 + streetbarrier (5 types)
  target: 50 km/h + 35m -> 6.75; 30 m/s -> 10.0; 22 m/s -> 7.5
  => three patches are compatible; CARLA runtime still needed
```

测试覆盖：

- `distance_to_construction_site` 用 S5 cone+barrier → 35m；
- 只有 cone / 只有 barrier → `inf`；
- `CONSTRUCTION_MESHES` 精确 5 类；
- 目标速度：城市 50 km/h → 6.75；高速 30 m/s → 10.0；22 m/s → 7.5；
- 50 km/h + 45m → 不触发（else 窗口 25–40m）。

测试：`experiments/ad_models/test_s5_teacher_patch_integration.py`。

---

## 3. CARLA 运行时验证顺序

1. 复制 PCLA teacher fork 到隔离目录；
2. 应用两个 patch；
3. 跑 S5-0004（obstacle=left，`InvadingTurn`）和 S5-0007（obstacle=right，`ConstructionObstacle`）；
4. 打印：
   - `current_active_scenario_type`
   - `distance_to_scenario_obstacle`
   - `speed_limit`
   - `target_speed`
5. 预期：
   - distance 在 25–40m 内时，城市 30/50 km/h target=6.75；
   - 高速 >25 m/s 才可能 10.0；
   - route 被平移 + 绕行，而不是停车；
6. 可视化确认 S5 cone/barrier 的 `ConeAndTrafficWarning` 语义标签。

---

## 4. 限制

- CPU 逻辑/patch 集成，不是 CARLA 运行时；
- 实际 `static_inside_bev`、`speed_limit`、actor 距离可能影响触发；
- 语义增强还依赖 `semantics_camera_pc_all`/`bounding_boxes` 是否包含 S5 actor；
- 需要 teacher fork，不能进提交镜像；
- 不改主 agent/官方 SDK/route XML/123D 标签。

---

## 5. 参考

- `experiments/ad_models/lead_construction_proxy.patch`
- `experiments/ad_models/lead_construction_meshes.patch`
- `experiments/ad_models/test_s5_teacher_patch_integration.py`
- `LEAD_CONSTRUCTION_PATCH.md`、`LEAD_CONSTRUCTION_MESHES_PATCH.md`、`LEAD_TARGET_SPEED_BRANCH.md`
