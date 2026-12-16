# Scene2Flow：超越自车的交通影响闭环评测（同济/港理工，3DGS 仿真 + 反应式背景车 + 匹配相位分析；CC BY 4.0；paper-only 无公开代码；traffic-aware evaluation watchlist）

更新：2026-12-16  
来源：arXiv **2612.24753v1**（2026-12-15；cs.RO 主类 + cs.CV；PDF **27 页含补充材料**；**7 主表 + 27 补充表 = 34 表格标题**；**9 主图 + 12 补充图 = 21 图标题**；paper **CC BY 4.0**；abs 无 venue/comments）；作者 Yuanbiao Cao†、Siying Li†、Yujia Zhao、Tong Nie、Xiaocong Zhao、Jie Sun、Peng Hang、Jian Sun、Haotian Shi*（†共同一作，*通讯；Tongji University；Hong Kong Polytechnic University）；**paper-only**：arXiv abs/HTML/PDF 无代码/项目/数据/archive URL；GitHub 检索 Scene2Flow **0 匹配**（2026-12-16）；论文提到补充 numerical archive 与 `supplement_code` 目录（metric/CWT/controller-response/threshold/uncertainty/burden/ablation 脚本），但无公开链接、**未下载/未核验**；部分 post-analysis/normalization 输出论文承认未归档；无权重/数据集/3DGS/GPU/CARLA 本地运行（**未实测**）。  
结论先行：Scene2Flow 是**面向端到端驾驶策略的交通影响闭环评测框架**（非 planner/CARLA 环境）：基于 **HUGSIM 衍生的 3D Gaussian Splatting 高保真仿真器** + 反应式背景交通（IDM/Krauss 纵向反应器，0.25s 步长，2m 最小间隙/1s 时距；另有 LimSim + IDM+MOBIL 换道补充）+ 统一异构 E2E 策略适配器 + 匹配相位分析协议。评估 **5 个 E2E 系统**：UniAD（6 RGB+state/history 6×2 规划）、WA-JEPA（4 RGB+4-step history，8×2/0.25s）、LTF（3 前视 RGB+state+zero-filled LiDAR，8×2）、DiffusionDrive（3 RGB+state+actor points，one-candidate 8×2）、OneVL（前视 RGB+ego/history，8×2 forward-monotone norm），对比匹配 **rule reference**（IDM 纵向控制 + 路线跟踪）；共享 `traj2control` 将轨迹+当前状态映射为加速度/转向速率并由 tracker 跟踪；背景车根据 ego 行为通过 IDM（aI=2,bI=4,δ=4）或 Krauss（aK=1,bK=4,σ=0）反应。场景：**10 scenes = 5 road classes ×2**（ULS 城市局街、WMUR 弱标线城市路、IPSR 工业/园区服务路、JA 交叉口接近段、WUR 宽城市路），**3 traffic-pressure levels**，**5 seeds**，**2 reactors**，总 **(1+5)× 10×3×2×5 = 1,800 rollouts（300 rule + 1,500 policy）**。指标：① corridor-based leader selection + 共同有效更新上的 following response E（ego 速度变化率）/J（伴随对齐 follower 加速度响应的联合率）；② paired fleet dynamics：平滑差分速度/加速度/jerk RMS、低速/停车占比；③ 相位分离 Morlet CWT（ω0=6）速度振荡候选（2–4s 带，rule-envelope 阈值）按有效 exposure 归一化；④ 碰撞后 excess burden B_low/B_stop（0.8/0.2 m/s），按共同 post-collision vehicle-time 归一化；⑤ LimSim/IDM+MOBIL 7 车换道补充；5-seed 95% t 区间/seed-block bootstrap。结果（论文，未实测）：**Table3 rollout outcomes**：碰撞 rule 0 / E2E 703 / total 703；长时间停滞 5/0/5；其他非碰撞 295/797/1,092；total 300/1,500/1,800（E2E 703/1500≈46.9% 碰撞）。**Table4 rule reference** accel RMS 0.1128±0.0018 m/s²、jerk RMS 0.1122±0.0022 m/s³、mean speed 2.3065±0.0012 m/s、low-speed 1.41±0.04%、stop 1.07±0.05%；E2E−rule paired 差异（accel RMS / jerk RMS / mean speed / low-speed pp / stop pp）：UniAD **+0.0191±0.0022 / +0.0292±0.0035 / +0.0278±0.0044 / +0.80±0.13 / +0.64±0.11**；WA-JEPA **+0.0152±0.0047 / +0.0269±0.0048 / +0.0312±0.0066 / +0.91±0.48 / +0.59±0.28**；LTF **+0.0755±0.0028 / +0.1218±0.0036 / +0.0063±0.0029 / +1.05±0.11 / +0.55±0.08**；DiffusionDrive **+0.0666±0.0041 / +0.1064±0.0070 / −0.0059±0.0055 / +1.04±0.11 / +0.85±0.07**；OneVL **+0.0532±0.0040 / +0.0998±0.0043 / +0.0414±0.0030 / +0.45±0.14 / +0.41±0.14**。**Following response**：五策略 ego 速度变化率提高 **+25.80–75.01 pp**，联合 ego-change/aligned-follower-response 提高 **+2.50–11.66 pp（IDM）/ +5.38–13.37 pp（Krauss）**；条件对齐比例 C=J/E 下降，说明联合事件增加主要来自更频繁 ego 速度变化而非更高单次对齐概率；65–97% 共同 leader updates 进入 support，而全部 background updates 只有 6.0–16.6%；leader identity 在 1.3–6.0% matched updates 不同。**速度振荡**：pooled candidates **146.24–229.78 per 100 effective vehicle-minutes** vs rule **106.72**；所有策略 2–4s band power 更高；same-seed paired rate differences **+22.98–+148.87**；9 种阈值设置下全正；4/5 策略 raw candidates 少于 rule 但 exposure-normalized rates 全更高（LTF raw −47 vs rate **+123.07**）。**Table5 post-collision excess burden**（n / exposure veh-min / B_low / B_stop，veh-s per veh-min）：UniAD 41/59.23/20.98/20.30；WA-JEPA 32/61.93/20.98/19.48；LTF 224/337.48/19.03/17.54；DiffusionDrive 191/274.47/20.84/19.39；OneVL 212/308.67/21.94/20.36（700/703 碰撞 runs 有共同 support；3 个 WA-JEPA 因 rule 20s 结束早于 22.8–30s 碰撞被排除）。**Table6 lane-change 差异 LimSim/IDM+MOBIL**（Δspeed m/s / Δjerk RMS m/s³）：UniAD −0.028/−0.029 / +0.024/+0.072；WA-JEPA +0.005/+0.002 / −0.004/+0.000；LTF +0.006/+0.004 / −0.018/+0.003；DiffusionDrive −0.024/−0.021 / +0.049/+0.066；OneVL −0.021/−0.005 / +0.037/+0.084；rear-change 下 UniAD 使 BG5 mean speed 降 0.934/1.232 m/s、IDM+MOBIL low-speed share +16.8 pp（95% 15.7–18.0）；targeted changes front/joint 全命中，rear 58/60 LimSim vs 60/60 IDM+MOBIL。**Table7 消融**：corridor ON/OFF intrusion response 5/5 vs 0/5，首次 overlap 无 vs 6.75s；leader-speed input Full/Isolated aligned events (E2E/rule) IDM 3,597/1,541 vs 2,130/170、Krauss 4,106/1,231 vs 3,927/841；collision-phase Split/Whole speed +0.0202 vs −0.1750 m/s、low-speed +0.85 vs +9.72 pp、stop +0.61 vs +8.93 pp；CWT LTF count −47 vs rate +123.07。局限：10 场景/5 路类/3 压力/2 纵向反应器+有限 7 车换道；反应式背景非完整多智能体；各策略输入/控制/候选选择不同，比较描述部署配置而非架构无关排名；无 CARLA0.9.16/B2D/fixed-rig/S5；paper-only 无公开 repo/archive 链接，部分输出未归档。**S7/S5 traffic-aware closed-loop evaluation watchlist**（非 planner/CARLA 环境/S7 fixed-rig/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。  

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Scene2Flow: Evaluating End-to-End Autonomous Driving Beyond the Ego Vehicle** |
| arXiv/状态 | **2612.24753v1**（2026-12-15；cs.RO 主类+cs.CV；27 页含补充；34 表格标题/21 图标题；paper **CC BY 4.0**；abs 无 venue/comments） |
| 作者/单位 | Yuanbiao Cao†、Siying Li†、Yujia Zhao、Tong Nie、Xiaocong Zhao、Jie Sun、Peng Hang、Jian Sun、Haotian Shi*（Tongji University；Hong Kong Polytechnic University） |
| 代码/数据 | **paper-only**：无代码/项目/archive URL；GitHub 检索 Scene2Flow 0 匹配（2026-12-16）；论文提 supplementary numerical archive + `supplement_code` 目录但无公开链接、未下载/未核验；无权重/数据；snapshot 4 元数据文件 |
| 依赖/运行 | HUGSIM 衍生 3DGS 仿真器；IDM/Krauss 0.25s；LimSim+IDM+MOBIL；UniAD/WA-JEPA/LTF/DiffusionDrive/OneVL；10 scenes/5 road classes/3 pressure/5 seeds/2 reactors=1,800 rollouts；未本地运行 |

---

## 2. 方法/结果（论文，未实测）

- **方法/协议**：见上（3DGS 闭环 + 异构策略适配 + 匹配身份/时间窗 + following/fleet/CWT/post-collision/lane-change 多尺度指标；300 rule runs 可信性审计 150/150 leader、0/55 oncoming、0/150 first-step strong braking/overlap、100/100 pressure contrast）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table3 rollout outcomes | 碰撞 rule 0/E2E 703/total 703；长时间停滞 5/0/5；其他非碰撞 295/797/1,092；total 300/1,500/1,800 | E2E 703/1500 碰撞；other 含 1,088 near-route-end +4 map-boundary terminations |
| Table4 fleet | rule accel RMS .1128±.0018、jerk RMS .1122±.0022、mean speed 2.3065±.0012、low-speed 1.41±.04%、stop 1.07±.05%；UniAD +.0191/+.0292/+.0278/+.80/+.64；WA-JEPA +.0152/+.0269/+.0312/+.91/+.59；LTF +.0755/+.1218/+.0063/+1.05/+.55；DiffusionDrive +.0666/+.1064/−.0059/+1.04/+.85；OneVL +.0532/+.0998/+.0414/+.45/+.41 | 单位 m/s²、m/s³、m/s、pp、pp；5-seed 95% t 区间 |
| Following/CWT | ego speed changes +25.80–75.01 pp；joint aligned response +2.50–11.66 pp IDM/+5.38–13.37 pp Krauss；osc candidates 146.24–229.78 vs rule 106.72 per 100 eff veh-min；2–4s power 全高；same-seed paired +22.98–148.87；LTF raw −47 vs rate +123.07 | 4/5 raw candidates 低于 rule 但归一化率全高；条件对齐 C=J/E 下降 |
| Table5 post-collision | UniAD 41/59.23/20.98/20.30；WA-JEPA 32/61.93/20.98/19.48；LTF 224/337.48/19.03/17.54；DiffusionDrive 191/274.47/20.84/19.39；OneVL 212/308.67/21.94/20.36 | n/exposure veh-min/B_low/B_stop veh-s per veh-min；700/703 共同 support |
| Table6 lane-change | LimSim/IDM+MOBIL Δspeed / Δjerk：UniAD −.028/−.029, +.024/+.072；WA-JEPA +.005/+.002, −.004/+.000；LTF +.006/+.004, −.018/+.003；DiffusionDrive −.024/−.021, +.049/+.066；OneVL −.021/−.005, +.037/+.084 | rear-change UniAD BG5 mean speed −0.934/−1.232 m/s；low-speed +16.8 pp (15.7–18.0) |
| Table7 ablations | corridor ON/OFF 5/5 vs 0/5 intrusion；overlap none vs 6.75s；Full/Isolated aligned IDM 3,597/1,541 vs 2,130/170、Krauss 4,106/1,231 vs 3,927/841；Split/Whole speed +.0202 vs −.1750 m/s、low-speed +.85 vs +9.72 pp、stop +.61 vs +8.93 pp；CWT LTF count −47 vs rate +123.07 | 匹配 support/phase/exposure 归一化对结论关键 |
| 局限/可用性 | 3DGS/10 scenes/5 road classes/2 reactors/5 policies；reactive background 非完整多智能体；异构适配器，描述部署配置非架构排名；paper-only 无公开 code/archive；部分输出未归档；非 CARLA0.9.16/B2D/fixed-rig/S5 | 无本地 3DGS/GPU/CARLA |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：arXiv abs/HTML/PDF 未给代码/项目/数据/archive URL；GitHub 检索 Scene2Flow 0 匹配（2026-12-16）；论文仅提 supplementary numerical archive 与 `supplement_code` 目录但未公开链接/未下载核验；snapshot 仅 4 元数据文件；`test_scene2flow_contract.py` 通过；paper **CC BY 4.0**；外部 HUGSIM/3DGS/LimSim/UniAD/WA-JEPA/LTF/DiffusionDrive/OneVL/PandaSet/nuScenes/AV2/WOD 条款独立；无权重/数据/本地运行。
2. **代码级边界**：无法 AST/运行/复现；1,800 rollouts、Table 3–7、CWT/burden 计算仅论文报告；论文自述部分 post-analysis/normalization outputs 未归档；无公开 benchmark harness 可用于 S7/S5 直接接入。
3. **边界**：仿真器为 3DGS/HUGSIM 衍生，不是 CARLA 0.9.16/B2D/fixed-rig6V；评估仅 10 场景/5 路类/2 纵向反应器+有限换道，非完整多智能体；5 策略原生输入/控制不同，比较描述 deployment configurations；未来工作扩展 connected road networks + 2D traffic simulator。

---

## 4. 对 S7/S5 的判断

**S7/S5：traffic-aware closed-loop evaluation watchlist，不是部署候选/教师。**
- 可借鉴：① 超越 ego 的 matched phase-aware 交通影响指标：following response E/J、fleet accel/jerk RMS/低速-停车、phase-wise CWT exposure-normalized 振荡、post-collision B_low/B_stop、corridor target selection；② 共同 support/身份/时间窗匹配与 collision-phase split/whole 消融，防止不同碰撞阶段混杂；③ 用 rule reference 对齐初始状态并做 300 rule runs 可信性审计；④ 指出 raw count 与 exposure-normalized rate 可反向（LTF −47 vs +123.07）及 heterogeneous adapters 不可作 architecture-independent ranking。
- 不可直接用于 S7/S5：非 CARLA0.9.16/B2D/fixed-rig6V/S5；非 planner/6×2/控制；3DGS 仿真器与数据集未释放，paper-only 无公开代码/archive；场景/反应器/策略有限；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_scene2flow_contract.py` 已运行通过（CPU-only 读 snapshot/论文/元数据，无代码/3DGS/GPU/CARLA/数据集）：

```text
OK: Scene2Flow paper-only metadata/license contract check (CPU only).
  arXiv 2612.24753v1 (2026-12-15, cs.RO/cs.CV, 27 pages incl supplement, 34 table captions/21 figure captions; CC BY 4.0; Tongji University/Hong Kong Polytechnic University; no venue)
  paper-only: no code/project/archive URL in abs/HTML/PDF; GitHub search Scene2Flow 0 on 2026-12-16; supplementary numerical archive/supplement_code mentioned but not linked/downloaded; snapshot 4 metadata files; no weights/data; no GPU/CARLA
  method: HUGSIM-derived 3DGS simulator + reactive IDM/Krauss background (0.25s) + LimSim/IDM+MOBIL lane-change supplement; UniAD/WA-JEPA/LTF/DiffusionDrive/OneVL vs rule ref; 10 scenes 5 road classes x3 pressure x2 reactors x5 seeds x(1+5)=1,800 rollouts; matched following response/fleet accel-jerk/phase-wise CWT speed oscillation/post-collision burden metrics
  results (paper): Table3 collisions rule0/E2E703/total703, extended standstill5, other non-collision295/797/1092; Table4 rule accel RMS0.1128±0.0018 jerk0.1122±0.0022 speed2.3065±0.0012 low-speed1.41% stop1.07%, paired diffs UniAD +.0191/+.0292/+.0278/+.80/+.64, LTF +.0755/+.1218/+.0063/+1.05/+.55, DiffusionDrive +.0666/+.1064/-.0059/+1.04/+.85, WA-JEPA +.0152/+.0269/+.0312/+.91/+.59, OneVL +.0532/+.0998/+.0414/+.45/+.41; follow joint response +2.50-11.66 IDM/+5.38-13.37 Krauss pp; Table5 post-collision B_low19.03-21.94/B_stop17.54-20.36 veh-s/veh-min; oscill candidates146.24-229.78 vs rule106.72 per100 veh-min; Table6 lane-change; Table7 corridor 5/5 vs0/5, CWT LTF count-47 vs rate+123.07
  caveats 3DGS simulator/10 scenes/5 road classes/2 reactors+limited lane-change/5 policies/reactive background not full multi-agent/heterogeneous adapters; no CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone/LEAD; paper-only no code; traffic-aware closed-loop evaluation watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/scene2flow/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.24753v1、cs.RO/cs.CV、27 页含补充/34 表格标题/21 图标题、CC BY4.0、作者/单位；
- 无代码/项目/archive 公开 URL，GitHub 检索 0，snapshot 4 元数据文件，无权重/数据；
- 方法/结果/消融/局限与无 CARLA0.9.16/B2D/fixed-rig/S5 边界。

### 没证明

- 3DGS/HUGSIM 闭环、1,800 rollouts、Table3–7/CWT/burden 指标复现、supplementary archive 可用、S7/S5 迁移、GPU 资源；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.24753>
- `repos/ad_models/scene2flow/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_scene2flow_contract.py`
