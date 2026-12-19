# SPECTRA（Université Rouen Normandie/INSA Rouen/LITIS+Sorbonne ISIR；双目事件相机驾驶数据集+Python 工具链：26 序列/24.8min/10.2km/4 天，29,553 双目 RGB 对、27,648 深度帧、25.7B 事件、367.3GB；2×Prophesee EVK4 1280×720 40cm + 2×FLIR Blackfly S 1280×720 46cm + Ouster OS1-32 + iXblue Atlans A7 RTK GNSS/INS；深度=LiDAR 投影+分割引导稠密填充/稀疏点/支撑图/运动层/视差；Depth Anything 3 零样本、KISS-ICP/Faster-LIO 里程计、SGM/SE-CFF 双目事件深度；paper CC BY 4.0；GitHub jiheddachraoui/Spectra 代码 BSD-3-Clause/数据 CC BY-NC-SA 4.0，commit 44e1bb0...，snapshot 23 文件/98,178B、13 Python/1,039 行 AST/1 YAML 静态通过，数据 367.3GB 未下载；S7/S5 双目事件相机数据集/传感器融合/夜间隧道感知鲁棒性 watchlist）

更新：2026-12-18  
来源：arXiv **2612.26043v1**（提交 2026-12-16；cs.CV 主类+cs.RO；comments **14 pages, 8 figures, 9 tables. Data paper. Dataset: this https URL**；无 journal ref；HTML **8 图/9 表**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；7 作者 Jihed Dachraoui*、Anass El Moudni*、Elsa Planterose、Sébastien Kramm、Hind Laghmara、Fabio Morbidi、Rémi Boutteau（Université Rouen Normandie、INSA Rouen Normandie、Université Le Havre Normandie、Normandie Université，LITIS UR 4108，Rouen，France；Sorbonne Université，ISIR UMR 7222，Paris，France）；项目/数据页 **`https://litis-spectra.univ-rouen.fr/`**（2026-12-18 可访问；逐序列分类型归档，`FILES.json` SHA-256，download_spectra.sh/.ps1；外部数据 367.3GB 未下载）；代码链接 GitHub **`jiheddachraoui/Spectra`** main commit **`44e1bb00dd684c8d3c44d19251416ce189bf97d5`**（2026-12-17T07:26:54Z "README: data badge and project page link point to https://litis-spectra.univ-rouen.fr/"; created 2024-11-25T10:53:10Z；pushed 2026-12-17T07:29:46Z；API size 118,978KB；2 stars/0 forks；113 commits；0 releases；**BSD-3-Clause** LICENSE 1,501B Copyright (c) 2024 jiheddachraoui；tree **43 entries/37 blobs/42,814,453B raw**）。Curated snapshot 6 根文件 + `code/` **23 文件/98,178B**（13 Python/1,039 行；4 MD；1 `.launch`；1 YAML；1 TXT；2 `.gitignore`；LICENSE）；排除 14 个 `docs/media` 文件 42,716,275B（3 GIF、3 JPG、5 PNG、2 PDF、1 MP4）；无权重/数据/checkpoint/PDF。

结论先行：事件相机高时间分辨率/高动态范围，但带双目事件与稠密深度标签的驾驶数据集仍稀缺。**SPECTRA** 用装在车顶前向支架的 2 台 Prophesee EVK4 事件相机（1280×720，40cm 基线，GPS 对齐 20Hz 触发、每 50ms 两沿）、2 台 FLIR Blackfly S RGB（1280×720，20Hz 外触发，46cm 基线）、Ouster OS1-32 LiDAR（32 线×1024，100m，20Hz）与 iXblue Atlans A7 RTK GNSS/INS（Septentrio AsteRx4，6-DoF IMU 200Hz，水平 0.006m+0.5ppm/垂直 0.010m+1ppm），在法国鲁昂周边 4 天采 **26 个精选序列（24.8min/10.2km）**：2024-10-24 黎明 2 序列、2024-11-28 夜间郊区 1 序列、2024-11-29 白天隧道+郊区 3 序列、2025-07-22 白天城市/郊区 20 序列；共 **29,553 双目 RGB 对、27,648 深度帧、25.7B 事件、367.3GB**（含原始 ROS bag；逐序列 `calib.yaml`、`pairs.csv`、RGB 未校正 1280×720 PNG、DSEC 风格事件 HDF5（Zstandard，`t_offset`/`ms_to_idx`）+GPS 对齐触发沿 `trigger.txt`、`depth/{dense,sparse,support,moving,disparity}`、`lidar_ins/{scans.pcd,traj.txt}`、`lidar_bin`）。深度 GT：LiDAR 投影到相机；累积 LiDAR 地图（Faster-LIO）负责静态背景、最近原始扫描负责运动物体；分割引导区域稠密填充到 50m，并给出实测稀疏 LiDAR 点、逐像素支撑图、运动层与视差（`f*B/depth`）。论文报告稠密标签与原始 LiDAR 在 91% 像素一致（排除 3px 深度边缘带后 97.8%）、轨迹在 withheld INS 0.13m 内；初测三个任务：Depth Anything 3 零样本单目度量深度（1,099 帧总体 AbsRel .221/RMSE 11.1m/δ1 .844；夜间 .284/8.4/.587）、LiDAR 里程计（KISS-ICP 总体 ATE 2.10m/RPE100 5.0%/旋转 1.65° vs Faster-LIO .59m/1.0%/.65°；隧道 KISS 29.83m vs Faster 5.62m）、双目事件深度（8 个未参与训练的测试序列/432 帧，SGM MAE 6.32px/1PE 66.1%/δ1 .727；SE-CFF 零样本 3.89/63.2%/.809；微调 8 epochs 2.60/55.9%/.847，夜间 δ1 .499→.740；结论称微调在含夜间未见序列上让视差误差降 33%）。工具链 Python 3.8+（`toolkit/spectra` 7 模块 + 6 脚本 + Faster-LIO 配置；requirements numpy/opencv-python/pillow/pyyaml/h5py/hdf5plugin，`raw_bag.py` 另需 ROS1 `rosbag`，`read_bag_example.py` 用 `rosbags`）；`code/` 13 Python AST/1 YAML safe_load/静态检查通过（纯 CPU smoke：`depth.edge_band` 常量/阶跃与 `semantic` 颜色-ID 往返通过）；本地缺 hdf5plugin/rosbags/rosbag 且数据集未下载，工具链/脚本/HDF5/ROS bag/评测**未运行**。局限：24.8min 仅一城（鲁昂）、仅 1 条夜间与 2 条隧道序列；OS1-32 对细杆/自行车稀疏；深度边缘存在地图-图像对齐残差（提供支撑图/3px 边缘带）；1,739/29,387 帧（5.9%）地图未确认导致深度空；10 序列丢帧、2 序列记录中断；传感器时钟未统一；2025 RGB 左右曝光相差 3.6–22ms（2024 在 0.4ms 内）；事件外参未在行驶数据核验；语义/目标检测标签与官方 train/val/test split 尚未在 v1.0 发布；雨/雾/雪与车载防震防水支架待后续；数据 CC BY-NC-SA 4.0 非商用、367.3GB 未下载；无 planner/控制/世界模型/闭环；非 S7 fixed-rig 6V+5 radar/LiDAR，非 CARLA0.9.16/B2D0.0.4/S5 work-zone/LEAD。**S7/S5 双目事件相机数据集/传感器融合/夜间隧道感知鲁棒性 watchlist**，不是策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **SPECTRA: A Stereo Event Camera Driving Dataset for Multimodal Perception** |
| arXiv/状态 | **2612.26043v1**（2026-12-16；cs.CV 主类+cs.RO；comments 14 pages, 8 figures, 9 tables. Data paper. Dataset URL；HTML 8 图/9 表；PDF 未下载；paper CC BY 4.0） |
| 作者/单位 | Jihed Dachraoui、Anass El Moudni、Elsa Planterose、Sébastien Kramm、Hind Laghmara、Fabio Morbidi、Rémi Boutteau；Université Rouen Normandie/INSA Rouen Normandie/Université Le Havre Normandie，LITIS UR 4108；Sorbonne Université，ISIR UMR 7222 |
| 项目/代码/许可 | 数据页 `https://litis-spectra.univ-rouen.fr/`（367.3GB 外部归档未下载）；GitHub `jiheddachraoui/Spectra` main commit `44e1bb00dd684c8d3c44d19251416ce189bf97d5`（2026-12-17；113 commits；0 releases；API 118,978KB；2 stars/0 forks；**代码 BSD-3-Clause** LICENSE 1,501B；**数据 CC BY-NC-SA 4.0**；tree 43 entries/37 blobs/42,814,453B raw）；snapshot 6 根文件+`code/` 23 文件/98,178B（13 Python/1,039 行；4 MD；1 launch；1 YAML；1 TXT；2 .gitignore；LICENSE）；排除 14 docs/media 42,716,275B（3 GIF/3 JPG/5 PNG/2 PDF/1 MP4）；无权重/数据/checkpoint/PDF |
| 方法/评测 | 2×Prophesee EVK4 1280×720 40cm GPS 对齐 20Hz 触发 + 2×FLIR Blackfly S 1280×720 20Hz 46cm + Ouster OS1-32 32ch×1024 20Hz 100m + iXblue Atlans A7 RTK GNSS/INS 200Hz；26 序列/24.8min/10.2km/4 天/29,553 RGB 对/27,648 深度帧/25.7B 事件/367.3GB；Depth Anything 3 零样本、KISS-ICP vs Faster-LIO、SGM/SE-CFF 双目事件深度 |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **传感器/标定**：Kalibr 相机内参 + 4 相机联合标定（事件相机经 E2Calib 重建帧）、相机-LiDAR、LiDAR-IMU（2024-10、2024-11、2025-07 三次标定；2024 用 AprilGrid 6×6 7cm，2025 用 checkerboard 8×11 6cm；RGB/事件基线 2024 为 0.465/0.405m、2025 为 0.460/0.397m）；逐序列 `calib.yaml` 包含内参/外参/校正/时延；事件触发沿 GPS 对齐 20Hz（每 50ms 两沿），绝对事件时间 `t_offset+t`。
- **数据/格式**：26 序列（鲁昂，2024-10-24 黎明 2 序列/1.2min/0.51km/1,495 RGB 对/1,480 深度帧/0.68B 事件；2024-11-28 夜间 1/1.1/.31/1,261/1,252/.34；2024-11-29 隧道+郊区 3/4.2/3.44/5,027/4,359/6.54；2025-07-22 城市/郊区 20/18.2/5.96/21,770/20,557/18.15；合计 26/24.8/10.2/29,553/27,648/25.7）；每序列 `rgb/{left,right}` 原始未校正 PNG、`pairs.csv`、`events/{left.h5,right.h5,trigger.txt}`（`x` uint16 0–1279、`y` uint16 0–719、`p` uint8、`t` uint32 µs、`t_offset` int64、`ms_to_idx`；Zstandard 需 hdf5plugin）、`depth/{dense,sparse,support,moving,disparity}`、`lidar_ins/{scans.pcd,traj.txt}`、`lidar_bin/lidar` + `column_t_ns.npy`、`calib.yaml`、`preview/`、`raw/<id>.bag`（ROS1，不含相机图）；项目页按序列/类型归档，`FILES.json` SHA-256。
- **GT/质检/评测**：LiDAR→相机投影；累积 LiDAR 地图静态背景 + 最近扫描运动物体；分割引导区域稠密填充≤50m；支撑图/运动层/视差；已并入 DSEC 等元数据（Table 1 对比）；数据检查：稠密标签与原始 LiDAR 91% 像素一致（排除 3px 边缘带 97.8%）、轨迹与 withheld INS 偏差 0.13m 内；Table 6 留出 LiDAR 填充：像素 δ10 .999→.924/AbsRel .033/RMSE 4.30m，9px 块 .911/.039/4.73，25px .890/.050/5.35，61px .823/.073/6.68。
- **基线结果**：Depth Anything 3 零样本度量深度 Table 7：Day2024 47 帧 .106/5.0/.930（中位缩放 .066/.942/.94）；Day2025 817 .227/12.0/.858（.215/.871/1.04）；Dawn 58 .210/9.3/.797（.133/.877/.90）；Night 50 .284/8.4/.587（.129/.830/.83）；Tunnel 127 .205/9.8/.847（.117/.905/.90）；All 1,099 .221/11.1/.844（.189/.876/1.01）；运动像素 644 .094/2.6/.933。Table 8 LiDAR 里程计（中位 ATE/RPE100/旋转；KISS-ICP vs Faster-LIO）：Day2024 5.36/6.4%/4.17° vs .65/.8%/.34°；Day2025 1.50/3.7%/1.60 vs .45/.9%/ .62；Dawn 2.05/5.0/1.60 vs 1.11/2.7/1.27；Night 1.13/1.3/.46 vs .92/1.5/.56；Tunnel 29.83/13.4/1.72 vs 5.62/3.0/1.29；All 2.10/5.0/1.65 vs .59/1.0/.65。Table 9 双目事件深度 8 个未训练测试序列/432 帧（每 25 帧取 1；半分辨率；SGM 无学习 / SE-CFF 零样本 / SE-CFF 微调 8 epochs；MAE px、1PE%、δ1）：Day2024* 3.49/59.9%/.880 → 1.99/49.3/.939 → 1.53/52.8/.959；Day2025 4.80/62.5/.723 → 4.33/64.5/.746 → 2.69/50.7/.813；Dawn 9.87/71.7/.654 → 2.71/56.7/.891 → 2.17/59.6/.893；Night 18.79/87.5/.499 → 6.51/82.5/.720 → 4.56/75.3/.740；Tunnel 4.09/68.3/.792 → 2.12/55.2/.938 → 1.39/49.9/.953；All 6.32/66.1/.727 → 3.89/63.2/.809 → 2.60/55.9/.847（*训练未含该条件）。
- **工具链**：`toolkit/spectra/{dataset,depth,events,rectify,semantic,stereo_labels}.py`（`Sequence`/`sequence_ids`/`edge_band`/`EventFile`/`window`/`render`/`StereoRig`/`CLASSES`/`VOID`/`colors_to_ids`/`ids_to_colours`/`label_right`/`complete_disparity`/`warp_to_right`）；脚本 `quickstart_read`、`show_depth`、`render_events`、`label_right`、`raw_bag`（ROS1 rosbag）、`read_bag_example`（rosbags）；`faster_lio/mapping_ouster32.launch`+`ouster32.yaml`；`docs/DATA_FORMAT.md`+`DATA_NOTES.md`；仓库无 tests。
- **局限**：仅 24.8min 单城（鲁昂）、1 条夜间+2 条隧道；OS1-32 薄结构稀疏；边缘对齐残差/支撑掩码；5.9% 空深度帧；10 序列丢帧+2 记录空隙；时钟未合并；2025 左右曝光 3.6–22ms 间隔；事件外参未行车核验；v1.0 无语义/检测标签、无官方 split；雨雾雪/抗震支架未来工作；数据非商用 367.3GB 未下载；工具链未运行；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD。

---

## 3. 代码/许可/审计/边界

1. **许可**：代码/toolkit **BSD-3-Clause**（根 `LICENSE` 1,501B，Copyright (c) 2024 jiheddachraoui；GitHub API BSD-3-Clause）；数据 **CC BY-NC-SA 4.0**（非商业、署名、相同方式共享；商业用途需联系；README 2026-12-17 更新）；论文 **CC BY 4.0**；docs 与 toolkit 同仓库代码许可；外部原始 ROS bag/事件/RGB/深度/LiDAR INS 数据适用数据许可；外部工具（rosbag/rosbags/Faster-LIO/hdf5plugin/OpenCV/h5py/Depth Anything 3/SE-CFF/KISS-ICP）各自条款。
2. **CPU-only 审计（2026-12-18）**：snapshot 6 根文件+`code/` 23 文件/98,178B；13 Python AST（1,039 行）、1 YAML safe_load、静态 README/LICENSE/DATA_FORMAT/DATA_NOTES/toolkit/requirements/source 检查通过；纯 CPU smoke：`edge_band` 常量/阶跃与 `semantic` 颜色-ID 往返通过；仓库无 tests；本地缺 `hdf5plugin`/`rosbags`/`rosbag` 且无 SPECTRA 数据，所以 toolkit 导入/事件 HDF5/脚本/ROS bag 抽出/数据评测未运行；无 GPU/CUDA/CARLA；无 `__pycache__`/`.pyc`；`test_spectra_contract.py` 通过且 `cpu_check_output.txt` 与 stdout 完全一致。
3. **边界**：仅感知数据集+读取/可视化/右目标签工具链，无 planner/控制器/世界模型/闭环/action policy/教师；相机为前向双目事件+R05 双目 RGB+单 LiDAR+RTK INS，非 S7 fixed-rig 6V+5 radar/LiDAR；数据 367.3GB 外部非商用；非 CARLA0.9.16/B2D0.0.4/S5 runtime/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：双目事件相机数据集/传感器融合与夜间隧道感知鲁棒性 watchlist，不是部署候选/教师。**
- 可借鉴：事件相机+RGB+LiDAR+RTK INS 车顶支架/三方标定流程与逐序列 `calib.yaml`；GPS 对齐触发/事件绝对时间/DSEC 风格 HDF5+Zstandard；LiDAR 地图+最近扫描的运动/静态分层与分割引导稠密深度、支撑图/运动层/视差；留出 LiDAR 填充检查；Depth Anything 3/KISS-ICP/Faster-LIO/SE-CFF 基线协议；夜间/隧道/黎明低光条件指标；Python 读取/渲染/右目标签工具链设计。
- 不可直接用于 S7/S5：数据集 367.3GB 未下载且 CC BY-NC-SA 4.0 非商用；无 planner/控制器/世界模型/闭环；前向双目事件相机并非 S7 fixed-rig 6V+5 radar/LiDAR；无 CARLA0.9.16/B2D0.0.4/S5 work-zone/LEAD 运行；工具链本地 hdf5plugin/rosbags/rosbag 缺失未运行；**不改 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_spectra_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- 快照 6 根文件+`code/` 23 文件/98,178B（13 Python/1,039 行；4 MD；1 launch；1 YAML；1 TXT；2 .gitignore；LICENSE）；排除 14 docs/media/42,716,275B；无二进制/权重/数据/PDF/图片；无 `__pycache__`/`.pyc`。
- 13 Python AST、1 YAML safe_load、静态 README/LICENSE/DATA_FORMAT/DATA_NOTES/toolkit/requirements/source 检查通过；`cpu_check_output.txt` 与测试 stdout 完全一致。
- 事实文件：`repos/ad_models/spectra/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.26043v1（2026-12-16，cs.CV 主类+cs.RO，comments 14 页/8 图/9 表 Data paper，HTML 8 图/9 表，paper CC BY 4.0，7 作者 Rouen/LITIS/Sorbonne ISIR）；项目页可访问；GitHub `jiheddachraoui/Spectra` commit `44e1bb00...`（代码 BSD-3-Clause 1,501B、数据 CC BY-NC-SA 4.0、113 commits、tree 43 entries/37 blobs/42,814,453B raw、snapshot 23 文件/98,178B 排除 14 media/42,716,275B）；13 Python AST/1 YAML/静态检查与纯 CPU smoke 通过；未实测。
- 方法（传感器支架/标定、触发与事件格式、逐帧深度/支撑/运动层/视差、工具链）、数据集统计、Tables 1–9 数字与限制/边界；未实测。

### 没证明

- 367.3GB 数据集下载/完整读取、事件 HDF5/ROS bag 抽取、工具链导入与脚本运行（缺 hdf5plugin/rosbags/rosbag）、Tables 1–9/图1–8 复现、Depth Anything 3/KISS-ICP/Faster-LIO/SE-CFF 训练与评测、真实车采集/标定复现、任何 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移或闭环安全评测；**未实测**。
