# BR-RoadDefects-GoPro：自动道路状况评分的标注需求与公里级验证（动作相机路面数据集 + DNIT ICM；代码级/CPU 检查；MIT code / CC BY 4.0 dataset；道路基础设施感知 watchlist）

更新：2026-12-16  
来源：arXiv **2612.18544v1**（2026-12-11；17 页/4 图/4 表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；PDF 称 Submitted December 13, 2026 to **Transportation Research Record**，无录用声明）；作者 Régis Désiré Philippe De Bel、Paulo Eduardo Palma Baptista、Rheno Batista Tormin Filho、Kethelen Amanda da Silva dos Santos、Victor Israel Anchieta de Medeiros、Mateus Reis Santos、Josiel Loureiro de Moraes、Ruan Louzada Saturnino da Silva、Steferson Ryan Venâncio Barbosa Ferreira（Concessionária Nova Rota do Oeste, Cuiabá, MT）、Raoni Florentino da Silva Teixeira*（Federal University of Mato Grosso (UFMT)，*通讯）；公开代码 repo **`raoni-teixeira/br-roaddefects-gopro`** commit **`f0097dae34338f5edf4d3406ece3474948e09c7f`**（2026-12-14，**MIT LICENSE**）；数据集 **BR-RoadDefects-GoPro** 在 **Zenodo record 24990106 以 CC BY 4.0 发布**（未下载）；模型权重未包含；CPU 静态/单元测试通过，无数据集/权重/GPU/CARLA 运行（**未实测**训练/推理）。  
结论先行：本文是**动作相机路面病害检测/裂缝分割→巴西 DNIT 公路养护状况指数（ICM/IP）公里级评分**的交通基础设施感知研究（**非 AD 规划器/CARLA 环境**）。目标：巴西联邦公路机构用屋顶/引擎盖动作相机巡检并按公里计算 ICM；研究自动系统复现路面部分 IP 需要多少标注图像。数据：GoPro Hero 13 Black（1920×1080、240fps、Linear lens、关闭 horizon lock/stabilization、1/1440s、引擎盖安装约 1.22m 高/下倾22°）在 BR-163/MT 855km 特许经营路段及 BR-364/MT、MT-010、MT-140 等处采集（日间干燥、60–80km/h、车距≥10m；按 GPS 约每5m抽帧）；CVAT 由 7 名受训实习生标注+工程师复核（18,631 帧未复核任务丢弃；3,514 重复帧保留一次）。**Compact dataset（按 recording 划分 75/10/15）Table 1**：检测 train **34,316** 图/135 recordings/2,053 potholes/25,955 patches/14,003 negatives；val 4,529/29/274/2,060/2,866；test 6,907/24/411/4,132/3,213；裂缝分割 train 11,306/85/11,530 polygons/5,411 negatives；val 2,348/22/2,809/1,001；test 1,824/12/2,325/541；学习曲线使用嵌套子集 **500/1,000/2,000/4,000/8,000**；公开释放 **8,000 训练子集+val+test**（Zenodo CC BY4.0；其余训练图因特许方决定不公开）。流程：**YOLO26s+YOLO26m+RF-DETR Medium** 集成+水平翻转 TTA+加权框融合 WBF（IoU0.55、等权，阈值/融合参数在 validation 选）；**YOLO26m-seg** 裂缝分割（2,000 图）；几何 **counting band** 按平面路面 `y−y_h=k/Z`（由相邻帧同一物体底边对估计每 recording 的 y_h/k；近行0.92h 到远行正好超出 d=5m 的条带；梯形 lane mask；物体底边落带内才计数；裂缝面积按每像素道路面积权重 Z³；验证集阈值；模型裂缝面积<1.65%/km 置零；两帧 confirmation 经考虑但未采用；最终 lane mask 在查看测试错误后向中心线收窄，作 **post hoc** 并并列报告原 mask/confirmation 变体）；ICM 配置（DNIT Resolution 6/2025-DIR）：**ICM=0.70·IP+0.30·IC**；**IP=50·P(panelas)+30·P(remendos)+20·P(trincamento)**；IC=30·P(roçada)+20·P(drenagem)+25·P(sinal.vertical)+25·P(sinal.horizontal)；level values bom0/regular0.25/ruim0.5/pessimo1（roçada 无 regular）；分类上限 30 Bom/50 Regular/70 Ruim/∞ Péssimo。公里级测试：BR-364/MT km503–541 双向 10 个未参与训练/调参的 recordings，按5m抽帧 10,206 帧（200 frames/km），移除 5 个与训练近重复公里，留 1 个 recording（5km）做 counting rules 开发集，余 **41 个-held-out公里/9 recordings** 测试（31 good/9 fair/1 poor；8 个 pothole，平均4.4 patch/km，1.8% 裂缝面积）；人工同帧标注为参考；MAE/bias/Pearson/class agreement/weighted Cohen kappa；bootstrap 2,000 次按 recording 重采。**结果（论文，未实测）**：**Table 2 学习曲线** 检测 mAP50 0.468（500）→**0.651（8,000）**→0.645（34,316）；3-seed 均值 8,000 **0.642**（0.631–0.651）vs 34,316 **0.651**（0.645–0.656）（增益0.009 小于8,000种子波动）；预先规则选 **N=8,000**（约1/4图）；pothole 仍随全量提升、patch 均值下降（0.696→0.671）；裂缝分割 mask AP50 **0.340（500）→0.496（2,000）**→接近0.50（4k/8k）→0.472（11,306），box AP50 升至0.611（mask 受轮廓标注歧义限制）。**Table 3 集成（8,000）** 单模型 mAP50 0.625–0.637；YOLO26m 最佳单模型 **0.637**（pothole0.598/patch0.676）；三模型集成0.665；**+flip TTA 0.678**（pothole0.622/patch0.734）；较最佳单模型 **+0.043 mAP50**（bootstrap 95% CI **+0.023 to +0.072**）。**Table 4 公里级（41 km 最终规则）** IP 与人工差 **平均 6.6 分（95% CI 4.0–9.4）**；状况类别一致 **88%**（weighted kappa **0.75**，在 post hoc 计数区域修正后）；pothole/km 系统 **0.32 vs 0.17**（原 mask 变体0.34/0.20）；patch/km **4.88 vs 4.00**（原7.37/4.44）；裂缝面积 **2.07% vs 1.63%**（原2.40/1.80）；裂缝面积与标注相关 **r=0.97**；相同检测在 mask/confirmation 规则下类别一致 68–88%；阈值放大误差（1个对象/km 可改变 patch 等级并使 IP 变化7.5分）。**运行/跨相机**：RTX 5000 Ada laptop GPU 约 **146 ms/frame**（YOLO26 检测器各34ms含flip、RF-DETR55ms、裂缝分割23ms；1,500测试帧不含加载）；200 frames/km ≈ **29 s/km ≈120 km survey/h 计算**（快于60–80km/h拍摄）；单 YOLO26m+flip+裂缝约57ms/frame。跨相机 DNIT 视频库（不同相机/安装/分辨率854×480，14个标注 pothole）：pothole AP50 **0.002**（YOLO26m）/**0.008**（集成），提高输入分辨率无帮助——模型对相机/安装特定。重标注可复现性（300帧）：object-level F1 pothole0.66/patch0.70，frame kappa0.71/0.67；集成0.69/0.70 接近人类一致（paired bootstrap pothole+0.02[−0.04,0.07]/patch0.00[−0.07,0.06]）。局限：单一特许路网/单一巴西州/单一相机安装，多为良好路况少 pothole，跨道路/机构迁移未测；学习曲线<8,000 每尺寸一 run、8,000/34,316 三 seed、固定训练预算；post hoc lane-mask 修正；参考是同帧人工标注非独立现场调查；未评估 conservation index IC；counting band 假设平路/固定相机；只公开8,000训练子集。**代码级/CPU 检查**：repo commit f0097da（MIT；全量50文件/0.17MB；README 葡语注释/docstring；research code 非特许经营软件）；snapshot `code/` 含全量代码/配置/测试/README/LICENSE；**38 Python/3,525 行 AST 通过**；**8 个 YAML 配置解析通过**；纯 Python `tests/test_index.py` **4/4 通过**（BR365 规范例 IP20/IC50/ICM29 且 Bom/非 partial；Table1A 阈值边界 0/1/2/3/5/6 与 0/9.9/10/49.9/50；roçada `regular` 抛 ValueError；无 IC partial 例 IP100/IC None/ICM70/parcial true/condicao_IP Péssimo）；requirements pin `ultralytics==8.4.166`、`rfdetr==1.11.0` 等（未安装）；数据集 Zenodo CC BY4.0 与模型权重未下载；无 torch/ultralytics/rfdetr/GPU/CARLA 运行。边界：道路/路面动作相机巡检感知，非 AD 规划器/动作/CARLA0.9.16 闭环/S7 fixed-rig6V/S5 work-zone/LEAD；无 6×2 waypoint；模型相机/安装特定；**S7/S5 道路基础设施/动作相机感知与数据集 watchlist**（代码级检查通过；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **How Much Annotation Does Automatic Road Condition Scoring Need? A Compact Action-Camera Dataset and Kilometer-Level Validation of the Brazilian Maintenance Condition Index** |
| arXiv/状态 | **2612.18544v1**（2026-12-11；17页/4图/4表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；PDF 称 Submitted December 13, 2026 to Transportation Research Record，无录用） |
| 作者/单位 | Régis Désiré Philippe De Bel、Paulo Eduardo Palma Baptista、Rheno Batista Tormin Filho、Kethelen Amanda da Silva dos Santos、Victor Israel Anchieta de Medeiros、Mateus Reis Santos、Josiel Loureiro de Moraes、Ruan Louzada Saturnino da Silva、Steferson Ryan Venâncio Barbosa Ferreira（Concessionária Nova Rota do Oeste）；Raoni Florentino da Silva Teixeira*（UFMT，通讯） |
| 代码/数据 | repo `raoni-teixeira/br-roaddefects-gopro` commit `f0097dae34338f5edf4d3406ece3474948e09c7f`（2026-12-14，**MIT LICENSE**）；snapshot `code/` 全量50文件/0.17MB；数据集 **BR-RoadDefects-GoPro** Zenodo record24990106 **CC BY 4.0 未下载**；模型权重未包含 |
| 依赖 | requirements: ultralytics==8.4.166、rfdetr==1.11.0、ensemble-boxes、supervision、numpy、opencv-python-headless、pillow、pandas、pyyaml、tqdm、matplotlib、scikit-learn、requests、python-dotenv、transformers（可选CLIP脚本）；CPU 测试仅需 numpy/pyyaml；无本地数据集/权重/GPU |

---

## 2. 方法/结果（论文，未实测）

- **数据/流程**：见上（GoPro 动作相机 1920×1080、每5m抽帧、CVAT 标注；按 recording 划分 75/10/15；YOLO26s+YOLO26m+RF-DETR Medium+flip TTA+WBF；YOLO26m-seg 裂缝；counting band+梯形 lane mask；ICM/IP 公式与阈值；41 km 测试/9 recordings；bootstrap 按 recording）。
- **结果表**：

| 结果（论文，未实测） | 数值 | 说明 |
|---|---|---|
| Table 2 学习曲线 | Detection mAP50 **0.468@500→0.651@8,000→0.645@34,316**；3-seed 0.642（0.631–0.651）@8,000 vs0.651（0.645–0.656）@34,316；crack mask AP50 0.340@500→**0.496@2,000**→~0.50@4k/8k→0.472@11,306，box AP50 0.611 | 预规规则选 N=8,000（~1/4图）；pothole 仍随全量提升、patch 下降；mask 受轮廓标注歧义限制 |
| Table 3 集成（8,000） | YOLO26m 最佳单模型 **0.637**（pothole0.598/patch0.676）；三模型0.665；+flip **0.678**（0.622/0.734） | 较最佳单模型 **+0.043 mAP50**（bootstrap 95%CI **+0.023 to +0.072**） |
| Table 4 公里级 41km 最终规则 | IP 平均差 **6.6分**（95%CI 4.0–9.4）；类别一致 **88%** / weighted kappa **0.75**（post hoc 计数区域修正后）；pothole/km **0.32 vs 0.17**（原0.34/0.20）、patch/km **4.88 vs 4.00**（原7.37/4.44）、裂缝面积 **2.07% vs 1.63%**（原2.40/1.80） | 裂缝面积 r=0.97；相同检测在 mask/confirmation 规则下类别一致68–88%；1对象/km 可改 patch 等级/IP7.5分 |
| 运行/跨相机 | RTX5000 Ada laptop ~**146ms/frame**（YOLO26 34ms×2+RF-DETR55ms+crack23ms 含flip）；200 frames/km≈**29s/km≈120km/h**；单YOLO26m+flip+crack≈57ms/frame；跨相机 DNIT pothole AP50 **0.002/0.008** | 提高输入分辨率无帮助；相机/安装特定；300帧重标注 F1 pothole0.66/patch0.70，集成0.69/0.70 接近人类一致 |
| 局限 | 单一特许路网/州/相机，多为好路况少pothole；跨路/机构迁移未测；<8,000 每尺寸一run、8,000/34,316三seed、固定预算；post hoc mask；参考为同帧人工标注非独立现场调查；IC 未评估；平路/固定相机假设；只公开8,000训练子集 | 代码MIT/数据集CC BY4.0；模型权重未包含 |

---

## 3. 代码级审计/许可/边界

1. **可用性/CPU 检查**：repo commit `f0097da...`（2026-12-14，MIT）；snapshot `code/` 50 文件/0.17MB；**38 Python/3,525 行 AST 通过**；**8 YAML 配置解析通过**；`tests/test_index.py` **4/4 通过**（BR365 IP20/IC50/ICM29、Table1A 阈值、roçada regular ValueError、无 IC partial IP100/ICM70）；README/requirements/config 核对；`test_br_roaddefects_gopro_contract.py` 通过并写 `cpu_check_output.txt`；无 dataset/权重/torch/ultralytics/rfdetr/GPU/CARLA 运行。
2. **许可**：paper arXiv nonexclusive-distrib 1.0；**代码 MIT**（root LICENSE）；**数据集 Zenodo record 24990106 CC BY 4.0**（未下载）；模型权重未包含；上游 YOLO/RF-DETR/Ultralytics（注意 AGPL 可能取决于版本）等条款独立未核验。
3. **边界**：道路/路面动作相机巡检感知与 ICM 评分，非 AD 规划器/动作/CARLA 闭环；模型相机/安装特定（跨相机 AP50 0.002–0.008）；无 S7 fixed-rig6V 1600×900+5radar/LiDAR；无 S5 work-zone/LEAD；无 6×2 waypoint。

---

## 4. 对 S7/S5 的判断

**S7/S5：道路基础设施/动作相机感知与数据集 watchlist，不是部署候选/教师。**
- 可借鉴：① 基于标注量学习曲线的标注预算选择（检测~8,000 图、裂缝~2,000 图饱和）与预规选择规则；② 集成+flip TTA 优于继续加数据的收益（+0.043 mAP50）；③ 小目标 pothole 与裂缝 mask 轮廓歧义、重标注一致性上限；④ 平面路面几何 counting band + lane mask 的单帧不重不漏聚合与按公里指标/MAE/weighted kappa/按 recording bootstrap；⑤ 报告 post-hoc 修正、原/变体规则与跨相机失效。
- 不可直接用于 S7/S5：非 AD 规划/控制/CARLA0.9.16闭环；道路路面病害检测/ICM 养护评分，相机/安装特定且数据集只覆盖单一巴西特许公路（主要好路况少 pothole）；仅公开 8,000 训练子集、权重未包含、无本地推理；无 6×2 waypoint；无 S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_br_roaddefects_gopro_contract.py` 已运行通过（读 snapshot/论文/代码事实 + 38 Python AST + 8 YAML 解析 + 纯 Python ICM 合约测试，CPU only，无 GPU/CARLA/数据集/权重）：

```text
OK: BR-RoadDefects-GoPro code-level/metadata/license contract check (CPU only).
  arXiv 2612.18544v1 (2026-12-11, 17 pages/4 figures/4 tables, cs.CV; arXiv nonexclusive-distrib 1.0; submitted TRR; Nova Rota do Oeste/UFMT)
  repo raoni-teixeira/br-roaddefects-gopro commit f0097dae34338f5edf4d3406ece3474948e09c7f (2026-12-14); code MIT; dataset BR-RoadDefects-GoPro Zenodo record24990106 CC BY4.0 not downloaded; no weights; no GPU/CARLA
  CPU checks: 38 Python files/3,525 lines AST-pass; 8 YAML configs parse; tests/test_index.py contract 4/4 pass (BR365 IP20/IC50/ICM29 Bom, Table1A thresholds, roçada regular ValueError, no-IC partial IP100/ICM70/parcial); requirements ultralytics8.4.166/rfdetr1.11.0 read
  paper results: detection mAP50 0.468@500→0.651@8,000 plateau0.645@34,316 (3-seed0.642 vs0.651); crack mask AP50 0.340→0.496@2,000 plateau~0.50; ensemble+flip 0.678 vs YOLO26m0.637 (+0.043 95%CI+0.023–0.072); 41 held-out km IP MAE6.6 points (CI4.0–9.4), class match88%/weighted kappa0.75 after post hoc mask correction; pothole0.32 vs0.17/km, patch4.88 vs4.00/km, crack2.07% vs1.63%; RTX5000 Ada laptop146ms/frame~29s/km; cross-camera DNIT pothole AP50 0.002/0.008
  caveats road/pavement action-camera inspection only not AD planner/CARLA; camera/mount-specific; one concession highway mostly good/few potholes; IC not addressed; dataset/weights not downloaded; road-infrastructure perception watchlist; not S7 fixed-rig6V/S5; 未实测
```

事实文件：`repos/ad_models/br_roaddefects_gopro/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt,code/}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.18544v1、17页/4图/4表、arXiv nonexclusive-distrib 1.0、提交 TRR 声明、作者/单位；
- repo commit f0097da、MIT LICENSE、50文件/38 Python AST/3,525行/8 YAML、test_index 4/4 pass、requirements、数据集 Zenodo CC BY4.0 未下载；
- 数据集规模/划分、集成/学习曲线/公里级结果/运行与跨相机/局限与无 CARLA/S7/S5 边界。

### 没证明

- 模型权重/数据集复现、检测/分割训练推理、RTX5000 延迟复现、IC 评估、跨道路迁移、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.18544>
- <https://github.com/raoni-teixeira/br-roaddefects-gopro>
- `repos/ad_models/br_roaddefects_gopro/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/,cpu_check_output.txt}`
- `experiments/ad_models/test_br_roaddefects_gopro_contract.py`
