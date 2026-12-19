# An Adaptive Multi-Agent Framework for Decentralized Bounding-Box Fusion in Object Detection（arXiv 2612.15425v1；European Journal on Artificial Intelligence accepted Dec 7 2026；UPHF/CNRS LAMIH/CEREMA/INSA Rouen；Alaa Daoud*/Hiba Alqasir/Corentin Bunel/Maxime Gueriau；AWBF 多智能体边界框融合：每个 bbox 为 autonomous BoundingBox Agent + shared blackboard + Model-specific/Coordinator/Data-processing agents；cooperative AWBF（与 WBF 等价）/auction competition/adaptive multi-round negotiation/Incremental AWBF；COCO 2017 val 21 异构 detector：WBF/AWBF AP .489/AR100 .708 相同、competition .478/.696、negotiation .468/.673；runtime WBF 6m19s/AWBF 7m09s/negotiation 31m54s；HTML 6 编号表/8 编号图+2 算法，paper CC BY-NC-SA 4.0；官方 repo anr-multitrans/AWBF MIT LICENSE 1,081B commit b6f8a0bf46f2c33ca227a5c8901c4f7e92cdd401；snapshot root 6 + code/ 67 files/315,374B；CPU tests 50 passed/1 skipped + sample smoke 通过；S7/S5 detection post-processing/decentralized fusion watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.15425v1**（提交 2026-12-09T18:25:44Z；cs.CV；comments **Accepted manuscript, on Dec. 7th 2026, The European Journal On Artificial Intelligence**；无 journal_ref/DOI；HTML **6 编号表/8 编号图 + Algorithm 1/2**（Tables 1–6；Figs. 1–8；alg1/alg2）；PDF 未下载、页数未本地核验；paper **CC BY-NC-SA 4.0**（HTML 页脚 License: CC BY-NC-SA 4.0））；4 作者 Alaa Daoud^1、Hiba Alqasir^1、Corentin Bunel^2、Maxime Gueriau^3（1 Université Polytechnique Hauts-de-France/INSA Hauts-de-France/CNRS UMR 8201-LAMIH, Valenciennes；2 CEREMA ENDSUM, Le Grand-Quevilly；3 INSA Rouen Normandie/Univ Rouen/Univ Le Havre/LITIS UR 4108；* 通讯 `alaa.daoud@uphf.fr`）；官方 repo **`https://github.com/anr-multitrans/AWBF`**（**MIT** LICENSE 1,081B；GitHub API MIT；default branch **master**；main commit **`b6f8a0bf46f2c33ca227a5c8901c4f7e92cdd401`**，2026-07-08T14:02:34Z；created 2024-05-15T13:21:30Z；pushed 2026-07-08T14:02:34Z；API 12,979KB；0 stars/2 forks/0 open issues；100 commits page fetched；基于 ZFTurbo Weighted-Boxes-Fusion 派生）；tree **1204 entries/1062 blobs/17,866,353B**；**curated snapshot root 6 + `code/` 67 files/315,374B**（exclusions 995 files 17,550,979B = awbf_env 948/13,616,126B + pycache 36/156,734B + notebooks 3/2,646,016B + images 6/1,099,272B + data 1/63B + db 1/32,768B；无 weights/datasets；**未实测**）。

结论先行：AWBF 把 **bounding-box fusion 重构为去中心化多智能体协调问题**：每个候选检测框为一个 **BoundingBox Agent**（封装空间坐标/confidence/detector id/reliability、本地交互逻辑），通过共享 **blackboard** 交换信息；辅助 **Model-specific Agents**（导入 detector 输出/模型可靠性）、**Coordinator Agents**（初始化/监督/收集）、**Data-processing Agents**（准备/分发/输出）。Agent 生命周期：initializing→exploring→selecting→coordinating→acting。支持可配置协调机制：① **decentralized cooperative WBF (AWBF)**（Algorithm 1；按类别/IoU 预聚类，局部交互）；② **auction/competition**（Algorithm 2；attack-defense force + cooperation threshold T + winner 自动判定）；③ **adaptive multi-round negotiation**（T、proposal adjustment weight W、最大轮数 Rmax）；④ **Incremental AWBF**（每 cluster 维护 running fusion state，O(k) 线性融合、常量额外内存）。实现为 Python（fork WBF codebase）；在 MS COCO 2017 validation 上使用 **21 个异构 detector** 输出（EfficientNet B0–B7 及 -m、DetRS/DetRS-m、resnet50/-m、yolo）按官方 pycocotools 协议评测。结果（HTML v1，**未实测**）：**Table 1 全基准 adaptive mode T=0.5**：WBF **AP .489/AP50 .673/AP75 .538/APs .349/APm .536/APl .615/AR1 .376/AR10 .639/AR100 .708/ARs .584/ARm .746/ARl .834**；AWBF **完全相同**；Incremental AWBF .489/.673/.536/.348/.536/.615/.376/.639/.709/.586/.746/.834；AWBF-Competition .478/.658/.523/.332/.524/.627/.376/.628/.696/.569/.735/.826；AWBF-Negotiation .468/.663/.509/.320/.517/.606/.371/.612/.673/.532/.715/.811。**500-image subset competitive T=0**：WBF .673/.894/.709/.605/.731/.846/.471/.627/.846/.8/.85/.867；AWBF .610/.660/.625/.610/.766/.675/.395/.676/.745/.664/.706/.819；AWBF-Competition .651/.666/.590/.322/.636/.632/.375/.685/.764/.653/.743/.840；AWBF-Negotiation .626/.684/.640/.622/.780/.701/.413/.718/.778/.684/.741/.859。**Table 2 CPU-only 硬件**：Intel Core Ultra 9 185H 16 cores/32GB/1TB NVMe/RTX 2000 Ada 8GB 未用/64-bit Windows。**Table 3 runtime**：WBF 6m19s；AWBF 7m09s；AWBF-Competition 7m46s；Incremental AWBF 8m47s；AWBF-Negotiation 31m54s。**Table 4 消融**（AP/AR100）：WBF .489/.708；AWBF .489/.708；Incremental AWBF .489/.708；AWBF-Competition .478/.696；AWBF-Negotiation .468/.673；AWBF-Compet-Inc .258/.555；AWBF-Nego-Inc .247/.542。**Table 5 pilot bootstrap**（10 replicates ×500 images）：WBF .5248 [.5073,.5388]；AWBF/Incremental 相同；competition .5145（−.0103）；negotiation .5023（−.0225）；inc .2804/.2667。**Table 6 30 bootstrap replicates ×1000 images**：WBF/AWBF/Incremental .5129 [.4987,.5308]；competition .5021（−.0108）；negotiation .4910（−.0219）；inc .2745/.2622。**CPU-only 审计（2026-12-19）**：46/46 Python AST；`pytest tests/` **50 passed, 1 skipped**, 6 warnings in 1.81s；`scripts/reproduce_paper_results.py --sample --output-dir /tmp/opencode/awbf_sample_out` exit 0（fusion/export only，无 annotations 跳过 COCO metrics；各方法 2 detections；WBF vs AWBF equivalence identical、AWBF vs Incremental max diff 4.44e-16）；本地 numpy/numba/pytest/matplotlib/scipy；未跑 GPU/CUDA/CARLA/COCO benchmark 下载/权重；无 caches。局限：无 dedicated Limitations 节；Discussion 指 WBF 已强、提升空间有限；negotiation 可改善 small/medium/recall@.5、competition 抑制小目标；T/W/Rmax 影响适配，W 最优 [.15,.4]，超过 5 轮增益有限，W=.7 收敛原因未知；仅 COCO 2017 val + 21 WBF 基准 detectors；单台 Windows 笔记本 CPU；negotiation runtime 5× WBF；incremental+competition/negotiation AP 掉点明显；无 AD 专用 detector/CARLA/fixed-rig/S5；**S7/S5 detection post-processing/decentralized fusion watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **An Adaptive Multi-Agent Framework for Decentralized Bounding-Box Fusion in Object Detection** |
| arXiv/状态 | **2612.15425v1**（2026-12-09T18:25:44Z；cs.CV；comments Accepted manuscript Dec 7 2026 European Journal on Artificial Intelligence；无 journal ref/DOI；HTML 6 编号表/8 编号图+2 算法；paper CC BY-NC-SA 4.0） |
| 作者/单位 | Alaa Daoud*、Hiba Alqasir、Corentin Bunel、Maxime Gueriau；UPHF/INSA Hauts-de-France/CNRS LAMIH；CEREMA ENDSUM；INSA Rouen/Univ Rouen/Univ Le Havre/LITIS；* alaa.daoud@uphf.fr |
| 项目/代码/许可 | 官方 repo **anr-multitrans/AWBF** **MIT** LICENSE 1,081B；master commit `b6f8a0bf46f2c33ca227a5c8901c4f7e92cdd401`（0 stars/2 forks；tree 1204 entries/1062 blobs/17,866,353B；snapshot root 6 + code/ 67 files/315,374B；exclusions 995 files 17,550,979B；无权重/数据） |
| 方法/结果 | AWBF multi-agent blackboard/coordination（cooperative/competition/negotiation/incremental）；COCO 2017 val 21 detectors：WBF/AWBF AP .489/AR100 .708 相同、competition .478/.696、negotiation .468/.673；runtime 6m19s/7m09s/31m54s；**未实测** |

---

## 2. 方法/结果（论文 HTML v1 + 代码审计，未实测）

- **Method**：BoundingBox Agent + shared blackboard + Model-specific/Coordinator/Data-processing agents；cooperative WBF（cluster 预聚类）、competition（attack-defense、T）、multi-round negotiation（T/W/Rmax）、Incremental AWBF（O(k) running state）；21 COCO detectors。
- **Results**：Table 1 全基准 WBF=A WBF=Incremental AP .489/AR100 .708；competition .478/.696；negotiation .468/.673；Table 3 runtime WBF 6m19s/AWBF 7m09s/Negotiation 31m54s；Table 5/6 bootstrap 与 WBF 完全一致（.5129 [.4987,.5308]）；competition/negotiation 小幅下降；Table 4 inc+competition/negotiation 大幅下降。
- **CPU-only**：46 AST 通过；pytest 50 passed/1 skipped（1.81s）；sample smoke exit 0；无 GPU/CUDA/CARLA/权重/数据；无 caches。
- **局限**：无 dedicated Limitations；WBF 强、negotiation 改善小/中目标 recall 但慢 5×；competition/incremental 组合掉点；仅 COCO 2017 val；无 AD/CARLA；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo **anr-multitrans/AWBF** verified（master commit b6f8a0bf46f2c33ca227a5c8901c4f7e92cdd401；MIT LICENSE 1,081B；tree 1204 entries/1062 blobs/17,866,353B；curated snapshot root 6 + code/ **67 files/315,374B**；exclusions 995 files 17,550,979B；无 weights/datasets）。
2. **CPU-only 审计（2026-12-19）**：46/46 Python AST、pytest 50 passed/1 skipped、sample reproduce smoke exit 0；无 GPU/CUDA/CARLA/数据/权重；无 caches。
3. **许可**：paper **CC BY-NC-SA 4.0**；repo **MIT**（fork 自 ZFTurbo Weighted-Boxes-Fusion）；COCO benchmark 外部数据。
4. **边界**：COCO 边界框融合/后处理评测，非 AD policy/CARLA 闭环/固定 rig；无 S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：detection post-processing/decentralized bounding-box fusion watchlist；不是策略/教师。**
- 可借鉴：BoundingBox Agent + shared blackboard 架构；cooperative/competition/negotiation/incremental 协调机制；WBF 数学等价验证 + bootstrap 稳定性；CPU-only 可复现测试/样例 smoke；模块化 agent 生命周期。
- 不可直接用于 S7/S5：仅 COCO 2017 val 21 detector 后处理，无 3D/时序/AD 专用检测器或 CARLA；negotiation 慢 5×，incremental+competition/negotiation 掉点；无 CARLA/fixed-rig/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_awbf_bbox_fusion_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6 + `code/` 67 files/315,374B**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`；exclusions 995 files 17,550,979B；无 weights/datasets/caches）。
- 关键事实、Tables 1–6 数字、repo MIT/commit/文件数、pytest/smoke 结果、未实测、路线断言通过。
