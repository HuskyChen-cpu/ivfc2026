# B2D 0.9.15 资产/磁盘预算：CARLA 14.68 GiB + base 311.87 GiB + 0.0.4 386.84 GiB + maps 7.74 GiB

更新：2026-12-14  
来源：CARLA releases HEAD、HF `rethinklab/Bench2Drive` / `Bench2Drive-V0.0.4` / `Bench2Drive-Map` / `Bench2Drive-Map-V0.0.4` dataset API、已有 checkpoint 元数据。只查元数据/HEAD + 16 KiB NPZ range；**未下载完整地图/权重**、未跑 CARLA/GPU。  
结论先行：B2D 0.9.15 的 CARLA 模拟器 **7.81 GiB** + AdditionalMaps **6.87 GiB** ≈ **14.68 GiB**；base routes **1002 个 tar、311.87 GiB**；0.0.4 routes **1102 个文件（1100 个训练 clip + .gitattributes + README）、386.84 GiB**，训练集是 **44 场景 × 25 路线 = 1100 clip**；HD maps base **4.81 GiB**、0.0.4 **2.93 GiB**，两套合计 **7.74 GiB**。**License 有冲突**：HF 卡声明 Apache-2.0，但官方 GitHub LICENSE 是 **CC BY-NC-ND 4.0**；maps 仓库则**没有声明 license**，保守按限制性条款。**两套不要同时留**：base+CARLA+maps ≈ **331.36 GiB**，0.0.4+CARLA+maps ≈ **404.45 GiB**，两者都留 ≈ **721.13 GiB**。0.0.4 评测建议准备 **>450 GiB** 空闲；两套都留建议 **>750 GiB**。Dev10 是旧 220 集，不能替代 0.0.4。

---

## 1. 资产表

| 资产 | 大小 | 备注 |
|---|---:|---|
| `CARLA_0.9.15.tar.gz` | **7.81 GiB** | 8,386,636,048 B |
| `AdditionalMaps_0.9.15.tar.gz` | **6.87 GiB** | 7,375,946,087 B |
| CARLA 合计 | **14.68 GiB** | 不含解压后占用 |
| B2D base（HF） | **311.87 GiB** | 1002 个 tar |
| B2D 0.0.4（HF） | **386.84 GiB** | 1102 个文件；其中 1100 个训练 tar |
| B2D base maps | **4.81 GiB** | 12 towns；13 files |
| B2D 0.0.4 maps | **2.93 GiB** | 12 towns；13 files |
| 两套 maps | **7.74 GiB** | 12 towns 覆盖相同 |
| **base + CARLA（无 maps）** | **326.55 GiB** | 只留 base routes |
| **0.0.4 + CARLA（无 maps）** | **401.52 GiB** | 只留 0.0.4 routes |
| **两套 + CARLA（无 maps）** | **713.39 GiB** | 两套 routes 都留 |
| **base + CARLA + maps** | **331.36 GiB** | 实际最小可用 |
| **0.0.4 + CARLA + maps** | **404.45 GiB** | 0.0.4 评测 |
| **两套 + CARLA + maps** | **721.13 GiB** | 两套都留 |
| SparseDriveV2 stage2 | 846.0 MiB | 887,103,732 B |
| HiP-AD stage2 | 1119.2 MiB | 1,173,535,966 B |
| AlignDrive | unknown | Google Drive size 未取到 |

B2D base routes 的 HF API 给出 1002 个文件、总 334,866,900,094 B；0.0.4 routes 给出 1102 个文件、总 415,362,203,051 B；base maps 5,166,864,475 B；0.0.4 maps 3,146,327,686 B。

---

## 2. 磁盘规划

- 只跑 **mini/少量 route**：不需要全量；但官方 base/0.0.4 都是上千个 tar，按场景/路线挑选需要脚本。
- **只留 base**：CARLA 14.7 + base routes 311.9 + base maps 4.8 ≈ **331.4 GiB**；加解压/缓存/权重/env，建议 **>350 GiB**。
- **只留 0.0.4**：CARLA 14.7 + 0.0.4 routes 386.8 + maps 2.9 ≈ **404.5 GiB**；建议 **>450 GiB**。
- **两套都留**：≈ **721.1 GiB**；建议 **>750 GiB**。
- **maps 是必需项**：B2D/CARLA 和 Bench2Drive-Plan 都要 HD map；不要把上面“无 maps”的数字当可用空间。
- **Dev10 是旧 220 集**，不能替代 0.0.4；下载前先固定评测 route XML。
- 3090 机器如果磁盘紧张：优先 CARLA + 选定 route 子集 + 对应 maps + 目标模型权重，不要同时拉 base 和 0.0.4。

### 2.1 HD maps

| 项 | base maps | 0.0.4 maps |
|---|---:|---:|
| 文件 | 13（12 `.npz` + `.gitattributes`） | 13（12 `.npz` + `.gitattributes`） |
| 总大小 | **4.81 GiB / 5,166,864,475 B** | **2.93 GiB / 3,146,327,686 B** |
| 最大 map | Town13 1.77 GiB | Town13 1.08 GiB |
| 覆盖 | Town01–07、10HD、11、12、13、15 | 同左 |
| License | **未声明**（无 cardData license、无 README） | **未声明** |

- 0.0.4 maps 比 base maps 小约 **1.88 GiB**；
- 两个 map 仓库都没有 LICENSE/README，不能按 Apache-2.0 放行；与 B2D 数据一样，先按限制性条款处理；
- **格式抽样 + schema 已查**：base/0.0.4 Town01/Town13 的 NPZ 都只有 `arr.npy` 一个 entry；Town13 是 ZIP64；Town01 的 `arr` 是 object (98,2)，0.0.4 比 base 少 19.2% segments / 34.6% points；DriveTransformer/Orion-Lite/Bench2Drive-Plan 都读 `data['arr']` 且需要 `allow_pickle=True`。详见 `B2D_MAP_NPZ_FORMAT.md`、`B2D_MAP_ARR_SCHEMA.md`；
- 只读了 NPZ central directory/local header，**未解压 `arr`**；object dtype/字段/几何内容仍未验证。

---

## 3. 0.0.4 训练集命名/manifest

0.0.4 训练集是按场景**严格均匀**的新 Think2Drive 数据：**44 场景 × 25 路线 = 1100 clip**，与评测 220 路线是两套东西。

| 项 | 值 |
|---|---|
| 训练 clip | **1100** |
| 场景数 | **44** |
| 每场景 clip | **25**（全部相同） |
| Town 数 | 11（01–07、10HD、11、12、13、15） |
| 文件名 | `Scenario_TownID_RouteID_WeatherID_TimeStamp.tar.gz` |
| HF 卡 license | **apache-2.0**（与 GitHub LICENSE 冲突） |
| 唯一 route number | 1078 |
| 重复 route number 的 clip | 22 |

两个兼容性陷阱（已写进 `test_b2d_004_manifest.py`）：

1. **`Town10HD` 不是纯数字**：6 个 clip 用 `Town10HD`；只写 `Town(\d+)` 的正则会静默漏掉这 6 个。
2. **route number 不是全局唯一键**：1100 个 clip 只有 1078 个唯一 route number，22 个 clip 重复；manifest 必须用完整文件名或 `(scene, town, route, weather, timestamp)`，不能只用 route。

另外，0.0.4 的文件名比 base 多了 `_MM-DD-HH-MM-SS` 时间戳后缀；沿用 base 的 4 字段正则会把 0.0.4 全部判为不匹配。

### 3.1 License surface 冲突

- 官方 GitHub `Thinklab-SJTU/Bench2Drive` 的 `LICENSE` 是 **CC BY-NC-ND 4.0**（GitHub API 显示 NOASSERTION 只是识别失败）；
- HF Base / 0.0.4 数据集卡声明 **Apache-2.0**，正文有 “unless specified otherwise”；
- HF Bench2Drive-Speed 明确是 **CC BY-NC-ND 4.0**；
- 在拿到上游书面澄清前，**Base/0.0.4 继续按 CC BY-NC-ND 处理**，不混训练、不衍生、不再分发。详见 `B2D_LICENSE_SURFACE.md`。

---

## 4. CPU-only 校验

```text
OK: B2D 0.9.15 asset/disk budget (CPU only, metadata).
  CARLA 0.9.15 tar:          7.81 GiB
  AdditionalMaps 0.9.15:     6.87 GiB
  CARLA total:              14.68 GiB
  Bench2Drive base:        311.87 GiB (1002 files)
  Bench2Drive 0.0.4:       386.84 GiB (1102 files)
  base + CARLA (routes only):   326.55 GiB
  0.0.4 + CARLA (routes only):  401.52 GiB
  both + CARLA (routes only):   713.39 GiB
  => add 7.74 GiB maps for a usable tree; see test_b2d_map_budget.py; no download yet
```

HD maps：

```text
OK: B2D HD-map asset/disk budget (CPU only, metadata).
  base maps:     4.81 GiB (12 towns)
  0.0.4 maps:    2.93 GiB (12 towns)
  both maps:     7.74 GiB
  base+CARLA+maps:  331.36 GiB
  0.0.4+CARLA+maps: 404.45 GiB
  both+CARLA+maps:  721.13 GiB
  map license undeclared -> keep restrictive; no download yet
```

map NPZ 格式：

```text
OK: B2D HD-map NPZ format (CPU only, range metadata).
  sampled maps: single arr.npy entry
  base Town01: 7,613,505 B compressed / 42,543,113 B uncompressed
  0.0.4 Town01: 5,124,174 B compressed / 27,842,516 B uncompressed
  Town13 uses ZIP64; np.load support expected, not exercised
  loaders use data['arr'] + allow_pickle=True; content not fully verified
```

map `arr` schema（Town01）：

```text
OK: B2D map arr schema (CPU only, Town01).
  arr: object (98, 2); dict keys are lane IDs 0..355
  value keys: -1, 1, Trigger_Volumes; segment keys: Points/Type/Color/Topology
  base 563 segments / 587,574 points
  0.0.4 455 segments / 384,477 points (-19.2% / -34.6%)
  lane IDs/coord range unchanged; 0.0.4 dedup confirmed
```

0.0.4 训练 manifest/naming：

```text
OK: B2D 0.0.4 training manifest/naming (CPU only).
  1100 clips = 44 scenarios x 25 routes (uniform)
  HF card license Apache-2.0, but GitHub LICENSE is CC BY-NC-ND 4.0
  naming: Scenario_Town_Route_Weather_Timestamp.tar.gz
  6 Town10HD clips need Town(10HD|\d+), not Town(\d+)
  route number alone is not unique: 1078 unique / 22 repeated clips
  220 evaluation routes are separate from this 1100-clip training set
```

元数据：`experiments/ad_models/b2d_asset_metadata.json`、`b2d_map_metadata.json`、`b2d004_manifest_summary.json`。  
测试：`experiments/ad_models/test_b2d_asset_budget.py`、`test_b2d_map_budget.py`、`test_b2d_004_manifest.py`。
README 快照：`repos/ad_models/b2d_004_README.md`。

---

## 5. 证明了什么 / 没证明什么

### 证明

- CARLA 0.9.15 + AdditionalMaps 的具体字节数；
- B2D base / 0.0.4 routes 的文件数与总大小；
- B2D base / 0.0.4 HD maps 的文件数、总大小与 town 覆盖；
- base+CARLA+maps、0.0.4+CARLA+maps、两套+CARLA+maps 的磁盘量级；
- 0.0.4 训练集 44×25=1100、带时间戳命名；HF 卡声明 Apache-2.0，但 GitHub LICENSE 是 CC BY-NC-ND；
- `Town10HD` 与 route number 重复两个解析陷阱；
- Base/0.0.4 的 GitHub CC BY-NC-ND 与 HF Apache-2.0 冲突；
- maps 仓库没有声明 license；
- AlignDrive 权重大小仍未知。

### 没证明

- 解压后实际占用（通常更大）；
- 选定 route/map 子集的实际大小；
- 下载速度/稳定性；
- 3090 机器可用磁盘；
- maps `arr` 的 object dtype/字段/几何内容（只验了 zip/entry 结构）；
- 0.0.4 训练数据与评测 220 路线的场景/天气分布匹配度；
- 哪一方 license 在法律上最终有效。

---

## 6. 参考

- <https://carla-releases.s3.us-east-005.backblazeb2.com/Linux/CARLA_0.9.15.tar.gz>
- <https://carla-releases.s3.us-east-005.backblazeb2.com/Linux/AdditionalMaps_0.9.15.tar.gz>
- <https://huggingface.co/datasets/rethinklab/Bench2Drive>
- <https://huggingface.co/datasets/rethinklab/Bench2Drive-V0.0.4>
- <https://huggingface.co/datasets/rethinklab/Bench2Drive-Map>
- <https://huggingface.co/datasets/rethinklab/Bench2Drive-Map-V0.0.4>
- `experiments/ad_models/b2d_asset_metadata.json`
- `experiments/ad_models/b2d_map_metadata.json`
- `experiments/ad_models/b2d004_manifest_summary.json`
- `experiments/ad_models/test_b2d_asset_budget.py`
- `experiments/ad_models/test_b2d_map_budget.py`
- `experiments/ad_models/test_b2d_004_manifest.py`
- `repos/ad_models/b2d_004_README.md`
- `B2D_LICENSE_SURFACE.md`（license 冲突）
- `B2D_TRAIN_VAL_ROUTE_OVERLAP.md`（0.0.4 训练/val key 重叠）
- `B2D_MAP_NPZ_FORMAT.md`（map NPZ 单 `arr.npy` / ZIP64）
- `S7_6V_CHECKPOINT_INVENTORY.md`、`B2D_0_0_4_ROUTES.md`（如存在）
