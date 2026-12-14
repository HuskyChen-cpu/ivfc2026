# B2D map variants：Town02/03/07/10HD，StopSign 不是 Town10HD 特例

更新：2026-12-14  
来源：Town02/Town03/Town04/Town05/Town06/Town07/Town10HD/Town15 map（仅 /tmp，不提交）；B2D-Plan `map_processing.py`。只读/CPU；未跑 MapStore/CARLA/GPU。  
结论先行：抽样的 Town02/Town03/Town04/Town05/Town06/Town07/Town10HD/Town15 的 `arr` schema 与 Town01 一致（object array、`[road_id, dict]`、lane segments `Points/Type/Topology`、每 lane 有 Center）。0.0.4 继续去重：Town02 **421→348（−17.3%）** / **247,494→175,306（−29.2%）**；Town10HD **859→758（−11.8%）** / **414,884→357,313（−13.9%）**。**StopSign Trigger_Volumes 不是 Town10HD 特例：Town05 33、Town03 20、Town07 19、Town04 8、Town15 7、Town10HD 3、Town06 1**；B2D-Plan 的 `if Type != 'TrafficLight'` 分支会把这些 StopSign 当 crosswalk 建 `crs_info`，**语义上很可能是错的**。这是目前最具体的 B2D-Plan map 兼容性风险。

---

## 1. 结构

| 项 | Town02 | Town10HD | Town03（0.0.4） | Town07（0.0.4） |
|---|---:|---:|---:|---:|
| `arr` items | 68 | 88 | 248 | 228 |
| lane entries | 88 | 168 | 400 | 280 |
| lane keys | `-1/1` | `-2/-1/1/2/4/5` | – | – |
| Trigger_Volumes | 24×TrafficLight | **15×TrafficLight + 3×StopSign** | **38×TrafficLight + 20×StopSign** | **17×TrafficLight + 19×StopSign** |
| lanes without Center | 0 | 0 | 0 | 0 |
| missing Points/Topology | 0 | 0 | 0 | 0 |
| coord z | 0.0 | 0.0 | 0.0 | 0.0 |

额外 0.0.4 抽样：

- **Town04**：242 items/463 lanes；**43 TrafficLight + 8 StopSign**；1,886 segments / 2,017,612 points；
- **Town05**：259 items/486 lanes；**54 TrafficLight + 33 StopSign**；2,219 segments / 1,436,254 points；
- **Town06**：160 items/438 lanes；**19 TrafficLight + 1 StopSign**；1,907 segments / 1,571,812 points；
- **Town15**：549 items/744 lanes；**25 TrafficLight + 7 StopSign**；3,475 segments / 3,260,005 points；
- 四者都无 missing Center/Points/Topology。

Town10HD 的 lane segment 类型更多：

- `Center`、`NONE`、`Broken`、`Solid`、`SolidSolid`；
- Town02 只有 `Center`、`NONE`、`Broken`；
- parser 只把 `Type == 'Center'` 当中心线，其余按 boundary 处理；`Solid/SolidSolid` 是边界类型，符合预期。

---

## 2. 0.0.4 去重

| Town | segments base→0.0.4 | points base→0.0.4 |
|---|---:|---:|
| Town02 | **421→348（−17.3%）** | **247,494→175,306（−29.2%）** |
| Town10HD | **859→758（−11.8%）** | **414,884→357,313（−13.9%）** |
| Town01（第 139 轮） | 563→455（−19.2%） | 587,574→384,477（−34.6%） |

去重不是 Town01 特例；三个抽样 town 都有。base 仍应 `legacy_repairs=True`，0.0.4 大概率不需要。

---

## 3. StopSign Trigger_Volumes 兼容性问题

B2D-Plan `MapStore.process_map_logic`：

```python
if lane_id != 'Trigger_Volumes':
    ... lane ...
else:
    for sec_id, single_lane in enumerate(volume):
        if single_lane['Type'] != 'TrafficLight':
            crs_points = [(point[0], -point[1]) for point in single_lane['Points']]
            self.crs_info[road_id, lane_id, sec_id] = Polygon(crs_points)
```

Town10HD/Town03/Town07 的 `Trigger_Volumes`：

| Town | TrafficLight | StopSign |
|---|---:|---:|
| Town03 | 38 | **20** |
| Town04 | 43 | **8** |
| Town05 | 54 | **33** |
| Town06 | 19 | **1** |
| Town07 | 17 | **19** |
| Town10HD | 15 | **3** |
| Town15 | 25 | **7** |

- TrafficLight → 被跳过；
- **StopSign → 进入 `crs_info`，被当作 crosswalk polygon**。

风险：

- crosswalk 特征会在 StopSign 位置多出伪 crosswalk（Town03 20 个、Town07 19 个、Town10HD 3 个）；
- 下游 raster/feature 可能把 StopSign 当人行横道，影响规划/可视化；
- 这不是崩溃，而是**语义错误**，更难发现；
- 需要实际跑 MapStore/raster 确认影响范围，或 patch `Type == 'StopSign'` 分支。

Town01/Town02 抽样的 triggers 都是 TrafficLight；Town03/04/05/06/07/10HD/15 都有 StopSign，**不是 Town10HD 特例**。Town11/Town12/Town13 未采样；仍需逐项检查。  
已给出本地 patch 建议：`if single_lane['Type'] not in ('TrafficLight', 'StopSign')`，见 `B2DPLAN_STOPSIGN_PATCH.md`（未 apply 到上游）。

---

## 4. CPU-only 校验

```text
OK: B2D map Town02/03/04/05/06/07/10HD/15 variants (CPU only).
  Town02: 68 items/88 lanes/24 TrafficLight triggers
  Town10HD: 88 items/168 lanes/15 TrafficLight + 3 StopSign triggers
  Town03:20, Town04:8, Town05:33, Town06:1, Town07:19, Town15:7 StopSign
  7/9 sampled towns have StopSign; B2D-Plan treats them as crosswalks
  no MapStore execution; StopSign semantic impact unverified
```

事实文件：`experiments/ad_models/b2d_map_town_variants.json`。  
测试：`experiments/ad_models/test_b2d_map_town_variants.py`。

---

## 5. 证明了什么 / 没证明什么

### 证明

- Town02/Town10HD 的 `arr` 结构与 Town01 一致；
- 0.0.4 在 Town02/Town10HD 都有 segments/points 去重；
- Town10HD 有 15 TrafficLight + 3 StopSign triggers；
- B2D-Plan 会把非 TrafficLight trigger 当 crosswalk。

### 没证明

- 其他 9 towns 的 trigger 类型/数量；
- StopSign 伪 crosswalk 对 raster/规划的实际影响；
- MapStore 完整几何组装；
- CARLA 坐标/地图一致性；
- license。

---

## 6. 参考

- <https://huggingface.co/datasets/rethinklab/Bench2Drive-Map>
- <https://huggingface.co/datasets/rethinklab/Bench2Drive-Map-V0.0.4>
- `experiments/ad_models/b2d_map_town_variants.json`
- `experiments/ad_models/test_b2d_map_town_variants.py`
- `B2D_MAP_ARR_SCHEMA.md`、`B2DPLAN_MAPSTORE_COMPAT.md`
- `repos/ad_models/bench2drive_plan/map_processing.py`
