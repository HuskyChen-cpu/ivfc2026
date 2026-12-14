# B2D-Plan StopSign skip patch：避免 StopSign 被当 crosswalk

更新：2026-12-14  
来源：`repos/ad_models/bench2drive_plan/map_processing.py`、`patches/stopsign_skip.patch`、Town03/04/05/06/07/10HD/15 map trigger 扫描。只读/CPU；未跑 MapStore/CARLA/GPU。  
结论先行：B2D-Plan 的 `MapStore.process_map_logic` 把**所有非 TrafficLight Trigger_Volumes** 当 crosswalk；抽样的 9 个 town 中有 7 个含 StopSign，因此会产生伪 crosswalk。提议的一行 patch 把 StopSign 也排除：

```python
- if single_lane['Type'] != 'TrafficLight':
+ if single_lane['Type'] not in ('TrafficLight', 'StopSign'):
```

这是**本地研究快照的 patch**，未改上游/官方评测；只做静态/布尔校验，未执行 shapely/scipy MapStore。

---

## 1. 行为变化

| Trigger `Type` | 原代码 | patched |
|---|---|---|
| `TrafficLight` | 跳过 | 跳过 |
| `StopSign` | **当 crosswalk 建 `crs_info`** | **跳过** |
| `Crosswalk` / 其他非 traffic 类型 | 当 crosswalk | 仍当 crosswalk |

- 36 个 Town10HD trigger 中 3 个 StopSign 不再进入 `crs_info`；
- Town03 20、Town04 8、Town05 33、Town06 1、Town07 19、Town15 7 同理；
- 真正的 crosswalk 类型（若存在）仍保留原逻辑。

---

## 2. Patch 文件

`repos/ad_models/bench2drive_plan/patches/stopsign_skip.patch`：

```diff
--- a/map_processing.py
+++ b/map_processing.py
@@ -130,7 +130,7 @@
                         self.lane_info[road_id, lane_id] = [center_ls, lbound_ls, rbound_ls]
                     else:
                         for sec_id, single_lane in enumerate(volume):
-                            if single_lane['Type'] != 'TrafficLight':
+                            if single_lane['Type'] not in ('TrafficLight', 'StopSign'):
                                 crs_points = [(point[0], -point[1]) for point in single_lane['Points']]
                                 self.crs_info[road_id, lane_id, sec_id] = Polygon(crs_points)
```

未 apply 到 `repos/ad_models/bench2drive_plan/map_processing.py` 原文件；official 代码不动。

---

## 3. 风险/边界

- 跳过 StopSign 会**丢失 StopSign 位置**；如果下游需要 stop sign，应另建 `stop_sign_info` 层，而不是塞进 `crs_info`；
- 其他非 TrafficLight/StopSign 类型是否真的是 crosswalk，未逐 town 验证；
- Town11/12/13 未采样；
- 未执行 MapStore/raster，伪 crosswalk 的实际影响未量化；
- 仍需 patch 上游或运行时 wrapper；本 patch 只是研究建议。

---

## 4. CPU-only 校验

```text
OK: B2D-Plan StopSign skip patch (CPU only).
  old: if Type != 'TrafficLight' -> StopSign becomes crosswalk
  new: if Type not in ('TrafficLight','StopSign') -> StopSign skipped
  Crosswalk/other non-traffic types still handled
  static text/boolean check only; no MapStore execution
```

测试：`experiments/ad_models/test_b2dplan_stopsign_patch.py`。  
Patch：`repos/ad_models/bench2drive_plan/patches/stopsign_skip.patch`。

---

## 5. 证明了什么 / 没证明什么

### 证明

- 原条件会把 StopSign 当 crosswalk；
- patched 条件跳过 StopSign，保留其他非 traffic 类型；
- patch 文本与本地源码条件匹配。

### 没证明

- patched MapStore 实际运行；
- StopSign 被跳过后的 raster/规划效果；
- 真正 crosswalk 类型在各 town 的分布；
- 其他 3 个 towns；
- license/上游接受度。

---

## 6. 参考

- `repos/ad_models/bench2drive_plan/map_processing.py`
- `repos/ad_models/bench2drive_plan/patches/stopsign_skip.patch`
- `experiments/ad_models/test_b2dplan_stopsign_patch.py`
- `B2D_MAP_TOWN_VARIANTS.md`、`B2DPLAN_MAPSTORE_COMPAT.md`
