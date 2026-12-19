# RayLift / Beyond Rank-One Lifting for 3D Occupancy Prediction（arXiv 2612.26376v1；Seoul National University/Hanyang University/Sequor Robotics；camera-only 3D semantic occupancy：标量 LSS lifting rank-1 秩坍缩分析 + 多特征头 per-ray lifting + geometry-conditioned optimal-transport routing + causal ray-radial convolution CRRC + visibility-conditioned temporal fusion；Occ3D-nuScenes 45.4 RayIoU/39.2 mIoU/5.2 FPS，SurroundOcc 35.5 IoU，Occ3D-Waymo 36.58 mIoU；9 表/6 图，paper arXiv nonexclusive-distrib 1.0；无公开代码/权重/数据，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 相机占用感知表示 watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.26376v1**（提交 2026-12-16；cs.CV 主类+cs.LG+cs.RO；无 comments/journal ref；HTML **9 表/6 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；5 作者 Hongjung Lee、Jaewon Lee、Jihong Park、Jeongwoo Oh、Songhwai Oh（Seoul National University；Hanyang University；Sequor Robotics；HTML 无邮箱；含 LLM usage statement 用 OpenAI ChatGPT/Codex 协助写作/分析代码/示意图）；无项目/代码/权重/数据 URL（外链仅 arXiv feedback/LaTeXML）；2026-12-19 GitHub 精确标题/RayLift occupancy 搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无权重/数据下载。

结论先行：论文针对**相机-only 3D 语义占用预测**中 Lift-Splat-Shoot 标量 lifting 的**秩坍缩（rank-one）障碍**：同一条相机射线上前景与遮挡物可能类别不同，但标量加权只给每射线特征矩阵 rank≤1，若射线内变化不足就需周围射线补足上下文。**RayLift** 用三部分放松该限制：① **MFL（Multi-Feature Lifting）** 每射线 G=8 特征头 + **geometry-conditioned optimal transport（Sinkhorn n_sink=5、τ=1.0）** 路由得到随深度变化的特征混合，再 voxel aggregation，并加 frustum-level supervision；② **CRRC（causal ray-radial convolution）** 极坐标网格（180 azimuth bins）+ 因果近到远径向传播（kernel 5、dilation 2）+ 极坐标→笛卡尔重采样（可学习残差 α 零初始化），插在 3D backbone 第 2/3 阶段后；③ **visibility-conditioned temporal fusion**（voxel visibility pooling、梯度截断、temporal warping）利用历史帧推断遮挡区域。实现基于 **ALOcc** 框架（ResNet-50+FPN、stereo geometry branch、704×256、16 帧时序）；AdamW lr 2e-4/wd 0.01、batch 16 on 8×A100、EMA 0.999、12 epochs（SurroundOcc 24）。结果（论文 HTML v1，**未实测**）：Occ3D-nuScenes 无 camera-visible-mask：RayLift **39.2 mIoU / 45.4 RayIoU / 39.6 RayIoU_1m / 46.4 2m / 50.2 4m / 5.2 FPS** vs ALOcc 38.0/43.7/37.8/44.7/48.8/6.0 FPS（OPUS 36.2/41.2/…/7.2 FPS；Panoptic-FlashOcc 35.6 FPS）；camera-visible-mask mIoU^m 46.2 vs 45.5；SurroundOcc IoU **35.5**/mIoU 24.3 vs ALOcc 34.7/24.0；Occ3D-Waymo mIoU **36.58** vs ALOcc 30.03（+6.5）；消融：scalar 43.9 → +MFL 44.8 / +CRRC 44.4 / 两者 45.4；OT routing effective rank 3.44（s2/s1 0.423）vs shared/independent softmax 44.2（rank 1.00/2.21）。局限：无 Limitations 节；5.2 FPS 比 ALOcc 6.0 慢且远慢于 FlashOcc 类 35.6 FPS；仅相机占用基准，无 LiDAR/radar/规划/控制/CARLA；无代码/权重/数据；**S7/S5 相机 3D 占用感知 watchlist；非策略/教师；不改 S7/S5 路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **RayLift: Beyond Rank-One Lifting for 3D Occupancy Prediction** |
| arXiv/状态 | **2612.26376v1**（2026-12-16；cs.CV+cs.LG+cs.RO；无 comments/journal ref；HTML 9 表/6 图；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Hongjung Lee、Jaewon Lee、Jihong Park、Jeongwoo Oh、Songhwai Oh — Seoul National University/Hanyang University/Sequor Robotics；HTML 无邮箱；LLM usage statement |
| 项目/代码/许可 | 无项目/代码/权重/数据 URL；GitHub 搜索 0；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0；无 repo/LICENSE |
| 方法/评测 | MFL(8 heads+OT Sinkhorn) + CRRC + visibility-conditioned temporal fusion；ALOcc 框架；Occ3D-nuScenes/SurroundOcc/Occ3D-Waymo；RayIoU/mIoU；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Analysis**：标量 LSS lifting 每条射线特征矩阵 rank≤1；推导 rank-collapse obstruction 与跨射线上下文条件；冻结 lifted feature semantic probes 检验不同类别沿射线分离。
- **RayLift**：MFL（G=8 头、D=88 bins [1,45) m、OT Sinkhorn n_sink=5/τ=1.0、frustum supervision）；CRRC（180 azimuth、kernel 5、dilation 2、因果径向聚合、polar→Cartesian、stage 2/3 后）；visibility-conditioned temporal fusion（16 帧）。
- **Benchmarks**：Occ3D-nuScenes（700/150 场景，200×200×16 0.4 m；6 相机 704×256；无 camera-visible-mask 主结果）；SurroundOcc（6 相机 1600×896、D=118、0.5 m、8 heads、无时序/可见性融合）；Occ3D-Waymo（5 相机 960×640、D=114、0.4 m、4 heads、14 类）。
- **Results**：nuScenes RayLift **39.2/45.4/39.6/46.4/50.2，5.2 FPS** vs ALOcc 38.0/43.7/37.8/44.7/48.8/6.0；mask-supervised 46.2 vs 45.5；SurroundOcc 35.5 IoU/24.3 mIoU vs 34.7/24.0；Waymo 36.58 vs 30.03（+6.5）；消融 MFL/CRRC 43.9→44.8/44.4→45.4；OT effective rank 3.44 vs 1.00/2.21；probe MLP Far 48.97 vs 42.65。
- **局限**：5.2 FPS 慢于 ALOcc/FlashOcc；仅相机占用基准；无代码/权重/数据；无 CARLA/规划/控制；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 repo/项目页；abs/HTML 无自有代码/权重/数据 URL；GitHub 精确标题搜索 total_count 0；snapshot 4 metadata files。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无 repo/LICENSE；外部 nuScenes/Occ3D/SurroundOcc/Waymo/ALOcc 未下载。
3. **CPU-only 审计（2026-12-19）**：abs/HTML 9 表/6 图；无代码可执行；无 nuScenes/Occ3D/SurroundOcc/Waymo/ALOcc/CARLA/PyTorch/GPU/CUDA 运行；无 caches；`test_raylift_occupancy_contract.py` 通过。
4. **边界**：仅相机 3D 语义占用感知；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：相机 3D 占用表示/遮挡推理 watchlist；不是策略/教师。**
- 可借鉴：射线 rank-1 限制分析；每射线多特征头 + OT 路由；因果 ray-radial 聚合；visibility-conditioned temporal fusion；RayIoU/effective-rank/semantic-probe 诊断；显示相机-only occupancy 在遮挡类别的增益。
- 不可直接用于 S7/S5：仅 nuScenes/Waymo/Occ3D/SurroundOcc 相机占用基准，无规划/控制/CARLA 闭环；需 8×A100 训练、5.2 FPS（A100 FP32）；无代码/权重/数据；无 fixed-rig6V/LiDAR/radar/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_raylift_occupancy_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`；无 caches。
- 关键事实、表 1/2/3/4/7/8/9 结果、无代码审计、arXiv nonexclusive 许可、未实测、路线断言通过。
