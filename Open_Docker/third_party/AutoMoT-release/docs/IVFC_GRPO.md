# IVFC 第二阶段：GRPO 闭环精调（骨架说明）

本目录中的 `train/ivfc_grpo.py`、`train/ivfc_rewards.py` 是**脚本骨架**：
只实现算法接口、数值链路与离线 dry-run，**不加载模型、不连接 CARLA、
不执行真实训练**。真实接入清单见文末。

术语约定：

- **UE** = Understanding Encoder（理解编码器：BEV / ViT / 理解侧 LLM 通路），
  全程冻结、不参与梯度；**不是**仿真器进程。
- **AE** = Action Expert（动作专家 / 生成头），只有它的 LoRA 参数可更新。
- **无 Critic**：不做价值函数拟合，优势完全来自组内归一化。

## 1. 文件布局

| 文件 | 作用 |
|------|------|
| `train/ivfc_grpo.py` | CLI、组采样接口、组归一化优势、CE/L1 policy gradient、UE 冻结与 AE LoRA 挂载、dry-run |
| `train/ivfc_rewards.py` | 稀疏主导奖励函数（碰撞/闯红灯/到达/进度/平滑性/jerk），纯 Python |
| `train/configs/ivfc_grpo.yaml` | 默认配置模板（默认 dry-run） |
| `train/tests/test_ivfc_grpo.py` | 合成单测：只验证优势与奖励数值，不加载模型 |

## 2. 组采样与 GRPO 更新

一次迭代：固定场景 + 冻结的 AE 快照，并行/串行采样 `G ∈ [4, 8]` 条短轨迹
（每条 `rollout_horizon` 步），得到组内奖励 `R_1..R_G`，做组内归一化：

```
mu      = mean(R)
sigma   = max(sqrt(mean((R_i - mu)^2)), std_floor)   # 总体标准差，std_floor 防除零
A_i     = (R_i - mu) / sigma                          # 组内零均值、单位方差
```

无 Critic、无 GAE；所有轨迹共享同一个组内 baseline。若组内奖励全相等，
`A_i = 0`，该步不产生策略梯度（这正是“没有信息增益的组”的期望行为）。

策略梯度（`--loss-type ce|l1`）：

- `ce`（默认）：无旧策略 logprobs 时 `L = -mean(A_i * log pi_i)`（优势加权交叉熵）；
  传入 `old_logprobs` 时为 GRPO/PPO 的 clipped surrogate
  `L = -mean(min(rho_i A_i, clip(rho_i, 1-eps, 1+eps) A_i))`，
  `rho_i = exp(log pi_i - log pi_old_i)`。
- `l1`：把概率 `p_i = clamp(exp(log pi_i), 0, 1)` 代入线性代理
  `L = mean(|A_i| * (1 - sign(A_i) * p_i))`；正优势抬高 `p_i`，负优势压低 `p_i`。

可选 KL 惩罚：`kl_i = exp(log pi_ref - log pi) - (log pi_ref - log pi) - 1`，
`L += kl_coeff * mean(kl_i)`，防止 LoRA 偏离 SFT 策略过远。

关键接口（见源码）：

```python
RolloutResult(trajectory, reward, events, done)         # 一条候选轨迹
RolloutEnv.rollout(request: RolloutRequest, seed) -> RolloutResult
sample_group(env, request) -> list[RolloutResult]        # G 条，G∈[4,8]
compute_group_advantages(rewards, std_floor=1e-4) -> list[float]
policy_entropy_proxy(token_logprobs) -> float                 # 监控用熵代理
grpo_loss(group_rewards, logprobs, loss_type="ce", ...) -> GRPOLossOutput
grpo_loss_torch(...)                                     # 可微版本，真实训练用
freeze_ue_and_attach_ae_lora(model, ...)                 # 惰性 import peft
assert_only_ae_lora_trainable(model)                     # 断言 UE 无梯度
```

所有采样阶段都在 `eval() + no_grad()` 下进行；UE 与 BEV 前端不进入优化器，
优化器只收 AE LoRA 参数（`lr` 默认 `1e-5`，比 SFT 小一档）。

## 3. 奖励设计（稀疏主导）

单条轨迹奖励：

```
R = R_sparse + R_shaping
R_sparse   = -1 * 1[collision]  - 1 * 1[red_light]  + 1 * 1[arrival]
R_shaping  = w_shaping  * (progress - prev_progress)   # --shaping-weight
             - w_smooth * mean((a_t - a_{t-1})^2)
             - w_jerk   * mean((a_t - 2 a_{t-1} + a_{t-2})^2)
             - step_cost * num_steps
```

- 碰撞、闯红灯、到达是**事件**，二值计数（发生一次即计一次），默认权重 ±1。
- `progress` 只做 shaping（`w_shaping` 默认 0.05，CLI 为 `--shaping-weight`），不决定正负号。
- 平滑性/jerk 用相邻动作的差分平方均值，抑制抖动和不连续控制。
- `sparse_reward=true` 时 `R_shaping` 被截断到 `[-shaping_cap, shaping_cap]`
  （默认 0.25）：一次碰撞/闯红灯无法被进度奖励“洗白”；到达也一样不会被
  大进度奖励额外灌水。可通过 `--no-sparse-reward` 关闭截断（不推荐）。
- `reward_breakdown(...)` 返回各分量，便于面板归因。

事件上报格式兼容 `{"collision": True, "arrival": False}` 与
`["collision", {"type": "arrival", "value": 1}]`。

## 4. 显存策略

- UE 与 BEV 前端冻结：不保存其激活梯度，仅前向缓存；可用 `no_grad()` 包裹。
- 只有 AE LoRA 参数参与反向，优化器状态按 LoRA 参数量计（比全量微调小 2~3 个数量级）。
- 组采样不把 `G` 条轨迹拼成一个大 batch 反传：按组顺序 rollout、缓存 tokenized
  trajectory，训练时以 `G` 为 mini-batch 做一次前向/反向；`G` 增大时优先增加
  梯度累积而非 batch 尺寸。
- 长轨迹用 `rollout_horizon` 截断 + KV cache 复用；必要时开梯度检查点（只对 AE）。
- 权重以 bf16 加载；LoRA 参数与 logits 累加用 fp32。
- 每条轨迹只回传**序列级优势乘 logprob**，不做逐 token 价值回归，进一步降显存。

## 5. 监控指标

| 指标 | 含义 / 期望 |
|------|-------------|
| `group_reward_std`（组内奖励方差） | 太低说明场景太简单或策略已收敛，GRPO 无梯度；持续为 0 应换关键场景 |
| `advantage_std` / `clip_fraction` | 归一化后优势分布、被 clip 的比率（突然升高提示策略漂移或 lr 过大） |
| `policy_entropy` | `policy_entropy_proxy()`（`-mean(log pi)`）作为趋势代理：稳步下降正常，骤降说明过早确定性化，考虑加 KL 或熵正则 |
| `mean_kl` | 与 SFT 参考策略的 KL；`kl_coeff>0` 时不应长期顶到阈值 |
| `loss` / `reward_breakdown` | loss 有限；sparse / shaping 分量分开展示，确认稀疏主导 |
| 外部 **DS / SR** | 独立的下游驾驶评分（Driving Score）与成功率（Success Rate），每 N 步离线评测；**不得**用训练 shaping 奖励代替，防止奖励黑客 |

建议每 `log_every` 步打印组内奖励方差/熵/KL，每若干步用固定场景集跑外部
DS/SR；若组内方差下降但 DS/SR 不动，优先检查事件上报是否漏报而非加大 shaping。

## 6. 与 SFT 的衔接

1. SFT 脚本 `train/ivfc_sft.py`（由另一子代理维护）产出初始 AE checkpoint。
2. GRPO 从 `--checkpoint` 读取该 checkpoint：UE 权重原样继承并冻结，BEV 前端不改。
3. 用 `freeze_ue_and_attach_ae_lora()` 冻结全部参数后只在 AE 上挂 LoRA；
   `assert_only_ae_lora_trainable()` 保证没有 UE 参数泄漏进梯度。
4. 以 SFT 策略作为 `ref_logprobs` 来源（可选 KL 约束），避免遗忘。
5. 训练完成后合并 LoRA 到 AE，产出新的 checkpoint 供部署/评测使用。

## 7. 真实接入 CARLA 需要补的部分（骨架刻意未做）

1. `CARLARolloutEnv.reset/step/rollout`：连接 CARLA、加载关键场景与路线、
   设置天气/交通、按 `seed` 构造可复现的 `G` 条并行 rollout；超时/异常回收。
2. 事件上报管线：把碰撞、闯红灯、到达、route progress 映射成 `ivfc_rewards`
   接受的 `events` / `progress`，并对齐符号与二值语义。
3. 模型侧：从 SFT checkpoint 加载 UE + AE（含 BEV 前端权重），按 `--lora-target-modules`
   确认 AE 的真实模块名；rollout 用冻结的 AE 快照（`eval + no_grad`）。
4. 训练循环：用 `grpo_loss_torch()` 计算可微 loss，`optimizer.step()` 只更新 AE LoRA；
   采样与训练之间同步 LoRA 权重快照。
5. 可观测性：按第 5 节接入组内方差/熵/KL 与外部 DS/SR 评测钩子。
6. 输出：保存 LoRA adapter、`configs/ivfc_grpo.yaml` 快照和日志到 `--output`。

## 8. 离线验证

```bash
python -m py_compile train/ivfc_grpo.py train/ivfc_rewards.py train/tests/test_ivfc_grpo.py
python -m unittest discover -s train/tests -v
python train/ivfc_grpo.py --config train/configs/ivfc_grpo.yaml
```

最后一条命令只做 dry-run：合成 rollout + 假 logprobs，打印奖励、优势与 loss，
不会读 checkpoint、不会连 CARLA。
