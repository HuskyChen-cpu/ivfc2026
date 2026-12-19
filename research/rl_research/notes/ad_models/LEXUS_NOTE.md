# LExUS（arXiv 2612.07716v1；Politecnico di Torino；IEEE RA-L 2026 DOI 10.1109/LRA.2026.3756298；LiDAR open-set panoptic 未知分割：稀疏点云辅助异常（ShapeNet/真实 LiDAR，论文称 UT Campus、repo 用 CODa）+ part/distance 增强 + occupancy-aware insertion + 场景强度 Dijkstra 迁移 + 距离加权/OHEM OE loss 微调 Mask4Former3D；STU AUROC 99.85/FPR@95 0.08/AP 89.07/PQ 26.54，SemanticKITTI AUPRC 47.94/AUROC 97.48；inference 158.6ms/MSP 0.12ms；2×RTX4090 12 epochs ~23h；paper arXiv nonexclusive-distrib 1.0 + IEEE personal-use；GitHub vandal-lab/LExUS Apache-2.0 commit 273aeff...，53 code files/1,821,200B 快照，3 ckpt 未下载；S7/S5 LiDAR OOD/未知分割 watchlist）

更新：2026-12-18  
来源：arXiv **2612.07716v1**（提交 2026-12-04；cs.CV；无 comments field；arXiv meta DOI **10.1109/LRA.2026.3756298**；HTML **7 表/5 图**；HTML 注明 Published in IEEE Robotics and Automation Letters, November 2026、© 2026 IEEE personal-use notice；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；4 作者 Alessandro Marinai、Shyam Nandan Rai、Carlo Masone、Tatiana Tommasi（Politecnico di Torino, Turin, Italy；HTML 邮箱 `first.last@polito.it`）；无独立项目页；官方 GitHub **https://github.com/vandal-lab/LExUS** main commit **273aeff307300e0659281fea53424a7954807e69**（2026-12-10T14:22:11Z；4 commits；Apache-2.0 LICENSE 11,357B + bundled MASK4FORMER MIT 1,069B + STU MIT 1,072B；release `weights` 3 个 ckpt 未下载）；README 另有 HF 链接 https://huggingface.co/amarinai/LExUS（API 2026-12-18 超时未核验）；snapshot 根 6 文件 + `code/` **53 文件/1,821,200B**（36 Python/4,880 行；3 shell；5 YAML；CSV 1,596,701B）；无 GPU/CUDA/torch/权重/数据运行。

结论先行：LiDAR 3D 全景分割在开放世界会遇到未知类别，但 2D Outlier Exposure 难直接搬到稀疏点云：缺少标准辅助异常源、插入易与现有物体重叠/裁切、合成对象缺少或错配 intensity。**LExUS** 给出完整 LiDAR OE 流水线：① **辅助异常**：稀疏点云实例（ShapeNet CAD + 真实 LiDAR 物体；论文正文称 **UT Campus Dataset**，而 repo README/代码用 **CODa small split**（`tools/extract_coda_objects.py`、`conf` coda_train/coda_val）——数据源命名/版本差异需复现确认）；类别与 inlier 不相交，验证异常类别与训练不相交；② **part augmentation**：随机方向余弦对齐保留 ρ 比例点（缩体保持点密度）；**distance augmentation**：沿质心径向外移并仅保留与原始射线对齐的点（保持 LiDAR 采样）；③ **occupancy-aware insertion**：地面投影圆柱 bin 占用图（含 road 点且无其他 inlier 类为 free；预计算）；失败则绕 LiDAR Z 小角度旋转（保持距离/密度/视角）重试，取 0.5m 内最高 road 点定地面，对齐最低点并移除被遮挡扫描点；④ **scene-based intensity assignment**：按距离选最相似 inlier 实例，k=8 kNN 图 + Dijkstra 顺序迁移 intensity 并加小噪声；⑤ **微调 loss**：在 Mask4Former3D 标准 loss 外加权 cross-entropy，对 per-point anomaly score `s∈[0,1]`（post-hoc OOD score 的 sigmoid，默认 MSP）做类别频率平衡 `1/|I|` 与距离权重 α（论文 α_min=1/α_max=2/d_max=50m/γ；config min1/max2/linear_end 55m）+ **OHEM** 分别取 OOD/ID 最难 β=0.3（config min_k=512）、loss 权重 15.0。数据/评测：STU（Ouster OS1-128 staged anomalies；train 混 SemanticKITTI、Panoptic-CUDAL、STU；val held-out 异常类；test STU 125/137–153/169 per README）与 SemanticKITTI（Velodyne HDL-64E 19 类，留 other-vehicle 作 anomaly）；指标 STU point-level AUROC/FPR@95/AP + object-level RecallQ/SQ/RQ/UQ/PQ + inlier panoptic 三指标，SemanticKITTI AUPRC/AUROC。实现：论文 12 epochs、AdamW lr 1e-4、batch 6（3/GPU）on 2×RTX4090 ~23h；**repo `lexus_stu.yaml` 为 lr 5e-5（OneCycle max_lr 5e-5）、`max_epochs=42`（从 STU ckpt epoch29 续 12 epochs）、batch 3/GPU、distance_weight_linear_end=55m**（与论文 1e-4 / 50m 不一致，需复现确认）；依赖 Python 3.8/CUDA 11.8/GCC11/torch 1.13+MinkowskiEngine+PyTorch3D v0.7.5。结果（论文 HTML v1，**未实测**）：**STU Table I LExUS UT+ShapeNet AUROC 99.85/FPR@95 0.08/AP 89.07/RecallQ 77.03/SQ 78.98/RQ 33.60/UQ 60.84/PQ 26.54**（inlier SQ/RQ/PQ 79.3/69.3/58.3），显著超 LiON ShapeNet M4F 97.02/21.45/40.12/52.15/75.89/3.47/44.23/2.63 与 best no-OE MaxEnergy 90.83/51.09/2.88/8.87/82.72/0.52/7.34/0.43；LExUS 单 ShapeNet 98.90/0.55/77.31/66.88/76.72/8.10/49.97/6.21、单 UT 99.82/0.13/86.38/71.10/76.80/22.69/54.61/17.43。**SemanticKITTI Table II**：LExUS UT+ShapeNet AUPRC 47.94/AUROC 97.48 vs LiON M4F 44.99/95.28、C3D 44.68/92.69、MSP 7.51/72.53。**Table III** MSP/MaxEnergy/MaxEntropy/MaxLogit 均大幅提升未知指标且 inlier 基本保持。**Table IV** LExUS pasting/LExUS loss 组合互补：LiON/LiON 97.02/21.45/40.12/52.15/75.89/3.47/44.23/2.63 → LExUS/LExUS 98.90/0.55/77.31/66.88/76.72/8.10/49.97/6.21。**Table V/VI** occupancy 最关键（去掉后 AP 45.63 vs 86.38、PQ 1.85 vs 17.43）；part+distance aug、intensity assignment、距离权重 γ=1.0 与 OHEM β=0.3 均贡献（β=0.3 最优 86.38 AP/17.43 PQ）。**Table VII** 延迟（Ryzen 9 7950X+2×RTX4090）：离线 occupancy 15.1±1.3ms；训练 pasting ~84.7ms；网络训练 ~787.2ms；推理 Mask4Former 158.5±27.1ms + MSP 0.12±0.00ms。局限：LExUS/OE 降低未知 mask 的 SQ（更多 true positives 但边界质量略降）；仅 STU/SemanticKITTI LiDAR；无 CARLA/闭环/相机/规划/S7 fixed-rig6V/5radar/S5/LEAD；**未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **LExUS: LiDAR Outlier Exposure for 3D Unknown Segmentation in Autonomous Driving** |
| arXiv/状态 | **2612.07716v1**（2026-12-04；cs.CV；arXiv meta DOI **10.1109/LRA.2026.3756298**；HTML **7 表/5 图**；paper arXiv nonexclusive-distrib 1.0 + IEEE RA-L Nov 2026 © 2026 IEEE personal-use notice；PDF 未下载） |
| 作者/单位 | Alessandro Marinai、Shyam Nandan Rai、Carlo Masone、Tatiana Tommasi — Politecnico di Torino, Turin, Italy；HTML 邮箱 `first.last@polito.it` |
| 项目/代码/许可 | 无独立项目页；GitHub vandal-lab/LExUS Apache-2.0（LICENSE 11,357B + MASK4FORMER MIT 1,069B + STU MIT 1,072B）commit 273aeff307300e0659281fea53424a7954807e69；4 commits；release `weights` 3 个 ckpt 未下载（mask4former_inliers 476,261,075B；lexus_stu 158,818,437B；lexus_kitti_other_vehicle 158,825,621B）；HF amarinai/LExUS API 超时未核验；外部 SemanticKITTI/Panoptic-CUDAL/STU/ShapeNet/CODa 各自条款（CODa/ShapeNet 非商用）；snapshot 6 root+code/ 53 文件/1,821,200B |
| 方法/评测 | 稀疏点云辅助异常（ShapeNet + UT/CODa）+ part/distance 增强 + occupancy-aware insertion + Dijkstra 场景强度迁移 + 距离加权/OHEM OE loss 微调 Mask4Former3D；STU + SemanticKITTI other-vehicle；2×RTX4090 12 epochs ~23h；推理 158.6ms；无实测 |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **任务/数据**：开放集 LiDAR 3D 全景分割（inlier 类+unknown 类，things 带 instance id）；点 `(p∈R^3, intensity)`。STU（Ouster OS1-128 staged anomalies；train 混 SemanticKITTI 00–07/09/10、Panoptic-CUDAL、STU 201/206；val 用 held-out CODa categories；test STU 125/137–153/169 per README）；SemanticKITTI（Velodyne HDL-64E 19 类，train 18 留 other-vehicle 作 anomaly）。辅助异常：ShapeNet CAD + 真实 LiDAR（论文正文 **UT Campus Dataset** OS1-128 mobile robot；repo README/代码用 **CODa small split** `tools/extract_coda_objects.py`、`coda_train/coda_val`——需确认）；OOD 类与 inlier/验证不相交。
- **增强/插入**：part augmentation 随机方向余弦对齐保留 ρ 比例点；distance augmentation 沿质心径向外移并保留与原射线对齐的平移点（ε 容差）；occupancy map 地面投影圆柱 bin（含 road 点且无其他 inlier 类为 free；预计算）；插入失败绕 LiDAR Z 小角度旋转重试；0.5m 内最高 road 点定地面，平移使最低点落地，移除被遮挡扫描点；intensity：按距离选最相似 ID 实例，k=8 kNN 图 + Dijkstra 随机起点顺序迁移并加小噪声。
- **微调/loss**：基座 Mask4Former3D（先在 inlier 上训练）；保留 `L_M4F` + 加权 CE on `s∈[0,1]`（post-hoc OOD score sigmoid，默认 MSP）；类别频率平衡 `1/|I|`、距离因子 α（paper α_min1/α_max2/d_max50m/γ；config min1/max2/linear_end 55m）；OHEM top β=0.3（config min_k512）分别对 OOD/ID；config `weight_contrastive=15.0`；论文 12 epochs、AdamW lr 1e-4、batch 6（3/GPU）on 2×RTX4090 ~23h；**shipped config lr 5e-5/OneCycle max_lr 5e-5、max_epochs 42 从 epoch29 续 12 epochs、linear_end 55m（与论文不一致）**；validation 600 scans 子集（config）。
- **Table I STU**（AUROC/FPR@95/AP/RecallQ/SQ/RQ/UQ/PQ；inlier SQ/RQ/PQ）：MaxEnergy 90.83/51.09/2.88/8.87/82.72/0.52/7.34/0.43（80.1/69.7/60.0）；REL 96.26/21.69/10.17/33.98/83.39/11.64/28.34/9.71（未发布代码）；LiON C3D 96.53/26.41/33.33/50.80/76.66/2.66/38.94/2.04；LiON M4F 97.02/21.45/40.12/52.15/75.89/3.47/44.23/2.63（74.9/65.1/54.9）；LExUS ShapeNet 98.90/0.55/77.31/66.88/76.72/8.10/49.97/6.21（79.1/69.1/58.0）；LExUS UT 99.82/0.13/86.38/71.10/76.80/22.69/54.61/17.43（79.4/69.3/58.4）；**LExUS UT+ShapeNet 99.85/0.08/89.07/77.03/78.98/33.60/60.84/26.54**（79.3/69.3/58.3）。SQ 略降因检测出更多 true positives。
- **Table II SemanticKITTI（AUPRC/AUROC）**：MSP 7.51/72.53；MaxLogit 6.53/69.41；REAL C3D 20.08/84.90；LiON C3D 44.68/92.69；LiON M4F 44.99/95.28；LExUS ShapeNet 47.51/97.32；LExUS UT 48.00/97.55；LExUS UT+ShapeNet 47.94/97.48。
- **Table III scorer 泛化（STU UT）**：MSP 99.82/0.13/86.38/71.10/76.80/22.69/54.61/17.43；MaxEnergy 99.38/0.65/74.51/65.04/75.37/8.54/49.02/6.44；MaxEntropy 98.84/1.18/80.76/64.87/74.89/5.90/48.58/4.42；MaxLogit 99.30/1.21/57.27/66.16/74.64/6.01/49.38/4.48；inlier 基本保持。
- **Table IV 与 LiON 组件对比（ShapeNet/M4F）**：LiON/LiON 97.02/21.45/40.12/52.15/75.89/3.47/44.23/2.63；LExUS pasting+LiON loss 99.50/0.97/75.79/38.41/72.09/4.21/27.69/3.04；LiON pasting+LExUS loss 99.12/4.96/24.01/57.41/77.15/2.13/44.29/1.65；LExUS/LExUS 98.90/0.55/77.31/66.88/76.72/8.10/49.97/6.21。
- **Table V/VI 消融（UT）**：完整 99.82/0.13/86.38/71.10/76.80/22.69/54.61/17.43；无 aug 99.24/0.58/77.52/68.39/75.20/7.66/51.42/5.76；无 occupancy 97.91/5.29/45.63/61.93/75.84/2.44/46.97/1.85；intensity 置零 99.73/0.75/71.08/57.32/75.46/4.34/43.25/3.28；Gaussian intensity 99.20/0.40/79.58/70.75/76.09/12.45/53.83/9.48。Loss：无 dist/无 OHEM 99.44/0.67/81.28/70.56/76.38/6.33/53.66/4.83；γ1.0/OHEM× 99.90/0.22/80.66/70.17/76.51/14.59/53.69/11.16；γ1.5 99.78/0.26/80.85/64.98/73.56/12.24/47.80/9.01；γ2.0 99.73/0.29/80.28/64.04/72.37/8.54/49.02/6.18；β0.7 99.81/0.26/80.87/59.60/73.57/11.29/43.84/8.31；β0.5 99.85/0.22/79.78/65.38/73.72/14.01/48.20/10.33；**β0.3 99.82/0.13/86.38/71.10/76.80/22.69/54.61/17.43**；β0.1 99.27/0.20/85.65/67.08/74.47/16.24/49.95/12.09。
- **Table VII 延迟**：offline occupancy precompute 15.1±1.3ms；train pasting ~84.7ms（load 36.5±7.9/find 22.1±19.0/Dijkstra 26.1±37.0）；network train ~787.2ms（forward 278.2±18.5/loss 89.0±6.9/backward 420.0±44.4）；inference ~158.6ms（forward 158.5±27.1 + MSP 0.12±0.00）。
- **局限**：OE 方法（含 LExUS/LiON）SQ（未知 mask 质量）低于无 OE 基线，可能因更多 true positives，仍待改进；仅 STU/SemanticKITTI 静态 LiDAR；无 CARLA/闭环/相机/规划/实车；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无独立项目页；官方 GitHub vandal-lab/LExUS main commit 273aeff307300e0659281fea53424a7954807e69（2026-12-10T14:22:11Z；4 commits；created 2026-11-06T14:16:51Z；pushed 2026-12-10T14:22:11Z；API 259KB；6 stars/0 forks）；1 release `weights` 3 个 ckpt 未下载；HF 链接 https://huggingface.co/amarinai/LExUS API 超时未核验；snapshot `code/` 53 files/1,821,200B（36 Python/4,880 行；3 shell；5 YAML；CSV 1,596,701B；LICENSE 11,357B + 2 MIT texts；README 5,609B；requirements 360B）；无 weights/data。
2. **许可**：repo Apache-2.0 + bundled MASK4FORMER/STU MIT；paper arXiv nonexclusive-distrib 1.0 + IEEE © 2026 personal-use notice；外部 SemanticKITTI/Panoptic-CUDAL/STU/ShapeNet/CODa 各自条款（README：CODa/ShapeNet 非商用）；torch/MinkowskiEngine/PyTorch3D 等未下载。
3. **CPU-only 审计（2026-12-18）**：36/36 Python AST 通过（本地 Python 3.14.6 parser；目标 3.8/CUDA 11.8/GCC11）；3/3 shell `bash -n`；5/5 YAML safe_load；本地缺 torch/pytorch-lightning/torchmetrics/hydra/omegaconf/MinkowskiEngine/pytorch3d/trimesh/volumentations/loguru/natsort/fire/tensorboard；`eval.common` label bitpack roundtrip PASS、convert_to_builtin_types PASS；无 torch/MinkowskiEngine/PyTorch3D/GPU/数据/checkpoint 运行；无 caches；`test_lexus_contract.py` 通过。
4. **边界**：LiDAR 点云 OOD/未知分割研究（STU/SemanticKITTI），非 CARLA/规划/策略、非 S7 fixed-rig 6V+5radar/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：LiDAR outlier-exposure / 未知物体分割（occupancy-aware insertion + 场景强度迁移 + 距离加权/OHEM）与安全关键 unknown 评测 watchlist；不是部署策略/教师。**
- 可借鉴：稀疏点云 OOD 对象的 part/distance 增强保留射线/密度；occupancy map 避免碰撞/裁切与捷径；按距离选实例 + Dijkstra 强度迁移消除合成/真实 intensity 域差；按类别频率/距离加权 + OHEM 微调 post-hoc 异常分数；STU/SemanticKITTI 多 scorer 泛化评测与 inlier 保持。
- 不可直接用于 S7/S5：仅 LiDAR 点云静态 OOD 分割，无相机/雷达/多传感器融合/规划/闭环；无 CARLA/CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD；依赖 Python 3.8/CUDA 11.8/MinkowskiEngine/PyTorch3D、STU/SemanticKITTI/ShapeNet/CODa 数据与未下载 checkpoints；论文 UT vs repo CODa 数据源差异、lr/dmax config 差异待确认；无本地 GPU 复现；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_lexus_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据）：
- snapshot 根 6 文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`）+ `code/` 53 文件/1,821,200B；无 caches。
- `cpu_check_output.txt` 与实跑 stdout 一致；关键事实/数值/未实测/S7-S5 路线断言通过。
