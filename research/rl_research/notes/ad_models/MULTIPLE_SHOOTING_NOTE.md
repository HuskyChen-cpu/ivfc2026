# Multiple Shooting / PALM（arXiv 2612.27954v1；NYU/AMI Labs；first-order multiple shooting + augmented Lagrangian 在 learned latent world model 中联合优化动作与 latent states；DINO-WM/DINOv2-S；PointMaze/Wall/PushT；Wall crossing 85.6% / PointMaze passthrough 87.9% / rest 60.6% vs gradient baselines；开放循环/2D/simulation 限制；9 表/11 图，paper CC BY 4.0；无自有代码/权重/数据 URL，仅承诺发表后发布，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 latent-world-model 规划 watchlist）

更新：2026-12-19  
来源：arXiv **2612.27954v1**（提交 2026-12-17；cs.RO 主类 + cs.LG；无 comments；无 journal ref；HTML **9 表/11 图**（Tables 1–9；Figures 1–11）；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；2 作者 Oumayma Bounou（NYU；通讯 `ob2184@nyu.edu`）、Yann LeCun（NYU、AMI Labs）；HTML 未打印其他邮箱；无自有项目页/代码/权重/数据 URL；Appendix A.2.10 承诺发表后发布 code/configs/trained world-model checkpoints（当前不可用）；2026-12-19 GitHub 精确标题/相关短语搜索 **total_count 0**（泛化短语 `Multiple Shooting world models` 返回 2 个无关 repo）；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：基于 learned latent world model 的规划通常采用 **single shooting**（只优化动作、自回归 rollout 评估目标），会累积预测误差、陷入局部极小、梯度需穿过 T 次 predictor 复合、且不可并行。**PALM** 将规划改写为 **multiple shooting**：同时优化动作和中间 latent states，用显式动力学约束 `z_{t+1}=f(z_t,u_t)`；每步约束只调用 predictor 一次，误差不复合、梯度不穿长链、约束可并行。用 **augmented Lagrangian** 求解：逐时间步乘子 `λ_t` 与惩罚 `ρ_t`（多模态 latent 时按模态缩放残差），内层固定 **K=5** 步 Adam（不精确最小化），外层更新乘子（η=.1）与惩罚（ρ_init=1、γ=5、ρ_limit=2×10⁴）；停止准则 + 最多 800 外层迭代。世界模型为 DINO-WM 风格：冻结 **DINOv2-S** + 2 层 CNN projector（384→192→8，14×14×8）+ 10-d proprio/action encoder + ViT 风格 predictor（depth6/16heads/MLP2048，H=3 训练、H=1 规划）；latent state 1568+10=**1578-d**。评测：**PointMaze / Wall / PushT** 25 个集合（Table 2），DINO-WM 离线轨迹；baselines：SS-Grad、CEM、MPPI、LatCo、GRASP；A100 bf16。结果（论文 HTML v1，**未实测**）：**Table 1** 成功率（Wall same-side / crossing / PointMaze passthrough / rest / PushT）：CEM 99.8/97.4/91.7/86.8/39.7；MPPI 99.3/96.0/90.2/96.8/30.4；SS-Grad 82.8/61.7/55.3/29.5/40.3；GRASP 74.3/55.0/71.1/35.6/37.9；LatCo† 99.7/27.2/63.7/15.9/28.8；**PALM 98.6/85.6/87.9/60.6/37.6**（Wall crossing/PointMaze 最强 gradient-based；CEM Wall crossing 最高/MPPI rest 最高；PushT SS-Grad 略高）。Wall crossing k=50 PALM **78.1%** vs SS-Grad 31.1/GRASP 26.1/LatCo 7.3（§4.2/Table 8；**abstract 写 82% vs ≤31%，与正文 78.1% 不一致**）。Goal loss PALM vs SS-Grad：PointMaze .021 vs .337、Wall .0095 vs .056、PushT SS-Grad .024 vs .033。**Table 5** 消融（SR/residual/rollout loss）：w/o multipliers 68.2/2.35/10.8；fixed ρ 73.5/4.70/4.71；scalar constraints 61.1/1.77/14.4；full 74.1/2.23/4.65。**Table 7** PushT 逐集合 PALM 10.0–70.0%。**Table 9** Wall PALM SR92.1 vs SS-Grad 72.2/66.3；**Table 8/效率**：A100 上 PointMaze passthrough 70% 需 8.5s（CEM 30.7s/MPPI 13.7s）、Wall crossing 50% 需 14.4s（26.3s/19.7s）；其他 gradient-based 全 <40%；PushT SS-Grad 最快。局限：仅开放循环（未来 closed-loop MPC/采样初值/多次求解）；2D 低维动作空间；仅 DINO-WM 一种世界模型；仅仿真无实机；未约束 shooting nodes 靠近训练分布；无代码/权重/数据；无 DINO-WM/PushT/PointMaze/Wall/A100/GPU/CARLA 运行；**未实测**。**S7/S5 latent-world-model 一阶 multiple shooting/augmented Lagrangian 规划与效率 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Multiple Shooting for Gradient-Based Planning with World Models**（PALM） |
| arXiv/状态 | **2612.27954v1**（2026-12-17；cs.RO 主类+cs.LG；无 comments；无 journal ref；HTML **9 表/11 图**；PDF 未下载；paper **CC BY 4.0**） |
| 作者/单位 | Oumayma Bounou（NYU；通讯 ob2184@nyu.edu）、Yann LeCun（NYU、AMI Labs）；HTML 未打印其他邮箱 |
| 项目/代码/许可 | 无自有项目页/代码/权重/数据 URL；Appendix A.2.10 承诺发表后发布 code/configs/world-model checkpoints；2026-12-19 GitHub 搜索 0；snapshot 4 metadata files only；paper CC BY 4.0；外部 DINO-WM/DINOv2-S/PushT/PointMaze/Wall/CEM/MPPI/LatCo/GRASP/SS-Grad/A100 各自条款未下载 |
| 方法/评测 | PALM first-order multiple shooting + augmented Lagrangian（逐时间步 multipliers/penalties，K=5 Adam 内步，最多 800 外层）；DINO-WM 世界模型（DINOv2-S + 14×14×8 latent + 1578-d state + ViT predictor）；PointMaze/Wall/PushT 25 集合；A100 bf16；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Single shooting 问题**：仅优化动作，自回归 rollout 累积误差；非凸多局部极小；梯度穿 T 层 predictor；逐时间步串行。
- **Multiple shooting/PALM**：引入中间 latent states `z` 与动作 `u` 同为变量；约束 `z_{t+1}=f(z_t,u_t)`、动作界投影；目标 `(α_g/2)‖z_g−f(z_{T−1},u_{T−1})‖² + α_u` 动作正则 + 逐时间步 `λ_t^T c_t + (ρ_t/2)‖c_t‖²`；多模态残差按模态 `S_m` 缩放；内层 K=5 Adam 步（不精确最小化），外层乘子/惩罚更新（η=.1、ρ_init=1、γ=5、ρ_limit=2e4）；停止准则；最多 800 外层迭代；动作 lr 1e-2/2e-1/2e-2（Wall/PointMaze/PushT）、latent lr 1、每 10 外层 ×.99、α_g=1e4·max(1,T−4)、α_u=0、动作初始化 N(0,I)、latent 插值+正交高斯噪声（.95）。
- **World model**：冻结 DINOv2-S（dinov2_vits14）224×224→14×14×384 tokens；2 层 CNN projector（3×3 stride1 pad1, layernorm）384→192→8 → 14×14×8；proprio/action 各线性投影到 10-d；latent state=1568+10=**1578-d**；predictor ViT-style（depth6、16 heads dim64、MLP2048、dropout .1、learned temporal/spatial pos emb、causal masking H=3；规划 H=1）。Training：离线 DINO-WM 轨迹，batch32、224×224、frameskip5、0.9:0.1 split；PushT 2 epochs、PointMaze/Wall 100 epochs；Adam lr 5e-4（predictor/action/proprio）、3e-4（decoder only）、1e-6（projector）；无 scheduler。
- **Env/actions**：2-d 连续动作 + frameskip5 → 优化 10-d 动作；Wall 位移界 [−1.8,1.8]；PointMaze 力界 [−1,1]；PushT 相对位移界 [−0.34,0.35]；gym 风格 PointMaze/Wall/PushT。
- **Eval**：Table 2 共 25 集合（Wall same-side/crossing k=25/30/40/50；PointMaze passthrough k=10/15/20/25、rest k=25/30/35/40；PushT k=25 9 组 translation{25,50,100}px×rotation{.2,.8,1.5}rad）；每集合 300 对（PushT 284–300）；baselines 共享同一 DINO-WM；SS-Grad、CEM、MPPI、LatCo、GRASP（GRASP 改为固定 open-loop refinement phases）；指标 SR mean±std 3 seeds（LatCo 1 seed）、goal loss、residual、A100 50-pair batch 时间（仅 planner 优化）、消融。
- **Table 1 SR%**（Wall same-side / crossing / PointMaze passthrough / rest / PushT）：CEM 99.8±0.1/97.4±0.1/91.7±0.4/86.8±0.4/39.7±0.5；MPPI 99.3±0.1/96.0±0.5/90.2±1.0/96.8±0.6/30.4±0.2；SS-Grad 82.8±0.5/61.7±0.8/55.3±1.0/29.5±0.9/40.3±0.4；GRASP 74.3±0.6/55.0±0.4/71.1±0.8/35.6±1.3/37.9±0.2；LatCo† 99.7/27.2/63.7/15.9/28.8；**PALM 98.6±0.3/85.6±0.1/87.9±0.8/60.6±0.5/37.6±0.3**。
- **距离/目标损失/复现 caveat**：Wall crossing k=50 PALM 78.1%（SS-Grad 31.1/GRASP 26.1/LatCo 7.3）；abstract 云 82% 与正文 78.1% 不一致；goal loss PALM vs SS-Grad PointMaze .021 vs .337、Wall .0095 vs .056、PushT .024 vs .033（SS-Grad 更低）。
- **Tables 5–9**：Table5 消融 w/o mult 68.2/2.35/10.8；w/o mult fixedρ 65.6/4.07/11.4；fixedρ 73.5/4.70/4.71；scalar 61.1/1.77/14.4；full 74.1/2.23/4.65。Table6 fixed-ρ：w/o mult 50.8/65.6/62.9/60.5（ρ=1/5e3/1e4/2e4）；fixed 32.9/73.2/70.3。Table7 PushT PALM：.2rad 70.0/53.0/40.0、.8rad 46.4/44.7/28.0、1.5rad 21.8/20.1/10.0。Table8：Wall avg SR92.1/gap.033、PointMaze74.3/.228、PushT37.6/.152；hardest Wall cross50 78.1、PM rest40 41.9、PushT100/1.5rad 11.6。Table9：Wall PALM SR92.1/J3.59/‖∇‖10.6 vs SS-Grad αu=.01 72.2/17.3/2.94、αu=0 4000步 66.3/11.9/1.74；PointMaze PALM 74.3/6.07/27.6 vs 42.4/26.6/28.2、36.0/27.3/5.13；PushT PALM 37.6/3.94/22.3 vs 40.3/2.55/4.07、35.1/3.26/2.28。
- **效率**：A100 50-pair batch：PointMaze passthrough 70% PALM 8.5s vs CEM 30.7s/MPPI 13.7s；Wall crossing 50% 14.4s vs 26.3s/19.7s；70% PALM/MPPI 24.5/24.1s；其他 gradient <40%；PM rest k=25 PALM 41.7%@2.1s 但终值低于 CEM/MPPI/GRASP；PushT SS-Grad 最快。
- **局限**：仅 open-loop（未来 closed-loop MPC/采样初值/多 PALM solve）；2D 低维动作空间；仅 DINO-WM 一种世界模型（模型保真/维度敏感性未刻画）；仅仿真无实机/3D 接触丰富操作；未约束 shooting nodes 近训练分布以防 model exploitation；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无自有项目页/代码/权重/数据 URL；Appendix A.2.10 称 code/configs/world-model checkpoints 发表后发布（当前无）；2026-12-19 GitHub 精确标题/短语搜索 total_count 0；snapshot 4 metadata files only。
2. **许可**：paper **CC BY 4.0**；无代码/权重 LICENSE；外部 DINO-WM/DINOv2-S/PushT/PointMaze/Wall/CEM/MPPI/LatCo/GRASP/SS-Grad/A100 等各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：arXiv v1 abs/HTML（9 表/11 图；无 comments）+ GitHub 搜索 0；snapshot 4 metadata files only；无代码可执行；无 DINO-WM/DINOv2/PushT/PointMaze/Wall/A100/GPU/CUDA/CARLA 运行；无 caches；`test_multiple_shooting_contract.py` 通过。
4. **边界**：PointMaze/Wall/PushT 开放循环仿真规划研究；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：first-order multiple shooting/augmented Lagrangian latent-world-model 规划、状态-动作联合轨迹优化、开放循环规划效率 watchlist；不是部署策略/教师。**
- 可借鉴：将 single-shooting 改为 multiple shooting，每步只调用 predictor 一次，避免误差复合与长链反传；augmented Lagrangian（逐时间步乘子/自适应惩罚）+ K 步一阶内层求解，无需二阶 Gauss-Newton 大规模求解；Wall/PointMaze 长距离鲁棒性、goal loss/残差/停止条件/固定 ρ 消融、A100 时间-成功率曲线；DINOv2-S + CNN projector + 小 ViT predictor 的轻量 latent world model（1578-d state）。
- 不可直接用于 S7/S5：仅 2D PointMaze/Wall/PushT 仿真开放循环规划，无 CARLA/实车/控制闭环/S5 施工区/LEAD；无真实感知/多传感器/固定 rig 6V+5 radar；仅 DINO-WM 一种世界模型，无实机验证；abstract 82% 与正文 78.1% 不一致；无公开代码/权重/数据（仅承诺发表后发布，当前不可用）；无本地 GPU/CUDA 复现；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_multiple_shooting_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- snapshot 仅 4 个元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、`__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、未实测、S7/S5 路线断言通过。
