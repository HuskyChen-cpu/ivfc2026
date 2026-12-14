# B2D route lengths：0.0.4 median +23.9%，总里程 +4.1%（old 220）

更新：2026-12-14  
来源：本地 `bench2drive220.xml`、`bench2drive_0.0.4_val.xml`；CPU 解析 waypoints。未跑 CARLA/GPU。  
结论先行：按 XML waypoint 折线近似，旧 220 总里程 **23.107 km**，0.0.4 val **24.061 km（+4.13%）**；中位长度 **104.328 m → 129.225 m（+23.86%）**，最长 **222.273 m → 246.733 m**。0.0.4 的中长 route 更多，Town12/Town15 总里程增加，Town01–07 多数下降。长度是 **waypoint 折线近似**，不是 CARLA 实际 arc length，也不是评测耗时。

---

## 1. 总量

| 指标 | old 220 | 0.0.4 val | 变化 |
|---|---:|---:|---:|
| routes | 220 | 220 | 0 |
| 总里程 | **23.107 km** | **24.061 km** | **+4.13%** |
| min | 48.855 m | 46.193 m | −2.66 m |
| median | **104.328 m** | **129.225 m** | **+23.86%** |
| mean | 105.033 m | 109.370 m | +4.13% |
| max | 222.273 m | 246.733 m | +24.46 m |

- 总里程只增加 4.13%，但中位数增加 23.86%；
- 说明 0.0.4 不是简单“整体变长”，而是**短 route 减少、中长 route 增多**；
- 最长 route 从 Town13 222.3 m 变为 Town13 246.7 m（id `37223`）。

---

## 2. 按 Town 的总里程（km）

| Town | old 220 | 0.0.4 val | 变化 |
|---|---:|---:|---:|
| Town12 | 10.160 | **13.330** | +3.170 |
| Town13 | 5.276 | 5.409 | +0.133 |
| Town15 | 0.797 | 1.227 | +0.430 |
| Town11 | 0.713 | 0.939 | +0.226 |
| Town03 | 1.252 | 0.629 | −0.623 |
| Town04 | 1.282 | 0.646 | −0.636 |
| Town05 | 1.038 | 0.683 | −0.355 |
| Town06 | 0.808 | 0.367 | −0.441 |
| Town01 | 0.509 | 0.205 | −0.304 |
| Town02 | 0.420 | 0.121 | −0.299 |
| Town07 | 0.391 | 0.283 | −0.108 |
| Town10HD | 0.462 | 0.222 | −0.240 |

0.0.4 val 更集中在 Town12（13.33/24.06 km = 55.4%），旧 220 是 10.16/23.11 = 44.0%。

---

## 3. 最长/最短

**0.0.4 val 最长**：

| id | Town | length |
|---|---|---:|
| 37223 | Town13 | 246.733 m |
| 36792 | Town13 | 210.464 m |
| 37969 | Town13 | 199.261 m |
| 24151 | Town13 | 165.559 m |
| 24099 | Town13 | 161.661 m |

**old 220 最长**：

| id | Town | length |
|---|---|---:|
| 3785 | Town13 | 222.273 m |
| 3800 | Town13 | 181.968 m |
| 23670 | Town13 | 165.559 m |
| 3048 | Town12 | 163.812 m |
| 24041 | Town13 | 161.447 m |

最短 route 都在 46–52 m（0.0.4 的 `16508/Town12` 46.193 m；old 的 `25975/Town07` 48.855 m）。

---

## 4. 解释边界

- 长度是 XML waypoint 的 3D 折线距离之和；waypoints 只有 17–28 个/route，**不是完整 CARLA route arc**；
- 0.0.4 与旧 220 的 waypoint 采样可能不同，长度差异包含采样差异；
- 不能把长度直接换算成评测时间；CARLA 时间还受交通、场景、模型延迟、失败重跑影响；
- 但可以做**相对预算**：0.0.4 中位更长，Town12 占比更高，220 全量跑的时间可能高于旧 220；
- 选 subset 时不要只按 route 数，按总里程/Town 分布选更稳。

---

## 5. CPU-only 校验

```text
OK: B2D route-length comparison (CPU only).
  old 220: total 23.107 km, median 104.328 m, max 222.273 m
  0.0.4 val: total 24.061 km, median 129.225 m, max 246.733 m
  total +4.13%; median +23.86%; max +24.46 m
  Town12 10.16 -> 13.33 km; Town15 0.797 -> 1.227 km
  approximate waypoint polyline, not CARLA arc length
```

事实文件：`experiments/ad_models/b2d_route_lengths.json`。  
测试：`experiments/ad_models/test_b2d_route_lengths.py`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- old 220 / 0.0.4 val 各 220 条 waypoint 折线长度；
- 总里程 23.107→24.061 km（+4.13%）；
- 中位 104.328→129.225 m（+23.86%）；
- Town12/Town15 增长，Town01–07 多数下降；
- 最长 route id/长度。

### 没证明

- CARLA 实际 arc length / 评测耗时；
- waypoint 采样差异的贡献；
- 场景/交通对时间的影响；
- 0.0.4 与旧 220 的分数可比性；
- 任何 CARLA/GPU 结果。

---

## 7. 参考

- `repos/ad_models/bench2drive_004/bench2drive220.xml`
- `repos/ad_models/bench2drive_004/bench2drive_0.0.4_val.xml`
- `experiments/ad_models/b2d_route_lengths.json`
- `experiments/ad_models/test_b2d_route_lengths.py`
- `BENCH2DRIVE_004_VAL.md`、`B2D_TRAIN_VAL_ROUTE_OVERLAP.md`
