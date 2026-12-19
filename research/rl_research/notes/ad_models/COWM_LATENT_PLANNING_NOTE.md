# CoWM / Budget-Adaptive Latent Planning with Action-Coherent World Model（arXiv 2612.28519v1；Sun Yat-sen University/Sunnymist World；10.65M 共享 6 层 DiT 同时做 flow-matching Action Head 与并行 future Latent Head；SIGReg；同一 checkpoint 支持 Prediction/Selection/Refinement 三档预算推理 + 平台 latency model；8 个 visual-control 任务；标准任务 CoWM-Selection 98.25%/Refinement 98.67% vs LeFlow 96.25%，10.65M 参数；RTX 4090/3060/Jetson Orin Nano/Raspberry Pi 5 延迟；17 表/9 图，paper CC BY 4.0；无公开代码/权重/数据，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 latent planning watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.28519v1**（提交 2026-12-17；cs.RO 主类+cs.CV+cs.LG；comments **23 pages, 9 figures, including supplementary material**；无 journal ref；HTML **17 表/9 图**（Tables 1–17；Figures 1–9）；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；4 作者 Xin Wen*、Jiahua Ma*、Wangxin Liu、Ruimao Zhang†（Sun Yat-sen University；Sunnymist World；* 共同一作，† 通讯；HTML 无邮箱；LLM usage statement OpenAI Codex/ChatGPT/GPT Image）；无项目/代码/权重/数据 URL；2026-12-19 GitHub 精确标题/CoWM latent planning 搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无权重/数据下载；Table 1 的 † released weights 只标注 baseline **Sub-JEPA**，不是 CoWM。

结论先行：CoWM 面向 JEPA 式潜空间世界模型规划中在线 MPC/CEM 迭代采样开销大的问题，提出**轻量 action-coherent 世界模型 + 预算自适应推理**。观测与目标经视觉 encoder 得 `z0,zg`；**共享 6 层 DiT** 同时承载 **flow-matching Action Head**（S 步从高斯噪声生成动作序列）与 **action-conditioned Latent Head**（以 action 估计为输入、learned queries + causal attention **并行**一次预测全部 H 个未来 latent，无自回归 rollout）；联合训练 `L = L_act + λ_fut L_fut + λ_reg L_SIGReg`（λ_fut=1、λ_reg=0.09，SIGReg 防表征坍缩；共享 ViT+DiT+action-input coupling，标准任务 10.65M 最大参数；10 epochs/stage、batch128、AdamW lr5e-5/wd1e-3/clip1.0）。同一 checkpoint 支持三档推理：**Prediction**（N=1,K=0）、**Selection**（N>1,K=0，并行预测各候选未来并用 goal cost `Σ w_h ||ẑ_h−z_g||_p^p` 选最低）、**Refinement**（N>1,K>0，冻结模型对选中动作序列做 K 步有界梯度更新）；并用分片 latency model `T(S,N,K)` 按平台预算选配置。结果（论文 HTML v1，**未实测**）：**标准 4 任务**（TwoRoom/PushT/Reacher/OGBench Cube-Single，6 eval seeds）：LeWM 77.08%/Sub-JEPA 80.58%/Fast-LeWM 78.67%/Fast-LeWM-SC 82.00%/LeFlow 96.25%（32.18M）；**CoWM-Prediction 94.08%**、**CoWM-Selection 98.25%**、**CoWM-Refinement 98.67%**（10.65M）。**扩展 4 任务**（OGBench Scene/Finger Turn hard/OGBench Cube-Double/FetchSlide）：LeWM 13.42%/Sub-JEPA 16.25%/Fast-LeWM 19.92%/LeFlow 48.50%；**CoWM 59.00%/64.92%/65.67%**（10.67M；Scene Prediction 64.00% vs 最强 baseline 18.33%）。延迟 Table 2（RTX 4090/RTX 3060/Orin Nano/Raspberry Pi 5 CPU，ms）：Prediction **4.33/16.65/37.87/338.12**、Selection **5.67/18.53/65.16/739.73**、Refinement **8.98/25.89/101.20/822.68** vs LeFlow 16.26/58.13/351.48/6,830.68、LeWM 398.01/1,951.54/11,120.44/117,115.54；Prediction 比 LeWM 快 91.93–346.38×、比 LeFlow 快 3.49–20.20×；Selection 比 LeWM 70.25–170.65×、比 LeFlow 2.87–9.23×；25Hz/1000ms 预算下三档在 Orin Nano 与 Pi5 均 <1000 ms，baseline 中仅 LeFlow 在 Orin Nano 达标、Pi5 全不达标。预算规律：Prediction 在 S=2 最好；Selection N>32 增益递减（S=2 N 32→128 仅 +0.31 分，实用 N=32–64）；Refinement K>4 平台化；latency model MAPE 0.42%/2.72%。50 步累计规划时间（4090/Orin，ms）Prediction 9.85/110.49、Selection 12.74/182.09、Refinement 19.28/231.95 vs LeFlow 34.20/702.79、LeWM 783.94/22,262.45。Pi5 FP32 Prediction ViT 占 290.99/331.89 ms（88%）；OpenVINO FP16 降 108–112 ms（13–33%）且成功率变化 ≤0.50 分，XNNPACK W8A8 降 1.84 分。局限：仅仿真 visual-control 任务、每任务 checkpoint；Pi5 视觉 encoder 瓶颈；未来工作更可靠 goal scoring 与额外算力收益；无公开代码/权重/数据；非 AD/CARLA；无 GPU/Jetson/Pi5/CARLA 运行。**S7/S5 latent world-model planning watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **CoWM: Budget-Adaptive Latent Planning with Action-Coherent World Model** |
| arXiv/状态 | **2612.28519v1**（2026-12-17；cs.RO+cs.CV+cs.LG；comments 23 pages/9 figures incl supplementary；无 journal ref；HTML 17 表/9 图；paper CC BY 4.0） |
| 作者/单位 | Xin Wen*、Jiahua Ma*、Wangxin Liu、Ruimao Zhang† — Sun Yat-sen University / Sunnymist World；HTML 无邮箱；LLM usage statement |
| 项目/代码/许可 | 无项目/代码/权重/数据 URL；GitHub 搜索 0；snapshot 4 metadata files only；paper CC BY 4.0；无 repo/LICENSE；† released weights 仅指 baseline Sub-JEPA |
| 方法/评测 | 共享 6 层 DiT Action Head（flow matching）+ Latent Head（并行 future prediction）；SIGReg；Prediction/Selection/Refinement 三档推理；8 仿真任务 × 4 平台；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Model/Training**：共享 ViT+6 层 DiT；Action Head 条件 flow matching（S 步）；Latent Head 以 action 估计为输入并行预测 zhat_{1:H}（learned queries/causal attention）；`L=L_act+λ_fut L_fut+λ_reg L_SIGReg`（λ_fut=1、λ_reg=.09）；10.65M 最大参数（标准任务）；10 epochs/stage、batch128、AdamW lr5e-5/wd1e-3/clip1.0。
- **Inference**：Prediction(N=1,K=0)；Selection(N>1,K=0，goal cost 选最低)；Refinement(N>1,K>0，冻结模型 K 步梯度更新)；latency model 按平台预算选配置；同 checkpoint 不重训。
- **Results**：标准 4 任务 **94.08/98.25/98.67%**（10.65M）vs LeFlow 96.25%（32.18M）、LeWM 77.08%；扩展 4 任务 **59.00/64.92/65.67%** vs LeFlow 48.50%、LeWM 13.42%；延迟 Prediction 4.33/16.65/37.87/338.12 ms，Selection 5.67/18.53/65.16/739.73 ms，Refinement 8.98/25.89/101.20/822.68 ms（RTX 4090/3060/Orin Nano/Pi5）；预算趋势、latency MAPE、Pi5 OpenVINO/XNNPACK 见上。
- **局限**：仅仿真 visual-control、每任务 checkpoint；Pi5 ViT 编码瓶颈；无代码/权重/数据；无 AD/CARLA；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 repo/项目页；abs/HTML 无自有代码/权重/数据 URL；GitHub 精确标题/CoWM latent planning 搜索 total_count 0；snapshot 4 metadata files。
2. **许可**：paper **CC BY 4.0**；无 repo/LICENSE；外部基准与基线未下载。
3. **CPU-only 审计（2026-12-19）**：abs/HTML 17 表/9 图；无代码可执行；无 TwoRoom/PushT/Reacher/OGBench/FetchSlide/PyTorch/RTX/Jetson/Pi5/CARLA 运行；无 caches；`test_cowm_latent_planning_contract.py` 通过。
4. **边界**：仅机器人 visual-control 仿真规划；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：潜空间世界模型/预算自适应规划 watchlist；不是策略/教师。**
- 可借鉴：共享 DiT 的 Action Head + 并行未来 Latent Head（无自回归 rollout）；SIGReg 表征正则；同一 checkpoint 的 Prediction/Selection/Refinement 三档算力分配；goal cost 选候选 + 有界梯度 refinement；按平台拟合 latency model 与预算推荐；跨 RTX/Jetson/Pi5 延迟与成功率/加速报告。
- 不可直接用于 S7/S5：仅 8 个 robotic visual-control 仿真任务、图像目标 latent planning，无驾驶转向/油门/CARLA；每任务 checkpoint；Pi5 ViT 编码占 88%；无代码/权重/数据；无 CARLA/fixed-rig/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_cowm_latent_planning_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`；无 caches。
- 关键事实、表 1/2/3/5/6/7、无代码审计、CC BY 4.0、未实测、路线断言通过。
