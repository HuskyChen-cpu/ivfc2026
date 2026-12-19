# Timestep Sampling / TO-MPPI（arXiv 2612.28852v1；UCL/Loughborough；在 MPPI 中显式优化时间：仅增加一个连续决策变量 prediction timestep Δt，联合采样 U 与 Δt、变分推断共享 importance weights、执行对齐；三种 case study：autonomous racing / rocket landing / Jackal Gazebo；completion time 降 19–52%（standard MPPI）/19–44%（progress-cost），solve overhead +5–12%；9 页/8 图/3 表，paper arXiv nonexclusive-distrib 1.0；无自有代码/权重/数据 URL，仅承诺接收后公开，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 time-optimal MPPI 规划 watchlist）

更新：2026-12-19  
来源：arXiv **2612.28852v1**（提交 2026-12-17；cs.RO 主类 + eess.SY；comments **9 pages, 8 figures**；无 journal ref；HTML **3 表/8 图**（Tables I–III；Figures 1–8）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；4 作者 Zhenyu Gao、Yunda Yan（UCL Department of Computer Science）、Yuanchang Liu（UCL Department of Mechanical Engineering）、Cunjia Liu（Loughborough University, Department of Aeronautical and Automotive Engineering）；emails zhenyu.gao.24@ucl.ac.uk、yunda.yan@ucl.ac.uk（通讯）、yuanchang.liu@ucl.ac.uk、c.liu5@lboro.ac.uk；无自有项目/代码/权重/数据 URL；文中称 simulation parameters 在 accompanying code 中、接收后公开（当前无）；2026-12-19 GitHub 精确标题/相关短语搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：机器人/自动驾驶常需尽快完成任务，而 MPPI 变体仅在固定 horizon 上通过 progress reward 间接鼓励快。**TO-MPPI** 仅增加**一个连续决策变量**（prediction timestep `Δt`），保持预测步数 `N` 固定（`T=NΔt`）；**联合采样控制序列 U 与 Δt**，一次 update 内不同 rollout 可覆盖不同 horizon；通过 **variational inference** 得到更新 `U` 与 `Δt` 的**共享 importance weights**；当 `Δt*` 短于系统固定控制周期时，**execution alignment** 以 `Δt_s` 时刻计划状态为目标选取整个控制周期内的恒定输入（`j=floor(Δt_s/Δt*)`、余数 r）。成本在 terminal/stage/约束违反惩罚外显式加入 `c_T T` 时间惩罚，并可与 progress cost 组合（MPPI-P / TO-MPPI-P）。评测 3 个仿真 case（20 seeds、mean±std，PyTorch，laptop i7-11800H CPU + RTX 3070 GPU）：① autonomous racing（kinematic bicycle，~200m 赛道/10m 宽，N=8/K=1000）；② rocket landing（13-D 6-DoF + mass，N=60/K=1500）；③ Jackal Gazebo 10Hz 闭环导航（4 起点 A–D，N=20/K=1000）。结果（论文 HTML v1，**未实测**）：**Table I racing**（t_f s/path m/mean speed/solve ms）MPPI 31.6/226.8/7.17/9.5、MPPI-P 29.5/211.0/7.16/9.9、TO-MPPI 25.5/168.9/6.64/10.2、**TO-MPPI-P 23.9/156.5/6.55/10.4**；**Table II rocket**（t_f s/e_p m/Δm kg/solve ms）MPPI 113.1/4.49/177.5/67.2、MPPI-P 93.2/3.22/149.7/76.2、TO-MPPI 54.2/3.61/92.5/73.0、**TO-MPPI-P 51.8/2.63/88.9/81.6**；**Table III mobile**（A/B/C/D/overall s；solve ms）MPPI 18.4/25.0/23.8/23.4/22.6（22.4）、MPPI-P 17.5/21.2/19.5/18.9/19.3（23.3）、TO-MPPI 12.3/14.7/14.2/14.8/14.0（25.1）、**TO-MPPI-P 12.3/13.1/12.6/12.9/12.7（26.0）**。Completion time 降幅 racing 19.3%/19.0%、rocket 52.1%/44.4%、mobile 38.1%/34.2%（abstract 19–52%/19–44%）；solve overhead +5.1–12.1%；rocket Δm 177.5→92.5/88.9kg。局限：仅仿真，未来实机验证；modest solve overhead；time-horizon trade-off 依赖时间惩罚/任务成本；Δt* 短于 control period 需 execution alignment。code 未公开（仅承诺接收后）；无代码/权重/数据；无 Gazebo/Jackal/racing/rocket/GPU/CARLA 运行；**未实测**。**S7/S5 time-optimal MPPI/timestep sampling/execution alignment watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Timestep Sampling: A Framework for Adding Explicit Time Optimisation to MPPI in Robot Motion Planning**（TO-MPPI） |
| arXiv/状态 | **2612.28852v1**（2026-12-17；cs.RO 主类+eess.SY；comments 9 pages/8 figures；无 journal ref；HTML **3 表/8 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Zhenyu Gao、Yunda Yan（UCL CS）；Yuanchang Liu（UCL Mechanical Engineering）；Cunjia Liu（Loughborough Aeronautical & Automotive）；emails zhenyu.gao.24@ucl.ac.uk/yunda.yan@ucl.ac.uk（通讯）/yuanchang.liu@ucl.ac.uk/c.liu5@lboro.ac.uk |
| 项目/代码/许可 | 无自有项目页/代码/权重/数据 URL；文中称代码接收后公开（当前无）；2026-12-19 GitHub 搜索 0；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0；外部 MPPI/MPPI-P/PyTorch/Gazebo/Jackal/f1superracer(CC BY 2.0)/SpaceX(CC0) 各自条款未下载 |
| 方法/评测 | TO-MPPI 增加 prediction timestep Δt 一个连续决策变量（N 固定，T=NΔt），联合采样 U/Δt、共享 importance weights、执行对齐、时间惩罚+可选 progress cost（MPPI-P/TO-MPPI-P）；racing/rocket/Jackal Gazebo 3 仿真场景，20 seeds，laptop i7-11800H + RTX 3070；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Problem 1/2**：连续时间/离散时间优化 `min_{U,N,Δt} φ(x_N)+c_T NΔt+Σℓ(x_k,u_k)Δt` 加约束违反惩罚；标准 MPPI 固定 Δt、只优化 U；MPPI-P 加 progress cost。
- **TO-MPPI**：采样 `z=(U,Δt)`；variational inference 得联合目标密度 `q*(U,Δt) ∝ exp(-J(U,Δt)/λ) p(U,Δt)`；更新均值 `(μ_U*, μ_{Δt}*) = E_p[z exp(-J/λ)]/E_p[exp(-J/λ)]`（共享权重）；`N` 固定，rollout 覆盖不同 horizon；`Δt ∈ [Δt_s/N, Δt_max]`。
- **Execution alignment**：若 `Δt*≥Δt_s` 直接执行 `u_0*`；若 `Δt*<Δt_s`，控制周期跨多个预测步，则以 `Δt_s` 时刻计划状态为目标、在整周期内取恒定输入（`j=floor(Δt_s/Δt*)`、`r=Δt_s-jΔt*`）。
- **Racing**：kinematic bicycle `[p_x,p_y,ψ,v]`、输入 `[a,δ]`、RK4；赛道中心线 ~200m、宽 10m；`d_max=4m`、`v_max=8m/s`、`a_lat max=6m/s²`；N=8、K=1000；cost centre/act/constraint/progress/terminal；4 控制器。
- **Rocket**：13-D 6-DoF + mass；N=60、K=1500；state/act/constraint/progress/terminal；质量消耗 Δm。
- **Mobile**：Jackal Gazebo 10Hz 闭环、unicycle `[p_x,p_y,ψ]`、输入 `[v,ω]`；4 起点 A–D 到共同 goal，避障；N=20、K=1000；到目标 0.3m 判完成。
- **Table I racing**（t_f s/path m/mean speed/solve ms）：MPPI 31.6±0.1/226.8±1.1/7.17±0.02/9.5±0.4；MPPI-P 29.5±0.2/211.0±1.4/7.16±0.02/9.9±0.4；TO-MPPI 25.5±0.2/168.9±1.1/6.64±0.03/10.2±0.3；**TO-MPPI-P 23.9±0.3/156.5±1.1/6.55±0.05/10.4±0.2**。
- **Table II rocket**：MPPI 113.1±8.1/4.49±0.55/177.5±11.1/67.2±0.6；MPPI-P 93.2±2.0/3.22±0.30/149.7±2.9/76.2±0.7；TO-MPPI 54.2±5.1/3.61±1.01/92.5±7.8/73.0±1.0；**TO-MPPI-P 51.8±4.9/2.63±0.89/88.9±7.4/81.6±1.2**。
- **Table III mobile**（A/B/C/D/overall s；solve ms）：MPPI 18.4±6.8/25.0±2.9/23.8±3.7/23.4±1.7/22.6±4.8（22.4±0.4）；MPPI-P 17.5±5.3/21.2±2.5/19.5±1.8/18.9±1.3/19.3±3.2（23.3±0.5）；TO-MPPI 12.3±0.3/14.7±2.5/14.2±3.3/14.8±4.1/14.0±3.0（25.1±0.7）；**TO-MPPI-P 12.3±0.2/13.1±0.7/12.6±0.4/12.9±0.7/12.7±0.6（26.0±0.8）**。
- **降幅/开销**：racing −19.3%/−19.0%；rocket −52.1%/−44.4%；mobile −38.1%/−34.2%（standard/progress）；solve overhead +7.4%/+5.1%、+8.6%/+7.1%、+12.1%/+11.6%；rocket Δm 177.5→92.5/88.9kg；mobile TO 更常选上方直接路线。
- **局限**：仅仿真（racing/rocket 数值仿真 + Jackal Gazebo）；未来实机验证；solve time 略增（最高 ~12%）；时间惩罚/任务成本权衡；Δt* 短于 control period 需 execution alignment；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无自有项目页/代码/权重/数据 URL；模拟参数在 accompanying code 中、接收后公开（当前无）；2026-12-19 GitHub 搜索 total_count 0；snapshot 4 metadata files only。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无代码/权重 LICENSE；外部 MPPI/MPPI-P/PyTorch/Gazebo-Jackal/f1superracer(CC BY 2.0)/SpaceX(CC0) 各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：arXiv v1 abs/HTML（3 表/8 图；comments 9 页/8 图）+ GitHub 搜索 0；snapshot 4 metadata files only；无代码可执行；无 Gazebo/Jackal/racing/rocket/RTX 3070/GPU/CUDA/CARLA 运行；无 caches；`test_to_mppi_contract.py` 通过。
4. **边界**：仿真机器人运动规划研究；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：MPPI 显式时间优化（联合采样 prediction timestep 与控制、共享 importance weights、执行对齐、progress-cost 变体）以及 autonomous racing/rocket/Gazebo 闭环评测 watchlist；不是部署策略/教师。**
- 可借鉴：只在 MPPI 上增加 1 个连续决策变量 Δt 即可在线优化 horizon；N 固定保持计算结构；variational inference 共享权重更新 U/Δt；Δt* < Δt_s 的 execution alignment；racing/rocket/mobile 三类任务的 t_f、路径、速度、位置误差、质量消耗、solve time 对照；progress cost 组合。
- 不可直接用于 S7/S5：仅仿真 racing/rocket/Jackal Gazebo，无 CARLA/实车/闭环车道/施工区/LEAD；racing 用 kinematic bicycle，无 S7 fixed-rig 6V+5 radar；无实机验证；solve time +5–12%；无代码/权重/数据（仅承诺接收后公开）；无本地 GPU/Gazebo 复现；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_to_mppi_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- snapshot 仅 4 个元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、`__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、未实测、S7/S5 路线断言通过。
