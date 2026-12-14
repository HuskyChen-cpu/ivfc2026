# CARLA / 自动驾驶 RL 生态与安全/残差/分层/模仿+RL

本文分三块：CARLA 环境与评测、安全/约束与 residual/hierarchical/imitation+RL、IVFC 的接入差异。  
未实际启动 CARLA；以下基于项目文档、公开论文/仓库阅读，版本兼容性标注为“需核实”的地方不要当成结论。

## 1. CARLA 基础

- CARLA 论文：https://arxiv.org/abs/1711.03938
- 官网/文档：https://carla.org/ ，https://carla.readthedocs.io/
- 架构：Unreal Engine 服务端 + Python/C++ 客户端；支持同步/异步模式、传感器（RGB/深度/语义/LiDAR/Radar/IMU/GPS）、天气、交通管理器。
- 研究常用接口：PythonAPI 直接 `client.get_world()` / `spawn_actor` / `tick()`；或 ScenarioRunner/Leaderboard 做场景与评测。
- 许可证：CARLA 代码通常 MIT；资产/地图有单独条款，商用/再分发前查仓库 LICENSE 与资产说明。

### 1.1 CARLA 版本与 IVFC

- IVFC 使用 **CARLA 0.9.16 + fixed-rig-v1**（项目文档）。
- 官方 Leaderboard / ScenarioRunner 对 CARLA 版本敏感；研究环境如果和官方镜像不一致，闭环结果不能直接等同于比赛评分。
- 0.9.16 的 Python API/容器镜像/UE 资产要按项目锁定；不要用 `latest` 或社区旧脚本直接套。

### 1.2 评测栈

| 组件 | 作用 | 备注 |
|---|---|---|
| CARLA Server | 仿真世界/渲染/物理 | GPU 渲染，和 AutoMoT 推理抢显存 |
| CARLA PythonAPI | spawn/控制/传感器 | 最底层，适合自建 Gym wrapper |
| ScenarioRunner | 预定义场景执行/判分 | 场景逻辑多，版本耦合 |
| Leaderboard | 官方 AD 评测（路线、交通、规则） | 更接近比赛，但依赖多、启动重 |
| 自建 Gym wrapper | RL 训练接口 | 需要自己定义 reward/termination/reset |

社区有多个 CARLA Gym wrapper，但维护/版本参差；**Roach** 是较完整的 RL 参考：

- Roach：End-to-End Urban Driving by Imitating a Reinforcement Learning Coach（ICCV 2021）
  - 论文：https://arxiv.org/abs/2108.08265
  - 仓库：https://github.com/zhejz/carla-roach
  - 思路：先用 RL（BEV 输入、连续低层动作）训一个“教练”，再用 IL 把教练蒸馏成相机端到端；RL 教练比 autopilot 强，IL 学生接近教练。
  - 版本：CARLA 0.9.10.x 时代（README 本次访问超时，使用前必须核实版本/依赖）。
  - 价值：动作/奖励/观测设计、Gym wrapper、训练规模都可参考；**不能直接套 0.9.16**。
- CIRL：Controllable Imitative Reinforcement Learning for Vision-based Self-driving（ECCV 2018）
  - 论文：https://arxiv.org/abs/1807.03776
  - 思路：IL + RL 结合，用 CARLA 做可控驾驶；版本更老，主要读设计。
- CARLA 原论文的端到端 IL 基线：适合做参照，不是 RL。

## 2. 安全/约束 RL

### 2.1 约束 MDP 与 CPO

- CPO：Constrained Policy Optimization，https://arxiv.org/abs/1705.10528
- 形式：最大化 `E[Σ r]`，满足 `E[Σ c_i] ≤ d_i`；用 trust region 同时约束策略变化和 cost。
- 优点：有理论保证；缺点：二阶优化/实现复杂，像素/大网络难扩展。
- IVFC：可以把碰撞、冲出道路、闯红灯作为 cost；但第一版用 **Lagrangian PPO** 更简单：
  `L = L_PPO - λ * mean(cost)`，λ 自适应（cost 超限增大）。
- 安全层（shield）：现有 `SafetyMonitor` 直接覆盖危险动作；这是最便宜的安全保障，但要记录干预率，避免 RL 学会“反正会被救”。
- 观测鲁棒性（常值 bias/噪声）：见 `observation_robustness_survey.md`（SA-MDP / ATLA / RORL）；工程校准与 shield 优先，训练期方法先在 mock 验证。

### 2.2 Residual RL

- 论文：Residual RL for Robot Control https://arxiv.org/abs/1812.03201；Residual Policy Learning https://arxiv.org/abs/1812.06298
- 形式：`a = a_base(s) + α * π_res(s)`，`π_res` 从 0 初始化、输出有界；base 是 AutoMoT/控制器。
- 优点：不破坏基线；探索空间小；样本效率高；安全层易叠加；适合 IVFC 现有栈。
- 坑：residual 幅度/频率要限制；base 的延迟/抖动会被 residual 放大；奖励要惩罚过大修正；评估必须同时看“无 residual”和“有 residual”。

### 2.3 Hierarchical RL

- 经典 options：Sutton/Precup/Singh 1999；HIRO https://arxiv.org/abs/1805.08296；HAC https://arxiv.org/abs/1712.00948。
- 形式：高层策略选 option/子目标（车道保持、变道、转弯、停车），低层控制器执行；高层低频、低层高频。
- IVFC 对应：AutoMoT 的 decision token / meta action 本身就是高层；RL 可以做高层选择，低层仍用控制器。
- 优点：信用分配跨度短、动作空间小、可解释；缺点：option 设计/终止条件、非平稳、调试复杂。
- 建议：如果做，先做 **离散高层 option + 固定低层控制器**，不要同时学两层。
- 详细 survey（Option-Critic/FeUdal/HIRO/HAC、IVFC 映射、最小实验）：`hierarchical_rl_survey.md`。

### 2.4 模仿 + RL 混合

| 方法 | 论文 | 思路 | IVFC 用法 |
|---|---|---|---|
| DAgger | https://arxiv.org/abs/1011.0686 | 学生执行、专家纠正、聚合数据 | 用 autopilot/AutoMoT 做专家，在线收集纠偏；需要专家查询接口 |
| BC + RL | BC 预训练 + PPO/SAC fine-tune | 先模仿再探索 | 已有 SFT/AutoMoT，可接 residual 或 Cal-QL |
| AWAC/IQL | 见 offline survey | 优势加权/隐式 Q 的离线到在线 | r16 预训练 + CARLA 微调 |
| GRPO | https://arxiv.org/abs/2402.03300 | 组相对策略优化，无 critic | 项目已有 LoRA 骨架，适合 AE 微调 |

- DAgger 的关键：专家在**学生访问到的状态**上给动作；如果专家只有离线日志，退化成 BC。
- BC+RL 的关键：RL 不能把 BC 策略毁掉；用 KL/行为克隆正则/残差/小学习率。
- 对 IVFC：SFT 已经是强基线，RL 的增量应来自“闭环纠错/安全/长尾”，而不是重复专家分布。

## 3. IVFC 接入差异（重点）

### 3.1 官方环境不是 Gym

- 官方 fixed-rig 通过 Docker + gRPC 的 `Reset/Step/Close` 契约运行；`sdk/server.py` 是 **participant 侧** server，`controller.py`/`sdk/host.py` 是 case runner。
- 目前没有现成的 `gym.Env` 直接包住官方 env；需要在 `rl_research` 里写 adapter，且不能改官方 SDK/协议。
- 两条路线：
  1. **研究用 CARLA + ScenarioRunner 自建 Gym**：灵活、可控，但和官方评测有差异；适合算法/奖励原型。
  2. **官方 env 容器 + gRPC 客户端**：一致性最好，但要搞清容器编排/端口/超时/重置语义；工程量大，需读 `controller.py` 的启动逻辑。
- 第一版建议：先用 **mock Gym env**（状态/动作/奖励接口）验证算法；再决定闭环走哪条。

### 3.2 观测/动作映射

| 官方字段 | RL 用法 | 注意 |
|---|---|---|
| `history_rgb` 4×3×256×512 | 可选 CNN 输入；第一版降采样/跳过 | 4 帧历史增加维度；AutoMoT 已用 |
| `bev_feature` 1×256×256 | 降采样到 64×64/128×128；或 CNN | 1ch occupancy 信息密度高，优先于 RGB |
| `target_point` / velocity | 低维向量，必用 | 归一化 |
| `traj` 6×2 | 作为 base action/特征 | ego 系，0.5s 间隔 |
| `route` 20×2 | 路线特征/未来目标 | 不要直接 40 维动作 |
| 输出 control | 3 维 `throttle/brake/steer` | 互斥/速率限制/安全层 |

### 3.3 奖励/终止

- 事件：collision、red_light、arrival（已有 `ivfc_rewards.py` 语义）；可加 off_road、route_deviation、lane_invasion、comfort。
- shaping：progress、speed track、steer smoothness、jerk；总 shaping 加 cap（如 ±0.25），稀疏事件主导。
- 终止：碰撞/冲出道路/路线偏离过大/到达/超时；超时用 truncation（bootstrap），不是 termination。
- 评估：DS/SR/碰撞/舒适度/平均速度；固定场景/种子；不能只看训练 reward。

### 3.4 计算/部署

- 单卡 3090 24GB：CARLA 渲染 + AutoMoT 推理 + RL 训练可能 OOM；项目 README 已提示。
- 降低竞争：
  - AutoMoT 用 remote inference（`IVFC_BACKEND=remote`）或单独进程；
  - RL 更新放 CPU（小 MLP）；
  - 降低 CARLA 渲染分辨率/帧率/传感器数量；
  - 与主训练串行、off-hours；先做短 episode。
- 延迟：AutoMoT 10Hz（每 2 步）+ 控制器；RL 决策也应 10Hz，动作保持 2 步，避免高频抖动。

### 3.5 安全/合规

- SafetyMonitor 是最后一道闸：RL 动作先限幅/互斥，再经安全层；记录 `intervention_rate`。
- 训练时如果安全层永远兜底，RL 可能学不到危险；可以：
  - 训练时保留安全层（保证安全），但奖励里加“被干预”惩罚；
  - 评估时分别跑 shield on/off，报告差异；
  - 不要用 shield off 的结果作为比赛提交。

## 4. 新论文补充（2022–2025）：MILE / CaRL

### MILE：Model-Based Imitation Learning for Urban Driving（NeurIPS 2022）

- 论文：Anthony Hu et al. *Model-Based Imitation Learning for Urban Driving*. NeurIPS 2022.  
  https://arxiv.org/abs/2210.07729  
  代码：https://github.com/wayveai/mile
- 核心：
  - 从离线专家视频同时学 world model + driving policy；
  - 3D 几何 inductive bias，RGB → BEV latent → 未来 latent/动作；
  - 可在“想象”中预测未来并规划；camera-only；
  - CARLA 0.9.11，新城镇/新天气 driving score +31%（相对 prior SOTA）。
- 对 IVFC：
  - 不是 RL，是 model-based imitation；需要大量专家视频 + BEV 语义标签；
  - CARLA 版本老（0.9.11），不能直接套 0.9.16；
  - 思路可参考（world model + policy），但训练/数据成本高，不是第一版。

### CaRL：Learning Scalable Planning Policies with Simple Rewards（CoRL 2025）

- 论文：Bernhard Jaeger et al. *CaRL: Learning Scalable Planning Policies with Simple Rewards*. CoRL 2025.  
  https://arxiv.org/abs/2504.17838  
  代码：https://github.com/autonomousvision/CaRL
- 核心：
  - privileged planning RL（CARLA Leaderboard 2.0 / nuPlan）；
  - 用**单一 route completion reward** + 终止/乘性惩罚，替代复杂 shaped reward；
  - PPO 在 mini-batch 1024 以上才能 scale；300M CARLA samples、8-GPU；
  - CARLA longest6 v2 64 DS；nuPlan Val14 91.3/90.6；
  - 强调复杂 reward 在 large batch 下会卡在局部最优（不驱动/只拿位置奖励）。
- 对 IVFC：
  - 规模/硬件不匹配（8-GPU、Leaderboard 2.0、300M samples）；IVFC 固定 rig/0.9.16/单卡串行；
  - 但 reward 设计有参考价值：简单主目标 + 终止/乘性惩罚，避免多 reward 权衡；
  - **mock 对照（`reward_design_ppo_mock/` + `reward_design_soft_ppo_mock/` + `reward_design_additive_ppo_mock/` + `reward_design_speed_ppo_mock/`）**：simple progress reward 与 shaped 都 60/60 arrival、0 off-road，但 simple 速度 6.65 vs 5.87 m/s、\|lat\| 0.129 vs 0.044、\|steer\| 0.028 vs 0.014；**乘性 soft 阈值收紧没用**（mult_lat 0.165、mult_all 0.351）；**additive comfort cost 有效**：`add_lat` \|lat\| 0.065、`add_comfort` 0.054/steer 0.018。再加速度 cost `-0.2|speed-6|` 后，速度 6.66→5.88、\|lat\| 0.054、\|steer\| 0.014，接近 shaped。IVFC 应使用 additive comfort/speed cost 或 Lagrangian，而不是乘性 soft 约束。
  - 我们的 mock 已经用 progress + 终止，方向一致；但不能把 CaRL 的“简单 reward”直接当 IVFC 最终 reward。

### 相关

- **Think2Drive**：Qifeng Li, Xiaosong Jia, Shaobo Wang, Junchi Yan. *Think2Drive: Efficient Reinforcement Learning by Thinking in Latent World Model for Autonomous Driving (in CARLA-v2)*. ECCV 2024.  
  https://arxiv.org/abs/2402.16720  
  要点：DreamerV3 式 latent world model + planner；CARLA v2（39 个场景），单 A6000 训练 3 天；v1 90.2 DS / 99.7% RC，v2 56.8 DS / 98.6% RC；privileged BEV，需要 CornerCaseRepo；许可证 CC BY-NC-ND 4.0（非商用）。
  - 对 IVFC：model-based RL 在 CARLA 可行，但仍需大规模场景/privileged 状态/单 GPU 3 天；与 0.9.16 固定 rig 不兼容，作为二期研究参考。
- **PlanT**：Katrin Renz et al. *PlanT: Explainable Planning Transformers via Object-Level Representations*. CoRL 2022.  
  https://arxiv.org/abs/2210.14222  
  要点：object-level transformer planner，模仿学习，Longest6 匹配专家、推理比像素基线快 5.3×；PlanT 2.0（arXiv:2511.07292，2025）扩展到 Leaderboard 2.0/Longest6 v2。
  - 对 IVFC：不是 RL，但说明“紧凑 object-level 输入 + transformer”可以做强规划 baseline；IVFC 的 10 维观测远小于 PlanT，不需要上 transformer。
- Think2Drive/PlanT 都依赖 CARLA Leaderboard 数据/评测栈；IVFC 固定 rig 0.9.16 不能直接复用，只读参考。

## 5. 推荐路线（与 SUMMARY 一致）

1. **P0**：mock env + SB3 SAC residual（低维观测）→ 小规模 CARLA 闭环（S1/S7）→ 对比 baseline。
2. **P1**：d3rlpy IQL/TD3+BC 离线 Q（r16 近似转移）→ 候选重排/安全 veto。
3. **P2**：Cal-QL offline-to-online 或 GRPO LoRA（已有骨架），前提是 P0/P1 的奖励/事件/仿真管线可靠。
4. **P3**：model-based（TD-MPC2 高层规划 / DreamerV3 世界模型）只做研究对照。

## 6. 待核实清单

- [ ] CARLA 0.9.16 与 Leaderboard/ScenarioRunner 的具体版本组合。
- [ ] Roach 的 CARLA 版本、Gym wrapper 依赖、许可证。
- [ ] 官方 env 容器的启动方式、gRPC 端口、Reset/Step 超时语义。
- [ ] AutoMoT + CARLA 在 3090 上的显存/时延实测（需空闲窗口）。
- [ ] CARLA 资产/地图的再分发条款。
