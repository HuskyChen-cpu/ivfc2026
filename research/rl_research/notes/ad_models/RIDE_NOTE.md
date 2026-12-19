# RIDE（arXiv 2612.07060v1；UC Irvine/XPeng Motors/Waymo/Washington University in St. Louis；verified reasoning slow path→6 latent decision tokens→self-distilled fast path；Qwen3-VL-2B 单次 VLM pass/103.2±0.8ms；WOD-E2E test RFS 8.0163/ADE@3s 1.1609/ADE@5s 2.6316；paper arXiv nonexclusive-distrib 1.0；无项目页/自有代码/权重 URL、无代码发布声明，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 latent decision token/单 pass VLM 效率 watchlist）

更新：2026-12-18  
来源：arXiv **2612.07060v1**（提交 2026-12-04；cs.CV 主类+cs.AI+cs.CL+cs.LG；无 comments/journal ref；HTML **5 表/3 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；8 作者 Yifeng Xiong（UC Irvine/XPeng Motors）、Chenxi Lin（Waymo LLC）、Feng Qiao（XPeng Motors/Washington University in St. Louis；* Work done at XPeng Motors）、Wei Liu/Yikai Wang/Xianming Liu/Hang Zhang（XPeng Motors）、Xiaohui Xie（UC Irvine）；HTML 未打印邮箱/通讯作者；无项目页/自有代码/权重 URL，论文未声明代码发布；仅外部文献链接与公开 driving-pretrained Qwen3-VL-2B checkpoint（无 URL）；2026-12-18 GitHub 精确标题/RIDE WOD-E2E/RIDE latent decision tokens 搜索 **0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：长尾/歧义驾驶中显式语言推理能改善规划，但在推理时生成推理会带来串行解码延迟。**RIDE** 把推理**内化为 latent decision tokens**：训练期两条结构相同的 VLM 路径——**slow path** 接收驾驶上下文+经独立 VLM 验证的离线推理文本，压缩到 `K=6` 个 latent decision tokens（dim 2048），由 flow-matching 轨迹头与 canonical 决策 decoder 联合监督；冻结 slow path 并初始化 **fast path**，fast path 只用部署可用输入（6 个当前帧相机+ego 运动历史文本+路线级导航命令）通过 token-wise cosine 对齐与 canonical 监督**内部自蒸馏** slow path 的 latent 状态，flow loss 以 **gradient firewall** 只更新 flow head（不反传 latent）。推理时只做 **1 次串行 VLM backbone pass**，latent tokens 只算一次并复用于轻量 canonical decoder（速度 meta-action）与 flow-matching head（8 步确定性 Euler 积分，10×2 加速度/航向增量控制，5s@0.5s→10 轨迹点）；再用官方 WOD-E2E RFS 做 rater-feedback RL 微调（G=8 轨迹组内标准化 policy gradient + KL；416 训练/62 验证 rater-labeled 帧）。结果（论文 HTML v1，**未实测**）：WOD-E2E test **RIDE 2B 1 pass 103.2±0.8ms / ADE@3s 1.1609 / ADE@5s 2.6316 / RFS 8.0163**（RTX PRO 6000 Blackwell batch1 bf16；预处理 2.6ms + VLM 97.4ms + canonical decoder 2.4ms + flow head 0.8ms），RFS 低于 DriveMA 8.0748（2B、76 passes、582.3±21.5ms），ADE@5s 最低、ADE@3s 次低（MindVLA-U1 1.0900 更低）；对比 AutoVLA（45 passes/330.0ms/7.5566）、Qwen-Drive-1.0-RL（4B/20 passes/441.0ms/7.9100）、Fast-dDrive（82 passes/873.0ms/7.8227）显著减少 VLM passes/延迟。验证消融（478 rater-labeled 帧）：Full RIDE 8.026；meta-action-only reasoning 7.911；no canonical supervision 7.969；alignment-free transfer 7.713；independent fast-path init 7.277；no gradient firewall 7.970；SFT w/ canonical supervision 7.840；trajectory-only SFT 7.793；oracle slow path（rater-best reasoning）8.079 vs fast path 8.026（差 0.053）。训练：slow 14 epochs/fast 6 epochs 各 8×H800（有效 batch 128、AdamW 1e-5/1e-4、600 warm-up、BF16/FP32）；RL 40 epochs 1×H800（LR 5e-7、batch 8 contexts×8 trajectories）；44,896 训练样本（+2,299 holdout）；~3,008 visual tokens/sample；离线 VLM 生成+独立 VLM evidence/alignment 双验证推理文本。局限：WOD-E2E leaderboard 更高 RFS 条目无公开实现/论文（排除）；仅 WOD-E2E（未测 NAVSIM/闭环/B2D）；2B 紧凑/超参搜索有限；离线推理生成成本高；RL 后仅 62 val 帧；无代码/权重/License；6 相机 WOD-E2E 离线基准，非 CARLA0.9.15/0.9.16/B2D/fixed-rig 6V/S5/LEAD；无 LiDAR/radar；**未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Reason Slowly, Drive Fast: Distilling Explicit Reasoning into Latent Tokens for End-to-End Driving** |
| arXiv/状态 | **2612.07060v1**（2026-12-04；cs.CV 主类+cs.AI+cs.CL+cs.LG；无 comments/journal ref；HTML **5 表/3 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Yifeng Xiong（UC Irvine/XPeng Motors）、Chenxi Lin（Waymo LLC）、Feng Qiao（XPeng Motors/WashU；* Work done at XPeng Motors）、Wei Liu/Yikai Wang/Xianming Liu/Hang Zhang（XPeng Motors）、Xiaohui Xie（UC Irvine）；HTML 未打印邮箱/通讯作者 |
| 项目/代码/许可 | 无项目页/自有代码/权重 URL；论文未声明代码发布；仅外部文献链接（OpenReview VLM-AD、Qwen3.5 blog）与公开 driving-pretrained Qwen3-VL-2B checkpoint（无 URL）；2026-12-18 GitHub 精确标题/RIDE WOD-E2E/RIDE latent decision tokens 搜索 0；无 repo/commit/LICENSE；paper arXiv nonexclusive-distrib 1.0；外部 WOD-E2E/Waymo、Qwen3-VL-2B-Instruct/Qwen3.5、checkpoint、基线实现各自条款；snapshot 4 元数据文件 |
| 方法/评测 | Qwen3-VL-2B driving-pretrained；6 当前帧相机+ego 运动历史文本+路线级导航；6 个 latent decision tokens（2048-d）；canonical decoder 2 层/512/8 heads + 3×FiLM flow-matching head；10×2 控制/5s/8 Euler；slow 14+fast 6 epochs（8×H800），RL 40 epochs（1×H800）；WOD-E2E 离线 test RFS 8.0163/ADE@3s 1.1609/@5s 2.6316；103.2±0.8ms RTX PRO 6000 Blackwell；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **输入/数据**：WOD-E2E（Waymo Open Dataset for End-to-End Driving）长尾基准；6 个当前帧相机（front/front-left/front-right/back-left/back-right/back）；ego 运动历史用短文本摘要；路线级导航命令；Qwen3-VL 预处理 ~3,008 visual tokens/sample；无 LiDAR/radar。
- **推理监督**：离线 VLM 从多视角时序观测+ego 历史+导航+由 GT 未来导出的粗粒度 maneuver/speed 参考生成 perception/interaction/decision 推理；独立 VLM 做 evidence（图像+trace，无参考）与 alignment（trace+参考，无图像）双验证，仅两者通过样本保留；canonical 标签含关键对象/位置行为/相关规则/交互风险/场景条件+maneuver/speed 标签；slow path loss 权重 flow 1.0/canonical 0.5。
- **Latent/action**：slow path 追加 `K=6` 可学习 latent token embeddings（初始化已有 token 均值，随 backbone 微调），取最后层 hidden states `S∈R^{6×2048}`；canonical decoder 2 层 Transformer decoder/512/8 heads/FFN 2048；速度 meta-action 9 类（keep speed/accelerate/pull away/hold stationary/decelerate slightly/decelerate strongly/decelerate to stop/creep forward/stop）+ unknown；推理只解码速度 meta-action；flow head 将 mean-pooled normalized latent tokens 投影到 512-d 条件，3 个 residual FiLM blocks（width 512，输入 latent tokens/ego kinematics/flow time/speed meta-action embedding），输出 10×2（longitudinal acceleration, incremental heading change）5s@0.5s；归一化 `(μ_a,σ_a)=(.060,.762)`、`(μ_Δθ,σ_Δθ)=(0,.05)`；8 步确定性 Euler 从 0 积分，10 点 2Hz 线性插值到 4Hz。
- **自蒸馏**：冻结 slow path 并初始化同构 fast path；fast path 输入无推理文本；loss 权重 flow 1.0 / token-wise cosine latent align 1.0（6 个 token 对齐无需额外投影）/ canonical CE 0.2 / consistency 0.2；gradient firewall detach latent state 与 decision-conditioning embedding，flow loss 只更新 flow head；训练时 GT longitudinal condition 以 p=0.35 替换为 unknown；consistency 对加速度/pull-away 惩罚 5s 端点位移 <2m，对 hold/stop/creep 惩罚终端速度 >1m/s。
- **训练/RL**：44,896 训练样本（+2,299 holdout）；slow 14 epochs/fast 6 epochs，8×H800，per-device batch 1，grad accum 16，effective batch 128；AdamW backbone 1e-5/heads 1e-4，wd 0.01，600 warm-up，每 2,000 步×0.9，grad clip value 1.0，BF16/FP32 master，gradient checkpointing；RL 416/62 rater-labeled val frames，G=8 stochastic trajectories，8 stochastic Euler steps，noise std 0.05/step，组内标准化 advantage，group-normalized policy-gradient + KL（frozen pre-RL fast path），40 epochs 1×H800，batch 8 contexts×8 trajectories，LR 5e-7，wd 0.1，grad norm clip 0.3；推理固定零初始化+贪心速度 meta-action（无采样）。
- **Table 1**：RIDE 1 pass/103.2±0.8ms/ADE@3s 1.1609/ADE@5s 2.6316/RFS 8.0163；DriveMA 76/582.3±21.5/1.1631/2.6620/8.0748；Qwen-Drive-1.0-RL 20/441.0±29.7/1.1900/2.6700/7.9100；MindVLA-U1 2/–/1.0900/2.6600/7.8700；Poutine 61/–/1.2055/2.7419/7.9860；Fast-dDrive 82/873.0±167.7/1.2541/2.9017/7.8227；AutoVLA 45/330.0±0.2/1.3507/2.9580/7.5566；HMVLM 230/–/1.3269/3.0715/7.7367；RIDE runtime 2.6+97.4+2.4+0.8ms；RIDE category RFS 7.1897/8.4547/7.9633/7.9332/7.9004/8.0872/8.5561/7.9863/8.1256/8.0767/7.9070（Spotlight/Constr/Inter/Ped/Cyclist/Multi-lane/Single-lane/Cut-in/Debris/Spec. Veh./Others），仅 Cyclist/Multi-lane/Single-lane/Others 高于 DriveMA。
- **Table 2/3**：Full RIDE 8.026；meta-action-only reasoning input 7.911；no canonical supervision 7.969；alignment-free transfer 7.713；independent fast-path initialization 7.277；no gradient firewall 7.970；SFT with canonical supervision 7.840；trajectory-only SFT 7.793；oracle slow path + rater-best reasoning 8.079 vs fast path 8.026（差 0.053）。
- **局限**：更高 RFS leaderboard 条目无公开实现/论文被排除；仅 WOD-E2E（未测 NAVSIM/闭环/B2D）；2B 紧凑模型/有限超参搜索；离线推理生成+独立验证 VLM 成本；RL 后仅 62 val 帧（post-RL 对比样本敏感）；无代码/权重/License；WOD-E2E 离线 6 相机，非 CARLA0.9.15/0.9.16/B2D/fixed-rig 6V/S5/LEAD；无 LiDAR/radar；103.2ms 为 RTX PRO 6000 Blackwell 非本机；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 RIDE repo/code/weights/project page；论文未声明自有代码发布；abs/HTML 仅外部文献链接（OpenReview VLM-AD、Qwen3.5 blog）和公开 driving-pretrained Qwen3-VL-2B checkpoint（无 URL）；2026-12-18 GitHub 精确标题/RIDE WOD-E2E/RIDE latent decision tokens 搜索 0；snapshot 4 metadata files only。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无 RIDE repo/权重 LICENSE；外部 WOD-E2E/Waymo 数据集、Qwen3-VL-2B-Instruct/Qwen3.5、driving-pretrained checkpoint、基线实现各自条款，未下载。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（5 表/3 图）+ GitHub 搜索/代码发布声明审计；snapshot 4 metadata files only；无代码可执行；无 RIDE/Qwen3-VL/WOD-E2E/GPU/CUDA/CARLA 运行；无 caches；`test_ride_contract.py` 通过。
4. **边界**：WOD-E2E 6 相机离线 VLM 规划研究，不是 S7 fixed-rig 6V+5 radar/LiDAR、非 CARLA0.9.15/0.9.16/B2D0.0.4、非 S5 work-zone/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：reasoning-to-latent decision-token 内化/单 pass VLM 推理效率/rater-feedback RL 轨迹细化 watchlist；不是部署候选/教师。**
- 可借鉴：训练期 verified reasoning 慢路径→latent decision tokens 自蒸馏；gradient firewall 分离 flow loss 与 latent 表示；rollout 级 group-normalized policy gradient + KL 用 benchmark RFS 细化；推理单 VLM pass + 轻量 head 复用 latent state；明确报告 1 pass/103.2ms vs 多 pass 基线的效率对比。
- 不可直接用于 S7/S5：无公开代码/权重/License；Qwen3-VL-2B 6 相机当前帧、无 LiDAR/radar、WOD-E2E 离线基准（非 CARLA/闭环）；6 相机 Waymo rig 与 fixed-rig 6V 标定/传感器配置不同；未测 CARLA0.9.15/0.9.16/B2D/fixed-rig/S5/LEAD；依赖离线 VLM 推理生成+独立 verifier 与 8×H800 级训练；无本地 GPU 复现；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_ride_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- snapshot 仅 4 个元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、`__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、未实测、S7/S5 路线文字断言通过。
