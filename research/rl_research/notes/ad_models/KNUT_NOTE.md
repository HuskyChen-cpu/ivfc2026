# KnUT（TU Berlin/University of Zagreb/Heinrich-Heine-University Düsseldorf；多模态驾驶 OoD 感知/跟踪基准+代码：货运自行车 OAK-D LR 786×480@30Hz RGB/立体深度 + Blickfeld Cube 1 Outdoor 48 线 11.14Hz LiDAR，同步≤20ms；验证 14 序列/1,799 帧、私有测试 71 序列/7,337 帧，27 个 OoD 物体/验证 9 类、Classic/Occlusion/Remote 至 200m；任务像素/点级 OoD 检测、实例跟踪、早识别 FV/HD；UNO 测试相机 AP 80.61/FPR95 8.02/MOTA .35/FV .03，LiDAR RbA sIoU 48.90/FV .23/HD .31；paper CC BY 4.0；GitHub NGrabow/Knowing_Unknown_Things MIT+第三方条款，commit 952a4d1...，snapshot 180 文件/739,025B、135 Python/18,010 行 AST/20 YAML/5 shell 通过+合成跟踪测试 13 项通过，数据集/权重未下载；S7/S5 多模态 OOD 感知基准/评测协议 watchlist）

更新：2026-12-18  
来源：arXiv **2612.25570v1**（提交 2026-12-15；cs.CV 主类+cs.LG；comments **24 pages, 12 figures**；无 journal ref；HTML **12 图/6 表**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；6 作者 Natalie Grabowsky、Anja Delić、Robin Chan、Tobias Riedlinger、Kira Maag、Hanno Gottschalk（Technical University of Berlin；University of Zagreb；Heinrich-Heine-University Düsseldorf）；项目/leaderboard **`https://knut.math.tu-berlin.de/`**（2026-12-18 HTTP 200；页面写明 "Under construction. This site is not yet open for submissions. Dates, tasks and metrics may still change."；验证集下载链接 "coming soon"）；代码 GitHub **`NGrabow/Knowing_Unknown_Things`** main commit **`952a4d1c7ad36f7d09bdd16a6edf98437473cb8d`**（2026-12-15T12:41:54Z "Update README.md"; created 2026-12-09T12:22:49Z；pushed 2026-12-15T12:41:54Z；API size 228KB；0 stars/0 forks；**MIT** LICENSE 1,073B Copyright (c) 2026 The KnUT Authors；2 commits（`b32dc93b` 初始代码、`952a4d1c` README）；0 releases；tree **235 entries/180 blobs/739,025B raw**）。Curated snapshot 6 根文件+`code/` **180 文件/739,025B**（135 Python/18,010 行；20 YAML；9 MD；8 LICENSE；3 SH；2 `.sbatch`；1 TXT；`.gitignore`；`.gitkeep`）；全部 180 blob 保留；无权重/数据/checkpoint/图片/PDF。验证数据 Zenodo DOI `10.5281/zenodo.25238248`、辅助无标注深度+RADAR `10.5281/zenodo.25235654`（均未下载；本地 Zenodo API 403/SSL 失败）；私有测试不可得；repo README 数据集下载链接/许可仍为 TODO；论文 Dataset Card 说明数据 **CC BY 4.0**。

结论先行：现有 OoD 感知基准多单模态、单帧、少遮挡/远距、少跨模态实例对应。**KnUT（Knowing Unknown Things）** 用货运自行车可拆卸传感器架在真实城市交通采集：OAK-D LR Luxonis 相机（RGB+立体深度，786×480，30Hz，FOV 80°×64°）与 Blickfeld Cube 1 Outdoor LiDAR（11.14Hz，48 线 0.4° 间距，FOV 65°×28°，手动配置；ROS Noetic 同步误差≤20ms，MFCalib 标定；时速≤20km/h）；18 条道路、>9 个月；验证含 9 类 27 个 OoD 物体（Garden gnome、Bobby car、dog、stuffed animal、banner、gaming seat、air mattress、seat、toolbox）；场景覆盖 Classic（<20m）、Occlusion、Remote sensing（最远 200m）；天气晴/阴/雪、光照亮/灰/阴影、补丁/光滑沥青等。标注：VLTSeg 19 类 Cityscapes 预标（819×409 微调）+ SAM3 重标/视频跟踪 + Labelme 人工修正 + SegmentsAI 人工 LiDAR 实例重标；相机语义+实例、LiDAR 实例 OoD；OoD 实例跨帧且跨相机/LiDAR 一致；人脸换脸/车牌模糊匿名化；另有无标注双目深度与 40 水平点 RADAR 辅助数据（未用于基线）。划分：**验证 14 序列/1,799 帧**（Zenodo DOI，leaderboard 链接 "coming soon"），**测试 71 序列/7,337 帧**（私有）；合计 85 序列/9,136 帧；序列 22–332 帧；每 clip 1–7 个 OoD 实例；OoD 占 **0.735% 像素 / 1.598% LiDAR 点**；平均物体 1,791 像素、最大 49,703（约 12% 画面）；最大距离 200m。任务：相机像素级 OoD 检测（FPR95/TPR5/AP/F1/sIoU/PPV，ISSU/SMIYC 协议）、LiDAR 点级 OoD（tp/pp、recall、sIoU）、OoD 实例跟踪（MOTA/MOTP/MT/PT/ML；eval README 含 IDSW；LiDAR Table 3 报 MOTP/MT/PT/ML）与**早识别**（首见帧 `FV=1−(i−N0)/(Nf−N0)`；LiDAR 另加最高距离 `HD=(d−Df)/(D0−Df)`，范围 [−1,1]，未检测 −1，按尺寸三分位）。基线：相机 Max-Softmax、Entropy-Max、SynBoost（DeepLabV3+ WideResNet38）与 UNO（外部 Open-set-M2F 异常图 + 连通域/Kalman/SORT 跟踪）；LiDAR RbA、Max-Softmax、Max-Entropy（Mask4Former3D，DBSCAN 3D 聚类跟踪）；外部预训练权重未包含。结果（论文 HTML v1，**未实测**）：Table 2 相机测试 UNO **AP 80.61/FPR95 8.02/F1 50.87/sIoU 50.35/PPV 48.17/MOTP 7.11/MOTA 0.35/MT-PT-ML 24/47/52/FV 0.03**（验证 AP 75.47/3.35/MOTA 0.21/FV 0.14），测试其余 SynBoost 19.95 AP、EntrMax 19.15、MaxSoft 7.77；Table 3 LiDAR 测试 RbA tp/pp 4.37、recall 82.88、sIoU 48.90、MOTP 264.74、MT/PT/ML 41/74/6、FV 0.23、HD 0.31（验证 sIoU 60.63/FV 0.53）；Table 4 相机 UNO 条件分解：大 84.30 AP/2.92 FPR95、中 44.97/91.01、小 18.54/94.60、运动 61.96/90.04、雪天 82.06/77.19、遮挡 81.61/11.19、远程 86.53/1.17；Table 5 相机跟踪测试 UNO MOTP/MOTA 7.11/0.348，其余均为负 MOTA；Table 6 相机早识别测试 UNO mFV/hFV/miFV/sFV 0.027/0.055/0.091/−0.055（其余更差）。工具链为完整基线/跟踪/评测/标注/匿名化代码；本地 CPU-only：135 Python AST（18,010 行）通过（仅 SyntaxWarning）、20 YAML safe_load、5 shell（3 `.sh`+2 `.sbatch`）bash -n 通过、`uno_tracking/tests/test_baseline.py` 13 项合成检查 + `_all_pass` 全部 PASS（14 行 `[PASS]`：跟踪 ID 保持/匹配/保留边界/重置、>uint16 序列化、MOTA 公式、早识别 20% 覆盖、空输入）；仓库无其他测试；本地缺 torch/torchvision/mmcv/mmseg/mmdet/mmengine/pytorch_lightning/hydra/omegaconf/open3d/connected_components_3d/ood_metrics/pycocotools/timm/transformers/sam3/labelme，且数据/权重未下载，图像/LiDAR/跟踪/评测管线**未运行**。局限：OoD 物体为真实道路摆拍（Staged）非自然发生；货运自行车 ≤20km/h 非乘用车；单前向 786×480 相机 + 48 线 11.14Hz LiDAR（非 6V/5 radar）；验证仅 14 序列、测试私有；leaderboard 施工中未开放提交、验证下载链接 "coming soon"、repo README 数据集链接/许可 TODO；需外部 DeepLabV3+/SynBoost/Mask4Former3D STU/UNO 权重与重型 CUDA 栈；标注可能有少量噪声、LiDAR 稀疏；无 planner/动作标签/闭环；第三方 SPADE CC BY-NC-SA 4.0 非商用；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD。**S7/S5 多模态 OOD 感知/跟踪/早识别基准与评测协议 watchlist**，不是策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **A Benchmark for Knowing Unknown Things in Multi-Modal Sensor Streams** |
| arXiv/状态 | **2612.25570v1**（2026-12-15；cs.CV 主类+cs.LG；comments 24 pages, 12 figures；无 journal ref；HTML 12 图/6 表；PDF 未下载；paper CC BY 4.0） |
| 作者/单位 | Natalie Grabowsky、Anja Delić、Robin Chan、Tobias Riedlinger、Kira Maag、Hanno Gottschalk；Technical University of Berlin；University of Zagreb；Heinrich-Heine-University Düsseldorf |
| 代码/许可 | GitHub `NGrabow/Knowing_Unknown_Things` main commit `952a4d1c7ad36f7d09bdd16a6edf98437473cb8d`（2026-12-15；2 commits；0 releases；API 228KB；0 stars/0 forks；**MIT** LICENSE 1,073B；tree 235 entries/180 blobs/739,025B raw）；snapshot 6 根文件+`code/` 180 文件/739,025B（135 Python/18,010 行；20 YAML；9 MD；8 LICENSE；3 SH；2 .sbatch；1 TXT；.gitignore；.gitkeep）；全部 180 blob 保留；无权重/数据/PDF/图片；第三方代码保留各自许可（含 SPADE CC BY-NC-SA 4.0） |
| 项目/数据 | leaderboard `https://knut.math.tu-berlin.de/` 2026-12-18 HTTP 200 但施工中/未开放提交/验证链接 coming soon；验证 14 序列/1,799 帧（Zenodo DOI 10.5281/zenodo.25238248，未下载），测试 71 序列/7,337 帧私有；辅助深度/RADAR DOI 10.5281/zenodo.25235654 未下载；论文数据许可 CC BY 4.0 |
| 方法/评测 | 货运自行车相机+LiDAR 真实城市 OoD 序列基准；像素/点级 OoD 检测、实例跟踪、早识别 FV/HD；相机 4 基线（Max-Softmax/Entropy-Max/SynBoost/UNO）、LiDAR 3 基线（RbA/Max-Softmax/Max-Entropy on Mask4Former3D） |

---

## 2. 数据/方法/结果（论文 HTML v1，未实测）

- **传感器/采集**：OAK-D LR Luxonis（RGB+立体深度，786×480，30Hz，FOV 80°×64°）+ Blickfeld Cube 1 Outdoor（11.14Hz，48 线，0.4° 间距，FOV 65°×28°）；ROS Noetic 同步≤20ms；MFCalib 标定；货运自行车≤20km/h；18 条道路、>9 个月；27 个 OoD 物体；验证 9 类名单见上；场景 Classic/Occlusion/Remote；天气/光照/路面多样；人脸换脸+车牌模糊；LiDAR 无个人可识别信息；辅助无标注深度+RADAR 40 水平点。
- **标注/统计**：VLTSeg 预标 Cityscapes 19 类（819×409 微调）+ SAM3 重标/跟踪 + Labelme 人工 + SegmentsAI 人工 LiDAR 实例；跨帧、跨相机/LiDAR OoD 实例一致；验证 14 序列/1,799 帧、测试 71/7,337 帧、共 85/9,136 帧；序列 22–332 帧；每 clip 1–7 实例；OoD 占 0.735% 像素/1.598% 点；平均 1,791 像素、最大 49,703（~12% 画面）；距离至 200m。
- **指标/公式**：相机检测 FPR95/TPR5/AP/F1/sIoU/PPV（ISSU/SMIYC 阈值 .25–.75）；LiDAR 点级 tp/pp/recall/sIoU；跟踪 MOTA/MOTP/MT/PT/ML（eval README 同时含 IDSW；LiDAR Table 3 报 MOTP/MT/PT/ML）；早识别 `FV=1-(i-N0)/(Nf-N0)`、LiDAR `HD=(d-Df)/(D0-Df)`，范围 [-1,1]、未检测 -1、尺寸三分位 small/medium/large（按验证集三分位）；20% 覆盖边界算 PT（合成测试覆盖）。
- **基线/表格**：Table 1 数据集对比（KnUT 7,337/1,799 帧、71/14 序列、Real/Staged/复杂场景/二值实例 (C+L)/跟踪/隐藏测试；其余相机与相机+LiDAR 基准对比）。Table 2 相机验证/测试（数值见上）。Table 3 LiDAR 验证/测试（RbA 等数值见上）。Table 4 相机测试条件/尺寸分解（UNO 季节/天气/路面/场景 AP/FPR95 见上）。Table 5 相机测试跟踪（UNO 7.11/0.348、SynBoost 22.46/-8.309、EntrMax 29.14/-3.342、MaxSoft 41.67/-23.230）。Table 6 相机早识别测试（UNO 0.027/0.055/0.091/-0.055；SynBoost 0.100/0.382/0.098/-0.050；EntrMax -0.201/0.376/-0.297/-0.415；MaxSoft -0.664/-0.387/-0.728/-0.750）。
- **局限**：真实道路摆拍 OoD；货运自行车速度/视角非乘用车；单前向低分辨率相机+稀疏 48 线 LiDAR；验证规模小、测试私有且 leaderboard 未开放/验证链接 coming soon；repo README 数据集链接/许可 TODO；需外部权重与重型 CUDA/MMSeg/Minkowski 栈；标注偶有噪声、LiDAR 稀疏；无 planner/动作/闭环；第三方 SPADE CC BY-NC-SA 4.0 非商用；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD。

---

## 3. 代码/许可/审计/边界

1. **仓库内容**：`knut_ood_image_baselines/`（DeepLabV3+ WideResNet38；Max-Softmax/Entropy-Max/SynBoost 推理）、`knut_ood_lidar_baseline/`（Mask4Former3D 配置/数据/模型/训练器）、`knut_ood_tracking_baseline/`（图像/LiDAR 跟踪）、`uno_tracking/`（UNO 异常图跟踪+测试）、`evaluation_protocol_knut/`（图像+LiDAR 检测/跟踪/早识别评测）、`labeling_pipeline/`（VLTSeg/MMSeg/SAM3/Labelme/SegmentsAI）、`anonymization/`（换脸/车牌模糊）、`requirements.txt`（torch 2.1.1+cu121、mmcv 2.1.0、mmseg 0.25.0、mmengine 0.10.7、lightning 2.5.0.post0、hydra 1.3.8、open3d 0.19.0、connected-components-3d 4.0.0、ood-metrics 1.1.2、editable detectron2/mmdet 等）。
2. **CPU-only 审计（2026-12-18）**：snapshot 6 根文件+`code/` 180 文件/739,025B；135 Python AST（18,010 行）通过（仅 SyntaxWarning）、20 YAML safe_load、5 shell（3 `.sh`+2 `.sbatch`）`bash -n` 通过；`uno_tracking/tests/test_baseline.py` 13 项合成检查 + `_all_pass` 通过（14 行 `[PASS]`；含跟踪器 ID/匹配/保留边界/重置、>uint16 序列化、MOTA 公式、20% 覆盖早识别、空输入处理）；仓库无其他测试；本地缺 torch/torchvision/mmcv/mmseg/mmdet/mmengine/pytorch_lightning/hydra/omegaconf/open3d/connected_components_3d/ood_metrics/pycocotools/timm/transformers/sam3/labelme，且数据/权重未下载，图像/LiDAR/跟踪/评测管线未运行；无 GPU/CUDA/CARLA；无 `__pycache__`/`.pyc`；`test_knut_contract.py` 通过且 `cpu_check_output.txt` 与 stdout 完全一致。
3. **许可**：代码根 **MIT LICENSE 1,073B** Copyright (c) 2026 The KnUT Authors（8 份子目录副本）；adapted 第三方保留原许可：road-anomaly-benchmark/meta-ood 经作者许可使用、NVIDIA semantic-segmentation BSD-3-Clause、deeplab_v3 MIT、inplace_abn BSD-3-Clause、cityscapesScripts own、SynBoost MIT、SPADE via SynBoost **CC BY-NC-SA 4.0（非商用）**、OOD-Tracking MIT、STU/Mask4Former3D MIT、VLTSeg MIT、MMSeg Apache-2.0、SAM3 SAM License、Labelme GPL-3.0、InsightFace/Ultralytics 各自；外部权重原条款；数据集论文 Dataset Card 写 **CC BY 4.0**（repo README 数据集下载链接/许可 TODO）；Zenodo 数据未下载（本地 API 403/SSL）。
4. **边界**：仅感知 OOD 基准+基线/评测/标注代码；无 planner/控制/动作策略/世界模型/闭环；非 S7 fixed-rig 6V+5 radar/LiDAR，非 CARLA0.9.16/B2D0.0.4/S5 work-zone/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：多模态（相机+LiDAR）OOD 感知/跟踪/早识别基准与评测协议 watchlist，不是部署候选/教师。**
- 可借鉴：OoD 检测/跟踪/早识别统一基准（FPR95/TPR5/AP/sIoU/MOTA/FV/HD 指标与大小分档）；跨帧、跨模态一致实例 ID 标注/评测流程；遮挡/远程/多天气/多光照/多种路面场景设计；匿名化与 VLTSeg+SAM3+人工的标注/质检管线；图像/LiDAR 基线与隐藏测试/leaderboard 流程；合成跟踪测试中的保留边界、>uint16 ID、MOTA 公式、20% 覆盖边界等边界检查。
- 不可直接用于 S7/S5：数据未下载且验证规模小/测试私有、leaderboard 施工中；OoD 为真实道路摆拍、货运自行车非乘用车；单前向低分辨率相机+48 线 LiDAR 非 fixed-rig 6V+5 radar/LiDAR；需外部权重与重 CUDA 栈，未运行；无 planner/动作/闭环/安全认证；SPADE 第三方 CC BY-NC-SA 4.0；非 CARLA0.9.16/B2D0.0.4/S5 work-zone/LEAD；**不改 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_knut_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- 快照 6 根文件+`code/` 180 文件/739,025B（135 Python/18,010 行；20 YAML；9 MD；8 LICENSE；3 SH；2 .sbatch；TXT；.gitignore；.gitkeep）；全部 180 blob 保留；无二进制/权重/数据/PDF/图片；无 `__pycache__`/`.pyc`。
- 135 Python AST、20 YAML safe_load、5 shell `bash -n`、`uno_tracking/tests/test_baseline.py` 13 项合成检查+`_all_pass` 通过；`cpu_check_output.txt` 与测试 stdout 完全一致。
- 事实文件：`repos/ad_models/knut/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.25570v1（2026-12-15，cs.CV+cs.LG，24 pages/12 figures，HTML 12 图/6 表，paper CC BY 4.0，6 作者 TU Berlin/University of Zagreb/Heinrich-Heine-University Düsseldorf）；leaderboard 页面 HTTP 200 但施工中/未开放提交/验证链接 coming soon；GitHub `NGrabow/Knowing_Unknown_Things` commit `952a4d1c...`（MIT 1,073B+第三方条款、2 commits、tree 235 entries/180 blobs/739,025B raw、snapshot 180 文件全部保留）；AST/YAML/shell/13 项合成跟踪检查通过；未实测。
- 数据集结构/统计/标注/指标/早识别公式、Tables 1–6 数值、局限与保守 watchlist 边界；未实测。

### 没证明

- 验证/测试数据下载与读取、外部权重 DeepLabV3+/SynBoost/Mask4Former3D STU/UNO 加载、图像/LiDAR 基线/跟踪/评测管线、Tables 1–6/图1–12 复现、leaderboard 提交、标注/匿名化流程复现、SPADE/第三方代码完整运行、任何 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移或闭环安全评测；**未实测**。
