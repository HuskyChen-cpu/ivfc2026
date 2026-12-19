# PlanNudge（BOLD Oxford/NTU/Delft/Motional；冻结扩散规划器 + 轻量 2D 速度/曲率 nudge MLP 的闭环 off-policy RL 后训练：TD3+10 步 return+安全奖励塑形+OU 相关探索+scripted speed events；nuPlan Val14/Test14-hard/Test14-random × NR/R 六设置全超 PlannerRFT（SR/DS 分数 91.07/85.00/77.16/73.44/91.03/86.09 vs 89.96/84.46/77.16/72.21/90.76/85.80），6.2M vs 40M steps、128 vs 710 PFLOPs；paper CC BY-NC-SA 4.0；项目 repo 仅 gh-pages 静态站、Code soon，snapshot 4 元数据文件；S7/S5 扩散规划器 RL 后训练 watchlist）

更新：2026-12-18  
来源：arXiv **2611.29123v1**（提交 2026-11-22；cs.RO；comments 关键词 Autonomous driving, Trajectory Planning, Diffusion-based Planners, Reinforcement Learning, RL Post-training, Off-policy RL；无 journal ref；HTML **8 表/18 图**；PDF 未下载、页数未本地核验；paper **CC BY-NC-SA 4.0**）；8 作者 Zilin Wang*、Guozheng Ma、Saeed Rahmani、Jiong Yang、Antyanta Bangunharcana、Yiluan Guo†、Jakob Nicolaus Foerster‡、Shimon Whiteson‡（*Motional 实习期间完成；†通讯 yiluan.guo@motional.com；‡共同指导；BOLD, University of Oxford；Nanyang Technological University；Delft University of Technology；Motional）；项目页 **`https://zerlinwang.github.io/plannudge/`**（2026-12-18 HTTP 200，页面标 **Code (soon)**）；GitHub **`zerlinwang/plannudge`** 默认分支 `gh-pages`、commit **`93afdd6f450c9fab4ace5bbdb4e1a6558d62c120`**（2026-12-01T05:52:06Z；created 2026-11-21T03:37:01Z；pushed 2026-12-01T05:52:09Z；API 11,580KB；0 stars/0 forks；**license None**；仅 1 分支 `gh-pages`、`main` 404；66 commits；0 releases；tree 35 entries/28 blobs/12,524,298B raw = index.html 21,913B + CSS/JS + 8 SVG/3 PNG/8 MP4/1 PDF + `tools/tracker_sensitivity.py` 5,884B；无规划器/训练代码、无权重/checkpoint/ LICENSE）。

结论先行：扩散规划器能表达多模态驾驶行为，但闭环协变量偏移会使其产生碰撞/越界计划；直接对扩散去噪器做 RL 微调受迭代去噪与滚动时域执行困扰。**PlanNudge** 不改预训练规划器，而是在每个规划步用一个**轻量 2D nudge 策略**对冻结规划器计划施加有界的速度偏移与曲率偏移：nudge MLP 从冻结编码器 pooled tokens 192 维、ego state 10 维、基础计划前 2s（20×4）与目标子集 |S|=2 预测 `(a^v,a^κ)∈[-1,1]^2`，单次前向；固定变换 T 将速度偏移在 1.1s 内 ramp 到最大 1.0m/s（刹车截断不倒退）、曲率偏移限幅 0.05m⁻¹/横向加速度 1.5m/s² 并作用于前 1.5s（15 步）后保持剩余计划形状；零 nudge 精确还原基础计划。训练用 **TD3 off-policy RL**（SimBa residual MLP，actor 256/critic 512/2 residual blocks，10 REDQ critics，非对称 critic 接收剩余 episode fraction；n-step=10；安全奖励塑形含 collision/TTC/drivable 小惩罚 + 速度/曲率动作惩罚 0.05(a^v)²+0.125(a^κ)²；OU 相关探索噪声 0.1/1.5s；半数值 episode 注入 scripted push/brake speed events；32 envs、batch 2048、warm-up 20k、2240 iterations、replay 11M、6 runs 单 NVIDIA L4/run）。闭环仿真基于 nuPlan 官方 devkit 的 LQR tracker/运动学自行车/反应式 IDM，训练集 9,396 场景（4,698 失败+4,698 匹配成功）；官方 devkit 评 Val14 1,118 / Test14-hard 272 / Test14-random 261 × NR/R 六设置。**六设置分数全面≥PlannerRFT**：PlanNudge **91.07/85.00/77.16/73.44/91.03/86.09** vs PlannerRFT 89.96/84.46/77.16/72.21/90.76/85.80，预训练 DDIM 90.00/83.22/75.74/68.93/89.99/82.70；RL 步数 6.2M vs 40M（约 1/6）、模型 FLOPs 128 vs 710 PFLOPs（5.6× 少）；HDP 转移也全六设置提升；消融显示安全奖励塑形、10-step return、OU 噪声与 speed events 均关键。项目页称 Code (soon)，repo 仅为 gh-pages 静态站（无代码/权重/许可）；snapshot **4 元数据文件**。**S7/S5：扩散规划器闭环 RL 后训练/奖励塑形 watchlist；不是部署策略/教师，不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Your Diffusion-Based Driving Planner Only Needs a Nudge** |
| arXiv/状态 | **2611.29123v1**（2026-11-22；cs.RO；comments 关键词；无 journal ref；HTML **8 表/18 图**；PDF 未下载；paper **CC BY-NC-SA 4.0**） |
| 作者/单位 | Zilin Wang*、Guozheng Ma、Saeed Rahmani、Jiong Yang、Antyanta Bangunharcana、Yiluan Guo†、Jakob Nicolaus Foerster‡、Shimon Whiteson‡；BOLD University of Oxford / NTU / Delft University of Technology / Motional；*Motional 实习、†通讯、‡共同指导 |
| 项目/代码/许可 | 项目页 `https://zerlinwang.github.io/plannudge/` HTTP 200（页面写 Code (soon)）；GitHub `zerlinwang/plannudge` 默认 `gh-pages` commit `93afdd6f450c9fab4ace5bbdb4e1a6558d62c120`（2026-12-01T05:52:06Z；created 2026-11-21；pushed 12-01 05:52:09Z；API 11,580KB；0 stars/0 forks；license None；仅 gh-pages、main 404；66 commits；0 releases；tree 35 entries/28 blobs/12,524,298B raw：静态项目站+media+`tools/tracker_sensitivity.py` 5,884B）；snapshot **4 元数据文件**（无 `code/`、无 `cpu_check_output.txt`）；无权重/数据/PDF下载 |
| 方法/评测 | 冻结 Diffusion Planner（DDIM 5 步/noise 0.1）或 HDP；SimBa residual MLP nudge 输出 2D 速度/曲率有界偏移；固定 T（v_max 1.0m/s、ramp 1.1s、κ_max 0.05m⁻¹、a_lat 1.5m/s²、Hκ 15 步、无倒退截断）；TD3 off-policy+n-step 10+安全奖励塑形+OU 噪声+speed events；训练 9,396 场景（4,698 失败+4,698 通过），6 runs 单 NVIDIA L4/run；评测 nuPlan devkit Val14/Test14-hard/Test14-random × NR/R |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **冻结规划器与 nudge**：基础计划来自冻结 Diffusion Planner（DDIM 5 步、初始噪声 0.1）或 HDP（DPM-Solver++ order 2），8s 计划@10Hz；nudge 策略为 SimBa residual MLP（2 residual blocks、actor 256、critic 512、10 REDQ critics、输出层零初始化），输入 `z_t=(冻结编码器 pooled tokens 192, ego state 10 [速度/加速度/转向角/横摆角速度], 基础计划前 2s 20×4, target subset |S|=2)`，输出 `a_t=(a_t^v,a_t^κ)∈[-1,1]^2`；固定变换 T：`Δv^h=a^v v_max min(hδ/t_ramp,1)`，`v_max=1.0m/s`、`t_ramp=1.1s`，刹车截断使前向步长≥0（不倒退）；`Δκ=a^κ min(κ_max, a_max_lat/max(v̄,v_min)²)`，`κ_max=0.05m⁻¹`、`a_max_lat=1.5m/s²`、`v_min=10⁻³m/s`，曲率作用于前 `H_κ=15` 步（1.5s）后航向偏移恒定，旋转剩余计划形状；零 nudge 精确返回基础计划。
- **RL 训练**：TD3 off-policy actor-critic，n-step=10；actor 损失 `E[-Q(z,μ(z))+λ||Wμ(z)||²]`，动作惩罚 `0.05(a^v)²+0.125(a^κ)²`；非对称 critic 额外接收剩余 episode fraction `ρ_t=(150-t)/150`；critic-only warm-up 1,250 updates；critic resets 周期 448 iterations + reset 后 25,000 updates；policy delay 2、Polyak τ=0.005、target noise 0.2/clip 0.5、γ=0.99；OU 探索噪声 0.1 bound/time 1.5s；半数值 episode 注入 scripted push/brake speed events。超参：32 envs、32 episodes/iter、episode ≤150 步、10Hz、batch 2,048、warm-up 20,000 transitions、update-to-data 0.0125、2,240 iterations、replay 11M、actor lr 1e-4/critic 3e-4；每个结果 6 次训练，单 NVIDIA L4/run。
- **数据/评测**：训练集 9,396 场景 = 冻结规划器在 nuPlan 训练集“our simulator”（官方 devkit LQR tracker、运动学自行车模型、反应式 IDM 交通、缓存地图/场景向量化指标、并行 episode）上的 4,698 失败 + 4,698 匹配成功（反应式交通）；官方 nuPlan devkit 评 Val14（1,118）、Test14-hard（272）、Test14-random（261）× NR（记录回放）/R（IDM 反应）= 六设置；每场景 20 历史+当前+150 未来帧@10Hz（171 帧）；score 0–100，failure <50/pass >90。
- **Table 1 六设置分数（Val14 NR/R, Test14-hard NR/R, Test14-random NR/R；RL steps）**：预训练 DDIM **90.00/83.22/75.74/68.93/89.99/82.70**；PlannerRFT **89.96/84.46/77.16/72.21/90.76/85.80**（40M）；**PlanNudge 91.07±0.25 (+1.07)/85.00±0.23 (+1.78)/77.16±0.32 (+1.42)/73.44±0.63 (+4.51)/91.03±0.65 (+1.04)/86.09±0.47 (+3.39)**（6.2M）；open-loop finetune from logs 90.09±0.16 (+0.09)/84.35±0.20 (+1.13)/76.39±0.89 (+0.65)/70.42±0.20 (+1.49)/89.95±0.43 (−0.04)/85.02±0.23 (+2.32)。其他参考：Log replay 93.53/80.32/85.96/68.80/94.03/75.86；PLUTO 88.89/78.11/70.03/59.74/89.90/78.62；Diffusion Planner 89.87/82.80/75.99/69.22/89.19/82.93；Flow Planner 90.43/83.31/76.47/70.42/89.88/82.93；DFP 90.33/79.97/76.91/63.56/90.69/81.96。文本：六设置全 match/exceed PlannerRFT，约 1/6 环境步、<1/5 模型计算；项目页称 ~1.3M 步达到 PlannerRFT 的 Val14 R +1.52（vs 40M，30× 少步数）。
- **Table 2 奖励塑形（Val14 NR/R 相对预训练变化）**：仅 terminal score vs +安全惩罚（ours）：collision +0.3/+0.3 vs +0.5/+0.7；TTC +0.7/+0.5 vs +1.1/+1.0；drivable +0.4/+0.8 vs +0.5/+0.9；总分 +0.79±0.14/+1.62±0.13 vs **+1.09±0.26/+1.78±0.27**。
- **Table 3 speed events（Test14-hard R 相对预训练）**：无 events vs +events：stalls released 9%→29%；progress gate −0.1→+0.9；progress +0.2→+0.3；collision +1.2→+1.7；TTC +1.9→+2.1；score +3.25±0.34→+4.55±0.64。
- **Table 5 第二规划器/两种训练交通**：HDP（our evaluation）89.74/82.18/75.91/69.06/88.02/81.94；PlanNudge non-reactive 91.62±0.28 (+1.88)/83.41±0.15 (+1.23)/78.41±0.58 (+2.50)/69.77±0.44 (+0.71)/90.78±0.88 (+2.76)/83.36±0.36 (+1.42)（4.6M）；reactive 91.61±0.28 (+1.87)/83.49±0.24 (+1.31)/78.59±0.30 (+2.68)/70.46±0.27 (+1.40)/91.35±0.48 (+3.33)/83.94±0.48 (+2.00)（8.9M）；每个规划器/训练交通组合六设置全提升。
- **Table 6 消融（Val14 NR/R, hard NR/R, random NR/R）**：full +1.09±0.26/+1.78±0.27/+1.63±0.27/+4.55±0.64/+1.17±0.58/+3.45±0.52；terminal-only +0.79±0.14/+1.62±0.13/+1.64±0.42/+3.57±0.81/+1.14±0.72/+3.38±0.28；1-step returns +0.08±0.12/+0.34±0.28/+0.65±0.25/+0.70±0.30/+0.44±0.30/+0.93±0.73；Gaussian noise +0.52±0.11/+1.11±0.15/+1.45±0.48/+2.78±0.75/+0.42±0.55/+1.96±0.69；no speed events +1.09±0.14/+2.01±0.19/+1.22±0.38/+3.25±0.34/+1.02±0.52/+3.31±0.29。
- **Table 7 Test14-hard 子指标**：PlanNudge R 73.44 (+4.51)/Collision 90.04 (+2.02)/TTC 83.58 (+3.01)/Drivable 97.00 (+1.72)/Progress gate 93.32 (+2.08)/Progress 76.18 (+0.59)/Speed 97.58 (+0.03)/Comfort 87.69 (+0.25)/NR 77.16 (+1.42)；open-loop finetune Collision 86.76 (−1.26)/TTC 79.29 (−1.28)。预训练 68.93/88.02/80.57/95.28/91.24/75.59/97.55/87.44/75.74。
- **Table 8 模型 FLOPs**：PlanNudge 单步 20.7 GFLOPs（collection 3.1 + updates 10.6 + critic refits 7.0）；预算 6.18M 步 128 PFLOPs vs PlannerRFT 40M 步 710 PFLOPs（5.6× 少模型计算；actor/critic updates incl refits 占 ~85%，冻结规划器 ~15%）。
- **局限**：nudge 是有界小改动，依赖强预训练规划器，无法修复需大幅改计划的场景；仅在两个结构化场景输入的扩散规划器上验证（端到端传感器规划器未测）；仅仿真闭环（未实车验证真实动力学/道路使用者）；代码 “soon”/静态站、无权重/许可；论文 CC BY-NC-SA 4.0；LLM 声明称 Claude Code 编写/编辑部分训练/评测/分析/绘图代码并运行实验；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；无真实车/安全认证。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：项目页标 “Code (soon)”；GitHub `zerlinwang/plannudge` 仅 `gh-pages` 静态项目站（66 commits；28 blobs/12,524,298B；index.html/CSS/JS/media；唯一 Python `tools/tracker_sensitivity.py` 5,884B 是项目页敏感性工具，不是规划器训练/推理代码）；`main` 404；无权重/checkpoint/LICENSE；snapshot 仅 4 元数据文件。
2. **许可**：paper **CC BY-NC-SA 4.0**（非商用+ShareAlike）；repo 无 LICENSE/GitHub API license None；外部 nuPlan/nuPlan devkit/PDM-Closed/Diffusion Planner/HDP/PlannerRFT/PLUTO/Flow Planner/DFP/DiffusionNFT 各 own terms，未下载。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（8 表/18 图）+项目页 HTTP 200+GitHub repo/tree/commits；snapshot 4 元数据文件；无代码可执行；无 nuPlan/devkit/规划器权重/数据；无 GPU/CUDA/CARLA；无 `__pycache__`/`.pyc`；`test_plannudge_contract.py` 通过。
4. **边界**：nuPlan 闭环规划器 RL 后训练方法+实验，不是端到端传感器策略或 CARLA 基准；无 fixed-rig 6V+5 radar/LiDAR 接口，无 S5 work-zone/LEAD 集成；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：扩散规划器闭环 RL 后训练/奖励塑形 watchlist，不是部署候选/教师。**
- 可借鉴：冻结强规划器+轻量有界 2D 速度/曲率 residual nudge 的单步 MLP（避免对迭代去噪器反传）；模拟/实车执行前先对计划做安全约束变换（限幅/不倒退/曲率窗）；TD3+多 critic/n-step return/非对称剩余时域 critic；小密集安全惩罚（碰撞/TTC/可行驶区）塑形 terminal score；时间相关 OU 探索噪声与 scripted speed events 注入稀有避障动作；planner-agnostic 迁移（HDP）与六设置多 seed 报告。
- 不可直接用于 S7/S5：无公开代码/权重（Code soon，静态站只有项目页脚本）；nuPlan 结构化场景输入规划器（非 6V/5-radar/LiDAR/CARLA 0.9.16/B2D 0.0.4）；有界 nudge 依赖强预训练规划器且不能修复大幅失败；仅仿真、无实车/安全认证；paper CC BY-NC-SA 4.0 非商用/ShareAlike，repo license None；外部规划器/数据条款独立；**不改 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_plannudge_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- snapshot 仅 4 元数据文件：`repos/ad_models/plannudge/{ABSTRACT.md,FACTS.json,SOURCE.md,repo_audit.json}`；无 `code/`、无 `cpu_check_output.txt`；无权重/数据/PDF；无 `__pycache__`/`.pyc`。
- 断言覆盖 arXiv/许可/作者/项目页/GitHub static-site repo（gh-pages、66 commits、28 blobs/12,524,298B、license None、tracker_sensitivity.py）、方法/超参、Tables 1–8 数值与局限/路线不变。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.29123v1（2026-11-22，cs.RO，HTML 8 表/18 图，paper CC BY-NC-SA 4.0，8 作者 Oxford/NTU/Delft/Motional）；项目页 HTTP 200 但 Code soon；GitHub `zerlinwang/plannudge` gh-pages static site commit `93afdd6...`（2026-12-01；API 11,580KB；0 stars/0 forks；license None；66 commits；tree 35 entries/28 blobs/12,524,298B raw；无规划器代码/权重）；snapshot 4 元数据文件。
- 方法/超参/RL 配方、训练数据 9,396 场景、nuPlan 六设置/Table 1–8 数值/消融、限制与 S7/S5 watchlist；未实测。

### 没证明

- PlanNudge 代码/训练/推理/评测（未发布，Code soon）、nuPlan 数据/devkit/PDM-Closed/Diffusion Planner/HDP/PlannerRFT 权重与仿真、Tables 1–8/图1–18 复现、单 L4 6 次运行复现、真实车/闭环外推、任何 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 集成或安全认证；**未实测**。
