# Used Is Not READ / READ + Unboxed（arXiv 2612.01612v1；TU Munich；READ=Replace/Erase/Anchor/Degrade 输入干预 + 参考读者，Unboxed=LiDAR 可观测但 supplied detections 未覆盖的 occupancy/clearance 基准；Qwen3-VL 2B/8B + InternVL3.5-2B；nuScenes-val 149 scenes/2,096 occupancy questions + 3,960 object QA + 100 scenes supplied-object；grid-text 69.1%（+14.1 vs 55.0 no-grid，低于 94.0 reference），map swap loss 17.2/仅 63% 跟随 donor；去重建训练 +9.9；LiDAR+相机雾降到 51.7%；22 表/23 图，paper arXiv nonexclusive-distrib 1.0；无自有代码/权重/数据 URL，Appendix F supplementary package only + 承诺 release，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 传感器 grounding/VLM 评测 watchlist）

更新：2026-12-19  
来源：arXiv **2612.01612v1**（提交 2026-12-01；cs.CV 主类 + cs.RO；无 comments；无 journal ref；HTML **22 表/23 图**（Tables 1–22；Figures 1–23）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；8 作者 Finn Rasmus Schäfer、Kaan Becker、Yuan Gao、Dingrui Wang、Mattia Piccinini、Johannes Betz（Professorship of Autonomous Vehicle Systems, TU Munich）、Stephan Günnemann、Sebastian Schmidt（Data Analytics and Machine Learning Group, TU Munich）；HTML 仅打印 `finn.schaefer@tum.de`；无自有项目页/代码/权重/数据 URL（HTML 仅外部 OpenPCDet 链接）；Appendix F 称 supplementary code package 含 manuscript sources/frozen numerical snapshots/CPU generators（不含 trained weights/raw per-example predictions），承诺公开 release adapters/preprocessing/splits/prompts/interventions/reference readers/scorers/predictions 但 review 期间不可用；2026-12-19 GitHub 精确标题/相关短语搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：移除/替换传感器输入只能证明模型**用了**它，不能证明模型**读准了**它。**Used Is Not READ** 提出 **READ**（Replace、Erase、Anchor、Degrade）输入干预协议 + rule-based/trained **reference readers**，联合测任务准确率、测量报告精度、传感器依赖与鲁棒性；并提出 **Unboxed** 基准：LiDAR 已观测到道路区域存在障碍，但 supplied detections 没有框（boxes 对 non-box occupied 仅 0.03，raw LiDAR sweep 0.97）。VLM 看到同一 top-down LiDAR grid 的 learned tokens（aligned/unaligned）、image、grid text 或 obstacle list + 6 相机；Qwen3-VL 2B（1,000 updates）/8B、InternVL3.5-2B；nuScenes-val 149 scenes/2,096 occupancy questions（dark/blurred cameras，chance 50%）、3,960 object questions、100 scenes supplied-object（1,895 far objects ≥15m、2,231 radar objects，chance 1/3）。结果（论文 HTML v1，**未实测**）：**Table 3 occupancy**（dark camera）detections tokens 55.0、aligned tokens 56.5、text 62.8、+map aligned tokens 58.9、unaligned tokens 68.8、image 64.7、**grid text 69.1**、obstacle list 86.0；reference box reader 49.1、map rule 84.9、list rule 84.8、**map probe 94.0**。grid text 比 no-grid 高 14.1 点、低于 probe 24.9 点；**map replacement 降 17.2 点但仅 63% 跟随 donor**；**reconstruction training 损害 learned vectors**（aligned tokens 相对 grid text −10.1；跳过重建 tokens 68.8，+9.9；detection-token object QA −7.2）；**相机+LiDAR 雾**使 grid-text 降 17.9 到 **51.7%**（map rule 84.9→60.8，correct-free 70.3→24.8，occupied recall 96.8）；相机 removal 损失大于 replacement（unaligned tokens 0.38 swap/1.89 black/9.67 removal，答案变化 4.74%）。**Table 12** velocity tokens 58.1% vs text 87.8%（direction 相近）；**Table 5 supplied-object 8B**：LiDAR-only far ≤2m 0.805/radar-only 0.076/joint 0.809；motion BA LiDAR .479/radar .861/joint .836；≤1m/s radar .905/joint .866；zero-LiDAR 训练把缺 LiDAR velocity 从 32.9→89.3%（+56.4）；attention 选择 ρ=.75/range ρ=−.50（探索性）；21/87 选对物体仍 range 错 >2m。局限：仅 LiDAR-supported occupancy 与测试模型/任务，**非 traversability/closed-loop driving**；2B 与 8B 模型/输入/训练/参考差异原因未定；attention 仅观察性；reconstruction 可伤害报告；fog 连 reference reader 都降级；无代码/权重/数据；无 nuScenes/Qwen3-VL/InternVL/GPU/CARLA 运行；**未实测**。**S7/S5 驾驶 VLM sensor-grounding/READ 干预/reference reader/LiDAR occupancy/missing-sensor 训练 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Used Is Not READ: Testing LiDAR and Radar Grounding in Driving VLMs**（READ + Unboxed） |
| arXiv/状态 | **2612.01612v1**（2026-12-01；cs.CV 主类+cs.RO；无 comments；无 journal ref；HTML **22 表/23 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Finn Rasmus Schäfer、Kaan Becker、Yuan Gao、Dingrui Wang、Mattia Piccinini、Johannes Betz（AVS, TU Munich）；Stephan Günnemann、Sebastian Schmidt（Data Analytics and ML Group, TU Munich）；HTML 仅 finn.schaefer@tum.de |
| 项目/代码/许可 | 无自有项目页/代码/权重/数据 URL；HTML 仅外部 OpenPCDet 链接；Appendix F supplementary code package（不含 weights/raw predictions）+ 承诺 public release（review 期间不可用）；GitHub 搜索 0；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0；外部 nuScenes/Qwen3-VL 2B/8B/InternVL3.5-2B/LLaVA-style/OpenPCDet 等各自条款未下载 |
| 方法/评测 | READ（Replace/Erase/Anchor/Degrade）+ reference readers；Unboxed（LiDAR 可见但无检测框的 occupancy/clearance/obstacle）；Qwen3-VL 2B/8B + InternVL3.5-2B；nuScenes-val 149 scenes/2,096 occupancy + 3,960 object QA + 100 scenes supplied-object；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **READ**（Table 1）：Replace（换另一场景输入）、Erase（移除/遮盖/置零）、Anchor（与 rule-based/trained reference readers 同证据对比）、Degrade（按给定严重度损坏：暗/模糊/雾/夜/雨）；联合任务准确率、测量报告、依赖、鲁棒性。
- **Unboxed**：问 LiDAR 观测到但 supplied detections 缺失的障碍区域；VLM 获得 top-down LiDAR grid（learned tokens aligned/unaligned、image、grid text、obstacle list）+ 6 相机；reference readers：box reader、map rule、list rule、map probe（无 LM）。Qwen3-VL 2B（scene，6 相机，1,000 updates）、8B（supplied object）、InternVL3.5-2B zero-shot；LLaVA-style reconstruction + task training（learned tokens 先重建输入再 task）。
- **Data/eval**：occupancy 149 val scenes/2,096 questions（dark/blurred cameras，chance 50%；Table 2 独立 pool：1,315 box occupied/719 no-box occupied/2,034 free；Table 6 clearance/occupancy/obstacle）；object QA 3,960 dev clean questions（7 类型）；supplied-object 8B 100 val scenes 3 seeds（1,895 far objects ≥15 m；2,231 radar objects，chance 1/3）；相机替换/blank/移除、相机+LiDAR 模拟雾、夜间/雨、LiDAR 投影到相机、InternVL3.5-2B zero-shot；30% motion questions LiDAR zero 训练；120 dev questions layer-18 attention replay。
- **Table 2 answerability**（prior/boxes/LiDAR）：occupied annotation box .53/.99/.98；occupied no box .46/.03/.97；free .49/.98/.65。
- **Table 3 occupancy**（clean/dark/no cameras/missed box/map-swap loss/probe-normalized/object QA）：box reader 49.1/49.1/49.1/49.1/-/-/94.8；map rule 84.9/84.9/84.9/84.8/-/79/-；list rule 84.8/84.8/84.8/84.7/-/79/-；map probe 94.0/94.0/94.0/93.9/-/100/-；det tokens 56.7/55.0/53.8/53.3/-/11/84.3；aligned tokens 57.0/56.5/57.3/51.1/-/15/77.1；text 64.7/62.8/62.2/55.8/-/29/92.9；+map aligned tokens 60.7/58.9/57.1/57.3/7.5/20/84.1；unaligned tokens 70.3/68.8/60.6/66.8/16.7/43/83.9；image 67.3/64.7/66.3/63.0/9.9/33/84.3；grid text 70.9/69.1/70.6/66.6/17.2/43/84.3；obstacle list 86.2/86.0/85.5/82.8/32.2/82/84.3；+sweep in camera views 56.5/55.3/55.9/53.7/0.4/-/84.3。
- **Table 4 camera**（swap/removal/answer-change%）：aligned .64/3.63/3.21；unaligned .38/9.67/4.74；image .78/1.04/5.39；grid text −.03/.31/3.59；obstacle list −.19/.72/2.19；unaligned replacement .38、black 1.89、removal 9.67；答案变化 4.74%（2.56% 对→错、2.18% 错→对）。
- **Fog**：相机雾 <2 点；相机+LiDAR 雾使 grid text 降 17.9 [13.5,22.0] 到 **51.7%**；map rule 84.9→60.8（correct-free 70.3→24.8，occupied recall 96.8）。
- **Table 5 supplied-object 8B**（far ≤2m / motion BA / velocity ≤1m/s）：LiDAR .805/.479/.530；Radar .076/.861/.905；joint .809/.836/.866；joint LiDAR dropout .807/.824/.854；donor 跟随 LiDAR distance 99.1%/radar velocity 87.2%；zero LiDAR 伤 velocity；30% LiDAR-zero 训练使缺 LiDAR velocity 32.9→89.3（+56.4 [49.3,63.5]）。
- **Table 12 object QA**（Field/Text/Tokens/Aligned）：read range 100/100/80.2/88.7；read class 100/100/100/100；read sector 100/99.3/97.5/94.7；address range 100/100/85.8/94.7；address class 100/100/100/99.8；address sector 100/98.7/97.8/94.5；select nearest 100/95.8/89.2/73.7；select nearest of class 100/96.4/86.5/72.6；motion single dir 86.7/85.8/88.1/80.4；motion single vel 89.3/87.8/58.1/52.3；motion addr dir 86.7/85.8/88.4/80.4；motion addr vel 89.3/88.0/58.2/50.1；select nearest approaching 87.8/85.2/81.1/71.2。
- **Attention/错误**：reference-object attention share 与正确选择 ρ=.75、选择正确后 range 误差更小 ρ=−.50（探索性/观察性）；21/87 选对仍 range 错 >2m；wrong selection 28–40% 因 sector boundary；错误命名偏向近物（median distance rank 4–10 vs 11–23 随机）；label 重排改 266/351 答案；donor object 改 248/400。
- **局限**：仅 LiDAR-supported occupancy 与被测模型/任务，非 traversability/closed-loop driving；2B/8B 模型/输入/训练/参考差异原因未定；attention 关联仅探索/观察，不证明因果；reconstruction 可伤害报告；fog 连 reference readers 也降级；LLM usage 声明报告生成式 AI 用于写作/代码/数据与 reviewer 反馈；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无自有项目页/代码/权重/数据 URL；HTML 仅外部 OpenPCDet 链接；Appendix F supplementary code package（manuscript sources/frozen numeric snapshots/CPU generators；不含 trained weights/raw predictions）+ 承诺 public release（review 期间不可用）；2026-12-19 GitHub 搜索 total_count 0；snapshot 4 metadata files only。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无代码/权重 LICENSE；外部 nuScenes/Qwen3-VL 2B/8B/InternVL3.5-2B/LLaVA-style/OpenPCDet/其他 VLM 检测器等各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：arXiv v1 abs/HTML（22 表/23 图；无 comments）+ GitHub 搜索 0；snapshot 4 metadata files only；无代码可执行；无 nuScenes/Qwen3-VL/InternVL3.5/OpenPCDet/RTX PRO 6000/H100/RTX 5090/A100/GPU/CUDA/CARLA 运行；无 caches；`test_used_is_not_read_contract.py` 通过。
4. **边界**：nuScenes 离线驾驶 VLM sensor-grounding/QA 评测研究；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：驾驶 VLM sensor-grounding 评测、READ 输入干预+reference readers、LiDAR occupancy beyond detections、supplied LiDAR+radar 物体 embedding、missing-sensor 训练 watchlist；不是部署策略/教师。**
- 可借鉴：区分“用了输入”与“读准了输入”：Replace/Erase/Anchor/Degrade + rule/trained reference readers + task accuracy/measurement reporting/dependence/robustness 联合指标；Unboxed 构造 boxes 无法回答但 LiDAR 可回答的 non-box occupied/free/clearance 问题；grid text vs learned tokens vs image vs obstacle list 输入编码对比；map-swap sensitivity vs donor-follow rate；缺失/退化输入训练（LiDAR zero 30% 使缺 LiDAR velocity 32.9→89.3）；supplied-object embedding 的 LiDAR 距离/radar 运动分工；attention replay 与错误分析。
- 不可直接用于 S7/S5：仅 nuScenes 离线 Q&A/occupancy 探针，非 CARLA/闭环/规划/策略/教师；2B/8B 结论差异原因未定；无公开代码/权重/数据（仅 supplementary package 与承诺 release，当前不可用）；需要 nuScenes/Qwen3-VL/InternVL3.5/OpenPCDet 与多型号 GPU；非 S7 fixed-rig 6V+5 radar/S5 施工区/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_used_is_not_read_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- snapshot 仅 4 个元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、`__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、未实测、S7/S5 路线断言通过。
