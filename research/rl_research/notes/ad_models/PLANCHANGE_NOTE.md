# PlanChange / AARI：CARLA 0.9.16 计划条件反应匹配干预协议（AARI 响应恢复 43–58% vs 控制 ≤14%、IDM 33%、AUROC 0.950；paper-only，code/protocol/data 未发布；无 6V/radar/S5，reactive-agent 评测 watchlist）

更新：2026-12-16  
来源：arXiv **2612.05887v1**（2026-12-03，19 页/9 图；cs.CV 主类，交叉 cs.LG/cs.RO；paper **CC BY 4.0**；Preprint 无 venue/录用声明）、论文 PDF/abs 审计。**paper-only：论文写明 “Code, protocol, and data will be released”，但 arXiv abs/PDF 未发现 repo/链接；GitHub 标题/AARI/matched interventions CARLA 检索 0 匹配（2026-12-16）**；未下载权重/数据；无本地 GPU/CARLA/nuPlan 运行；全部结果为论文报告（**未实测**）。  
结论先行：论文指出交互式规划器查询 plan-conditioned 运动预测器，但驾驶日志中每个状态只在单一 ego plan 下被观测；固定训练预算下这种监督使带 plan pathway 的预测器几乎无视 plan（在 held-out CARLA 场景，即使同时训练两种 plan 已实现 futures 的等预算控制也只恢复 ≤14% 响应）。作者提出 **matched interventions**：从同一 CARLA 0.9.16 初始状态执行两个 ego plan（**A/A_repeat/B/B_repeat** 四分支），因仿真交通即使无扰动也会离散切换（60 次执行 plan A：47 次 bit-identical、10 次毫米级偏差、3 次跳到替代未来；重复门控丢弃不稳定组），用重复差异作为噪声基线，标注 **responsive / low-response / uncertain**；并训练 **Action–Agent Relational Injection（AARI）**：在冻结的 ReactSim-Bench **MTR**（~65.8M；64 motion queries/6 decoder layers/NMS 6 modes）上加入 **0.52M** 可训练 plan pathway——8s ego plan 每 0.5s 重采样为 **16 tokens**（x,y,sinψ,cosψ,vx,vy,t；7→64→64 MLP tanh，表达在各 target-agent 坐标系），agent query 由冻结 256-d encoder feature + 7-d last state + 256-d mean map feature 组成，经 action–agent attention 读 plan tokens、agent–agent attention（含 null slot），再由每层 query injector 残差注入全部 6 个 decoder layer（heads 冻结；初始化精确复现 MTR）；损失为 L_fact(A)+L_fact(B)+L_fact(nuPlan)+λ_resp L_resp（两概率加权均值预测之差）+λ_anc L_anc（候选轨迹级向实现响应位移）+λ_low L_low（low-response MMD）+λ_prior L_prior（nuPlan 上对 MTR 的 MMD），各系数使初始梯度范数为 L_fact 的 1/10。CARLA 0.9.16 数据（同步 0.05s step、0.01s 物理子步最多 10、无渲染；1 ego+4 个 Traffic Manager 周围车；1.1s 历史 11 帧+8s 未来 80 帧 @10Hz；plan A 保车道，plan B 右变道或目标减速 4m/s（following）/2m/s（intersection））：训练 Town10HD/Town01/Town04 **393 groups**（153 lane-change/124 following/116 intersection；351 new+42 Town10HD），验证 65（56 new+9 Town10HD）；**test1 未见 Town03+Town05 84 groups（131 responsive/202 low-response/3 uncertain agents）**；**test2 未见 Town06+Town07 68 groups（159 responsive/113 low-response/0 uncertain）**（test2 完全 held out 于开发；Town07 无合格变道 cluster；首轮采集 attempts/admitted 694/491，test2 102/68）。结果（论文，未复现）：test2 上 **AARI RE 1.111m / skill 57.6% / top 40.2% / AUROC 0.950 / LFC 0.100m / coverage 66.9%**，test1 skill 43.2%，nuPlan factual minADE6 0.787m；MTR null RE 2.622m/skill 0/AUROC 0.500/cov 37.1%；IDM RE 1.760m/skill 32.8%/top 32.8%/AUROC 0.688/LFC 0.070；AARI w/o paired RE 2.540m/skill 3.1%/AUROC 0.544；AARI-mean paired RE 1.223m/skill 53.4%/top −0.8%/AUROC 0.927/cov 46.1%；Pooled-mean paired RE 1.351m/skill 48.5%/top −12.2%/AUROC 0.931/test1 36.8%；事实-only 控制 open-loop 至多恢复 ≤14%；配对监督相对等预算控制在未见城镇减少响应误差 **42%（test1）/56%（test2）**，恢复 **43–58%** 响应（vs 控制 ≤14%、IDM 32.8%）；单 plan 随机化 2.5× executions（6000 updates）仍只 35.1%（0.8× 13.7%）；闭环重预测 MTR 30.5%、AARI-mean w/o paired 28.1%（low-response agent 两 rollout 间漂移 0.51/1.15m vs 配对 0.10–0.14m；配对模型闭环重预测 skill 降至 −21.1%）；**未见 plan**（从 test2 states 每类执行两个新 plan：following 2/6m/s、intersection 1/3m/s、左变道、右变道延后 1s；136 groups/115 admitted）：不重训 AARI 恢复 **43.5%** vs 控制 1.5%、IDM 31.3%（top mode 26.5% 低于 IDM 31.3%）；**跨控制器迁移**（test1 场景 unseen conservative/aggressive Traffic Manager 设置）：AARI 排序 AUROC 0.878/0.797 vs 默认 0.875，但预测幅值不迁移（保守跟车实际 ego 刹车变化 1.15m 而 AARI 预测 3.12m；overall skill **−34.6%** conservative、**23.2%** aggressive）；**nuPlan IDM matched interventions**（332 train groups/145 logs；150 test groups/64 other logs；plan A 重放日志 ego、plan B 0.5s 后刹停）：responsive RE 4.37→3.60m（ΔRE −0.77m，95% CI [−0.97,−0.60]），恢复 16.2% vs 控制 −1.8%，AUROC 0.835 vs 0.649；later-log 120 groups ΔRE −0.68m [−0.93,−0.47]；但 factual minADE6 退化到 1.36m vs 控制 1.22m/MTR 2.30m，coverage 48.0% vs 49.4%；标签噪声：每 plan 10 次扰动执行平均只改变标签 0.01m；被 repeat gate 拒的 22 组上 AARI 仍恢复 40.8%/66.3% vs 控制 ≤8.4%；26–33% responsive agents 在 10 次扰动执行中至少切换一次。**审计/边界**：**code/protocol/data 均未发布**（仅“will be released”，GitHub 检索 0）；无 AARI/MTR 权重下载；单 CARLA 0.9.16 **无渲染 state/actor/Traffic Manager oracle** 仿真（无相机/LiDAR/radar）；1 ego+4 周围车、3 类交互、7 towns；跨 unseen controller 幅值不迁移、闭环重预测可伤害配对模型（−21.1%）、repeat gate 丢弃组、Town07 限制、nuPlan factual minADE6 退化；依赖 ReactSim-Bench MTR checkpoint/nuPlan；**非 S7 fixed-rig 6V+radar/LiDAR、非 planner/controller、无 S5 work-zone/教师**；**CARLA 0.9.16 reactive-agent 反事实评测协议 watchlist**（对 S7/S5 interactive planner/world model 的 reactive traffic/plan-conditioned 预测评测有方法参考），不改 S7 6V 顺序/SafeDriveVLA fallback。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **What Does My Plan Change? Learning Plan-Conditioned Agent Responses from Matched Interventions** |
| arXiv/状态 | **2612.05887v1**（2026-12-03；19 页/9 图；cs.CV 主类，交叉 cs.LG/cs.RO）；paper **CC BY 4.0**；Preprint 无 venue/录用声明 |
| 作者/单位 | Changjie Liu、Zhuolin Liu、Haobo Zhang、Nan Li*（同济大学汽车与能源工程学院）、Hong Chen（同济大学电子与信息工程学院）；* 通讯 |
| 代码/数据 | **paper-only：code/protocol/data 论文称 “will be released”，但 arXiv abs/PDF 无 repo/链接，GitHub 检索 0 匹配（2026-12-16）**；无 commit/LICENSE/checkpoint；无本地运行/下载 |
| 许可 | 论文 **CC BY 4.0**；无代码/协议/数据许可可审计；CARLA 0.9.16、ReactSim-Bench MTR、nuPlan 等上游条款独立 |

---

## 2. 协议/方法/结果

- **CARLA 0.9.16 matched interventions**：同步 0.05s step、物理子步 0.01s 最多 10、无渲染；1 ego+4 Traffic Manager 周围车；录制 1.1s 历史（11 帧）+8s 未来（80 帧）@10Hz；plan A 保车道，plan B 右变道或降目标速度 4m/s（following）/2m/s（intersection）；每 group 从同状态执行 A/A_repeat/B/B_repeat 四分支（world reload、TM seed 设置、固定 spawn 顺序、30 warm-up ticks）。
- **Repeat gate/labels**：历史一致、plan 可行/跟踪误差、A/B ego 轨迹差≥0.5m 且变道实际执行、无碰撞；四车/80 帧重复对最大 3D 位置偏差≤0.1m、95 分位≤0.03m、最大速度偏差≤0.1m/s。s_ip=RMS 重复位置/速度差；d_ip/d_iv=RMS A/B 差；responsive：d_ip>max(0.1m,5s_ip) 或 d_iv>max(0.1m/s,5s_iv)；low-response：d_ip≤max(0.02m,2s_ip) 且 d_iv≤max(0.02m/s,2s_iv)；其余 uncertain 不计分。
- **数据**：train Town10HD/Town01/Town04 393 groups（153 lane-change/124 following/116 intersection；351 new+42 Town10HD），val 65（56+9）；test1 Town03+Town05 84 groups（131 responsive/202 low/3 uncertain）；test2 Town06+Town07 68 groups（159 responsive/113 low/0 uncertain）；test2 held out 于全部开发；Town07 无合格变道 cluster；首轮 694/491 attempts/admitted，test2 102/68。
- **AARI**：冻结 ReactSim-Bench MTR（~65.8M；64 queries/6 decoder/NMS 6 modes）+0.52M pathway；8s plan@0.5s→16 tokens（x,y,sinψ,cosψ,vx,vy,t；7→64→64 MLP tanh，target-agent 坐标系）；agent query=冻结 256-d encoder feature+7-d last state+256-d mean map feature；action–agent attention、agent–agent attention（null slot）、每层 query injector 残差注入 6 decoder layers，heads 冻结。损失 L_fact(A)+L_fact(B)+L_fact(nuPlan)+λ_resp L_resp+λ_anc L_anc+λ_low L_low+λ_prior L_prior；初始化梯度范数各为 L_fact 1/10。Pooled/Relational 7380 updates；后续 3000 updates；每 update 一个 CARLA group（两 plan）+一个 nuPlan state；AdamW lr1e-4/wd0.01；3 seeds；单 RTX 4090；AARI 3000 updates 77–107min；主比较用 test2。
- **指标**：response error RE（responsive agent，m）；skill=1−RE/RE_null（null 预测零响应，预训练 plan-blind MTR 即 null）；top-mode skill；responsive vs low-response AUROC；low-response false change LFC（m）；coverage=mode 在 plan-B endpoint 2m 内比例；nuPlan moving-agent minADE6；非 ADE/comfort/goal 主指标。
- **结果（论文，未复现）**：

| 设置 | 结果 | 对照 |
|---|---|---|
| CARLA test2（Table1） | **AARI RE1.111m/skill57.6%/top40.2%/AUROC0.950/LFC0.100m/cov66.9%**；test1 skill43.2%；nuPlan minADE6 0.787m | MTR null RE2.622/0/AUROC.500/cov37.1；IDM RE1.760/32.8/top32.8/AUROC.688/LFC.070；AARI w/o paired RE2.540/3.1/AUROC.544；AARI-mean paired RE1.223/53.4/top−0.8/AUROC.927/cov46.1；Pooled-mean RE1.351/48.5/top−12.2/AUROC.931/test1 36.8 |
| 总览 | 配对监督降响应误差 **42%（test1）/56%（test2）**；恢复 **43–58%** 响应 | 事实-only 控制 open-loop≤14%；IDM32.8%；单 plan 随机 2.5× executions 35.1%（0.8× 13.7%）；闭环重预测 MTR30.5%、AARI-mean w/o paired28.1%（LFC0.51/1.15m；配对模型 skill −21.1%） |
| 未见 plan | 136 groups/115 admitted；不重训 AARI 恢复 **43.5%** | 控制1.5%、IDM31.3%；top mode 26.5% |
| 跨控制器 | AUROC 0.878/0.797 conservative/aggressive vs 默认 0.875；skill **−34.6%/23.2%** | 幅值不迁移：保守跟车实际 1.15m vs AARI 3.12m |
| nuPlan IDM 匹配干预 | 332 train/150 test groups；RE4.37→3.60m（Δ−0.77，CI[−0.97,−0.60]）；恢复16.2% vs 控制−1.8%；AUROC 0.835 vs 0.649 | later-log Δ−0.68m；factual minADE6 1.36m vs 控制1.22/MTR2.30；coverage48.0% vs49.4% |
| 标签噪声/repeat gate | 10 次扰动执行平均改变标签 0.01m | 22 个被拒组上 AARI 仍恢复40.8%/66.3% vs 控制≤8.4%；26–33% responsive agent 10 次扰动中至少切换一次 |

- 消融（Table3，单次训练，AARI w/ null slot 变体）：AARI 53.2% skill→去 null slot 60.6% test2 skill；w/o L_anc top mode 1.2%（mean仍53.1%）；w/o L_resp skill41.3%；w/o agent–agent skill50.7%；w/o L_low skill58.2% 但 LFC 0.293m；agent–agent 贡献 2–5 点 skill（正文）。

---

## 3. 代码/许可/审计

1. **paper-only**：code/protocol/data 均未发布；论文只写 “will be released”；arXiv abs/PDF 无 URL；GitHub 0 匹配；无 repo/commit/checkpoint；无本地 CARLA/GPU/nuPlan 运行。
2. **许可/依赖**：论文 CC BY 4.0；无代码/数据/权重许可可审计；CARLA 0.9.16、ReactSim-Bench MTR checkpoint、nuPlan 上游条款独立；未下载。
3. **边界**：CARLA 无渲染 state/actor/Traffic-Manager oracle（无相机/LiDAR/radar）；1 ego+4 周围车、3 类交互、7 towns；AARI 仅 0.52M 增训在冻结 65.8M MTR 上；跨 unseen controller 幅值不迁移；闭环重预测可使配对模型 skill −21.1%；repeat gate 丢弃组/Town07 限制；nuPlan factual minADE6 退化；无 S7 fixed-rig 6V+radar/LiDAR、非 planner/controller、无 S5 work-zone/教师；未实测。

---

## 4. 对 S7/S5 的判断

**S7：CARLA 0.9.16 reactive-agent 反事实评测协议 watchlist，不是部署候选。**
- 可借鉴：① **A/A_repeat/B/B_repeat matched-intervention 协议**与重复门控（对抗 CARLA Traffic Manager 非 bitwise repeatable 与自发切换）；② responsive/low-response 阈值与 **RE/skill/top/AUROC/LFC/coverage** 指标，适合评估 S7/S5 interactive planner 或 world model 对周围车反应的预测；③ 发现“单 plan 日志 → plan-conditioned 预测器几乎无视 plan（控制 ≤14% vs AARI 43–58%，IDM 33%）”，对 S7/S5 反事实/反应式评测设计有直接警示；④ 跨控制器幅值不迁移（−34.6%/23.2%）提醒视频/模拟器内学习响应不可外推。
- 不可直接用于 S7：无代码/协议/数据、无 MTR/AARI 权重；仅无渲染 CARLA 0.9.16 oracle 状态、1+4 agents、3 类交互；无 S7 fixed-rig 6V 1600×900+LiDAR/radar、无 planner/controller、无 S7 10Hz 控制契约；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD 场景语义/教师证据；仅通用 lane-change/following/intersection。

---

## 5. CPU-only 校验

`experiments/ad_models/test_planchange_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/nuPlan/权重）：

```text
OK: PlanChange / AARI paper/license/contract check (CPU only).
  arXiv 2612.05887v1 (2026-12-03, 19 pages/9 figures, cs.CV/cs.LG/cs.RO; CC BY 4.0; no venue; Tongji University)
  paper-only: code/protocol/data 'will be released' but no repo/URL found (GitHub search 0); no MTR/AARI weights/CARLA/nuPlan downloads
  CARLA 0.9.16 matched interventions: sync 0.05s/0.01s substeps/no rendering; 1.1s history+8s future @10Hz; A/A_rep/B/B_rep repeat gate
  393 train/65 val groups; test1 Town03/05 84 groups (131 responsive), test2 Town06/07 68 groups (159 responsive); unseen towns
  AARI 0.52M on frozen 65.8M ReactSim-Bench MTR; L_fact+L_resp+L_anc+L_low+L_prior; one RTX 4090; 3000 updates 77-107 min
  test2: RE 1.111m/skill 57.6%/top 40.2%/AUROC 0.950/LFC 0.100/cov 66.9%; controls <=14%, IDM 32.8%; paired error -56%/-42%
  unseen plans 43.5% vs 1.5%; controller transfer magnitudes fail (skill -34.6%/23.2%); nuPlan IDM recovers 16.2%
  reactive-agent counterfactual evaluation watchlist; CARLA oracle no rendering, not S7 6V+radar/S5; 未实测
```

事实文件：`repos/ad_models/planchange/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.05887v1、19 页/9 图、cs.CV/cs.LG/cs.RO、Preprint 无 venue、5 作者/同济大学、CC BY 4.0；
- code/protocol/data 未发布（仅 will be released；GitHub 0 匹配）；
- CARLA 0.9.16 matched-intervention 协议、393/65/84/68 groups/agents、AARI 0.52M+65.8M MTR、损失与训练细节、test2 RE1.111/skill57.6/AUROC0.950 等结果、unseen plan 43.5%、跨控制器负迁移/fail、nuPlan IDM 16.2%、标签噪声；
- 无 CARLA 9.x 渲染/6V/radar/S5、无代码权重/无本地运行的边界。

### 没证明

- code/protocol/data 可用性与复现；AARI/MTR 权重与训练复现；CARLA 0.9.16 相机/LiDAR/6V 或 S7 固定 rig 迁移；S5 work-zone；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.05887>
- <https://arxiv.org/pdf/2612.05887>
- `repos/ad_models/planchange/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_planchange_contract.py`
