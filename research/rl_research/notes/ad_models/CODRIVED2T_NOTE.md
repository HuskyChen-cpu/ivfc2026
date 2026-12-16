# CoDriveD2T：LLM 协同驾驶的决策-轨迹落地框架（长安/北航/人大/Xreal/卧龙岗，CARLA 0.9.10 闭环；CC BY 4.0 abs vs ©2027 AAAI PDF；paper-only；cooperative V2X/LLM watchlist）

更新：2026-12-16  
来源：arXiv **2612.09397v1**（2026-12-06；cs.RO 主类 + cs.MA；PDF **9 页/5 表/6 图**；arXiv abs license **CC BY 4.0**，PDF 页脚 **Copyright © 2027 AAAI, all rights reserved**（许可提示不一致）；无 venue/acceptance）；作者 Zhe Huang、Zhaoxin Fan*（通讯）、Yongcai Wang、Shuo Wang、Kejian Wu、Xuan Zhao、Lei Wang（Chang'an University, China；Beijing Advanced Innovation Center for Future Blockchain and Privacy Computing, School of Artificial Intelligence, Beihang University, China；School of Information, Renmin University of China, Beijing；Xreal；School of Computing and Information Technology, University of Wollongong, NSW, Australia）；**paper-only**：arXiv abs/HTML/PDF 无代码/数据/项目 URL；GitHub 检索 CoDriveD2T **0 匹配**（2026-12-16）；无权重/数据下载；无 CARLA 0.9.10/PointPillars/V2Xverse/GPU 本地运行（**未实测**）。  
结论先行：CoDriveD2T 是**面向 LLM 多车协同驾驶的 decision-to-trajectory grounding（决策到轨迹落地）框架**，解决“语言级共识→低层轨迹”的 consensus-to-execution gap（高共识但低安全/执行不一致）。三个模块：**LCDM（LLM-based Consensus Decision Making）** 采用 Negotiator-Evaluator 范式生成协同决策，并加入**双约束安全评估**：基于最小同步 waypoint 距离 sigmoid 的 distance-based safety score + 考虑车辆惯性与制动限制的 braking-aware safety score，减少“高共识低安全”的 false-positive consensus；**OBA（Ordered Boundary Alignment）** 预测未来 waypoint 序列的有序运动学阶段边界（n=3 sub-decisions，sharpness ρ=1.0），将高层决策语义逐段对齐轨迹阶段；**STR（Semantics-guided Trajectory Refinement）** 将对齐后的语义指导注入轨迹精化，学习 waypoint 级残差修正 `P_hat=P+delta_P`；感知用 PointPillars BEV + 导航/ego-state/车间交互语义表示；损失包括 waypoint、阶段边界与 decision-motion alignment（λ_b=1.0、λ_d=0.5，对齐时刻 T={5,10,15,20}）；输出未来 **20 个 waypoints @5Hz**；轨迹规划器在 **V2Xverse** 平台用专家轨迹训练，AdamW lr2e-4 cosine，**6×RTX 4090**、batch 8/GPU、同 CoLMDriver 随机种子；检查的论文正文未写明具体 LLM 基座/API。评测：**CARLA 0.9.10** 闭环（无交通参与者 Table1 / 有动态交通参与者含行人骑行者 Table2），三个交互场景 **IC（Intersection Crossing）/ LM（Lane Merging）/ LC（Lane Changing）**，指标 DS/RC/IS/SR，baseline VAD/UniAD/TCP/LMDriver/CoDriving/Rule-based/CoLMDriver。结果（论文，未实测）：**Table1 无交通 DS/RC/IS/SR**：CoDriveD2T 总 **91.87/94.66/0.96/0.84**（IC 91.45/93.81/0.96/0.83；LM 98.60/100/0.99/0.90；LC **75.99/83.23/0.89/0.75**）vs CoLMDriver 88.53/94.05/0.90/0.80（IC 82.07/88.78/0.86/0.72；LM 98.27/99.93/0.98/0.92；LC 59.21/82.50/0.60/0.50，整体 DS +3.34%、IC +9.38%、LC +16.78%）；Rule-based 78.38/91.85/0.80/0.72；CoDriving 74.13/96.31/0.76/0.57；LMDriver 48.83/58.02/0.85/0.20；UniAD 35.17/88.30/0.38/0.11；TCP 73.68/90.54/0.82/0.50；VAD 25.37/75.00/0.33/0.02。**Table2 有交通参与者**：CoDriveD2T 总 **79.34/92.08/0.80/0.76**（IC 61.32/85.74/0.63/0.56；LM 100/100/1.00/1.00；LC 68.24/86.56/0.69/0.63）vs CoLMDriver 77.09/92.02/0.80/0.63（IC 63.06/82.55/0.70/0.44；LM 94.00/100/0.94/0.85；LC 66.38/93.41/0.68/0.50）；Rule-based 69.71/87.35/0.75/0.57；CoDriving 64.50/93.58/0.67/0.47；LMDriver 49.95/61.61/0.84/0.13；TCP 74.18/91.21/0.82/0.48；UniAD 37.13/88.71/0.41/0.11；VAD 25.18/75.66/0.31/0.02。**Table3 模块消融 DS/RC/IS/SR**：无模块/协商 47.64/96.43/0.49/0.13 → +LCDM(dist) 77.29/95.22/0.78/0.65 → +STR 82.02/92.72/0.84/0.68 → +OBA 90.12/94.62/0.92/0.79 → full（+braking-safe）91.87/94.66/0.96/0.84（正文：+STR +8.1% DS vs82.02；+OBA +1.75% vs90.12）。**Table4 failure decomposition（Veh.Coll/Off-road/Timeout/Failure Rate %）**：baseline distance-safe 23.42/1.27/25.95/28.48 → +LCDM braking-safe 9.20/1.23/20.25/20.25 → +STR 7.36/1.23/16.56/17.18 → +OBA 2.99/1.20/7.19/16.77。**Table5 efficiency**：CoDriveD2T simulation time total/IC/LM/LC **27.56/28.49/26.10/29.13s**，params **7.94M** vs CoLMDriver 31.74/32.93/26.80/41.44s、6.35M。局限：仅 CARLA 0.9.10 多车协同、3 交互场景 IC/LM/LC；极度拥挤交互场景仍有挑战，未来 world models；LLM 基座/API 在论文正文未明；paper-only 无代码/数据/权重；abs CC BY 4.0 与 PDF ©2027 AAAI all rights reserved 不一致；6×RTX4090；非 fixed-rig/B2D/CARLA0.9.16/S5。**S7/S5 协同驾驶/LLM 决策-轨迹落地 watchlist**（非 S7 fixed-rig 可部署/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。  

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **CoDriveD2T: A Decision-to-Trajectory Grounding Framework for LLM-Based Cooperative Autonomous Driving** |
| arXiv/许可 | **2612.09397v1**（2026-12-06；cs.RO/cs.MA；9 页/5 表/6 图；arXiv abs **CC BY 4.0**；PDF 页脚 **©2027 AAAI all rights reserved**；无 venue/comments） |
| 作者/单位 | Zhe Huang、Zhaoxin Fan*（通讯）、Yongcai Wang、Shuo Wang、Kejian Wu、Xuan Zhao、Lei Wang（Chang'an University；Beihang University；Renmin University of China；Xreal；University of Wollongong） |
| 代码/数据 | **paper-only**：无代码/项目/数据 URL；GitHub 检索 CoDriveD2T 0 匹配；无权重/数据；snapshot 4 元数据文件 |
| 环境/评测 | CARLA **0.9.10**；PointPillars；V2Xverse 专家轨迹训练；20 waypoints@5Hz；n=3、ρ=1.0、λ_b=1.0、λ_d=0.5；AdamW lr2e-4 cosine；6×RTX4090 batch8/GPU；IC/LM/LC 三场景无/有交通参与者；未本地运行 |

---

## 2. 方法/结果（论文，未实测）

- **方法/协议**：见上（LCDM 距离+制动双安全 Negotiator-Evaluator；OBA 有序阶段边界对齐；STR 语义引导残差轨迹精化；CARLA 0.9.10 闭环三场景 DS/RC/IS/SR）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table1 无交通 DS/RC/IS/SR | **CoDriveD2T 总 91.87/94.66/0.96/0.84**（IC 91.45/93.81/0.96/0.83；LM 98.60/100/0.99/0.90；LC 75.99/83.23/0.89/0.75）；CoLMDriver 88.53/94.05/0.90/0.80（LC 59.21/82.50/0.60/0.50）；Rule-based 78.38/91.85/0.80/0.72；CoDriving 74.13/96.31/0.76/0.57；LMDriver 48.83/58.02/0.85/0.20；TCP 73.68/90.54/0.82/0.50；UniAD 35.17/88.30/0.38/0.11；VAD 25.37/75.00/0.33/0.02 | 整体 +3.34%、IC +9.38%、LC +16.78% DS vs CoLMDriver |
| Table2 有交通参与者 | **CoDriveD2T 79.34/92.08/0.80/0.76**（IC 61.32/85.74/0.63/0.56；LM 100/100/1.00/1.00；LC 68.24/86.56/0.69/0.63）vs CoLMDriver 77.09/92.02/0.80/0.63（IC 63.06/82.55/0.70/0.44；LM 94.00/100/0.94/0.85；LC 66.38/93.41/0.68/0.50）；Rule-based 69.71/87.35/0.75/0.57；CoDriving 64.50/93.58/0.67/0.47；LMDriver 49.95/61.61/0.84/0.13；TCP 74.18/91.21/0.82/0.48；UniAD 37.13/88.71/0.41/0.11；VAD 25.18/75.66/0.31/0.02 | 动态行人/骑行者；LM 满分但 IC 低于 CoLMDriver |
| Table3/4/5 消融/失败/效率 | DS/RC/IS/SR 47.64/96.43/0.49/0.13→77.29/95.22/0.78/0.65→82.02/92.72/0.84/0.68→90.12/94.62/0.92/0.79→91.87/94.66/0.96/0.84；failure rate 28.48→20.25→17.18→16.77，Veh.Coll 23.42→9.20→7.36→2.99；sim time 27.56/28.49/26.10/29.13s vs31.74/32.93/26.80/41.44s，params7.94M vs6.35M | +STR +8.1% DS vs82.02；+OBA +1.75% vs90.12 |
| 代码/边界 | 无代码/权重/数据；paper-only；CARLA0.9.10 3场景多车协同；LLM 基座/API 未明；abs CC BY4.0 vs PDF©2027 AAAI；6×RTX4090；非 CARLA0.9.16/B2D/fixed-rig/S5 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：arXiv abs/HTML/PDF 无代码/数据/项目 URL；GitHub 检索 CoDriveD2T 0 匹配（2026-12-16）；snapshot 仅 4 元数据文件；`test_codrived2t_contract.py` 通过；paper abs **CC BY 4.0**，但 PDF 页脚 **Copyright © 2027 AAAI, all rights reserved**（需视为许可不确定性）；外部 CARLA 0.9.10/PointPillars/V2Xverse/CoLMDriver 等条款独立；无权重/数据；无本地运行。
2. **代码级边界**：无法 AST/运行/复现；CARLA 0.9.10 闭环及 Table1–5 仅论文报告；LLM 具体基座/API/提示词和 V2Xverse 实现未在正文完整给出；无法直接接入 S7/S5 评测环境。
3. **边界**：协同多车 V2X/LLM 场景，非单 ego S7 fixed-rig6V 1600×900+LiDAR/radar 或 CARLA0.9.16/B2D/Fail2Drive/S5 work-zone；3 交互场景 IC/LM/LC，无 S5 施工区；论文自述极度拥挤交互场景仍困难，未来 world model。

---

## 4. 对 S7/S5 的判断

**S7/S5：cooperative-driving/LLM decision-to-trajectory grounding watchlist，不是部署候选/教师。**
- 可借鉴：① 将 LLM 协商共识与低层轨迹显式对齐的 OBA（有序运动学阶段边界）与 STR（语义引导残差轨迹修正）；② LCDM 同时用距离安全分数与考虑车辆惯性/制动的 braking-aware score，减少 high-consensus/low-safety 的 false-positive consensus；③ failure decomposition（veh collision/off-road/timeout/failure rate）与 lane-change/lane-merging 分场景评测；④ 消融显示仅共识 47.64 DS→完整 91.87、失败率 28.48→16.77；⑤ 许可/无代码审计。
- 不可直接用于 S7/S5：CARLA0.9.10 多车协同 V2X，非 fixed-rig6V 单 ego/CARLA0.9.16/B2D/S5 work-zone；无代码/权重/数据；LLM 基座/API 未明；6×RTX4090；许可 abs CC BY4.0 与 PDF ©2027 AAAI 不一致；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_codrived2t_contract.py` 已运行通过（CPU-only 读 snapshot/论文/元数据，无代码/CARLA/GPU/权重/数据）：

```text
OK: CoDriveD2T paper-only metadata/license contract check (CPU only).
  arXiv 2612.09397v1 (2026-12-06, cs.RO/cs.MA, 9 pages/5 tables/6 figures; abs CC BY 4.0 but PDF footer ©2027 AAAI all rights reserved; Chang'an University/Beihang University/Renmin University/Xreal/University of Wollongong; no venue)
  paper-only: no code/data/project URL in abs/HTML/PDF; GitHub search CoDriveD2T 0 on 2026-12-16; snapshot 4 metadata files; no weights/data; no GPU/CARLA
  method: LLM cooperative driving decision-to-trajectory grounding; LCDM Negotiator-Evaluator + distance/braking dual safety evaluator; OBA ordered kinematic stage boundary alignment n=3; STR semantic-guided waypoint residual refinement; PointPillars+V2Xverse training; 20 waypoints at 5Hz; 6xRTX4090; CARLA 0.9.10 closed-loop
  results (paper): Table1 no traffic CoDriveD2T DS91.87/RC94.66/IS0.96/SR0.84 (IC91.45/93.81/0.96/0.83,LM98.60/100/0.99/0.90,LC75.99/83.23/0.89/0.75) vs CoLMDriver88.53/94.05/0.90/0.80 (LC59.21/82.50/0.60/0.50), Rule-based78.38/91.85/0.80/0.72; Table2 with traffic79.34/92.08/0.80/0.76 vs CoLMDriver77.09/92.02/0.80/0.63; Table3 ablation47.64→77.29→82.02→90.12→91.87; Table4 failure28.48→20.25→17.18→16.77; Table5 sim time27.56 vs31.74s params7.94M vs6.35M
  caveats cooperative multi-vehicle LLM/CARLA0.9.10 IC/LM/LC study, not CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone; LLM base model/API unspecified; crowded scenarios challenging; paper-only no code/weights; abs CC BY4.0 vs PDF ©2027 AAAI notice; cooperative LLM decision-to-trajectory watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/codrived2t/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.09397v1、cs.RO/cs.MA、9 页/5 表/6 图、abs CC BY 4.0 + PDF ©2027 AAAI 提示、作者/单位/许可不确定性；
- 无代码/数据/项目 URL，GitHub 检索 0，snapshot 4 元数据文件，无权重/数据；
- 方法/结果/消融/失败分解/效率/局限与无 CARLA0.9.16/B2D/fixed-rig/S5 边界。

### 没证明

- CARLA0.9.10/PointPillars/V2Xverse/LLM 闭环复现、Table1–5 指标复现、代码/权重可用性、S7/S5 迁移、6×RTX4090 训练；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.09397>
- `repos/ad_models/codrived2t/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_codrived2t_contract.py`
