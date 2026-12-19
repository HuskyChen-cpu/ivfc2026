# Parameter Sharing RL Roundabout / Parameter Sharing Reinforcement Learning for Modeling Multi-Agent Driving Behavior in Roundabout Scenarios（arXiv 2612.25028v1；AUDI AG/FAU/TUM；ITSC 2021 作者接受稿；POMG 同质共享策略 SAC + 13 维 Frenet 局部观测 + kinematic bicycle 自建环岛仿真；17 路线/15–23 车；reward weights 由 projected apprenticeship learning 得到；训练/未见环岛 success >97%；1 表/5 图，paper arXiv nonexclusive-distrib 1.0；无公开代码/权重/数据，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 背景交通行为/驾驶员模型 watchlist，非策略/教师；未实测）

更新：2026-12-19  
来源：arXiv **2612.25028v1**（提交 2026-12-15；cs.RO；abs comments：IEEE ITSC 2021 作者接受稿；无 journal ref/DOI；HTML **1 表/5 图**（Table I；Figs. 1–5）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；6 作者 Fabian Konstantinidis、Moritz Sackmann、Oliver De Candido、Ulrich Hofmann、Jörn Thielecke、Wolfgang Utschick（AUDI AG Pre-Development of Automated Driving、FAU Erlangen-Nürnberg Institute of Information Technology、Technical University of Munich ECE；HTML 打印邮箱；BMWi 项目 @CITY 资助）；无项目页/代码/权重/数据 URL；2026-12-19 GitHub 精确标题/短语搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无权重/数据下载。

结论先行：论文把环岛多车交互建模为 **POMG**，所有同质车辆**共享同一策略（parameter sharing）**，用 off-policy **SAC** 在自建 **kinematic bicycle + Frenet** 仿真中训练；每车仅用 **13 维局部观测**（自身速度/左右边界/不同前视距离航向/曲率/TTC/前车距离/让行线距离/冲突车速度与冲突区距离），动作是 **steering ∈ [−45°,45°]、acceleration ∈ [−9,9] m/s²**；线性奖励由 **projected apprenticeship learning** 从真实轨迹恢复权重；在训练环岛与**未见环岛**以 15/17/19/21/23 车密度各 1000 场景评测，摘要报告两种设置 **success >97%**，并检验对其它车辆加速度高斯噪声与道路几何的泛化。边界：自建简化仿真、无传感器/感知、无 CARLA/SUMO 实验、无代码/权重/数据；是 Round 236（arXiv 2612.25046，ITSC 2023 graph PPO/INTERACTION，同组前 3 作者）的 **ITSC 2021 前作/不同论文**。**S7/S5 背景交通行为/驾驶员模型 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Parameter Sharing Reinforcement Learning for Modeling Multi-Agent Driving Behavior in Roundabout Scenarios** |
| arXiv/状态 | **2612.25028v1**（提交 2026-12-15；cs.RO；ITSC 2021 作者接受稿；无 journal ref/DOI；HTML **1 表/5 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Fabian Konstantinidis、Moritz Sackmann、Oliver De Candido、Ulrich Hofmann、Jörn Thielecke、Wolfgang Utschick — AUDI AG / FAU Erlangen-Nürnberg / TU Munich；BMWi @CITY 项目资助；HTML 打印邮箱 |
| 项目/代码/许可 | 无项目/代码/权重/数据 URL；外链仅 Spinning Up 与 arXiv feedback；GitHub 搜索 0；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0；无 repo/LICENSE |
| 方法/评测 | POMG 同质共享策略 SAC；13 维 Frenet 局部观测；自建 kinematic bicycle 仿真；17 路线；projected apprenticeship 权重；训练/未见环岛 × 5 密度 × 1000 场景；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Simulation**：环境模型 + 观测模型 + driver model + kinematic bicycle model；4 个入口/4 个出口的 4 臂环岛，含 1 条 bypass，共 **4×4+1=17 条路线**；每路线独立 Frenet 坐标系（沿中心线 u、横向 w）。
- **Observation（13 维，Table I）**：ego velocity `v_ego`、左右边界距离 `d_l/d_r`、相对车道航向 `φ0/φ5/φ10/φ20`（0/5/10/20 m）、当前道路曲率 `κ`、前车逆 TTC、前车距离、至下一让行线距离、冲突车速度、冲突车至冲突区距离。
- **Action**：转向角 `[-45°,45°]`；加速度 `[-9,9] m/s²`（HTML 公式排版显示为 m/s；不可倒车）。
- **Reward**：`r = ωᵀΦ`，5 个归一化特征 `[v, a_lon², a_lat², d_lat², dtpv²]`：速度 clip 到 12 m/s；纵/横向加速度² clip 到 9²；横向偏移² clip 到 10；前车距离特征 `clip((40-d)^2,0,40^2)/40^2`；碰撞/驶出道路终止并给 `-1`。权重由 projected apprenticeship learning 从真实轨迹恢复：`ω=[0.38, -0.71, -0.21, -0.16, -1.98e-2]`。
- **SAC/training**：两个 Q 网络 + 1 个策略网络，均 2 隐藏层 MLP + ELU（输出恒等）；tanh 约束高斯策略；Adam；`lr_Q=1e-3`、`lr_policy=1e-4`；`γ=0.99`、soft target `ρ=0.995`、熵系数 `α=0.2`（build on Spinning Up 变体）。**10⁶ steps × Δt=0.2 s**；中心 replay **10⁵**；minibatch **250**；场景在任一车到终点/碰撞/驶出道路/满 **25 steps** 时重置；每场景随机车数 `n_vehicles ∈ {15,17,19,21,23}`；初始至少 5 m 车间距、终点至少 60 m；初速均匀 `[5,12] m/s`。
- **Evaluation**：训练环岛与**未训练的第二环岛**；每个密度初始化 **1000** 个场景；所有车用同一策略副本；ego 放在让行线前 10 m；结果分 success / caused collision / left road / time-out（>**150 steps**；注意策略仅以 25-step episode 训练）；成功=安全进入并离开环岛无碰撞/不出界。对其它车加速度加不同标准差零均值高斯噪声（ego 不加）检验过拟合。
- **Results**：摘要报告训练与未见环岛均 **success >97%**；正文/图注：训练环岛无 off-road/time-out，碰撞随密度升高，加速度噪声无显著影响；未见环岛碰撞略增并出现少量 timeout；碰撞率仍高于真实世界；更高碰撞负奖励的第二模型导致所有车停住（负奖励不能过高）。Figs. 4–5 网格每格 1000 次仿真，正文未给逐格数值；**未实测**。
- **局限**：自建简化环岛仿真（无感知/传感器）；隐藏层宽度与训练硬件未报告；仅 2 个环岛几何；碰撞率高于真实；无代码/权重/数据；非 CARLA/AD 闭环；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 repo/项目页；abs/HTML 无自有代码/权重/数据 URL（仅 Spinning Up 外部参考链接）；GitHub 精确标题/短语搜索 total_count 0；snapshot 4 metadata files。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无 repo/LICENSE；外部 Spinning Up 仅文献链接未下载。
3. **CPU-only 审计（2026-12-19）**：abs/HTML 1 表/5 图；无代码可执行；无自建仿真/CARLA/SUMO/Spinning Up/PyTorch/GPU/CUDA 运行；无 caches；`test_param_sharing_roundabout_contract.py` 通过。
4. **边界**：仅环岛多智能体交通行为建模研究；CARLA/SUMO 仅作为相关工作中被引用；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。
5. **与 Round 236 Graph-Based MARL Roundabout（arXiv 2612.25046）区分**：同组前 3 作者、同主题但不同论文；Round 236 是 ITSC 2023 修订版，用 graph/VectorNet 折线图编码 + 共享策略 PPO + INTERACTION 数据；本篇是 ITSC 2021 作者版，用 parameter-sharing SAC + 13 维手工 Frenet 局部特征 + 自建 kinematic bicycle 仿真 + projected apprenticeship 权重，无 INTERACTION。

---

## 4. 对 S7/S5 的判断

**S7/S5：多智能体交通行为/背景车驾驶员模型 watchlist；不是策略/教师。**
- 可借鉴：同质车辆 parameter sharing 降低非平稳性；用低维局部特征（速度/航向/边界/TTC/让行线/冲突车）建模让行与汇入；projected apprenticeship learning 从真实轨迹定 reward 权重；报告密度/噪声/未见几何泛化；警示碰撞负奖励过高导致保守停死（与 S7/S5 安全层/教师行为设计相关）。
- 不可直接用于 S7/S5：仅为 4 臂环岛两几何的自建 kinematic bicycle 简化仿真；无感知/传感器、无 CARLA/SUMO 实验、无 code/weights/data；动作是 2D 转向/加速度非 S7 6V/5 radar 接口；无 CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_param_sharing_roundabout_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`；无 caches。
- 关键事实、ITSC 2021 作者版/无代码审计、arXiv nonexclusive 许可、未实测、S7/S5 路线断言通过。
