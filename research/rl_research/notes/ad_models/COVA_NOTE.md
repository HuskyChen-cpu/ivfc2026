# CoVa（arXiv 2612.28405v1；University of Freiburg/Bosch Center for Artificial Intelligence；PufferDrive+WOMD/BehaviorBench self-play 对抗 RL；masked-critic ΔV dense pressure + collision penalty + RND novelty + adaptive pressure budget；comfort-constrained IDM at-fault collision 34.5%→9.5%、goal 51.1%→67.5%、score 43.9→58.3；all-traffic avg 50.8→55.1；interPlan constrained 37.1/70.2→47.8/87.9；paper arXiv nonexclusive-distrib 1.0；无项目页/代码/权重 URL、无外部 repo 链接，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 self-play 过拟合诊断/对抗训练 watchlist）

更新：2026-12-18  
来源：arXiv **2612.28405v1**（提交 2026-12-17；cs.LG；comments **Preprint, under review**；无 journal ref；HTML **3 表/5 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；HTML 注明 submitted to IEEE for possible publication）；6 作者 Daniel Jost、Luca Paparusso、Jörg Wagner、Anna Rothenhäusler、Raghu Rajan、Joschka Bödecker；HTML 脚注：1 = Department of Computer Science, University of Freiburg, Germany（Daniel Jost，`jostd@informatik.uni-freiburg.de`），2 = Bosch Center for Artificial Intelligence, Renningen, Germany（Luca Paparusso/Jörg Wagner，`{luca.paparusso, joerg.wagner3}@de.bosch.com`）；Anna Rothenhäusler/Raghu Rajan/Joschka Bödecker 无独立 HTML 脚注；无项目页/代码/权重 URL、无外部 repo 链接、无代码发布声明；2026-12-18 GitHub 精确标题/CoVa 搜索 **0**（无关同名仓库排除）；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：self-play 驾驶策略会过拟合自身交通参与者约定（behavioral overfitting），在舒适性约束动力学下更严重（不可行的瞬时避让被禁止，伙伴偏离约定后无法靠急刹/猛打方向补救）。给对手奖励“主角失败/碰撞”的对抗训练会鼓励 trivial crash，使主角过度保守。**CoVa** 提出**反事实价值引导对抗训练**：主角 πP 与对手 πA 用 PPO 共同训练（各自 critic；πA 带 target encoder 编码其指定主角；按日志轨迹近邻组成不相交 pair）；对每个 pair，仅从主角观测中 mask 对手 i（保持动作/轨迹固定），以主角 critic 预测差 `ΔV_{t,j}^{(-i)}=V_{πP}(o^{(-i)})-V_{πP}(o)` 作为密集、pair-specific 压力；πA 奖励 `r_drive+βΔV+λ·RND`（无碰撞奖励、保留自身碰撞惩罚；bonus 仅双方存活时支付）；β 用 10% 无对手 probe 场景的碰撞率 EMA 在线自适应预算；RND 只缓解 critic 未识别稀有状态的探索。PufferDrive GPU-batched 仿真 + WOMD，BehaviorBench Interactive1k/Random1k（各 1,000 scenes）与 interPlan 80 个 nuPlan 地图 reactive 场景；80,000 训练场景、2×10^9 PPO agent steps/variant、3 seeds（πA steps 计入预算，πP 得到略多于 self-play 一半的 transitions）。结果（论文 HTML v1，**未实测**）：舒适约束下 Interactive1k **IDM 交通 at-fault collision 34.5%→9.5%、goal 51.1%→67.5%、score 43.9→58.3**；全交通平均 **score 50.8→55.1、goal 59.0→64.1%、C/AF 31.0/21.1→19.7/9.9、comfort 100.0 不变**；对本次 self-play PPO 交通 score 略降 76.9→75.0（trade-off）；classic 无约束平均 score 45.8→47.3、goal 76.3→80.3%、C/AF 17.0/10.4→14.1/7.9；interPlan 舒适约束 score/no-AF 37.1/70.2→47.8/87.9（classic PPO 34.1/76.5→PPO+CoVa 42.1/85.0；PDM+PPO 42.9/97.1→42.6/97.9）；消融（constrained avg Interactive1k/Random1k）：self-play 50.8/69.4、co-player 50.3/69.0、RARL 50.1/68.3、ΔV 无碰撞惩罚 51.7/69.6、ΔV+碰撞惩罚 54.4/70.9、+RND 55.1/71.5（碰撞惩罚关键，RND 小增益）。局限：ΔV 是 protagonist critic 归因代理非因果；mask 观测可能 OOD；critic blind spots；对 self-play 约定交通略降；未评估对手真实感（不部署）；无代码/权重/License；HTML 无 GPU 型号/训练时长；仅 PufferDrive+WOMD/BehaviorBench/interPlan 仿真（bicycle model，非 CARLA、无相机/LiDAR/radar/实车）；**未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Counterfactual Value-Guided Adversarial Training in Self-Play for Robust Autonomous Driving** |
| arXiv/状态 | **2612.28405v1**（2026-12-17；cs.LG；comments **Preprint, under review**；无 journal ref；HTML **3 表/5 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**；IEEE submission notice） |
| 作者/单位 | Daniel Jost（University of Freiburg，`jostd@informatik.uni-freiburg.de`）、Luca Paparusso/Jörg Wagner（Bosch Center for AI，`{luca.paparusso, joerg.wagner3}@de.bosch.com`）、Anna Rothenhäusler、Raghu Rajan、Joschka Bödecker（HTML 无独立脚注） |
| 项目/代码/许可 | 无项目页/代码/权重 URL、无外部 repo 链接、无代码发布声明；2026-12-18 GitHub 精确标题/CoVa 搜索 0（无关同名仓库排除）；无 repo/commit/LICENSE；paper arXiv nonexclusive-distrib 1.0 + IEEE notice；外部 PufferDrive/WOMD/BehaviorBench/interPlan/nuPlan/PPO/SAGE/CAT/SEAL/CounterPlay/RARL/PDM 各自条款；snapshot 4 元数据文件 |
| 方法/评测 | PufferDrive+WOMD；80,000 训练场景；2×10^9 PPO steps；3 seeds；BehaviorBench Interactive1k/Random1k（各 1,000 scenes）+ interPlan 80 scenarios；reward +1 goal/-0.5 collision/off-road；β 自适应 pressure budget；ΔV masked-critic；RND novelty；无 GPU/时长披露；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Two-policy game**：πP/πA 各用 PPO 与独立 critic；πA 附加 target encoder 输入其指定 protagonist；按日志轨迹近邻选不相交 pair，丢弃无交互场景；配对主角与未配对 agents 由 πP 驾驶，部分伙伴替换为 πA；BehaviorBench reward：到达日志 goal（2m 内）+1，collision/off-road -0.5，事件后移除。
- **Counterfactual pressure**：对 pair (i=adversary, j=protagonist)，主角观测 `o_{t,j}^{(-i)}` 仅 mask 对手 i 的全部特征（动作/轨迹固定）；`ΔV_{t,j}^{(-i)}=V_{πP}(o_{t,j}^{(-i)})-V_{πP}(o_{t,j})`；正值表示 critic 认为去掉对手会更高回报；密集、每步、pair-specific；无需可微仿真器/特权专家/离线轨迹库；按 reward component 线性分解抵消无关分量。**注意**：仅 mask 观测不改仿真，可能 OOD；为归因代理而非因果效应。
- **RND/奖励/预算**：随机初始化 target network f 与 predictor f_hat_psi 拟合 πP 控制 agents 的观测；error 按 running std σ_e 归一化为 novelty；πA 奖励 `r_drive+βΔV+λ·RND`（无 collision bonus；保留自身碰撞惩罚；两项 bonus 非负且仅双方存活支付）；λ 固定；β 在线自适应：10% probe 场景（无对手）测得 πP natural collision rate，对手-主角 EMA collision rate 高于 probe 则减 β、否则增 β；同 schedule 用于 RARL。
- **训练/评测**：PufferDrive GPU-batched + WOMD；80,000 training scenes；2×10^9 agent steps/variant（πA steps 计入预算，πP transitions 仅略多于 self-play 一半）；3 seeds；comfort-constrained bicycle bounds 纵向 [-5.1,3.1] m/s²、横向 5.6 m/s²（interPlan 用 nuPlan 更紧 bounds [-3.7,2.2]、[4.0]；classic unconstrained 另测）；held-out Interactive1k/Random1k（1,000 scenes each）；partners Self/IDM/pretrained PPO/Expert log replay/style-conditioned PPO（Cautious/Normal/Aggressive）；interPlan 80 reactive scenarios on nuPlan maps（3 seeds，policies trained WOMD only）；metrics G/O/C/AF（nuPlan rules）、comfort/lane alignment/lane center subscores ×100、interPlan score/no-AF/12 sub-scores；显著差需超过两行 seed s.d.。
- **Table I Interactive1k constrained**：Comfort PPO avg score 50.8±0.5/G 59.0%/C-AF 31.0/21.1/S_cmf 100.0 → CoVa 55.1±0.5/64.1%/19.7/9.9/100.0；head-to-head PPO score 76.9→75.0（G 88.7→86.7，C/AF 4.2/1.9→3.9/1.6）、IDM 43.9→58.3（G 51.1→67.5，C/AF 39.1/34.5→12.0/9.5）、Expert 58.6→62.4（G 67.7→72.0，C/AF 22.7/16.0→14.0/6.4）、style 32.4/40.9/52.1→34.8/46.4/53.6。classic：PPO avg 45.8±0.6/G 76.3/17.0/10.4/S_cmf 16.0 → CoVa 47.3±0.8/80.3/14.1/7.9/16.3；PPO traffic score 61.0→60.3。参考：PDM+PPO classic avg 57.3±0.9/76.9/11.7/5.0；PDM+PPO+CoVa 57.7±0.3/78.0/10.8/4.7；SAGE 52.9±0.3、CAT 54.0±0.7、SEAL 53.9±0.3（低于 CoVa 55.1±0.5；IDM at-fault 更低 5.3/6.9/6.8 vs 9.5 但 goal reaching 更低）。
- **Table II interPlan**：constrained Comfort PPO score/no-AF 37.1±4.4/70.2±2.0 → CoVa 47.8±2.3/87.9±2.9（TTC 57.5→81.2、drivable 65.4→79.6、lane-change 82.3→90.0、construction zone 80.0→86.7；direction 54.8→49.0、stopped vehicle 78.9→72.2 下降）；classic PPO 34.1±1.4/76.5±3.2 → PPO+CoVa 42.1±0.9/85.0±2.3；PDM+PPO 42.9±0.4/97.1±0.7 → PDM+PPO+CoVa 42.6±0.7/97.9±1.4。
- **Table III ablation**（constrained 2×10^9，n=3，Interactive1k/Random1k avg score）：self-play 50.8±0.5/69.4±0.1；co-player 50.3±0.8/69.0±0.3；RARL 50.1±1.0/68.3±0.6；CoVa ΔV 无碰撞惩罚 51.7±1.0/69.6±0.2；ΔV+碰撞惩罚 54.4±0.4/70.9±0.2；+RND 55.1±0.5/71.5±0.7。
- **局限**：ΔV 依赖 protagonist critic 归因（critic blind spots；未识别危险不可见，RND 仅小部分缓解）；mask 观测改变输入分布、非因果；对共享 self-play 约定的 PPO 交通略降；对手真实感未评估；仅 PufferDrive+WOMD/BehaviorBench/interPlan 仿真（bicycle model；无 CARLA/相机/LiDAR/radar/实车）；无代码/权重/License；HTML 无 GPU 型号/数量/训练时长；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 CoVa repo/code/weights/policy checkpoint/项目页；论文无代码发布声明；abs/HTML 无外部 repo 链接；2026-12-18 GitHub 精确标题/CoVa 搜索 0（`CoVa autonomous driving` 命中无关 `CoVAPSy-rl-autonomous-driving`/`COVACIEL`）；snapshot 4 metadata files only。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0** + IEEE submission notice；无 CoVa repo/权重 LICENSE；外部 PufferDrive/WOMD/BehaviorBench/interPlan/nuPlan、PPO、SAGE/CAT/SEAL/CounterPlay/RARL/PDM 与基线实现各自条款，未下载。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（3 表/5 图）+ GitHub 搜索/代码发布声明审计；snapshot 4 metadata files only；无代码可执行；无 CoVa/PufferDrive/WOMD/BehaviorBench/interPlan/GPU/CUDA/CARLA 运行；无 caches；`test_cova_contract.py` 通过。
4. **边界**：WOMD/PufferDrive 仿真训练方法（非 CARLA/非相机/激光雷达策略），不是 S7 fixed-rig 6V+5 radar/LiDAR、非 CARLA0.9.15/0.9.16/B2D0.0.4、非 S5 work-zone/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：self-play behavioral overfitting 诊断、counterfactual 对抗训练/课程鲁棒性、comfort-constrained 安全评测 watchlist；不是部署策略/教师。**
- 可借鉴：用 masked-critic ΔV 做密集 pair-specific 压力而非稀疏失败奖励；碰撞惩罚约束可恢复难度；自适应 β 预算跟踪 nominal collision rate；probe scenes/多 partner（IDM/Expert/style）评测揭示 self-play 过拟合；BehaviorBench/interPlan 评测口径（G/C/AF + comfort/lane subscores）。
- 不可直接用于 S7/S5：无公开代码/权重/License；PufferDrive+WOMD/BehaviorBench/interPlan 仿真（bicycle model，无 CARLA/相机/LiDAR/radar/实车）；未测 CARLA0.9.15/0.9.16/B2D0.0.4/fixed-rig 6V/S5/LEAD；无 GPU/时长披露；ΔV 归因代理/OOD/blind spots；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_cova_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- snapshot 仅 4 个元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、`__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、未实测、S7/S5 路线文字断言通过。
