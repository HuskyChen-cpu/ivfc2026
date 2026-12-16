# Argonaut：证据感知的多模态自动驾驶场景挖掘（密歇根大学；LLM 查询规划 + 符号原子函数匹配 + VLM 视觉推理；AV2 Scenario Mining Challenge 1st Log BA/HOTA-Track；CC BY 4.0；代码 Coming Soon；scenario-mining watchlist）

更新：2026-12-16  
来源：arXiv **2612.23374v1**（2026-12-14；cs.CV 主类 + cs.ET；PDF **39 页**；HTML **8 表/6 图**；paper **CC BY 4.0**；arXiv 无 comments/venue；项目页 `https://michigan-traffic-lab.github.io/Argonaut/` 称 CVPR 2026 Argoverse 2 Scenario Mining Challenge）；作者 Zhijie Qiao、Xiangzhong Ye、Kunda Yang、Jiawei Wang*（通讯）、Henry X. Liu*（通讯）（Dept. of Civil and Environmental Engineering；Transportation Research Institute, University of Michigan, Ann Arbor）；**paper/project-page only**：arXiv abs/HTML/PDF 无代码 repo 链接；项目页显示 **Code (Coming Soon)** 与交互 demo；论文称源码将在发表后公开；GitHub 检索 Argonaut/Evidence-Aware Multimodal Scenario Mining **0 匹配**（2026-12-16）；snapshot 仅 4 元数据文件；无 Argoverse 2/VLM API/权重/数据/GPU/CARLA 本地运行（**未实测**）。  
结论先行：Argonaut 是**从海量多模态自动驾驶日志中用自然语言检索事件的场景挖掘框架**（非 planner/CARLA 环境）：给定自由形式自然语言查询，**LLM query planner** 判断查询所需证据并选择检索通路：① **Symbolic matching**（结构化证据：actor motion/map geometry）：把开放描述翻成 **33 个预定义原子函数**（如 mobile、acceleration、braking、turning left/right、U-turn、left/right lane change、nudge left/right、stopped、parked、near intersection 等）的逻辑组合，在 3D tracks/HD maps 上确定性求值；可选 **BEV verification** 标记/剔除假阳性；② **Visual reasoning**（视觉证据：物体外观/场景上下文）：VLM 直接在相机画面上定位事件，并把观察到的 actor 链接到 3D tracks；可做前视/全相机选择（camera selection）；上游 perception/tracking 提供 3D tracks/actors；输出匹配的日志、事件时间戳、参与 actor 的 3D 轨迹/身份。评测是 CVPR 2026 **Argoverse 2 Scenario Mining Challenge（RefAV）**：官方 test 1,500 query-log pairs（测试 GT 不公开，由官方 server 评分）；validation 1,500 pairs，其中 Argonaut 路由 symbolic 1,262 pairs / visual reasoning 238 pairs；指标 HOTA-Temporal、HOTA-Track、Timestamp Balanced Accuracy (BA)、Log BA；baseline 含 SM-Agent/RefProg/MICTeam/badr/lazydogs/blackTea/Predicate/DataClaw/Lilly/Zelos-Agent-Driving/MISI/HYU-OASIS；VLM 对比在 238 visual pairs 上（Gemini-3.8-Flash/Claude-Sonnet-5.5/GPT-6-Sol/Qwen3.5-2B/4B）；消融 all-symbolic/all-visual/w/o BEV verification/w/o camera selection/w GT perception。结果（论文/项目页，未实测）：**Table 4 官方 test split（1,500 query-log pairs）** Argonaut **HOTA-Temporal 37.04（第2，落后 HYU-OASIS 38.50 1.46）、HOTA-Track 55.11（第1，领先 HYU-OASIS 52.63 2.48）、Timestamp BA 75.50（第2，落后 MISI 77.21 1.71）、Log BA 80.75（第1，领先 DataClaw 79.10 1.65）**；RefProg 26.27/36.18/68.07/70.46；SM-Agent 23.25/31.15/66.95/67.66；DataClaw 31.40/44.40/74.05/79.10；MISI 36.38/49.32/77.21/76.26；HYU-OASIS 38.50/52.63/74.32/77.12。**Table 5 validation split（1,500 pairs）**：RefProg 21.73/30.54/66.04/67.50；**Argonaut 35.62/51.34/74.35/78.75**；symbolic matching（1,262 pairs）35.84/53.02/74.00/79.56；visual reasoning（238 pairs）35.06/46.98/75.26/76.64。**Table 6/7 VLM 对比（238 visual pairs）**：Gemini-3.8-Flash 35.06/46.98/75.26/76.64，成本 $27.56；Claude-Sonnet-5.5 32.82/45.44/74.70/77.23，$289.97；GPT-6-Sol 32.66/44.63/72.77/73.96，$256.22；Qwen3.5-2B 24.98/33.83/64.15/64.29（平均每相机窗口 1.89s）、Qwen3.5-4B 30.25/39.82/...（更低）。**Table 8 validation 消融**：Argonaut 35.62/51.34/74.35/78.75；All-symbolic 34.37/50.43/67.68/71.08；All-visual 27.00/41.23/68.22/72.43；w/o BEV verification 35.55/51.30/74.17/77.98；w/o camera selection 36.21/52.31/74.89/79.24；w/ GT perception **41.98/61.71/75.20/78.69**；All-visual 使全相机评估从 37.0% 升到 78.7%、成本从 $27.56 增至 **$308.81（约 11×）**（1,500 对中 320 仅前视 vs 1,180 全相机）。论文重点项目例包括 construction workers walking across road、construction cone indicating damage to road、pedestrian at crosswalk with back to road、bus with pedestrians waiting right、motorcycles at stop sign、car turning right、ego approaching crossing pedestrians、stop sign attached to back of school bus 等；项目页 demo 从 Argoverse 2 validation split 检索并提醒 Argonaut 可能出错。局限：每条 query 整体走单一通路；混合结构化时空条件与视觉线索的查询会被全部送往 visual reasoning，VLM 对空间/运动学约束解析较弱，需未来级联符号+VLM 或增加 VLM 视觉原子函数；actor grounding 受上游 perception 质量限制（GT perception 使 HOTA-Temporal 35.62→41.98、HOTA-Track 51.34→61.71）；无代码发布（Code Coming Soon/发表后）；仅 Argoverse 2 日志/benchmark，非闭环/CARLA；依赖商业 VLM API/Qwen 与 AV2 数据；test GT 不公开；无本地数据/API/GPU/CARLA 运行。**S7/S5 场景挖掘/数据集策展 watchlist**（自然语言证据感知路由：确定性符号检索 3D tracks/HD maps + VLM 视觉推理；对 S5/S7 稀有施工/VRU/道路事件采集和评测集构建有借鉴；非 S7 fixed-rig 可部署/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Argonaut: Evidence-Aware Multimodal Scenario Mining for Autonomous Driving** |
| arXiv/状态 | **2612.23374v1**（2026-12-14；cs.CV/cs.ET；PDF 39 页；HTML 8 表/6 图；paper **CC BY 4.0**；arXiv 无 comments/venue；项目页称 CVPR 2026 Argoverse 2 Scenario Mining Challenge） |
| 作者/单位 | Zhijie Qiao、Xiangzhong Ye、Kunda Yang、Jiawei Wang*（通讯）、Henry X. Liu*（通讯）（Department of Civil and Environmental Engineering；Transportation Research Institute, University of Michigan） |
| 代码/数据 | **paper/project-page only**：项目页 `https://michigan-traffic-lab.github.io/Argonaut/` 显示 **Code (Coming Soon)** 与 demo；论文称源码将在发表后公开；GitHub 检索 0（2026-12-16）；snapshot 4 元数据文件；外部 Argoverse 2 Sensor Dataset/RefAV benchmark/HD maps/3D tracks 与商业 VLM API（Gemini/Claude/GPT）/Qwen 条款独立 |
| 运行/数据 | Argoverse 2 Scenario Mining Challenge 1,500 query-log pairs test/validation（validation symbolic1,262+visual238）；test GT 不公开；上游 perception/tracking + LLM query planner + symbolic 33 atomic functions + VLM；无本地 Argoverse/VLM API/GPU/CARLA |

---

## 2. 方法/结果（论文/项目页，未实测）

- **方法/协议**：见上（LLM planner 按证据路由 symbolic matching/VLM visual reasoning；33 原子函数；AV2 RefAV 1,500 pairs；四指标；VLM/消融）。
- **结果表**：

| 结果（论文/项目页，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 4 test split 1,500 pairs | Argonaut **37.04/55.11/75.50/80.75**（HOTA-Temporal/HOTA-Track/Timestamp BA/Log BA）；RefProg 26.27/36.18/68.07/70.46；SM-Agent 23.25/31.15/66.95/67.66；DataClaw 31.40/44.40/74.05/79.10；MISI 36.38/49.32/77.21/76.26；HYU-OASIS 38.50/52.63/74.32/77.12 | Log BA 第1（+1.65）、HOTA-Track 第1（+2.48）；Timestamp BA 第2（-1.71）、HOTA-Temporal 第2（-1.46） |
| Table 5 validation 1,500 pairs | RefProg 21.73/30.54/66.04/67.50；Argonaut 35.62/51.34/74.35/78.75；symbolic 1,262 pairs 35.84/53.02/74.00/79.56；visual 238 pairs 35.06/46.98/75.26/76.64 | 两通路分别统计；visual 的 Timestamp BA 更高但 HOTA-Track/Log BA 较低 |
| Table 6/7 VLM 对比 | Gemini-3.8-Flash 35.06/46.98/75.26/76.64 $27.56；Claude-Sonnet-5.5 32.82/45.44/74.70/77.23 $289.97；GPT-6-Sol 32.66/44.63/72.77/73.96 $256.22；Qwen3.5-2B 24.98/33.83/64.15/64.29 1.89s；Qwen3.5-4B 30.25/39.82/... | 238 visual query-log pairs；商业 VLM 在成本/精度间权衡，Qwen 本地模型较低 |
| Table 8 消融/局限 | Argonaut35.62/51.34/74.35/78.75；All-symbolic34.37/50.43/67.68/71.08；All-visual27.00/41.23/68.22/72.43；w/o BEV35.55/51.30/74.17/77.98；w/o camera selection36.21/52.31/74.89/79.24；w/GT perception41.98/61.71/75.20/78.69；all-visual $308.81（11×） | 混合 query 整体走单通路；actor grounding 受 perception 限制；Code Coming Soon；仅 AV2 logs；非 planner/CARLA/S7/S5；未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：arXiv abs/HTML/PDF 有项目页链接但无代码 repo 链接；项目页 `https://michigan-traffic-lab.github.io/Argonaut/` 显示 **Code (Coming Soon)** 与 demo；论文称 source code will be made available upon publication；GitHub 检索 Argonaut/Evidence-Aware Multimodal Scenario Mining **0 匹配**（2026-12-16）；snapshot 仅 4 元数据文件；`test_argonaut_contract.py` 通过；paper **CC BY 4.0**；外部 Argoverse 2/RefAV benchmark/HD maps/3D tracks 与商业 VLM API/Qwen 条款独立；无代码/权重/数据/本地运行。
2. **代码级边界**：无代码可 AST/执行/复现；Table 1–8/test/validation/VLM/ablation 结果仅论文/项目页报告；无法验证 atomic function API、BEV verification、camera selection 或 demo 复现。
3. **边界**：仅 Argoverse 2 driving logs 场景挖掘/benchmark，非闭环/CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone；依赖商业 VLM API 或 Qwen 模型及 AV2 数据；混合结构化+视觉查询路由到 visual 通路导致空间/运动学精度较弱；actor grounding 受 perception 影响；test GT hidden。

---

## 4. 对 S7/S5 的判断

**S7/S5：场景挖掘/数据集策展 watchlist，不是部署候选/教师。**
- 可借鉴：① 自然语言 query → 证据感知路由：结构化运动/地图约束用确定性 33 原子函数在 3D tracks/HD maps 上求值，外观/场景上下文用 VLM 视觉推理，兼顾准确率与成本；② 可选 BEV verification 剔除假阳性（消融中移除使 Timestamp BA -0.18、Log BA -0.77）；③ camera selection 控制 VLM 成本（all-visual 成本 11×，且全相机比例增加）；④ 直接面向稀有事件（施工人员穿越、施工锥桶损坏道路、行人/公交/停车标志等）的大规模日志检索，可作为 S5/S7 稀有施工/VRU 场景采集与评测集构建工具；⑤ 明确 test GT hidden、上游 perception/actor grounding、mixed query 路由与 Code Coming Soon caveat。
- 不可直接用于 S7/S5：无代码/数据发布；仅 Argoverse 2 日志/benchmark，非 CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone；依赖商业 VLM API/Qwen 与 AV2 数据；非 S7 planner/S5 教师；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_argonaut_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/PDF/项目页/元数据，无代码/Argoverse/VLM API/GPU/CARLA）：

```text
OK: Argonaut paper/project-page metadata/license contract check (CPU only).
  arXiv 2612.23374v1 (2026-12-14, cs.CV/cs.ET; PDF 39 pages/8 tables/6 figures; CC BY 4.0; University of Michigan; AV2 Scenario Mining Challenge; no arXiv venue/comments)
  paper/project-page only: project page https://michigan-traffic-lab.github.io/Argonaut/ shows Code (Coming Soon) + demo; paper says source code upon publication; GitHub search 0 on 2026-12-16; snapshot 4 metadata files; no code/data/Argoverse/VLM/GPU/CARLA
  method: evidence-aware multimodal natural-language scenario mining: LLM query planner routes structured actor-motion/map geometry to deterministic symbolic matching over 33 atomic functions/3D tracks/HD maps (+optional BEV verification), appearance/context to VLM visual reasoning over camera windows (front/all-camera selection) with actor-to-3D-track linking; outputs matching logs/timestamps/actor tracks
  results (paper/project): test 1,500 query-log pairs Argonaut HOTA-Temporal37.04(2nd,-1.46)/HOTA-Track55.11(1st,+2.48)/TimestampBA75.50(2nd,-1.71)/LogBA80.75(1st,+1.65) vs RefProg26.27/36.18/68.07/70.46; validation1,500 RefProg21.73/30.54/66.04/67.50/Argonaut35.62/51.34/74.35/78.75/symbolic1,262pairs35.84/53.02/74.00/79.56/visual238pairs35.06/46.98/75.26/76.64; VLM238 Gemini-3.8-Flash35.06/46.98/75.26/76.64 $27.56 vs Claude-Sonnet-5.5 32.82/45.44/74.70/77.23 $289.97/GPT-6-Sol32.66/44.63/72.77/73.96 $256.22; ablation all-symbolic34.37/50.43/67.68/71.08 all-visual27.00/41.23/68.22/72.43 w/oBEV35.55/51.30/74.17/77.98 w/oCameraSel36.21/52.31/74.89/79.24 GTperception41.98/61.71/75.20/78.69 all-visual cost$308.81 11x
  caveats single pathway per query; mixed structured+visual to visual less accurate spatial/kinematic; actor grounding bounded by upstream perception; test GT hidden; code Coming Soon/not released; AV2 logs/commercial VLM APIs only; not planner/CARLA0.9.16 closed-loop/B2D/fixed-rig6V/S5/LEAD; scenario-mining/dataset-curation watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/argonaut/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.23374v1、cs.CV/cs.ET、PDF 39 页/8 表/6 图、CC BY 4.0、密歇根大学、项目页/CVPR 2026 AV2 Scenario Mining Challenge；
- 无代码 repo，项目页 Code Coming Soon，论文称发表后公开；GitHub 检索 0；snapshot 4 元数据文件，无代码/数据/VLM/权重；
- 方法/1,500 pairs test/validation/VLM/消融/局限与无 CARLA0.9.16/B2D/S7/S5 边界。

### 没证明

- Argonaut 代码发布/demo 复现、atomic functions/BEV verification/camera selection 实现、Argoverse 2 数据与商业 VLM API 运行、Table 4–8 复现、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.23374>
- <https://michigan-traffic-lab.github.io/Argonaut/>
- `repos/ad_models/argonaut/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_argonaut_contract.py`
