# B2D 0.0.4 训练集 vs validation：route key 重叠检查

更新：2026-12-14  
来源：HF `rethinklab/Bench2Drive-V0.0.4` 的 1100 个训练文件名、`repos/ad_models/bench2drive_004/bench2drive_0.0.4_val.xml`、`bench2drive220.xml`。CPU 解析；未下载训练 tar、未跑 CARLA/GPU。  
结论先行：0.0.4 **训练集 1100** 与 **0.0.4 val 220** 在 `(town, route id)` 层面 **0 重叠**；但 **旧 220 有 19 个 route key 也出现在 0.0.4 训练 manifest 中**。这不等于已证明数据泄漏——route id 可能跨代复用——但**在训练 0.0.4 后用旧 220 当 held-out 前，必须先比对 waypoint/几何**。另外 0.0.4 val 有 **4 条 route 缺 `<weathers>` 元素**（4/12/24/28，Town12），XML 解析器必须容错。

---

## 1. 口径

- 训练集：HF 文件名 `Scenario_TownID_RouteID_WeatherID_TimeStamp.tar.gz`，共 1100 clip；key 用 **`(town, route id)`**，因为 route number 单独不唯一（1078 个唯一 key / 22 个重复 clip）。
- validation：XML `<route id="..." town="...">`；key 同样用 `(town, route id)`。
- 旧 220：`bench2drive220.xml`；0.0.4 val：`bench2drive_0.0.4_val.xml`。
- 本轮**没有**下载训练 tar，因此**没有**比对 waypoint/场景参数，只比对文件名/XML 元数据。

---

## 2. 结果表

| 集合 | routes | 场景类型 | Towns | 与 0.0.4 训练 key 重叠 |
|---|---:|---:|---:|---:|
| 0.0.4 训练 | 1100 clip / 1078 key | 44 | 12 | — |
| 0.0.4 val | 220 | 42 | 12 | **0** |
| 旧 220 | 220 | 44 | 12 | **19** |

0.0.4 val 的 42 个场景类型全部被训练集 44 场景覆盖；训练集多出 **HighwayExit**、**InterurbanAdvancedActorFlow** 两个 val 没有的场景。

Town 分布（route 数）：

| Town | 训练 clip | 0.0.4 val | 旧 220 |
|---|---:|---:|---:|
| Town12 | 598 | 130 | 104 |
| Town13 | 314 | 41 | 47 |
| Town11 | 41 | 10 | 7 |
| Town06 | 31 | 3 | 6 |
| Town03 | 27 | 6 | 11 |
| Town05 | 24 | 6 | 9 |
| Town15 | 24 | 10 | 7 |
| Town04 | 18 | 6 | 12 |
| Town07 | 9 | 3 | 5 |
| Town02 | 6 | 1 | 4 |
| Town10HD | 6 | 2 | 4 |
| Town01 | 2 | 2 | 4 |

训练集 Town12 占 54.4%，0.0.4 val 也以 Town12 为主（59.1%）；两者都不是均匀 town 分布。

---

## 3. 旧 220 的 19 个重叠 key

| Town | route id | 场景 |
|---|---|---|
| Town12 | 2668 | ParkedObstacleTwoWays |
| Town12 | 2802 | InvadingTurn |
| Town12 | 2847 | OppositeVehicleRunningRedLight |
| Town12 | 2881 | NonSignalizedJunctionLeftTurn |
| Town12 | 3048 | MergerIntoSlowTraffic |
| Town12 | 3178 | VanillaNonSignalizedTurn |
| Town13 | 3514 | ParkingExit |
| Town13 | 3520 | ParkingExit |
| Town13 | 3564 | InvadingTurn |
| Town13 | 3572 | InvadingTurn |
| Town13 | 3813 | HighwayCutIn |
| Town12 | 23659 | HighwayExit |
| Town12 | 23687 | HighwayExit |
| Town13 | 23901 | InterurbanActorFlow |
| Town13 | 23918 | InterurbanActorFlow |
| Town12 | 23930 | InterurbanActorFlow |
| Town01 | 24211 | DynamicObjectCrossing |
| Town11 | 25865 | ParkedObstacleTwoWays |
| Town06 | 26401 | MergerIntoSlowTrafficV2 |

**解释边界**：

- 这是 **`(town, route id)` 元数据重叠**，不是几何相等证明；
- route id 可能跨数据集代际复用；必须比对训练 clip 内的 route/waypoint 或 XML 才能确认；
- 如果几何相同，则在 0.0.4 训练集上训练后，旧 220 的这 19 条不能再当 held-out；0.0.4 val 仍可作干净评测集（与训练 0 重叠）；
- 反过来，旧 220 上报告的 DS/SR 与 0.0.4 训练数据的污染关系，现有结果都没有声明，不能假设干净。

---

## 4. 0.0.4 val XML 的 `<weathers>` 缺失

220 条 val route 中有 **4 条没有 `<weathers>` 元素**：

| route id | Town | 场景 | waypoints |
|---|---|---|---:|
| 4 | Town12 | InterurbanActorFlow | 31 |
| 12 | Town12 | InterurbanActorFlow | 30 |
| 24 | Town12 | InterurbanActorFlow | 31 |
| 28 | Town12 | InterurbanActorFlow | 30 |

旧 220 的 220 条全部有 `<weathers>`。如果评测 harness 直接写：

```python
for w in route.find("weathers").findall("weather"):
    ...
```

这 4 条会 `AttributeError`。正确做法是 `weathers = route.find("weathers")`，为空时走 CARLA 默认天气/不切换天气，并在日志里标记。

**官方/B2D parser 已确认容错**：`leaderboard_0916/leaderboard/utils/route_parser.py` 与 SafeDriveVLA vendored `bench2drive/.../route_parser.py` 都写：

```python
weathers_elem = route.find("weathers")
if weathers_elem is None:
    return weathers  # empty list
```

所以官方 parser 不会因这 4 条崩；它们只是没有天气切换（空 weather 列表）。风险只在自定义 harness/复制粘贴的 `find(...).iter(...)` 写法。`test_b2d_train_val_overlap.py` 已加入这两个 parser 的源码断言。

---

## 5. CPU-only 校验

```text
OK: B2D 0.0.4 train/val route-key overlap (CPU only).
  train: 1100 clips, 44 scenes, 1078 unique (town, id) keys
  0.0.4 val: 220 routes, 42 scenarios, 0 train key overlap
  old 220: 220 routes, 44 scenarios, 19 train key overlaps (geometry unverified)
  0.0.4 val routes 4/12/24/28 have no <weathers> element
  official/B2D parser tolerates missing weathers -> empty weather list
  train-only scenes: HighwayExit, InterurbanAdvancedActorFlow
```

元数据：`experiments/ad_models/b2d_train_val_overlap.json`。  
测试：`experiments/ad_models/test_b2d_train_val_overlap.py`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- 0.0.4 训练 manifest 与 0.0.4 val 在 `(town, route id)` 上 0 重叠；
- 旧 220 有 19 个 key 也出现在 0.0.4 训练 manifest；
- 0.0.4 val 42 场景类型全部被训练集覆盖，训练集多 2 个场景；
- 0.0.4 val 的 4/12/24/28 缺 `<weathers>`；
- 0.0.4 val 与旧 220 有 2 个 key 重叠（4183/Town12、26990/Town03），与既有 note 一致。

### 没证明

- 19 个旧 220 key 与训练 clip 的 waypoint/几何是否相同；
- 训练 tar 内的 route XML 是否与文件名 route id 一致；
- 0.0.4 val 的 4 条无天气 route 在 CARLA 中的默认天气行为；
- 任何闭环分数；
- 训练数据/权重的 license（另见 `B2D_LICENSE_SURFACE.md`）。

---

## 7. 对 S7 的建议

1. **优先用 0.0.4 val 220** 作为训练 0.0.4 后的评测集；它与训练 manifest 0 key 重叠。
2. **旧 220 不能默认当 held-out**：先比对 19 条重叠 route 的 waypoint；若几何相同，旧 220 结果要标“可能见过”。
3. **XML 解析容错**：`weathers` 缺失时走默认天气；不要 `find(...).findall(...)` 链式调用。
4. **固定 route set**：所有 DS/SR 继续注明 `bench2drive220.xml` 还是 `bench2drive_0.0.4_val.xml`，不要混排。
5. 训练集 Town12 占 54.4%，评测 Town12 占 59.1%；Town01/02/10HD 样本很少，按 town 分层看结果。

---

## 8. 参考

- `repos/ad_models/bench2drive_004/bench2drive_0.0.4_val.xml`
- `repos/ad_models/bench2drive_004/bench2drive220.xml`
- `experiments/ad_models/b2d004_manifest_summary.json`
- `experiments/ad_models/b2d_train_val_overlap.json`
- `experiments/ad_models/test_b2d_train_val_overlap.py`
- `BENCH2DRIVE_004_VAL.md`、`BENCH2DRIVE_DEV10.md`、`B2D_ASSET_BUDGET.md`、`B2D_LICENSE_SURFACE.md`
