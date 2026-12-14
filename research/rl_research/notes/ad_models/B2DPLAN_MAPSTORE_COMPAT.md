# B2D-Plan MapStore × B2D map `arr`：schema 兼容（Town01）

更新：2026-12-14  
来源：`repos/ad_models/bench2drive_plan/map_processing.py`（Bench2Drive-Plan `MapStore.process_map_logic`）、Town01 base/0.0.4 map 的 `arr`。只读/CPU；未跑 MapStore、未跑 CARLA/GPU。  
结论先行：B2D-Plan 的 map parser 假设与实际 Town01 `arr` **schema 级兼容**：`data['arr']` 的 item 是 `[road_id, dict]`；lane volume 是 segment list，每个 segment 有 `Points/Type/Topology`；每个 lane 至少有一个 `Center`；`Trigger_Volumes` 都是 `TrafficLight`，parser 会跳过。base 和 0.0.4 Town01 都通过。未执行 `MapStore.from_npz` 的 shapely/scipy 几何组装，其他 towns 未逐项验证。

---

## 1. Parser 假设

`MapStore.process_map_logic`：

```python
with np.load(self.map_file_path, allow_pickle=True) as data:
    arr_data = data['arr']
    for item in arr_data:
        for lane_id, volume in item[1].items():
            if lane_id != 'Trigger_Volumes':
                for single_lane in volume:
                    for point in single_lane['Points']:
                        points.append((point[0][0], -point[0][1]))
                    if single_lane['Type'] == 'Center': ...
                    if 'Topology' in single_lane: ...
            else:
                for single_lane in volume:
                    if single_lane['Type'] != 'TrafficLight':
                        ... crosswalk ...
```

关键假设：

1. `arr` item = `[road_id, value_dict]`；
2. lane volume = list of segment dict；
3. segment 有 `Points`、`Type`、`Topology`；
4. 每个 lane 至少有一个 `Center`（否则 `continue`）；
5. `Trigger_Volumes` 元素有 `Type`；非 `TrafficLight` 才当 crosswalk；
6. 坐标 y 取反（`-point[0][1]`）。

---

## 2. 实际 Town01 校验

| 项 | base | 0.0.4 |
|---|---:|---:|
| `arr` items | 98 | 98 |
| lane entries | 124 | 124 |
| lane keys `-1/1` | 62/62 | 62/62 |
| Trigger_Volumes | 36 | 36 |
| lanes without Center | **0** | **0** |
| segments missing Topology | **0** | **0** |
| segments missing Points | **0** | **0** |
| type combos | 95×Broken+Center+NONE，29×Center+NONE | 同左 |
| trigger types | 36×TrafficLight | 36×TrafficLight |

因此：

- parser 的 `single_lane['Points']/['Type']/['Topology']` 不会 KeyError；
- 每个 lane 都有 Center，不会全部被 `continue`；
- 36 个 Trigger_Volumes 都是 TrafficLight，parser 会走 `else` 的 `if Type != 'TrafficLight'` 分支并跳过，不会误当 crosswalk；
- negative-y 变换与 map 的 y 范围（−4.05…332.61）兼容。

---

## 3. 边界

- 只验证 **Town01** base/0.0.4；
- 没有执行 `MapStore.from_npz` 的 shapely/scipy 几何组装、merge/boundary 分类；
- 其他 11 towns 可能有不同 lane/trigger 数量，但格式应一致；
- B2D-Plan 代码是 **CC BY-NC-ND 4.0**，maps license 未声明；只做研究/评测参考；
- 未跑 CARLA/GPU。

---

### 3.1 Town10HD StopSign 风险

Town01/Town02 的 Trigger_Volumes 都是 TrafficLight；**Town10HD 有 15 TrafficLight + 3 StopSign**。`MapStore.process_map_logic` 的 `else` 分支把任何 `Type != 'TrafficLight'` 的 trigger 当 crosswalk：

- 3 个 StopSign 会进入 `crs_info`，变成伪 crosswalk polygon；
- 不是崩溃，而是语义错误；下游 raster/feature 可能把 StopSign 当人行横道；
- 需要实际 MapStore/raster 验证，或 patch `Type == 'StopSign'` 分支；
- 其他 towns 可能也有 StopSign。详见 `B2D_MAP_TOWN_VARIANTS.md`；
- 已给出本地一行 patch 建议：`if single_lane['Type'] not in ('TrafficLight', 'StopSign')`，见 `B2DPLAN_STOPSIGN_PATCH.md`。

## 4. CPU-only 校验

```text
OK: Bench2Drive-Plan MapStore x B2D map arr (CPU only).
  Town01 base/0.0.4: 98 items, 124 lane entries, 36 trigger volumes
  all lanes have Center; no missing Points/Topology
  trigger volumes are TrafficLight -> parser skips
  parser uses data['arr'], negative-y, Type/Topology; schema matches
  MapStore assembly not executed; Town01 only
```

事实文件：`experiments/ad_models/b2dplan_mapstore_compat.json`。  
Parser 快照：`repos/ad_models/bench2drive_plan/map_processing.py`。  
测试：`experiments/ad_models/test_b2dplan_mapstore_compat.py`。

---

## 5. 证明了什么 / 没证明什么

### 证明

- Town01 base/0.0.4 的 `arr` 满足 B2D-Plan parser 的字段假设；
- 所有 lane 有 Center，Points/Topology 无缺失；
- Trigger_Volumes 都是 TrafficLight，parser 会跳过；
- negative-y 与坐标范围兼容。

### 没证明

- 其他 11 towns 的 schema/数量；
- shapely/scipy 几何组装能跑通；
- map cache/速度限制/crosswalk 语义正确；
- CARLA 0.9.15 中的 map 坐标一致性；
- license。

---

## 6. 参考

- <https://github.com/chtholly3/Bench2Drive-Plan>
- `repos/ad_models/bench2drive_plan/map_processing.py`
- `experiments/ad_models/b2dplan_mapstore_compat.json`
- `experiments/ad_models/test_b2dplan_mapstore_compat.py`
- `B2D_MAP_ARR_SCHEMA.md`、`BENCH2DRIVE_PLAN_NOTE.md`
