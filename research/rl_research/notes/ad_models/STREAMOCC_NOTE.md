# StreamOcc（UCAS 人工智能学院/中科院自动化所/Waytous；AAAI-27；直接 4D 高斯场建模的流式占用预测与轨迹规划：每 primitive 7 参数（空间/时间中心、时长、平面速度、尺度、偏航、不透明度），5 帧×2s 多视角+自车状态→1000 queries→6 层 4D Gaussian 优化（1/4/16/24/32/48 Gaussians/query）→任意时刻并行占用采样 + 6 点 3s 轨迹预测；Occ3D-nuScenes 700/150 场景；mIoU 15.28/13.76/12.10 平均 13.71、IoU 平均 22.55、8.0 FPS RTX4090；规划 L2 平均 0.20m/碰撞 0.14%（带 ego state†）优于 SparseWorld† 0.27/0.29、GaussianAD 0.64/0.42；特征时刻 0.5/1.5/2.5s 也平稳 14.66/13.10/11.92 mIoU；paper arXiv nonexclusive-distrib 1.0；GitHub jupwalker/StreamOcc commit 067df1c...，snapshot 237 文件/1,730,587B、192 Python/40,385 行 AST/7 JSON/4 shell 通过，但仓库无 LICENSE 文件/GitHub API license None（setup.py 声明 Apache-2.0），CUDA/C++ 未编译、无测试/数据/权重；S7/S5 4D 高斯占用/轨迹世界模型 watchlist）

更新：2026-12-18  
来源：arXiv **2612.05243v3**（v1 2026-12-03、v3 2026-12-11；**Accepted to the 41st AAAI Conference on Artificial Intelligence (AAAI-27)**；cs.CV 主类+cs.AI；无 journal ref；HTML **6 表/4 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；6 作者 Ye Wu、Ruiqi Song、Nanxin Zeng、Junjie Cheng、Ximiao Li、Yunfeng Ai（School of Artificial Intelligence, University of Chinese Academy of Sciences；Institute of Automation, Chinese Academy of Sciences；Waytous Inc.；联系邮箱 aiyunfeng@ucas.ac.cn）；项目页 **`https://jupwalker.github.io/StreamOcc/`**（2026-12-18 HTTP 200）；代码 GitHub **`jupwalker/StreamOcc`** main commit **`067df1c69e13408ee588841adb7936393b42cc92`**（2026-12-11T06:15:59Z "Add project page badge to README"; created 2026-12-03T08:08:45Z；pushed 2026-12-15T07:28:56Z；API size 100,082KB；6 stars/0 forks；**license None，仓库无 LICENSE 文件**；setup.py 元数据声明 `license='Apache License 2.0'` 与 Apache classifier；mmdet3d 派生文件保留 OpenMMLab 版权头，lovasz/rotate_iou 等有 MIT 声明；8 commits；0 releases；tree **298 entries/237 blobs/1,730,587B raw**）。Curated snapshot 6 根文件+`code/` **237 文件/1,730,587B**（192 Python/40,385 行；11 `.cu`；8 `.h`；7 `.cpp`；7 JSON；4 MD；4 SH；2 TXT；1 `.cfg`；`.gitignore`）；全部 237 blob 保留；无权重/数据/checkpoint/PDF/图片。

结论先行：基于视觉的 4D 占用预测为自动驾驶规划提供未来场景；现有方法多通过离散未来帧的潜变量转移或运动传播，对累积误差/固定输出时间戳敏感，且 GaussianAD/GWM 仍只用逐帧 3D 高斯状态。**StreamOcc** 直接用**连续 4D 高斯场**表示整个预测区间：每个 primitive 7 个可学习参数（空间中心 `μ_i`、时间中心 `μ_t,i`、持续时间 `s_i`、平面速度 `v_i=(vx,vy,0)`、尺度 `S_i`、绕竖直轴偏航 `R_i`、不透明度 `o_i`），使用运动自车坐标系（不做静态/动态显式区分）；`t0` 时刻中心 `μ_i(t0)=μ_i+v_i(t0−μ_t,i)`，协方差 `Σ=R S S^T R^T`，空间响应 `G=exp(−1/2||x0−μ_i(t0)||²_{Σ^{-1}})`，时间响应 `σ=exp(−1/2((t0−μ_t,i)/s_i)²)`，权重 `w_i=o_i G σ`，alpha 累加；中心裁剪到 `b_min/b_max`。场景生成：5 帧跨 2s 多视角图像（当前+前 4 帧，0.5s 间隔，2Hz）+ ResNet-50 特征 + 当前自车状态；1000 个可学习 Gaussian queries 经 **6 层 4D Gaussian Optimization** 逐步细化（每 query 在层间产生 `1,4,16,24,32,48` 个高斯，locality-aware Gaussian-to-voxel 聚合）；attention 分数 `<q_i,q_j>−λ d_4D(p_i,p_j)`（4D 距离含时间邻近性），残差更新 `θ_k^l=θbar^{l-1}+f_k(q_i^l)`；ego-state 和 planning embedding 解码 6 个未来轨迹点（2Hz/3s）。损失 `L_total=λ_CE L_CE + L_Lovász + λ_traj L_ego-traj`，`L_ego-traj=(1/T)Σ_t||p_hat_t−p_t||²_2`；训练/推理不使用可见性 mask。评测 Occ3D-nuScenes（700 训练/150 验证场景，2Hz；输入 5 帧/2s；体素 200×200×16@0.4m；18 类含 empty；指标 mIoU/IoU@1/2/3s 及平均；轨迹 L2 m/碰撞率@1/2/3s 及平均）；训练 48 epochs、8×NVIDIA L20、batch16、AdamW lr 2e-4 warm-up+cosine；推理 8.0 FPS（单 RTX 4090）。结果（论文 HTML v3，**未实测**）：Table 1 mIoU 1/2/3s/平均、IoU 1/2/3s/平均、FPS：**StreamOcc 15.28/13.76/12.10/13.71；23.76/22.67/21.23/22.55；8.0** vs SparseWorld 14.93/13.15/11.51/13.20 & 22.96/22.10/21.05/22.03 & 8.0、Discrete 3D Gaussian 14.43/13.02/11.70/13.05 & 22.98/22.08/21.12/22.06、OccWorld-D 11.55/8.10/6.22/8.62、OccLLaMA-F 10.34/8.66/6.98/8.66、DFIT-OccWorld 13.38/10.16/7.96/10.50、PreWorld 12.27/9.24/7.15/9.55、GaussianAD 6.29/5.36/4.58/5.41、OccWorld-T 4.68/3.36/2.63/3.56；mIoU 全部 horizon/平均最佳，3s IoU 最佳，平均 IoU 第二。Table 2 规划 L2/collision（† 训练+推理使用 ego state）：**StreamOcc† 0.16/0.20/0.25/0.20 & 0.07/0.15/0.19/0.14**（平均最低）vs SparseWorld† 0.19/0.25/0.36/0.27 & 0.11/0.29/0.46/0.29、GaussianAD 0.40/0.64/0.88/0.64 & 0.09/0.38/0.81/0.42、PreWorld† 0.22/0.30/0.40/0.31 & 0.21/0.66/0.71/0.53、OccLLaMA-F† 0.38/1.07/2.15/1.20、OccWorld-D 0.52/1.27/2.41/1.40、UniAD 0.48/0.96/1.65/1.03 / 0.05/0.17/0.71/0.31；StreamOcc 无 † 0.44/0.85/1.36/0.88 & 0.40/0.73/1.26/0.80。Tables 3/4/5 消融：queries/G-Q 500/48 12.71/21.56/.20/.20、500/96 12.43/21.62/.20/.12、1000/48 13.71/22.55/.20/.14、2000/48 13.82/22.74/.20/.17；rotation/velocity 3D/Planar 13.72/22.52/.20/.18、Planar/3D 13.72/22.54/.20/.18、Planar/Planar 13.71/22.55/.20/.14；组件去 traj sup 13.46/22.31、去 ego state 11.41/20.90/.88/.80、3D distance 13.44/22.28/.20/.27、Full 13.71/22.55/.20/.14。Table 6 中间时刻：Ours 0.5s 14.66/23.30、1.5s 13.10/22.38、2.5s 11.92/21.23 vs D3G 10.40/20.17、10.29/19.31、8.74/17.79（仅 0/1/2/3s 有监督）。工具链：mmdet3d fork（`streamoccdetectors/{streamocc_4d_traj.py: StreamOcc4DTraj(OPUS), opus_head.py: OPUSHead, opus_transformer.py: OPUSTransformer, opus_sampling.py: sampling_4d}`、localagg CUDA/C++ 扩展）、`configs/streamocc/nuscenes-temporal/streamocc_base_traj.py`（num_frames 5、num_fu_frames 6、frame_interval .5、num_query 1000、num_layers 6、H/W 200 D16、0.4m 体素、empty_idx 17、CELoss weight10+Lovasz weight1）、tools/（train/test/get_flops/data converters/visualization）、docs（install/prepare_datasets/getting_started）、requirements.txt（torch 2.0.1+cu118、mmcv-full 1.7.0、mmdet 2.28.0、mmengine 0.7.3、mmsegmentation 0.30.0、nuscenes-devkit 1.2.0、pyquaternion 0.9.9、torch-scatter 2.1.2、triton 2.0.0）；外部数据/权重未包含（nuScenes v1.0、Occ3D-nuScenes gts、OccWorld temporal pkl、AD-MLP stp3_val metadata、`ckpts/checkpoint.pth`、cascade_mask_rcnn R50 权重）。本地 CPU-only：192 Python AST（40,385 行）通过（仅 SyntaxWarning）、7 JSON parse、4 shell `bash -n` 通过；11 `.cu`/8 `.h`/7 `.cpp` 未编译；无单元测试套件；本地缺 torch/mmcv-full/mmdet/mmseg/mmengine/nuscenes-devkit/pyquaternion/torch-scatter/CUDA，且数据/权重未下载，训练/推理/评测**未运行**。局限：固定 primitive 预算不能适配场景复杂度；Gaussian-to-voxel 采样在大尺度/高分辨率下更贵；离散标注帧限制评测；未来自适应分配/高效采样/更密时间评测；仅 Occ3D-nuScenes 非反应开环 AD-MLP 规划指标，无真实车/闭环；无 LICENSE 文件（GitHub API license None，setup.py 声明 Apache-2.0）与外部数据/权重条款限制；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；无安全认证。**S7/S5 4D 高斯占用/轨迹世界模型 watchlist**，不是策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **StreamOcc: 4D Gaussian Splatting for Stream Occupancy Forecasting** |
| arXiv/状态 | **2612.05243v3**（v1 2026-12-03/v3 2026-12-11；Accepted AAAI-27；cs.CV+cs.AI；HTML 6 表/4 图；PDF 未下载；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Ye Wu、Ruiqi Song、Nanxin Zeng、Junjie Cheng、Ximiao Li、Yunfeng Ai；UCAS 人工智能学院；中科院自动化所；Waytous Inc. |
| 项目/代码/许可 | 项目页 `https://jupwalker.github.io/StreamOcc/` HTTP 200；GitHub `jupwalker/StreamOcc` main commit `067df1c69e13408ee588841adb7936393b42cc92`（2026-12-11；created 2026-12-03；API 100,082KB；6 stars/0 forks；**license None/无 LICENSE 文件**；setup.py 声明 Apache-2.0；8 commits；0 releases；tree 298 entries/237 blobs/1,730,587B raw）；snapshot 6 根文件+`code/` 237 文件/1,730,587B（192 Python/40,385 行；11 CU；8 H；7 CPP；7 JSON；4 MD；4 SH；2 TXT；.cfg；.gitignore）；全部 237 blob 保留；无权重/数据/PDF/图片 |
| 方法/评测 | 连续 4D 高斯场（7 参数/primitive；平面速度/偏航；空间/时间高斯响应）；5 帧/2s 多视角+ego state→1000 queries→6 层优化 1..48 Gaussians/query→并行任意时刻占用采样+6 点 3s 轨迹；Occ3D-nuScenes 700/150；mIoU/IoU@1/2/3s、L2/碰撞率@1/2/3s；8 L20 48 epochs；8 FPS RTX4090 |

---

## 2. 方法/结果（论文 HTML v3，未实测）

- **方法/训练/评测**：见上（4D Gaussian primitives、场景生成、损失、实现细节、数据/外部权重依赖）。
- **结果表**：Tables 1–6 数值见上；核心：mIoU 平均 13.71 最佳（1/2/3s 均最佳）、IoU 平均 22.55 第二/3s 最佳、8 FPS；规划 StreamOcc† L2 平均 0.20m/碰撞 0.14% 最低；中间时间戳预测显著优于 D3G；消融支持 ego-state/轨迹监督/4D 距离/平面参数化。
- **局限**：见上（固定 primitive 预算、采样成本、离散标注帧、仅 Occ3D-nuScenes、无 LICENSE 文件、外部数据/权重未含、单机训练/推理成本未实测）。

---

## 3. 代码/许可/审计/边界

1. **仓库内容**：`mmdet3d/`（fork；含 streamoccdetectors/localagg CUDA/C++ 源码与核心 OPUSHead/OPUSTransformer/StreamOcc4DTraj/sampling_4d）、`configs/streamocc/nuscenes-temporal/streamocc_base_traj.py`、`tools/`（train/test/get_flops/data converters/visualization）、`docs/{install,prepare_datasets,getting_started}.md`、README.md、requirements.txt、setup.py/setup.cfg、.gitignore；无 tests/ 套件、无 LICENSE 文件、无 ckpt/data。
2. **CPU-only 审计（2026-12-18）**：snapshot 6 根文件+`code/` 237 文件/1,730,587B；192 Python AST（40,385 行）通过（仅 SyntaxWarning）、7 JSON parse、4 shell `bash -n` 通过；11 `.cu`/8 `.h`/7 `.cpp` 未编译（无 CUDA/nvcc）；静态 README/docs/requirements/config/source 通过；无单元测试；本地缺 torch/mmcv-full/mmdet/mmseg/mmengine/nuscenes-devkit/pyquaternion/torch-scatter/CUDA 且数据/权重未下载，训练/推理/评测未运行；无 GPU/CUDA/CARLA；无 `__pycache__`/`.pyc`；`test_streamocc_contract.py` 通过且 `cpu_check_output.txt` 与 stdout 完全一致。
3. **许可**：paper arXiv nonexclusive-distrib 1.0；仓库无 LICENSE 文件、GitHub API license None；setup.py 元数据声明 Apache License 2.0；mmdet3d 文件保留 OpenMMLab 版权头；第三方 MIT 声明；外部 nuScenes/Occ3D/OccWorld/AD-MLP 数据与 checkpoints 各自条款；复用前需澄清仓库许可。
4. **边界**：仅占用预测/轨迹预测 world model 与评测工具，无策略/教师权重/闭环控制；非 S7 fixed-rig 6V+5 radar/LiDAR；非 CARLA0.9.16/B2D0.0.4/S5 work-zone/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：4D 高斯占用/轨迹世界模型 watchlist，不是部署候选/教师。**
- 可借鉴：用连续 4D 高斯 primitive 表示整个预测区间，支持任意/并行时间戳占用采样（不依赖自回归 rollout）；平面速度/偏航参数化与 4D 时间距离 attention；ego-state+轨迹监督联合 shaping 场景表示；Occ3D-nuScenes mIoU/IoU/规划 L2/碰撞指标与中间时间戳评测/消融设计；mmdet3d 代码组织/配置。
- 不可直接用于 S7/S5：无 LICENSE 文件（API None）仅 setup.py 声明 Apache-2.0；无权重/checkpoint/训练数据（nuScenes/Occ3D/OccWorld/AD-MLP）且本地缺重依赖/CUDA；仅 Occ3D-nuScenes 非反应开环规划指标，无闭环/真实车；8 L20 训练 48 epochs、8 FPS RTX4090 未测；非 fixed-rig 6V+5 radar/LiDAR/CARLA0.9.16/B2D0.0.4/S5/LEAD；**不改 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_streamocc_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- 快照 6 根文件+`code/` 237 文件/1,730,587B（192 Python/40,385 行；11 CU；8 H；7 CPP；7 JSON；4 MD；4 SH；2 TXT；.cfg；.gitignore）；全部 237 blob 保留；无二进制/权重/数据/PDF/图片；无 `__pycache__`/`.pyc`。
- 192 Python AST、7 JSON parse、4 shell `bash -n` 通过；`cpu_check_output.txt` 与测试 stdout 完全一致。
- 事实文件：`repos/ad_models/streamocc/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.05243v3（v1 2026-12-03/v3 2026-12-11，AAAI-27，HTML 6 表/4 图，paper arXiv nonexclusive-distrib 1.0，6 作者 UCAS/中科院自动化所/Waytous）；项目页 HTTP 200；GitHub `jupwalker/StreamOcc` main commit `067df1c...`（2026-12-11；API 100,082KB；6 stars/0 forks；license None/无 LICENSE 文件；setup.py Apache-2.0 声明；tree 298 entries/237 blobs/1,730,587B raw；snapshot 237 文件全部保留）；192 Python AST/7 JSON/4 shell 通过；未实测。
- 4D 高斯场方法/训练/评测、Tables 1–6 数值、局限与保守 watchlist 边界；未实测。

### 没证明

- StreamOcc 代码运行/训练/推理/评测、checkpoints/nuScenes/Occ3D/OccWorld/AD-MLP 数据、CUDA/C++ 扩展编译、Tables 1–6/图1–4 复现、8 L20/48 epochs/8 FPS 实测、真实车/闭环、任何 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移或安全认证；**未实测**。
