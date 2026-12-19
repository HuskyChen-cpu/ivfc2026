# SeaRaV / A Maritime Radar–Vision Benchmark and a Radar-Centric Fusion Framework for Vessel Detection（arXiv 2612.28132v1；Sun Yat-sen University；MMUSV-Sim/Unreal Engine 5/Project AirSim 合成船舶雷达-视觉基准：22,744 samples/90,976 PPI records/151,854 object-level pairs；RT-DETR radar-centric shared-query + geometry-guided fusion；Ours PPI mAP 64.89/P_D 82.21/association mAP_rel 75.11；WHUT-MSFVessel/Pohang Canal 真实数据适配；4 表/5 图，paper arXiv nonexclusive-distrib 1.0；数据集/代码/权重仅承诺未来公开无 URL，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 radar-vision perception watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.28132v1**（提交 2026-12-17；cs.CV；comments **10 pages, 5 figures, 4 tables**；无 journal ref；HTML **4 表/5 图**（Tables 1–4；Figures 1–5）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；5 作者 Kun Zuo、Shihong Liu、Ziao Li、Tingxuan Gu、Chenqiang Gao（School of Intelligent Systems Engineering, Sun Yat-sen University；HTML 无邮箱；LLM usage statement OpenAI ChatGPT/Codex）；无自有项目/代码/数据集/权重 URL；论文声称完整 SeaRaV dataset、code、weights **will be made publicly available**（未来承诺，HTML 无 URL）；2026-12-19 GitHub 精确标题/SeaRaV maritime radar-vision 搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无权重/数据下载。

结论先行：论文面向**宽域海上船舶检测与关联**，指出现有海事雷达-视觉数据集缺对象级配对标注，提出**合成基准 SeaRaV** 与**几何引导 radar-centric 融合框架**。数据集用 **MMUSV-Sim（Unreal Engine 5 + Microsoft Project AirSim）** 在 3 类场景（岛屿近岸、港口、外海）、22 种船模、4 时段、5 天气下由 1 部 360° ray-based 雷达 + 4 相机（高 6 m、含标定）以 1 Hz 同步采集雷达点云/4 可见光图像/船位姿尺寸 3D 框；原始点云先保持无噪，再模拟 **5 类雷达退化**（patchy sea clutter、sea-spike clutter、稀疏 spurious returns、echo fluctuations/weak returns、range/bearing 位置抖动）并转 PPI；以仿真 vessel ID 做**对象级配对标注**（雷达有效回波生成 oriented/horizontal PPI 框 + 可见光框）。规模：**22,744 同步样本**（噪声增广前）、**90,976 PPI records**（全雷达变体）、**151,854 object-level radar-vision correspondences**；RGBT-Tiny 尺度下 77.4% 雷达框/64.8% 视觉框为 Small 或更小。融合框架基于 **RT-DETR encoder-decoder**：从多尺度雷达特征初始化 **N=300 共享 radar queries/PPI reference boxes**；decoder 每层做 query self-attention、radar cross-attention，并把 PPI 框中心用已知雷达-相机几何投影到各相机视图，以 deformable attention 聚合多尺度视觉特征后加回 radar query；共享 query 在对象级配对监督下同时预测 PPI 与可见光框；关联用投影 PPI 中心与可见光框中心的 Hungarian 匹配。基线：YOLO/RT-DETR/DINO 单模态；迁移自动驾驶 mmWave radar-vision 方法 DinoRADE/RaCFormer/RCBEVDet、M2D-LIF、Achelous++/ASY-VRNet。结果（论文 HTML v1，**未实测**）：Table 2 **Ours PPI AP0.5 89.18/AP75 75.38/mAP 64.89/R@0.5 96.00/P_D 82.21**，visible AP0.5 78.32/AP75 48.24/mAP 46.01/R@0.5 88.37，**association mAP_rel 75.11**；vs RCBEVDet PPI mAP 57.12、DINO PPI 48.92/visible 46.52/association 42.13、RT-DETR 48.45/43.01/42.24、YOLO 43.83/30.40/30.89；单模态 R@0.5 与 P_D 差约 40 分。Table 3 消融：radar-only 47.50/51.62、unguided fusion 45.71/49.76/assoc 58.25、independent queries 61.58/77.82/60.24、full 64.89/82.21/75.11。Table 4 真实数据适配（2000 fine-tune steps；WHUT-MSFVessel 160/20/26 帧、Pohang Canal 200/30/40 帧）：WHUT None 55.62/93.54/92.31 → Original-only 74.84/100/100 → **Noise-augmented 80.84/100/100**；Pohang None 16.87/71.81/54.29 → Original-only 56.61/77.35/64.11 → **Noise-augmented 61.15/96.01/86.13**；噪声增广预训练相对无预训练 radar mAP +25.22/+44.28 分。局限：合成船载海事场景；dataset/code/weights 仅承诺未来公开（无 URL/许可）；无独立 Limitations 节；真实适配仅小规模子集；仅船舶检测/关联、无规划/控制/CARLA/道路 AD；无代码/GPU/Unreal/CARLA 运行。**S7/S5 radar-vision 几何融合/对象级配对监督 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **SeaRaV: A Maritime Radar–Vision Benchmark and a Radar-Centric Fusion Framework for Vessel Detection** |
| arXiv/状态 | **2612.28132v1**（2026-12-17；cs.CV；comments 10 pages/5 figures/4 tables；无 journal ref；HTML 4 表/5 图；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Kun Zuo、Shihong Liu、Ziao Li、Tingxuan Gu、Chenqiang Gao — School of Intelligent Systems Engineering, Sun Yat-sen University；HTML 无邮箱；LLM usage statement |
| 项目/代码/许可 | 无自有项目/代码/数据/权重 URL；dataset/code/weights 仅承诺未来公开（无 URL/许可）；GitHub 搜索 0；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0 |
| 方法/评测 | SeaRaV 合成基准（22,744 samples/90,976 PPI records/151,854 pairs）+ RT-DETR radar-centric 共享 query/几何引导融合；Table 2/3/4 结果；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Dataset**：MMUSV-Sim（UE5 + Project AirSim）；3 场景/22 船模/4 时段/5 天气；1 radar+4 cams、高 6 m、1 Hz、标定；5 类雷达退化；对象级配对标注；22,744 同步样本、90,976 PPI records、151,854 pairs；77.4%/64.8% boxes Small 或更小。
- **Framework**：RT-DETR；N=300 radar queries/PPI boxes；query self-attn+radar cross-attn；PPI 框中心投影到 4 相机 + deformable attention 聚合视觉特征；共享 query 双模态框预测+对象级配对监督；Hungarian 关联。
- **Results**：Table 2 Ours PPI **89.18/75.38/64.89/96.00/82.21**（AP0.5/AP75/mAP/R@0.5/P_D）、visible **78.32/48.24/46.01/88.37**、association **75.11**；Table 3 消融；Table 4 真实数据适配 WHUT/Pohang（Noise-augmented 80.84/100/100 与 61.15/96.01/86.13）；单模态 R@0.5-P_D 差约 40 分。
- **局限**：合成船载场景；dataset/code/weights 未公开仅承诺；无独立 Limitations 节；真实适配小样本；仅海事检测/关联；无代码/权重/数据；无 CARLA/AD；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 repo/项目页；abs/HTML 无自有代码/数据/权重 URL；dataset/code/weights 承诺未来公开但无 URL；GitHub 搜索 total_count 0；snapshot 4 metadata files。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；dataset/code/weights 未发布/LICENSE 未给；外部 MMUSV-Sim/Ultralytics/RT-DETR/DINO/基线/WHUT/Pohang 各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：abs/HTML 4 表/5 图；无代码可执行；无 MMUSV-Sim/Unreal/Project AirSim/数据集/RT-DETR/YOLO/DINO/GPU/CUDA/CARLA 运行；无 caches；`test_searav_radar_vision_contract.py` 通过。
4. **边界**：仅合成船载海事雷达-视觉船舶检测/关联；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：radar-vision 几何融合/对象级配对监督/雷达退化基准 watchlist；不是策略/教师。**
- 可借鉴：radar query 初始化 + PPI 框中心几何投影到相机 + deformable attention 聚合视觉特征；共享 query 的双模态框预测与对象级配对监督；PPI 雷达退化模拟（sea clutter/spurious/echo/range-bearing jitter）对真实数据适配的帮助；检测+关联联合评估。
- 不可直接用于 S7/S5：合成船载海事数据（1 radar+4 cams@6m、1Hz），非汽车固定 rig 6V+5 radar；无规划/控制/CARLA；dataset/code/weights 未发布且无许可；仅小规模真实子集适配；无 CARLA/fixed-rig6V/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_searav_radar_vision_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`；无 caches。
- 关键事实、Table 1–4 结果、无代码/未发布审计、arXiv nonexclusive 许可、未实测、路线断言通过。
