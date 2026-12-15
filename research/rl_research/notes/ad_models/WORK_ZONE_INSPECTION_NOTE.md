# Standards-Guided Agentic AI Work-Zone Inspection：MUTCD 知识图谱 + 取证规划 + 证据链工作区巡检（平均覆盖 92.2%；paper-only 无代码/KG/数据；S5/S7 施工区标准与证据审计 watchlist）

更新：2026-12-16  
来源：arXiv **2612.20481v1**（2026-12-13；16 页/4 图/7 表；cs.RO 主类/cs.AI/cs.CV/eess.SY；paper **CC BY 4.0**；无 venue/录用声明）；作者 Shixiao Liang、Bofeng Cao、Hangyu Li、Keshu Wu、Jiaxi Liu、Hang Zhou、Keke Long*、Yang Zhou、Xiaopeng Li、David Noyce（University of Wisconsin–Madison；Texas A&M University）；**paper-only 无公开 repo/代码/KG/权重/项目 URL**（arXiv abs/PDF 未见；GitHub 标题检索 0 匹配，2026-12-16；无数据发布声明；两辆 Lincoln 采集车/三个 Wisconsin 施工区影像+LiDAR+GNSS/IMU 未发布）；无 GPU/CARLA/LLM API/数据/权重运行；结果均论文报告（**未实测**）。  
结论先行：该工作不是驾驶规划器或 CARLA 环境，而是**面向真实道路施工区合规巡检的 standards-guided agentic AI 框架**：四阶段——(1) 按观测到的封道/导改配置从 MUTCD Typical Applications 目录选 layout（TA）；(2) 用保留 MUTCD 11th Edition 结构（layouts/provisions/tables/notes/cross-references）的 **知识图谱**（TA-core + scene-condition 层）检索候选，再可选 BM25 或 E5-large-v2 dense gap retrieval，把候选转成原子化 requirements（适用条件、强制/指导性、阈值、证据需求、来源定位）；(3) 为每条 requirement 规划并执行视觉/LiDAR 几何取证工具，记录证据/provenance 后才给 satisfied/deficient/not assessed/inapplicable，缺证据明确记录；(4) 生成逐条链接 MUTCD 条款与证据/issue ID 的巡检报告并分组物理缺陷。论文在 3 个 Wisconsin 施工区（Fitchburg/Madison，两辆 Lincoln，单前视相机+多线 LiDAR+GNSS/IMU）、5 个模型（GPT-5.6 Luna/Sol、GPT-4.1、GPT-6 Astra、Qwen3-VL-32B Thinking 4-bit）×5 种检索配置=75 次评测：KG 候选 recall **86.7%**（39/45），比 BM25 15.6% 高 71.1pp、比 dense 26.7% 高 60.0pp；KG+Dense final reference coverage **66.2%**（KG+BM25 60.4/KG only 60.9/BM25 9.3/Dense 16.4）；GPT-6 Astra 总体最高 82.2%；GPT-5.6 Luna 报告流程在三施工区评估覆盖 94.7%/100%/81.8%，平均 **92.2%**，未评估项给出缺失证据。边界：非 planner/无 CARLA，仅 3 个施工区、45 条人工参考项、单一模型报告+人工复核无评分者一致性统计，依赖专有 MUTCD/Wisconsin 手册与 OpenAI/Qwen API，无代码/KG/数据；**S5/S7 施工区标准/TA/锥桶间距/渐变段/标志间距合规知识与证据可追溯审计 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Standards-Guided Agentic AI for Work-Zone Inspection Using Connected Vehicle Data** |
| arXiv/状态 | **2612.20481v1**（2026-12-13；16 页/4 图/7 表；cs.RO 主类/cs.AI/cs.CV/eess.SY；paper **CC BY 4.0**；无 venue/录用声明） |
| 作者/单位 | Shixiao Liang、Bofeng Cao、Hangyu Li、Keshu Wu、Jiaxi Liu、Hang Zhou、Keke Long*（通讯）、Yang Zhou、Xiaopeng Li、David Noyce；University of Wisconsin–Madison（Civil & Environmental Engineering）；Texas A&M University（Zachry Civil & Environmental Engineering） |
| 代码/数据 | **paper-only**：arXiv abs/PDF 未见 repo/代码/权重/项目 URL；GitHub 标题检索 0 匹配（2026-12-16）；无数据发布声明；两辆 Lincoln 采集车/三个 Wisconsin 施工区影像+LiDAR+GNSS/IMU 未发布；无 repo/LICENSE/commit 可审计；未下载/未运行 |
| 依赖/标准 | MUTCD 11th Edition + Wisconsin Work Zone Field Manual；KG + BM25/E5-large-v2 dense retrieval；GPT-5.6 Luna/Sol、GPT-4.1、GPT-6 Astra（OpenAI configs）、Qwen3-VL-32B Thinking（4-bit）；connected-vehicle 相机/LiDAR/GNSS/IMU；上游条款独立 |

---

## 2. 方法/结果

- **四阶段**：① layout selection：用道路类型/交通方向/封道位置/合流或偏移/渠化设施等场景事实搜索 MUTCD TA 目录并选主 TA+交叉引用；② standards retrieval & requirement extraction：KG 保存 MUTCD layouts/tables/notes/cross-references，候选 C=CTA∪Cscene∪Cgap，TA-core+scene-condition 图两层固定，gap retrieval 用 BM25 或 E5-large-v2 dense；以结构化记录（activation established/false/unknown、是否独立可违反、去重、保留/排除依据、测量规格）抽取原子要求，绑定适用条件、阈值、强制/指导性、证据输入、权威 source locator/span，并记录不适用/未决原因；③ evidence acquisition & assessment：逐条 requirement 判定证据 available/partially available/not attempted，规划工具族/目标帧/对象/输入，执行图像/LiDAR/几何工具；记录证据及 provenance（frame/object ID/bbox/measurement inputs/validity）后才判 satisfied/deficient/not assessed/inapplicable；数值检查引注册公式/阈值/单位/上下文；④ report synthesis：requirement 级表（条件/规范类别/MUTCD source/judgment/issue/evidence refs）、证据详情、同物理缺陷分组、未评估项与缺失证据单列。
- **数据/设置**：三个真实施工区，两辆仪器化 Lincoln（相机、多线 LiDAR、GNSS、IMU、车载计算）；视觉检查仅需单前视相机，LiDAR 提供几何测量。WZ01 Fitchburg：2 lanes/2 ways，左车道封闭，TA-30，AADT 19,700（合流渐变段、箭头板）；WZ02 Madison：6 lanes/2 ways，右车道封闭，TA-22，AADT 23,900（提前警告牌、合流牌、箭头板）；WZ03 Madison：2 lanes/2 ways，对向车道封闭，TA-19，AADT 3,700（渠化设施簇）。六巡检域：lane-closure layout、advance-warning signs、channelization、transition & taper geometry、conditional active devices、conditional termination area。
- **评测**：5 模型（GPT-5.6 Luna、GPT-5.6 Sol、GPT-4.1、GPT-6 Astra、Qwen3-VL-32B Thinking 4-bit）×5 配置（KG+BM25、KG+Dense、KG only、BM25 only、Dense only）×3 施工区=**75 evaluations**；固定参考集 15/14/16=**45 条**（六域），评测前人工按 MUTCD 核对；report evaluation 用 GPT-5.6 Luna 做取证/评估/报告合成；人工对照 MUTCD 条款与现场证据复核；WZ01 两个锥桶状况发现作为供给证据输入。

| 结果（论文，未实测） | 数值 | 说明 |
|---|---|---|
| 候选 recall（Table 3） | KG+BM25 / KG+Dense / KG only 均 **86.7%**；BM25 only **15.6%**；Dense only **26.7%** | 86.7%=39/45；比 keyword +71.1pp、semantic +60.0pp；分母 pooled 45 项 |
| Final reference coverage（Table 3，分母225=45×5） | KG+Dense **66.2%**；KG+BM25 60.4%；KG only 60.9%；BM25 9.3%；Dense 16.4% | 注册/匹配数：KG+Dense 311/149；KG+BM25 280/136；KG only 236/137；BM25 50/21；Dense 57/37 |
| 分区 KG+Dense（Table 4） | WZ01 **81.3%**、WZ02 **70.0%**、WZ03 **48.8%** | KG only 77.3/61.4/45.0；KG+BM25 78.7/64.3/40.0；BM25 10.7/12.9/5.0；Dense 18.7/20.0/11.3；KG+BM25 与 KG+Dense 在15个模型-场景对比均胜对应 standalone |
| 按模型 KG+Dense（Table 5） | GPT-6 Astra **82.2%**（100.0/78.6/68.8）；GPT-5.6 Sol 75.6%；GPT-5.6 Luna 68.9%；Qwen 53.3%；GPT-4.1 51.1% | 敏感性（Table6 KG+Dense−KG+BM25）：pooled +5.8pp/equal +5.7pp/leave-model-out +2.2~+7.8/leave-zone-out +4.1~+7.3/子集+1.5 |
| 评估覆盖（Table7，GPT-5.6 Luna） | WZ01 19项（16 satisfied/2 deficient/1 not assessed/0 inapp）**94.7%**；WZ02 13项（9/2/0/2）**100.0%**；WZ03 11项（9/0/2/0）**81.8%** | 平均 **92.2%**；coverage=适用项中被判 satisfied/deficient 比例 |
| 案例细节 | WZ01 两锥桶反光带磨损/剥落（§6K.01¶14–15）2 deficient；渠化间距30相邻对；提前警告牌间距270.8/249.8/219.4ft vs 100ft；渐变段158.7ft vs 最小140.9ft（9.39ft lane/30mph）；§6H.02¶1 not assessed | WZ02 标志顺序 ROAD WORK AHEAD/RIGHT LANE CLOSED AHEAD/merge（TA-22）；牌间距284.3/258.3ft vs100ft；渠化最大间隙12.57m<15.24m（17 pairs）；164次观测/25可靠多帧对象；渐变段41.02m vs 44.56m 短3.54m/7.95%，两项 taper 均 deficient；2 条件条款 inapplicable。WZ03 对向封闭/本向开放→TA-19 satisfied；渠化40ft切线阈值（20mph输入）；2项 not assessed（Table6B-1 牌间距缺稳定连续独立牌位置；§6K.06¶1 桶特征缺尺寸/材质/标记证据） |

---

## 3. 代码级审计/许可/边界

1. **审计**：CPU-only arXiv abs/PDF/GitHub 检索（2026-12-16）；无 repo/代码/KG/参考清单/权重/项目 URL；GitHub 标题检索 0；无数据发布声明；无 GPU/CARLA/LLM API；snapshot 仅元数据 `FACTS.json`/`repo_audit.json`/`ABSTRACT.md`/`SOURCE.md`。
2. **许可**：paper **CC BY 4.0**；无代码/KG/数据许可可审；MUTCD 11th/Wisconsin Work Zone Field Manual、OpenAI 模型配置、Qwen3-VL-32B Thinking、Blackwell/车载传感器等上游条款独立；论文许可不覆盖未发布代码/数据。
3. **局限**：不是驾驶模型/规划器/CARLA 仿真；真实世界巡检数据，仅 3 个 Wisconsin 施工区、45 条人工核对参考项、5 模型/5 配置；报告评估仅 GPT-5.6 Luna，人工复核无 inter-rater/准确率统计；WZ01 锥桶状况由人工提供证据；未评估项仍缺证据；平台为两辆 Lincoln（相机+多线 LiDAR+GNSS/IMU），不是 S7 fixed-rig 6V 1600×900+radar/LiDAR 或 CARLA0.9.16；无 S5 LEAD/ConstructionObstacle/InvadingTurn 路线语义或教师数据；paper-only 无法复现。

---

## 4. 对 S7/S5 的判断

**S5/S7：施工区标准/知识图谱/证据规划巡检 watchlist，不是部署候选/教师。**
- 可借鉴：① S5 work-zone 合规语义：MUTCD TA 布局（TA-30/TA-22/TA-19）、渐变段长度、标志间距、渠化设施间距/状况、强制 vs 指导性条款；② 证据先于结论（satisfied/deficient/not assessed/inapplicable）与缺失证据显式记录、逐条 source/evidence 链接的可追溯报告结构；③ 知识图谱保留手册结构（TA/条款/表/交叉引用）优于纯 BM25/dense 检索的实验结论（KG 86.7% vs 15.6/26.7）；④ 对 S5 evaluation/report 的可审计字段设计有参考价值。
- 不可直接用于 S7/S5：非 planner/6V 模型/教师；无 CARLA、无真实 S5 route/LEAD ActiveScenario/ConstructionObstacle/InvadingTurn；paper-only 无代码/KG/参考清单/数据；依赖专有模型与手册；3 个施工区/45 项/人工复核有限；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_work_zone_inspection_contract.py` 已运行通过（读 snapshot/论文事实，无 GPU/CARLA/LLM/权重/数据）：

```text
OK: Work-Zone Inspection paper/license/contract check (CPU only).
  arXiv 2612.20481v1 (2026-12-13, 16 pages/4 figures/7 tables, cs.RO primary/cs.AI/cs.CV/eess.SY; CC BY 4.0; no venue; UW-Madison/Texas A&M)
  paper-only: no public repo/code/KG/checklists/weights/project URL found (GitHub search 0); data from 2 Lincoln sedans/3 Wisconsin work zones not released
  four-stage standards-guided agentic AI work-zone inspection (MUTCD 11th + Wisconsin manual KG; layout selection/retrieval+requirements/evidence assessment/report)
  results: KG candidate recall 86.7% vs BM25 15.6%/Dense 26.7%; KG+Dense final reference coverage 66.2%; GPT-6 Astra highest 82.2%; assessment coverage 94.7/100/81.8% avg 92.2%
  real-world inspection not CARLA/planner/S5 teacher; no S7 fixed-rig6V+radar/LiDAR; GPT-5.6 Luna/Sol/GPT-4.1/GPT-6 Astra/Qwen3-VL-32B; watchlist; 未实测
```

事实文件：`repos/ad_models/work_zone_inspection/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.20481v1、16页/4图/7表、CC BY 4.0、作者/单位、无 venue；paper-only 无公开 repo/代码/KG/权重/数据（GitHub 检索0）；
- 四阶段流程、MUTCD 11th+Wisconsin 手册 KG/BM25/E5 dense、3 个 Wisconsin 施工区、5 模型×5 配置×3 场景=75、参考集45；
- 结果 Table3–7（86.7%/66.2%/82.2%/92.2% 与案例数字）、局限与 S5/S7 非部署边界。

### 没证明

- 代码/KG/参考清单/真实施工区数据可用性或复现；模型 API/agent 实际运行；报告正确率/评分者一致性；CARLA/S5 教师或 S7 fixed-rig 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.20481>
- `repos/ad_models/work_zone_inspection/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_work_zone_inspection_contract.py`
