# LCEM（arXiv 2612.02001v1；2026-12-01，23 页/15 图/17 表；University of Tartu；learned latent-space CEM trajectory optimizer：CVAE+可微 CEM cost learning 两阶段 IL + ARS residual RL + Conservative/Aggressive 3-member ensemble；privileged 邻车/车道输入，直路 JAX/Equinox 轻量模拟器训练→零样本 CARLA 0.9.15 Longest6 v2 DS 61±2/RC 91±2%（平滑参考线 68/98%）+ custom dynamic 77±5/86±3%、static 99±1/99±1%；paper arXiv nonexclusive-distrib 1.0；论文代码链接 GitHub cisimon7/LCEM-Autonomous-Driving 2026-12-18 HTTP 404、搜索 0，snapshot 4 metadata files only；S7/S5 policy structure/简化仿真跨模拟器迁移 watchlist）

更新：2026-12-18  
来源：arXiv **2612.02001v1**（提交 2026-12-01；cs.RO；无 comments field；无 journal ref；HTML **17 表/15 图**（Tables I–X + XI–XVII；Figs. 1–15）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；2 作者 Simon Idoko、Arun Kumar Singh（University of Tartu, Estonia；`cisimon7@gmail.com`、`arun.singh@ut.ee`；Estonian Research Council PSG753/TEM-TA101）；论文称 LCEM 实现与 CARLA benchmark code 位于 **https://github.com/cisimon7/LCEM-Autonomous-Driving**，但 2026-12-18 URL/API **HTTP 404**，GitHub 搜索 `LCEM Autonomous Driving`、`LCEM CARLA`、精确标题 **total_count 0**，`user:cisimon7` 40 repos 中无 LCEM（仅 VQOptMain/FlowOpt 等无关）；无项目页/权重/数据 URL；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：高保真模拟器（CARLA）中训练/闭环采样成本高；已有跨模拟器迁移（如 GIGAFLOW）仍保留复杂城市路网/交通。本文问：**策略结构能否弥补简化训练环境**？提出 **LCEM**：把连续动作策略建模为**学习到的轨迹优化器**——潜在空间 CEM（H=60 steps/6s@10Hz；K iterations/N candidates；温度 10→1 软加权可微），学习 context encoder `E_η`、轨迹 decoder `D_ω`、context-dependent cost model `C_β`（8 成本项 lane corridor/collision/control magnitude/control change/speed target/corridor center/progress/speed limit；bounded weights/params+fixed CostAdj）。训练：Stage 1 CVAE 重建专家控制/轨迹学 E/D；Stage 2 冻结 E/D，通过展开可微 CEM+rollout 端到端学 nominal cost model；再用 **ARS** 微调三个 residual 网络（latent 7,432/control 9,896/cost 6,788 params；ARS 24,116 维；单成员 477,560 params；3-member ensemble 1,432,680 stored params）；reward=progress+passing/overtake bonus+smoothness−collision/off-road/lane penalty；Conservative/Aggressive 变体+ensemble 融合。输入全为 **privileged 场景信息**（ego state、previous control、lane boundaries、最多 10 邻车位置/朝向/速度），**只在直路 JAX/Equinox 轻量模拟器训练**（x 向道路、y 边界；IDM/MOBIL 邻车可横穿/汇入；专家 CEM goals 30–80m、traffic 0–15m/s；3,740 collision-filtered episodes/1.18M samples；512 并行 envs×500 steps，RTX 5090 峰值 428,000 env steps/s（256k steps 0.60s），1024 envs 2.68s/191k；Conservative checkpoint 69,276 ARS iter ~39h、其他 104,646/125,584 ~77h、Aggressive 39,737 ~17h）。迁移：零样本 CARLA 0.9.15 + Leaderboard 2.0 Longest6 v2（36 routes×3 sweeps=108 runs，Lincoln MKZ 2020）与自建 dynamic（18 routes×6 sweeps，慢车流 10–50% 限速，ped 2m/s/bicycle 3m/s crossings）/static（18 routes×3 sweeps，8–41 parked 车辆）；Frenet-to-world 参考线映射 + smoothing（60m lane change/30m taper）。结果（论文 HTML v1，**未实测**）：**Longest6 v2 LCEM ensemble DS 61±2/RC 91±2%/Ped .03/Veh .35/MS 1.35/time 28ms** vs PDM-Lite 73/100/.00/.18/7.67/9ms、CaRL 73/83/.01/.17/1.67/5ms、PlanT 62±2/96±2/.07/.43/3.18/18ms、Roach 22±14/77±19/.45/2.42/7.12/7ms、Think2Drive 7±1/39±19/.97/2.55/18.05/6ms；平滑参考线 **DS 68±4/RC 98±1%**/.02/.36/1.11。**Custom dynamic**：LCEM ensemble **77±5/86±3%/.00/.09/21.41ms** vs PDM-Lite 61±7/77±8/.01/.29/14.09ms、PlanT 48±4/67±4/.14/.17/28.40ms、CaRL 57±3/83±4/.04/.96/4.97ms；clean success **60.19%** vs 42.59/27.78/16.67；lane departures/km 0.19（20 departures/15 episodes）vs CaRL 1.05（104/69）、PDM-Lite 0.08（7/7）。**Custom static**：LCEM **99±1/99±1%/.00/21.41ms** vs PDM-Lite 74±3/76±3/.13/7.93ms、CaRL 26±5/27±4/.23/3.85ms；clean success 90.74% vs 48.15/5.56。**消融**：Longest6 v2 IL-only DS 31±1/RC 40±3→Conservative 60±4/89±1→ensemble 61±2/91±2；dynamic IL-only 64±3/81±7/clean 27.78→Conservative 68±4/85±6/45.37→ensemble 77±5/86±3/60.19；static IL-only 25±3/26±3/clean 1.85→Conservative 98±2/98±2/92.59→ensemble 99±1/99±1/90.74；**无 CEM cost search 的 unstructured uniform-average**（同 IL 表示/残差，N=64 平均）DS 8±0/RC 14±0%/Ped .12/Veh 3.13/MS .44（103/108 timeouts）vs Conservative LCEM 60±4/89±1/.01/.36/1.34。运动平滑：LCEM weighted accel 2.93 m/s² vs PDM-Lite 5.07/CaRL 3.80；heading 1.28 rad/100m vs 2.53/3.22（均次于 PlanT）。局限：对参考线急剧变化敏感（Frenet 映射）；邻车反应与训练 IDM/MOBIL 不同（高速 Longest6 v2 更明显）；仅 privileged 邻车/车道信息，感知误差鲁棒性未验证；Longest6 v2 DS 61 比 PDM-Lite/CaRL 73 低 12 点且 Veh 0.35 更高；训练直路简单模拟器、无 CARLA fine-tune/传感器；代码 404/无公开代码权重数据；无 CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD；**未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Can Policy Structure Compensate for Simplified Training Environments in Autonomous Driving?** |
| arXiv/状态 | **2612.02001v1**（2026-12-01；cs.RO；无 comments；无 journal ref；HTML **17 表/15 图**（Tables I–X + XI–XVII；Figs. 1–15）；paper arXiv nonexclusive-distrib 1.0；PDF 未下载） |
| 作者/单位 | Simon Idoko、Arun Kumar Singh — University of Tartu, Estonia；`cisimon7@gmail.com`、`arun.singh@ut.ee` |
| 项目/代码/许可 | 无项目页；论文称代码在 https://github.com/cisimon7/LCEM-Autonomous-Driving，但 2026-12-18 HTTP 404 / API 404；GitHub 搜索 `LCEM Autonomous Driving`/`LCEM CARLA`/精确标题 total_count 0；user:cisimon7 40 repos 无 LCEM；无代码/权重/数据/License；paper arXiv nonexclusive-distrib 1.0；外部 CARLA0.9.15/Longest6 v2/Leaderboard2.0/PDM-Lite/CaRL/PlanT/Roach/Think2Drive/JAX/Equinox 各自条款；snapshot 4 元数据文件仅 |
| 方法/评测 | LCEM 潜在空间可微 CEM 轨迹优化器（H=60/6s，8 成本项）；两阶段 IL（CVAE + unrolled CEM cost learning）+ ARS residual RL（24,116 维；477,560 params/成员；3-member 1,432,680）；privileged 邻车/车道输入；直路 JAX 模拟器（3,740 episodes/1.18M samples；512 envs 428k steps/s RTX5090）；CARLA0.9.15 Longest6 v2 + custom dynamic/static；无实测 |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Structure**：latent-space CEM（H=60 steps@10Hz；K iterations/N candidates；温度 10→1 软加权可微）；8 成本项（lane corridor/collision/control magnitude/control change/speed target/corridor centre/progress/speed limit），bounded weights/params + fixed CostAdj；context encoder `E_η`、trajectory decoder `D_ω`、nominal cost model `C_β`。
- **Training**：Stage 1 CVAE（context encoder+trajectory decoder 重建 expert controls/trajectories）；Stage 2 冻结 E/D、unroll 可微 CEM+rollout 学 C_β；ARS 微调 residual（R_z 7,432/R_u 9,896/R_cost 6,788 params；ARS 24,116 维；1 member 477,560 params；3-member ensemble 1,432,680 stored）；训练模拟器直路 JAX/Equinox（IDM/MOBIL；goals 30–80m；traffic 0–15m/s；3,740 episodes/1.18M samples）；512 parallel envs×500 steps；RTX5090 512 envs 428k env steps/s（256k in 0.60s），1024 envs 2.68s/191k；checkpoint iterations Conservative 69,276(~39h)/104,646/125,584(~77h)，Aggressive 39,737(~17h)。
- **Benchmarks**：CARLA 0.9.15 Longest6 v2（36 routes×3 sweeps=108 runs，Leaderboard 2.0，Lincoln MKZ 2020）与 custom dynamic（18 routes×6 sweeps；6/Town03/05/10HD；10–50% speed limit；15 veh/km+10% floor100；ped 2m/s+bike 3m/s crossings 3/km≥60m，within 20m）/static（18 routes×3 sweeps；110–120 vehicles incl 8–41 parked 33–43m；无 crossings/无 traffic-light-stop-sign infractions）；reference-line smoothing（lane change 60m/corridor taper 30m）。
- **Longest6 v2**：LCEM ensemble 61±2%/91±2%/Ped .03/Veh .35/MS 1.35/28ms；PDM-Lite 73/100/.00/.18/7.67/9ms；CaRL 73/83/.01/.17/1.67/5ms；PlanT 62±2/96±2/.07/.43/3.18/18ms；Roach 22±14/77±19/.45/2.42/7.12/7ms；Think2Drive 7±1/39±19/.97/2.55/18.05/6ms；平滑参考线 68±4/98±1%/.02/.36/1.11。
- **Dynamic**：LCEM 77±5/86±3%/.00/.09/21.41ms；PDM-Lite 61±7/77±8/.01/.29/14.09ms；PlanT 48±4/67±4/.14/.17/28.40ms；CaRL 57±3/83±4/.04/.96/4.97ms；clean success 60.19% vs 42.59/27.78/16.67；lane departures/km 0.19 vs CaRL 1.05/PDM-Lite 0.08。
- **Static**：LCEM 99±1/99±1%/.00/21.41ms vs PDM-Lite 74±3/76±3/.13/7.93ms、CaRL 26±5/27±4/.23/3.85ms；clean success 90.74% vs 48.15/5.56。
- **Ablations**：IL-only vs Conservative vs ensemble 见上；unstructured uniform average DS 8±0/RC 14±0%/.12/3.13/.44（103/108 timeouts）vs Conservative 60±4/89±1/.01/.36/1.34；motion smoothness 2.93 m/s² vs 5.07/3.80，heading 1.28 vs 2.53/3.22 rad/100m（第二于 PlanT）。
- **局限**：对参考线急剧变化敏感；邻车反应与训练 IDM/MOBIL 不同（Longest6 v2 高速更明显）；依赖 privileged 邻车位置/速度+lane boundaries，感知误差鲁棒性未验证；future work: curved-road mapping、更广交通响应、perception scene estimates；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：论文称 LCEM implementation 与 CARLA benchmark code 在 `https://github.com/cisimon7/LCEM-Autonomous-Driving`；2026-12-18 直接 URL/API **404**；GitHub 搜索（LCEM Autonomous Driving / LCEM CARLA / 精确标题）total_count 0；user:cisimon7 40 repos 无 LCEM（VQOptMain/FlowOpt 等无关）；无项目页/权重/数据；snapshot 4 metadata files only。
2. **许可**：paper arXiv nonexclusive-distrib 1.0；无 LCEM repo/权重/数据 LICENSE；外部 CARLA0.9.15/Longest6 v2/Leaderboard2.0/PDM-Lite/CaRL v1.1/PlanT/Roach/Think2Drive/JAX/Equinox 各自条款未下载。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（17 表/15 图）+ GitHub 404/搜索审计；snapshot 4 metadata files only；无代码可执行；无 LCEM/CARLA/JAX/GPU 运行；无 caches；`test_lcem_contract.py` 通过。
4. **边界**：privileged 轨迹优化策略/直路模拟器跨域迁移研究（CARLA0.9.15 Longest6 v2 + custom），非真实传感器策略/教师、非 S7 fixed-rig6V+5radar/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：policy structure（嵌入式可微 latent-space CEM 轨迹优化）/简化训练环境跨模拟器迁移/privileged planning 评测 watchlist；不是部署策略/教师。**
- 可借鉴：用固定 CEM 搜索+可学习轨迹表示/cost model 把规划结构嵌入策略；Stage1 CVAE+Stage2 unrolled CEM cost learning+ARS residual RL；Conservative/Aggressive ensemble；直路 JAX 模拟器大规模并行；reference-line smoothing/Frenet-to-world 对迁移影响分析；clean success/碰撞/最小速度/车道偏离评测；privileged vs sensor gap 明确。
- 不可直接用于 S7/S5：仅 privileged 邻车/车道信息（无相机/LiDAR/radar/occupancy）；无公开代码/权重/数据（URL 404、搜索 0）；仅 CARLA0.9.15 Longest6 v2 + 自建基准，无 CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD；Longest6 v2 DS 61 低于 PDM-Lite/CaRL 73；对参考线几何/邻车反应敏感；无 S5 work-zone/感知鲁棒性；无本地 GPU 复现；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_lcem_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot 4 metadata files only（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、caches。
- 关键事实/数值/未实测/S7-S5 路线断言通过。
