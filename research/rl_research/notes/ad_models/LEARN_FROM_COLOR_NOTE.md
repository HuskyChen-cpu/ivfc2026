# Learn from Color, Deploy without it：跨传感器开放词表 LiDAR 语义分割（CC BY 4.0；inference repo 代码级/CPU geometry 检查；无根 LICENSE + DINOv3 条款；LiDAR 感知 watchlist）

更新：2026-12-16  
来源：arXiv **2612.14063v1**（2026-12-08；8 页/4 图/4 表；cs.CV 主类/cs.RO；paper **CC BY 4.0**；无 venue/acceptance 声明；作者 Shenbagaraj Kannapiran、Junmin Liu、Ian Miller、Vibhor Sood、Eric Eaton、Camillo Jose Taylor（GRASP Laboratory, University of Pennsylvania；Burro））；公开 **inference-only** repo **`k-shenbagaraj/learn-from-color`** commit **`0cf622a09f512826ca55410c6ab8aa8cd0cb2cd3`**（2026-12-10）；**无根 LICENSE（GitHub API license null），`assets/DINOv3-LICENSE.md` 为 Meta DINOv3 License**；项目页 `https://k-shenbagaraj.github.io/learn-from-color/`，HF 权重 `shenbax/learn-from-color` revision v1.0 与数据集链接**未下载**；README 明说 **training code 计划在论文录用后发布**（当前 repo 仅推理）；CPU 静态几何检查通过，无 GPU/torch/CUDA/ROS/HF/CARLA 运行（**未实测**推理）。  
结论先行：本文是**跨传感器 LiDAR-only 开放词表语义/文本条件分割感知模型**（非规划器/控制器/CARLA 环境）。训练时只在**颜色 LiDAR**（Ouster OS0-128，车载与 Clearpath Jackal）上离线用视觉基础模型生成监督：SAM3 产生语义 proposal 与独立 query masks，SigLIP2 产生语言对齐 region descriptors；部署时学生网络只接收 **LiDAR 测量（range/reflectivity/validity）+ 标定**。为跨传感器采样布局迁移，提出 **residual angular canonicalizer**：几何硬投影按标定 elevation 把 native returns 分箱到 canonical row centers（closest return 胜出、source index tie-break、空格置 0）；两条残差分支用 K 个最近 native beam elevations 经高斯先验+学习标量修正/trapezoidal 角宽权重聚合 measurement 与 pointwise features；残差表示 = anchor + gated residual + linear projection（g=0/A=0 初始化为硬投影）。方位角对齐到共享 1024 列（canonical 垂直 FOV +25° 至 −25°，128 行）；学生用冻结 DINOv3 + LoRA（attention Q/V）+ 带循环方位 padding 的 spherical adapters + detail decoder（融合 transformer 特征与来自 canonical 输入的 feature pyramid）；输出固定类语义头 + 语言头（scaled cosine+bias sigmoid 查询，独立 mask 可重叠）；beam-subset training 用真实源 beam 变密度/覆盖。论文结果（未实测）：**SemanticKITTI Table I** pseudo-label training **43.04 mIoU**，KITTI fine-tune 后 **66.54 mIoU**（+23.50 pp；parking/other-ground/motorcyclist 从 0 升至 48.08/49.41/59.98，仍低于有监督 RangeFormer 73.3）；**室内 Table II** 留出 Ouster OS0-128 与 SAM3 颜色伪标签 teacher agreement **69.44 mIoU** vs SAM3 直接作用于 reflectivity 图像 **32.76**（Ours Chair55.80/Floor87.34/Table30.86/Wall93.40/Person79.77）；**跨传感器 Table III** 同一冻结模型 5 类 point IoU（Resize / Hard angular projection / Ours learned）：PandaSet Pandar64 62.50/60.52/**71.30**、GOOSE VLS-128 42.64/43.74/**55.13**、KITTI HDL-64E 46.41/44.95/**66.27**、RELLIS OS1-64 39.95/45.03/**48.37**、SemanticPOSS Pandora-40 51.63/50.91/**59.09**、RELLIS VLP-32C 36.33/25.42/**42.03**、nuScenes HDL-32E 47.56/38.34/**58.80**；学习残差较 resize 提升 5.70–19.86、较 hard projection 提升 3.34–21.32；**beam reduction Table IV**（RTX5090，mIoU/ms）：128 beams Base67.38/29.53、Large71.44/36.95、Huge+ **73.76**/44.84、SAM3 62.57/119.09；32 beams Huge+ **44.71** vs SAM3 **1.49**；16 beams Huge+ **41.24** vs SAM3 **0.50**；Huge+ 44.57–45.07ms vs SAM3 108.27–134.99ms。代码/CPU 检查：snapshot 16 个文本/代码文件（README、requirements、Dockerfile、build/run 脚本、8 个 Python 模块、DINOv3 LICENSE 文本；binary demo images/project logo/link SVG 与 `examples/ouster-scan.osf` 未取）；**8 Python 文件 AST 通过**；纯 numpy `geometry.py` 导入测试通过：`fixed_azimuths()` 1024 列；`nearest_returns` 选最近 range/source id tie-break；`align_native_columns` 方位角分箱、保留 H 行、过滤无效/零/负 return、重复 return 取最近、形状/非唯一 elevation/非 finite 方位角抛 ValueError；`ouster_native_frame` 接受 yaw-only lidar_to_sensor 旋转并拒绝 tilted 旋转；输出 H×1024×3（range/reflectivity/validity）。`predictor.py` 要求 `torch.cuda.is_available()` 与 `is_bf16_supported()`（否则 RuntimeError），从 HF `shenbax/learn-from-color` revision v1.0 加载 TorchScript `learn-from-color.pt`；requirements pin torch2.10.0/transformers4.57.6/ouster-sdk1.0.1；Docker base `ros:jazzy-ros-base` + CUDA12.8 wheel + `--gpus all`；新 prompt 会下载 SigLIP2 text encoder；无训练代码、无根 LICENSE、DINOv3 License 仅覆盖 DINO Materials；HF 权重与数据集条款未验证且未下载。边界：感知-only、inference-only；非 planner/CARLA0.9.16 闭环/S7 fixed-rig6V 1600×900+5radar/LiDAR/S5 work-zone/LEAD；canonical 128×1024 grid/Ouster/ROS2 焦点；无 6×2 waypoint。**S7/S5 LiDAR 感知 watchlist**（代码级几何检查通过；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Learn from Color, Deploy without it: Open-Vocabulary LiDAR Segmentation across Sensors** |
| arXiv/状态 | **2612.14063v1**（2026-12-08；8页/4图/4表；cs.CV 主类/cs.RO；paper **CC BY 4.0**；无 venue/acceptance；README 称 training code 待录用后发布） |
| 作者/单位 | Shenbagaraj Kannapiran、Junmin Liu（GRASP Laboratory, University of Pennsylvania）、Ian Miller、Vibhor Sood（Burro）、Eric Eaton、Camillo Jose Taylor（UPenn） |
| 代码/权重 | **inference-only repo** `k-shenbagaraj/learn-from-color` commit `0cf622a09f512826ca55410c6ab8aa8cd0cb2cd3`；**无根 LICENSE**（GitHub API null）；`assets/DINOv3-LICENSE.md`（Meta DINOv3 License）；HF 权重 `shenbax/learn-from-color` revision v1.0 与项目页数据集链接**未下载**；训练代码未发布；snapshot 16 文本/代码文件（binary demo/sample scan 排除） |
| 依赖 | Linux+Docker+NVIDIA Container Toolkit+CUDA12.8+BF16 GPU；numpy1.26–<3、torch==2.10.0、transformers==4.57.6、huggingface-hub0.34–<1、safetensors≥0.5、ouster-sdk==1.0.1、mcap1.2–<2、PyYAML≥6、Pillow≥10；ROS2 Jazzy（Docker `ros:jazzy-ros-base`）；无本地运行 |

---

## 2. 方法/结果（论文，未实测）

- **方法/训练监督/残差 canonicalizer/学生/推理合同**：见上；监督来自 color-LiDAR 的 SAM3 semantic/query masks 与 SigLIP2 语言 region descriptors；学生只用 LiDAR+标定；DINOv3+LoRA+spherical adapters+detail decoder；beam-subset training。
- **结果表**：

| 结果（论文，未实测） | 数值 | 说明 |
|---|---|---|
| SemanticKITTI Table I | pseudo-label training **43.04 mIoU**；KITTI fine-tuned **66.54 mIoU**（+23.50 pp） | parking/other-ground/motorcyclist 0→48.08/49.41/59.98；仍低于有监督 RangeFormer73.3；RangeSAM60.9/KPRNet63.1/Lite-HDSeg63.8/MaskRange66.1/CENet64.7/RangeViT64.0 |
| 室内 Table II（leave-out Ouster OS0-128 teacher agreement） | Ours **69.44 mIoU** vs SAM3 reflectivity **32.76** | Ours Chair55.80/Floor87.34/Table30.86/Wall93.40/Person79.77；SAM3 17.00/34.88/16.41/38.88/56.64 |
| 跨传感器冻结模型 Table III（Resize/Hard/Ours） | PandaSet Pandar64 62.50/60.52/**71.30**；GOOSE VLS-128 42.64/43.74/**55.13**；KITTI HDL-64E 46.41/44.95/**66.27**；RELLIS OS1-64 39.95/45.03/**48.37**；POSS Pandora-40 51.63/50.91/**59.09**；RELLIS VLP-32C 36.33/25.42/**42.03**；nuScenes HDL-32E 47.56/38.34/**58.80** | 5 类 point IoU（vehicle/ground/building*/person/vegetation；nuScenes building 用 broader manmade；RELLIS 3 类支持，ground 5.03/5.52 低）；学习残差较 resize +5.70–19.86、较 hard +3.34–21.32；评测扫描数 SemanticKITTI4,071、nuScenes914/23 scenes、PandaSet2,400/30 seq、GOOSE961、POSS500、RELLIS OS1 2,413/VLP 2,404 |
| Beam reduction/runtime Table IV（RTX5090 batch1，mIoU/ms） | 128 beams Base67.38/29.53、Large71.44/36.95、Huge+ **73.76**/44.84、SAM3 62.57/119.09；32 beams Huge+ **44.71** vs SAM3 **1.49**；16 beams Huge+ **41.24** vs SAM3 **0.50** | 256 beams Huge+73.19/45.07；64 Huge+53.97 vs SAM3 35.71；Huge+ 44.57–45.07ms vs SAM3 108.27–134.99ms；Base~30ms/Large~37ms；latency 不随 beam 数大变（固定 canonical grid/token 数）；只计 transfers/input prep/inference/labeling，不含 file decoding/beam selection/prompt encoding |

- **局限/边界**：inference-only（无训练代码）；无根 LICENSE，仅 DINOv3 License 文本（针对 DINO Materials）；HF 权重/数据集条款未验证且未下载；CUDA12.8+BF16 GPU+Docker/ROS2 Jazzy 依赖；感知-only 非 planner/CARLA 闭环；canonical +25°至−25°/128×1024 grid 与 Ouster/ROS2 焦点；无 S5 work-zone/LEAD；无 6×2 waypoint。

---

## 3. 代码级审计/许可/边界

1. **可用性/CPU 检查**：repo commit `0cf622a...`（2026-12-10，inference-only）；snapshot 16 文本/代码文件（README、requirements、Dockerfile、build/run、8 Python 模块、DINOv3 LICENSE 文本；binary demo images/project logo/link SVG 与 example scan 排除）；8 Python AST 通过；纯 numpy `geometry.py` CPU 测试通过（fixed_azimuths/nearest_returns/align_native_columns/ouster_native_frame yaw-only+tilted reject）；`test_learn_from_color_contract.py` 通过并写 `cpu_check_output.txt`；无 torch/CUDA/ROS/HF 权重/CARLA 运行。
2. **许可**：paper CC BY 4.0；**repo 无根 LICENSE**；`assets/DINOv3-LICENSE.md` 为 Meta DINOv3 License（DINO Materials 使用/再分发/出版物致谢/贸易管制等条款；代码本体无许可）；HF weights `shenbax/learn-from-color` 与数据集条款未下载/未核验。
3. **边界**：感知-only LiDAR 开放词表语义/文本条件分割；非规划器/动作/CARLA 环境；无 S7 fixed-rig6V/S5 work-zone；无本地 GPU 推理/延迟测量；训练代码未发布。

---

## 4. 对 S7/S5 的判断

**S7/S5：LiDAR 感知 watchlist（代码级几何检查通过），不是部署候选/教师。**
- 可借鉴：① **residual angular canonicalizer**：用标定 elevation 做硬投影 + 最近 beam 局部聚合（高斯先验+学习标量修正/角宽权重）实现跨 beam 数/布局的共享 LiDAR 表示；② 颜色 LiDAR 仅用于离线 SAM3/SigLIP2 教师蒸馏，部署只用 LiDAR 测量+标定；③ beam-subset training 提升稀疏 beam 鲁棒性（32/16 beams 下 Huge+ 44.71/41.24 vs SAM3 1.49/0.50）；④ 跨传感器冻结评测与固定 canonical grid 使延迟对 beam 数不敏感。
- 不可直接用于 S7/S5：无训练代码/无根 LICENSE/HF 权重与数据集未下载；感知-only、非规划器/控制/CARLA0.9.16闭环；+25°至−25° 128×1024 canonical/Ouster OS0-128 与 S7 6V 1600×900+1 LiDAR+5 radar 契约不同；无 6×2 waypoint；无 S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_learn_from_color_contract.py` 已运行通过（读 snapshot/论文/代码事实 + 8 Python AST + numpy geometry.py 合约测试，CPU only，无 GPU/CARLA/torch/CUDA/ROS/HF 权重/数据）：

```text
OK: Learn from Color, Deploy without it code-level/metadata/license contract check (CPU only).
  arXiv 2612.14063v1 (2026-12-08, 8 pages/4 figures/4 tables, cs.CV/cs.RO; CC BY 4.0; no venue; GRASP Lab UPenn/Burro)
  repo k-shenbagaraj/learn-from-color commit 0cf622a09f512826ca55410c6ab8aa8cd0cb2cd3 (2026-12-10); inference-only; NO root LICENSE (DINOv3 License in assets); HF weights shenbax/learn-from-color v1.0 + dataset not downloaded
  CPU checks: 8 Python AST-pass; numpy geometry.py contract tests pass (1024-col azimuth, nearest-return tie/range, canonical elevation binning/invalid filtering/duplicate nearest, shape/elevation/azimuth ValueErrors, ouster_native_frame yaw-only + tilted rejection); requirements/Dockerfile CUDA12.8-ROS Jazzy-BF16/CUDA checks read
  paper results: SemanticKITTI pseudo-label 43.04→KITTI fine-tune 66.54 mIoU; frozen 5-class PandaSet71.30/GOOSE55.13/SemKITTI66.27/nuScenes58.80/POSS59.09/RELLIS48.37 OS1-64,42.03 VLP-32C; indoor teacher agreement69.44 vs SAM3 32.76; Huge+ 73.76@128 beams,44.71@32,41.24@16 vs SAM3 1.49/0.50; RTX5090 Huge+44.8ms vs SAM3 108–135ms
  caveats: inference-only no training code/no root license/DINOv3 terms/HF weights+dataset not downloaded/CUDA12.8 BF16 GPU Docker+ROS2; perception-only LiDAR segmentation not planner/CARLA/S7 fixed-rig6V/S5 work-zone; LiDAR perception watchlist; 未实测
```

事实文件：`repos/ad_models/learn_from_color/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt,code/}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.14063v1、8页/4图/4表、CC BY 4.0、作者/单位/无venue；
- repo commit 0cf622a、inference-only、无根 LICENSE、DINOv3 License 文本、HF 权重/数据集链接、training code 未发布；
- 8 Python AST、numpy geometry.py 合约（canonicalization 1024 列/最近 return/无效过滤/形状与角度校验/yaw-only 变换）、requirements/Dockerfile/predictor CUDA+BF16 要求；
- 方法、Table I–IV 数值、局限与无 CARLA/S7/S5 语义。

### 没证明

- 模型权重/推理/延迟复现、训练代码/训练复现、跨传感器评测复现、GPU/Docker/ROS2 运行、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.14063>
- <https://github.com/k-shenbagaraj/learn-from-color>
- <https://k-shenbagaraj.github.io/learn-from-color/>
- `repos/ad_models/learn_from_color/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/,cpu_check_output.txt}`
- `experiments/ad_models/test_learn_from_color_contract.py`
