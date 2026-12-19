# CrossViewReasoner / Spatial Reasoning for Active Perception（arXiv 2612.28172v1；ShanghaiTech University；Zhongyao Tuo/Ruiqi Yao/Xuming He/Yujiao Shi；cross-view 3D-grounded hierarchical spatial QA（L1/L2/L3）微调 VLM（Qwen3.6-27B+QLoRA）→ prompt-only 迁移到 candidate/direct viewpoint planning 与 sequential active reconstruction；SpatialUAV 13 tasks zero-shot overall 58.05 vs Base Qwen 46.62；CARLA UAV C50T/F50T 94.27/95.61、ground C+50/F+50 87.01/91.89；real campus coverage 92.38%/PSNR 20.73；HTML 4 编号表/6 图，paper arXiv nonexclusive-distrib 1.0；官方 repo ZhongyaoTuo/CrossViewReasoner MIT LICENSE 1,091B commit 446eb02f421dca7b3404e4d0f9298f8751872199；snapshot root 6 + code/ 25 files/74,409B；offline 11/11 tests pass + fixture/validate；CrossView3D dataset/model checkpoints/training/inference/eval code Coming soon；S7/S5 active perception/data acquisition watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.28172v1**（提交 2026-12-17T08:28:32Z；cs.CV；comments **12 pages, 6 figures. Data collection tools are available at https://github.com/ZhongyaoTuo/CrossViewReasoner**；无 journal ref；HTML **4 编号表/6 图**（Tables 1–4；Figures 1–6）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**（HTML 页脚 arXiv.org perpetual non-exclusive license））；4 作者 Zhongyao Tuo、Ruiqi Yao、Xuming He、Yujiao Shi（School of Information Science and Technology, ShanghaiTech University；Yujiao Shi‡ 通讯；abs/HTML/repo README 未打印邮箱）；官方 repo **`https://github.com/ZhongyaoTuo/CrossViewReasoner`**（**MIT** LICENSE 1,091B Copyright (c) 2026 UE5 Multiview Capture contributors；`THIRD_PARTY.md` 列 HERCULES/Unreal Engine/NumPy/Pillow，并注明 HERCULES MIT notices Microsoft/Codex Laboratories/University of Antwerp；main commit **`446eb02f421dca7b3404e4d0f9298f8751872199`**，2026-12-18T13:42:22Z "Update README.md"；created 2026-12-15T02:11:12Z；pushed 2026-12-18T13:42:22Z；API 1,542KB；12 commits/0 stars/0 forks/0 open issues；releases v0.1.0/v0.1.1/v0.1.2）；tree **33 entries/26 blobs/1,592,942B**（10 Python/868 lines、3 JSON、7 MD、pyproject.toml、LICENSE、THIRD_PARTY.md、.gitignore、CITATION.bib/.cff、assets/overview.png 1,518,533B）；**curated snapshot root 6 + `code/` 25 files/74,409B**（排除 `assets/overview.png` 1,518,533B；无权重/模型/dataset/simulator；README 明确 CrossView3D dataset、model checkpoints、training/inference/eval code **"Coming soon"**；**未实测**）。

结论先行：CrossViewReasoner 把 **3D-grounded cross-view 空间问答**（CrossView3D）作为监督微调 VLM（Qwen3.6-27B + QLoRA，8×A100；59,323 训练 QA pairs），再**仅通过 task-specific prompting**迁移到 active perception（无 next-viewpoint 标注、无 active trajectory、无 task-specific 参数更新）。CrossView3D 基于 City Sample / Rural Australia / Electric Dreams 场景与相机位姿、深度、ray-mesh、持久 instance ID、part-parent 标注构建，监督分三级：L1 local visual structures、L2 cross-view physical entity associations、L3 global spatial relationships；SFT 用 length-normalized 目标 `L_SFT=-1/N Σ 1/|a_i| log p_θ(a_i|I_i,q_i)`。迁移任务：① **cross-view active localization**（candidate-based 从 CrossGeo 5 个候选视角选择 vs direct next-viewpoint relative pose prediction；3 个位姿估计器 π³/DA3/AerialMegaDepth；指标 rotation error e_R / translation-direction error e_t，单位度）；② **sequential active reconstruction**（CARLA 仿真 UAV/ground 图像序列：coverage C/F-score F@0.2m；真实校园：9,000 UAV 图 80/20→7,200 候选+1,800 测试，13,792 ground traversal 图；greedy 预算 607 UAV + 4,011 ground ≈20.3%，Urban-GS 重建，PSNR/SSIM/LPIPS；比较 Random/MAGICIAN/Base Qwen）。结果（论文 HTML v1，**未实测**）：**Table1 SpatialUAV 13 tasks zero-shot overall 58.05** vs Base Qwen 46.62（+11.43）、Qwen3.5-9B 38.99、GPT-5.4 50.85、GPT-Astra 70.41（reference 仍高）、Human 91.84；**Table2 candidate/direct localization** 在三个估计器下多数优于 Base Qwen（direct AerialMegaDepth translation-direction error 23.12°→**17.12°**、rotation 9.58°→6.75°；π³ 4.16°→3.21°；candidate π³ UAV e_R 5.08 vs 5.37；DA3 5.33 vs 6.19；AerialMegaDepth 4.67 vs 6.06）；**Table3 CARLA sequential reconstruction** UAV C50T/F50T **94.27/95.61** vs Base Qwen 91.02/92.83、MAGICIAN 88.52/90.51；ground C+50/F+50 **87.01/91.89** vs 83.52/89.05；**Table4 real-world campus** **Cov 92.38%/PSNR 20.73/SSIM 0.68/LPIPS 0.34** vs Base Qwen 85.72/20.06/0.65/0.37、MAGICIAN 83.54/19.91/0.63/0.37、Random 67.79/12.26/0.31/0.60、full-set upper bound ~100/22.78/0.73/0.29。**CPU-only 代码审计（2026-12-19）**：官方 repo 仅含 **UE5/HERCULES 数据采集 toolkit + 解析 box fixture + docs/tests**；10/10 Python AST OK（868 lines）；3/3 JSON parsed；pyproject TOML parsed（ue5-multiview-capture 0.1.2；Python≥3.10；numpy>=1.23,<2；Pillow>=9；console script `ue5-capture`）；**11/11 offline unittest passed in 0.091s**（fake simulator client/analytic box fixture/路径穿越/重复 ID/分割 ID 冲突/hash 与 manifest escape 检查）；CLI fixture 生成 3-view analytic fixture（336K）+ validate passed（`analytic_fixture_not_ue`）；本地 Python 3.14.6/numpy 2.4.6（超出 <2 pin，但测试通过）/Pillow 12.3.0；未跑 UE5/HERCULES live capture/UE Editor scripts/CARLA/QLoRA/A100；无 dataset/权重/ZIP 下载；无 caches。局限：**dataset/模型 checkpoints/训练、推理、评测代码均 Coming soon**；repo 仅 toolkit，未包含 VLM 训练/权重；无独立 Limitations 节；实验为 outdoor cross-view active perception/3D reconstruction；**S7/S5 active perception/data acquisition/cross-view spatial reasoning watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **CrossViewReasoner: Spatial Reasoning for Active Perception** |
| arXiv/状态 | **2612.28172v1**（2026-12-17T08:28:32Z；cs.CV；comments 12 pages, 6 figures. Data collection tools: https://github.com/ZhongyaoTuo/CrossViewReasoner；无 journal ref；HTML 4 编号表/6 图；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Zhongyao Tuo、Ruiqi Yao、Xuming He、Yujiao Shi；ShanghaiTech University；Yujiao Shi‡ 通讯；无邮箱打印 |
| 项目/代码/许可 | 官方 repo **ZhongyaoTuo/CrossViewReasoner** **MIT** LICENSE 1,091B commit `446eb02f421dca7b3404e4d0f9298f8751872199`（12 commits/0 stars/0 forks；releases v0.1.2）；snapshot root 6 + code/ 25 files/74,409B；dataset/model checkpoints/training/inference/eval code **Coming soon** |
| 方法/结果 | CrossView3D 59,323 QA；Qwen3.6-27B+QLoRA（8×A100）；prompt-only active viewpoint planning；SpatialUAV 58.05；CARLA C50T/F50T 94.27/95.61；campus Cov 92.38%；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **Method**：CrossView3D（City Sample/Rural Australia/Electric Dreams；ray-mesh/depth/instance/part-parent）L1 local visual structures + L2 cross-view entity associations + L3 global spatial relationships；59,323 QA pairs；Qwen3.6-27B + QLoRA 8×A100，length-normalized SFT；无 next-viewpoint 标注/active trajectory；task-specific prompting 迁移到 candidate selection（5 CrossGeo candidates）与 direct next-viewpoint relative pose prediction；π³/DA3/AerialMegaDepth 三估计器；CARLA 与 real campus sequential reconstruction（coverage/F@0.2m、PSNR/SSIM/LPIPS）。
- **Results**：SpatialUAV overall 58.05（Base Qwen 46.62；GPT-Astra 70.41；Human 91.84）；active localization direct AerialMegaDepth e_t 23.12→17.12、e_R 9.58→6.75；π³ e_t 4.16→3.21；CARLA UAV C50T/F50T 94.27/95.61 vs 91.02/92.83；ground C+50/F+50 87.01/91.89 vs 83.52/89.05；campus Cov 92.38%/PSNR 20.73/SSIM 0.68/LPIPS 0.34 vs Base Qwen 85.72/20.06/0.65/0.37、MAGICIAN 83.54/19.91/0.63/0.37。
- **局限**：no dedicated Limitations section found；repo 仅 UE5 capture toolkit，dataset/model/training/inference/eval code Coming soon；QLoRA 8×A100；未下载数据/权重；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo **ZhongyaoTuo/CrossViewReasoner** verified（MIT LICENSE 1,091B；main commit 446eb02f421dca7b3404e4d0f9298f8751872199；12 commits；tree 33 entries/26 blobs/1,592,942B；curated snapshot root 6 + code/ **25 files/74,409B**，排除 `assets/overview.png` 1,518,533B；无权重/模型/dataset）。
2. **CPU-only 审计（2026-12-19）**：10/10 Python AST OK（868 lines）；3/3 JSON parsed；pyproject TOML parsed；11/11 offline unittest passed in 0.091s；CLI fixture（3 views/336K）+ validate passed（analytic_fixture_not_ue）；本地 numpy 2.4.6（超出 <2 pin，测试通过）/Pillow 12.3.0；未跑 UE5/HERCULES/UE Editor/live capture/CARLA/QLoRA/Qwen3.6-27B/A100；无数据/权重/ZIP 下载；无 caches；`test_crossview_reasoner_contract.py` 通过。
3. **许可**：paper arXiv nonexclusive-distrib 1.0；repo MIT；THIRD_PARTY.md 外部 HERCULES/UE/NumPy/Pillow 条款独立；模型/权重 Coming soon。
4. **边界**：跨视角主动感知/3D 重建；非 AD/CARLA 策略或 planner；无 CARLA0.9.15/0.9.16 B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：active perception / data acquisition toolkit / cross-view spatial reasoning watchlist；不是策略/教师。**
- 可借鉴：3D-grounded hierarchical spatial QA 监督→prompt-only 迁移到视角规划；candidate/direct viewpoint selection 对比；CARLA/UAV/ground 多视角数据采集 toolkit（MIT、离线测试、hash/路径校验、状态恢复）；真实校园采集预算/coverage/渲染指标。
- 不可直接用于 S7/S5：仅 outdoor cross-view active perception/3D reconstruction；repo 仅 toolkit；模型/数据集/权重/训练推理评测代码 Coming soon；QLoRA 8×A100；无道路 driving policy/6V/radar/LiDAR/fixed-rig/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_crossview_reasoner_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6 + `code/` 25 files/74,409B**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`；排除 `assets/overview.png` 1,518,533B；无权重/数据集/缓存）。
- 关键事实、Tables 1–4、repo MIT/THIRD_PARTY/commit/文件数、10 AST/3 JSON/TOML/11 offline tests、fixture/validate、Coming soon、权重未下载、未实测、路线断言通过。
