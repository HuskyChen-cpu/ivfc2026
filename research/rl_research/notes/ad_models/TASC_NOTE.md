# TASC：轨迹感知时空一致的 plan-conditioned 驾驶世界模型（哈工大，UniFuture/TATC/SSME，nuScenes+Waymo；arXiv nonexclusive；Apache-2.0 代码；world-model watchlist）

更新：2026-12-16  
来源：arXiv **2612.08782v1**（2026-12-05；cs.CV；PDF **10 页/5 图/9 表**；paper **arXiv nonexclusive-distrib 1.0**；abs 无 venue；comments: 10 pages, 5 figures, 9 tables）；作者 Tao An*、Shuaiyan Liu*、Wensheng Jin、Tao Xie、Lijun Zhao、Ruifeng Li†（Harbin Institute of Technology, China；*共同一作，†通讯）；GitHub **`Dovisya/TASC`** commit **`a2ac56e2531926f697de4811ac829a4e36ebf039`**（2026-12-05；前一条 `a302949` 发布 25-frame nuScenes 网络/训练代码；default main；**root LICENSE Apache-2.0**；tree 87 blobs/6.07MB；snapshot `code/` 83 text/code 文件/0.54MB 排除 4 PNG 图片）；**无 checkpoint/权重/数据集**；README 明确 trained TASC checkpoints planned for later release；训练依赖外部 `ckpts/vista.safetensors`、`svd_xt.safetensors`、`open_clip_pytorch_model.bin`、`depth_anything_v2_vitl.pth` 与 nuScenes/UniFuture 环境（均未下载/核验）；宿主无 torch/GPU，未跑模型/训练/采样/评估/CARLA（**未实测**）。  
结论先行：TASC 是**plan-conditioned（给定单张前视观测帧 + 稀疏未来 ego 轨迹，联合生成未来 RGB 视频与深度）的潜空间视频扩散驾驶世界模型**（非 planner/CARLA 环境）。基于 **UniFuture** 潜视频扩散（Vista/SVD-XT latent backbone、OpenCLIP 条件、Depth Anything V2 深度监督）；两项核心：**Time-Aligned Trajectory Conditioning（TATC，`trajectory_time_condition.py`）** 把稀疏未来 waypoints 编码为稠密 per-frame motion tokens 注入 temporal attention 增强逐帧轨迹控制；**Salient Scene Memory Evolution（SSME，`object_memory_time.py`）** 从 conditioning-frame 提取紧凑 memory slots 并在同一轨迹信号下循环演化，保留显著语义/空间布局；future-slot Smooth L1 监督（`memory_aux_loss_weight=0.1`）；总损失 `L_diff+L_depth+L_mem`，Depth Anything V2 监督深度。主设置：nuScenes 前视相机 **25-frame** clips（1 观测帧 + 24 预测帧，**320×576**）；8 GPUs 默认 torchrun；环境 Python 3.9/PyTorch 2.0.1/CUDA 11.8 + UniFuture 准备；另做 12/25/50 frame、static/straight/turning、零样本 Waymo、反事实 lateral plans。结果（论文/README，未实测）：**Table1 25-frame nuScenes 320×576 FID / FVD / AbsRel / δ1 / δ2 / δ3**：TASC **11.2 / 78.8 / 8.689 / 92.1 / 97.7 / 98.9** vs UniFuture 11.8 / 99.9 / 8.936 / 91.4 / 97.6 / 98.9；Vista FID15.5/FVD101.5；Drive-WM15.2/122.7；GenAD15.4/184.0；Panacea17.0/139.0；较 UniFuture FVD 99.9→78.8、FID 11.8→11.2。**Table2 不同运动/时长**：static（698 scenes）UniFuture/TASC FID 29.49/29.07、FVD 195.8/144.9、PSNR 25.51/27.31、SSIM .7701/.8133、LPIPS .148/.120；straight 11.2/10.9 FID、102.0/91.6 FVD；turning 28.9/28.5 FID、151.8/144.6 FVD；短 12-frame FID/FVD 11.8/119.9 vs 10.7/92.5；中 25-frame 11.8/99.9 vs 11.2/78.8；长 50-frame 15.7/385.9 vs 12.9/228.9。**Table4 模块消融 FID/FVD/AbsRel/δ1**：none 11.8/99.9/8.936/91.4；TATC only 11.5/86.5/8.686/92.2；SSME only 11.5/84.8/8.893/91.7；TATC+SSME 11.2/78.8/8.689/92.1；**Table5 机制消融** predict memory 11.6/99.7/8.63/92.2、static memory 11.9/101.0/8.93/91.1、global traj 11.7/94.1/8.88/91.6、ours 11.2/78.8/8.69/92.1。**Table6 零样本 nuScenes→Waymo**（160 前视 25-frame clips from 50 validation segments）：TASC FID25.3/FVD351.4/PSNR19.36/SSIM.589/LPIPS.331/AbsRel10.015/δ1 87.91 vs UniFuture 28.1/368.4/19.05/.584/.345/10.848/86.62。**Table7 固定 25-frame checkpoint 直接生成 200 shared frames**：12f 25.20/248.22 vs 26.96/290.50；25f 23.57/252.82 vs 24.39/286.49；50f 36.06/635.85 vs 36.92/655.05 FID/FVD。**Table8 plan adherence（5,369 nuScenes clips，视觉里程计）**：TASC recovered paths 4,218 vs 4,085、SA-ADE .29 vs .34、SA-FDE .43 vs .55、N-ADE .0251 vs .0304；**Table9 反事实 lateral plans**：SA-ADE .55 vs .69、SA-FDE .84 vs 1.11、bearing-response error 4.00° vs 6.25°。**代码级/CPU 检查**：75 Python/**13,499** 行（newline+1口径）AST 通过；3 YAML safe_load 通过；配置校验 num_frames=25、trajectory_dim=8、memory_dim=256、memory_aux_loss_weight=0.1、OpenAIWrapperVTrajTime、TrajectoryTimeConditioner、ObjectMemoryTimeContextEmbedder、DepthTargetEngine ckpt_path `ckpts/depth_anything_v2_vitl.pth`；`tools/run_train_V_objmem_time.sh` torchrun 8 GPUs 默认、`--finetune ckpts/vista.safetensors`、`configs/training_V_objmem_time.yaml`；README/requirements/LICENSE 检查；无 checkpoint/权重/PNG 数据在 snapshot；宿主无 torch/GPU/nuScenes/CARLA。局限：仅在 nuScenes/Waymo 前视 320×576 25-frame 生成/深度/plan-adherence 评估，无闭环驾驶/规划器/CARLA0.9.16/B2D/fixed-rig6V/S5；依赖外部 UniFuture/Vista/SVD-XT/OpenCLIP/DepthAnythingV2/nuScenes 与多 GPU；**trained TASC checkpoints 尚未发布**；代码 Apache-2.0 但外部资产/数据条款独立；论文 arXiv nonexclusive。**S7/S5 plan-conditioned world-model watchlist**（TATC/SSME/plan-adherence/反事实计划评测可借鉴；非 S7 fixed-rig 部署/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。  

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **TASC: Trajectory-Aware Spatiotemporally Coherent Scene Evolution in Plan-Conditioned Driving World Models** |
| arXiv/状态 | **2612.08782v1**（2026-12-05；cs.CV；10 页/5 图/9 表；paper **arXiv nonexclusive-distrib 1.0**；无 venue；comments 10 pages/5 figures/9 tables） |
| 作者/单位 | Tao An*、Shuaiyan Liu*、Wensheng Jin、Tao Xie、Lijun Zhao、Ruifeng Li†（Harbin Institute of Technology, China） |
| 仓库/许可 | `Dovisya/TASC` commit `a2ac56e...`（2026-12-05）；root **Apache-2.0**；tree 87 blobs/6.07MB；snapshot code/ 83 文件/0.54MB 排除 4 PNG；**无 checkpoint/权重/数据**；外部 UniFuture/Vista/SVD-XT/OpenCLIP/DepthAnythingV2/nuScenes 条款独立 |
| 权重/数据 | trained TASC checkpoints **planned for later release**（不在 repo）；初始化外部 `ckpts/vista.safetensors`、`svd_xt.safetensors`、`open_clip_pytorch_model.bin`、`depth_anything_v2_vitl.pth` + nuScenes；未下载/核验 |
| 环境 | Python 3.9、PyTorch 2.0.1、CUDA 11.8 + UniFuture 依赖；requirements deepspeed 0.13.1/pytorch-lightning 2.0.1/open-clip-torch 2.24.0/xformers 0.0.20/deepspeed 等；默认 8 GPUs；未本地运行 |

---

## 2. 方法/结果（论文/README，未实测）

- **方法/协议**：见上（UniFuture 潜视频扩散；TATC 稀疏 waypoint→per-frame motion tokens 注入 temporal attention；SSME conditioning-frame memory slots 沿轨迹循环演化；future-slot loss 0.1；耦合 RGB+depth；25-frame nuScenes 320×576；8 GPU）。
- **结果表**：

| 结果（论文/README，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table1 25-frame nuScenes 320×576 | **TASC 11.2/78.8/8.689/92.1/97.7/98.9**（FID/FVD/AbsRel/δ1/δ2/δ3）vs UniFuture 11.8/99.9/8.936/91.4/97.6/98.9；Vista15.5/101.5；Drive-WM15.2/122.7；GenAD15.4/184.0；Panacea17.0/139.0 | 联合视频生成+深度；1 observed+24 predicted |
| Table2 运动/时长 | static 29.07/144.9 vs 29.49/195.8；straight 10.9/91.6 vs 11.2/102.0；turning 28.5/144.6 vs 28.9/151.8；12f 10.7/92.5 vs 11.8/119.9；25f 11.2/78.8 vs 11.8/99.9；50f 12.9/228.9 vs 15.7/385.9 | FID/FVD；static PSNR 27.31 vs25.51、SSIM .8133 vs.7701；turning LPIPS .404 vs.442 |
| Table4/5 消融 | none 11.8/99.9/8.936/91.4；TATC 11.5/86.5/8.686/92.2；SSME 11.5/84.8/8.893/91.7；both 11.2/78.8/8.689/92.1；FVD predict memory99.7/static101.0/global traj94.1/ours78.8 | TATC 与 SSME 互补 |
| Table6 零样本 Waymo | TASC FID25.3/FVD351.4/PSNR19.36/SSIM.589/LPIPS.331/AbsRel10.015/δ1 87.91 vs UniFuture 28.1/368.4/19.05/.584/.345/10.848/86.62 | 160 clips 25 frames，nuScenes→Waymo 无微调 |
| Table7–9 计划遵循/反事实 | 25f fixed checkpoint 23.57/252.82 vs24.39/286.49；plan adherence SA-ADE .29 vs.34、SA-FDE .43 vs.55、N-ADE .0251 vs.0304（4,218 vs4,085 paths）；counterfactual lateral SA-ADE .55 vs.69、SA-FDE .84 vs1.11、bearing error4.00° vs6.25° | 视觉里程计计划遵循/反事实计划响应 |
| 代码/边界 | 75 Python/13,499 行 AST+3 YAML；launcher torchrun 8 GPUs/vista.safetensors；snapshot 83 文件/0.54MB；无 checkpoint/权重/数据；无 torch/GPU；论文 arXiv nonexclusive、代码 Apache-2.0、外部资产/数据条款独立；非 planner/CARLA0.9.16/B2D/fixed-rig/S5 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `Dovisya/TASC` commit `a2ac56e...`（2026-12-05，前一条 a302949 发布 25-frame 网络/训练代码）；root **Apache-2.0**；tree 87 blobs/6.07MB（4 PNG 5.53MB + 83 text/code 0.54MB）；snapshot code/ 83 文件/0.54MB（LICENSE/README/requirements/3 YAML/1 shell/75 Python 网络训练采样评估代码）；**无 trained TASC checkpoints**（README 称 planned for later release），无 nuScenes 数据/外部预训练资产；`test_tasc_contract.py` 通过（CPU only）。
2. **CPU 检查**：75 Python/13,499 行（newline+1）AST 通过；3 YAML safe_load 通过（training/inference/fvd config）；配置/launcher 检查 num_frames=25、trajectory_dim=8、memory_dim=256、memory_aux_loss_weight=0.1、OpenAIWrapperVTrajTime、TrajectoryTimeConditioner、ObjectMemoryTimeContextEmbedder、DepthTargetEngine 外部 ckpt、torchrun 8 GPUs 默认+`--finetune ckpts/vista.safetensors`；requirements 检查 deepspeed 0.13.1/pytorch-lightning 2.0.1/open-clip-torch 2.24.0/xformers 0.0.20/opencv 4.6.0.66/torch-fidelity；README/requirements/LICENSE 读；无 torch/GPU/nuScenes/权重/CARLA。
3. **边界**：world-model 生成/深度/plan-adherence 研究，非 planner/控制/CARLA 闭环/fixed-rig6V/radar/LiDAR/S5 work-zone；单前视+计划轨迹；依赖外部 UniFuture/Vista/SVD-XT/OpenCLIP/DepthAnythingV2/nuScenes；8 GPU 训练；trained checkpoints 未发布；paper arXiv nonexclusive、code Apache-2.0 但外部条款独立。

---

## 4. 对 S7/S5 的判断

**S7/S5：plan-conditioned driving-world-model watchlist，不是部署候选/教师。**
- 可借鉴：① TATC 将稀疏 waypoint 转为 per-frame motion tokens 注入 temporal attention 的细粒度轨迹条件；② SSME 从 conditioning frame 提取 memory slots 沿轨迹演化以缓解远端变形/漂移；③ plan adherence（视觉里程计 SA-ADE/SA-FDE/N-ADE）与反事实 lateral plans/bearing-response 评估，超越单纯 FID/FVD；④ Table2 静态/直行/转弯与 12/25/50 帧及零样本 Waymo 分析；⑤ 代码许可证/外部权重/环境审计。
- 不可直接用于 S7/S5：仅生成式视频+深度世界模型，非 planner/6×2/CARLA0.9.16/B2D/fixed-rig6V/S5；单前视 320×576 25-frame，无 6V/LiDAR/radar；trained checkpoints 未发布、外部预训练资产/nuScenes/8 GPU；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_tasc_contract.py` 已运行通过（CPU-only AST/YAML/配置/元数据检查；无 torch/GPU/权重/数据/CARLA）：

```text
OK: TASC code-level/metadata/license/static contract check (CPU only).
  arXiv 2612.08782v1 (2026-12-05, cs.CV, 10 pages/5 figures/9 tables; arXiv nonexclusive-distrib 1.0; Harbin Institute of Technology; no venue)
  repo Dovisya/TASC commit a2ac56e2531926f697de4811ac829a4e36ebf039 (2026-12-05); root LICENSE Apache-2.0; tree 87 blobs/6.07MB; snapshot code/ 83 files/0.54MB excluding 4 PNG; no checkpoints/weights/datasets; README trained checkpoints planned later release
  method: UniFuture latent video diffusion + TATC sparse waypoints->dense per-frame motion tokens in temporal attention + SSME memory slots evolved under trajectory signal + coupled RGB/depth (Depth Anything V2); 25-frame nuScenes front camera 320x576 (1 observed+24 predicted); 8 GPUs default Python3.9/PyTorch2.0.1/CUDA11.8; external Vista/SVD-XT/OpenCLIP/DepthAnythingV2/nuScenes
  results (paper/README): Table1 TASC FID11.2/FVD78.8/AbsRel8.689/delta1 92.1 vs UniFuture11.8/99.9/8.936/91.4; Table2 static 29.07/144.9 vs29.49/195.8, 12f10.7/92.5 vs11.8/119.9, 25f11.2/78.8 vs11.8/99.9, 50f12.9/228.9 vs15.7/385.9; Table4 TATC+SSME78.8 vs baseline99.9; Table6 zero-shot Waymo FID25.3/FVD351.4 vs28.1/368.4; Table8 SA-ADE.29/.43/N-ADE.0251 vs.34/.55/.0304; Table9 counterfactual lateral .55/.84/4.00deg vs.69/1.11/6.25deg
  CPU checks: 75 Python/13,499 lines AST-pass; 3 YAML safe_load; training/inference/eval config checks; launcher torchrun 8 GPUs & vista.safetensors; README/requirements/LICENSE inspected; no torch/GPU/nuScenes/weights/CARLA
  caveats plan-conditioned video/depth world model on nuScenes/Waymo 320x576 25-frame, not planner/CARLA0.9.16/B2D/fixed-rig6V/S5; external pretrained assets/nuScenes/8 GPUs; trained TASC checkpoints not released; paper arXiv nonexclusive; code Apache-2.0; world-model watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/tasc/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（83 text/code 文件）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.08782v1、cs.CV、10 页/5 图/9 表、arXiv nonexclusive-distrib 1.0、作者/单位；
- GitHub commit `a2ac56e...`、root Apache-2.0、snapshot 83 text/code 文件、trained checkpoints 未发布、无权重/数据、外部资产条款；
- CPU AST/YAML/config/launcher/README/requirements 检查通过；无 torch/GPU/nuScenes/CARLA；
- 论文/README Table1–9 数值、局限与无 CARLA0.9.16/B2D/fixed-rig/S5 边界。

### 没证明

- nuScenes/Waymo 数据/外部预训练资产下载、trained TASC 权重（repo 无）、FID/FVD/深度/plan adherence/反事实计划/零样本结果复现、8 GPU 训练/采样、S7 6V 迁移、S5 work-zone；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.08782>
- <https://github.com/Dovisya/TASC>
- `repos/ad_models/tasc/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}`
- `experiments/ad_models/test_tasc_contract.py`
