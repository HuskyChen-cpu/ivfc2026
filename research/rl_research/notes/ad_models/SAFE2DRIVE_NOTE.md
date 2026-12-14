# Safe2Drive：100 条安全场景，75 条施工区，LEAD/SimLingo 从 94.70/85.07 跌到 39.95/41.00

更新：2026-12-14  
来源：arXiv **2606.00191**（2026-05-29）、论文 PDF。只读/CPU；未下载 code/data、未跑 CARLA/GPU。  
结论先行：Safe2Drive（S2D）是一个 **Bench2Drive-aligned 安全评测集**：**100 条场景 = 75 条施工区 + 10 条行人乱穿 + 15 条遮挡 VRU**，覆盖 CARLA Town01–Town10，并新增 **SafeDriving Score (SDS)**。LEAD 从 B2D **94.70/82.10** 跌到 S2D **39.95/37.00**，SimLingo 从 **85.07/67.27** 跌到 **41.00/48.00**；SDS 只有 **11.85/15.27**。这说明 B2D 聚合 DS 会掩盖施工区/行人/遮挡场景的安全失败。对 S5 是直接可用的施工区评测设计参考；对 S7 是“上线前必须补的安全回归”。当前 **code/videos 未发布**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Safe2Drive: Evaluating Safe Driving Behaviors of E2E Autonomous Driving Models** |
| arXiv | **2606.00191**（2026-05-29，cs.RO） |
| 单位 | Carnegie Mellon University；BITS Pilani |
| 作者 | Nishad Sahu, Kalpana Panda, Congyuan Yu, Changzhong Qian, Shounak Sural, Ragunathan Rajkumar |
| 类型 | safety benchmark / scenario extension，不是模型 |
| code/videos | **未发布**；论文写 “We plan to release the code and videos for all 100 S2D scenarios” |
| 评测路径 | **Bench2Drive evaluator path / CARLA Leaderboard 2.0** |
| License | arXiv.org perpetual non-exclusive；code/data license 未定 |

---

## 2. 场景组成

| 场景族 | 路线数 | 说明 |
|---|---:|---|
| Work zones | **75** | Town01–Town10；车道变更、汇入、绕行、出口、fork；静态施工物 + 管理背景交通 |
| Pedestrian jaywalking | **10** | 儿童/成人突然横穿；路口站立行人 |
| Occluded VRUs | **15** | 公交车遮挡儿童、施工车遮挡工人、盲弯、右侧建筑盲区 |
| **合计** | **100** | 全部走 B2D evaluator |

天气：

- clear day；
- foggy dusk；
- storm night；
- 只在有 archived runs 的场景上评估，不是严格的 100×3。

Town 分布：

- 施工区覆盖 **Town01–Town10**；
- 与 B2D 0.0.4 以 Town12/13 为主不同，S2D 是另一套 town 分布；
- 因此 **不能直接和 B2D 0.0.4 220 分数横比**。

---

## 3. SafeDriving Score (SDS)

论文的 SDS：

```text
SDS = DSsafe × Comfort
```

`DSsafe` 在 B2D DS 基础上增加：

- **pre-crash braking**：碰撞前 20 帧没有纵向减速 → `0.8^Nnodecel`；
- **work-zone object contact**：撞锥桶/施工物 → penalty factor **0.5**；
- **lane-corridor deviation**：横向误差 >0.25m / >0.65m 的段 → `0.95/0.9` 惩罚；
- **comfort**：20 帧段内 6 个 smoothness 信号（纵/横向加速度、jerk、yaw acceleration、yaw rate）都在阈值内。

注意：

- SDS 是 **safety-focused companion metric**，不是替代 B2D DS；
- 主要价值是暴露 B2D DS 低估的安全行为。

---

## 4. 结果

| 模型 | Sensors | Backbone | B2D DS | B2D SR | S2D DS | S2D SR | DSsafe | Comfort | SDS |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| LEAD | 3×RGB + 2×LiDAR + 4×radar | TFv6 ResNet-34 | 94.70 | 82.10 | **39.95** | **37.00** | 36.88 | 0.321 | **11.85** |
| SimLingo | vision-only RGB | InternViT-300M + Qwen2-0.5B | 85.07 | 67.27 | **41.00** | **48.00** | 37.58 | 0.406 | **15.27** |

分场景：

| 场景 | Routes | LEAD DS | LEAD SR | LEAD Coll. | SimLingo DS | SimLingo SR | SimLingo Coll. |
|---|---:|---:|---:|---:|---:|---:|---:|
| Work zones | 75 | 39.11 | 34.67 | 36.00% | 33.29 | 40.00 | 45.33% |
| Jaywalking | 10 | 40.64 | 40.00 | 70% | 55.76 | 60.00 | 50% |
| Occluded VRUs | 15 | 43.66 | 46.67 | 60% | 69.71 | 80.00 | 40% |
| **Combined** | **100** | **39.95** | **37.00** | **43.00%** | **41.00** | **48.00** | **45.00%** |

关键观察：

- 两个强 B2D 模型在 S2D 上 **DS 掉 50+ 分**；
- 施工区碰撞率 **36%/45.33%**；
- SimLingo 的 S2D SR 更高（48 vs 37），SDS 也更高（15.27 vs 11.85），但碰撞率仍 45%；
- 白天也有 red-light violations，不只是恶劣天气问题；
- 论文强调：即使测试 town 在训练集里，安全行为仍然失败。

---

## 5. 对 S5/S7 的判断

**S5：直接相关，优先级高。**

- 75/100 是施工区路线，覆盖车道收窄、汇入、绕行、出口、fork；
- 可作为 S5 施工区 layout/behavior 回归集的设计模板；
- 与 Fail2Drive 互补：F2D 是 17 类配对长尾，S2D 是 75 条施工区 + 行人/遮挡；
- 但 S2D 是 Town01–10，B2D 0.0.4 以 Town12/13 为主，不能混分数；
- code/videos 未发布，当前只能按论文复现设计。

**S7：上线前必须补的安全回归。**

- LEAD/SimLingo 都是 S7 候选/参考，S2D 暴露严重安全缺口；
- AlignDrive/SparseDriveV2/HiP-AD/FIVE-VLA 尚未在 S2D 上测；
- 若 code 发布，应把 S2D 作为 S7 的 second-tier safety eval（B2D 220 是 primary）；
- SDS 比 B2D DS 更适合看“撞了没有/有没有刹车/有没有压施工物”；
- S2D 不是 fixed-rig 6V 专用；LEAD 3V+2L+4R、SimLingo 1V，S7 6V 需要自己接 agent。

---

## 6. 与 Fail2Drive 的关系

| 项 | Fail2Drive | Safe2Drive |
|---|---|---|
| 规模 | 200 routes = 100 对 | 100 scenarios |
| 重点 | 17 类 paired long-tail（appearance/layout/behavior/robustness） | 75 work-zone + 10 jaywalking + 15 occluded-VRU |
| Town | 全 Town13 | Town01–Town10 |
| 指标 | DS/SR/HM，Base vs Gen | DS/SR + SDS（safety） |
| code | 有（200 XML + plugin） | **未发布** |
| 关系 | 泛化评测 | 安全/施工区评测 |

两者互补，不能互相替代。

---

## 7. License/可用性

- 论文：arXiv.org perpetual non-exclusive；
- code/videos：**未发布**；
- 无 code/data license；
- 不能本地复现 39.95/41.00/SDS 11.85/15.27；
- 当前只进 watchlist/eval design reference。

---

## 8. CPU-only 校验

```text
OK: Safe2Drive contract (CPU only).
  100 scenarios: 75 work-zone + 10 jaywalking + 15 occluded-VRU
  B2D-aligned evaluator / CARLA Leaderboard 2.0; SDS metric
  LEAD 94.70/82.10 -> 39.95/37.00; SimLingo 85.07/67.27 -> 41.00/48.00
  code/videos not released; no CARLA/GPU
```

事实文件：`repos/ad_models/safe2drive/FACTS.json`。  
测试：`experiments/ad_models/test_safe2drive_contract.py`。

---

## 9. 证明了什么 / 没证明什么

### 证明

- arXiv 2606.00191、CMU/BITS；
- 100 = 75 work-zone + 10 jaywalking + 15 occluded-VRU；
- Town01–Town10，B2D evaluator path；
- SDS 公式与四个安全惩罚；
- LEAD 94.70/82.10 → 39.95/37.00，SDS 11.85；
- SimLingo 85.07/67.27 → 41.00/48.00，SDS 15.27；
- work-zone 碰撞率 36%/45.33%；
- code/videos 未发布。

### 没证明

- 本地 CARLA 复现；
- S7 6V 模型在 S2D 的表现；
- S2D 与 B2D 0.0.4 的可比性；
- code/data license；
- 3090 性能。

---

## 10. 参考

- <https://arxiv.org/abs/2606.00191>
- <https://arxiv.org/pdf/2606.00191>
- `repos/ad_models/safe2drive/{FACTS.json,SOURCE.md,ABSTRACT.md}`
- `experiments/ad_models/test_safe2drive_contract.py`
- `FAIL2DRIVE_NOTE.md`、`BENCH2DRIVE_ROBUST_NOTE.md`
