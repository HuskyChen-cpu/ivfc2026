# B2D map `arr` schema：object (98,2)，0.0.4 去重约 19% segments / 35% points

更新：2026-12-14  
来源：`rethinklab/Bench2Drive-Map/Town01_HD_map.npz`、`rethinklab/Bench2Drive-Map-V0.0.4/Town01_HD_map.npz`（仅下载 Town01 做 CPU schema 检查，**不提交地图文件**）；DriveTransformer/Orion-Lite/Bench2Drive-Plan loader。未跑 CARLA/GPU。  
结论先行：B2D map NPZ 的 `arr` 是 **object dtype、shape (98,2)** 的数组；`dict(arr)` 的 key 是 lane ID（0–355，不连续），value 是 `{-1: [...], 1: [...], 'Trigger_Volumes': [...]}`。每个 lane segment 有 `Points`（`((x,y,z),(roll,pitch,yaw))`）、`Type`、`Color`、`Topology`。Town01 的 0.0.4 比 base **segments 563→455（−19.2%）**、**points 587,574→384,477（−34.6%）**，lane ID/坐标范围不变， **TrafficLight 数量不变**；这与 0.0.4 “duplicate lane points fixed” 一致。base 仍应开 `legacy_repairs=True`；0.0.4 大概率不需要，但应由代码按版本处理。

---

## 1. 文件与范围

| 文件 | 大小 | SHA-256 前缀 |
|---|---:|---|
| base `Town01_HD_map.npz` | 7,613,637 B | `a9c5b76c…` |
| 0.0.4 `Town01_HD_map.npz` | 5,124,306 B | `cff69355…` |

- 只下载 Town01（5.1/7.6 MB）到 `/tmp` 做 schema 检查；
- **未提交地图文件**，未下载完整 12 towns；
- Town13 仍是 ZIP64（见 `B2D_MAP_NPZ_FORMAT.md`）。

---

## 2. `arr` schema

```text
np.load(path, allow_pickle=True)['arr']
  dtype = object
  shape = (98, 2)
  dict(arr) -> {lane_id: value_dict}
  lane_id range = 0..355 (98 lanes, not contiguous)
  value_dict keys:
    -1              -> list of lane segments
    1               -> list of lane segments
    Trigger_Volumes -> list of trigger volumes
  lane segment keys:
    Points, Type, Color, Topology
  point format:
    ((x, y, z), (roll, pitch, yaw))
```

Town01 坐标范围（base 与 0.0.4 相同）：

- x: `-4.0599 … 398.3811`
- y: `-4.0500 … 332.6100`
- z: `0.0 … 0.0`

`dict(np.load(...)['arr'])` 可用；Bench2Drive-Plan 直接 `for item in data['arr']`，也兼容。

---

## 3. base vs 0.0.4（Town01）

| 指标 | base | 0.0.4 | 变化 |
|---|---:|---:|---:|
| lanes | 98 | 98 | 0 |
| lane ID range | 0–355 | 0–355 | 相同 |
| segments | **563** | **455** | **−108 / −19.2%** |
| points | **587,574** | **384,477** | **−203,097 / −34.6%** |
| NONE | 220 | 184 | −36 |
| Center | 160 | 124 | −36 |
| Broken | 147 | 111 | −36 |
| TrafficLight | 36 | 36 | 0 |

解释：

- 0.0.4 删除了重复/重叠 lane polyline（README 说 duplicate lane points 已修）；
- NONE/Center/Broken 各少 36，TrafficLight 不变，说明去重主要影响普通车道段，不是红绿灯；
- lane ID 集合与坐标范围不变，说明不是换地图，而是同一地图的几何清理；
- base 的 563 segments 需要 `legacy_repairs=True`（Bench2Drive-Plan 的默认旧数据路径）；0.0.4 应该不需要，但代码仍应按版本/参数决定。

### 3.1 Town02/Town10HD 扩展

- Town02：68 items/88 lane entries/24 TrafficLight triggers；0.0.4 segments 421→348（−17.3%）、points 247,494→175,306（−29.2%）；
- Town10HD：88 items/168 lane entries，lane keys `-2/-1/1/2/4/5`；0.0.4 859→758（−11.8%）、414,884→357,313（−13.9%）；
- **Town10HD 有 15 TrafficLight + 3 StopSign triggers**；
- 三个抽样 town 都有 Center、无 missing Points/Topology；
- 详见 `B2D_MAP_TOWN_VARIANTS.md`。

---

## 4. CPU-only 校验

```text
OK: B2D map arr schema (CPU only, Town01).
  arr: object (98, 2); dict keys are lane IDs 0..355
  value keys: -1, 1, Trigger_Volumes; segment keys: Points/Type/Color/Topology
  base 563 segments / 587,574 points
  0.0.4 455 segments / 384,477 points (-19.2% / -34.6%)
  lane IDs/coord range unchanged; 0.0.4 dedup confirmed
```

事实文件：`experiments/ad_models/b2d_map_arr_schema.json`。  
测试：`experiments/ad_models/test_b2d_map_arr_schema.py`。

---

## 5. 证明了什么 / 没证明什么

### 证明

- Town01 `arr` 是 object (98,2)，`dict(arr)` 可用；
- lane ID 0–355、value keys `-1/1/Trigger_Volumes`、segment keys；
- 0.0.4 比 base 少 19.2% segments / 34.6% points；
- lane ID/坐标范围/TrafficLight 数量不变；
- base 与 0.0.4 的 loader 契约一致。

### 没证明

- 其他 11 towns 的 schema/数量完全一致；
- `arr` 的所有字段语义（Topology/Color/Type 的完整取值）；
- 0.0.4 在所有 towns 上都不需要 `legacy_repairs`；
- map 与 CARLA 0.9.15 的坐标/比例一致性；
- map license；
- 任何 CARLA/GPU 结果。

---

## 6. 参考

- <https://huggingface.co/datasets/rethinklab/Bench2Drive-Map>
- <https://huggingface.co/datasets/rethinklab/Bench2Drive-Map-V0.0.4>
- `experiments/ad_models/b2d_map_arr_schema.json`
- `experiments/ad_models/test_b2d_map_arr_schema.py`
- `B2D_MAP_NPZ_FORMAT.md`、`B2D_ASSET_BUDGET.md`
- `repos/ad_models/drivetransformer/adzoo/drivetransformer/mmdet3d_plugin/datasets/preprocess_bench2drive_drivetransformer.py`
- `repos/ad_models/orion_lite/mmcv/datasets/prepare_B2D.py`
