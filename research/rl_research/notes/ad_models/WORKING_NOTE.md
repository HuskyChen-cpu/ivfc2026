# WorkIng：真实+合成高速公路施工区基准数据集（TH Ingolstadt AImotion Bavaria/TUM；WorkIng-Highway 真实 360° 6 RGB+128 线 LiDAR+RTK-GPS、32km/12,000+ 标注帧/227,399 3D 框；WorkIng-CARLA CARLA 0.9.15 24 法规场景/6 拓扑/6 国际标准/100+ 资产；CenterPoint/PETR/BEVFusion 检测 + VAD/UniAD 规划；WACV 2027；paper CC BY 4.0；GitHub cvims/WorkIng commit e4497ab... root MIT、curated snapshot 74 文件/1,057,897B；S5 施工区数据集/基准与感知规划基线 watchlist）

更新：2026-12-17  
来源：arXiv **2610.41772v1**（2026-10-30；cs.CV；comments **Accepted to WACV 2027, 19 pages including supplementary material, (c) 2027 IEEE personal use permitted**；无 journal ref；HTML 全文 **12 编号表/12 图**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；作者 Xujun Xie、Dominik Rößle、Adithya Mohan（AImotion Bavaria, Technische Hochschule Ingolstadt）、Daniel Cremers（Technische Universität München）、Torsten Schön（AImotion Bavaria, TH Ingolstadt）；代码 GitHub **`cvims/WorkIng`** main 最新 commit **`e4497abe1318c514e5bedfe05afdc8f0c8605960`**（2026-12-04T11:00:25Z "Release code for WorkIng (WACV 2027)"；repo created 2026-10-26；API size 94,769KB；1 star/0 forks；**root LICENSE MIT** Copyright (c) 2026 Computer Vision for Intelligent Mobility Systems；GitHub API Other/NOASSERTION 因含 vendored 第三方代码/资产；tree **2,395 entries/2,044 blobs/380,604,318B raw**）；snapshot 6 根文件 + `code/` **74 curated project/core 文件/1,057,897B**（51 Python/21,878 行；9 MD、5 SH、1 BASH、3 TXT、1 YAML、4 no-ext = 2 LICENSE + .gitignore + .gitmodules）；排除 50 个 `.h5` maps 225.55MB、12 个 `.npy` speed-limits 78.30MB、PDF 22.23MB、GIF/PNG/JPG 19.45MB、route XML 4.06MB、route maps 2.52MB、notebooks 2.45MB、docs UI assets/fonts 及未纳入 curated 的 vendored 框架代码；数据集 Harvard Dataverse `doi:10.7910/DVN/PD1SGT`（CC0 1.0）与 HF `XujunXie-dev/WorkIng-Dataset` checkpoints 未下载/未验证；未跑 GPU/CARLA/torch/mmcv（**未实测**）。

结论先行：高速公路施工区是自动驾驶关键边缘场景，现有真实数据集缺少 360° 多模态全场景 3D 标注，单一记录点也难以覆盖多布局/多法规。**WorkIng** 双域基准/训练资源：① **WorkIng-Highway**：真实车辆车顶 360° 多模态——**6 个环视 RGB 相机 + 128 线 LiDAR + RTK-GPS**，德国高速施工区，白天/夜间，六类拓扑；**32.0 km、12,000+ 标注关键帧、227,399 个跟踪 3D 框**；真实日志传感器数据（非反应式仿真器）。② **WorkIng-CARLA**：**CARLA 0.9.15** 程序化施工区场景——**24 个法规感知场景模板、6 类典型拓扑**（SingleLaneClosure/BasicRoadwork、LateralLaneShift/BoundaryWorkzone、HalfRoadClosure/Bidirectional4LaneWorkzone、DoubleLaneClosure、ShoulderWorkZone/ThreeLaneShift、InteriorWorkZone/InteriorLaneClosure）、**6 个国际标准**（DE/US/UK/FR/NL/AT）、**100+ 定制 3D 资产**（标志/锥桶/护栏/标线/杂物）；6 RGB+LiDAR、规则专家 autopilot 采集；路线/标注转换为 nuScenes 感知 pkl 与 VAD/UniAD 规划 pkl（`dataset_scripts/`）。感知 `WorkIng_perception`（mmdetection3d fork）：**CenterPoint**（LiDAR）、**PETR**（相机）、**BEVFusion**（LiDAR+相机）CARLA/Day/Night 配置，`NuScenesWorkIngDataset` 与 `NuScenesWorkIng` 指标（mAP/NDS/ATE/ASE/AOE）。规划 `WorkIng_planning`（custom mmcv+adzoo fork）：**VAD/UniAD** CARLA 与 WorkIng-Highway 配置，开环 L2/collision 与闭环 CARLA Leaderboard（DS/RC/IP）。代码栈：Python3.9、torch1.13.1+cu117、CUDA11.7、mmcv2.0.0rc4（感知）/custom mmcv0.0.1（规划，覆盖感知 mmcv）、CARLA 0.9.15 cp39 wheel；需 RTX GPU/CUDA 扩展。结果（论文 HTML，未实测）：**Table 4 域内 3D 检测 mAP/NDS**：Day CenterPoint **0.76/79.40**、PETR 0.37/43.52、BEVFusion 0.75/76.59；Night CenterPoint **0.78/81.55**、PETR 0.33/44.04、BEVFusion 0.78/77.71；CARLA CenterPoint **0.97/94.65**、PETR 0.56/61.35、BEVFusion 0.93/85.12。**Table 5 训练数据组成消融（WorkIng-Highway 测试，Day/Night mAP/NDS）**：CenterPoint W .76/79.40 & .78/81.55 → W+D .78/79.70 & .83/85.53 → **W+D+C .79/80.75 & .86/87.63**；PETR W .37/43.52 & .33/44.04 → W+D .37/47.44 & .40/50.70 → W+D+C .41/52.27 & .44/52.31；BEVFusion W .75/76.59 & .78/77.71 → W+D .79/81.33 & .82/82.76 → **W+D+C .83/84.98 & .88/87.69**；C-only 很差（CenterPoint .13/18.37 & .25/30.36；PETR .01/4.32 & .00/.97；BEVFusion .14/19.05 & .19/23.82），DrivIng-only D 也低于 W±C；合成资产还改善真实美国 ROADWork 2D 资产识别（§5.1.3/Table 6）。**规划（Tables 7–9）**：WorkIng-Highway 开环（L2 avg/collision avg）Day VAD_tiny **0.62m/1.87%** vs UniAD_tiny 0.74/2.14%；Night VAD_tiny 0.94/2.16% vs UniAD 0.90/2.19%；WorkIng-CARLA 闭环 CARLA Leaderboard：**VAD_tiny L2 .66m、collision .86%、DS .65、RC .76、IP .85**；UniAD_tiny .68m/1.27%/DS .63/RC .80/IP .79；训练组成 W+C 将 VAD_tiny 降至 .53/.83m 与 1.09/1.78%（Day/Night）vs W .62/.94m、1.87/2.16%，C-only 8.32/9.33m、6.78/5.82%；UniAD W+C .66/.84m、1.17/1.65% vs C-only 7.57/8.13m、6.98/5.51%。审计/边界/局限：`test_working_contract.py` 通过；CPU-only：51 Python AST、1 YAML `safe_load`、5 SH+1 BASH 语法通过；静态核对 root MIT README/LICENSE/docs DATASET/INSTALL/TRAIN_EVAL、CARLA0.9.15、6 相机+128 线 LiDAR+RTK-GPS、6 类施工区拓扑/24 场景/6 标准、road_wz_config locales eu/dach/nordic/china/australia/us、感知配置 NuScenesWorkIngDataset/metric、规划 VAD/UniAD 配置、数据转换脚本；curated snapshot 无 tests；无 GPU/CARLA/权重/数据运行。局限：WorkIng-Highway 仅一条德国高速走廊/白天夜间；WorkIng-CARLA 仅合成 CARLA0.9.15；真实与合成数据互补不可互换（C-only 迁移差）；跨区域 3D 检测/规划未测；多地点/多法规未来工作；旧栈 Python3.9/torch1.13.1+cu117/CUDA11.7 + mmcv 版本冲突；6 RGB+128 线 LiDAR 无雷达；CARLA0.9.15 非 0.9.16/B2D0.0.4；无 S7 fixed-rig/S5 runtime/LEAD；root MIT 但 vendored 第三方/子模块独立许可；数据/权重未下载；curated snapshot 未纳入大量 vendored 框架代码。**S7/S5：S5 施工区数据集/基准 + 感知/规划基线 watchlist**（对 S5 施工区场景分类/多相机 LiDAR 感知/规划评测很有价值；不是 S7 6V 模型或 S5 教师；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback、S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **WorkIng: A Real-World and Synthetic Highway Work-Zone Benchmark Dataset for Autonomous Navigation** |
| arXiv/状态 | **2610.41772v1**（2026-10-30；cs.CV；Accepted to WACV 2027, 19 页含补充，(c) 2027 IEEE personal use permitted；no journal ref；HTML 12 编号表/12 图；PDF 未下载；paper CC BY 4.0） |
| 作者/单位 | Xujun Xie、Dominik Rößle、Adithya Mohan（AImotion Bavaria, TH Ingolstadt）、Daniel Cremers（TUM）、Torsten Schön（TH Ingolstadt） |
| 代码/许可 | GitHub `cvims/WorkIng` main commit `e4497abe1318c514e5bedfe05afdc8f0c8605960`（2026-12-04T11:00:25Z；API size 94,769KB；root MIT Copyright 2026 Computer Vision for Intelligent Mobility Systems；tree 2,395 entries/2,044 blobs/380,604,318B raw；curated snapshot 6 根文件+code/ 74 文件/1,057,897B（51 Python/21,878 行）；排除 h5/npy/PDF/图像/route XML/route maps/notebooks/非 curated vendored code；数据集 Dataverse CC0/HF checkpoints 未下载） |
| 方法/评测 | WorkIng-Highway 真实 360° 6 RGB+128 线 LiDAR+RTK-GPS 32km/12,000+ 帧/227,399 3D 框；WorkIng-CARLA CARLA0.9.15 24 场景/6 拓扑/6 标准/100+ 资产；CenterPoint/PETR/BEVFusion + VAD/UniAD；开环 L2/collision + 闭环 CARLA DS/RC/IP |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法/评测**：见上（真实/合成数据、6 类拓扑与 6 标准、感知/规划配置、19 页含补充）。

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| 数据集 | WorkIng-Highway 32km/12,000+ 帧/227,399 boxes；WorkIng-CARLA 24 场景/6 拓扑（SingleLaneClosure/LateralLaneShift/HalfRoadClosure/DoubleLaneClosure/ShoulderWorkZone/InteriorWorkZone）/6 标准（DE/US/UK/FR/NL/AT）/100+ 资产 | 6 RGB+128 线 LiDAR+RTK-GPS 真实；CARLA0.9.15 合成 |
| Table 4 检测 | Day CenterPoint .76/79.40 PETR .37/43.52 BEVFusion .75/76.59；Night .78/81.55/.33/44.04/.78/77.71；CARLA .97/94.65/.56/61.35/.93/85.12 | mAP/NDS |
| Table 5 消融 | W+D+C CenterPoint .79/80.75 & .86/87.63；BEVFusion .83/84.98 & .88/87.69；PETR .41/52.27 & .44/52.31；C-only 差（.13/18.37 等） | Day/Night；真实数据为主，合成增广有效但不可替代 |
| Tables 7–9 规划 | WorkIng-Highway Day VAD_tiny .62m/1.87% vs UniAD .74/2.14；Night .94/2.16 vs .90/2.19；CARLA 闭环 VAD_tiny L2 .66m/coll .86%/DS .65/RC .76/IP .85；W+C VAD .53/.83m、1.09/1.78% vs C-only 8.32/9.33m | 开环+闭环；CARLA Leaderboard |
| 局限/许可 | 单 German corridor/day-night；CARLA0.9.15；合成迁移差；跨区域未测；legacy Python3.9/torch1.13.1+cu117/CUDA11.7/mmcv 冲突；6RGB+128ch LiDAR 无雷达；无 S7/S5 runtime/LEAD；root MIT + 第三方许可；数据/权重未下载 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `cvims/WorkIng` main commit `e4497abe1318c514e5bedfe05afdc8f0c8605960`（2026-12-04T11:00:25Z；created 2026-10-26；API size 94,769KB；1 star/0 forks；**root LICENSE MIT** Copyright (c) 2026 Computer Vision for Intelligent Mobility Systems；GitHub API Other/NOASSERTION 因 vendored 代码/资产）；tree 2,395 entries/2,044 blobs/380,604,318B raw；curated snapshot 6 根文件+code/ 74 文件/1,057,897B（51 Python/21,878 行；9 MD/5 SH/1 BASH/3 TXT/1 YAML/4 no-ext=2 LICENSE+.gitignore+.gitmodules）；排除 50 h5 maps 225.55MB、12 npy speed-limits 78.30MB、PDF 22.23MB、GIF/PNG/JPG 19.45MB、route XML 35/4.06MB、route maps 2.52MB、notebooks 2.45MB、docs UI/assets、非 curated vendored 框架；数据集 Harvard Dataverse `doi:10.7910/DVN/PD1SGT`（CC0 1.0）、HF `XujunXie-dev/WorkIng-Dataset` checkpoints 未下载/未验证；vendored MMDetection3D/Bench2DriveZoo/nuScenes devkit/CARLA scenario_runner/leaderboard/carla_garage/mmcv/adzoo/bevformer 原许可/子模块 roadwork-dataset/mmdetection2d/MaskDINO 独立；无 GPU/CARLA/torch/mmcv/权重/数据运行。
2. **代码级检查**：51 Python AST 通过；1 YAML `safe_load` 通过；5 SH+1 BASH `bash -n` 通过；静态核对 root README/LICENSE/docs DATASET/INSTALL/TRAIN_EVAL；CARLA0.9.15、6 相机+128 线 LiDAR+RTK-GPS；6 类施工区拓扑/24 场景/6 标准/100+ 资产；`road_wz_config.py` locales eu/dach/nordic/china/australia/us 与限速/标志/锥桶/护栏/标线配置；CARLA 施工区场景文件 basic/bidirectional4lane/boundary/double-lane/interior/three-lane-shift/highway-entrance/route_obstacles/route_scenario；team_code autopilot/config/privileged_route_planner/scenario_logger/datagen_agent/kinematic_bicycle_model/nav_planner；WorkIng_perception CARLA configs BEVFusion/CenterPoint/PETR 使用 `NuScenesWorkIngDataset` 与 `NuScenesWorkIng` metric；WorkIng_planning VAD/UniAD CARLA+WorkIng 配置；dataset_scripts create/prepare/conversion/table_stats；curated snapshot 无 tests；无 `__pycache__`/`.pyc`；无 GPU/CARLA/权重/数据运行。
3. **边界**：真实 6 RGB+128 线 LiDAR+RTK-GPS 与 CARLA0.9.15 合成施工区基准；6 相机+LiDAR 非 S7 fixed-rig6V+LiDAR+5radar/B2D0.0.4；无雷达；无 S5 runtime active_scenarios/ConstructionObstacle/InvadingTurn/LEAD；不是 planner/policy 本身。

---

## 4. 对 S7/S5 的判断

**S7/S5：S5 施工区数据集/基准 + 感知/规划基线 watchlist，不是部署候选/教师。**
- 可借鉴：① WorkIng-Highway 真实 360° 6 相机+128 线 LiDAR+RTK-GPS、32km/12,000+ 标注帧/227,399 3D 框，以及 WorkIng-CARLA 24 法规场景/6 类施工区拓扑/6 国际标准/100+ 资产，可直接参考设计 S5 施工区场景分类、临时交通控制资产/法规差异和感知/规划评测；② CenterPoint/PETR/BEVFusion 与 VAD/UniAD 的 CARLA0.9.15/WorkIng-Highway 配置和转换脚本提供多模态感知/规划基线与数据格式；③ 消融显示真实数据是主驱动、C-only 迁移差（mAP .13/18.37 等；规划 L2 8.32/9.33m），W+C 合成增广持续提升（检测与规划），对 S5 合成数据配比与跨域评估有参考价值；④ 6 类拓扑/6 标准映射表（DE/US/UK/FR/NL/AT）可作为 S5 场景语义清单参考。
- 不可直接用于 S7/S5：基准/数据集/代码不是策略/教师；真实数据仅一条德国高速走廊、白天/夜间；WorkIng-CARLA 是 CARLA0.9.15 非 0.9.16/B2D0.0.4；6 RGB+128 线 LiDAR 无雷达、非 S7 fixed-rig6V+5radar；旧栈 Python3.9/torch1.13.1+cu117/CUDA11.7 与 mmcv 版本冲突；数据/权重未下载；vendored 第三方许可/子模块；无 S5 runtime/ConstructionObstacle/InvadingTurn/active_scenarios/LEAD；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_working_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/curated GitHub 代码元数据与静态检查，无 GPU/权重/数据/CARLA）：

```text
OK: WorkIng paper/HTML/curated GitHub code contract check (CPU only).
  arXiv 2610.41772v1 (2026-10-30, cs.CV, Accepted to WACV 2027, 19 pages including supplementary, (c) 2027 IEEE personal use permitted, no journal ref; HTML 12 numbered tables/12 figures; PDF not downloaded; paper CC BY 4.0; TH Ingolstadt AImotion Bavaria/TUM; 5 authors)
  repo cvims/WorkIng main commit e4497abe1318c514e5bedfe05afdc8f0c8605960 (2026-12-04T11:00:25Z; created 2026-10-26; API size 94,769KB; root LICENSE MIT Copyright 2026 Computer Vision for Intelligent Mobility Systems; tree 2,395 entries/2,044 blobs/380,604,318B raw; curated snapshot 6 root files + code/ 74 files/1,057,897B (51 Python/21,878 lines; 9 MD/5 SH/1 BASH/3 TXT/1 YAML/4 no-ext) excluding maps h5 225.55MB/npy 78.30MB/PDF 22.23MB/images 19.45MB/route XML 4.06MB/route maps/notebooks/non-curated vendored code; no datasets/weights downloaded)
  dataset: WorkIng-Highway real 360° 128-ch LiDAR+6 RGB cameras+RTK-GPS 32km/12,000+ annotated frames/227,399 tracked 3D boxes/six topologies/day-night; WorkIng-CARLA CARLA 0.9.15 24 regulation-aware scenarios/6 topologies/6 standards(DE/US/UK/FR/NL/AT)/100+ assets; perception CenterPoint/PETR/BEVFusion+NuScenesWorkIng metric; planning VAD/UniAD open-loop+closed-loop
  results (paper HTML, 未实测): Table4 detection Day CenterPoint .76/79.40 PETR .37/43.52 BEVFusion .75/76.59; Night .78/81.55/.33/44.04/.78/77.71; CARLA .97/94.65/.56/61.35/.93/85.12; Table5 W+D+C CenterPoint .79/80.75/.86/87.63, BEVFusion .83/84.98/.88/87.69, PETR .41/52.27/.44/52.31; Tables7-9 VAD_tiny open-loop .62m/1.87% Day, .94m/2.16% Night; closed-loop CARLA L2 .66m/coll .86%/DS .65/RC .76/IP .85; W+C .53/.83m 1.09/1.78%
  CPU checks: 51 Python/21,878 lines AST-pass; 1 YAML safe_load pass; 5 SH+1 BASH syntax pass; README/LICENSE/docs/DATASET/INSTALL/TRAIN_EVAL/configs/CARLA work-zone scenarios/dataset conversion checks pass; no tests in curated snapshot; no GPU/CARLA/torch/mmcv/datasets/weights run
  caveats: WorkIng-Highway single German corridor/day-night; WorkIng-CARLA CARLA0.9.15 not 0.9.16/B2D0.0.4; real/synthetic not interchangeable; C-only detection/planning poor (.13/18.37 etc; 8.32/9.33m); legacy Python3.9/torch1.13.1+cu117/CUDA11.7 + conflicting mmcv; 6 RGB+128ch LiDAR no radar; no S7 fixed-rig/S5 runtime/LEAD; S5 work-zone dataset/benchmark + perception/planning baseline watchlist; not deployable S7/S5 candidate/teacher; 未实测
```

事实文件：`repos/ad_models/working/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（74 文件/1,057,897B）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2610.41772v1、cs.CV、2026-10-30、Accepted WACV 2027/19 页含补充/(c) 2027 IEEE personal use、HTML 12 编号表/12 图、PDF 未下载、paper CC BY 4.0、TH Ingolstadt/TUM 5 作者；
- GitHub cvims/WorkIng commit e4497ab...、root MIT（Copyright 2026 Computer Vision for Intelligent Mobility Systems）+/vendored/submodules 许可说明、tree 2,395 entries/2,044 blobs/380,604,318B raw、curated snapshot 74 文件/1,057,897B（51 Python/21,878 行）、排除 h5/npy/PDF/images/XML/notebooks/vendored；
- 方法/Table 1–12 关键结果/局限；AST/YAML/shell/静态检查通过；未实测。

### 没证明

- 数据集/checkpoints 可用性、CARLA0.9.15 采集/训练/推理/闭环复现、Table 1–12 结果复现、跨区域 3D 检测/规划、S7/S5/fixed-rig/B2D0.0.4/LEAD 迁移。**未实测**。
