# TaCarla：CARLA LB2.0 大规模端到端数据集（2.85M+ 帧@10Hz、nuScenes 6RGB+5radar+1LiDAR、PDM/PDM-Lite expert、BEV/depth/seg/text/rarity；可视化 repo 8 files 无 LICENSE，HF 元数据超时；5 radar>S7≤4；dataset watchlist）

更新：2026-12-16  
来源：arXiv **2602.23499v4**（v4 2026-06-09，v1 2026-02-26；14 页/9 表/6 图；cs.RO 主类/cs.AI；paper **arXiv nonexclusive-distrib 1.0**；**Accepted at SAD Workshop, CVPR 2026**）；论文 PDF/abs 审计 + GitHub **`atg93/TaCarla-Visualization`** commit **`d3e8c7b89761e22bd84204efe69fb39ee8b4c116`**（2026-03-25，8 files；**无 LICENSE 文件，README 明说未包含**；仅可视化工具，无训练/规划/模型代码）静态审计；HF 数据集 `tugrul93/TaCarla` 与 `tugrul93/TaCarla_labels` API/README 请求 **2026-12-16 超时**，数据许可/大小/文件布局未验证；未下载数据/权重、无 CARLA/PySpark/Streamlit 运行；结果均论文报告（**未实测**）。  
结论先行：TaCarla 是 CARLA Leaderboard 2.0 上的大规模数据集+benchmark suite：**>2,850,000 帧 @10Hz**（CARLA **0.9.15** LB2.0 train/validation routes，按 scenario trigger 切分；**PDM/PDM-Lite rule-based expert**，论文两种叫法都出现；声称解决 Bench2Drive expert 振荡）；**NuScenes 传感器配置（位置与 nuScenes 相同）：6 RGB 相机 + 5 radars + 1 LiDAR**，另有 BEV RGB、depth、instance/semantic segmentation（同 6 相机配置）；标签含 2D/3D box、车道线/centerline、红绿灯、lane guidance、waypoints、BEV detection、规则生成 text description、归一化 IDF 风格 **rarity score**；Parquet 标签可用 PySpark 读；为对齐 nuScenes 2Hz 任务可下采样，4s→8 waypoints@2Hz；7 类对象计数（walker67,985/car7,939,572/police115,022/ambulance9,442/firetruck3,972/crossbike119,165/construction427,622；红绿灯样本 Town12 238,780/Town13 187,987）；Table2 多场景数量超 Bench2Drive/PDM-Lite（如 ConstructionObstacle 306 vs27/92、ConstructionObstacleTwoWays310 vs138/94、Accident353 vs28/88、DynamicObjectCrossing452 vs26/266）。可视化 repo：8 文件（README/requirements/两 shell/`_UI.py`/run_multiprocess.py/run_pyspark.py/utils.py），**无 LICENSE**；requirements pin `carla==0.9.15`、`pyspark==4.0.1`、`streamlit==1.50.0`、`laspy==2.5.4`、`lazrs==0.8.0`、`opencv-contrib-python-headless==4.8.1.78`、`numpy==1.26.4`、`torch==2.1.0a0+b5021ba` 等200+包；需 CARLA Python egg；读取 `<MAIN_PATH>/<TOWN>_sensors` 和 `_labels`，16帧滑窗渲染 PNG，Streamlit 浏览。**结果（论文，未复现）**：unseen Town13 open-loop Table7（2Hz，ADE/FDE/AHE/FHE）：DiffusionDrive 4s 2.69/5.58/0.27/0.21、2s 1.14/2.14/0.21/0.21、1s 0.51/0.78/0.12/0.12；Transfuser 4s 2.29/4.97/0.23/0.27、2s 0.91/1.74/0.23/0.27、1s 0.40/0.59/0.22/0.22；PlanT 2s 1.03/1.71/0.36/0.34；**closed-loop Table8（Town13 随机36个 LB2.0 场景，原 LB2 metrics）**：DiffusionDrive DS22.35/Route62.06/Penalty0.339；Transfuser 17.18/65.67/0.283；PlanT 52.95/81.67/0.658；PlanT*（rarity>0 样本训练）**59.25/81.59/0.705**；planning 训练 8×A100（DiffusionDrive 6 epochs lr7.5e-5 batch64 DS>70过滤；Transfuser 3 epochs lr7.5e-5；PlanT 50 epochs batch16 lr1e-4）；closed-loop 仅36场景，不是 B2D 220/0.0.4 协议。其他 baseline：camera-only/camera-LiDAR 3D detection（nuScenes mAP/NDS/等 Tables3–4）、TopoBDA 车道/中心线（Table5）、FCOS 红绿灯 AP59.5/AP50 88.2（Table6）。**审计/边界**：**dataset/benchmark 非模型/planner**；可视化 repo 仅8文件、无 LICENSE、无训练/规划/模型/权重代码；HF 数据集 API/README 超时、数据许可/大小/布局未验证、2.85M 帧数据量大未下载；**5 radars 超过 S7 官方评测雷达上限≤4**；相机是 nuScenes 位置/标定，不是 S7 fixed-rig 6V 1600×900 FOV/外参；CARLA0.9.15 LB2.0，非 CARLA0.9.16；PDM/PDM-Lite expert；closed-loop baseline 仅36随机 Town13 场景；无 S5 work-zone/LEAD 场景语义；未实测；**S7/S5 数据集/可视化代码审计 watchlist**（对 S5/S7 长尾分析、nuScenes 传感器兼容和 S7 雷达数量硬约束有提醒；不改 S7 顺序/SafeDriveVLA fallback/S5 LEAD/CaRL 教师路线/B2D0.0.4 路线集）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **TaCarla: A comprehensive benchmarking dataset for end-to-end autonomous driving** |
| arXiv/状态 | **2602.23499v4**（v4 2026-06-09/v1 2026-02-26；14 页/9 表/6 图；cs.RO 主类/cs.AI）；paper **arXiv nonexclusive-distrib 1.0**；**Accepted at SAD Workshop, CVPR 2026** |
| 作者/单位 | Tuğrul Görgülü*（Trutek AI/Togg，通讯）、Atakan Dağ、M. Esat Kalfaoglu、Halil İbrahim Kuru、Barış Can Cam、Halil İbrahim Öztürk、Özsel Kılınç（Trutek AI；部分作者现 Ultralytics/Amazon） |
| 代码/数据 | 视觉化 repo `atg93/TaCarla-Visualization` commit `d3e8c7b`（2026-03-25，8 files，**无 LICENSE 文件**）；数据 HF `tugrul93/TaCarla`（sensors）+`tugrul93/TaCarla_labels`（labels），**2026-12-16 请求超时未验证许可/大小**；未下载；无权重 |
| 依赖 | 可视化 requirements pin `carla==0.9.15`、`pyspark==4.0.1`、`streamlit==1.50.0`、`laspy==2.5.4`、`lazrs==0.8.0`、`opencv-contrib-python-headless==4.8.1.78`、`numpy==1.26.4`、`torch==2.1.0a0+b5021ba` 等200+包；需 CARLA Python egg |

---

## 2. 数据/结果

- **帧/采集**：>2,850,000 帧 @10Hz，CARLA0.9.15 LB2.0 train/val routes，按 trigger 切分；PDM/PDM-Lite expert；天气/ego/Parquet 标签/PlanT 管线文本/rarity score；2Hz 下采样；4s→8 waypoints@2Hz。
- **传感器**：**6 RGB + 5 radars + 1 LiDAR**（NuScenes 同位置）+ BEV RGB + depth + instance/semantic segmentation；**5 radar > S7 限制≤4**，nuScenes 相机非 fixed-rig 6V。
- **场景计数（Table2 示例 TaCarla vs Bench2Drive vs PDM-Lite）**：Accident 353/28/88；ConstructionObstacle 306/27/92；ConstructionObstacleTwoWays 310/138/94；DynamicObjectCrossing 452/26/266；BlockedIntersection 43/582/96。
- **结果（论文，未复现）**：

| 任务/模型 | 指标 |
|---|---|
| Closed-loop Table8 Town13 36 scenarios | PlanT* DS59.25/Route81.59/Penalty0.705；PlanT 52.95/81.67/0.658；DiffusionDrive 22.35/62.06/0.339；Transfuser 17.18/65.67/0.283 |
| Open-loop Table7 Town13 4s | DiffusionDrive ADE/FDE2.69/5.58；Transfuser 2.29/4.97；PlanT "-" |
| Open-loop Table7 2s | PlanT 1.03/1.71；DiffusionDrive 1.14/2.14；Transfuser 0.91/1.74 |
| Traffic light FCOS | AP59.5/AP50 88.2 |

- 对象计数：walker67,985/car7,939,572/police115,022/ambulance9,442/firetruck3,972/crossbike119,165/construction427,622；红绿灯 Town12 238,780/Town13 187,987。

---

## 3. 代码/许可/审计

1. **repo**：8 文件全部为可视化工具（Streamlit UI + multiprocess/PySpark 渲染）；**无 LICENSE 文件**（README 明说，GitHub API license None）；静态检查通过（文件/requirements/无需模型代码）；无训练/规划/模型/权重。
2. **数据**：HF URLs 请求超时，许可/大小/布局未验证；论文仅 arXiv nonexclusive-distrib 1.0，不含明确数据许可；2.85M 帧大规模未下载。
3. **局限/边界**：dataset/benchmark 非模型；5 radar 超 S7≤4；nuScenes 相机非 fixed-rig；CARLA0.9.15 非0.9.16；closed-loop baseline 仅36随机 Town13 场景非 B2D220/0.0.4；无 S5 work-zone 语义；未实测。

---

## 4. 对 S7/S5 的判断

**S7/S5：数据集/可视化 watchlist，不是部署候选或教师。**
- 可借鉴：① 2.85M 帧 LB2.0 数据 + 6cam/5radar/1LiDAR、BEV/depth/seg/text/rarity 多任务标注，可用于长尾分析/预训练参考；② PDM(‑Lite) 采集相对 Bench2Drive 振荡问题的改进思路；③ 明确暴露 S7 radar 数量约束：数据5 radar > S7 官方评测≤4，且 nuScenes 相机布局/FOV 与 fixed-rig 不同。
- 不可直接用于 S7：无模型/权重/训练代码；可视化 repo 无 LICENSE；HF 数据元数据未验证/未下载；5 radar 不合规；CARLA0.9.15 非0.9.16；仅36场景闭式基线；无 S5 work-zone；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线/B2D0.0.4 路线集**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_tacarla_contract.py` 已运行通过（读 snapshot/论文/静态检查，CPU only，无 GPU/CARLA/数据/权重）：

```text
OK: TaCarla paper/dataset/visualization-repo contract check (CPU only).
  arXiv 2602.23499v4 (v4 2026-06-09/v1 2026-02-26, 14 pages/9 tables/6 figures, cs.RO/cs.AI; arXiv nonexclusive-distrib 1.0; SAD CVPR 2026)
  TaCarla 2.85M+ frames @10Hz CARLA0.9.15 LB2.0 PDM/PDM-Lite expert; 6 RGB+5 radars+1 LiDAR nuScenes positions + BEV/depth/seg/text/rarity
  5 radars > S7 <=4 evaluator limit; nuScenes camera rig not fixed-rig 6V; CARLA0.9.15 not 0.9.16; no S5 work-zone
  visualization repo atg93/TaCarla-Visualization commit d3e8c7b: 8 files, no LICENSE, requirements pin carla==0.9.15/pyspark4.0.1/streamlit1.50.0 etc
  HF tugrul93/TaCarla + TaCarla_labels metadata timed out 2026-12-16; no dataset/weights downloaded or run
  closed-loop only 36 random Town13 LB2.0 scenarios: PlanT*59.25/81.59, PlanT52.95/81.67, DiffusionDrive22.35, Transfuser17.18
  dataset/benchmark watchlist; 未实测
```

事实/代码文件：`repos/ad_models/tacarla/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,repo_tree.txt,cpu_check_output.txt,code/...}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2602.23499v4、14页/9表/6图、cs.RO/cs.AI、arXiv nonexclusive-distrib 1.0、SAD CVPR 2026；作者/单位；
- 2.85M+帧/10Hz、6RGB+5radar+1LiDAR、PDM/PDM-Lite expert、标注/rarity/文本、Tables7–8 规划结果与 Table6 FCOS；
- 可视化 repo 8 files/commit d3e8c7b/无 LICENSE/requirements pin CARLA0.9.15；HF 元数据超时未验证；5 radar>S7≤4；
- 无 S7 fixed-rig6V+radar/LiDAR、无 CARLA0.9.16/S5、未实测边界。

### 没证明

- 数据许可/大小/布局、HF 数据内容、CARLA/PySpark 可视化复现、planning/perception 复现；S7 固定 rig 或 S5 work-zone 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2602.23499>
- <https://github.com/atg93/TaCarla-Visualization>
- <https://huggingface.co/datasets/tugrul93/TaCarla>
- <https://huggingface.co/datasets/tugrul93/TaCarla_labels>
- `repos/ad_models/tacarla/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/...}`
- `experiments/ad_models/test_tacarla_contract.py`
