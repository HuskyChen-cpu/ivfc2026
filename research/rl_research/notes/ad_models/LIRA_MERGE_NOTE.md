# LiRA-Merge：LiDAR-RADAR 3D 检测的在线模型合并与测试时模态重平衡（AAAI 2027；官方 repo 仅 README/图片、无 LICENSE/代码；LiDAR-RADAR 感知鲁棒性 watchlist）

更新：2026-12-16  
来源：arXiv **2612.21097v1**（2026-12-13；21 页 extended version with appendix；cs.CV 主类/cs.LG；paper **arXiv nonexclusive-distrib 1.0** + **AAAI 2027 copyright notice**；**AAAI 2027 accepted**）；作者 Wooseong Jeong*、Yuyeong Chae*、Kuk-Jin Yoon†（KAIST，*共同一作，†通讯）；官方 repo **`wooseong97/LiRA-Merge`** 经 GitHub API 核验：**无 LICENSE（license null），仅 README.md（2545 字节）+ docs/overview.png（469 KB），无代码/权重/数据**，commit `08c5bdd6a1c9c6636f0445f8145f93d1370727db`（2026-12-08）；README 称 AAAI 2027 accepted、“Code will be released”，且 arXiv badge 写 coming soon（但 arXiv 2612.21097 已存在）；无本地运行（**未实测**）。  
结论先行：LiRA-Merge 是面向 **LiDAR-RADAR 3D 目标检测**的**在线测试时自适应（TTA）/模型合并**方法（感知鲁棒性方法；非规划器/CARLA 环境）。问题：LiDAR-RADAR 检测器通常学固定融合策略，但恶劣天气改变两模态相对可靠性，传感器故障会完全移除一个模态；现有 online TTA/model merging 在恶劣天气/完整模态丢失下易失效或代价高。方法：**Stage 1** 从共同源检测器 θ0 构造 K=3 个源派生 **modality-reliance experts**（Full、LiDAR-only、RADAR-only，短源侧微调时冻结模态 encoder），得到编码不同 LiDAR-RADAR 依赖模式的 task vectors τ_i=θ_i−θ0，限定在 **cross-modal interaction 与 detection-head layers**；**Stage 2** 在线部署时把参数更新限制在这些 task-vector 张成的方向内，**仅优化 merging weights**（熵最小化，target stream 无标签、先预测后更新、无 replay）；task-vector 方向固定、模态 encoder/检测器冻结（仅合并系数变化）；轻量源训练 **Modality-availability Router (MRR)** 读取 4 帧传感器窗口，根据可用传感器（Full / 缺 LiDAR −L / 缺 RADAR −R）路由 BN 统计与系数初始化。评测：K-RADAR（35,000 帧同步 4D RADAR+LiDAR）、View of Delft（8,642 多模态帧）、nuScenes（1,000 scenes）；BEVFusion/L4DR；离线合并基线（WA/Task Arithmetic/TIES/AdaMerging/DARE-TIES）与 online TTA 基线（Tent/CoTTA/MemCLR/DPO/Reg-TTA3D/CodeMerge/MOS）。论文结果（未实测）：**Table 1 K-RADAR clear→adverse weather 平均 APBEV/AP3D**：BEVFusion 源检测器 62.90/52.40；Tent 62.72/50.31；CodeMerge 63.68/36.17；LiRA-Merge **70.19/55.92**（Overcast83.76/71.79、Fog82.21/59.26、Rain78.54/60.39、Sleet34.45/24.33、Light Snow79.37/69.66、Heavy Snow62.81/50.08），较最强 online APBEV +6.51（vs CodeMerge）、AP3D +5.61（vs Tent）。**Table 2 复合天气+完整模态丢失平均 APBEV/AP3D**：源检测器 −R 64.02/53.75、−L **1.67/0.35**（缺 LiDAR 近崩溃）；LiRA-Merge −R **63.62/53.33**（与源相当）、−L **53.55/40.52**；CodeMerge −R64.80/51.22、−L51.22/33.32；Task Arithmetic −R65.05/50.53、−L50.53/30.42；缺失 LiDAR 较 CodeMerge +2.33 APBEV/+7.20 AP3D。**Table 3 效率**（完整全传感器 K-RADAR Fog stream 端到端时间）：LiRA-Merge **372.00 s** vs CoTTA739.97、DPO920.35、MemCLR965.88、MOS1038.12、CodeMerge1044.43、Tent1546.48、Reg-TTA3D3759.36；较最快 competing online 方法 CoTTA **1.99× speedup**，单 RTX A6000/stream。**Table 4 消融**（恶劣天气+缺失模态平均）：Source32.84/27.05；Task Arithmetic fixed57.79/42.09；Matched Expert55.15/43.14；Tent online BN47.86/38.48；LiRA w/o router57.68/41.69；LiRA+encoders57.96/46.74；**LiRA-Merge 58.59/46.93**（较 Matched Expert +3.79 AP3D、较 Task Arithmetic +4.84、较无 router +5.24）。VoD missing-modality 最强（缺 LiDAR 时 Car-Easy31.74/Pedestrian-Easy40.08 vs 最佳 offline merging16.70/20.00）；nuScenes 见附录 Table10；MRR 在预定义模态切换边界观测零帧路由滞后；online adaptation 约 4.0% 在线时间（附录）。局限：仅两种 3D 模态（更多模态增大依赖配置/专家池，需 factorized/shared expert bases）；构建专家池需分别短源侧微调与存储 Full/LiDAR-only/RADAR-only 三专家；2D 相机模态/光照/镜头退化未涉及；无代码/权重。边界：感知-only、非 planner/CARLA 闭环/S7 fixed-rig 6V+1LiDAR+5radar/S5 work-zone/LEAD；K-RADAR 4D RADAR+LiDAR 与 S7 配置不同；需源专家微调+检测器权重+GPU；repo 仅 README+图片、无 LICENSE。**S7/S5 LiDAR-RADAR 感知鲁棒性/TTA watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **LiRA-Merge: Online Model Merging for Test-Time Modality Rebalancing in LiDAR-RADAR 3D Detection** |
| arXiv/状态 | **2612.21097v1**（2026-12-13；21页 extended version with appendix；cs.CV 主类/cs.LG；arXiv nonexclusive-distrib 1.0；**AAAI 2027 accepted**，©2027 AAAI） |
| 作者/单位 | Wooseong Jeong*、Yuyeong Chae*、Kuk-Jin Yoon†（KAIST；*共同一作，†通讯） |
| 代码/权重 | 官方 repo `wooseong97/LiRA-Merge`（GitHub API 核验）：**无 LICENSE（license null），仅 README.md（2545字节）+docs/overview.png（469KB），无代码/权重/数据**；commit `08c5bdd6a1c9c6636f0445f8145f93d1370727db`（2026-12-08）；README "Code will be released"；snapshot 仅 4 元数据文件；K-RADAR/VoD/nuScenes 数据与检测器权重未下载 |
| 依赖 | K-RADAR 35,000 帧同步 4D RADAR+LiDAR；VoD 8,642 多模态帧；nuScenes 1,000 scenes；BEVFusion/L4DR；单 RTX A6000/stream 计时；无本地环境/权重/GPU |

---

## 2. 方法/结果（论文，未实测）

- **方法**：见上（source-derived modality-reliance experts/task vectors；cross-modal interaction + detection-head layer 限定；online merge weights 熵最小；MRR sensor-availability router 路由 BN stats/系数初始化；先预测后更新无 replay）。
- **结果表**：

| 结果（论文，未实测） | 数值 | 说明 |
|---|---|---|
| K-RADAR weather avg Table 1（APBEV/AP3D） | 源 BEVFusion 62.90/52.40；Tent 62.72/50.31；CodeMerge 63.68/36.17；**LiRA-Merge 70.19/55.92** | 分天气：Overcast83.76/71.79、Fog82.21/59.26、Rain78.54/60.39、Sleet34.45/24.33、Light Snow79.37/69.66、Heavy Snow62.81/50.08；离线合并 TIES62.20/36.10、Task Arithmetic62.10/27.80、WA63.00/27.80、AdaMerging61.40/25.40、DARE-TIES61.90/27.70；CoTTA33.63/9.38、MemCLR9.28/2.81、DPO19.86/7.75、Reg-TTA3D42.95/20.46、MOS36.74/24.83；较最强 online APBEV +6.51、AP3D +5.61 |
| K-RADAR 复合天气+缺模态 avg Table 2 | 源 −R64.02/53.75、−L**1.67/0.35**；LiRA **−R63.62/53.33、−L53.55/40.52** | CodeMerge −R64.80/51.22、−L51.22/33.32；Task Arithmetic −R65.05/50.53、−L50.53/30.42；缺 LiDAR 较 CodeMerge +2.33 APBEV/+7.20 AP3D；缺 RADAR 与源相当 |
| 效率 Table 3（Fog stream 端到端 s） | **LiRA-Merge 372.00** | CoTTA739.97（最快 competing online）、DPO920.35、MemCLR965.88、MOS1038.12、CodeMerge1044.43、Tent1546.48、Reg-TTA3D3759.36；1.99× speedup vs CoTTA；单 RTX A6000/stream |
| 消融 Table 4（avg adverse+missing） | Source32.84/27.05；Task Arithmetic57.79/42.09；Matched Expert55.15/43.14；Tent47.86/38.48；LiRA w/o router57.68/41.69；LiRA+encoders57.96/46.74；**LiRA-Merge58.59/46.93** | 较 Matched Expert +3.79 AP3D、较 Task Arithmetic +4.84、较无 router +5.24；说明 router 提供 adaptation-aware 初始状态而非仅选专家；扩到 encoder 更新不提升（57.96/46.74） |
| 跨数据集 | VoD 缺模态全类/难度/条件最强；缺 LiDAR Car-Easy31.74/Pedestrian-Easy40.08 vs 最佳 offline16.70/20.00 | nuScenes 结果附录 Table10；K-RADAR→VoD transfer；MRR 预定义边界零帧路由滞后；online adaptation 约 4.0% 在线时间 |

- **局限**：仅 LiDAR+RADAR 两模态；扩展更多模态会使依赖配置/专家池组合爆炸（需 factorized/shared expert bases）；构建三专家需分别短源侧微调与存储成本；2D 相机模态/光照/镜头退化未覆盖。

---

## 3. 代码级审计/许可/边界

1. **可用性**：官方 repo `wooseong97/LiRA-Merge` 经 GitHub API 核验仅 README.md（2545 B）+ docs/overview.png（469 KB）、无 LICENSE、无代码/权重/数据；commit `08c5bdd6a1c9c6636f0445f8145f93d1370727db`；README 称 code will be released；arXiv badge 与已存在 arXiv 不一致（caveat）；snapshot 仅 4 元数据文件；`test_lira_merge_contract.py` 静态检查通过；无 GPU/CARLA/数据。
2. **许可**：paper arXiv nonexclusive-distrib 1.0 + AAAI 2027 copyright；repo 无 LICENSE；K-RADAR/VoD/nuScenes 与 BEVFusion/L4DR 权重条款独立且未下载。
3. **边界**：感知鲁棒性/TTA 方法（LiDAR-RADAR 3D 检测），非规划器/动作策略/CARLA 环境；无 6×2 waypoint/route；K-RADAR 4D RADAR+LiDAR 非 S7 fixed-rig 6V+1LiDAR+5radar；无 S5 work-zone/LEAD；需源专家微调/权重/GPU；非可部署模型或教师。

---

## 4. 对 S7/S5 的判断

**S7/S5：LiDAR-RADAR 感知鲁棒性/TTA watchlist，不是部署候选/教师。**
- 可借鉴：① 用源派生 modality-reliance task vectors 表达不同传感器依赖模式，并只在其张成方向/交互+检测头层内做在线合并，避免无约束 TTA 漂移；② 用传感器可用性 router 路由 BN 统计/系数初始化以处理完整模态丢失；③ 缺失模态/恶劣天气下的鲁棒性评测与 wall-clock 效率对照；④ 对 S7 多雷达+LiDAR 传感器降级/失效的 safety fallback 评测思路（仅参考，不直接适配）。
- 不可直接用于 S7/S5：无代码/权重/LICENSE；感知-only 非 planner/动作/CARLA0.9.16闭环；K-RADAR 4D RADAR+LiDAR/VoD/nuScenes 与 S7 fixed-rig 6V+1LiDAR+5radar 配置/数据不同；需要三专家源侧微调/存储/GPU；无 6×2 waypoint；无 S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_lira_merge_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/K-RADAR/VoD/nuScenes/权重/数据）：

```text
OK: LiRA-Merge paper/repo-placeholder contract check (CPU only).
  arXiv 2612.21097v1 (2026-12-13, 21 pages extended+appendix, cs.CV/cs.LG; AAAI 2027 accepted; arXiv nonexclusive-distrib 1.0 + AAAI ©2027; KAIST)
  repo wooseong97/LiRA-Merge placeholder README.md 2545B + docs/overview.png only, NO LICENSE (GitHub API null), commit 08c5bdd6a1c9c6636f0445f8145f93d1370727db; 'Code will be released'; no code/weights/data; no GPU/CARLA
  method online TTA/model merging of source-derived modality-reliance task vectors (Full/LiDAR-only/RADAR-only) restricted to cross-modal interaction + detection-head layers; entropy-min merge-weight updates; sensor-availability router/BN stats
  results K-RADAR weather avg 70.19/55.92 APBEV/AP3D vs BEVFusion 62.90/52.40, Tent 62.72/50.31, CodeMerge 63.68/36.17; missing modality -R 63.62/53.33, -L 53.55/40.52 vs source -L 1.67/0.35; Fog stream 372s vs CoTTA 740s (1.99x); ablation 58.59/46.93
  caveats perception-only LiDAR-RADAR TTA not planner/CARLA closed-loop/fixed-rig6V/S5 work-zone; no code/weights/LICENSE; K-RADAR 4D radar+LiDAR not S7 6V+5radar; LiDAR-RADAR perception watchlist; 未实测
```

事实文件：`repos/ad_models/lira_merge/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.21097v1、21页面含附录、AAAI 2027 accepted、arXiv nonexclusive-distrib 1.0 + AAAI ©2027、作者/单位；
- 官方 repo 仅 README+overview 图片、无 LICENSE/代码/权重/数据、commit 08c5bdd；
- 方法、K-RADAR/VoD/nuScenes 结果、efficiency/ablation/局限与无 CARLA/S7/S5 边界。

### 没证明

- LiRA-Merge 代码/权重复现、K-RADAR/VoD/nuScenes 训练推理、时间/显存复现、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.21097>
- <https://github.com/wooseong97/LiRA-Merge>
- `repos/ad_models/lira_merge/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_lira_merge_contract.py`
