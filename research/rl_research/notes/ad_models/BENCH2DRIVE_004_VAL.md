# Bench2Drive 0.0.4：新的 220-route validation 不是旧 220 routes

更新：2026-12-12  
来源：`Thinklab-SJTU/Bench2Drive` 分支 `0.0.4`（commit `55831bf4`）的 `README.md`、`docs/v004_update.md`、`leaderboard/data/bench2drive220.xml`、`leaderboard/data/bench2drive_0.0.4_val.xml`。只读；未跑 CARLA/GPU。  
结论先行：**Bench2Drive 0.0.4 的 220-route validation 与旧 `bench2drive220.xml` 不是同一组路线**：两者各有 220 条，但只有 **2/220** 个 route id 重叠（`4183`、`26990`），town/scenario 分布也不同。因此旧 220 上的 DS/SR（SafeDriveVLA 87.29、SparseDriveV2 89.15、LinkVLA 91.01）与 0.0.4 表（SimLingo 86.55、LEAD 95.59）**不能直接横比**；S7 选型必须固定 route XML。

---

## 1. 0.0.4 更新事实

`README.md`（2026/08/06）：

- 新训练集：**44 scenarios × 25 routes = 1,100 routes**，严格均匀；
- 新模态：**3D occupancy**；
- **单独的 220-route validation set**；
- 数据/地图 bug 修复：radar 位置、map GT 重复 lane points、ego pose 等。

仓库默认分支现在是 **`0.0.4`**，不是 `main`；用 `main` 拉 README 会 404。旧脚本若写死 `main` 需要改。

`docs/v004_update.md`：

- 新 validation XML：`leaderboard/data/bench2drive_0.0.4_val.xml`；
- 0.0.4 结果表：SimLingo 86.55/70.45、LEAD 95.59/87.28；
- 仍要求 JSON 里恰好 **220 routes**，缺失/崩溃按 0 分。

---

## 2. 路线集对比（CPU 解析）

| 项 | 旧 `bench2drive220.xml` | 新 `bench2drive_0.0.4_val.xml` |
|---|---:|---:|
| routes | 220 | 220 |
| unique scenario types | **44** | **42** |
| scenario 分布 | 每个 5 条 | 1–12 条，不等 |
| Town12 / Town13 | 104 / 47 | **130 / 41** |
| route id 重叠 | — | **2/220**（`4183`、`26990`） |

旧集合是“44 场景 × 5 条”的均匀 220；新集合是另一批 220 条，场景分布不等（例如 `ConstructionObstacle` 12 条、`ConstructionObstacleTwoWays` 11 条）。这不是同一 benchmark 的简单重排。

CPU-only 校验：

```text
OK: Bench2Drive 0.0.4 validation-set overlap (CPU only).
  old bench2drive220.xml: 220 routes, 44 scenarios x5
  new bench2drive_0.0.4_val.xml: 220 routes, 42 scenarios (1..12)
  route-id overlap: 2/220 -> ['26990', '4183']
  Town12/Town13: old 104/47 -> new 130/41
  => old-220 DS/SR and 0.0.4 DS/SR are NOT directly comparable; pin the XML.
```

---

### 2.1 route 长度（waypoint 折线近似）

| 指标 | old 220 | 0.0.4 val |
|---|---:|---:|
| 总里程 | 23.107 km | 24.061 km（+4.13%） |
| median | 104.328 m | **129.225 m（+23.86%）** |
| max | 222.273 m | 246.733 m |
| Town12 总里程 | 10.16 km | 13.33 km |

0.0.4 的中长 route 更多，Town12 占比更高；长度是 waypoint 近似，不是 CARLA arc/time。详见 `B2D_ROUTE_LENGTHS.md`。

## 3. 对已有模型分数的影响

旧表/旧 220 报告（各模型 route set 未逐项 pin）：

| 模型 | DS | SR (%) | 来源/时间 |
|---|---:|---:|---|
| SafeDriveVLA CMD | 87.29 | 68.18 | SafeDriveVLA README（2026-10） |
| SparseDriveV2 | 89.15 | 70.00 | SparseDriveV2（2026-05） |
| LinkVLA | 91.01 | 74.55 | LinkVLA（2026-03） |
| SimLingo | 85.07 | 67.27 | 旧 B2D 表 |

0.0.4 新 220 上报告：

| 模型 | DS | SR (%) |
|---|---:|---:|
| SimLingo | 86.55 | 70.45 |
| LEAD | **95.59** | **87.28** |
| Drive-pi0 | 69.71 | 45.91 |
| DriveTransformer | 60.20 | 35.91 |

注意：

- 旧 220 与新 220 只有 2 条重叠，**不能把 LinkVLA 91.01 直接排在 LEAD 95.59 前面/后面**；
- SparseDriveV2 的 B2D 分支发布于 2026-05-07，早于 0.0.4（2026-08-06），大概率用旧 220，但 repo 未 pin XML，**未确认**；
- SafeDriveVLA README 只写“220 routes”，没有 pin 是旧还是 0.0.4，**未确认**；
- LinkVLA 2026-03 的 91.01 几乎肯定是旧 220，**未确认**；
- 0.0.4 的 SimLingo 86.55 也不是旧表的 85.07，说明路线集/评测协议确实变了。

因此当前 S7 排序只能作为“同一旧 220 内部”的参考；跨表排名无效。

---

## 4. 对 S7 选型的建议

1. **固定 route XML**：每个模型的结果必须注明 `bench2drive220.xml` 还是 `bench2drive_0.0.4_val.xml`。
2. **同一 checkpoint、同一 route set 重跑**：SafeDriveVLA / SparseDriveV2 / LinkVLA（若发布）至少要在同一个 0.0.4 220 上比较。
3. **不要混用旧表和新表**：LEAD 95.59 不能直接证明它比 LinkVLA 91.01 强；LinkVLA 91.01 也不能直接证明它比 SparseDriveV2 89.15 强。
4. **快速开发用 Dev10**：10 条来自官方 220 的子集，适合 ablation，但不能替代完整 220。
5. **评测完整性**：0.0.4 仍要求恰好 220 条结果；缺失/崩溃按 0 分，不能只报成功路线。
6. **数据不要混**：0.0.4 训练集 1,100 routes（400G 无 depth / 7.3T depth），与旧 Base/Full 不同；B2D 数据 CC BY-NC-ND，不混训练/不再分发。

---

## 5. 对 S5 的影响

- S5 教师采集不依赖 B2D validation 路线集；但若用 B2D 场景/路线做对照，需注明 0.0.4 还是旧 220。
- B2D 0.0.4 的场景分布更均匀，适合做 S5 场景覆盖参考；不要把它当作 IVFC S5 的评分集。

---

## 6. 参考

- <https://github.com/Thinklab-SJTU/Bench2Drive/tree/0.0.4>
- `repos/ad_models/bench2drive_004/README_0.0.4.md`
- `repos/ad_models/bench2drive_004/v004_update.md`
- `repos/ad_models/bench2drive_004/bench2drive220.xml`
- `repos/ad_models/bench2drive_004/bench2drive_0.0.4_val.xml`
- `experiments/ad_models/test_b2d_004_val_overlap.py`
- `BENCH2DRIVE_ROBUST_NOTE.md`、`SAFEDRIVEVLA_BENCHMARKS.md`
