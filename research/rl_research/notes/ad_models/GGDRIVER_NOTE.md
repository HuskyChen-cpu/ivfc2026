# GGDriver：共享粗看 + 按轨迹凝视的感知无关规划（DINOv2 ViT-S/14+LoRA，4 相机、64 假设、3m 走廊投影路径对齐 patch 证据；WOD-E2E RFS8.110 / NAVSIM-v1 94.2 PDMS / NAVSIM-v2 navhard 48.6 EPDMS / Bench2Drive 72.18 DS、45.00% SR；paper CC BY 4.0；paper-only 无代码/权重；planner evidence-gating watchlist）

更新：2026-12-16  
来源：arXiv **2611.27330v1**（2026-11-20 09:09 UTC；cs.AI；comments **14 页/3 图/7 表**；HTML 全文 **7 编号表/3 图**；PDF 20,909KB 未下载、页数未本地核验；paper **CC BY 4.0**；无 venue/journal reference；作者 Jiawei Sun、Maosen Li、Jiamin Shi、Xiaoxu Zheng、Jiun Tian Hoe、Yechao Bai、Michael Bi Mi；作者单位在 abs/HTML 中未正常渲染且 PDF 未下载，未核实）；**paper-only** 无 repo/project/code/weights/data；GitHub 精确标题检索 **0**（2026-12-16）；snapshot 4 元数据文件；无本地 GPU/数据/CARLA/模型运行（**未实测**）。  
结论先行：GGDriver 是**感知无关（perception-free）的端到端驾驶规划器**（纯模仿学习，无语言/世界/奖励模型或感知标签）：核心观察是不同候选轨迹/机动需要查看不同视觉证据，而多数 E2E planner 让所有候选共享同一压缩场景表示。方法分两步：① **glance** 从共享场景特征产生 **M=64** 条轨迹假设（DINOv2 ViT-S/14 + LoRA，4 相机、block grid G=4、轨迹解码器/scorer 均 L=L_s=4 层；4 相机为 front/front-left/front-right/rear，WOD-E2E 取 8 环视中的 4 个）；② **gaze** 将每条轨迹周围 **w_c=3m** 走廊投影到相机视图，用所得几何 mask 在 backbone 原生分辨率上 attend 路径对齐 patch 特征（每个假设平均覆盖 64 个 block 中的 8.4 个），精化假设；scorer 对最终 proposal 再投影并按各自路径证据排序。**无需学习/标注 gaze mask：轨迹本身就是 mask**，只需轨迹与相机标定；该机制可原样加到 learned registers（DrivoR）、perception-supervised BEV（DiffusionDrive）和粗 image-token grid 三类场景表示上。结果（论文 HTML，未实测）：**WOD-E2E test Table1** GGDriver **RFS8.110 / 5s ADE2.682 / 3s ADE1.213**（scenario RFS Constr8.768、Inters8.224、Ped8.100、Cyc7.854），高于 DriveMA 8.075/2.662/1.163、NTR7.998/2.755/1.190、RAP ensemble8.043/2.646/1.174、IRL-VLA7.890、Poutine7.986、DrivoR 复现7.783/2.956/1.265、DrivePI7.516、AutoVLA7.557；论文称 5s ADE 与最佳相差 0.04m 内。**NAVSIM-v1 navtest Table2**：NC98.9 / DAC99.0 / TTC96.3 / Comf100 / EP91.5 / **PDMS94.2** vs DrivoR93.1、RAP-DINO（10×数据）93.8、DriveSuprim93.5、Hydra-MDP++91.0、DiffusionDrive88.1、human94.8（+1.1 PDMS over DrivoR，EP +2.4、DAC +0.7）。**NAVSIM-v2 navhard Table3**：**EPDMS48.6** vs DrivoR48.3、ZTRS(RL)48.1、GTRS-Dense45.0、RAP-DINO39.6、DiffusionDrive27.5、LTF24.4；论文称以 DrivoR registers 为 glance 时同一 gaze 达 **50.9 EPDMS**（Table6）。**Bench2Drive 闭环 Table4（220 路线，CARLA0.9.15）**：**DS72.18 / SR45.00% / Effi178.35 / Comf35.14 / Ability45.08** vs DriveTransformer63.46/35.01/100.64/20.78/38.60、DriveAdapter64.22/33.08、ThinkTwice62.44/31.23、TCP-traj59.90/30.00、UniAD-Base45.81/16.36、VAD42.35/15.00；论文称比最佳对比 planner DriveAdapter 高 8.0 DS、比 perception-supervised UniAD 高 26.4 DS，mean ability 最佳（merging/overtaking 优势最大，giving way 最弱），comfort 低于更慢的 UniAD/VAD。**Table5 gaze 消融（WOD-E2E RFS / NAVSIM-v1 PDMS）**：glance only7.87/88.21 → decoder gaze7.93/90.41 → scorer gaze8.02/92.63 → both path gaze8.07/94.20；**随机等量 patch 7.71/83.23（比无 gaze 更差）**、**全部 64 blocks（19.0k patches）7.98/90.15（差于路径 gaze）**；scorer-only 相对 glance +0.15 RFS/+4.4 PDMS，decoder-only +0.06/+2.2，两者互补。**Table6 跨表示**：DrivoR registers +gaze 93.8 PDMS（+0.7）/50.9 EPDMS（+2.6）；DiffusionDrive BEV +gaze +2.0 PDMS/+2.6 EPDMS；token grid +6.0 PDMS；有 gaze 时 token grid 在 NAVSIM-v1 比 registers 高0.4 PDMS、navhard 低2.3 EPDMS；无 gaze 时 token grid 更弱（88.2 vs 93.1）。**Table7 开销（NAVSIM-v1 672×1148，4 相机，单 H200 batch1）**：40.8→53.6M 参数（+12.8M）、56.5→68.9ms（+12.4ms，+22%）、head GFLOPs 2.2→40.5（total+2.1%，backbone 1852.4 不变）、peak memory 504→593MiB（+89）、weights 188→237MiB（+49）。**审计/边界/局限**：**paper-only**；arXiv abs/HTML 无 repo/project/checkpoint/data URL；GitHub 精确标题检索 0；无代码/权重/数据；snapshot 4 元数据文件；`test_ggdriver_contract.py` 通过；paper CC BY 4.0；外部 WOD-E2E/NAVSIM v1/v2/Bench2Drive/DrivoR/DiffusionDrive/ResNet/ViT/DINOv2/LoRA 条款独立；局限：gaze 只获取路径沿线证据，路径外线索仅通过粗 scene tokens；依赖准确相机标定；闭环仅仿真（Bench2Drive 220 路线）；4 相机（非 S7 fixed-rig 6V+LiDAR+5radar；WOD-E2E 用 8 相机中 4 个）；giving way 最弱、comfort 低于慢速基线；作者单位未从 abs/HTML 取得；无本地 GPU/数据/CARLA。**S7/S5 规划器架构/感知无关证据门控 watchlist**（路径对齐 patch 精化/排序、跨表示泛化、候选排序消融与开销透明；非 S7 6V 可部署候选/S5 教师，不改 S7 顺序/SafeDriveVLA fallback/S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **GGDriver: Glance at What Is Shared, Gaze at What Differs for Perception-Free Planning** |
| arXiv/状态 | **2611.27330v1**（2026-11-20 09:09 UTC；cs.AI；comments 14 页/3 图/7 表；HTML 7 编号表/3 图；PDF 20,909KB 未下载、页数未本地核验；paper **CC BY 4.0**；无 venue/journal ref） |
| 作者/单位 | Jiawei Sun、Maosen Li、Jiamin Shi、Xiaoxu Zheng、Jiun Tian Hoe、Yechao Bai、Michael Bi Mi；作者单位未在 arXiv abs/HTML 正常渲染，PDF 未下载 |
| 代码/数据 | **paper-only** 无 repo/project/code/weights/data；GitHub 精确标题检索 0；snapshot 4 元数据文件 |
| 方法/I-O | DINOv2 ViT-S/14+LoRA；4 相机（front/front-left/front-right/rear；WOD-E2E 4/8 相机）；G=4 block grid；decoder/scorer L=L_s=4；M=64 假设；3m 走廊投影到相机视图→路径对齐 patch 证据→精化/scorer 重投影排序；纯 IL；无语言/世界/奖励模型/感知标签 |
| 评价 | WOD-E2E test（RFS/ADE）；NAVSIM-v1 navtest（PDMS）；NAVSIM-v2 navhard（EPDMS）；Bench2Drive 220 路线 CARLA0.9.15 闭环（DS/SR/Effi/Comf/Ability）；gaze 消融/跨表示/开销；无本地运行 |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法**：见上（glance 共享场景→64 假设；gaze 路径走廊 mask attend 原分辨率 patch；scorer 路径证据重排序；仅需轨迹+标定；三类场景表示通用）。
- **关键结果**：

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table1 WOD-E2E test | GGDriver RFS8.110/5s ADE2.682/3s ADE1.213；scenario Constr8.768/Inters8.224/Ped8.100/Cyc7.854；vs DriveMA8.075/RAP8.043/NTR7.998/DrivoR复现7.783 | RFS 最高；5s ADE 与最佳差 0.04m 内 |
| Table2 NAVSIM-v1 | GGDriver NC98.9/DAC99.0/TTC96.3/Comf100/EP91.5/PDMS94.2 vs DrivoR93.1/RAP-DINO93.8/DriveSuprim93.5/Hydra-MDP++91.0/DiffusionDrive88.1/Human94.8 | +1.1 PDMS over DrivoR；EP+2.4/DAC+0.7 |
| Table3 NAVSIM-v2 navhard | GGDriver EPDMS48.6 vs DrivoR48.3/ZTRS48.1/GTRS-Dense45.0/RAP-DINO39.6/DiffusionDrive27.5/LTF24.4 | DrivoR registers glance 时 50.9（Table6） |
| Table4 Bench2Drive | GGDriver DS72.18/SR45.00%/Effi178.35/Comf35.14/Ability45.08 vs DriveTransformer63.46/35.01/DriveAdapter64.22/33.08/UniAD45.81/16.36/VAD42.35/15.00 | 220 路线；merging/overtaking 优势最大，giving way 最弱；comfort 低于慢速基线 |
| Table5/6/7 | gaze消融 glance7.87/88.21→scorer8.02/92.63→both8.07/94.20；random7.71/83.23；all64 7.98/90.15；DrivoR+0.7 PDMS/+2.6 EPDMS；DiffusionDrive+2.0/+2.6；token grid+6.0；40.8→53.6M、56.5→68.9ms、peak+89MiB | scorer gaze 收益约为 decoder 2.5×；随机/全量 patch 干扰 |
| 局限/许可 | 仅路径沿线证据/路径外靠粗 token；需准确标定；闭环仅仿真；4 相机；无代码/权重；CC BY 4.0；无本地 GPU/CARLA | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：**paper-only**；arXiv abs/HTML 无 code/project/dataset/checkpoint URL；GitHub 精确标题检索 **0**；无源码/权重/数据；paper **CC BY 4.0**；外部 WOD-E2E/NAVSIM v1/v2/Bench2Drive/DINOv2/DrivoR/DiffusionDrive 条款独立；snapshot 4 元数据文件；`test_ggdriver_contract.py` 通过；无本地 GPU/数据/CARLA。
2. **代码级边界**：无源码/训练配置/权重；方法/Table1–7 结果均为论文 HTML 报告，无法 AST/运行复现；作者单位元数据缺失。
3. **边界**：4 相机感知无关规划器；非 S7 fixed-rig 6V+LiDAR/5radar/S5 work-zone/LEAD；B2D 评测 220 路线（未指定 0.0.4 protocol）；WOD-E2E/NAVSIM 主结果非 CARLA 闭环。

---

## 4. 对 S7/S5 的判断

**S7/S5：规划器架构/感知无关证据门控 watchlist，不是部署候选/教师。**
- 可借鉴：① 用轨迹走廊作为几何 attention mask，将候选假设与原生分辨率 patch 证据绑定，无需学习 mask/感知标签；② scorer-only 证据重排序收益高于仅 refinement，支持“先精化后按路径证据重排”；③ 随机/全量 patch 均更差，证明证据需与假设空间对齐；④ 跨 registers/BEV/token grid 的通用性和完整开销报告；⑤ 对 WOD-E2E/NAVSIM-v1/v2/B2D 四类 benchmark 的分场景结果。
- 不可直接用于 S7/S5：无代码/权重/数据；4 相机（非 S7 6V+LiDAR/radar）；依赖准确相机标定；路径外线索弱；B2D 仅 220 路线仿真；非固定 rig/S5 work-zone/LEAD；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_ggdriver_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/元数据，无代码/GPU/数据集/CARLA）：

```text
OK: GGDriver paper/HTML metadata/license contract check (CPU only).
  arXiv 2611.27330v1 (2026-11-20, cs.AI, comments 14 pages/3 figures/7 tables; HTML 7 tables/3 figures; PDF 20,909KB not downloaded; paper CC BY 4.0; no venue/journal ref; affiliations not rendered)
  paper-only: no code/weights/checkpoint/data/repo found; GitHub exact-title search 0; snapshot 4 metadata files; no GPU/WOD-E2E/NAVSIM/B2D/CARLA run
  method: perception-free DINOv2 ViT-S/14+LoRA planner; 4 cameras, G=4 block grid, L=L_s=4 decoder/scorer, M=64 hypotheses, 3m corridor projected into camera views for path-aligned patch evidence; glance creates hypotheses, gaze refines and scorer re-projects/ranks; pure IL/no language/world/reward model/perception labels; camera calibration + trajectory only
  results (paper HTML, 未实测): WOD-E2E RFS8.110/5s ADE2.682 vs DriveMA8.075/RAP8.043; NAVSIM-v1 PDMS94.2 vs DrivoR93.1/DriveSuprim93.5/RAP-DINO93.8; NAVSIM-v2 navhard EPDMS48.6 vs DrivoR48.3/ZTRS48.1 (DrivoR registers glance 50.9); Bench2Drive 220 routes DS72.18/SR45.00% vs DriveTransformer63.46/35.01%; gaze ablation glance7.87/88.21 -> both8.07/94.20 (random7.71/83.23/all64 7.98/90.15); cost +12.8M params/+12.4ms/+89MiB
  caveats along-path gaze only/off-path cues via coarse tokens/needs calibration/closed-loop simulation only/4 cameras not fixed-rig 6V/no code/affiliations unavailable; planner-architecture/perception-free evidence-gating watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/ggdriver/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.27330v1、cs.AI、2026-11-20、comments 14 页/3 图/7 表、HTML 7 表/3 图、paper CC BY 4.0、作者列表、无 venue/journal ref；
- 方法（glance/gaze、DINOv2 ViT-S/14+LoRA、4 相机/64 假设/3m 走廊、三类场景表示泛化）、Table1–7 结果与开销、局限；
- 无代码/权重/数据 repo、GitHub 精确标题检索 0、snapshot 4 文件、非 S7 6V/S5/LEAD 边界；未实测。

### 没证明

- 代码/模型/权重复现；WOD-E2E/NAVSIM/Bench2Drive 数据与 Table1–7 复现；作者单位/真实硬件延迟/其他标定条件/闭环 sim-to-real；S7/S5 迁移。**未实测**。

---

## 7. 参考

- <https://arxiv.org/abs/2611.27330>
- <https://arxiv.org/html/2611.27330>
- `repos/ad_models/ggdriver/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_ggdriver_contract.py`
