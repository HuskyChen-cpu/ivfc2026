# 乘用车队远程支持功能分类法：Monitoring/Advisory/Coordination/Fleet Management/Remote Driving（WMG Warwick；paper-only 无代码；human-factors/remote-support 安全与法规 watchlist）

更新：2026-12-16  
来源：arXiv **2612.13616v1**（2026-12-08；21 页/9 表/3 图；cs.HC 主类/cs.CY/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/acceptance；补充工作簿 `Supplementary_material.xlsx` 为 arXiv ancillary file 未下载）；作者 Trusna Meher*、Soyeon Kim、Mariat James Elizebeth、Siddartha Khastgir、Paul Jennings（Warwick Manufacturing Group (WMG), University of Warwick, Coventry, UK；*通讯）；**paper-only 无公开 repo/代码/权重**（GitHub 标题检索 0；无代码 URL）；无 GPU/CARLA 运行（**未实测**）。  
结论先行：本文是**商用乘用车队远程人类支持功能的定性分类法/安全与法规综述**（非驾驶模型/规划器/CARLA 环境）。问题：车队中远程人类承担安全相关功能，但标准与法规对其命名与边界不一致；方法：对每个记录的“远程人类被启用”的情境问三个预先固定的问题——**Axis 1 行为规则（agent 做什么）**、**Axis 2 邻域（行为作用于谁/什么）**、**Axis 3 交互协议（通过什么方式到达他们）**；采用 UAV 任务层级/ABM 结构描述替换（Nehme et al.，未建 ABM）。将问题应用于 **38 个情境清单**（其中 **37 个在声明范围内**：通过远程感知支持商用乘用车队运行的人类 agent；1 个按 scoping rule 排除）；证据库 **22 个 primary sources** 四类（标准/最佳实践 SAE J3016、ISO 22737、ISO 7856、AVSC-I-01-2024、BSI Flex 1886；法规 Germany StVFernLV、Japan Road Traffic Act、China、UK、California DMV 等；运营商公开披露 Waymo/Zoox/Cruise/Vay 等；学术 TRL PPR1012、Parr et al.2024、Wolf et al.2025 等），与 AVSC-I-04-2023 七项远程支持功能对照（Table 1）显示命名/角色覆盖不一致且有缺口。结果分类法：① **五个功能类**：**M Monitoring、A Advisory、C Coordination、F Fleet Management、D Remote Driving**；② 每类内 **sub-classes** 由声明原则形成（Table 4；例如 F Fleet Management 平铺无细分；D Remote Driving 含 1 个推测性成员 shared partial control of driving task）；③ **七条 boundary rules** 判定相邻两类（Table 5）；④ **十一条关系交互层**（Table 6：九项 work/authority transfers + co-activation + learning；文中 5/11 独立佐证）；⑤ 预先声明命名规则的**成对命名法**（每类功能名+agent 角色名）；显式 scoping/distinctness/falsification 规则使分类可审计、可扩展。Table 7 的 37 个范围内情境分布：**M5（4 validated+1 extrapolated）、A11（7+4）、C8（7+1）、F6（4+2）、D6（4+1+1 speculative）、并发 C&F1；合计 27 validated / 9 extrapolated / 1 speculative**；Monitoring 与 Coordination 佐证最好，Advisory/Fleet Management/Remote Driving 最少（D 类：五个 Senate-corpus 运营商中四个表示不做，但 Vay 作为主模式运营）。示例应用（Table 9）：参考 ATC 执照的 **licence with ratings**（Rating M 监视警觉/阈值/调参与上报内容；A 退化传感器解释/权限边界/建议 vs 授权；C 与乘客/其他道路使用者/警察沟通/安全舒适；F 服务状态与记录/部署前提/软件部署回滚/禁用；D StVFernLV 驾驶任务内容/比例/速度/延迟条件，endorsements full/partial/bounded）；以及培训课程、记录 schema（为调查者给出远程行为的因果路径）、实证报告约定；指出 link budgets（延迟/可靠性）缺口：约束性法规中仅 StVFernLV 对 Class D 设数值延迟上限，ISO 7856 虽为 monitoring/assistance/driving 设通信性能但仅低速自动驾驶。**六项局限**：① 抽样框架（文档最多的运营商受监管压力最大；38 个情境非穷尽，A/F/D 佐证最少）；② 分析小组在回答轴前已知 AVSC 对照框架；③ falsification 准则已声明但尚未实际执行；④ 五类结果依赖两项 scope 决定（排除 workforce supervision 与 regulatory reporting；不同划线会新增第六类）；⑤ 运营商实践仅来自公开披露/计划/协议（未直接观察）；⑥ 截止日期（法规仍在变化：StVFernLV 2025-12 生效、California 2026-04 修订、GTR 2026-06 通过）。未来工作：未熟悉推导的评分者按类定义/boundary rules 对 held-out 集分类做 inter-rater/comprehensibility 研究；与 Table 1 其他方案用共同能力问题比较；扩展到货运/配送/海事/铁路/UAV；固定三轴 admissible values 形成机器可读本体。边界：定性 human-factors/远程支持安全与法规 taxonomy；无代码/模型/实验/部署验证；非 onboard planner/动作/CARLA0.9.16 闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无 6×2 waypoint。**S7/S5 human-factors/远程支持安全与法规 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **A Taxonomy of Remote Support Functions for Passenger Road Vehicle Fleets** |
| arXiv/状态 | **2612.13616v1**（2026-12-08；21页/9表/3图；cs.HC 主类/cs.CY/cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/acceptance；补充工作簿 `Supplementary_material.xlsx` arXiv ancillary file 未下载） |
| 作者/单位 | Trusna Meher*、Soyeon Kim、Mariat James Elizebeth、Siddartha Khastgir、Paul Jennings（Warwick Manufacturing Group (WMG), University of Warwick, Coventry, UK） |
| 代码/数据 | **paper-only 无公开 repo/代码/权重**（GitHub 标题检索 0；无代码 URL）；补充工作簿 `Supplementary_material.xlsx`（sheets S1–S5）未下载；snapshot 仅 4 元数据文件 |
| 依赖 | 无本地软件/数据依赖；22 个标准/法规/运营商披露/研究文献来源 + 38 情境清单；无 GPU/CARLA |

---

## 2. 方法/内容（定性 taxonomy；未实测）

- **三问/证据/分类/示例**：见上（Axis1 behavioural rule、Axis2 neighbourhood、Axis3 interaction protocol；38 情境 37 in scope；5 类 M/A/C/F/D、sub-classes、7 boundary rules、11 relations、成对命名；Table1 22 sources；Table7 分布 27 validated/9 extrapolated/1 speculative；Table9 licence ratings M/A/C/F/D；coordination/remote driving/monitoring/advisory/fleet management 定义、权限与 link budget 缺口）。
- **内容表**：

| 项（论文，未实测） | 内容 | 说明 |
|---|---|---|
| 五类及范围 | M Monitoring、A Advisory、C Coordination、F Fleet Management、D Remote Driving | sub-classes 按声明原则（Table 4）；F flat；D 含 1 speculative shared partial control；Table 2 scoping+axis agreement、Table 3 三类问题答案、Table 5 七 boundary rules |
| Table 7 分布（37 范围内） | M5（4 validated+1 extrapolated）、A11（7+4）、C8（7+1）、F6（4+2）、D6（4+1+1 speculative）、并发 C&F1；**总 27 validated / 9 extrapolated / 1 speculative** | Monitoring/Coordination 最好；A/F/D 最少；D 四个 Senate-corpus 运营商不做，Vay 作为主模式 |
| 交互层 Table 6 | **11 relations**：9 work/authority transfers + co-activation + learning；文中 5/11 独立佐证 | 关系带 ⟨origin,destination,authority passes⟩；cross-class work/authority 如何传递 |
| Table 1 22 primary sources | 标准/最佳实践（SAE J3016、ISO 22737、ISO 7856、AVSC-I-01-2024、BSI Flex 1886）、法规（Germany StVFernLV、Japan、China、UK、California 等）、运营商披露（Waymo/Zoox/Cruise/Vay 等）、研究（TRL PPR1012、Parr2024、Wolf2025 等） | 对照七个 AVSC-I-04-2023 功能，命名/边界不一致并有缺口；Table 8 跨多类术语 |
| Table 9 应用 | ATC 式 licence with ratings M/A/C/F/D（D 用 StVFernLV 培训大纲/比例/速度/延迟条件；endorsements full/partial/bounded）；培训课程、记录 schema、实证报告约定 | link budget 仅 StVFernLV 对 D 设数值延迟上限；ISO 7856 通信性能仅低速 |
| 六项局限 | sampling frame 38 非穷尽/A/F/D 最少；分析者知 AVSC 框架；falsification 未执行；scope 两决定（改线加第六类）；实践仅公开披露非直接观察；截止日期法规变化（StVFernLV 2025-12、California 2026-04、GTR 2026-06） | 未来：held-out 评分者 inter-rater/comprehensibility 研究、与 Table1 方案共同能力问题比较、其他运输域、机器可读 admissible axis values/ontology |

---

## 3. 代码级审计/许可/边界

1. **可用性**：paper-only；GitHub 标题检索 0；论文/abs 无代码 URL；仅 arXiv ancillary 补充工作簿未下载；snapshot 仅 4 元数据文件；`test_remote_support_taxonomy_contract.py` 静态检查通过；无 GPU/CARLA/数据。
2. **许可**：paper arXiv nonexclusive-distrib 1.0；无代码/数据许可；补充工作簿为 ancillary file 未下载。
3. **边界**：定性 human-factors/远程支持安全与法规 taxonomy，非 onboard 规划器/动作/CARLA 环境；无 6×2 waypoint；无 S7 fixed-rig6V/S5 work-zone；无本地运行/定量实验。

---

## 4. 对 S7/S5 的判断

**S7/S5：human-factors/远程支持安全与法规 watchlist，不是部署候选/教师。**
- 可借鉴：① 用 M/A/C/F/D 五类与 3 轴问题统一描述 human-supervised/远程支持 autonomy 的功能/权限/交互协议；② 7 boundary rules 与 11 关系（9 transfers+co-activation+learning）明确跨类工作与决策权限传递；③ licence-with-ratings、培训课程、记录 schema、实证报告约定及 link-budget（延迟/可靠性）缺口；④ 显式声明 scoping/distinctness/falsification 限制使 taxonomy 可审计/可扩展。
- 不可直接用于 S7/S5：无代码/模型/实验；定性 human-factors/法规 taxonomy 非 AD 规划器/控制/CARLA0.9.16闭环；五类依赖两项 scope 决定、38 情境非穷尽、运营商实践未直接观察、法规随时间变化；无 6×2 waypoint；无 S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_remote_support_taxonomy_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/权重/数据）：

```text
OK: Remote Support Taxonomy paper/metadata/license contract check (CPU only).
  arXiv 2612.13616v1 (2026-12-08, 21 pages/9 tables/3 figures, cs.HC/cs.CY/cs.RO; arXiv nonexclusive-distrib 1.0; no venue; WMG University of Warwick)
  paper-only: no public repo/code/weights (GitHub title search 0; no code URL); arXiv ancillary Supplementary_material.xlsx not downloaded; no GPU/CARLA
  taxonomy three questions (behaviour/neighbourhood/interaction protocol) over 38-situation inventory (37 in scope) -> 5 classes M/A/C/F/D, sub-classes by stated principle, 7 boundary rules, 11-relation interaction layer (9 transfers + co-activation + learning; 5/11 independently attested), paired nomenclature; Table7 M5/A11/C8/F6/D6+concurrent1=37 (27 validated/9 extrapolated/1 speculative); Table9 licence ratings M/A/C/F/D
  limitations six: sampling frame/38 non-exhaustive/least-attested A/F/D, analysts knew AVSC frame, falsification criterion not exercised, two scope exclusions (sixth class if changed), operator practice only reported/not observed, closing-date changing instruments (StVFernLV Dec2025/California Apr2026/GTR Jun2026)
  caveats qualitative taxonomy only/no code/model/experiments; human remote-support functions not onboard planner; human-factors/remote-support safety/regulation watchlist; not CARLA/S7 fixed-rig6V/S5 work-zone; 未实测
```

事实文件：`repos/ad_models/remote_support_taxonomy/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.13616v1、21页/9表/3图、arXiv nonexclusive-distrib 1.0、作者/单位/无 venue；
- paper-only 无 repo/代码/权重（GitHub 检索 0）；补充工作簿 ancillary 未下载；
- 三问/38 情境 37 in scope/5 类/7 boundary rules/11 relations/Table1/Table7/Table9/六项局限与无 CARLA/S7/S5 边界。

### 没证明

- 任何代码/数据/分类器复现、rater inter-rater/comprehensibility 验证、实际部署/法规采信、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.13616>
- `repos/ad_models/remote_support_taxonomy/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_remote_support_taxonomy_contract.py`
