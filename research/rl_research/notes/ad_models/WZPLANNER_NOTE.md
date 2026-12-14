# WZPlanner：施工区专用 benchmark + BF++，228 条 B2D-format 路线，但代码链接 404

更新：2026-12-14  
来源：arXiv **2609.19393**（2026-09-16）、论文 PDF/HTML、`github.com/Nishad-Sahu/WZPlanner`（404）、GitHub/HF 搜索。只读/CPU；未下载数据/权重、未跑 CARLA/GPU。  
结论先行：WZPlanner 是 **work-zone（施工区）专用**的端到端规划论文，贡献是 **WorkZonePlan 数据集**（149,478 synthetic + 5,178 real）和 **228 条 Bench2Drive-format 闭环路线**（76 场景 ×3 天气），以及紧凑的 **BoundaryFormer/BF++**（33.5–34.77M，RTX 5070 Ti 上 9.6–11.3 ms）。它对 S5 施工区布局/边界泛化很有参考价值；但**代码/数据链接 404**、输入是窄前视（25.3°×17.3°）而非 fixed-rig 6V，228 条也不是官方 B2D 220，不能直接当 S7 方案。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **WZPlanner: Safe End-to-End Path Planning for Autonomous Driving in Work Zones** |
| arXiv | **2609.19393**（2026-09-16，cs.CV） |
| 单位 | Carnegie Mellon University ECE |
| 作者 | Nishad Sahu, Changzhong Qian, Guangzhou Cai, Shounak Sural, Ragunathan (Raj) Rajkumar |
| 代码/数据 | 论文写 `github.com/Nishad-Sahu/WZPlanner`；**2026-12-14 HTTP 404** |
| License | arXiv.org perpetual non-exclusive；代码/数据 license 因 repo 缺失无法确认 |
| 发布 | WorkZonePlan 数据集 + WAVE pipeline + BF/BF++ 模型 |

---

## 2. WorkZonePlan 数据集

| 项 | 数值 |
|---|---:|
| synthetic samples | **149,478** |
| real-world samples | **5,178** |
| 标注 | lane boundaries、work zone boundaries、driving trajectory options（3D） |
| 模态 | camera；camera+LiDAR |
| 闭环场景 | **76** |
| 天气 | **3**（clear/fog/storm） |
| B2D-format 路线 | **228**（76×3） |
| 四模型共同对比路线 | **211**（180 原始 + 31 Town10） |

- 数据由 **WAVE** 半自动生成/标注：CARLA 合成 + 真实场景；
- 真实相机是 **1024×768, 25.3°×17.3°**，比 fixed-rig 前视 64.5° 窄很多；
- 228 条是 **work-zone-specific**，不是官方 B2D 220。

---

## 3. 闭环结果（211 条共同路线）

| 方法 | Clear DS | Fog DS | Storm DS | **DS** | RC | SR (%) | Collisions |
|---|---:|---:|---:|---:|---:|---:|---:|
| BF++-Camera | 65.8 | 64.1 | 59.0 | **63.0** | 87.3 | **31.3** | 45 |
| BF++-Camera+LiDAR | 68.0 | 63.7 | 61.6 | **64.4** | 87.0 | **34.3** | 47 |
| SimLingo | 60.1 | 59.8 | 57.9 | **59.3** | 74.0 | **37.4** | 71 |
| TF++ | 25.2 | 26.5 | 26.4 | **26.1** | 50.2 | **1.5** | ~244 |

注意：

- BF++ 的 **DS 高于 SimLingo**，但 **SR 更低**（31.3/34.3 vs 37.4）；碰撞数更少（45/47 vs 71）；
- 这是 work-zone 专用路线，**不能与 B2D 220 的 DS 90+ 直接横比**；
- BF++ 比 SimLingo 小约 40×、比 TF++ 小 10× 以上。

---

## 4. 效率/输入

| 模型 | 参数 | Latency | FPS |
|---|---:|---:|---:|
| BF++-Camera | 33.5M | 9.6 ms | 104.5 |
| BF++-Camera+LiDAR | 34.77M | 11.3 ms | 88.2 |

- 硬件：**RTX 5070 Ti**；
- BF++-Camera：ConvNeXt-Tiny trunk；
- BF++-Camera+LiDAR：额外 **1.24M** gated LiDAR fusion；
- 输出：lane/work-zone boundary polynomials + trajectory options；
- 真实 rig 是窄前视相机；CARLA 传感器配置因代码缺失无法核实。

---

## 5. 对 S5/S7 的判断

**S5：强参考。**

- 施工区专用：临时车道、封路、work-zone boundary、3 种天气；
- 76 场景/228 路线可直接借鉴为 S5 布局泛化测试设计；
- BF++ 的 boundary polynomial + trajectory option 输出，对 S5 施工区边界理解有参考价值；
- 但代码/数据不可用，当前只能按论文复现设计，不能直接跑。

**S7：不是 drop-in。**

- 1V 窄前视（25.3°×17.3°），不是 fixed-rig 6V FOV64.5；
- 228 条是 work-zone 专用，不是 B2D 220；
- 无代码/权重，无法本地 smoke；
- 若未来代码发布，BF++ 的 33.5M/9.6ms 值得在 3090 上测，但传感器适配仍是硬缺口。

---

## 6. License/可用性

- 论文：arXiv.org perpetual non-exclusive；
- 代码/数据：论文声称 available，但 **repo 404**；GitHub 搜索 0，HF dataset 搜索 0；
- 因此没有可确认的 code/dataset license，也没有权重；
- 不能把论文里的 63.0/64.4 当作可复现结果。

---

## 7. CPU-only 校验

```text
OK: WZPlanner / WorkZonePlan contract (CPU only).
  work zones; 149,478 synthetic + 5,178 real samples
  76 scenarios x 3 weather = 228 B2D-format routes; 211 common
  BF++ 63.0/64.4 DS vs SimLingo 59.3, TF++ 26.1
  code/dataset link 404; no weights; no CARLA/GPU
```

事实文件：`repos/ad_models/wzplanner/FACTS.json`。  
测试：`experiments/ad_models/test_wzplanner_contract.py`。

---

## 8. 证明了什么 / 没证明什么

### 证明

- arXiv 2609.19393、CMU、work-zone 数据集/228 路线/BF++ 结果；
- 149,478 synthetic + 5,178 real；
- 76 场景 ×3 天气 = 228；211 条共同对比；
- BF++ 63.0/64.4 DS、SimLingo 59.3、TF++ 26.1；
- 33.5/34.77M、9.6/11.3 ms、104.5/88.2 FPS（RTX 5070 Ti）；
- 代码/数据链接 404，无公开权重。

### 没证明

- CARLA 闭环可复现；
- 228 路线与 S5/B2D harness 的运行时兼容；
- fixed-rig 6V 适配；
- 3090 推理/显存；
- code/dataset license。

---

## 9. 参考

- <https://arxiv.org/abs/2609.19393>
- <https://arxiv.org/pdf/2609.19393>
- `repos/ad_models/wzplanner/{FACTS.json,SOURCE.md,ABSTRACT.md}`
- `experiments/ad_models/test_wzplanner_contract.py`
