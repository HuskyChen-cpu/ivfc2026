# B2D HD-map NPZ 格式：单 `arr.npy`，Town13 是 ZIP64

更新：2026-12-14  
来源：HF `rethinklab/Bench2Drive-Map` / `Bench2Drive-Map-V0.0.4` 的 HTTP range 读取（16 KiB tail + 512 B head）；本地 DriveTransformer/Orion-Lite loader；Bench2Drive-Plan `map_processing.py` 源码。**未下载完整 map**、未跑 CARLA/GPU。  
结论先行：抽样的 base/0.0.4 `Town01_HD_map.npz` 和 `Town13_HD_map.npz` 都只有一个 **`arr.npy`** 条目；本地 B2D loader 都是 `dict(np.load(path, allow_pickle=True))['arr']`，**zip/entry 级别兼容**。但 **Town13 使用 ZIP64**（central directory 的 compressed/uncompressed size 是 `0xFFFFFFFF`），简单 zip 解析器会读错；`np.load` 的 ZIP64 支持是预期行为，但**本地未解压验证**。实际 object dtype/shape/几何内容仍未验证。

---

## 1. 抽样与大小

| 文件 | ZIP entry | compressed | uncompressed | ZIP64 |
|---|---|---:|---:|---|
| base `Town01_HD_map.npz` | `arr.npy` | 7,613,505 B | 42,543,113 B | 否 |
| 0.0.4 `Town01_HD_map.npz` | `arr.npy` | 5,124,174 B | 27,842,516 B | 否 |
| base `Town13_HD_map.npz` | `arr.npy` | 0xFFFFFFFF | 0xFFFFFFFF | **是** |
| 0.0.4 `Town13_HD_map.npz` | `arr.npy` | 0xFFFFFFFF | 0xFFFFFFFF | **是** |

- base Town01 的 `arr.npy` 比 0.0.4 大（42.5 MB vs 27.8 MB uncompressed）；
- Town13 的条目超过 ZIP32 4 GB 限制，使用 ZIP64；
- 只读了 NPZ central directory/local header，**没有解压 `arr.npy`**。

---

## 2. Loader 契约

**DriveTransformer**（`preprocess_bench2drive_drivetransformer.py`）：

```python
map_info = dict(np.load(join(map_root, file_name), allow_pickle=True)['arr'])
```

**Orion-Lite**（`mmcv/datasets/prepare_B2D.py`）：

```python
map_info = dict(np.load(join(map_root, file_name), allow_pickle=True)['arr'])
```

**Bench2Drive-Plan**（`b2d_plan/scene_pipeline/map_processing.py`）：

```python
with np.load(self.map_file_path, allow_pickle=True) as data:
    arr_data = data['arr']
    for item in arr_data:
        ...
```

因此：

- key 必须是 `arr`；
- 必须 `allow_pickle=True`（`arr` 是 object/结构化数据）；
- 简单 `zipfile` 解析器若要读 Town13，需要 ZIP64 支持；
- `np.load` 的 ZIP64 支持是预期行为，但本地未解压验证；
- 这些 loader 都不要求额外的 `.npy` key（至少抽样 map 只有一个 entry）。

---

## 3. 对 S7/B2D 的影响

- B2D/CARLA 的 HD map 与 Bench2Drive-Plan 的 map cache 在 **zip/entry 级别兼容**；
- **`arr` 实际 schema 已补查（Town01）**：object (98,2)、`dict(arr)`、lane ID 0–355、value keys `-1/1/Trigger_Volumes`、segment keys `Points/Type/Color/Topology`；0.0.4 比 base 少 19.2% segments / 34.6% points，lane ID/坐标范围不变。详见 `B2D_MAP_ARR_SCHEMA.md`；
- 其他 towns 未逐项解压；下载/解压后仍应确认 `arr` 字段；
- 0.0.4 map 比 base 小约 1.88 GiB；Town13/Town11/Town12 是主要体积；
- maps license 仍未声明；不要按 Apache-2.0 放行；
- 简单自写 map 解析器要处理 ZIP64，或直接用 `np.load`。

---

## 4. CPU-only 校验

```text
OK: B2D HD-map NPZ format (CPU only, range metadata).
  sampled maps: single arr.npy entry
  base Town01: 7,613,505 B compressed / 42,543,113 B uncompressed
  0.0.4 Town01: 5,124,174 B compressed / 27,842,516 B uncompressed
  Town13 uses ZIP64; np.load support expected, not exercised
  loaders use data['arr'] + allow_pickle=True; content not fully verified
```

事实文件：`experiments/ad_models/b2d_map_npz_format.json`。  
测试：`experiments/ad_models/test_b2d_map_npz_format.py`。

---

## 5. 证明了什么 / 没证明什么

### 证明

- 抽样 base/0.0.4 Town01/Town13 的 NPZ 都只有 `arr.npy` 一个 entry；
- Town01 的 compressed/uncompressed 大小；
- Town13 使用 ZIP64；
- DriveTransformer/Orion-Lite/Bench2Drive-Plan 都读 `data['arr']` 且需要 `allow_pickle=True`。

### 没证明

- `arr` 的 object dtype/字段/几何内容；
- 所有 12 个 map 都是单 entry（只抽样 4 个）；
- `np.load` 在目标 Python/numpy 版本的实际行为；
- map 与 CARLA 0.9.15 的坐标/比例一致性；
- map license。

---

## 6. 参考

- <https://huggingface.co/datasets/rethinklab/Bench2Drive-Map>
- <https://huggingface.co/datasets/rethinklab/Bench2Drive-Map-V0.0.4>
- `repos/ad_models/drivetransformer/adzoo/drivetransformer/mmdet3d_plugin/datasets/preprocess_bench2drive_drivetransformer.py`
- `repos/ad_models/orion_lite/mmcv/datasets/prepare_B2D.py`
- `experiments/ad_models/b2d_map_npz_format.json`
- `experiments/ad_models/test_b2d_map_npz_format.py`
- `B2D_ASSET_BUDGET.md`、`BENCH2DRIVE_PLAN_NOTE.md`
