# Graph-Based MARL Roundabout Driving Behavior：图表示 + 参数共享 PPO 的多智能体环岛交互驾驶行为建模（CARIAD SE/KIT；ITSC 2023 修订版；arXiv nonexclusive；paper-only；traffic-agent behavior watchlist）

更新：2026-12-16  
来源：arXiv **2612.25046v1**（2026-12-15；cs.RO；PDF **9 页**；HTML **1 表（Table I）/3 图**；paper **arXiv nonexclusive-distrib 1.0**；abs comments：IEEE ITSC 2023 原论文的修订作者版，Figure 2 与 attention 数学描述已修订，Related DOI **10.1109/ITSC57777.2023.10422230**；无 journal reference）；作者 Fabian Konstantinidis、Moritz Sackmann、Ulrich Hofmann（Pre-Development of Automated Driving, CARIAD SE, 38440 Wolfsburg, Germany）、Christoph Stiller（Institute of Measurement and Control Systems, Karlsruhe Institute of Technology (KIT), 76131 Karlsruhe, Germany；STADT:up 19A22006E BMWK 资助）；**paper-only**：abs/HTML/PDF 无代码/数据/项目 URL；GitHub 精确标题检索 **0 匹配**（2026-12-16）；无公开代码/权重/训练配置；snapshot 仅 4 元数据文件；无 INTERACTION 数据/GPU/CARLA 本地运行（**未实测**）。  
结论先行：该文用**图表示局部环境 + 多智能体强化学习（MARL）**建模高度交互交通场景（环岛）中交通参与者的驾驶行为（非 planner/CARLA 环境）：形式化为 **POMG**，假设同质 agent 共享同一策略（parameter sharing），用 on-policy **PPO** 聚合所有车辆经验训练以缓解非平稳性；每个 agent 观测当前车 30m 半径内局部环境并平移到 agent-centric 坐标系（agent 在原点朝 +x）；静态环境用**折线级节点（polyline-level nodes）**表示，采用 **VectorNet polyline encoder**，策略网络含 map encoder、agent encoder、interaction module、输出动作分布的 decoder，value estimator 共享 map encoder/架构（MLP 单隐层 64 单元 + LayerNorm + ReLU；map encoder 3 个 subgraph 层；action decoder 初始化为接近 (0,0)）。动作：转向角 `[-π/6,π/6]`、加速度 `[-7,3] m/s²`（不能倒车）；奖励 `r = r_vel + r_offtrack + r_crash + r_a_lon + r_a_lat`，其中 `r_vel=1−|v−v_target|/v_target` 截断 [0,1]（`v_target=9 m/s`）、off-track `−10`、碰撞 `−5−1.5v`、纵横加速度惩罚 `−(a/a_max)²` 截断 [−1,0]（`a_max=5 m/s²`）。数据：**INTERACTION dataset 的 DR_DEU_Roundabout_OF**（无人机拍摄静态地图 + 12 段录像共 55min、1083 辆车；10 段训练/1 验证/1 测试；**忽略行人/骑行者轨迹**；过滤终止状态前最后 1 秒）。训练：BC 基线 300 epochs/minibatch 1024/lr 5e-5；MARL PPO **10,000 epochs × 每 epoch 同时模拟 50 个交通场景**，Adam lr 2e-4，并分别用独立 covariance 优化器 lr 5e-5 与 1e-5 训练两个模型；真实场景初始化仿真，对每辆车迭代执行共享策略，离轨/碰撞车辆移除后继续，训练 100 步/评测 200 步，`Δt=0.2s`。定量评测：从测试集随机采样 **200 个测试场景（577 个 agent）**，每格为 3 个随机种子模型均值，指标 collision%/off-track%/timeout%。结果（论文，未实测）：**Table I**：**BC 碰撞 2.022% / 离轨 87.291% / 超时 0.289%**；**MARL_5e-5 0.982% / 0.347% / 0.0%**；**MARL_1e-5 0.347% / 0.231% / 0.0%**（MARL_1e-5 碰撞/离轨最优，两个 RL 模型超时均 0%）。定性：BC 虽学会让行/跟随环岛，但协变量漂移使车辆逐渐贴近道路两侧，尤其驶出时纠偏易过冲驶出路面/冲入对向车道（解释 87.291% 离轨 vs 2.022% 碰撞）；MARL 能预判动作后果并穿过密集环岛，但行为更冒进（激进汇入环岛、尾随前车），两个 RL 模型行为类似。局限：同质 agent 共享策略假设；仅单一 INTERACTION 环岛场景（55min/1083 辆）；**排除行人/骑行者（无 VRU 建模）**；手工线性奖励、无逆强化学习/真实行为分布匹配；MARL 出现激进汇入/尾随等不安全/不礼貌行为；指标仅 collision/off-track/timeout，无舒适性/人类相似度；策略/交互架构细节有限；3 seeds/200 场景；无代码/数据/权重发布；非 planner/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；无本地运行。**S7/S5 交互交通参与者行为建模 watchlist**（VectorNet 折线地图图编码 + 共享策略 PPO 从 30m 局部观测学习环岛让行/博弈，较 BC 大幅降低离轨 87.291%→0.231–0.347%、碰撞 2.022%→0.347–0.982%、超时 .289%→0%；可借鉴 S5/S7 背景/事件车辆反应式行为建模与图编码器；但无代码/权重、仅单环岛、排除 VRU、行为冒进，非 S7 fixed-rig 可部署/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Modeling Interaction-Aware Driving Behavior using Graph-Based Representations and Multi-Agent Reinforcement Learning** |
| arXiv/状态 | **2612.25046v1**（2026-12-15；cs.RO；PDF 9 页；HTML 1 表/3 图；paper arXiv nonexclusive-distrib 1.0；ITSC 2023 修订作者版；Related DOI 10.1109/ITSC57777.2023.10422230） |
| 作者/单位 | Fabian Konstantinidis、Moritz Sackmann、Ulrich Hofmann（CARIAD SE）；Christoph Stiller（KIT Institute of Measurement and Control Systems） |
| 代码/数据 | **paper-only**：无代码/数据/项目 URL；GitHub 精确标题检索 **0**（2026-12-16）；snapshot 4 元数据文件；外部 INTERACTION dataset DR_DEU_Roundabout_OF 与 VectorNet/PPO/BC 参考文献条款独立；无代码/权重/数据 |
| 运行/数据 | INTERACTION DR_DEU_Roundabout_OF 静态地图+12 段 55min/1083 辆车（10 训练/1 验证/1 测试）；行人/骑行者忽略；BC vs PPO MARL；200 测试场景/577 agents/3 seeds；无本地数据/GPU/CARLA |

---

## 2. 方法/结果（论文，未实测）

- **方法/协议**：见上（POMG 共享策略 PPO、VectorNet 折线图编码、30m agent-centric 局部观测、动作空间/奖励、BC 基线、INTERACTION 数据和 200 场景/577 agent 评测）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table I 定量 | **BC 2.022%/87.291%/0.289%**；**MARL_5e-5 0.982%/0.347%/0.0%**；**MARL_1e-5 0.347%/0.231%/0.0%**（Collision/Off-Track/Timeout） | 200 test 场景/577 agents/3 seeds 均值；RL 超时均 0% |
| 定性/失败模式 | BC 学会让行/跟随但协变量漂移向路侧，驶出过冲离轨/入对向；MARL 能预判后果穿过密集环岛但激进汇入/尾随前车 | 完成率提升但行为冒进 |
| 数据/训练 | INTERACTION DR_DEU_Roundabout_OF 55min/1083 车（10/1/1 段），忽略行人/骑行者；actions steer[-π/6,π/6]/accel[-7,3] m/s²；v_target9m/s/a_max5m/s²；BC300 epoch/lr5e-5 vs MARL10,000 epoch×50 场景/lr2e-4 + covariance5e-5/1e-5 | 100 训练/200 评测步 dt0.2s |
| 局限 | 同质共享策略；单一环岛场景；**行人/骑行者排除**；手工奖励无 IRL；MARL 冒进/尾随；仅 collision/off-track/timeout 指标；3 seeds/200 场景；无代码/权重/数据；非 planner/CARLA0.9.16/B2D/S7/S5 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：arXiv abs/HTML/PDF 无代码/数据/项目 URL；GitHub 精确标题检索 **0 匹配**（2026-12-16）；snapshot 仅 4 元数据文件；`test_graph_marl_roundabout_contract.py` 通过；paper **arXiv nonexclusive-distrib 1.0**；外部 INTERACTION dataset DR_DEU_Roundabout_OF、VectorNet/PPO/BC 参考文献条款独立；无代码/权重/数据/本地运行。
2. **代码级边界**：无代码可 AST/执行/复现；Table I/定性结果/训练细节仅论文报告；无训练配置/权重/数据。
3. **边界**：单一 INTERACTION 无人机环岛场景的交通行为 MARL 模型，**不包含行人/骑行者**；同质共享策略假设；非 planner/控制/6×2/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone；MARL 行为冒进/尾随；无 S7/S5 部署。

---

## 4. 对 S7/S5 的判断

**S7/S5：交互交通参与者行为建模 watchlist，不是部署候选/教师。**
- 可借鉴：① 用折线级 VectorNet 图编码静态道路结构（可含斑马线/路面标线等辅助信息）+ 共享策略 PPO 学习多车环岛让行/汇入博弈，避免手工特征；② 与 BC 对照显示出“协变量漂移导致离轨 87.291%”是纯模仿行为模型在闭环多车仿真中的重大风险；③ 200 场景/577 agents/3 seeds 的 collision/off-track/timeout 分项评测；④ 明确 caveat：同质共享策略、仅单环岛、**排除行人/骑行者**、MARL 激进汇入/尾随，无舒适/人类相似度指标；⑤ 对 S5/S7 背景/事件车辆反应式行为建模有参考价值，但离环岛/施工区/S7 真实传感器与 VRU 还有距离。
- 不可直接用于 S7/S5：无代码/权重/数据；仅单环岛 drone 记录，无 VRU/施工区/LEAD 语义；非 CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone；非 S7 planner/S5 教师；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_graph_marl_roundabout_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/PDF/元数据，无代码/INTERACTION/GPU/CARLA）：

```text
OK: Graph-Based MARL Roundabout Driving Behavior paper-only metadata/license contract check (CPU only).
  arXiv 2612.25046v1 (2026-12-15, cs.RO; PDF 9 pages/1 table/3 figures; arXiv nonexclusive-distrib 1.0; revised ITSC 2023 author version DOI 10.1109/ITSC57777.2023.10422230; CARIAD SE/KIT)
  paper-only: no code/data/project URL; GitHub exact-title search 0 on 2026-12-16; snapshot 4 metadata files; no INTERACTION/code/weights/GPU/CARLA
  method: POMG homogeneous shared policy PPO parameter sharing; local 30m agent-centric obs; VectorNet polyline static map encoder + agent encoder + interaction module + action decoder; steering[-pi/6,pi/6]/accel[-7,3] m/s2; reward v_target9m/s/offtrack-10/crash(-5-1.5v)/accel penalties a_max5m/s2; INTERACTION DR_DEU_Roundabout_OF map+12 recordings55min/1083 vehicles 10train/1val/1test; BC300epochs lr5e-5 vs MARL10,000epochs×50situations lr2e-4 + covariance lr5e-5/1e-5
  results (paper): Table I 200 test situations/577 agents/3 seeds collision%/off-track%/timeout%: BC 2.022/87.291/0.289; MARL_5e-5 0.982/0.347/0.0; MARL_1e-5 0.347/0.231/0.0; BC covariate shift drifts to road sides/overshoots off-track; MARL anticipates consequences but aggressive merges/tailgating
  caveats homogeneous shared policy; one roundabout scene; pedestrians/bicycles omitted (no VRU); hand-designed reward/no IRL; MARL aggressive merges/tailgating; only collision/off-track/timeout metrics; 3 seeds/200 situations; no code/data/weights; not planner/CARLA0.9.16 closed-loop/B2D/fixed-rig6V/S5/LEAD; interactive traffic-agent behavior modeling watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/graph_marl_roundabout/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.25046v1、cs.RO、PDF 9 页/HTML 1 表/3 图、arXiv nonexclusive-distrib 1.0、ITSC 2023 修订版 DOI、CARIAD SE/KIT；
- 无代码/数据/项目 URL，GitHub 精确标题检索 0，snapshot 4 元数据文件，无代码/权重/数据；
- 方法/Table I/定性结果/局限与无 CARLA0.9.16/B2D/fixed-rig6V/S5 边界。

### 没证明

- 代码/训练配置/权重/INTERACTION 数据复现、BC/PPO 训练、200 场景 Table I 复现、行人/骑行者/VRU 行为、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.25046>
- `repos/ad_models/graph_marl_roundabout/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_graph_marl_roundabout_contract.py`
