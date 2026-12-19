# A²-JEPA / From Continuation to Consequences: Learning Action Dynamics in JEPA World Models（arXiv 2612.28528v1；Tsinghua/BNRist/BAAI/Tensorwell；action excitation 记录实际执行动作 + inverse-dynamics action inference；LeWM 7 Meta-World tasks；shifted-goal mean 23.9%→71.9%、base-goal 42.4%→84.2%；17 页/8 图，paper arXiv nonexclusive-distrib 1.0；项目页 Code release coming soon，无公开代码/权重/数据，GitHub 精确标题搜索 0，snapshot 4 metadata files only；S7/S5 world-model data/action-sensitivity/潜空间规划 watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.28528v1**（提交 2026-12-17T12:24:06Z；cs.LG 主类+cs.AI+cs.RO；comments **17 pages, 8 figures. Project page: this https URL**；无 journal ref；HTML **3 编号表/8 图**（Tables 1–3；Figures 1–8；另 15 个公式块渲染为 `<table>`，共 19 个 `<table>`）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**（abs license URL；HTML 页脚 arXiv.org perpetual non-exclusive license））；8 作者 Jin Li*、Yijun Shen*、Mingxi Huang、Boyao Yang、Jingheng Ma、Zhiwei Yu†、Sen Cui†‡、Changshui Zhang†（Tsinghua University Dept of Automation/BNRist/Institute for AI；Beijing Academy of Artificial Intelligence；Tensorwell；* 共同一作，† 通讯，‡ project leader Sen Cui；abs/HTML/project page 未打印邮箱）；项目页 **`https://jinnnn.dev/a2-jepa/`**（HTTP 200；Code release coming soon，无 GitHub/HF 链接）；2026-12-19 GitHub 精确标题 "From Continuation to Consequences" 搜索 **total_count 0**（A2-JEPA 名称 2 个不相关 repo）；**snapshot 4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）；无权重/数据集下载；**未实测**。

结论先行：论文诊断 **expert demonstrations 训练 JEPA world model 学 continuation 而非 consequences**：专家动作几乎由状态决定，模型预测虽受动作影响但方向不对（如只演示拉开抽屉，要求关闭时会把抽屉拉得更开）。提出 **A²-JEPA**：① **Action Excitation**：数据采集时对专家指令加逐坐标高斯噪声 **σ=1.5× expert std**、clip 到 [-1,1]，执行并记录**实际执行动作**（而非专家意图动作）；② **Action Inference**：训练时加 3 层 MLP **inverse-dynamics (IDM) head**（width 256）从相邻 latent `(Z_t,Z_{t+1})` 预测实际动作，联合损失 `L=L_LeWM+λ MSE(h(Z_t,Z_{t+1}),A_t)`（λ=30），**部署时丢弃 IDM head**，模型与 planner 不变。LeWM 设置：7 个 **Meta-World** manipulation 任务（Push、Drawer、Pick-place、Plate-slide、Bin-pick、Window、Door-lock）；每任务 **3,000 training episodes**（episode 100 steps；Pick-place/Bin-pick 150）；ViT-tiny 224×224 patch14；6 层 causal predictor frame-skip 5；SIGReg β=.09；AdamW lr5e-5/wd1e-3/batch128/20 epochs；CEM **300 candidates × 30 iterations**、30 elites、5-block horizon、每 5 block 重规划；每 split 300 start-goal pairs、5 seeds（supporting 3）；成功=末端 ≤5 cm 且物体 2–3 cm、50 steps 内。结果（论文 HTML v1，**未实测**）：**Table 2 shifted-goal mean 23.9%→71.9%**（Random 21.2、Expert+IDM 23.6、Excitation 45.4；Exc+IDM 各任务 Push 85.4/Drawer 87.9/Pick-place 71.3/Plate-slide 51.6/Bin-pick 70.8/Window 78.9/Door-lock 57.6）；**base-goal mean 42.4%→84.2%**（Random 8.3、Excitation 60.6、Expert+IDM 43.5；Exc+IDM 各任务 95.6/98.6/99.1/78.8/76.3/83.8/57.3）。**Table 3** 在 Push/Drawer shifted-goal 上验证 excitation 泛化到其他 planner（iCEM 25.0→57.7/26.5→75.8、MPPI 19.5→58.8/17.5→81.5、GBP 24.7→55.8/17.8→86.7、Hybrid CEM+GBP 24.5→57.2/16.5→85.2、INTACT 47.1→58.7/**56.1→48.1**、LeWAM 44.8→77.4/19.2→71.5、Skill-JEPA 24.7→62.5/20.0→81.2）与 world model（LeWM 24.9→61.6/28.3→85.2、LeWM+IDM 30.8→85.4/24.7→87.9、SMWM* 34.8→93.3/22.9→89.2、**PLDM 34.1→28.5**/38.3→41.9、PLDM+IDM 39.4→47.7/24.7→53.8、DINO-WM† 71.3→88.0/59.0→85.3、DreamerV3 25.1→61.2/27.6→76.1、State WM 42.2→95.4/40.3→92.7）；**750 excited demos 优于 6,000 expert demos**；frozen-encoder probe 表明 excited data 上仅用 forward loss 重训 predictor 可恢复几乎全部 IDM 增益，excitation-only encoder 在 Window/Door-lock 上 hand-position/action 可解码性坍缩；FiLM 更强条件注入或 pixel reconstruction/temporal regularization 不能替代 IDM。局限：仅 7 个 Meta-World 仿真操作任务（3,000 episodes/task，5 seeds/3 supporting）、无实机、无驾驶/CARLA/道路域、无 fixed-rig 6V/LiDAR/radar/S5/LEAD；excitation 需采集时能查询专家且假设可变动作，噪声需逐任务适配，固定离线数据/学习策略替代仍开放；部分方法非一致提升（INTACT Drawer、PLDM Push）；代码/权重/数据未发布（Code release coming soon）；无 Meta-World/LeWM/PyTorch/CEM/GPU/CUDA/CARLA 运行；**未实测**。**S7/S5 world-model 数据采集/动作敏感性/潜空间规划评测方法 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **A²-JEPA: From Continuation to Consequences, Learning Action Dynamics in JEPA World Models** |
| arXiv/状态 | **2612.28528v1**（2026-12-17T12:24:06Z；cs.LG 主类+cs.AI+cs.RO；comments 17 页/8 图；无 journal ref；HTML 3 编号表/8 图；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Jin Li*、Yijun Shen*、Mingxi Huang、Boyao Yang、Jingheng Ma、Zhiwei Yu†、Sen Cui†‡、Changshui Zhang†；Tsinghua Dept of Automation/BNRist/Institute for AI、BAAI、Tensorwell；HTML/abs 未打印邮箱 |
| 项目/代码/许可 | 项目页 `https://jinnnn.dev/a2-jepa/`（Code release coming soon，无 GitHub/HF）；无公开 repo/code/weights/data；GitHub 精确标题 0；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0 |
| 方法/评测 | Action Excitation（σ=1.5× std，记录实际执行动作）+ 3-layer MLP IDM head（λ=30，部署丢弃）；LeWM 7 Meta-World tasks；CEM 300×30；shifted-goal 23.9→71.9%、base-goal 42.4→84.2%；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Problem**：expert demos → expert action 几乎由 state 决定 → world model 学 continuation，not consequences；shifted goals 上失败。
- **Method**：Action Excitation 加噪声并记录 executed action；IDM head `h(Z_t,Z_{t+1})→A_t` 联合训练（`L=L_LeWM+λ MSE`，λ=30），测试时丢弃；理论分析给出 candidate-ranking/IDM forward-loss tie 界 `α²q²/(α²q+σ²) ≤ Δ ≤ q`。
- **Results**：Table 2 shifted-goal mean **23.9→71.9%**、base-goal **42.4→84.2%**；Table 3 泛化与其他 WM；750 excited demos > 6,000 expert demos；encoder probes 显示 IDM 恢复 action/predictive 可解码性。
- **局限**：仅 Meta-World 7 仿真操作任务；无驾驶/CARLA/实机；固定噪声/需专家在线；部分 planner/WM 例外；代码/权重/数据未发布；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：项目页 `https://jinnnn.dev/a2-jepa/` 显示 **Code release coming soon**；无 GitHub/HF 链接；2026-12-19 GitHub 精确标题搜索 **total_count 0**（A2-JEPA 名称 2 个不相关 repo）；**snapshot 4 元数据文件仅**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）；无权重/数据下载。
2. **CPU-only 审计（2026-12-19）**：abs/HTML 解析 3 编号表/8 图（共 19 个 `<table>`，含 15 个公式块）；无代码可执行；无 Meta-World/LeWM/Gymnasium/PyTorch/CEM/GPU/CUDA/CARLA 运行；无 caches；`test_a2_jepa_contract.py` 通过。
3. **许可**：paper **arXiv nonexclusive-distrib 1.0**（HTML 页脚 perpetual non-exclusive license）；无 repo/LICENSE；外部 Meta-World/LeWM/SMWM/PLDM/DINO-WM/DreamerV3/State WM 与数据集条款未下载。
4. **边界**：仅 7 个 Meta-World 仿真操作任务的 world-model/planning 研究；非 AD/CARLA；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：world-model 数据采集/动作敏感性/潜空间规划评测方法 watchlist；不是策略/教师。**
- 可借鉴：eval 需包含 **shifted goals**（expert 轨迹之外）揭示 continuation bias；记录 **actually executed action** 而非 intended action；IDM head 作为训练期监督可在部署时丢弃；action excitation 可与多 planner/world model 组合；750 excited demos > 6,000 expert demos 的数据效率信号；encoder probe/坍缩诊断；各 planner/WM 的例外提示不能盲套。
- 不可直接用于 S7/S5：仅 Meta-World 7 仿真操作任务；无驾驶/车辆/道路/CARLA/fixed-rig6V/S5/LEAD；无公开代码/权重/数据；no GPU/Meta-World/CEM 运行；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_a2_jepa_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`commits.txt`、`cpu_check_output.txt`；无 caches。
- 关键事实、Table 1–3、项目页/无代码/GitHub 搜索 0、arXiv 许可、未实测、路线断言通过。
