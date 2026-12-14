# DPPO：Diffusion Policy Policy Optimization（arXiv 2024）

## 1. 元信息

- 论文：**Diffusion Policy Policy Optimization**（**DPPO**），Allen Z. Ren, Justin Lidard, Lars L. Ankile, Anthony Simeonov, Pulkit Agrawal, Anirudha Majumdar, Benjamin Burchfiel, Hongkai Dai, Max Simchowitz，**arXiv:2409.00588v3**（v1 2024-09-01；v3 2024-12-09）。
- 项目页：https://diffusion-ppo.github.io/
- 官方代码：https://github.com/irom-princeton/dppo （**MIT**；Python 3.8/3.10、依赖 Nvidia GPU；含 Gym/Kitchen/Robomimic/D3IL/Furniture-Bench 环境与 diffusion checkpoints；本线只读论文/README，**未安装运行**）。
- 定位：**用 policy gradient（PPO）微调预训练 diffusion policy**；与 DSRL（冻结权重、只在 latent noise 上做 RL）是同一问题的两条互补路线；不是 driving，也不是约束/安全 RL。

## 2. 解决什么问题

- Diffusion Policy 是 BC 的强参数化，但预训练后需要 RL 微调；此前普遍猜测 PG 对 diffusion policy 效率低（因为需反传或多步去噪、有效 horizon 长）。
- 论文证明 **PPO 直接微调 Diffusion Policy 很强**：在 Gym/Robomimic/Kitchen/Furniture-Bench 上总体优于各种 diffusion RL 基线、demo-augmented RL 和 Gaussian/GMM PPO；并有结构化 on-manifold 探索与较强 sim-to-real 鲁棒性。
- 对比 DSRL：DPPO 修改 policy 权重（最后 K' denoising steps），DSRL 完全冻结 base、只学噪声空间策略；两者都需要 RL reward/rollout，但机制/计算/工程约束不同。

## 3. 方法

### 3.1 两层 Diffusion Policy MDP

把 diffusion denoising 过程展开成一个 MDP，再嵌入环境 MDP：

- **环境 MDP** `M_ENV = (S, A, P0, P, R)`；
- **Diffusion MDP** 状态 `s̄_{t̄(t,k)} = (s_t, a_t^{k+1})`（环境和当前 noisy action），动作 `ā = a_t^k`（一步去噪后的 action），`k` 从 K-1 到 0；
- 奖励只在 `k=0`（得到最终 action 与 env 交互）时给 `r_t`，其余 step 奖励 0；
- 转移：`k>0` 时 `(s_t, a_t^k)` 移到下一步去噪；`k=0` 时执行 env transition 并采下一时刻新噪声；
- denoising-step policy 为 Gaussian：
  `πθ(a_t^k | a_t^{k+1}, s_t) = N(μ(a_t^{k+1}, εθ(a_t^{k+1}, k+1, s_t)), σ_{k+1}² I)`
  → 每步 log-likelihood 解析可算，policy gradient 可直接反向传播通过每一步均值。

### 3.2 PPO 实例化

- 在两层 MDP 上套 PPO clipped surrogate（`ratio = πθ/πold`，clip ε）；
- **advantage** 同时考虑环境折扣与 denoising 折扣 `γ_denoise ∈ (0,1)`：
  `A(s̄, ā) = γ_denoise^k · (r̄(s̄,ā) - V(st))`（实际实现用 GAE），`γ_denoise^k` 降低更 noisy 的高 k 步的梯度权重；
- **value estimator 只依赖环境状态 s_t**（不看 denoised action `a_t^1`），论文消融显示这对困难任务/稳定性关键（因为 diffusion policy 内在随机性高）；
- 每步 batch 包含多步去噪动作对数概率，policy 更新通过去噪链反传。

### 3.3 Best practices（对性能/稳定性重要）

1. **只微调最后 K' 个去噪步**：保留预训练权重 θ 用于前 K-K' 步（冻结），复制 θ_FT 只训练最后 K' 步；减少 GPU 显存、加速且基本不掉性能（DPPO 原文 state 20→fine-tune 10，pixel 100→5 DDIM steps 等示例）。
2. **用 DDIM 采样微调**：训练时 `K_DDIM` 可小到 5；训练时设 `η=1`（等价 DDPM，提供探索噪声、保证 Gaussian likelihood 非退化），评估时 `η=0`（确定性）。
3. **noise schedule**：cosine schedule；采样时把 `σ_k` min clip 到更高值（`σ_min^exp` ~0.01–0.1）以鼓励探索；计算 log-prob 时把 `σ_k` 至少 clip 到 0.1 以稳定训练。
4. **网络结构**：MLP 通常更稳；UNet 支持 `Tp > Ta`（如预训练 16 步、微调 8 步）；MLP 对 `Ta<Tp` 训练不稳。
5. **value 只看 state**（不看噪声动作）；GAE 等标准 PPO 细节。

## 4. 论文证据

### 环境与设置

- **OpenAI Gym**：Hopper-v2 / Walker2D-v2 / HalfCheetah-v2；D4RL medium 预训练，dense reward，action chunk Ta=4。
- **Franka Kitchen**：Complete / Partial / Mixed 三数据集；sparse reward，Ta=4。
- **Robomimic**：Lift / Can / Square / Transport；state 与 pixel 输入；MH（多人类）与部分 PH 数据；sparse reward；Ta=4（Transport Ta=8）；state 20→10 denoise steps，pixel 100→5 DDIM steps。
- **Furniture-Bench**：One-leg / Lamp / Round-table，Low/Med 初始状态随机性；50 human demos，Ta=8，sparse stage-completion reward；One-leg 做 zero-shot sim-to-real。
- **D3IL Avoid**：用于分析 structured exploration。

### 主要结果

1. **vs diffusion-based RL 基线**（DRWR/DAWR 自建 RWR/AWR、DIPO、IDQL、DQL、QSM）：Gym 上 IDQL/DIPO 有竞争力，DPPO 稳定且整体最强；Robomimic 上 DPPO 最强，特别是 Transport；其他 off-policy 方法在 sparse reward + action chunk 下容易不稳/开局掉分。
2. **vs demo-augmented RL**（RLPD、Cal-QL、IBRL）：HalfCheetah 上 RLPD 样本效率更高；Kitchen 上 RLPD/IBRL 在 partial/mixed 数据学不好，Cal-QL 有竞争力但 DPPO 在 Kitchen-Complete 等总体最好；Robomimic（PH/MH）DPPO 最终性能明显更强，RLPD/Cal-QL 几乎学不动、IBRL 饱和较低。DPPO fine-tune 不使用 expert 数据，因此对预训练质量敏感（Kitchen partial/mixed 的 demo 不完整会限制上限）。
3. **vs 其他 policy parameterization**（Gaussian-MLP、GMM-MLP/Transformer，同用 PPO）：Robomimic state 上 DPPO 在 Square/Transport 优于 Gaussian/GMM，Lift/Can 也更快到 ~100%；pixel 上 DPPO 在 Square/Transport 明显优于 Gaussian，Gaussian 在 Transport 从 0% 预训练成功率学不动；论文称 DPPO 是首个在 Transport（state 或 pixel）达到高成功率（>50%；state 上 >90%）的 RL 算法。
4. **Furniture-Bench & sim-to-real**：DPPO 在 6 个设置全部提升；Gaussian-MLP 在 Med 设置全部崩到 0（Lamp 一个 seed 除外）且 Round-table Low 也崩。One-leg zero-shot 实机 20 trials @10Hz：**DPPO 80%（16/20）**；Gaussian 仿真 88% 但实机 0%；Gaussian + auxiliary BC loss 仿真 53%/实机 50%。DPPO 微调后的策略展现 corrective behavior、对动力学/初始状态扰动更鲁棒。
5. **消融**：(1) state-only value estimator（不依赖 denoised action）对困难任务关键；(2) noise clipping 有 sweet spot；(3) 只微调少于 K 的 denoising steps 性能可比且更快；(4) 不同 demo 数据量下 DPPO 优于 Gaussian-MLP；(5) 从零训练 Gym 时与 Gaussian 相当。

### 机制分析

- **结构化、on-manifold 探索**：diffusion 每步加噪并拉回 expert manifold，比 Gaussian 只在最终动作加噪声覆盖更广但不乱；GMM 覆盖更窄；
- **渐进式更新**：通过多步去噪逐步改动作分布，对 policy collapse 更稳；
- **鲁棒性**：对动力学/初始状态扰动更稳；
- **caveat**：当需要 aggressive/unstructured exploration 时，on-manifold 结构化探索可能受限（Lamp Low randomness 上 DPPO 略逊 Gaussian）；从零训练时 DPPO 相比 Gaussian 没有明显探索优势；预训练数据需覆盖相关成功模式；wall-clock 比 diffusion RL 基线相当/更快，但比 Gaussian 等 policy parameterization 最多慢约 2×。

## 5. 对 IVFC 的适用性

**潜在价值**

1. **给 AutoMoT/flow policy 提供“权重微调”路线**：IVFC 的 AutoMoT 是预训练 diffusion/flow 规划/策略；如果 AutoMoT 暴露去噪步/可微参数，DPPO 可以只用最后 K' 步 + DDIM 5 步 + PPO 做 RL 微调，保留 BC 行为流形、支持 action chunk。
2. **与 DSRL 形成完整对照**：
   - DPPO：改权重（on-manifold 探索、可纠错/鲁棒、sim-to-real 80% vs Gaussian 0%）；但需反传通过 denoising、on-policy rollout、GPU 显存/算力；
   - DSRL：冻结 base（只学噪声空间、无 BPTT、黑盒 forward、真实样本高效）；但受 base steerability 限制、不改权重、无 cost；
   - 如果 IVFC 进入扩散策略微调阶段，应同预算/同数据对比 DPPO vs DSRL vs residual PPO/SAC。
3. **action chunk 支持**：论文 Ta=4/8 和 pixel/长时程操作；IVFC 之前 BC chunk head 的 first-action MSE 有损失，但 DPPO 的 chunk 是可微去噪链的一部分，另当别论，需实际延迟/反应性测试。
4. **PPO 熟悉**：IVFC 已有 residual PPO 基线（strong α=.15 92.28±1.04），DPPO 是把 PPO 用到 diffusion policy 参数化；概念上直接可比。

**阻塞 / 风险**

1. **r16 无 reward/transitions/CARLA 不可用**：DPPO 是在线 on-policy（需要大量并行环境 rollout）或至少 reward+交互；r16 缺可靠 reward/cost，当前只能 mock/CARLA（GPU+容器+窗口，主闭环占用 GPU，不能抢）。
2. **AutoMoT 接口/可微性**：DPPO 需要访问 denoising steps/可微均值，而不只是黑盒最终轨迹；若 AutoMoT 只暴露最终输出/不可微，DPPO 不能直接用（DSRL 只需 forward）。还需确认 action chunk、DDIM/flow 采样、噪声 schedule、GPU 显存。
3. **GPU/实时性**：论文用 Nvidia GPU、并行仿真、per-token/time wall-clock 比 Gaussian 慢至 2×；IVFC 10Hz/延迟约束下需要测每步去噪+反传/并行数；当前 CPU-only 不占 GPU。
4. **无 cost/shield**：DPPO 只maximize scalar reward（sparse/dense），没有 cost critic/Lagrangian/shield；IVFC 安全仍靠硬 cap/early + cost critic + shield，训练期不能用 DPPO 替代安全层。
5. **pre-training 依赖**：DPPO 不用 expert 数据 fine-tune，预训练数据质量/覆盖决定上限（Kitchen partial/mixed 受限）；IVFC AutoMoT/BC 数据/闭环偏差需先评估。
6. **benchmark 不对口**：Gym locomotion、Robomimic/Kitchen/Furniture 操作、D3IL；没有驾驶/CARLA/舒适性/停止任务/行人/交通规则。
7. **实现许可**：官方 MIT，但依赖多个外部环境/checkpoints、Python 3.8/3.10 + Nvidia GPU；本线未安装运行。

**结论（P2/P3 研究候选）**：DPPO 是“**微调 diffusion/flow policy 权重**”的代表框架，和 DSRL（冻结+噪声 steering）互补；对 AutoMoT 潜在路径有参考价值，但当前被 r16 reward/transitions、AutoMoT 可微去噪接口、GPU/实时性、无 cost/shield 阻塞。第一版默认仍是 residual PPO/SAC + 硬参数/shield；等有 GPU 窗口 + 闭环 adapter + reward/cost 管线后，再按同预算对比 DPPO vs DSRL vs residual。

## 6. 本地 CPU smoke

`experiments/rl_algorithms/dppo_loss_smoke/`：随机 tensor（obs 10、action 3、K=4 denoising steps、batch 256、200 updates、PPO clip .2、γ_denoise=.9、state-only value net）；实现 denoising-step Gaussian policy 的 old/new log-prob、PPO clipped surrogate、denoising-discounted advantage、value MSE；old policy 每 20 步同步以触发 clipping。**不是官方实现、无环境/扩散训练/性能评估。**

结果：

| step | total loss | policy | value | ratio mean | abs log ratio | clip frac | finite |
|---:|---:|---:|---:|---:|---:|---:|---|
| 1 | 0.54346 | 0.06940 | 0.94813 | 1.0000 | 0.0000 | 0.0000 | True |
| 50 | 0.42114 | -0.07676 | 0.99579 | 1.0105 | 0.1311 | 0.1797 | True |
| 100 | 0.46385 | -0.06337 | 1.05444 | 0.9923 | 0.1215 | 0.1680 | True |
| 200 | 0.44391 | -0.04725 | 0.98232 | 0.9922 | 0.1245 | 0.1875 | True |

- 全部 finite；action shape `(256,3)`；**0.46 s** CPU。
- 只验证 loss/梯度链路与 clip 触发；随机 tensor 不能说明 DPPO 在扩散策略微调/IVFC 上有效。详见 `experiments/rl_algorithms/dppo_loss_smoke/README.md`。

## 7. 参考

- 论文：https://arxiv.org/abs/2409.00588
- 项目页：https://diffusion-ppo.github.io/
- 代码：https://github.com/irom-princeton/dppo （MIT）
- 相关：Diffusion Policy（Chi et al. 2023）、DPPO vs DSRL（arXiv:2506.15799）、DQL/IDQL/DIPO/QSM/DRWR/DAWR 基线、D4RL、Robomimic、Furniture-Bench、D3IL
