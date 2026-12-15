# DriveMCP：MCP 工具编排的监管感知主动 ADAS（Rules/Weather/Peykan/OSM；107 held-out tasks 86.9% vs47.7/63.6；CARLA0.9.16 applicable-limit 89.1% vs65.8%，提前≥10s提醒84.4% vs5.6%；前视960×540+标志1280×720、human-in-the-loop、无代码，CARLA0.9.16 regulatory watchlist）

更新：2026-12-16  
来源：arXiv **2609.17247**（提交历史 v1 2026-09-15/v2 2026-12-13；2026-12-16 取到的 PDF 为12页/5图/4表、标题 "DriveMCP: An Agentic AI Framework for Advanced Driver Assistance Systems"，cs.RO；comments **Submitted to IEEE T-ITS**，无录用/venue 声明；paper **arXiv nonexclusive-distrib 1.0**；**注意 arXiv abs 页即使在 v2 URL 仍显示旧/单数标题 "Advanced Driver Assistance System" 与旧版 DriveLM/VLM/RSS 摘要，与 PDF v2 的监管感知107任务/CARLA0.9.16内容不一致，已标记 metadata/PDF mismatch**）；作者 Farzad Nadiri、Mehdi Cina、Ahmad B. Rad（Department of Mechatronics Engineering, Simon Fraser University, Burnaby, BC, Canada）；**paper-only：无官方 DriveMCP repo/代码/权重/项目 URL**（GitHub 检索0；论文仅引用外部 Peykan 遥测 MCP repo `github.com/farzadnadiri/Peykan`，不是 DriveMCP 实现）；project-trained YOLOv8s/rulepacks/OSM route layers 未发布；无下载/无 CARLA/MCP/GPU 运行；结果均论文报告（**未实测**）。  
结论先行：监管感知驾驶辅助需要选择可靠证据、应用上下文相关规则、在限制生效前提醒司机；DriveMCP 是 **human-in-the-loop agentic AI ADAS supervisor**：以 typed **MCP** 服务组织 **Rules**（BM25+hashed char n-gram RAG 检索辖区交通法规/标志约定，版本化 rulepacks DEU-v1-CTX/GBR-v1-CTX 含 wet/night/time-window/trailer 条件、多语言标志/车牌/边界）、**Weather**（牵引/速度建议）、**Peykan**（CAN/OBD 遥测、拖车标志/诊断）和 **OSM 电子地平线**（开启未来上下文目标，无需持续运行 LLM）；状态 `s_t=(world, goals, partial plans, evidence, memory, budget)`；有界 **state-dependent deterministic evidence planner** 根据未解决条件/相关性/矛盾/新鲜度/deadline/latency 选可执行证据请求，返回证据后更新候选解释/部分计划，证据不足可 abstain；可选慢 LLM plan proposer 在关键路径之外且未用于被评估决策；限制每任务最多6 tool calls/3 replans/4s deadline/0.5s critical-path tool-latency；服务超时 Rules0.35/Weather0.20/CAN0.20s；证据过期 perception0.5s/Rules+Weather600s/CAN10s/query-cache30s；正常建议间隔6s；3s后 outcome monitor、3km/h容差、最多5 retries；**刹车请求绕过 agentic loop，经独立 deterministic gate+bounded executor**；停车距离近似 dmin=v*t_r+v²/(2 μlow g)+d0（t_r0.7s、d0=2m、Weather 返回前默认μ0.7；代码把 stopping-gap flag 叫 `rss_viol`，论文明确非完整 RSS/proper-response）；**人仍在环内控制，DriveMCP 只建议不驾驶**；不作 ISO26262/ISO21448 认证。测试：**CARLA 0.9.16** 同步 physics step0.05s/决策0.2s；城镇 Town10HD_Opt、公路/乡村 Town04；通用图像 **960×540 FOV90°**，前向标志相机 **1280×720 FOV60°**；项目自训 YOLOv8s 标志检测 mAP50 0.84/precision0.90/recall0.69（含远处小标志）；检测按 post 分组、box宽估距、1s多数投票、实测检测延迟按模拟时间施加；**不读取场景 sign list**；官方标志 artwork 按 OSM 位置插入 CARLA 图像并加透视/深度相机遮挡/夜间/雨雾/模糊；运动学 lead actor；概率模拟司机（普通标志注意0.8/龙门架0.7/停车牌0.85、1s后遵从建议0.85、desired-speed bias+4–14%、cut-in 响应无辅助1.4–2.4s/警告后0.8s、最大制动6m/s²；超速违规=>5%+2km/h持续>2s一次或停车失败）。场景：URB-RAIN/CROSS-BORDER/DYNAMIC-VSL/REG-CONTEXT 各10 runs；PROACTIVE/PRO-ROBUST 4 families×10 seeds=40 runs/config；**107 held-out tasks 来自13个设计family**（纵向任务 harness，非 CARLA）。**结果（论文，未复现）**：**107 held-out Table III** DriveMCP **93/107=86.9% [79.2,92.0]** vs fixed routing **51/107=47.7% [38.4,57.0]** vs sequenced rule planner **68/107=63.6% [54.1,72.1]**；消融 no plan revision83/77.6%、no task memory70/65.4%、no task feedback85/79.4%；全部5个注册 TASK 比较经 full-family Holm 校正显著。**CARLA REG-CONTEXT** applicable-limit correctness **89.1% vs Classic ADAS+65.8%**（+23.3pp[12.5,34.1]，Holm p=0.004）；违规 **1.49 vs2.84 per10km**（差−1.35[−2.52,−0.17]，Holm p=0.023）；去掉 context packs 50.1%，恢复 packs +39.0pp[30.2,47.9]；fixed routing 89.9%/1.19 per10km，无显著 agent 优势；unenhanced Classic ADAS 22.3%。**PROACTIVE Table IV**：限制降低前≥10s 正确提前提醒 **84.4%**（proactive deterministic rule timer）vs **5.6% reactive** vs **6.3% Classic ADAS+**；平均 lead **24.9s** vs5.8/6.1s；降速后超速 **0.43 km/h** vs0.62/0.93；建议频率 **3.24/km** vs2.62/2.74；amended deterministic-timer 对比 +78.8pp early share、post-drop −0.19km/h[−0.32,−0.06]（**非原预注册 primary**）。**PRO-ROBUST**：clean/missing/outdated horizon 提前建议84.2%/73.1%/77.6% vs reactive5.6%；missing保留+67.5pp[58.4,76.6]；outdated post-drop差−0.10km/h[−0.20,−0.01]；clean horizon 下无 post-hoc envelope 时仍 **22.8% rising-limit 机会提前升高目标**；静态 OSM 无法恢复 live gantry 值。**次要/局限**：planning contrast agent−fixed routing 违规−0.48/10km[−0.87,−0.09]，但 CRN −0.39[−0.80,+0.03] 含0，不能声称总体驾驶风险降低；VLM+RAG+Act（Qwen3-VL-4B-Instruct）仅 authority-matched 非容量/延迟/推理匹配；独立 VLM sign reader 替代在117个≥20px rendering sign encounters 上 **正确54.7%/误读7.7%/漏读37.6%**，15-pair 违规0.39→2.14/10km（辅助敏感性非主实验池）；71-query retrieval Recall@4 100%/applicable-limit accuracy96.9%，但仅41.2% unanswerable 被拒、15.5% 查询自信错误；27 implementation checks；MCP-vs-RPC transport replay 输出相似；局限：模拟司机/渲染标志/测试路线上下文、13个开发者定义family、10个复用seed blocks、同渲染器训练的YOLOv8s、emulator fault、amended/post-hoc proactive envelope、无 on-road/functional-safety certification、human在环、辅助非驾驶。**审计/边界**：**无官方 repo/代码/权重/rulepacks/OSM route**（GitHub检索0；仅外部 Peykan telemetry repo）；**单/双前视相机**（960×540 FOV90 + 1280×720 FOV60 sign camera），**无 LiDAR/radar**、非 S7 fixed-rig6V 1600×900；虽然用 **CARLA0.9.16** 但是 ADAS supervisor 非 planner/6V 模型；**无 S5 work-zone/LEAD 语义**；abs/PDF 元数据不一致；未实测；**S7/S5 监管/主动 ADAS 证据规划+确定性制动门 watchlist**（对 S7/S5 速度限制/辖区/天气/拖车合规、电子地平线未来上下文提醒、证据新鲜度/有效期、工具调用预算、建议与制动权限严格分离有参考；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveMCP: An Agentic AI Framework for Advanced Driver Assistance Systems**（abs 元数据标题仍为单数 System，PDF v2 为 Systems） |
| arXiv/状态 | **2609.17247**（提交历史 v1 2026-09-15/v2 2026-12-13；PDF 12 页/5 图/4 表；cs.RO）；paper **arXiv nonexclusive-distrib 1.0**；comments **Submitted to IEEE T-ITS**；无录用/venue 声明；**abs 摘要/标题与 PDF v2 不一致** |
| 作者/单位 | Farzad Nadiri、Mehdi Cina、Ahmad B. Rad（Simon Fraser University, Mechatronics Engineering, Burnaby BC, Canada） |
| 代码/权重 | **paper-only 无官方 DriveMCP repo/code/weights/project URL**（GitHub检索0）；仅引用外部 Peykan telemetry MCP repo `github.com/farzadnadiri/Peykan`（非 DriveMCP 实现）；project-trained YOLOv8s/rulepacks/OSM route layers 未发布；未下载/未运行 |
| 运行依赖 | CARLA 0.9.16（Town10HD_Opt/Town04）、OSM route layer、MCP Rules/Weather/Peykan services、YOLOv8s、可选 Qwen3-VL-4B-Instruct 基线、DriveLM-compatible 接口；上游条款独立 |

---

## 2. 方法/评测/结果

- **Agentic ADAS**：MCP host，typed state `(world, goals, partial plans, evidence, memory, budget)`；bounded deterministic evidence planner 选择 Rules/Weather/Peykan/OSM 证据请求；电子地平线未来上下文；刹车请求走独立 determinstic gate；human-in-loop。
- **预算/新鲜度**：≤6 tool calls/≤3 replans/4s deadline/0.5s critical-path latency；时间 Rules0.35/Weather0.20/CAN0.20s；过期 perception0.5s/Rules+Weather600s/CAN10s/query-cache30s；建议间隔6s；outcome monitor3s/3km/h/5 retries。
- **结果（论文，未复现）**：

| 指标 | DriveMCP | 对照 |
|---|---|---|
| 107 held-out tasks | **93/107=86.9% [79.2,92.0]** | fixed routing 47.7%；sequenced rule planner63.6%；no plan revision77.6%/no memory65.4%/no feedback79.4% |
| CARLA REG-CONTEXT limit correctness | **89.1%** | Classic ADAS+65.8%（+23.3pp，p0.004）；fixed routing89.9%；unenhanced Classic22.3% |
| REG-CONTEXT infractions/10km | **1.49** | Classic ADAS+2.84（−1.35，p0.023）；fixed routing1.19（无显著优势） |
| PROACTIVE early≥10s advice | **84.4%**（lead24.9s） | reactive5.6%（lead5.8s）；Classic ADAS+6.3%（lead6.1s） |
| PRO-ROBUST early advice | clean84.2%/missing73.1%/outdated77.6% | reactive5.6% |

- 次要：VLM sign reader 54.7%正确/7.7%误读/37.6%漏读，15-pair违规0.39→2.14/10km；retrieval Recall@4 100%/applicable-limit 96.9%，但unanswerable仅41.2%拒答、15.5%自信错误；premature target raises 22.8%。

---

## 3. 审计/许可/边界

1. **paper-only**：无官方 repo/代码/权重/rulepacks/OSM route；仅外部 Peykan repo；无 CARLA/MCP/GPU 运行。
2. **许可/依赖**：论文 arXiv nonexclusive-distrib 1.0；CARLA0.9.16/OSM/Qwen/YOLOv8s/外部 Peykan 条款独立；未下载。
3. **边界/局限**：human-in-loop ADAS supervisor 非 planner/6V 模型；前视960×540+sign camera1280×720，无 LiDAR/radar、非 fixed-rig6V；无 S5 work-zone；模拟司机/渲染标志/同渲染器YOLOv8s/13 family/10 seed blocks/amended proactive comparison/无 on-road/安全认证；metadata/PDF mismatch；未实测。

---

## 4. 对 S7/S5 的判断

**S7/S5：监管/主动 ADAS 证据规划 + 确定性制动门 watchlist，不是部署候选。**
- 可借鉴：① 证据过期/新鲜度窗口、tool-call/time budgets、可审计 provenance 与 abstain；② 电子地平线提前准备未来限速/辖区/天气/拖车规则（84.4% vs5.6%提前≥10s）；③ 建议与制动权限严格分离（agentic loop 不直接控制刹车）；④ CARLA0.9.16 监管/多语言/雨夜/边界场景与失败分析。
- 不可直接用于 S7：human-in-loop 辅助非驾驶策略；仅前视相机无 LiDAR/radar/fixed-rig6V；无代码/权重/rulepacks；无 S5 work-zone；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_drive_mcp_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/MCP/权重）：

```text
OK: DriveMCP paper/license/contract check (CPU only).
  arXiv 2609.17247 (v1 2026-09-15/v2 2026-12-13; PDF 12 pages/5 figures/4 tables, cs.RO; arXiv nonexclusive-distrib 1.0; Submitted IEEE T-ITS; SFU)
  paper-only: no official DriveMCP repo/code/weights/project URL (GitHub search 0); only external Peykan telemetry repo referenced; rulepacks/YOLOv8s/OSM routes not released
  metadata/PDF mismatch flagged: arXiv abs page shows older DriveLM/VLM/RSS abstract/title; PDF v2 has regulation-aware 107-task/CARLA0.9.16 results
  agentic ADAS supervisor: typed MCP Rules/Weather/Peykan/OSM, bounded deterministic evidence planner, electronic horizon, separate deterministic braking gate, human in control
  results: held-out107 tasks 86.9% vs47.7% fixed/63.6% sequenced; CARLA0.9.16 REG-CONTEXT 89.1% vs65.8% ClassicADAS+, infractions1.49 vs2.84/10km; PROACTIVE early84.4% vs5.6% reactive
  limitations simulated driver/rendered signs/13 families/10 seed blocks/same-renderer YOLOv8s/amended comparison/VLM sign reader54.7%/37.6% miss; front cameras960x540+1280x720 not S7 fixed-rig6V+LiDAR/radar; CARLA0.9.16 but ADAS supervisor not planner; no S5 work-zone; regulatory/proactive watchlist; 未实测
```

事实文件：`repos/ad_models/drive_mcp/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2609.17247 提交历史/v2 PDF 12页/5图/4表、标题/作者/单位/摘要、metadata/PDF mismatch；
- paper-only 无 DriveMCP 代码/权重（GitHub检索0；仅外部 Peykan repo）；
- 架构/预算/新鲜度/安全门、CARLA0.9.16测试设置、Table III/REG/PROACTIVE/PRO-ROBUST/secondary 数字与局限；
- 无 S7 fixed-rig6V+LiDAR/radar、无 S5 work-zone、未实测边界。

### 没证明

- DriveMCP 代码/rulepacks/YOLOv8s/OSM route 复现；CARLA0.9.16/MCP运行；S7 fixed-rig 或 S5 work-zone 迁移；实车/功能安全认证；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2609.17247>
- <https://arxiv.org/pdf/2609.17247>
- <https://github.com/farzadnadiri/Peykan>
- `repos/ad_models/drive_mcp/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_drive_mcp_contract.py`
