# LoRD：Lord of the Rigs — 跨相机 rig 的统一场景 tokenizer（Valeo.ai/LIGM，CC BY 4.0；Apache-2.0 + LSS NVIDIA 非商用例外；代码级/CPU 几何检查；fixed-rig 跨 rig watchlist）

更新：2026-12-16  
来源：arXiv **2612.09726v1**（2026-12-06；cs.CV；PDF **23 页/14 表/12 图**；paper **CC BY 4.0**；无 venue/comments；项目页 `https://valeoai.github.io/lord/`）；作者 Nicolas Sereyjol-Garros、Nermin Samet、Alexandre Boulch、Renaud Marlet、Vincent Lepetit（Valeo.ai, Paris；LIGM, CNRS, Univ Gustave Eiffel, ENPC, Institut Polytechnique de Paris）；GitHub **`valeoai/lord`** commit **`02f7230593abb64a3a302deaf66acb2c509d019c`**（2026-12-10；前一条 `a30f00f` initial release；默认 main；**root LICENSE Apache-2.0**，但 `lord/models/lss_bev.py` 为 Lift, Splat, Shoot 衍生，受 **NVIDIA Source Code License 非商用**约束；HF `nsereyjol/lord` 权重非商用；tree 212 blobs/2.38MB；snapshot `code/` 208 text/code 文件/1.64MB 排除 2 PNG+2 NPZ visibility）；无权重/数据集下载；宿主 Python 3.14 无 torch/lightning，未跑模型/训练/评估/GPU/CARLA（**未实测**）。  
结论先行：LoRD 是**面向任意相机 rig 的视觉-centric AD 场景 tokenizer/主干**（非独立规划器/CARLA 环境）。方法：每个源相机图像+K+camera_to_ego 重投影为**canonical virtual pinhole 相机 tiles**（固定 canonical focal：seg 379.9px、det 549.4px、driving 900px；tile 尺寸为 DINOv2 patch 14 的倍数），用各 tile 的旋转覆盖源相机 FOV；每个 tile 经 **DINOv2 ViT** 编码，patch 位置加入 **Plücker ray** 嵌入（ray frame=后轴投影地面 ego 坐标 x前/y左/z上；相机 x右/y下/z前）；共享可学 scene queries 对每 tile 做 cross-attention，所有 tile/相机 token 集 **max-pool** 为固定大小 scene tokens（D=384；README 示例 LoRD-S 2048 tokens）；下游可接 BEV 分割 head（LaRa 风格 LSS，NVIDIA 非商用例外）、CenterPoint 检测 head，或替换 DrivoR/GTRS-Dense 的图像 encoder；LoRD-S/B/L 参数量 31.3M/96.1M/314M（tokenizer+decoder 约 4M 额外参数）。**几何感知预训练**：冻结 DINOv2 ViT-L/14 teacher 从同一 virtual-camera tiles 提特征，经最多 20k LiDAR 点（1–64m）lift 到 256×256 BEV（0.5m 格）形成 L2 归一化回归目标；相机位姿增强（yaw ±180°、水平平移≤2m、OVIE 垂直 novel view ±1m/nuScenes、nuPlan 与 0.5–3.5m PCCR 目标安装高度）。评测：nuScenes 训练→零样本 AV2/KITTI-360/nuPlan-mini/WOD/PandaSet/NCore BEV vehicle IoU@0.5（WOD/KITTI-360 用 visibility mask）；**PCCR** 用 CARLA 渲染 14 个相机 rig（train Rig1 3,780 帧，test 每 rig 1,800 帧）做 3D 检测；开环规划训练 103,288 OpenScene/NAVSIM 场景→12,146 navtest PDMS 与 nav123d WOD/AV2/nuScenes EPDMS；**AlpaSim** 闭环每个 17 个 rig 1,485 navtest 场景；L40S GPU bf16 运行时间。结果（论文/README，未实测）：**Table1 BEV 分割 IoU@0.5 (nuScenes / 6数据集均值)** LoRD-S **39.9/33.3**、LoRD-B 41.8/34.3、LoRD-L 43.6/35.8；baseline PointBeV 38.7/27.4、CoIn3D 34.7/25.2、BEVFormer 36.4/16.9、GaussianLSS 38.3/12.9、FIERY 35.2/13.5、CVT 23.6/9.0、LaRa 34.4/12.0。**Table2 PCCR 检测 mAP (Rig1 / 13 OOD rig 均值)** LoRD-S **25.1/20.4**、LoRD-B 28.1/24.3、LoRD-L **31.9/28.0**；BEVDet 23.8/12.3、CoIn3D 25.2/18.5、BEVFormer 19.6/12.2、PETR 16.5/6.6、CHARM3R 21.9/15.1。**Table3 驾驶 PDMS/EPDMS 均值 (WOD/AV2/nuScenes)** LoRD-S **94.1 / 83.2** (82.4/79.6/87.6) vs DrivoR 93.7/71.3 (60.0/73.7/80.3)、VR-Drive 92.3/79.3、DiffusionDrive 88.1/74.4、SparseDriveV2 92.2/77.4、GTRS-D 91.0/70.0、human 94.8/92.9、PDM-Closed 89.1/92.9。**Table4 消融 LoRD-S IoU (nuScenes/均值)** full 39.9/33.3；w/o pretraining 32.7/25.5；w/o virtual cameras 36.6/16.2；+focal aug 37.2/18.9；mean pooling 39.0/31.3；w/o novel view 39.3/29.6；w/o pose augmentation 37.5/23.0。**Table13 AlpaSim 17 rig 闭环均值** LoRD-S (DrivoR decoder) **84.3** vs DrivoR 78.5；LoRD-B (GTRS-D decoder) **81.3** vs GTRS-D 72.3；VR-Drive 80.8。**Table14 L40S bf16 DrivoR 4-camera 图像分支** DrivoR 4 views/15,744 patches/64 tokens/Warp1.16/ViT15.9/Net16.0/**Total16.6ms**/0.63GB/1,834 GFLOPs；LoRD w/o virtual camera 17.9ms/0.65GB/1,843 GFLOPs；LoRD 36 views/18,432 patches/256 tokens/Warp2.78/Plücker0.55/ViT13.6/Tok1.17/Net14.6/**Total17.6ms**/0.70GB/1,013 GFLOPs。**代码级兼容性检查**：82 Python/14,644 行（newline+1口径）AST 通过；95 YAML 全部 safe_load 通过；纯 NumPy `tiling.py` 测试通过（RUNGS 369.5/549.4、`hfov_deg`、`assign_rung` 默认拒绝上采样、`fixed_grid_tile_specs(900,1600,900,8,16,379.93)` 生成 10 tiles 112×224、K/R 正交、resample 0.422144）；OpenCV 5.1.0 合成图 `render_tiles` 针孔路径通过（tile (224,112,3) uint8+valid mask bool）；**发现本地 OpenCV 5.1.0 缺少 `cv2.undistortPointsIter`，`opencv_projector` 报 AttributeError；repo `uv.lock` 钉 opencv-python 4.11.0.86，`pyproject.toml` 要求 Python >=3.10,<3.11**；宿主 Python 3.14 无 torch/lightning，所以 `views.py`/模型/训练/评估未运行；无权重/数据集/GPU。权重：HF `nsereyjol/lord` 提供 `seg/lord_s,b,l`、`planning/drivor_lord_s`（非商用，未下载/核验；README 称 detection models 与 LoRD-B planner “will be added”）。局限：LiDAR-lifted 预训练监督稀疏不完整（远处/垂直扫描外无监督）；virtual cameras 增加 tile/计算（Table14 36 tiles 较 4 views patches 多 17% 但 FLOPs 少 45%）；未来 broader pitch/temporal；**S7/S5 fixed-rig/跨 rig 相机适配 watchlist**（tokenizer/backbone 非 planner/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。  

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Lord of the Rigs: One Tokenizer to Drive Them All** |
| arXiv/状态 | **2612.09726v1**（2026-12-06；cs.CV；23 页/14 表/12 图；paper **CC BY 4.0**；无 venue/comments；项目页 `https://valeoai.github.io/lord/`） |
| 作者/单位 | Nicolas Sereyjol-Garros、Nermin Samet、Alexandre Boulch、Renaud Marlet、Vincent Lepetit（Valeo.ai, Paris；LIGM, CNRS, Univ Gustave Eiffel, ENPC, Institut Polytechnique de Paris） |
| 仓库/许可 | `valeoai/lord` commit `02f7230...`（2026-12-10）；**root Apache-2.0**，例外 `lord/models/lss_bev.py` **NVIDIA Source Code License 非商用**（NOTICE.md/licenses/）；HF 权重非商用；tree 212 blobs/2.38MB；snapshot code/ 208 文件/1.64MB（排除 2 PNG+2 NPZ）；无权重/数据集 |
| 依赖/数据 | Python >=3.10,<3.11；torch>=2.6,<2.10 + torchvision + Lightning；DINOv2 ViT；OVIE/py123d 外部仓库；OpenCV headless>=4.9（uv.lock 钉 4.11.0.86）；nuScenes/AV2/KITTI-360/nuPlan/WOD/PandaSet/NCore/PCCR/AlpaSim；无本地 GPU/权重/数据/CARLA |

---

## 2. 方法/结果（论文/README，未实测）

- **方法/协议**：见上（canonical virtual cameras、DINOv2 + Plücker rays + shared scene queries、LiDAR-lifted teacher BEV 蒸馏预训练、pose/OVIE/rig 增强、seg/det/DrivoR/GTRS-Dense 下游、AlpaSim 闭环 17 rig）。
- **结果表**：

| 结果（论文/README，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 1 BEV 分割 IoU@0.5 nuScenes/6数据均值 | **LoRD-S 39.9/33.3**（AV2 35.9/KITTI360 39.0/nuPlan 36.3/WOD 31.4/PandaSet 30.2/NCore 27.2）；LoRD-B 41.8/34.3；LoRD-L 43.6/35.8；PointBeV 38.7/27.4；CoIn3D 34.7/25.2；BEVFormer 36.4/16.9；GaussianLSS 38.3/12.9 | 无 visibility filtering；WOD/KITTI360 用 visibility mask |
| Table 2 PCCR 3D 检测 mAP Rig1/13 OOD 均值 | **LoRD-S 25.1/20.4**；LoRD-B 28.1/24.3；**LoRD-L 31.9/28.0**；BEVDet 23.8/12.3；CoIn3D 25.2/18.5；BEVFormer 19.6/12.2；PETR 16.5/6.6 | PCCR 为 CARLA 渲染 14 个相机 rig，每 rig 1,800 test 帧 |
| Table 3 驾驶 PDMS/EPDMS 均值 | **LoRD-S 94.1/83.2**（WOD 82.4/AV2 79.6/nuScenes 87.6）vs DrivoR 93.7/71.3、VR-Drive 92.3/79.3、DiffusionDrive 88.1/74.4、SparseDriveV2 92.2/77.4、GTRS-D 91.0/70.0、human 94.8/92.9 | 103,288 训练场景；12,146 navtest；nav123d WOD/AV2/nuScenes 过滤后 1,058/663/834 |
| Table 4 消融 LoRD-S IoU nuScenes/均值 | full 39.9/33.3；w/o pretraining 32.7/25.5；w/o virtual cameras 36.6/16.2；+focal aug 37.2/18.9；mean pooling 39.0/31.3；w/o novel view 39.3/29.6；w/o pose augmentation 37.5/23.0 | virtual camera 与 pose/pretraining 关键 |
| Table 13 AlpaSim 17 rig 闭环均值 | **LoRD-S (DrivoR) 84.3** vs DrivoR 78.5；**LoRD-B (GTRS-D) 81.3** vs GTRS-D 72.3；VR-Drive 80.8 | 每 rig 1,485 navtest 场景；非 CARLA 0.9.16/B2D |
| Table 14 运行时间 L40S bf16 | DrivoR 4 views/15,744 patches/16.6ms/0.63GB/1,834 GFLOPs；LoRD 36 views/18,432 patches/17.6ms/0.70GB/1,013 GFLOPs；LoRD w/o virtual 17.9ms | 论文报告，未本地实测；非 S7 3090/5070 |
| 代码/兼容性 | 82 Python/14,644 行 AST+95 YAML 通过；NumPy tiling 测试通过；OpenCV 5.1 `render_tiles` 针孔通过；**本地 OpenCV 5.1 缺 `undistortPointsIter`，`opencv_projector` 失败；repo uv.lock 钉 4.11.0.86**；宿主 Python3.14 无 torch/lightning | 非模型运行；无权重/数据/GPU |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `valeoai/lord` commit `02f7230...`（2026-12-10）root Apache-2.0；**例外 `lord/models/lss_bev.py`（Lift, Splat, Shoot 衍生）为 NVIDIA Source Code License 非商用（research/evaluation only）**；`NOTICE.md`/`licenses/` 说明 HF 权重非商用、数据集外部且多数非商用；HF `nsereyjol/lord` 链接 `seg/lord_s,b,l`、`planning/drivor_lord_s`（未下载/核验；README 称 detection models/LoRD-B planner 待补）；无数据集/权重在 repo；`test_lord_contract.py` 通过（CPU only）。
2. **CPU 兼容性检查**：82 Python/14,644 行（newline+1）AST、95 YAML safe_load、13 shell 存在；`lord/geometry/tiling.py` 纯 NumPy：`hfov_deg`、`assign_rung`（默认拒绝 f_src=300 的上采样，allow_upsample=True 返回 369.5）、`fixed_grid_tile_specs(900,1600,900,8,16,379.93)` 返回 10 tiles（112×224，K diag 379.93，R 正交 det=1，resample 0.422144）；`virtual_pinhole.render_tiles` 在本地 OpenCV 5.1.0 合成图上通过（tile (224,112,3) uint8 + valid mask bool）；**发现本地 OpenCV 5.1.0 无 `cv2.undistortPointsIter`，`opencv_projector` 抛 AttributeError；repo `uv.lock` 钉 opencv-python 4.11.0.86 且 `pyproject.toml` 要求 Python >=3.10,<3.11**（宿主 Python 3.14，无 torch/lightning，无法跑 `views.py`/模型/训练/评估）。
3. **边界**：LoRD 是相机 tokenizer/backbone，不是规划器/控制器/6×2/CARLA 闭环；PCCR 是 CARLA 渲染的检测 benchmark，不是 CARLA 0.9.16/B2D/fixed-rig/S5 work-zone；AlpaSim 是 nuPlan-based 闭环；需外部 DrivoR/GTRS-Dense/NavSim/OVIE/py123d/DINOv2/数据集；LiDAR 只用于预训练监督；HF 权重非商用、LSS head 非商用例外；无本地 GPU/推理结果。

---

## 4. 对 S7/S5 的判断

**S7/S5：fixed-rig/跨 rig 相机适配 watchlist，不是部署候选/教师。**
- 可借鉴：① canonical virtual pinhole cameras 把任意相机 K/FOV/分辨率统一为固定 focal tiles，适配 S7 6V 1600×900 与其他 rig 差异；② Plücker ray 位置编码 + shared queries + max-pool 固定 token 的 rig-agnostic tokenizer；③ LiDAR-lifted DINOv2 teacher BEV 特征蒸馏的几何预训练 + camera-rig/pose/OVIE 增强；④ Table 4 消融显示 virtual cameras/pose aug 对跨 rig 泛化关键；⑤ 代码级许可证/环境检查（LSS NVIDIA 非商用例外、uv.lock OpenCV 4.11 vs 本地 5.1 incompatibility、Python 3.10 限制）。
- 不可直接用于 S7/S5：backbone 非 planner/6×2/CARLA0.9.16/B2D；权重非商用且未下载，LSS 分割 head NVIDIA 非商用；需外部 planner/数据集/GPU；无 S7 fixed-rig 标定/闭环测试；无 S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_lord_contract.py` 已运行通过（CPU-only：AST/YAML/纯 NumPy/OpenCV 合成渲染；无 torch/GPU/权重/数据/CARLA）：

```text
OK: LoRD code-level/metadata/license + pure-NumPy/OpenCV geometry contract check (CPU only).
  arXiv 2612.09726v1 (2026-12-06, cs.CV, 23 pages/14 tables/12 figures; CC BY 4.0; Valeo.ai/LIGM CNRS; no venue; project page)
  repo valeoai/lord commit 02f7230593abb64a3a302deaf66acb2c509d019c (2026-12-10); root Apache-2.0 with LSS NVIDIA non-commercial exception; HF nsereyjol/lord weights non-commercial NOT downloaded; snapshot code/ 208 text/code files/1.64MB excluding 2 PNG+2 NPZ; no weights/datasets/GPU
  method: canonical virtual pinhole tiles + DINOv2 ViT + Plucker ray positional embeddings + shared queries cross-attention + max-pool fixed scene tokens; LiDAR-lifted DINOv2 ViT-L BEV feature distillation pretraining + rig/OVIE augmentation; heads seg/det/DrivoR/GTRS-Dense; LoRD-S/B/L 31.3M/96.1M/314M
  reported results: BEV IoU nuScenes/avg LoRD-S39.9/33.3, LoRD-B41.8/34.3, LoRD-L43.6/35.8; PCCR mAP Rig1/avg LoRD-S25.1/20.4, LoRD-L31.9/28.0; driving PDMS/EPDMS avg LoRD-S94.1/83.2 vs DrivoR93.7/71.3; AlpaSim 17 rigs avg LoRD-S(DrivoR)84.3 vs DrivoR78.5; L40S runtime 17.6ms vs16.6ms
  CPU checks: 82 Python/14,644 lines AST pass; 95 YAML parse; pure-NumPy tiling checks pass; OpenCV 5.1 pinhole render_tiles synthetic check pass; local OpenCV 5.1 lacks undistortPointsIter for opencv_projector while uv.lock pins 4.11.0.86; host Python3.14 no torch/lightning so model/train/eval not run; no CARLA0.9.16/B2D/fixed-rig/S5
  caveats backbone/tokenizer not planner; LiDAR-dependent pretraining; non-commercial HF weights/LSS head; external datasets/planners; fixed-rig cross-rig watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/lord/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（208 text/code 文件）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.09726v1、cs.CV、23 页/14 表/12 图、CC BY4.0、作者/单位/项目页；
- GitHub commit `02f7230...`、root Apache-2.0 + LSS NVIDIA 非商用例外、HF 权重非商用未发布/未下载、snapshot 208 text/code 文件；
- 纯 NumPy tiling 与 OpenCV pinhole `render_tiles` CPU 检查、本地 OpenCV 5.1 `undistortPointsIter` 缺失（uv.lock 钉 4.11.0.86）、宿主 Python 3.14 无 torch/lightning；
- 论文/README 结果、局限与无 CARLA0.9.16/B2D/fixed-rig/S5 边界。

### 没证明

- 权重/数据集/模型推理/训练复现、L40S runtime/显存、BEV IoU/检测/规划/AlpaSim 复现、OpenCV 4.11 锁定环境实际运行、S7 6V 迁移与闭环、S5 工作区；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.09726>
- <https://valeoai.github.io/lord/>
- <https://github.com/valeoai/lord>
- `repos/ad_models/lord/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}`
- `experiments/ad_models/test_lord_contract.py`
