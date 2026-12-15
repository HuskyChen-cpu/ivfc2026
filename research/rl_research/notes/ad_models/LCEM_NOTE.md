# LCEM：直线轻量模拟器训练的结构化轨迹优化策略零样本迁移 CARLA（JAX latent-CEM K5/N64/H60 + IL/ARS；Longest6 v2 DS61/RC91、平滑参考线 68/98；dynamic 77/86 clean60.19%；static 99/99 clean90.74%；无 CEM 消融 8/14；论文代码 URL 404，privileged planner watchlist）

更新：2026-12-16  
来源：arXiv **2612.02001v1**（2026-12-01，23 页/15 图/17 表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明；University of Tartu）、论文 PDF/abs 审计 + 代码可用性检查（**论文称代码在 `https://github.com/cisimon7/LCEM-Autonomous-Driving`，2026-12-16 审计 HTTP 404；GitHub API 用户 `cisimon7` 仓库列表无 LCEM；仓库搜索 0**）。无代码/权重/数据下载，无本地 JAX/CARLA/GPU 运行；结果均论文报告（**未实测**）。  
结论先行：论文研究“策略结构能否弥补简化训练环境”，提出 **LCEM（Learned Cross-Entropy Method）** 结构化连续动作策略：只在**直线道路轻量 JAX 模拟器**（无弯道/路口；IDM 跟车+MOBIL 换道+横穿/汇入交通）训练，输入**特权信息**（ego 状态、道路边界、最多 10 个周围车位置/速度/朝向、上一控制；**无相机/LiDAR/radar**），策略内部嵌入可学习轨迹优化器：context encoder + learned cost model（8 项 cost：车道/碰撞/控制/控制变化/速度/走廊中心/进展/限速）+ **latent-space CEM（K=5 迭代×N=64 采样，H=60 步=6s@10Hz）** + trajectory decoder 及 latent/control residual 网络 + Conservative/Aggressive 集成；训练=2 阶段 IL（Stage1 CVAE 5,000 steps；Stage2 展开 CEM 训练 cost model 1,000 steps，温度 10→1；3,740 episodes/1.18M 样本）+ ARS RL 微调残差（24,116 参数，nd=256 directions/512 policies/iter，500-step episode=50s，256,000 steps/iter，top25，步长 0.02→0.005）；JAX/Equinox，单 GPU 报告 ARS ~39h/~77h、aggressive ~17h；RTX 5090 轻量模拟器吞吐峰值 **428,000 env steps/s**（512 并行；256k steps 0.60s；1024 env 191k steps/s）。迁移 CARLA：直线轨迹经 Frenet-to-world 映射到弯曲道路 + 运动学自行车微分平坦得控制；clip 控制并在急 90°弯限速；**CARLA 0.9.15** + Leaderboard 2.0 评估器 + Lincoln MKZ 2020。结果（论文，未复现）：**Longest6 v2（36 路线×3 sweeps=108 runs）** LCEM 集成 **DS61±2/RC91±2**、Ped0.03/Veh0.35/MS1.35、28ms（PDM-Lite 73/100/0.00/0.18/7.67/9ms；CaRL v1.1 73/83/0.01/0.17/1.67/5ms；PlanT 62±2/96±2/0.07/0.43/3.18/18ms；Roach 22±14/77±19/0.45/2.42/7.12/7ms；Think2Drive 7±1/39±19/0.97/2.55/18.05/6ms）；**平滑参考线**（每车道变道拉长 60m、车道数变化走廊 30m 渐变）**DS68±4/RC98±1**、Ped0.02/Veh0.36/MS1.11（同路线/交通/seed/评分）；**自定义动态慢车基准**（18 路线 Town03/05/10HD 各6×6 sweeps=108 runs；10–50% 限速慢车、15 veh/lane-km、ped 2m/s/bike 3m/s 过街）LCEM 集成 **DS77±5/RC86±3**、Ped0.00/Veh0.09、**clean success 60.19%**、21.41ms（Conservative 68±4/85±6/0.02/0.50/45.37%/14.86ms；Aggressive 62±5/80±3/0.05/0.58/40.74%/14.77ms；PlanT 48±4/67±4/0.14/0.17/clean27.78%/28.40ms；PDM-Lite 61±7/77±8/0.01/0.29/clean42.59%/14.09ms；CaRL 57±3/83±4/0.04/0.96/clean16.67%/4.97ms；车道偏离 LCEM 20次/15 of 108 episodes/0.19 per km vs PDM-Lite 7/7/0.08/CaRL 104/69/1.05；加权加速度 2.93 vs PDM-Lite5.07/CaRL3.80 m/s²、航向变化 1.28 vs2.53/3.22 rad/100m、两项均次于 PlanT；集成 108 episodes 24 次红灯 vs Conservative12/Aggressive23）；**自定义静态停车基准**（同路线×3 sweeps=54；110–120 车含 8–41 停放）LCEM 集成 **DS99±1/RC99±1**、Ped0/Veh0、**clean90.74%**、21.41ms（PDM-Lite 74±3/76±3/0.13/clean48.15%/7.93ms；CaRL 26±5/27±4/0.23/clean5.56%/3.85ms）；**消融**：Longest6 IL-only 31±1/40±3→IL+RL Conservative 60±4/89±1→集成61±2/91±2；**无 CEM 搜索 unstructured 策略**（保留轨迹表示/残差、均匀平均、ARS100k iter）**DS8±0/RC14±0（103/108 超时）** vs Conservative 60±4/89±1；dynamic IL-only 64±3/81±7/clean27.78%→Conservative 68±4/85±6/45.37%→集成77±5/86±3/60.19%；static IL-only 25±3/26±3/clean1.85%→Conservative 98±2/98±2/92.59%→集成99±1/99±1/90.74%。**审计/边界**：论文代码 URL **HTTP 404**、无权重/许可可审计；CARLA 0.9.15/Leaderboard 2.0 Longest6 v2，非 CARLA 0.9.16/B2D 0.0.4；特权对象级输入非 6V fixed-rig+LiDAR/radar；在线 CEM/集成计算；训练交通（IDM/MOBIL）与 CARLA 交通反应差异、对参考线几何敏感、无感知鲁棒性（future work）；**无 S5 work-zone/ConstructionObstacle/InvadingTurn 语义/教师证据**；未实测；**结构化特权轨迹优化器 + 简化模拟器→CARLA 迁移 watchlist**（对 S5 特权 planner/教师思路和 S7 策略结构实验有参考；不改 S7 顺序/SafeDriveVLA fallback/S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Can Policy Structure Compensate for Simplified Training Environments in Autonomous Driving?** |
| arXiv/状态 | **2612.02001v1**（2026-12-01；23 页/15 图/17 表；cs.RO）；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明 |
| 作者/单位 | Simon Idoko、Arun Kumar Singh（University of Tartu, Estonia） |
| 代码/权重 | 论文称 `https://github.com/cisimon7/LCEM-Autonomous-Driving`；**2026-12-16 HTTP 404，GitHub API 用户无该仓库，搜索 0 匹配**；无代码/LICENSE/权重可审计；无本地 JAX/CARLA/GPU 运行 |
| 许可/依赖 | 论文 arXiv nonexclusive-distrib 1.0；CARLA 0.9.15/Leaderboard 2.0/Longest6 v2/JAX/Equinox/CaRL/PDM-Lite/PlanT 上游条款独立 |

---

## 2. 方法/训练/结果

- **LCEM 策略**：context encoder → cost model（8 项 cost）→ latent Gaussian CEM（K=5×N=64，H=60@10Hz，softmax 加权均值/方差更新）→ trajectory decoder+latent/control residual → ensemble（Conservative/Aggressive）；输入 ego 状态/道路边界/≤10 周围车位置速度朝向/上一控制；无相机/LiDAR/radar。
- **训练**：自定义 JAX 直线模拟器（无弯道/路口；IDM+MOBIL+横穿/汇入；3,740 episodes/1.18M samples）；IL 两阶段+CVAE 后验 encoder；ARS RL 微调 24,116 残差参数（nd=256/512 policies/iter；256,000 steps/iter）；JAX/Equinox 单 GPU；RTX5090 峰值 428k env steps/s。
- **迁移**：Frenet-to-world + 运动学自行车微分平坦；CARLA 0.9.15 Leaderboard 2.0 Lincoln MKZ 2020。
- **结果（论文，未复现）**：

| 基准 | 方法 | DS (%) | RC (%) | 其他 |
|---|---|---:|---:|---|
| Longest6 v2 (108 runs) | LCEM ensemble | 61±2 | 91±2 | Ped0.03/Veh0.35/MS1.35/28ms |
| Longest6 v2 | LCEM smoothed refs | 68±4 | 98±1 | Ped0.02/Veh0.36/MS1.11 |
| Longest6 v2 | PDM-Lite | 73 | 100 | 0.00/0.18/7.67/9ms |
| Longest6 v2 | CaRL v1.1 | 73 | 83 | 0.01/0.17/1.67/5ms |
| Longest6 v2 | PlanT | 62±2 | 96±2 | 0.07/0.43/3.18/18ms |
| Dynamic slow traffic (108 runs) | LCEM ensemble | 77±5 | 86±3 | Ped0.00/Veh0.09/clean60.19%/21.41ms |
| Dynamic slow traffic | PDM-Lite | 61±7 | 77±8 | 0.01/0.29/clean42.59%/14.09ms |
| Dynamic slow traffic | CaRL | 57±3 | 83±4 | 0.04/0.96/clean16.67%/4.97ms |
| Dynamic slow traffic | PlanT | 48±4 | 67±4 | 0.14/0.17/clean27.78%/28.40ms |
| Static parked vehicles (54 runs) | LCEM ensemble | 99±1 | 99±1 | Ped0/Veh0/clean90.74%/21.41ms |
| Static parked vehicles | PDM-Lite | 74±3 | 76±3 | Veh0.13/clean48.15%/7.93ms |
| Static parked vehicles | CaRL | 26±5 | 27±4 | Veh0.23/clean5.56%/3.85ms |

- 消融：无 CEM unstructured DS8±0/RC14±0 vs Conservative60±4/89±1；IL-only 31±1/40±3；Longest6 平滑参考线提升 DS61→68/RC91→98。
- 动态基准车道偏离 LCEM 0.19/km vs PDM-Lite0.08/CaRL1.05；平滑性 aw2.93 vs5.07/3.80；heading1.28 vs2.53/3.22；集成24红灯/108 episodes。

---

## 3. 审计/许可/边界

1. **代码 URL 404**（curl+GitHub API/搜索均无）；无权重/不复现；论文结果未实测。
2. **许可/依赖**：论文 arXiv nonexclusive-distrib 1.0；CARLA0.9.15/Leaderboard2.0/Longest6 v2/JAX/Equinox/基线条款独立；未下载。
3. **局限**：参考线几何敏感；训练 IDM/MOBIL 与 CARLA 交通反应差异；特权输入无感知鲁棒性；CEM/集成开销；自定义慢车/停车基准非施工区；CARLA0.9.15 非 0.9.16/B2D0.0.4；无 S7 fixed-rig 6V+LiDAR/radar、无 S5 work-zone。

---

## 4. 对 S7/S5 的判断

**S7/S5：结构化特权轨迹优化器/简化模拟器→CARLA 迁移 watchlist，不是部署候选/不是 S5 教师。**
- 可借鉴：① 显式 CEM 搜索内嵌策略结构对零样本迁移贡献大（去掉 CEM 60/89→8/14）；② IL+ARS 在直线轻量模拟器训练、Frenet 映射迁移 CARLA 的 pipeline；③ 慢车/停车绕行基准显示特权 planner 在 overtaking/parked-car 场景的强表现，对 S5 特权教师和 S7 可靠 fallback/轨迹优化思路有参考。
- 不可直接用于 S7/S5：双特权 planner，无 6V fixed-rig+LiDAR/radar；CARLA0.9.15/Longest6 v2 非 0.9.16/B2D0.0.4；无 S5 work-zone/ConstructionObstacle/InvadingTurn 语义与训练；代码 404；**不改 S7 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_lcem_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/权重）：

```text
OK: LCEM paper/code-availability/contract check (CPU only).
  arXiv 2612.02001v1 (2026-12-01, 23 pages/15 figures/17 tables, cs.RO; arXiv nonexclusive-distrib 1.0; no venue; University of Tartu)
  paper claims code github.com/cisimon7/LCEM-Autonomous-Driving but 2026-12-16 HTTP 404; GitHub API/search 0; no code/weights/LICENSE
  privileged LCEM learned trajectory optimizer (JAX/Equinox; K=5 x N=64 x H=60@10Hz; 8 cost terms; context encoder/cost/decoder+residuals/ensemble)
  trained only in straight-road lightweight sim (3,740 episodes/1.18M samples; IDM/MOBIL); IL 2-stage + ARS RL 24,116 residual params; RTX5090 428k env steps/s
  CARLA0.9.15 Leaderboard2.0 Longest6 v2 108 runs: ensemble DS61±2/RC91±2; smoothed refs 68±4/98±1; no-CEM ablation DS8/RC14
  dynamic slow traffic 108 runs: 77±5/86±3 clean60.19%; static parked 54 runs: 99±1/99±1 clean90.74%; privileged inputs/no perception
  code URL 404/no weights; no S7 fixed-rig 6V+LiDAR/radar, no S5 work-zone; CARLA0.9.15 not 0.9.16/B2D; privileged trajectory-optimizer watchlist; 未实测
```

事实文件：`repos/ad_models/lcem/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.02001v1、23 页/15 图/17 表、cs.RO、arXiv nonexclusive-distrib 1.0、无 venue、University of Tartu；论文代码 URL 2026-12-16 HTTP 404、GitHub 检索 0；
- LCEM privileged 方法/训练/消融/Longest6 v2 与 custom dynamic/static 结果、特征与局限；
- 无 S7 fixed-rig 6V+radar/LiDAR/S5、无代码权重、无本地运行边界。

### 没证明

- 代码/权重/训练/评估复现；S7 固定 rig 或 S5 work-zone 迁移；感知鲁棒性；CARLA0.9.16/B2D0.0.4 兼容；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.02001>
- <https://arxiv.org/pdf/2612.02001>
- `repos/ad_models/lcem/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_lcem_contract.py`
