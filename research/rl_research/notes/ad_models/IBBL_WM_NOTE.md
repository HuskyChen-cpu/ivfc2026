# IBBL-WM：信息瓶颈编码的双向潜世界模型用于预测控制（湖北大学/伍斯特理工/中科院/西安交大等；TD-MPC 基线 + 值引导信息瓶颈编码器 IBE + 双向潜动力学 BLWM；DMControl 16 任务与 CARLA Town03 10Hz 连续控制；CARLA SR97.9/AR3134.8、高斯噪声 σ0.1 SR95.2；arXiv nonexclusive；paper-only 无代码/权重；MBRL 世界模型/控制鲁棒性 watchlist）

更新：2026-12-17  
来源：arXiv **2612.08855v1**（2026-12-05；cs.LG；无 comments/journal reference；HTML 全文 **8 编号表 I–VIII/6 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；无 venue/journal ref）；作者 Xuemin Hu、Yinkui Liu、Lejun Xia、Wei Xie、Bo Tang、Long Chen（湖北大学人工智能学院；湖北大学智能感知系统与安全教育部重点实验室；伍斯特理工学院 ECE；中国科学院多模态人工智能系统/复杂系统管理与控制国家重点实验室；WAYTOUS；粤港澳大湾区人工智能与数字经济实验室（深圳）；西安交通大学人工智能与机器人研究所；OpenSpace Lab）；**paper-only**，abs/HTML 无 repo/project/code/checkpoints/data URL；GitHub 精确标题检索 **0**（2026-12-17）；snapshot 仅 4 元数据文件；无本地 GPU/DMControl/CARLA 运行（**未实测**）。  
结论先行：论文提出 **IBBL-WM（Information Bottleneck Encoded Bidirectional Latent World Model）**，面向连续控制/自动驾驶的 MBRL 预测控制，基于 **TD-MPC**。两个组件：① **IBE（Information Bottleneck Encoder）**：以状态值 `V'(z_t)` 为引导目标的信息瓶颈编码器，联合信息压缩项（最小化 `I(z_t;s_t)`，通过变分分布 `q_φ(z_t|s_t)` 与先验 `p(z_t)` 的 KL 上界）和特征保留项（保持对值估计/决策有用的状态信息），`β_IBE=0.5`；减少冗余/任务无关信息并提高输入噪声鲁棒性。② **BLWM（Bidirectional Latent World Model）**：同时训练前向与后向潜状态/奖励预测网络（`k_f=k_b=2`）以及对应前/后向策略网络；前向/后向从当前锚点状态 `z_t` 出发组成双向想象轨迹并存入 model buffer 训练前向策略；论文用 Total Variation Distance 给出前向/后向 rollout 误差界（Lemma 1/Theorem 1 附录）；后向模型仅在训练阶段使用，推理只保留 IBE+前向模型+策略。超参：`β_IBE=0.5`、学习率 3e-4、`v_max=±100`、`B=32`、目标 EMA `τ=0.01`、更新间隔 `F=2`、策略最小 `σ_min=0.05`；单卡 NVIDIA RTX 4090 + Intel i9-13900KF；3 trials。评测：DMControl 16 个连续控制任务（20,000 evaluation steps，平均 episode reward）；CARLA 同步 **10Hz**、**Town03**、**Clear Noon**，随机起点/目标，避碰/不越线，每 episode 最多 **1000 steps**，低密度 1–5/高密度 15–20 背景车平均，指标 SR/CR/OR/IR/ADD/AR；高斯噪声 `σ_g=0/0.1/0.2/0.3` 与椒盐噪声 `p_sp=0/0.05/0.10/0.15`；复杂度；rollout 深度 `k=1/2/3`。结果（论文 HTML，未实测）：**Table II DMControl** mean-allEva/mean-comEva **IBBL-WM 851.8/854.4**（注意模型名为 IBBL-WM；851.8/854.4）vs TD-MPC 749.9/748.9、TD-MPC2 814.1/823.7、EfficientZero V2 708.6/708.6、Dreamer V3 670.7/669.5、EADreamer 740.7/740.7，16 任务中 9 个最高；paper 称 mean-comEva 比 TD-MPC 高 14.1%、比 TD-MPC2 高 3.7%。**Table III CARLA** [SR% / CR% / OR% / IR% / ADD m / AR]：**IBBL-WM 97.9±1.9 / 0.0 / 0.0 / 1.1±1.9 / 143.2±19.9 / 3134.8±398.8** vs SEM2 96.7±1.7 / 3.3±1.7 / 0.0 / 0.0 / 70.8±0.3 / 2719.1±158.4、TD-MPC 94.3±2.3 / 0.0 / 0.0 / 1.9±1.7 / 110.2±12.6 / 2680.2±24.8、Dreamer V2 71.0±5.7 / 29.2±5.7 / 0.0 / 0.0 / 55.5±2.7 / 1655.9±314.8（AR 较 SEM2 +15.3%、较 Dreamer V2 +89%；论文称极端危险时会等待/停车避险）。**Table IV 高斯噪声**（w/o IBE → IBBL-WM）：σ0.1 SR 86.3→**95.2**（AR 1449.4→2339.9）；σ0.2 22.6→**58.0**；σ0.3 0.3→**17.3**。**Table V 椒盐噪声**：p_sp .05 SR 93.1→97.2；.10 83.5→92.3；.15 67.3→**84.7**（AR 1361.7→2247.7）。**Table VI 复杂度**（IT ms/TT h/GM GB/PN M）：IBBL-WM 4.80/5.2/5.92/3.17 vs forward model 4.67/3.9/3.05/1.84、TD-MPC 4.61/3.6/2.39/1.54（后向训练专用，推理 +0.13ms）。**Tables VII/VIII**：rollout 深度 k=1/2/3 平均 807.5/859.6/806.6；单步前/后向误差均值 0.32569/0.43993（比值 1.3508）；paper 称前向-only 累积模型误差约 2.6× IBBL-WM。审计/边界/局限：**paper-only** 无 repo/project/代码/权重/数据；GitHub 精确标题检索 0；snapshot 4 元数据文件；`test_ibbl_wm_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；外部 TD-MPC/TD-MPC2/Dreamer/EfficientZero/EADreamer/SEM2/DMControl/CARLA 条款独立；局限：IBE 依赖有信息量的值监督，稀疏/延迟奖励下特征保留减弱（论文指出 cartpole-swingup-sparse、humanoid-walk 非最佳）；CARLA **版本未写**、仅 Town03/Clear Noon 固定城市环境、最多 1000 步、低/高密度平均、3 trials；基线取原论文最佳结果且来源/任务不完全一致；CARLA 为连续状态 MBRL（非相机/LiDAR/6V/5radar）；无代码/权重/数据；无 S7/S5 集成；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 work-zone/LEAD。**S7/S5：MBRL / 潜世界模型 / 噪声鲁棒表征 watchlist**（可借鉴信息瓶颈压缩值相关特征+双向潜预测降低模型误差/输入噪声敏感性；不是 S7 6V 部署候选或 S5 教师；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback 或 S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Information Bottleneck Encoded Bidirectional Latent World Model for Predictive Control** |
| arXiv/状态 | **2612.08855v1**（2026-12-05；cs.LG；无 comments/journal ref；HTML 8 编号表 I–VIII/6 图；PDF 未下载、页数未本地核验；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Xuemin Hu、Yinkui Liu、Lejun Xia、Wei Xie、Bo Tang、Long Chen（湖北大学人工智能学院/智能感知系统与安全教育部重点实验室；伍斯特理工 ECE；中科院多模态 AI/复杂系统国家重点实验室；WAYTOUS；粤港澳大湾区 AI 与数字经济实验室（深圳）；西安交大人工智能与机器人研究所；OpenSpace Lab） |
| 代码/数据 | **paper-only** 无 repo/project/代码/权重/checkpoint/数据；GitHub 精确标题检索 0；snapshot 4 元数据文件；无本地 GPU/DMControl/CARLA |
| 方法/评测 | TD-MPC 基线；值引导 IBE（KL 压缩+状态值特征保留，β=0.5）+ BLWM 前/后向潜状态/奖励预测（k_f=k_b=2，TVD 误差界）；DMControl 16 任务 + CARLA Town03 10Hz Clear Noon 1000 步低/高密度平均；高斯/椒盐噪声、复杂度、rollout 深度 |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法**：见上（IBE 值引导信息瓶颈、BLWM 双向前/后向潜动力学、前向/后向策略网络、TVD Lemma/Theorem；后向仅训练；超参/训练设置）。
- **关键结果**：

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table II DMControl | IBBL-WM mean-allEva/mean-comEva **851.8/854.4** vs TD-MPC 749.9/748.9、TD-MPC2 814.1/823.7、EZv2 708.6/708.6、DMv3 670.7/669.5、EAD 740.7/740.7 | 16 任务；9 个最高；+14.1% vs TD-MPC |
| Table III CARLA | **SR97.9±1.9/CR0/OR0/IR1.1±1.9/ADD143.2±19.9/AR3134.8±398.8** vs SEM2 96.7±1.7/3.3±1.7/0/0/70.8±0.3/2719.1±158.4、TD-MPC 94.3±2.3/0/0/1.9±1.7/110.2±12.6/2680.2±24.8、Dreamer V2 71.0±5.7/29.2±5.7/0/0/55.5±2.7/1655.9±314.8 | Town03 10Hz Clear Noon 1000 步低/高密度平均，3 trials；版本未写 |
| Tables IV/V 噪声 | 高斯 σ.1 SR 95.2 vs 86.3、σ.2 58.0 vs 22.6、σ.3 17.3 vs 0.3；椒盐 p=.15 84.7 vs 67.3 | w/o IBE → IBBL-WM |
| Tables VI–VIII | IT4.80ms/TT5.2h/GM5.92GB/PN3.17M vs TD-MPC 4.61/3.6/2.39/1.54；rollout k=1/2/3 平均 807.5/859.6/806.6；单步前/后向误差 .32569/.43993 | 后向仅训练；推理 +0.13ms |
| 局限/许可 | IBE 依赖值监督、稀疏奖励退化；CARLA 版本未写/单 Town03 Clear Noon/1000 步/3 trials；基线原论文结果；连续状态 MBRL 非相机/6V；无代码/权重/数据；arXiv nonexclusive | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：**paper-only**，abs/HTML 无公开 repo/project/code/checkpoint/data URL；GitHub 精确标题检索 0；无根 LICENSE 可核；paper **arXiv nonexclusive-distrib 1.0**；外部 TD-MPC/TD-MPC2/Dreamer/EfficientZero/EADreamer/SEM2/DMControl/CARLA 条款独立；snapshot 4 元数据文件；`test_ibbl_wm_contract.py` 通过；无本地 GPU/CARLA。
2. **代码级边界**：无源码/配置/权重，无法 AST/执行/复现；DMControl/CARLA Table I–VIII 与模型误差分析均论文 HTML 报告。
3. **边界**：MBRL 连续控制/潜世界模型（非新 planner 或 CARLA0.9.16 闭环基准环境）；CARLA Town03 Clear Noon 固定城市场景、版本未写、1000 步、3 trials；无相机/LiDAR/6V+5radar/fixed-rig/S5 work-zone/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：MBRL / 潜世界模型 / 噪声鲁棒表征 watchlist，不是部署候选/教师。**
- 可借鉴：① 值引导信息瓶颈编码器（KL 压缩冗余状态信息+保留值相关特征）提升输入噪声下控制鲁棒性；② 双向潜世界模型前/后向联合训练降低长时域 rollout 误差，且后向分支训练专用、推理开销小；③ 在 CARLA Town03 连续控制上报告 SR/CR/OR/IR/ADD/AR 及高斯/椒盐噪声鲁棒性消融；④ 用 TVD 做前/后向 rollout 误差分析。
- 不可直接用于 S7/S5：无代码/权重/数据；CARLA 版本未写、仅 Town03/Clear Noon/1000 步/3 trials；连续状态 MBRL 输入，不是 S7 6V+LiDAR+5radar/相机栈；无 CARLA0.9.16/B2D0.0.4/fixed-rig/S5/LEAD；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_ibbl_wm_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML 元数据，无代码/权重/数据/GPU/CARLA）：

```text
OK: IBBL-WM paper/HTML metadata/license contract check (CPU only).
  arXiv 2612.08855v1 (2026-12-05, cs.LG, no comments/journal ref; HTML 8 numbered tables I-VIII/6 figures; PDF not downloaded; paper arXiv nonexclusive-distrib 1.0; Hubei University/WPI/CAS/WAYTOUS/SZ lab/XJTU/OpenSpace Lab; 6 authors)
  paper-only: no repo/project/code/weights/checkpoints/data found; GitHub exact-title search 0; snapshot 4 metadata files; no GPU/DMControl/CARLA
  method: TD-MPC-based model-based RL; Information Bottleneck Encoder (IBE) with value-guided KL compression + state-value feature retention (beta_IBE=0.5); Bidirectional Latent World Model (BLWM) forward/backward latent state+reward prediction k_f=k_b=2 with forward/backward policy networks and TVD rollout-error analysis; backward model training-only; 3 trials; RTX4090+i9-13900KF
  results (paper HTML, 未实测): DMControl 16 tasks mean-allEva/mean-comEva IBBL-WM 851.8/854.4 best vs TD-MPC 749.9/748.9, TD-MPC2 814.1/823.7, EfficientZero V2 708.6/708.6, Dreamer V3 670.7/669.5, EADreamer 740.7/740.7; CARLA 10Hz Town03 Clear Noon max1000 steps low/high traffic averaged: IBBL-WM SR97.9±1.9/CR0/OR0/IR1.1±1.9/ADD143.2±19.9/AR3134.8±398.8 vs SEM2 96.7±1.7/3.3±1.7/0/0/70.8±0.3/2719.1±158.4, TD-MPC 94.3±2.3/0/0/1.9±1.7/110.2±12.6/2680.2±24.8, Dreamer V2 71.0±5.7/29.2±5.7/0/0/55.5±2.7/1655.9±314.8; Gaussian noise sigma=.1 SR95.2 vs w/o IBE86.3, sigma=.2 58.0 vs22.6; salt-pepper p=.15 84.7 vs67.3; complexity IT4.80ms/TT5.2h/GM5.92GB/PN3.17M vs TD-MPC4.61/3.6/2.39/1.54; rollout k=1/2/3 mean807.5/859.6/806.6; forward/backward error .32569/.43993
  caveats: IBE relies on informative value supervision (sparse rewards degrade); CARLA version not specified; Town03/Clear Noon only/max1000 steps/3 trials; baselines from original papers; privileged continuous-state MBRL setup; no code/weights/data; no S7/S5/CARLA0.9.16/B2D0.0.4/LEAD; MBRL world-model/control-robustness watchlist; 未实测
```

事实文件：`repos/ad_models/ibbl_wm/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.08855v1（2026-12-05）、cs.LG、无 comments/journal ref、HTML 8 编号表 I–VIII/6 图、PDF 未下载、paper arXiv nonexclusive-distrib 1.0、作者/单位；
- paper-only 无 repo/project/code/weights/data，GitHub 精确标题检索 0；
- 方法（TD-MPC 基线/IBE/BLWM/TVD）、Table I–VIII/噪声/复杂度/rollout 结果与局限；未实测。

### 没证明

- DMControl/CARLA 代码与结果复现、权重/数据复现、Table I–VIII 数值复现；CARLA 版本/Town 之外场景/真实车辆/低延迟闭环；S7/S5 迁移。**未实测**。
