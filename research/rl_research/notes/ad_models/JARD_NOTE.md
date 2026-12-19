# JARD：联合对抗-反应扩散用于安全关键场景生成（GIST/P&S BigData Science Institute；nuPlan 上时间分块联合扩散，role-aware guidance 同时生成对抗动作与可行规避反应；384 held-out 场景 conflict 63.9%/evaded 49.6%、collision 3.43%、off-road 5.56%；IDM/DP 对物理可行 A 首次 at-fault 碰撞 20.3%/19.0%；DP 用 +1500 JARD 场景微调安全关键碰撞 23.2→21.0%；paper-only 无代码/权重/数据，arXiv nonexclusive-distrib 1.0；safety-critical scenario generation/planner stress-testing & fine-tuning watchlist）

更新：2026-12-17  
来源：arXiv **2612.01195v3**（v1 2026-12-01；v2 2026-12-04；v3 2026-12-07；cs.RO 主类+cs.LG；comments **32 页含附录/8 图/25 表**；无 journal ref；HTML 全文 **25 编号表/8 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；无 venue/journal ref）；作者 Sung-Hyun Kim、Hyeon-Chang Jeon、Yujin Kim（Gwangju Institute of Science and Technology, GIST）、Seung-Hun Lee（P&S BigData Science Institute, Daegu）、Kyung-Joong Kim（GIST，通讯）；**paper-only**：abs/HTML 无实现代码/项目 URL，GitHub 精确标题检索 0，无代码/权重/数据；snapshot 4 元数据文件；无 GPU/模型/闭环/CARLA 运行（**未实测**）。

结论先行：安全关键场景对评测/改进自动驾驶系统重要，但真实少见；现有生成方法强调对抗行为而未显式考虑对应规避反应，可能生成不需要规避或可无碰撞规避的交互。**JARD**：在指定 temporal chunks 内联合生成对抗 agent A 与反应 agent R 轨迹：① **时间分块联合扩散**（L=3）；② **role-aware sampling guidance**：对抗目标 `J_adv=J_threat+J_profile`（只移动 A；与 R 标称延续最小间隙2m/DRAC≤5m/s²/至少3m间隔；sudden brake 持续减速度1.2m/s²；cut-in 横向偏移/朝向/目标车道；crossing 加速范围/穿越点）；反应目标 `J_react=J_avoid,R+J_decel`（只移动 R；与 A 分离≥3m stop-grad；按 `r t Δt` 减速，r=1.6+0.17 v0）；场景引导 `J_scene=J_avoid+J_phys+J_lane`（所有车：3m 间距膨胀.5m、加速度4m/s²/横摆1rad/s/jerk8m/s³/运动学一致、车道朝向~73°）；违规 agent 再生成时加 `J_map`；③ **细化**：再生成违规 chunks（8 calls，≤2轮），运动学修正到有界车辆模型最接近轨迹，再生成违规 agents（16 calls，最多11轮，噪声 .1..1.0）；采样 32 interaction-block + 6×16 scene completion = 128 base denoising calls，选择性再生成后平均约208 calls；backbone Nexus DiT（4 blocks/hidden256/8维状态 x,y,sin/cos θ,vx,vy,length,width；v-prediction shifted-cosine）+ Perceiver map encoder（128 latents/256/2 blocks）；Nexus 在 nuPlan 535,071 training samples 上重训153 epochs，JARD 12 epochs。评测：nuPlan held-out 21-step（0.5s）场景，**384 total=128×sudden brake/cut-in/crossing**，t0≥3s、A/R 均被记录且运动、无时间重叠，3 seeds；指标 Conflict/Invalid、Evaded、Preventable/Unpreventable（3个 CCD 模型 FSM/CC-JP/RSS）、场景 collision/off-road（% vehicles）、W1 |a_lon|/jerk；基线 Nexus-CAT、CTG++、CCFM；闭环用 IDM 和 Diffusion Planner（DP）在2s接替 R 控制8s（其他车重放）；DP 微调 20k real +500/1000/1500 real 或 JARD，评测512 held-out 真实安全关键（297 brake/157 cut-in/58 crossing）+512 nominal ×3 seeds。结果（论文 HTML，未实测）：**Table 1（384场景）** JARD conflict **63.9±2.8%**（invalid 3.3），evaded **49.6±1.5%**，preventable **2.0±0.4%**，unpreventable **7.3±1.3%**，collision **3.43±0.20%**，off-road **5.56±0.22%**，W1 accel .05±.02 / jerk .14±.02；evaded/conflict=49.6/63.9≈**77.6%（约77%）**；最低 inter-agent collision；off-road 高于 CTG++/CCFM。基线：Nexus-CAT conflict 16.4（invalid 8.1）/evaded 1.8/preventable 9.9/unpreventable 2.6/collision 14.13/off-road 5.81/W1 1.01/3.93；CTG++ 98.4（1.3）/0.0/53.3/45.1/14.52/3.86/.08/.20；CCFM 28.0（40.2）/4.7/9.6/9.9/16.70/4.66/.07/.16；real-world logs conflict 6.8（.8）/evaded6.5/collision2.46/off-road1.11。**Table 2 消融**：same A-R random onset conflict45.6（A-R collision10.6）/evaded31.7；w/o J_adv 13.2/10.0；w/o J_react 60.9（A-R collision29.9）/27.4；sequential A→R 60.2（22.8）/31.2；one-shot 59.9（15.4）/39.8；L=1 60.6（16.0）/38.8（collision8.47/off-road11.01）；L=21 32.9（29.3）/3.2；full JARD 63.9（9.3）/49.6（collision3.43/off-road5.56）。附录细化阶段：conflict 36.3→37.2→59.1→63.9、evaded 19.9→19.2→43.0→49.6；运动学修正把物理限制违背47.0%→0.0%。**Planner stress**：JARD 对物理可行 A 产生最高 first at-fault 碰撞 **IDM 20.3% / DP 19.0%**；从 R 生成规避 onset 重启后 **32.4%/32.9%** 仍撞 feasible A（主要 Cut-in/Crossing，Sudden brake 少）。**Table 3 DP 微调**：baseline 安全关键 collision **23.2±0.2%**、off-road 5.2±0.2%、nominal collision5.3±0.6%/off-road6.5±0.1%；+500/+1000/+1500 real：安全关键 collision 23.8/23.6/23.6、off-road 4.9/5.1/5.1、nominal collision5.1/5.3/5.9；+500/+1000/+1500 JARD：安全关键 collision **23.0/21.6/21.0**、off-road 5.1/5.4/5.0、nominal collision 5.3/4.5/5.1、nominal off-road 7.1/6.2/6.6；+1500 JARD vs baseline p=0.021、vs +1500 real p=0.007（Bonferroni后仍显著），nominal 无统计显著差异。审计/边界/局限：**paper-only**，无实现代码/权重/数据/项目 URL，GitHub 精确标题检索0；`test_jard_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；外部 nuPlan/Nexus/CAT/CTG++/CCFM/FSM/CC-JP/RSS/IDM/Diffusion Planner 条款独立；局限：仅 nuPlan 开环3类交互（sudden brake/cut-in/crossing）与单一指定 A-R 对（未来扩展多交互/多反应 agent）；CCD 模型为近似可避免性判据；JARD off-road 5.56% 高于 CTG++/CCFM；planner 评测中其他车重放（仅 IDM/DP 控制 R）；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V+LiDAR/radar/S5 work-zone/LEAD；无本地 GPU/模型/闭环运行。**S7/S5：safety-critical scenario generation/planner stress-testing & fine-tuning watchlist**（可借鉴联合对抗-反应可行性生成、可行性/规避判据、生成场景微调；不是 S7 6V 部署模型或 S5 教师；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback、S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Joint Adversarial-Reactive Diffusion for Safety-Critical Scenario Generation** |
| arXiv/状态 | **2612.01195v3**（v1 2026-12-01；v2 2026-12-04；v3 2026-12-07；cs.RO/cs.LG；comments 32页含附录/8图/25表；no journal ref；HTML 25编号表/8图；PDF未下载；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Sung-Hyun Kim、Hyeon-Chang Jeon、Yujin Kim（GIST）；Seung-Hun Lee（P&S BigData Science Institute）；Kyung-Joong Kim（GIST，通讯） |
| 代码/许可 | **paper-only**：abs/HTML 无代码/项目 URL，精确标题 GitHub 检索 0；无代码/权重/数据；snapshot 4 元数据文件；无 LICENSE/仓库；paper arXiv nonexclusive-distrib 1.0 |
| 方法/评测 | 时间分块联合扩散+role-aware guidance J_adv/J_react+scene guidance+违规 chunk/agent 再生成+运动学修正；Nexus DiT+Perceiver；nuPlan 384 held-out（128×3 interaction）×3 seeds；Nexus-CAT/CTG++/CCFM 基线；IDM/DP 闭环与 DP 微调 |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法**：见上（时间分块 L=3 联合生成 A/R；J_adv/J_react/J_scene/J_map；细化128 base/≈208 calls；Nexus 153 epochs 重训 + JARD 12 epochs；nuPlan/CCD/IDM/DP 评测协议）。

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 1 生成质量（384场景） | JARD conflict 63.9±2.8%（invalid3.3）、evaded 49.6±1.5%、preventable 2.0±0.4%、unpreventable 7.3±1.3%、collision 3.43±0.20%、off-road 5.56±0.22%、W1 accel .05/jerk .14 | 约77.6% valid conflicts 成功规避；最低 collision；基线 Nexus-CAT16.4/1.8/14.13、CTG++98.4/0.0/14.52、CCFM28.0/4.7/16.70 |
| Table 2 结构化消融 | full JARD 63.9（A-R coll 9.3）/evaded49.6；same pair random onset45.6（10.6）/31.7；w/o J_adv13.2/10.0；w/o J_react60.9（29.9）/27.4；sequential60.2（22.8）/31.2；one-shot59.9（15.4）/39.8；L=1 60.6（16.0）/38.8（coll8.47/offroad11.01）；L=21 32.9（29.3）/3.2 | 附录细化 conflict36.3→37.2→59.1→63.9、evaded19.9→19.2→43.0→49.6；运动学修正物理违规47.0→0% |
| Planner stress | IDM 20.3%、DP 19.0% 对物理可行 A 的 first at-fault 碰撞最高；从 R 规避 onset 重启 32.4%/32.9%（主要 Cut-in/Crossing） | 说明生成交互暴露 planner 对可行对抗动作失败 |
| Table 3 DP 微调 | 20k real 安全关键 collision 23.2±0.2%→+1500 JARD **21.0±0.8%**（+500/1000:23.0/21.6）；+1500 real 23.6±0.2%；off-road 5.2→5.0；nominal collision 5.3→5.1；p=0.021 vs baseline、p=0.007 vs +1500 real；nominal 无显著变化 | +1000/+1500 JARD 更好，但 nominal off-road 6.5→6.6/7.1 |
| 局限/许可 | 仅nuPlan 3交互/单一A-R对；无代码/权重/数据；CCD近似；off-road高于CTG++/CCFM；无CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；paper arXiv nonexclusive-distrib 1.0 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：**paper-only**；abs/HTML 无实现代码/项目 URL（仅 arXiv 反馈/LaTeXML 链接），GitHub 精确标题仓库检索0；无代码/权重/数据/仓库 LICENSE；snapshot 4 元数据文件；`test_jard_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；外部 nuPlan/Nexus/CAT/CTG++/CCFM/FSM/CC-JP/RSS/IDM/Diffusion Planner 条款独立；无本地 GPU/模型/闭环运行。
2. **边界**：安全关键场景生成器（nuPlan 开环场景，sudden brake/cut-in/crossing），不是 planner/环境/CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 模型；无 S5 runtime 场景语义/教师。
3. **局限**：3类预设交互/单一对抗-反应对；nuPlan-only；CCD 模型为可避免性近似；off-road 高于部分基线；无公开代码/权重/数据；无 CARLA 闭环。

---

## 4. 对 S7/S5 的判断

**S7/S5：safety-critical scenario generation / planner stress-testing & fine-tuning watchlist，不是部署候选/教师。**
- 可借鉴：① 联合生成 adversarial maneuver 与 physically feasible reactive evasion（而不是只生成不可避开或无需反应的对抗轨迹），可用于 S7/S5 安全关键场景挖掘/压力测试与安全后训练数据；② role-aware guidance + temporal chunk + 违规 chunk/agent 再生成/运动学修正，保证交互性与场景质量；③ 用 FSM/CC-JP/RSS 三类 CCD 近似判据区分 preventable/unpreventable，用 IDM/DP 闭环暴露 planner 失败；④ +1500 JARD 微调把 held-out 真实安全关键碰撞 23.2→21.0%，且 nominal 无显著退化，支持合成安全场景微调价值。
- 不可直接用于 S7/S5：paper-only 无代码/权重/数据；只覆盖 nuPlan 开环 3 类交互/single A-R pair，无 S5 施工区/ConstructionObstacle/InvadingTurn/active_scenarios 语义；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V+LiDAR/radar/LEAD；无本地 GPU/模型/闭环运行；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_jard_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML 元数据，无实现代码/权重/数据/GPU/模型/闭环/CARLA）：

```text
OK: JARD paper/HTML metadata/license contract check (CPU only).
  arXiv 2612.01195v3 (v1 2026-12-01/v2 2026-12-04/v3 2026-12-07; cs.RO/cs.LG; comments 32 pages incl appendices, 8 figures, 25 tables; no journal ref; HTML 25 numbered tables/8 figures; PDF not downloaded; paper arXiv nonexclusive-distrib 1.0; GIST + P&S BigData Science Institute; 5 authors)
  paper-only: no implementation/project URL in abs/HTML; exact-title GitHub repository search 0; snapshot 4 metadata files; no code/weights/data; no GPU/model/closed-loop/CARLA run
  method: temporal chunk joint adversarial-reactive diffusion on nuPlan; role-aware guidance J_adv (A only)/J_react (R only), scene guidance J_avoid+J_phys+J_lane; violating chunks/agents regeneration + kinematic correction (128 base denoising calls, ~208 avg); Nexus DiT 4 blocks hidden256 + Perceiver map encoder; 384 held-out scenes (128 each sudden brake/cut-in/crossing) x3 seeds
  results (paper HTML, 未实测): Table1 JARD conflict 63.9±2.8% (invalid3.3), evaded49.6±1.5%, preventable2.0±0.4%, unpreventable7.3±1.3%, collision3.43±0.20%, off-road5.56±0.22%, W1 accel.05/jerk.14 vs Nexus-CAT conflict16.4/evaded1.8/collision14.13, CTG++98.4/0.0/14.52, CCFM28.0/4.7/16.70; evaded/conflict≈77.6%; Table2 ablation; IDM/DP first at-fault feasible-A collisions20.3%/19.0% (matched onset32.4%/32.9%); DP fine-tune +1500 JARD safety-critical collision23.2→21.0% vs23.6% +1500 real (p=.021/.007; nominal no significant change)
  caveats: nuPlan-only 3 interaction types/single A-R pair; no code/weights/data; CCD models approximate; off-road rate higher than CTG++/CCFM; no CARLA0.9.16/B2D0.0.4/fixed-rig6V+LiDAR/radar/S5/LEAD; safety-critical scenario generation/planner stress-testing/fine-tuning watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/jard/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.01195v3、cs.RO/cs.LG、v1 2026-12-01/v3 2026-12-07、comments 32页/8图/25表、HTML 25编号表/8图、PDF未下载、paper arXiv nonexclusive-distrib 1.0、GIST/P&S BigData 5作者；
- 无代码/项目 URL、精确标题 GitHub 检索0、snapshot 4 元数据文件、无权重/数据；
- 方法/Table 1–25 关键结果/局限；`test_jard_contract.py` 通过；未实测。

### 没证明

- 实现代码/权重/数据、384/512 场景生成复现、Table 1–25 数值复现、IDM/DP 闭环与 DP 微调复现、CARLA/S7/S5/LEAD 迁移。**未实测**。
