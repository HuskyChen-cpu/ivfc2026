# DRUM：面向鲁棒驾驶感知的稠密可靠性利用模块（AAAI 2027；LiDAR-相机 BEV 可靠性门控融合；paper CC BY 4.0 / repo CC BY-NC-SA 4.0；代码级/CPU 检查；perception robustness watchlist）

更新：2026-12-16  
来源：arXiv **2612.24207v1**（2026-12-15；cs.CV；**AAAI 2027**；PDF **27 页**；HTML 正文 7 表/2 图 + 附录 19 表/4 图（共 26 表格标题/6 图标题）；paper **CC BY 4.0**；abs comments 仅 AAAI 2027，无 DOI/venue 细节）；作者 Junhyung Kim（Sungkyunkwan University）、Mingu Kang（Seoul National University）、YunSeok Choi（Sungkyunkwan University，通讯）；项目页 `https://bellissimo-ai.github.io/DRUM-page/`；GitHub **`Bellissimo-AI/DRUM`** commit **`a8a19853f1da97cd73501d6c7e00804b3a410535`**（2026-12-02，merge readme-news；main；tree 79 entries/60 files=54 text/code+6 images，无 checkpoints/weights/datasets）；**root LICENSE CC BY-NC-SA 4.0**（Copyright 2026 The DRUM Authors，非商用/ShareAlike；NOTICE 标明 BEVDepth MIT + aiMotive Dataset Development Kit CC BY-NC-SA 4.0；paper CC BY 4.0 不覆盖 repo 代码）；snapshot `code/` 54 text/code 文件/355,714B（0.34MiB，排除 6 图片） + root 6 元数据文件；无 torch/mmcv/mmdet/mmdet3d/GPU/数据/权重/CARLA 本地运行（**未实测**）。  
结论先行：DRUM 是**感知层 LiDAR-相机 BEV 可靠性门控融合模块**（非 planner/CARLA 环境）：针对现有 BEV 融合忽略“每个传感器在不同空间区域可靠性不同”的问题，DRUM 由三步组成：**ARA（Adaptive Region Assignment）** 在降采样 BEV 网格（`gate_stride=2`）上把每个位置软分配到 **R=7** 个可学习潜在可靠性区域（区域 query 相似度归一化 + softmax）；**RFA（Region-wise Feature Aggregation）** 在每个区域汇聚相机/LiDAR 模态特征；**SGN（Shared Gating Network）** 为每个模态/通道/区域预测**独立非竞争 sigmoid 门**（也可选竞争 softmax 基线），再双线性上采样回稠密 BEV 图，对特征调制后融合 `fused = fusion_conv(cam_transform(cam_bev * G_cam) + lidar_transform(lidar_bev * G_lidar))`；训练损失 `L = L_task + λ_ent L_ent + λ_bal L_bal`（熵目标 0.6 log R；负载均衡用 region usage 变异系数），下游为轻量 BEV ResNet-18/SECONDFPN + CenterPoint-style 检测头，相机分支 BEVDepth 风格、LiDAR 分支稀疏编码器。代码配置（`exps/configs/drum.py`）：`use_gating=True`、`gate_regions=7`、`gating_lambda=1.0`、`depth_lambda=3.0`、`final_dim=(704,1280)`、H=704/W=1280、6 相机名（CAM_FRONT_LEFT/FRONT/FRONT_RIGHT/BACK_LEFT/BACK/BACK_RIGHT）、`use_cam/use_lidar/use_radar=True`、`lidar_input_channels=8`、`precision=32`、`devices=4` DDP、`batch_size=1`、`learning_rate=3e-4`；`DRUMFuseLayer` 默认 `gate_regions=9` 但配置传 7；README 要求 Python3.8/PyTorch1.9/CUDA11.1 + `mmcv-full==1.6.2`/`mmsegmentation==0.28.0`/`mmdet==2.25.1`/`mmdet3d==1.0.0.rc4` + 编译 CUDA `voxel_pooling_ext`。评测：主基准 aiMotive（highway/urban/night/rain 4 场景，3 seeds 41/42/43；all-point/11-point AP 汇总），加控制退化 corner cases（Motion Blur/Over-Exposure/Under-Exposure/LiDAR-Fog）、>75m 远距、nuScenes validation 泛化、门控对分级/局部退化的响应、消融与 RTX3090 batch1 FP32 开销/延迟；训练算力 >1,000 GPU-hours（aiMotive，4×RTX3090 约 24h/run）与 ~384 GPU-hours（nuScenes，16×RTX3090 约 24h）。结果（论文/README，未实测）：**Table1 aiMotive 多样场景 overall all-point/11-point AP** DRUM **69.1/67.6** vs HyperDUM 66.7/66.0、BEVFusion 65.7/64.8、LDU 64.7/64.7、InfMCD/InfNoise 64.6/64.6、PostNet 63.1/60.2（DRUM Highway 76.7/74.9、Urban 67.2/66.9、Night 75.7/74.3、Rain 51.3/51.4）。**Table2 corner cases mean all-point/11-point AP** DRUM **68.6/67.3** vs HyperDUM 65.2/64.6、BEVFusion 63.8/62.8（MB 68.9/67.5、OE 68.9/67.5、UE 68.8/67.4、LF 67.7/66.9）。**Table3 >75m overall** DRUM **52.2/52.7** vs HyperDUM 46.5/48.3、BEVFusion 45.8/46.9（rain 59.7/60.2）。**Table4 消融 Diverse/Corner/Distant all-point AP**：full 69.1/68.6/52.2；w/o Sigmoid Gating 67.5/67.1/49.5；w/o ARA 66.5/65.9/49.1；w/o Region Bottleneck 66.8/66.5/47.4；w/o L_ent 66.4/66.0/51.2；w/o L_bal 67.0/66.3/49.9。**Table5 sigmoid vs softmax all-point AP** clean 69.1/67.6 vs 67.5/66.6；MB+LF 67.5/66.8 vs 65.2/65.3；MB+LF+rain 51.6/52.1 vs 47.9/49.6。**Table6 nuScenes val mAP/NDS** DRUM **70.9/72.9** vs BEVFusion 报告 68.5/71.4、同协议重训 69.2/71.9、HyperDUM 67.8/71.0（单 run，无 ensemble/TTA；Table13 确认）。**Table7 开销/延迟**：aiMotive DRUM ΔFLOPs 258.08M/ΔParams 0.93M/**121.2ms** vs HyperDUM 111.84M/1.15M/134.6ms、LDU 264.24M/44.04M/136.6ms；nuScenes DRUM 0.127B/1.393M/**232.0ms** vs SparseFusion 0.256B/0.361M/238.1ms、GAFusion 1,138.924B/9.301M/450.1ms、DeepInteraction 71.491B/1.006M/555.6ms；Table19 aiMotive 额外开销 258.08M FLOPs/0.93M params。**门控诊断**：退化相机 blur 下 camera gate 0.49→0.17（完整 modality 持平），LiDAR fog 下 LiDAR gate 0.505→0.438；局部相机 blur 时 blur 区域内 camera gate 降 47% vs 区域外 2%，该区域 AP 仅掉 0.8（BEVFusion 3.3）。**代码级审计（CPU-only，未实测）**：47 Python/**8,141** 行 AST 通过（349 函数/35 类）；`exps/configs/drum.py` runpy 校验通过；requirements 固定 `torch==1.9.0+cu111`/`torchvision==0.10.0+cu111`/`pytorch-lightning==1.6.0`/`numpy==1.23.5`/`kornia==0.6.1`；`setup.py` 构造 `voxel_pooling_ext`（CppExtension/CUDAExtension），`ops/voxel_pooling/voxel_pooling.py` 依赖编译扩展；`layers/fusions/fuse_drum.py` 静态核对独立 sigmoid 相机/LiDAR 门、competitive softmax 分支、soft region assignment/pooling、entropy/load-balance loss、forward_with_vis；`models/bev_depth.py` 仅在 use_cam+use_lidar 时建 `DRUMFuseLayer` 并返回 aux_losses；`exps/training.py` `_gate_aux_loss` 与 `det_loss + depth_lambda*depth_loss + gating_lambda*gate_loss`。**代码/论文不一致与 caveat**：① 默认 config `use_radar=True`，`concat_lidar_radar` 把 aiMotive 前/后两个 radar 点云并入 LiDAR 8 通道输入，而论文摘要/正文只描述 LiDAR-相机且未讨论 radar；② `dataset/src/loaders/camera_loader.py` 当前把 left/right 图设 `None`，而 config 列 6 个 `CAM_*` 名称、`aimotive_dataset.py` docstring 写“四相机、两雷达、一 LiDAR”，实际相机路径与配置不一致；③ `utils/features.py` import 不存在的 `exps.mm_training_aim` 与 `exps.conf_aim`（repo 实际为 `exps/training.py`/`exps/configs/drum.py`），为陈旧工具脚本；④ repo 无 checkpoint/weights/dataset，README eval/inference 需外部 `/path/to/checkpoint.ckpt`，config `ckpt_path=None`、`data_root='./data'`、训练时 ResNet50 用 `torchvision://resnet50`；⑤ 旧栈 Python3.8/torch1.9+cu111/mmcv-full1.6.2/mmdet2.25.1/mmdet3d1.0.0.rc4 + CUDA 扩展，宿主无 torch/mmcv/mmdet/mmdet3d/GPU/数据。局限/边界：仅感知层 LiDAR-相机 BEV 3D 检测（aiMotive/nuScenes），非 planner/控制/6×2/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；repo **CC BY-NC-SA 4.0 非商用/ShareAlike**（BEVDepth MIT、aiMotive dev-kit CC BY-NC-SA）；无权重/数据；S7 fixed-rig 传感器/预处理不匹配。**S7/S5 感知鲁棒性/可靠性门控融合 watchlist**（独立 sigmoid 门允许两模态都被抑制、区域级门控可解释、退化诊断与 aiMotive/nuScenes 提升；可借鉴 S7 退化传感器融合与可解释可靠性思路；非 S7 fixed-rig 可部署/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DRUM: Dense Reliability Utilization Module for Robust Autonomous Driving Perception** |
| arXiv/状态 | **2612.24207v1**（2026-12-15；cs.CV；**AAAI 2027**；PDF 27 页；正文 7 表/2 图 + 附录 19 表/4 图；paper CC BY 4.0；无 DOI/venue 细节） |
| 作者/单位 | Junhyung Kim、Mingu Kang、YunSeok Choi（Sungkyunkwan University；Seoul National University） |
| 仓库/许可 | `https://github.com/Bellissimo-AI/DRUM` commit `a8a19853f1da97cd73501d6c7e00804b3a410535`（2026-12-02）；tree 79 entries/60 files（54 text/code+6 images）；root LICENSE **CC BY-NC-SA 4.0** Copyright 2026 The DRUM Authors + NOTICE BEVDepth MIT/aiMotive dev-kit CC BY-NC-SA；paper CC BY 4.0 不覆盖 repo；snapshot `code/` 54 文件/355,714B 排除图片；无权重/checkpoint/数据 |
| 运行/数据 | 依赖 Python3.8/PyTorch1.9+cu111/PyTorch Lightning1.6.0/mmcv-full1.6.2/mmseg0.28.0/mmdet2.25.1/mmdet3d1.0.0.rc4 + CUDA `voxel_pooling_ext`；aiMotive/nuScenes 未下载；无 torch/mmcv/GPU/CARLA 本地运行 |

---

## 2. 方法/结果（论文/README，未实测）

- **方法/协议**：见上（ARA/RFA/SGN 独立 sigmoid 门 + R=7 区域 + 融合；aiMotive/nuScenes 3D 检测、corner/远距/门控诊断/消融/延迟）。
- **结果表**：

| 结果（论文/README，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table1 aiMotive overall | **DRUM 69.1/67.6** vs HyperDUM 66.7/66.0、BEVFusion 65.7/64.8；Highway76.7/74.9、Urban67.2/66.9、Night75.7/74.3、Rain51.3/51.4 | all-point/11-point AP；3 seeds |
| Table2/3 corner/远距 | corner mean **68.6/67.3** vs 65.2/64.6；>75m **52.2/52.7** vs 46.5/48.3（rain59.7/60.2） | MB/OE/UE/LF 退化；局部/远距鲁棒 |
| Table4/5 消融/门控 | full 69.1/68.6/52.2；w/o sigmoid 67.5/67.1/49.5；w/o ARA 66.5/65.9/49.1；w/o region bottleneck 66.8/66.5/47.4；w/o L_ent 66.4/66.0/51.2；w/o L_bal 67.0/66.3/49.9；sigmoid vs softmax MB+LF+rain 51.6/52.1 vs47.9/49.6 | ARA/非竞争门控/正则化均贡献 |
| Table6/7 nuScenes/开销 | nuScenes mAP/NDS **70.9/72.9** vs BEVFusion 68.5/71.4（重训69.2/71.9）、HyperDUM67.8/71.0；aiMotive ΔFLOPs258.08M/ΔParams0.93M/121.2ms vs HyperDUM111.84M/1.15M/134.6ms；nuScenes0.127B/1.393M/232.0ms | 单 run 无 ensemble/TTA；RTX3090 batch1 FP32 |
| 门控诊断/局限 | camera gate 0.49→0.17（blur）、LiDAR 0.505→0.438（fog）；局部 blur camera gate -47% inside/-2% outside（AP 掉0.8 vs BEVFusion3.3）；仅感知非 planner/CARLA；repo 非商用；无权重/数据；代码有 radar/camera/stale-import 差异 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `Bellissimo-AI/DRUM` commit `a8a19853f1da97cd73501d6c7e00804b3a410535`（2026-12-02）**root LICENSE CC BY-NC-SA 4.0**（Copyright 2026 The DRUM Authors；非商用/ShareAlike），NOTICE 保留 BEVDepth MIT 与 aiMotive Dataset Development Kit CC BY-NC-SA 4.0；paper **CC BY 4.0** 独立；snapshot `code/` 54 text/code（47 Python/**8,141** 行 AST，349 函数/35 类；1 C++/1 CUDA；README/requirements/LICENSE/NOTICE/.gitignore），355,714B，排除 assets 5 图 + Model.png；无 checkpoints/weights/data；`test_drum_contract.py` 通过；无 torch/mmcv/mmdet/mmdet3d/kornia/torchvision/GPU/数据运行。
2. **代码级发现**：① `exps/configs/drum.py` `gate_regions=7`/`use_gating=True`/`gating_lambda=1.0`/`depth_lambda=3.0`/`final_dim=(704,1280)`/6 cams/`use_radar=True`/`lidar_input_channels=8`/`precision=32`/`devices=4`；`DRUMFuseLayer` 默认 `gate_regions=9` 但配置传 7；② `fuse_drum.py` 独立 `shared_cam_gate`/`shared_lidar_gate` 均以 `nn.Sigmoid()` 结尾，competitive 模式才用 softmax；③ `setup.py` 编译 `voxel_pooling_ext` CUDA/Cpp 扩展，`voxel_pooling.py` 导入编译扩展；④ `dataset/src/data_loader.py` `use_radar=True` 时 `concat_lidar_radar` 合并前/后 2 个 aiMotive radar 到 8ch LiDAR 云，但论文只提 LiDAR-camera 且未讨论 radar；⑤ `camera_loader.py` 左/右图设 None、`aimotive_dataset.py` docstring 写四相机/两雷达/一 LiDAR，而 config 列 6 相机；⑥ `utils/features.py` import 不存在 `exps.mm_training_aim`/`exps.conf_aim`；⑦ repo 无 checkpoint/weights/data，eval/inference 需外部 `checkpoint.ckpt`，config `ckpt_path=None`/`data_root='./data'`。
3. **边界**：仅感知层 BEV 3D 检测（aiMotive/nuScenes），非 planner/控制/6×2/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone；repo 非商用 CC BY-NC-SA；S7 fixed-rig 6 相机 1600×900 + 1 LiDAR + 5 radar 分布/格式与 aiMotive devkit 不同；无 S7/S5 部署。

---

## 4. 对 S7/S5 的判断

**S7/S5：感知鲁棒性/可靠性门控融合 watchlist，不是部署候选/教师。**
- 可借鉴：① 学习 latent BEV 区域而非手工分区，再做区域级模态可靠性估计并投影回稠密图；② 独立 sigmoid 门允许两模态同时被抑制（非竞争门控，softmax 强迫互补）；③ 门控响应诊断（退化 modality gate 下降、局部退化位置跟随）与 sensor degradation 鲁棒评测；④ 低参数/延迟（aiMotive +0.93M/121.2ms）与远距/雨夜/corner case 增益；⑤ 代码级审计暴露的 radar/camera/旧栈/复现差异提醒不要直接照搬默认 config。
- 不可直接用于 S7/S5：仅感知层，无 planner/动作/6×2/CARLA0.9.16 闭环/B2D/S5 work-zone；无 checkpoint/权重/数据；旧栈/CUDA 扩展；repo 非商用；S7 fixed-rig 传感器与 aiMotive/nuScenes 不匹配；非 S7 可部署/S5 教师；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_drum_contract.py` 已运行通过（CPU-only AST/runpy/静态/纯 Python 门控语义检查，无 torch/GPU/数据/CARLA）：

```text
OK: DRUM code-level/metadata/license/static contract check (CPU only).
  arXiv 2612.24207v1 (2026-12-15, cs.CV, AAAI 2027; PDF 27 pages; main 7 tables/2 figures + appendix 19 tables/4 figures; paper CC BY 4.0; Sungkyunkwan University/Seoul National University; project page)
  repo Bellissimo-AI/DRUM commit a8a19853f1da97cd73501d6c7e00804b3a410535 (2026-12-02); code LICENSE CC BY-NC-SA 4.0 Copyright 2026 The DRUM Authors + NOTICE BEVDepth MIT + aiMotive dev-kit CC BY-NC-SA 4.0; tree 79 entries/60 files (54 text/code+6 images); snapshot code/ 54 text/code files/355,714B (~0.34MiB) excluding images; no checkpoints/weights/data
  method: reliability-aware LiDAR-camera BEV fusion: ARA R=7 learned soft reliability regions (gate_stride=2) + RFA region pooling + SGN independent non-competitive sigmoid gates per modality/channel projected dense + fusion_conv(cam_transform(cam*Gcam)+lidar_transform(lidar*Glidar)); optional competitive softmax; loss L_task+lambda_ent L_ent+lambda_bal L_bal; aiMotive/nuScenes 3D detection
  results (paper/README): Table1 aiMotive overall all-point/11-point AP DRUM 69.1/67.6 vs HyperDUM66.7/66.0/BEVFusion65.7/64.8 (Highway76.7/74.9 Urban67.2/66.9 Night75.7/74.3 Rain51.3/51.4); Table2 corner mean 68.6/67.3 vs65.2/64.6; Table3 >75m 52.2/52.7 vs46.5/48.3 (rain59.7/60.2); Table4 ablations full 69.1/68.6/52.2 vs w/o ARA66.5/65.9/49.1; Table5 sigmoid vs softmax MB+LF+rain51.6 vs47.9; Table6 nuScenes mAP/NDS 70.9/72.9 vs BEVFusion68.5/71.4/retrained69.2/71.9/HyperDUM67.8/71.0; Table7 aiMotive 258.08M dFLOPs/0.93M dParams/121.2ms vs HyperDUM111.84M/1.15M/134.6ms; gate camera0.49->0.17 blur/LiDAR0.505->0.438 fog/localized camera gate -47% inside/-2% outside
  CPU checks: 47 Python/8,141 lines AST-pass (349 functions/35 classes); config runpy checks (gate_regions7, use_gating/use_cam/use_lidar/use_radar True, gating_lambda1/depth_lambda3, final_dim704x1280, 6 cams, lidar_input_channels8, precision32, devices4 DDP, lr3e-4); requirements torch1.9.0+cu111/torchvision0.10.0+cu111/pytorch-lightning1.6.0/numpy1.23.5/kornia0.6.1; setup voxel_pooling_ext CUDA/Cpp; static DRUMFuseLayer/BEVDepthLiDAR/training checks; pure-Python sigmoid/softmax/region-assignment sanity
  code caveats: default use_radar=True merges 2 aiMotive radars into 8-channel LiDAR cloud while paper says LiDAR-camera and never discusses radar; camera_loader sets left/right None/config lists 6 CAM_* names/docstring four cameras; utils/features.py imports nonexistent exps.mm_training_aim/exps.conf_aim; no checkpoints/weights/data; requires Python3.8/PyTorch1.9+cu111/mmcv-full1.6.2/mmdet2.25.1/mmdet3d1.0.0.rc4/CUDA ext; host lacks torch/mmcv/mmdet/mmdet3d/GPU/data/CARLA
  boundary: perception-only BEV 3D detection on aiMotive/nuScenes, not planner/control/CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone/LEAD; repo noncommercial CC BY-NC-SA; S7/S5 perception robustness/reliability-fusion watchlist; not S7/S5; 未实测
```

事实/代码文件：`repos/ad_models/drum/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt,code/}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.24207v1、cs.CV、AAAI 2027、PDF 27 页、正文 7 表/2 图 + 附录 19 表/4 图、paper CC BY 4.0、作者/单位；
- GitHub commit `a8a1985...`、repo root CC BY-NC-SA 4.0 + NOTICE BEVDepth MIT/aiMotive dev-kit CC BY-NC-SA、snapshot 54 text/code 文件（47 Python/8,141 行 AST）排除图片、无 checkpoints/weights/data；
- 代码配置/融合层/依赖/静态差异（radar、相机加载、stale imports）与 Table1–19/延迟/门控响应边界。

### 没证明

- 权重/checkpoint 发布/可用性、aiMotive/nuScenes 数据与训练/评测复现、CUDA 扩展构建、Table1–19/门控/延迟复现、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.24207>
- <https://bellissimo-ai.github.io/DRUM-page/>
- <https://github.com/Bellissimo-AI/DRUM>
- `repos/ad_models/drum/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt,code/}`
- `experiments/ad_models/test_drum_contract.py`
