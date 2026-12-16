# NaviDrive：导航推理 + 意图专用专家的端到端驾驶（首尔大/汉阳大，Odyssey/HUGSIM 闭环 + NAVSIM；CC BY-NC-SA 4.0；MIT 代码 + 第三方条款；E2E navigation/CFN watchlist）

更新：2026-12-16  
来源：arXiv **2612.07032v1**（2026-12-04；cs.RO 主类 + cs.CV；PDF **24 页/12 表/15 图**；paper **CC BY-NC-SA 4.0** 非商用；无 venue；项目页 `https://iamjiyong.github.io/NaviDrive-Page/`）；作者 Jungho Kim*、Jiyong Oh*、Seunghoon Yu*、Heecheol Yoo*、Jeongseok Moon、Geonho Bang、Sungoh Jeong、Soonmin Hwang、Jun Won Choi†（Seoul National University；Hanyang University；*共同一作，†通讯）；GitHub **`IamJiyong/NaviDrive`** commit **`dcd42e2f27ebb11fb06f7a22b72d1ae06a880246`**（2026-12-07，Initial commit；default main；**root LICENSE MIT**，Copyright (c) 2026 The NaviDrive Authors；`THIRD_PARTY_NOTICES.md` 列出 `navsim/`+PDM-Closed+`navsim_v2/` Apache-2.0、OSMnx `simplify_graph` MIT、GTRS trajectory anchors Apache-2.0，nuplan-devkit/MMCV/DINOv3 单独安装；tree 306 blobs/9.81MB；snapshot `code/` 293 text/code 文件/1.79MB，排除 2 webp+1 svg logo+`trajectory_anchors_256.npy`（123,008B）+10 个 >100KB split/scene-filter YAML 数据清单（共 8.02MB））；checkpoint `navidrive_15ep.ckpt` 在 Google Drive（SHA256 `8089d2fd...`）**未下载/未核验**；data release 129 archives/**780.85GB** **未下载**；宿主 Python 3.14 无 torch/MMCV/nuplan/GPU，未跑模型/训练/评估/CARLA（**未实测**）。  
结论先行：NaviDrive 是**先显式做导航意图决策、再由意图专用轨迹专家规划的端到端（E2E）驾驶框架**（非 CARLA 0.9.16/B2D 环境）：Scene Encoder 将 3 个前视相机（CAM_F0/CAM_L0/CAM_R0，480×270 pad 480×272）与 OSM SD-map polyline 融合为 BEV（DINOv3 ViT-S/16 图像骨干、SimpleBEV/时序融合、occupancy+detection 头）；**IntentGuide** 从 SD route+BEV 预测 5 个导航元动作（0 LK 车道保持、1 LT 左转、2 RT 右转、3 LLC 左换道、4 RLC 右换道）及置信度；**IntentExpert** 为每个元动作设专用 planning decoder（navtrain k-means 256 anchors），低置信（<0.7）时回退 generalist expert；**Safety Guardrail** critic 用 SWNet 层 + PDM 子分数头（NC/DAC/TTC/EP/DDC/comfort 以及 PwNC/TwDAC）给候选轨迹打分，保留 NC≥0.92、PwNC≥0.92、DAC≥0.1、TwDAC≥0.1 的候选后取 imitation argmax（无幸存则不过滤）；输出 8×3 waypoints at 0.5s。**Counterfactual Navigation Augmentation（CFN Aug）**：在 3DGS 重建场景中做 **Lane Deviation**（把自车移到非目标车道）和 **Route Redirection**（改路口 route）渲染 pseudo-GT 换道/转向示范，生成 **65,000** 样本。训练：85,109 `navtrain` + 65,000 CFN Aug = **150,109** 样本，15 epochs，8 GPUs ×8 samples，lr 1.4e-4，**8×B200 约 33h**；验证 18,179 logs；Safety Guardrail 用自身候选的 PDM 子分数（Ray CPU pool + 发布的 metric caches/static map blobs）监督；数据 release groups：annotations 0.44GB、safety_gt_navtrain 42.04GB、cfn_aug_logs 4.79GB、cfn_aug_cam3 269.34GB、safety_gt_cfn_aug 13.13GB（cam5 451.11GB 未用于训练）共 129 archives/780.85GB。结果（论文/README，未实测）：**Table1 Odyssey 闭环 100 个重建 nuPlan 场景（≤200s，SD route）RouteDS 非反应/反应交通**：NaviDrive **74.4/78.1**（RC 98.8/98.8、SDC 100/99、PLCA 94.7/93.6、PLCS 93.0/93.0、Pcol 0.81/0.86、Poff 0.97/0.97）vs SafeDrive* 54.4/56.1、SafeDrive 44.4/48.9、DrivoR 36.5/41.4、DiffusionDrive 35.9/41.0、ReCogDrive 21.5/26.3、LTF 20.1/23.0。**Table2 HUGSIM 闭环 217 场景 HD-Score（Easy/Medium/Hard/Extreme/Avg）**：NaviDrive **74.9/49.4/23.3/27.0/40.9** vs SafeDrive 60.8/46.5/22.5/22.9/36.6、DrivoR 65.6/43.1/12.1/25.7/34.2、LTF 67.1/30.4/13.2/26.4/30.3、DiffusionDrive 65.0/23.5/9.9/25.1/26.5。**Table3 NAVSIM navtest 12,146 开环 EPDMS**：NaviDrive **90.8**（NC 99.3/DAC 98.7/DDC 99.8/EP 85.0/TTC 98.7/LK 97.0/EC 87.3）vs DrivoR 90.5（NC98.9/DAC98.8/DDC98.8/EP92.3/TTC98.3/LK94.9/EC78.9）、SafeDrive 89.0、DiffusionDrive 87.7、LTF 87.4。**Table4 组件累加 RouteDS**：Baseline 48.4 → +CFN Aug 62.9 → +Meta-action 58.8 → +Expert 69.1 → +Fallback 72.5 → +Safety Guardrail 74.4。**Table5 导航输入**：Command-guided 55.3、SD route learnable 67.3、Meta-action-3 71.2、**Meta-action-5 74.4**。**Table6 专家分离/B200 延迟**：None 66.2/73.4ms、Head 72.7/74.8ms、Head+FFN 66.2/75.8ms、**Decoder 74.4/75.7ms**。**Table7 CFN Aug vs SimScale vs 无**：DrivoR 36.5/45.2/47.7、SafeDrive* 54.4/62.7/64.5、**NaviDrive 55.9/62.4/74.4**。**Table9/10/11/12**：无 SD map 69.8 vs 有 74.4；CFN 样本 0/30k/65k RouteDS 55.9/64.0/74.4（PLCS 67.7/87.5/93.0）；fallback 置信度 max-prob 73.9/entropy 74.1/Ours 74.4；dedicated-only 73.0/generalist-only 71.7/Ours 74.4；元动作准确率 75.6%（无 CFN）→**90.6%**（65k CFN）。**代码级/CPU 检查**：223 Python/**35,597** 行（newline+1口径）AST 通过；54 个 YAML safe_load 通过；用 stub torch 导入 `meta_action_labels.py` 验证纯 Python `derive_labels([0,0,1,1,0,2,2,2],2)=[1,1,1,2,2,2,2,2]`、pre=0 原样返回、`_runs` 分段正确；`download/MANIFEST.json` 129 archives/780.85GB 解析；README/docs/requirements/THIRD_PARTY_NOTICES/odyssey yaml 检查通过；无 checkpoint/data/MMCV/torch/GPU/CARLA 本地运行。局限：仅 Odyssey/HUGSIM/NAVSIM，3 前视相机+SD map，无 LiDAR/radar/6V 环视，无 CARLA0.9.16/B2D/Fail2Drive/fixed-rig/S5；论文 **CC BY-NC-SA 4.0 非商用**；代码 MIT 但第三方 Apache/DINOv3/nuPlan/OpenScene/OSM 条款；数据 780.85GB+checkpoint Google Drive 未下载；8 GPU B200 训练；guardrail 依赖 PDM 子分数监督。**S7/S5 导航推理/E2E planner 方法 watchlist**（非 S7 fixed-rig 可部署/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。  

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **NaviDrive: Navigation Reasoning with Intent-Specific Experts for End-to-End Autonomous Driving** |
| arXiv/状态 | **2612.07032v1**（2026-12-04；cs.RO/cs.CV；24 页/12 表/15 图；paper **CC BY-NC-SA 4.0** 非商用；无 venue；项目页 `https://iamjiyong.github.io/NaviDrive-Page/`） |
| 作者/单位 | Jungho Kim*、Jiyong Oh*、Seunghoon Yu*、Heecheol Yoo*、Jeongseok Moon、Geonho Bang、Sungoh Jeong、Soonmin Hwang、Jun Won Choi†（Seoul National University；Hanyang University） |
| 仓库/许可 | `IamJiyong/NaviDrive` commit `dcd42e2...`（2026-12-07）；root **MIT** Copyright 2026 The NaviDrive Authors + third-party exceptions（NAVSIM/PDM/navsim_v2 Apache-2.0、OSMnx MIT、GTRS anchors Apache-2.0）；DINOv3/nuPlan/OpenScene/OSM 条款；tree 306 blobs/9.81MB；snapshot code/ 293 文件/1.79MB；无 checkpoint/data |
| 数据/权重 | checkpoint `navidrive_15ep.ckpt` Google Drive SHA256 `8089d2fd...` 未下载；data 129 archives/780.85GB 未下载；DINOv3 ViT-S/16；3 前视相机 480×270+OSM SD map；无 LiDAR/radar |
| 依赖/硬件 | Python 3.10、PyTorch 2.7.0+torchvision 0.22.0 CUDA12.8、nuplan-devkit v1.2、MMCV 2.1.0 编译 CUDA ops、pytorch-lightning 2.2.1、hydra 1.2.0、ray 2.54.0；训练 8×B200 ~33h；未本地运行 |

---

## 2. 方法/结果（论文/README，未实测）

- **方法/协议**：见上（Scene Encoder 3 前视相机+OSM SD map→BEV；IntentGuide 5 元动作；IntentExpert 专用 decoder+generalist fallback；Safety Guardrail PDM 子分数阈值；CFN Aug Lane Deviation/Route Redirection 3DGS 65k；Odyssey 100 场景/HUGSIM 217/NAVSIM 12,146 评测）。
- **结果表**：

| 结果（论文/README，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table1 Odyssey RouteDS 非反应/反应 | **NaviDrive 74.4/78.1**（RC98.8/98.8、SDC100/99、PLCA94.7/93.6、PLCS93.0/93.0、Pcol0.81/0.86、Poff0.97/0.97）；SafeDrive*54.4/56.1；SafeDrive44.4/48.9；DrivoR36.5/41.4；DiffusionDrive35.9/41.0；ReCogDrive21.5/26.3；LTF20.1/23.0 | 100 个重建 nuPlan 场景，≤200s，SD route；非反应/反应交通 |
| Table2 HUGSIM HD-Score Easy/Medium/Hard/Extreme/Avg | **NaviDrive 74.9/49.4/23.3/27.0/40.9**；SafeDrive 60.8/46.5/22.5/22.9/36.6；DrivoR 65.6/43.1/12.1/25.7/34.2；LTF 67.1/30.4/13.2/26.4/30.3；DiffusionDrive 65.0/23.5/9.9/25.1/26.5 | 217 个 HUGSIM 场景；全方法用 CFN Aug |
| Table3 NAVSIM EPDMS | **NaviDrive 90.8**（NC99.3/DAC98.7/DDC99.8/EP85.0/TTC98.7/LK97.0/EC87.3）；DrivoR 90.5；SafeDrive 89.0；DiffusionDrive 87.7；LTF 87.4 | navtest 12,146 开环；NAVSIM v2 scorer |
| Table4/5 组件与元动作 | 48.4→62.9→58.8→69.1→72.5→74.4；command55.3/SD learnable67.3/meta3 71.2/**meta5 74.4** | 每步加 CFN/Meta-action/Expert/Fallback/Guardrail |
| Table6/7 分离/增广 | Decoder分离74.4 vs None66.2（B200 75.7 vs73.4ms）；CFN Aug 74.4 vs SimScale62.4 vs none55.9（DrivoR 47.7 vs45.2/36.5；SafeDrive*64.5 vs62.7/54.4） | 延迟单 B200 GPU 报告 |
| Table9–12 消融 | 无SD map69.8 vs74.4；CFN 0/30k/65k 55.9/64.0/74.4；fallback max-prob73.9/entropy74.1/Ours74.4；dedicated73.0/generalist71.7/Ours74.4；元动作准确率75.6→90.6% | 论文报告，未复现 |
| 代码/边界 | 223 Python/35,597 行 AST+54 YAML；derive_labels 纯 Python 逻辑通过；manifest 129 archives/780.85GB；无 checkpoint/data；论文 CC BY-NC-SA 非商用；代码 MIT+第三方；3 前视相机无 LiDAR/radar；非 CARLA/B2D/S5 | 8×B200 ~33h；数据/权重未下载 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `IamJiyong/NaviDrive` commit `dcd42e2...`（2026-12-07）root MIT Copyright 2026 The NaviDrive Authors；`THIRD_PARTY_NOTICES.md` 标明 `navsim/`+PDM-Closed+`navsim_v2/` Apache-2.0、OSMnx `simplify_graph` MIT、GTRS anchors Apache-2.0；`docs/install.md` 说明 DINOv3/nuPlan-devkit/MMCV 安装；README 说明 checkpoint DINOv3 骨干受 DINOv3 License、数据源于 nuPlan/OpenScene 受 nuPlan terms、SD map 为 OSM ODbL；paper **CC BY-NC-SA 4.0 非商用**；checkpoint/data Google Drive 未下载；无 checkpoint/data 在 repo；`test_navidrive_contract.py` 通过（CPU only）。
2. **CPU 检查**：223 Python/35,597 行（newline+1）AST、54 YAML safe_load、4 shell；`derive_labels`（stub torch）纯 Python 校验通过；manifest JSON 129 files/780.85GB（annotations 0.44GB/cfn_aug_cam3 269.34GB/cfn_aug_cam5 451.11GB/cfn_aug_logs 4.79GB/safety_gt_cfn_aug 13.13GB/safety_gt_navtrain 42.04GB）；odyssey yaml `plan_dt=0.5, shape=[8,3], CAM_F0/L0/R0, history [-1.5,-1.0,-0.5,0.0]`；requirements/docs/README 校验；无 torch/MMCV/nuplan/GPU/数据/checkpoint。
3. **边界**：NaviDrive 是 3 前视相机+SD map 的 E2E 规划器，非 CARLA 0.9.16/B2D/Fail2Drive 环境；无 LiDAR/radar/6V 环视/S7 fixed-rig 接口；Odyssey/HUGSIM 3DGS 闭环与 NAVSIM 开环；CFN Aug 依赖 3DGS 重渲染和 pseudo-GT；Safety Guardrail 用 PDM 子分数监督；论文非商用；训练 8×B200；数据 780.85GB。

---

## 4. 对 S7/S5 的判断

**S7/S5：导航推理/E2E planner 方法 watchlist，不是部署候选/教师。**
- 可借鉴：① 显式导航元动作 IntentGuide + 每动作专用 IntentExpert/低置信 generalist fallback；② Safety Guardrail 用 PDM 子分数阈值筛选候选，而不是只用 imitation score；③ CFN Aug（Lane Deviation/Route Redirection 3DGS 渲染 pseudo-GT）补足稀有换道/转向；④ command vs SD route vs meta-action-3/5 的消融说明细粒度导航意图的价值；⑤ 代码级许可清单（paper 非商用 vs code MIT/第三方/DINOv3/nuPlan/OSM）和 CPU/数据规模审计。
- 不可直接用于 S7/S5：3 前视相机非 fixed-rig 6V 1600×900 + LiDAR/radar；无 CARLA0.9.16/B2D/Fail2Drive/S5 work-zone；无 6×2 控制接口；论文非商用且 checkpoint/data 未下载；8×B200 训练/数据 780.85GB；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_navidrive_contract.py` 已运行通过（CPU-only AST/YAML/纯 Python 逻辑/元数据检查；无 torch/GPU/数据/checkpoint/CARLA）：

```text
OK: NaviDrive code-level/metadata/license + pure-Python/static contract check (CPU only).
  arXiv 2612.07032v1 (2026-12-04, cs.RO/cs.CV, 24 pages/12 tables/15 figures; CC BY-NC-SA 4.0 noncommercial; SNU/Hanyang; no venue; project page)
  repo IamJiyong/NaviDrive commit dcd42e2f27ebb11fb06f7a22b72d1ae06a880246 (2026-12-07); root LICENSE MIT Copyright 2026 The NaviDrive Authors + NAVSIM/PDM/navsim_v2 Apache-2.0/OSMnx MIT/GTRS anchors; checkpoint Google Drive SHA256 8089d2fd... NOT downloaded; data 129 archives/780.85GB NOT downloaded; snapshot code/ 293 files/1.79MB excluding 2 webp+1 svg+npy+10 large >100KB split YAML; no weights/data/GPU
  method: 3 front cameras CAM_F0/L0/R0 480x270 + OSM SD route -> BEV scene encoder (DINOv3 ViT-S/16); IntentGuide 5 meta-actions LK/LT/RT/LLC/RLC+confidence; IntentExpert dedicated decoders 256 anchors + generalist fallback<0.7; Safety Guardrail PDM sub-scores thresholds NC/PwNC>=0.92,DAC/TwDAC>=0.1 then imitation argmax; CFN Aug Lane Deviation/Route Redirection 3DGS 65k samples; 15 epochs 8xB200 ~33h 150,109 samples
  results (paper/README): Odyssey RouteDS 74.4 non-reactive/78.1 reactive vs SafeDrive* 54.4/56.1; HUGSIM HD-Score 40.9 vs SafeDrive 36.6; NAVSIM EPDMS 90.8 vs DrivoR 90.5; components 48.4->74.4; CFN Aug vs SimScale 74.4 vs 62.4; B200 latency 75.7ms; meta-action accuracy 75.6->90.6%
  CPU checks: 223 Python/35,597 lines AST-pass; 54 YAML parse; derive_labels pure-Python check; manifest 129 archives/780.85GB; docs/requirements/THIRD_PARTY_NOTICES/README inspected; host Python3.14 no torch/MMCV/nuplan/GPU/data/checkpoint; no Odyssey/HUGSIM/NAVSIM/CARLA run
  caveats paper CC BY-NC-SA noncommercial; code MIT + third-party/DINOv3/nuPlan/OSM terms; 3 front cameras no LiDAR/radar; not CARLA0.9.16/B2D/fixed-rig6V/S5; E2E navigation/CFN watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/navidrive/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（293 text/code 文件）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.07032v1、cs.RO/cs.CV、24 页/12 表/15 图、CC BY-NC-SA 4.0、作者/单位/项目页；
- GitHub commit `dcd42e2...`、root MIT+第三方/DINOv3/nuPlan/OSM 条款、checkpoint/data 未下载、snapshot 293 text/code 文件；
- CPU AST/YAML/derive_labels/manifest 检查通过；无 torch/MMCV/nuplan/GPU/CARLA；
- 论文/README 结果、局限与无 CARLA0.9.16/B2D/fixed-rig/S5 边界。

### 没证明

- checkpoint/数据下载与 780.85GB release 校验、Odyssey/HUGSIM/NAVSIM 结果/消融/延迟复现、8×B200 训练复现、S7 6V 迁移、S5 work-zone；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.07032>
- <https://iamjiyong.github.io/NaviDrive-Page/>
- <https://github.com/IamJiyong/NaviDrive>
- `repos/ad_models/navidrive/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}`
- `experiments/ad_models/test_navidrive_contract.py`
