# IVFC 适配建议：从现有 AutoMoT/SFT 到 RL 的最小路线

更新：2026-12-11  
前提：CARLA 0.9.16 + fixed-rig-v1；观测 = 前视 RGB 4 帧 + 1ch LiDAR occupancy BEV + target point/velocity；AutoMoT 输出 decision token + 6×2 traj + 20×2 route；控制器转 throttle/brake/steer；已有 r14/r16 SFT 权重与 r16 1ch 数据。  
约束：不改主 agent/主训练/官方 SDK；不占主训练 GPU；不删数据；不碰 PID 590025。

## 1. 结论先行

1. **不要从零端到端 RL**。现有 AutoMoT + 控制器 + SafetyMonitor 是强基线，端到端 RL 的样本/算力/安全成本都不划算。
2. **第一枪：冻结 AutoMoT，学 3 维 residual 控制**（SAC 或 PPO），动作从 0 初始化、幅度受限、SafetyMonitor 做 shield。  
3. **第二枪：用 r16 做离线 Q（IQL/TD3+BC）**，先不追求闭环提升，而是验证特征/奖励/转移管线，并把 Q 用作候选轨迹重排或安全 veto。  
4. **第三枪：GRPO LoRA**（项目已有 `ivfc_grpo.py` 骨架），在奖励/事件/并行 rollout 可靠后再上。
5. 三个方向都需要一个 **Gymnasium adapter**；官方 fixed-rig 不是 Gym，第一版先做 mock env，闭环 adapter 单独设计。

## 2. 接口映射

### 2.1 观测

第一版 residual 不建议直接吃 4 帧 RGB（样本效率低、CARLA 慢、AutoMoT 已用视觉）。建议：

```text
s_t = [
  speed, steer, yaw_rate, heading_error,       # 4
  target_point (5: speed, cx, cy, nx, ny),     # 5
  traj_6x2 flattened (12),                     # 12
  route_summary (8: 曲率/横向偏移/前视距离等),   # 8
  bev_downsampled (1x64x64),                   # 4096
  optional: rgb_downsampled (4x3x64x128)       # 可选
]
```

- 第一版可以只用低维部分 + BEV 64×64；RGB 作为消融。
- 归一化：按训练集统计；速度/位置用固定范围或 running stats。
- 不要把 `route` 40 维直接丢进 MLP；用曲率/横向误差/前视点等摘要。

### 2.2 动作

```python
action_space = Box(
    low  = np.array([0.0, 0.0, -1.0], dtype=np.float32),  # throttle, brake, steer
    high = np.array([1.0, 1.0,  1.0], dtype=np.float32),
)
```

后处理（必须在 env wrapper 或 policy 输出端做）：

1. `throttle = clip(throttle, 0, 1)`，`brake = clip(brake, 0, 1)`，`steer = clip(steer, -1, 1)`；
2. 互斥：若 `throttle > 0` 则 `brake = 0`；若 `brake > 0` 则 `throttle = 0`（或按最大值归一）；
3. 速率限制：`|steer_t - steer_{t-1}| ≤ 0.1–0.2`，`|throttle_t - throttle_{t-1}| ≤ 0.2`；
4. `reverse=False`，`hand_brake=False`（第一版）；
5. 再过 SafetyMonitor；记录 `intervention_rate`。

Residual 版本：

```python
a_base = controller(AutoMoT_traj, ego_state)       # 现有控制器
delta  = alpha * tanh(policy_res(s))                # alpha 初始 0.1–0.2
a      = clip(a_base + delta, action_low, action_high)
```

- `alpha` 可以课程式增大（0.05 → 0.2）；residual 输出加 L2/幅度惩罚。
- 评估必须同时跑 `alpha=0`（baseline）和 `alpha>0`。

### 2.3 决策频率

- CARLA/官方 env 20Hz；AutoMoT 10Hz（每 2 步）；RL 建议 **10Hz**，动作保持 2 步。
- 如果 residual 需要更快响应（AEB），让 SafetyMonitor 走 20Hz，RL 仍 10Hz。
- 观测历史：4 帧 RGB 与 AutoMoT 对齐（0.5s 间隔）；低维状态可用最近 2–4 步堆叠。

## 3. 三条路线

### 3.1 P0：Residual SAC/PPO（在线，冻结 AutoMoT）

**架构**

```text
s_t → [低维 encoder + BEV CNN] → MLP → Δa_t (3)
a_t = clip(a_base + α Δa_t)
```

- base：AutoMoT + 现有 `TrajectoryController`/`AutomotAgentBackend.control_pid`。
- 动作头备选（不替换第一版）：ACT-style action chunking / Diffusion Policy 见 `diffusion_policy_act_survey.md`；LeRobot 提供 ACT/Diffusion 参考实现（见 `lerobot_survey.md`），但未安装。两者都是模仿学习，仍需 residual/安全层。合成 chunk smoke：每动作延迟约 10× 低（玩具 MLP），但 first-action MSE .000463→.000800；first-action loss 加权最好 .000763，temporal ensembling 3-seed mean .000246，均仍不如 per-step .000204；需 ACT-lite（Transformer+CVAE）。
- RL 只学修正；base 全程冻结、eval、no_grad。
- 算法：SAC（off-policy，样本效率高）为主；PPO 作为 on-policy 对照。
- 实现：SB3（P0），CleanRL 读实现；自定义 `gym.Env` wrapper。

**奖励（proxy，先写清楚假设）**

```text
r_t = 1.0 * Δprogress
    + 0.2 * speed_track
    - 0.5 * |steer_t - steer_{t-1}|
    - 0.1 * |throttle_t - throttle_{t-1}|
    - 0.05 * |Δ²steer|
    - 1.0 * collision          # 事件，若可用
    - 1.0 * red_light          # 事件，若可用
    + 1.0 * arrival            # 事件
```

- shaping 总和限制在 ±0.25（参考 `ivfc_rewards.py` 的 sparse-dominant 设计）；
- 碰撞/红灯/到达是事件，不能每步重复计；
- 训练 reward 与评估 DS/SR 分离，禁止用训练 reward 代替评测。

**训练设置（首轮）**

| 项 | 建议 |
|---|---|
| 场景 | S1、S7（数据/场景相对可控）；先单场景 |
| episode | 30–60s 或到到达/碰撞；固定 route/seed/天气 |
| 步数 | 10k–30k 环境步（residual 小，先看信号） |
| 并行 | 1–2 个 CARLA 实例；不要盲目 8 个 |
| 更新 | SAC batch 256，lr 3e-4，buffer 1e5；CPU 更新即可 |
| 评估 | 每 2k 步跑固定 3–5 个 case；baseline vs residual 同 seed |
| 安全 | SafetyMonitor 开启；记录干预率；residual 幅度限制 |

**成功标准（decision gate）**

- 在固定评估集上，residual 相比 baseline：碰撞不增加，route completion/DS 有可重复提升（≥3 seeds）；舒适度不显著变差。
- 如果 30k 步内无信号：先检查 reward/观测/动作延迟，不要盲目加步数。

**风险**

- CARLA + AutoMoT 单卡 24GB 可能 OOM；用 remote inference / 降渲染 / 串行。
- 控制器延迟/抖动被 residual 放大；先做 open-loop 检查。
- 安全层永远兜底 → RL 学不到危险；奖励加干预惩罚，评估 shield on/off。

**已做的 mock 验证**：strong base 80.3→PPO α=.15 50k/20ep **92.28±1.04（5 seeds；同 best-of-5 92.46±0.71）**，加 L2 residual penalty β=.01 中性、β≥.05 伤 reward，executed jerk γ=.01–.1 无 comfort 收益（act_diff 仍 .011），收紧硬速率限制也略降 reward/act_diff 不变；SAC 50k/20ep **90.38±1.23（5 seeds；旧 20k 77.3±7.9 是低估）**/RecurrentPPO 85.7（α 扫描无稳定值）；weak base 28.0→SAC 50k/20ep **85.83±0.92（5 seeds；旧 20k 75.5±3.6 是低估）**/PPO 50k/20ep 单次 **58.42±10.75**、best-of-5 **59.12±9.31**（旧 20k 54.8±15.2）/RecurrentPPO 5.2（崩溃）。强 base 小修正优先 PPO α≈.15；差 base/大修正优先 SAC（50k/20ep 已确认）；brake/急刹场景 20k 优先 SAC 或“规则/刹车先验 + residual”（PPO 20k 200/500、50k 380/500、100k 500/500；PPO+stop 后固定 brake 先验 20k 500/500；distance prior t58/60/62 也 100%，但 fixed .5 的 max decel/mean |Δbrake| 更低；capped physics cap .40 把规则/PPO 20k 都保持 100% 且 max decel 降到 3.94/3.90；adaptive effective-gain 不切 throttle 时也 100/100、max decel 2.03–3.20，但 g_hat 1.77–2.89 不是真实 gain，true-gain oracle 反而欠刹；**stop intent 切 throttle 后 oracle true-gain 100/100、max decel 2.19–2.22，g_hat 恢复 2.70–8.47**；PPO 20k：no prior+cut 380/500（2.5 0/100），adaptive+cut 500/500、10 seeds 1000/1000、max decel 1.78–3.13；cut 和 prior 缺一不可；stop 延迟 ≤5 步（0.5 s）100/100、10 步 PPO 382/500（规则 60/100）、15 步几乎全失败；delay-aware 训练只把 10 步提到 405/500（2.5 2→25/100），不能创造停车距离；**early 6 m（约 1 s）+ adaptive 在 delay 0/10 都 100/100（max 1.35–3.45），但 fixed .5 + early6 无延迟仅 60/100，固定 early margin 很脆，需按 v×latency 动态提前**；**PPO+early6 20k × 10 seeds 在 delay 0/10 都 2000/2000（max 1.08–3.41、reward -2.5/-8.5），是目前最好的 20k 组合**；但速度 sweep 显示 8 m/s 低 gain 即使无延迟也 0/20（cap .5），需 cap≈.70 + early8；4/6 m/s cap .50/early6 够；**必须速度/增益相关 cap，`v×latency` 只解决时机**；**PPO 8 m/s cap .75/early9 已 5 seeds 1000/1000（max 5.08、reward -16.4），补上 .70/8 的 7/500**；**但 squared decel penalty λ=0.5/2.0 与 λ=0 指标逐位相同，仅 reward 降低；naive scalar comfort penalty 无效**；**8 m/s 硬参数 Pareto：early12 + cap .60 规则/PPO 都 100%，PPO 10 seeds max 4.68（比 cap .75/early9 的 5.08 低）；更早触发+较低 cap 是有效舒适性杠杆**；**速度自适应 v2（4/6 cap .50/early6，8 cap .60/early12）在 4/6/8 × delay0/5/10 全 900/900，8 m/s max 3.57；PPO 8 m/s 10 seeds 2000/2000 但 delay10 max 4.68，规则 v2 是舒适 fallback**；**运行包络：8 m/s early18 可覆盖 2.0 s 延迟（delay20 100/100、max4.50）；10 m/s delay10 需 early15（100、max4.86）；12 m/s delay10 需 early18+cap .90/1.0（100、max5.04）；延迟预算由预览距离决定，early6 约 0.5 s、early18 约 2.0 s**；SAC 20k 300/300；纯 PPO 无先验约需 100k）；LSTM 评估必须维护 `lstm_states`。BC base 无惩罚 residual SAC 71.8 / PPO 65.3 / zero-init SAC 21.3（均退化）；但 **α=.1 + L2 penalty .02–.05 在 3 seeds 上 80.4–83.4（mean 81.7±1.6）**，说明“SFT+residual”可行但必须加 residual 约束；**residual 平滑惩罚为负结果**（γ=.1 3 seeds 74.7±3.2，residual 幅度/抖动更低但 reward 损失更大），**推理端 EMA 也负结果**（κ=.3 79.8，comfort 指标反而变差），**filter-aware 训练也负结果**（κ=.5/.7 3-seed mean 78.4/79.9），**物理 jerk 惩罚不稳健**（γ=.05 3-seed mean 81.0±1.9，seed0 83.1 不能代表），默认关闭。CARLA 下不能按 mock wall-clock 估。文献依据见 `residual_rl_survey.md`。

### 3.2 P1：离线 Q（IQL/TD3+BC）与候选重排

**目标**：不接 CARLA，先用 r16 验证“特征 + 动作反推 + proxy reward + Q 学习”是否成立。

> 已有合成原型 `experiments/rl_algorithms/r16_transitions/`（只读、单测；无真实数据）：定义了 53 维 state、3 维代理动作、proxy reward 和 episode 切分；真实数据可用后替换控制反推/BEV 再跑。  
> 合成 1,180 transitions → d3rlpy IQL/TD3+BC 链路已在 `experiments/rl_algorithms/r16_offline_smoke/` 跑通（2k 步 action MSE 低，5k 步反而退化；**无真实 r16，不能当作离线效果**）。

**数据管线**

```text
r16 jsonl + features
  → 按 (case_id, frame_id) 排序
  → s_t（低维 + BEV）
  → a_t = controller(traj_t, ego_state_t)  # 反推控制
  → s_{t+1}, done
  → r_t = proxy reward（progress/comfort；事件缺失置 0）
  → MDPDataset(train/val by case)
```

**算法**

- IQL：不查 OOD 动作，稳；Q/V 可做 critic。
- TD3+BC：最简 baseline；验证动作反推是否合理。
- CQL：如果担心 OOD，做保守对照；Cal-QL 留到 offline-to-online。

**评估**

- 离线：TD loss、Q/V 分布、专家动作 vs 扰动动作的 Q 排名、BC 一致性、train/val gap；
- 重排：对每个 val 帧，候选 = 专家轨迹 + K 个扰动轨迹；用 Q 排序，看专家是否排前；这不是闭环指标，但能验证 Q 是否有判别力。
- 合成 smoke（16/4 val，IQL/CQL 2k，8 个 σ=.05 高斯扰动）：IQL Q pair_acc .516/top1 .008（几乎随机），CQL .902/.555；**action MSE 低 ≠ Q 可重排**。真实 r16 需用专家轨迹 + 控制器扰动候选重跑，并做 Q 校准。
- checkpoint smoke（16/4，1k–5k）：IQL best 3k（val .00009）、TD3+BC 2k（.01413）、CQL 5k（.00054）、Cal-QL 4k（.00037）；固定 5k 对 3/4 算法不是最佳，真实 r16 必须每 1k 评估 val 选 checkpoint。
- BCQ/CRR smoke：BCQ val .00249/.00220；CRR 2k .7345（未收敛）、5k .00434；只能作对照，CRR 需要更长训练/早停。
- 闭环：只有离线指标有信号才接 CARLA。

**预期**

- 专家数据上策略抽取≈BC；不要期待 IQL 直接超过 SFT。
- 最大价值：Q 作为安全 veto/reranker，或为 Cal-QL/GRPO 提供价值基线。

**风险**

- r16 无原始控制/奖励/碰撞标签；动作反推与数据采集控制器不一致；
- val 只有 3 个 case，统计意义弱；
- 10k 帧训练 CNN 易过拟合；优先低维/冻结特征。

### 3.3 P2：GRPO LoRA（已有骨架）

**现状**：`third_party/AutoMoT-release/train/ivfc_grpo.py` 已实现组采样接口、组内优势、CE/L1 policy gradient、UE 冻结/AE LoRA、KL、dry-run；`ivfc_rewards.py` 已实现稀疏主导奖励。  
**缺口**：

1. `CARLARolloutEnv.reset/step/rollout`：连接 CARLA、加载场景/路线、按 seed 采 G 条轨迹；
2. 事件上报：collision/red_light/arrival/progress 映射；
3. 模型侧：从 SFT checkpoint 加载 UE+AE，确认 LoRA target modules；
4. 训练循环：`grpo_loss_torch()` + 只更新 AE LoRA + 快照同步；
5. 监控：组内方差/熵/KL + 外部 DS/SR。

**建议**：等 P0/P1 的 reward/事件/仿真管线稳定后再接；先做 G=4、horizon=20–40、单场景 dry-run，再扩。

**风险**：G 条 rollout 成本高；组内奖励全相等无梯度；奖励黑客；显存；AutoMoT 推理延迟。

## 4. 最小实验矩阵

| 阶段 | 环境 | 算法 | 数据 | 计算 | 产出 | 决策门 |
|---|---|---|---|---|---|---|
| S0 | mock Gym | SB3 SAC/PPO | 合成 | CPU | 训练/评估/日志链路 | loss 正常、动作有界 |
| S1 | 无（离线） | d3rlpy IQL/TD3+BC | r16 近似转移 | CPU | Q/重排指标 | val 排序有信号 |
| S2 | CARLA 单场景 | SB3 SAC residual | 在线 10k–30k 步 | 3090，串行 | baseline vs residual | 碰撞不增、DS/SR 提升 |
| S3 | CARLA 多场景 | SAC/PPO/Cal-QL | 在线 | 3090，串行 | 泛化/稳定性 | 3 seeds 可复现 |
| S4 | CARLA | GRPO LoRA | 组 rollout | 3090，串行 | AE 微调 | 组内方差/DS 改善 |

## 5. 需要的数据/奖励/仿真支持

### 5.1 数据

- r16：10,679 行 / 116 case；train 10,510 / val 169；缺 S4/S5/S9；S6 只有 pure_pursuit；val 只有 3 case。
- 需要补：
  - 原始控制量（throttle/brake/steer）或可复现的控制器版本/参数；
  - 每帧 ego speed、yaw rate、route progress；
  - 碰撞/红灯/到达/冲出道路事件（至少 eval 集）；
  - 场景/天气/交通/seed 元数据。
- 数据放置：远端工作站 `sft_data/r16_official_*`（18.27 GiB features）；本机不要盲拷，先确认磁盘/挂载。

### 5.2 奖励

- 复用 `ivfc_rewards.py` 的事件语义；新增 off_road/route_deviation/lane_invasion/comfort。
- 事件检测必须在 env wrapper 里做，不能在训练脚本里猜。
- 奖励版本化：每次改 reward 记录 config + git commit；否则实验不可比。

### 5.3 仿真

- Gym adapter 最小接口：
  ```python
  class IVFCEnv(gym.Env):
      def reset(self, *, seed=None, options=None) -> tuple[dict, dict]: ...
      def step(self, action: np.ndarray) -> tuple[dict, float, bool, bool, dict]: ...
  ```
- `info` 至少包含：`speed, route_progress, collision, red_light, off_road, intervention, latency`。
- reset 要支持 scenario/case/seed/weather；step 要幂等/超时保护。
- 第一版 mock env 不做渲染；闭环 adapter 再处理 CARLA/gRPC。

## 6. 计算与排期

- **CPU 阶段（S0/S1）**：本机或工作站 CPU；r16 10k 帧、MLP/小 CNN，几十分钟到几小时；不占 GPU。
- **闭环阶段（S2+）**：3090 24GB；CARLA 渲染 + AutoMoT 推理 + RL 更新可能 OOM。预算：
  - AutoMoT 推理：remote service 或单独进程；
  - RL 更新：CPU（小 MLP）；
  - CARLA：降分辨率/传感器/帧率；
  - 与主训练串行，off-hours；先 1 个 case、短 episode。
- **时间盒**：S0 1–2 天；S1 2–3 天；S2 先 1 天 smoke + 2–3 天短训练；没有信号就停，不堆步数。

## 7. 风险与缓解

| 风险 | 影响 | 缓解 | Kill criteria |
|---|---|---|---|
| 奖励黑客 | 指标虚高/危险 | sparse 主导 + cap + 外部 DS/SR | 训练 reward 升但 DS/SR 不升 |
| 指标盲区 | 只看到达率/出界，忽略速度/舒适/时间退化 | 同时报告 reward/speed/time/comfort；先做敏感性矩阵 | combo_worst 仍 60/60 arrival 但 reward -7.3 |
| 场景依赖 | speed-tracking 判 brake 无关，stop 任务却关键 | 分场景敏感性矩阵（speed/stop/curve） | 只测一个场景就下结论 |
| 动作空间冗余 | speed-tracking 3D 里的 brake 维度未被使用，增加探索维度 | 按任务裁剪：speed-tracking 2D，brake-required 3D/brake gate | brake_mean=0 且 2D 不降 |
| 可辨识但不可执行 | 加了 gain feature 但 policy 忽略，RMA 无效 | 先做 oracle feature ablation/action authority 扫描；α_brake=.5 可让 nominal 全 gain 成功 | oracle 也不改善 / 动作不变 |
| brake 场景算法选择 | PPO 20k 低 gain 0/300、α=.25 200/500；50k 380/500；100k 500/500；SAC 20k 300/300；PPO+bias 20k 500/500 | brake/急刹场景 20k 优先 SAC 或规则/刹车先验 + residual；纯 PPO 无先验约需 100k | PPO+bias 10 seeds 仍 <80% 或仍有 seed 完全不刹车 |
| 刹车先验误触发/舒适性 | 固定 brake .5 在 mock 100%，但真实停止意图/增益不同可能误刹/急刹；distance prior 停得准但 max decel/brake 变化率不低；cap .30 会欠刹；不切 throttle 时低速 throttle creep 会压过小 brake，true-gain oracle 也欠刹；cut 单独在低 gain 仍 0/100；stop 触发延迟 >0.5 s 会明显失败；delay-aware 训练不能创造停车距离；fixed bias + early margin 很脆；8 m/s 低 gain cap .5 即使无延迟也失败 | 用 target=0/停止线/前车/决策 token 提前 **v×latency** 触发；**stop intent 先 throttle=0/brake priority，再叠加 distance-target prior**；**速度/增益相关 cap/early**（4/6 m/s .50/early6，8 m/s .60/early12，10/12 m/s early15–18 + cap .9–1.0）；**延迟预算由预览距离决定**：early6 约 0.5 s、early18 约 2.0 s；PPO+early6 10 seeds 2000/2000；PPO 8 m/s .60/12 10 seeds 2000/2000；规则 v2 4–8 m/s 全 900/900、8 m/s max 3.57；**scalar penalty 无效，硬参数有效**；误触发/预览不足测试 | 误触发 >5% 或 peak decel/jerk 超阈值；低 gain overshoot；g_hat 不随 gain 单调；延迟 10 步整体 <80%；early 后停 <50 m；8 m/s 低 gain 仍 0/20 |
| 分布外 Q | 离线 Q 虚高 | IQL/CQL/Cal-QL；候选扰动评估 | Q 排序不如随机/BC |
| 仿真不一致 | 闭环结论不可迁移 | 研究 env 与官方 env 双评估 | 研究 env 提升、官方不提升 |
| GPU OOM/延迟 | 训练中断 | remote inference/降渲染/串行 | 单步 >200ms 或 OOM 频发 |
| 数据缺失 | 无法训练/评估 | 先 S1/S7；补事件/控制 | 关键字段缺失且无法补 |
| 安全层依赖 | RL 学不到危险 | 干预惩罚 + shield on/off 评估 | shield off 即碰撞 |
| 传感器 bias 不可观测 | RMA/history 估不准 lateral，闭环过纠 | reset 校准 + 相对车道感知/外部参考；heading 可单独在线估 | history 闭环低于 first_obs/shrink |
| 框架腐化 | 复现失败 | 固定 commit/lockfile | 依赖无法安装 |

## 8. 下一步（可执行）

1. `experiments/rl_algorithms/mock_ivfc_env.py`：Gymnasium 接口 + 3 维动作 + proxy reward + 单测。
2. `experiments/rl_algorithms/build_r16_transitions.py`：只读 r16，输出统计/样例，不写回主数据。
3. `envs/rl_offline`：d3rlpy IQL/TD3+BC smoke（Pendulum 或 mock 数据）。
4. 读 `controller.py` 的容器编排，写 `notes/rl_algorithms/closed_loop_adapter_design.md`（不改代码）。
5. 申请一个空闲窗口，测 AutoMoT+CARLA 的显存/时延；只做 1 个 case 的 smoke，不训练。
