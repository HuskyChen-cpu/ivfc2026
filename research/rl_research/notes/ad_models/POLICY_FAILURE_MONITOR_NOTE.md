# Policy-Conditioned Future-Failure Monitoring：策略条件化 VRU 短时失败监控（UFPE Voxar Labs，ScenarioNet/MetaDrive 离线分析；paper-only；VRU safety-monitoring watchlist）

更新：2026-12-16  
来源：arXiv **2612.24487v1**（2026-12-15；cs.RO 主类 + cs.LG；PDF **11 页/6 表/5 图**；paper **arXiv nonexclusive-distrib 1.0**（abs）；PDF 另含 IEEE 投稿版权转移提示与 **CC BY 4.0** 页脚声明；abs 无 venue/comments）；作者 Willams de Lima Costa（通讯）、João Marcelo Xavier Natário Teixeira、Veronica Teichrieb（Voxar Labs, Center for Informatics, Federal University of Pernambuco, Recife, PE, Brazil）；**paper-only**：abs/HTML/PDF 无代码/数据/项目 URL；GitHub 检索 Policy-Conditioned Future-Failure Monitoring **0 匹配**（2026-12-16）；无权重/数据；snapshot 仅 4 元数据文件；无 ScenarioNet/MetaDrive/GPU/CARLA 本地运行（**未实测**）。  
结论先行：该文是**离线、策略条件化（policy-conditioned）的短时失败/碰撞风险监控分析**（非 planner/CARLA 环境）：在 **ScenarioNet VRU 交互场景**（500 个选中场景，经 **MetaDrive ScenarioEnv** 执行；491 来自 Waymo Open Motion Dataset、9 来自 nuScenes mini）下，对 5 个策略 rollout：Tracking controller（纯跟踪 + PID 跟随日志参考轨迹）、**BC-Ref**（参考条件行为克隆：基础 161-d 观测 + 前视几何/距离航向误差/目标速度/速度误差/曲率/路线进度；作为主监控策略）、BC-Default（基础 MLP BC）、SAC-250k、CrossQ-250k（各 250k 步 procedural MetaDrive RL，用于跨策略标签分析）；动作接口 ScenarioEnv 连续 steering/longitudinal `[-1,1]^2`，约 0.1s 控制步，监控窗口 **H=30 steps ≈3.0s**（current-inclusive）。标签（Table1）：**Future failure-30**（窗口内 crash 或 out-of-road）、**Future crash-30**（窗口内 crash）、Composite VRU-risk-30（near-VRU/low-TTC/crash/out-of-road）；step-level 正例率 0.110/0.108/0.291。特征组（仅 current-step，排除 future/outcome/scenario-policy ID/reward/termination）：Distance/TTC（最近 VRU 距离+近似 TTC，学习基线）、Surrogate-kinematics（+相对速度/ego 速度）、Context-only（route completion、ego heading、active objects、最近 object/vehicle 距离；移除显式 VRU 距离/TTC/相对速度）、**Full-context**（ego speed、route completion、最近 object/vehicle 距离、pedestrian/cyclist/VRU 距离、近似相对速度、近似 TTC）；均训练 gradient-boosted decision-tree monitor。评测：validation-selected thresholds、matched alert budgets 0.20/0.25、scenario-level bootstrap、event recall/lead time、共享场景跨策略标签变化（label-change/Jaccard/Spearman）、以及固定制动诊断（alert→generic braking）。结果（论文，未实测）：**Table2 rollout episode** Arrival/Out-of-road/Crash/Route comp.：Tracking 500 .866/.034/.030/.679；BC-Ref 500 .866/.030/.026/.687；BC-Default 200 .650/.295/.100/.652；SAC-250k 200 .195/.510/.090/.127；CrossQ-250k 200 .180/.295/.090/.171。**Table3 监控性能 AUPRC/AUROC/F1/Brier/Precision/Recall/Alert rate/Event recall/Mean lead**：Future failure-30 **Full-context .498/.831/.487/.055/.433/.556/.100/.929/11.308** vs Distance/TTC .244/.608/.206/.070/.139/.400/.224/.929/19.077、Surrogate .383/.800/.376/.061/.277/.586/.164/.929/21.000、Context-only .489/.841/.418/.055/.324/.588/.141/.929/9.154；Future crash-30 **Full .485/.832/.507/.055/.496/.519/.081/1.000/6.692** vs Distance/TTC .244/.605/.204/.069/.136/.404/.230/1.000/18.538、Surrogate .380/.797/.393/.061/.306/.549/.139/1.000/17.615、Context-only .474/.846/.423/.055/.352/.531/.117/1.000/7.154；Composite VRU-risk-30 Full .782/.835/.692/.120/.736/.653/.252/.967/16.845 vs Distance/TTC .755/.797/.667/.127/.707/.631/.254/.983/24.542。**Table4 Full−Distance/TTC 差值**：failure ΔAUPRC .255/ΔAUROC .223/ΔF1 .280/ΔBrier −.015/ΔPrecision .294/ΔRecall .156/ΔEvent recall .000/ΔMean lead −4.615；crash .241/.227/.304/−.015/.360/.115/.000/−4.769；composite .027/.037/.025/−.007/.029/.022/−.017/−12.149（摘要四舍五入 +0.2545 failure/+0.2407 crash AUPRC、20% alert-budget recall +0.2547/+0.2809）。**Table5 matched alert budget**：target .20 Future failure-30 Full Prec .348/Rec .627/F1 .448/test alert .140/event .929/lead 13.000 vs Distance/TTC .152/.373/.216/.190/.929/17.615；Future crash-30 Full .351/.637/.452/.140/1.000/13.077 vs .149/.356/.210/.185/1.000/17.846；target .25 failure Full .280/.665/.394/.184/.929/13.769 vs .138/.400/.206/.224/.929/19.077；crash Full .281/.670/.396/.184/1.000/13.769 vs .136/.404/.204/.229/1.000/18.538。**Table6 跨策略共享场景标签**（shared scenarios/positive rate A/B/label change/Jaccard/Spearman）：Future failure-30 BC-Ref vs BC-Default 200/.240/.575/**.465**/.273/.199；Future crash-30 200/.240/.405/**.305**/.358/.379；failure Tracking vs BC-Ref 500/.190/.198/.020/.902/.940；crash 500/.188/.194/.018/.910/.951；failure Tracking vs BC-Default 200/.235/.575/.450/.286/.227；crash 200/.235/.405/.290/.376/.409。**制动诊断**：no-gate arrival .860、mean route completion .753；best-F1 braking gate 降至 **.350/.625**，高 recall 阈值更差，说明 offline monitor 不直接等于有效控制响应。局限：仅离线监控、不选动作；标签稀疏、scenario-level bootstrap 区间非一致不重叠；30-step current-inclusive 窗口与 context-only 的 route-progress 相位线索；较弱 RL 策略只是迁移诊断；基线未覆盖 online safe-RL/runtime assurance；仅 500 个 ScenarioNet/MetaDrive VRU 场景、无真实世界日志；无代码/权重/数据；非 CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone/LEAD。**S7/S5 VRU 安全监控/策略条件化评测 watchlist**（scenario-policy 风险标签、full-context vs learned Distance/TTC、matched-budget/event recall/lead-time、跨策略标签变化、offline alert ≠ intervention；非 S7 fixed-rig 可部署/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。  

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Policy-Conditioned Future-Failure Monitoring for Learned Driving Policies in Vulnerable Road User Interactions** |
| arXiv/状态 | **2612.24487v1**（2026-12-15；cs.RO/cs.LG；11 页/6 表/5 图；paper arXiv nonexclusive-distrib 1.0；PDF 含 IEEE 投稿版权转移提示 + CC BY4.0 页脚；无 venue/comments） |
| 作者/单位 | Willams de Lima Costa（通讯）、João Marcelo Xavier Natário Teixeira、Veronica Teichrieb（Voxar Labs, Center for Informatics, Federal University of Pernambuco, Recife, PE, Brazil） |
| 代码/数据 | **paper-only**：无代码/数据/项目 URL；GitHub 检索 0 匹配（2026-12-16）；无权重/数据；snapshot 4 元数据文件；外部 ScenarioNet/MetaDrive/Waymo Open Motion Dataset/nuScenes mini 条款独立 |
| 运行/数据 | ScenarioNet VRU 500 场景（491 Waymo Open Motion + 9 nuScenes mini）在 MetaDrive 执行；161-d 观测/连续动作 `[-1,1]^2`/~0.1s；gradient-boosted tree monitors；无本地 ScenarioNet/MetaDrive/GPU/CARLA |

---

## 2. 方法/结果（论文，未实测）

- **方法/协议**：见上（policy-conditioned rollout 标签 H=30 steps；4 特征组；5 策略；validation-selected thresholds/matched budgets/bootstrap/event metrics/跨策略/制动诊断）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table2 rollout episode | Tracking500 .866/.034/.030/.679；BC-Ref500 .866/.030/.026/.687；BC-Default200 .650/.295/.100/.652；SAC-250k200 .195/.510/.090/.127；CrossQ-250k200 .180/.295/.090/.171 | Arrival/Out-of-road/Crash/Route comp. |
| Table3 Future failure-30 | Full .498/.831/.487/.055/.433/.556/.100/.929/11.308 vs Distance/TTC .244/.608/.206/.070/.139/.400/.224/.929/19.077；Surrogate .383/.800/.376；Context-only .489/.841/.418 | AUPRC/AUROC/F1/Brier/Prec/Rec/Alert/EventRecall/MeanLead |
| Table3 Future crash-30 / composite | crash Full .485/.832/.507/.055/.496/.519/.081/1.000/6.692 vs Distance/TTC .244/.605/.204/.069/.136/.404/.230/1.000/18.538；composite Full .782/.835/.692 vs .755/.797/.667 | Full context 主要在 failure/crash 领先 |
| Table4/5 差值/预算 | ΔAUPRC failure .255/crash .241；20% budget Full recall .627/.637 vs .373/.356；25% .665/.670 vs .400/.404；Δmean lead −4.6s/−4.8s（full 更晚告警） | 摘要 +0.2545/+0.2407 AUPRC、+0.2547/+0.2809 recall |
| Table6 跨策略标签/制动 | BC-Ref vs BC-Default 200 shared failure label change .465/Jaccard .273/Spearman .199；crash .305/.358/.379；Tracking vs BC-Ref .020/.018；制动 no-gate arrival .860/route .753 → best-F1 .350/.625 | 同场景风险标签依赖策略；离线告警不等于可部署控制 |
| 局限/可用性 | 离线监控不选动作；标签稀疏/bootstrap 非一致显著；context-only 含 route progress；较弱 RL 仅诊断；无在线安全 RL/runtime assurance；500 VRU 场景；无代码/权重/数据；非 CARLA0.9.16/B2D/fixed-rig/S5 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：arXiv abs/HTML/PDF 无代码/数据/项目 URL；GitHub 检索标题/Policy-Conditioned Future-Failure Monitoring 0 匹配（2026-12-16）；snapshot 仅 4 元数据文件；`test_policy_failure_monitor_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0，PDF 另有 IEEE 投稿版权提示和 CC BY 4.0 页脚；外部 ScenarioNet/MetaDrive/Waymo/nuScenes 条款独立；无权重/数据/本地运行。
2. **代码级边界**：无法 AST/运行/复现；Table2–6 与制动诊断仅论文报告；未发布策略 checkpoints/rollout logs/监控模型；无法直接接入 S7/S5 评测或在线安全过滤。
3. **边界**：离线安全监控/evaluation 方法，非 planner/控制/CARLA0.9.16/B2D/fixed-rig6V/S5；ScenarioNet/MetaDrive VRU 场景（500，其中 491 Waymo Open Motion、9 nuScenes mini）；离线 monitor 输出风险分数，不提供动作/控制响应；论文自述制动诊断大幅降 arrival/route completion。

---

## 4. 对 S7/S5 的判断

**S7/S5：VRU safety-monitoring/policy-conditioned evaluation watchlist，不是部署候选/教师。**
- 可借鉴：① 将风险标签绑定 scenario–policy pair 而非固定 scenario（BC-Ref vs BC-Default 标签变化 46.5%/30.5%）；② Full-context vs learned Distance/TTC monitor 的严格对比与 feature ablations（Context-only 仍强但含 route progress）；③ matched alert budget（20%/25%）+ event recall/mean lead time + scenario-level bootstrap；④ 制动诊断说明监控告警不等于有效控制，需单独 control-aware planner/safety filter/runtime assurance；⑤ 离线监控的稀疏标签/非显著区间/较弱 RL 策略仅作迁移诊断等 caveat。
- 不可直接用于 S7/S5：仅 ScenarioNet/MetaDrive 离线分析，无 planner/动作/6×2/CARLA0.9.16 闭环/fixed-rig6V/S5；无代码/权重/数据；VRU 场景 500 个；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_policy_failure_monitor_contract.py` 已运行通过（CPU-only 读 snapshot/论文/元数据，无代码/ScenarioNet/MetaDrive/GPU/CARLA/数据）：

```text
OK: Policy-Conditioned Future-Failure Monitoring paper-only metadata/license contract check (CPU only).
  arXiv 2612.24487v1 (2026-12-15, cs.RO/cs.LG, 11 pages/6 tables/5 figures; arXiv nonexclusive-distrib 1.0 + PDF IEEE submission/CC BY 4.0 notices; Voxar Labs/UFPE; no venue)
  paper-only: no code/data/project URL in abs/HTML/PDF; GitHub search 0 on 2026-12-16; snapshot 4 metadata files; no weights/data; no GPU/CARLA
  method: offline policy-conditioned short-horizon failure monitoring in ScenarioNet VRU interactions executed in MetaDrive; 500 scenarios (491 Waymo Open Motion+9 nuScenes mini); policies Tracking/BC-Ref/BC-Default/SAC-250k/CrossQ-250k; H=30 steps (~3s) labels Future failure-30/Future crash-30/Composite VRU-risk-30; Distance/TTC, surrogate kinematics, context-only, full-context gradient-boosted tree monitors
  results (paper): Table2 episodes Tracking500 .866/.034/.030/.679, BC-Ref500 .866/.030/.026/.687, BC-Default200 .650/.295/.100/.652; Table3 Future failure-30 full AUPRC.498/AUROC.831/F1.487/Brier.055/Prec.433/Rec.556/alert.100/event.929/lead11.308 vs Distance/TTC .244/.608/.206/.070/.139/.400/.224/.929/19.077; Future crash-30 full .485/.832/.507/.055/.496/.519/.081/1.000/6.692 vs .244/.605/.204/.069/.136/.404/.230/1.000/18.538; composite full .782/.835/.692 vs .755/.797/.667; Table4 ΔAUPRC .255/.241; Table5 20% budget full recall .627/.637 vs .373/.356; Table6 BC-Ref vs BC-Default label change .465/.305, Jaccard .273/.358, Spearman .199/.379; Tracking vs BC-Ref .020/.018; braking diagnostic arrival .860->.350 route .753->.625
  caveats offline monitoring only/no actions, sparse labels/non-uniform bootstrap intervals, context-only route-progress cues, weaker RL transfer diagnostics, ScenarioNet/MetaDrive only, no code/weights/data, not CARLA0.9.16/B2D/fixed-rig6V/S5; VRU safety-monitoring/policy-conditioned evaluation watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/policy_failure_monitor/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.24487v1、cs.RO/cs.LG、11 页/6 表/5 图、arXiv nonexclusive + PDF IEEE/CC BY 4.0 提示、作者/单位；
- 无代码/数据/项目 URL，GitHub 检索 0，snapshot 4 元数据文件，无权重/数据；
- 方法/结果/消融/跨策略/制动诊断/局限与无 CARLA0.9.16/B2D/fixed-rig/S5 边界。

### 没证明

- ScenarioNet/MetaDrive rollouts、monitor 训练/评估、Table2–6 复现、策略 checkpoint/代码可用性、在线安全过滤、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.24487>
- `repos/ad_models/policy_failure_monitor/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_policy_failure_monitor_contract.py`
