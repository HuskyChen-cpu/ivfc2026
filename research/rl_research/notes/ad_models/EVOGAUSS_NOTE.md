# EvoGauss（arXiv 2612.00716v1；Harbin Institute of Technology；camera-LiDAR 感知语义 Gaussian+encoder 特征初始化→递归演化几何/语义+ego waypoint；training-only reliable-neighborhood 局部刚性一致性；Occ3D-nuScenes camera-mask mIoU 33.54%/IoU 57.38% vs SparseWorld-TC-Large* 29.89%/53.52%；planning L2 0.21m/collision 0.14%；9.21 FPS RTX4090/32.4M params/4357MB；paper CC BY 4.0；GitHub EmiyaNing/EvoGauss 无 LICENSE、commit 9e70fb...，curated snapshot 6 root+code/ 103 文件/626,728B，CUDA extensions/权重/数据未运行；S7/S5 camera-LiDAR 4D occupancy/开环规划 watchlist）

更新：2026-12-18  
来源：arXiv **2612.00716v1**（提交 2026-12-01；cs.CV；comments **Under review in a computer vision conference**；无 journal ref；HTML **20 表/20 图**（Tables 1–4 + S1–S16；Figures 1–5 + S1–S15）；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；6 作者 Kanglin Ning、Xingtao Wang、Wenrui Li、Kaiyuan Dong、Yu Gong、Xiaopeng Fan（Harbin Institute of Technology, China；HTML 标 Corresponding author 但未打印邮箱）；论文 HTML 链接 GitHub **https://github.com/EmiyaNing/EvoGauss** main commit **9e70fb995ddfc98c247df720e27803fd87375432**（2026-12-02T06:28:01Z；7 commits；0 releases/0 tags；created 2026-11-19；pushed 2026-12-02；API 38,859KB；12 stars/0 forks；**无 LICENSE 文件 / API license None**）；full checkout 124 files/53,320,951B，curated snapshot 根 6 文件 + `code/` **103 文件/626,728B**（80 Python/12,099 行；18 native CUDA/C++：8 `.cu`/7 `.h`/3 `.cpp`；2 shell；2 MD；requirements 1,369B；排除 21 media/docs 文件/52,694,223B）；无权重/数据下载；无 GPU/CUDA 运行。

结论先行：占用世界模型连接 3D 场景理解与未来预测/规划，但现有方法受两类问题限制：① 感知质量不足导致初始化场景不完整；② 缺少显式局部刚性约束导致预测结构漂移。**EvoGauss** 直接复用 camera–LiDAR 感知（SAGFormer）输出的语义 Gaussians（中心 `μ_i^0`、协方差 `Σ_i^0`、opacity `α_i^0`、17 维正向语义贡献 `s_i^0`）与 encoder features `F_0` 做初始化；输入 **6 相机×4 帧 704×256 + 当前+9 历史 LiDAR 扫描**；固定 Gaussian 数量/协方差/opacity，递归演化 centers/semantic contributions/features：几何细化 `r_i^k`、movable 类（Occ3D classes 2–10）平面位移 `v_i^k`、cls 分支（zero-init residual）；ego query cross-attention+GRU 预测 waypoints 并反馈；未来传感器观测不可见（GT ego 位姿只用于输出对齐，不条件化 decoder/planner；SparseWorld-TC 用 GT 未来 ego 轨迹，EvoGauss 用预测 waypoints）。**training-only local consistency**：按语义类/GT 当前占用/semantic 贡献阈值/同实例边界选固定局部边（actor 端点须同实例同 GT box；static/barriers/traffic cones 用同类局部边），对 pairwise 距离相对 `d̄_ij^0=sg(||μ_i^0−μ_j^0||_2)` 的变化加带 `d_min` 下限的 Huber 惩罚，允许共同平移/旋转，按类归一化/平衡并平均未来步；boxes/邻域只在训练用，推理编码一次后递归预测。训练：4 GPUs、默认 24 epochs、batch 1/GPU、AdamW lr 2e-4 wd 0.01、200 warmup、cosine 0.1×、grad clip 5；主表用 4-GPU epoch-19 ckpt，matched continuation 19,730 training origins，4,219 validation origins；GT sampling/OccMixUp 在 released config 关闭；config `runpy` smoke：6 相机×4 帧 704×256、9 LiDAR history、future_steps 6@0.5s、grid 0.4m、pc_range [-40,-40,-1,40,40,5.4]、batch 1。结果（论文 HTML v1，**未实测**）：**Occ3D-nuScenes camera-mask (CM=Y) EvoGauss mIoU 37.91/33.25/29.47→33.54%，geometric IoU 62.72/57.30/52.11→57.38%，9.21 FPS RTX4090**，超 SparseWorld-TC-Large*（32.76/29.62/27.28→29.89 / 55.28/53.56/51.71→53.52 / 2.08 FPS）+3.65/+3.86 点；无 mask EvoGauss 28.45/25.27/22.74→25.49 / 46.49/43.04/39.72→43.08；camera-only SparseWorld 13.20/22.03、I2-World-STC 18.97/28.77、DOME-F 18.25/28.84、DTT 19.60/36.11、COME 22.26/44.07、GEM 13.60/23.82、GEM LiDAR-init 15.87/28.64。**Open-loop planning**：EvoGauss† L2 0.17/0.20/0.24→**0.21m**、collision 0.06/0.13/0.24→**0.14%** vs SparseWorld† 0.27/0.29%、GEM† 0.27/0.16%、PreWorld† 0.31/0.53%、SparseWorld 0.97/0.95%、UniAD 1.03/0.31%。**Branch ablation**（epoch-4，150 states）：none 27.38/24.27/21.72、reg 27.65/24.46/21.84、vel 28.34/24.95/22.17、reg+vel 28.51/25.12/22.27、cls 26.70/23.37/20.78、reg+cls 27.18/23.94/21.30、vel+cls 28.49/25.00/22.21、full 28.94/25.63/22.92；3s 去 reg/vel/cls −0.71/−1.62/−0.65，vel–cls 交互 +1.09。**Local consistency matched**：future avg **25.7300→26.4105（+0.6805）**（0s 33.86→34.31、0.5s 29.72→30.74、1s 27.80→28.58、1.5s 26.13→26.87、2s 24.98→25.39、2.5s 23.44→24.06、3s 22.31→22.82），但 planning L2 3s 0.243822→0.244120、avg **0.205362→0.205628m（+0.000266m，无改善）**。效率：~30.089M perception + 0.437M world-decoder params，峰值显存 4357MB。局限：局部距离保持不直接保持 rendered semantic occupancy；固定 Gaussians 不为未来新进入区域建 support（3s 静态类约 19–22% GT voxels 来自源体积外，GT-to-free 93–96% 两臂均同）；static 类增益有限；planning L2 未改善；依赖 perception 初始化；仅 Occ3D-nuScenes 离线开环，无 CARLA/闭环/实车；**未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **EvoGauss: A Multimodal Structured Gaussian Evolution World Model For Occupancy Forecasting and Planning** |
| arXiv/状态 | **2612.00716v1**（2026-12-01；cs.CV；comments Under review in a computer vision conference；无 journal ref；HTML **20 表/20 图**（Tables 1–4 + S1–S16；Figures 1–5 + S1–S15）；paper **CC BY 4.0**；PDF 未下载） |
| 作者/单位 | Kanglin Ning、Xingtao Wang、Wenrui Li、Kaiyuan Dong、Yu Gong、Xiaopeng Fan — Harbin Institute of Technology, China；HTML 标 Corresponding author 未打印邮箱 |
| 项目/代码/许可 | 论文链接 GitHub https://github.com/EmiyaNing/EvoGauss；main commit 9e70fb995ddfc98c247df720e27803fd87375432（7 commits/0 releases/0 tags；12 stars/0 forks；API 38,859KB；**无 LICENSE/API None**）；curated snapshot 6 root+code/ 103 文件/626,728B（80 Python/12,099 行；18 native CUDA/C++）；full checkout 124 文件/53,320,951B（排除 21 media/docs/52,694,223B）；无权重/数据；paper CC BY 4.0；外部 GaussianFormer/SparseWorld/SAGFormer/OpenMMLab/torch/spconv/nuScenes/Occ3D 各自条款；无 GPU/CUDA 运行 |
| 方法/评测 | SAGFormer camera-LiDAR 语义 Gaussians+features 初始化；6 相机×4 帧 704×256 + 9 历史 LiDAR；递归更新 reg/vel/cls + ego GRU/waypoints；training-only reliable-neighborhood local consistency；6 future steps@0.5s、grid 0.4m、pc_range ±40m；4 GPUs/24 epochs；Occ3D-nuScenes 4,219 val origins；无实测 |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Diagnosis**：target-time perception 3s full-space mIoU 17.92% vs forecast 11.50%；fast-object structural drift 1s 0.822m→3s 2.600m；shape-preserving reference 3s GT IoU 34.88% vs aligned forecast 17.06%（+17.83 点）。
- **Init/evolution**：SAGFormer 语义 Gaussians（`μ,Σ,α,s∈R_+^17`）+ features；输入 6 相机×4 帧 704×256 + LiDAR 当前+9 历史；固定 count/Σ/α，更新 centers/semantic/features；SparseWorld residual 分解：几何细化 `r_i^k`、movable（Occ3D 2–10）平面位移 `v_i^k`、语义 cls；ego cross-attention+GRU waypoint 反馈；GT ego 位姿仅输出对齐。
- **Local consistency**：固定边 E_c（同语义类、邻近、中心标签/当前 GT occupancy 一致、语义贡献阈值；actor 同实例同 GT box；static/barriers/cones 同类局部边）；`d̄=sg(||μ_i^0−μ_j^0||)`、reliability/distance 权重 stop-gradient 且 rollout 固定；Huber 惩罚相对距离变化（`d_min` 下限）；类归一化/平衡+平均未来步；允许共同平移/旋转；仅训练；boxes/邻域 loss-only。
- **Training/eval**：`L_base`=current/future occupancy+waypoint+geometric residual regularization+local consistency；matched continuation 19,730 origins（同权重/优化器/样本序/augment）；主表 epoch-19 ckpt；4 GPUs、24 epochs、batch 1/GPU、AdamW 2e-4/wd .01、200 warmup、cosine 0.1×、grad clip 5；released config 关 GT sampling/OccMixUp；Occ3D-nuScenes camera mask/unmasked，4,219 origins；150 source states 用于 branch ablation。
- **Table 1**：CM=Y EvoGauss mIoU 37.91/33.25/29.47→33.54，geometric IoU 62.72/57.30/52.11→57.38，FPS 9.21；SparseWorld-TC-Large* 32.76/29.62/27.28→29.89 / 55.28/53.56/51.71→53.52 / 2.08 FPS。CM=N EvoGauss 28.45/25.27/22.74→25.49 / 46.49/43.04/39.72→43.08；SparseWorld 13.20/22.03；I2-World-STC 18.97/28.77；DOME-F 18.25/28.84；DTT 19.60/36.11；COME 22.26/44.07；GEM 13.60/23.82；GEM LiDAR-init 15.87/28.64。
- **Table 2**：EvoGauss† L2 0.17/0.20/0.24→0.21m，collision 0.06/0.13/0.24→0.14%；SparseWorld† 0.27/0.29%；GEM† 0.27/0.16%；PreWorld† 0.31/0.53%；SparseWorld 0.97/0.95%；OccWorld-D 1.40/0.87%；OccNet 2.14/0.72%；PreWorld 1.30/1.27%；OccLLaMA-F† 1.20/0.70%；UniAD 1.03/0.31%。
- **Table 3**：none 27.38/24.27/21.72；reg 27.65/24.46/21.84；vel 28.34/24.95/22.17；reg+vel 28.51/25.12/22.27；cls 26.70/23.37/20.78；reg+cls 27.18/23.94/21.30；vel+cls 28.49/25.00/22.21；full 28.94/25.63/22.92；3s 去 reg/vel/cls −0.71/−1.62/−0.65，vel–cls +1.09；cls 单独低于 persistence。
- **Table 4**：future avg mIoU 25.7300→26.4105（+0.6805）；0s 33.86→34.31、0.5s 29.72→30.74、1s 27.80→28.58、1.5s 26.13→26.87、2s 24.98→25.39、2.5s 23.44→24.06、3s 22.31→22.82；planning L2 3s 0.243822→0.244120、avg 0.205362→0.205628（+0.000266m，无改善）。
- **效率/配置**：9.21 FPS RTX4090；~30.089M perception + 0.437M world-decoder params；峰值 4357MB；4 GPUs 默认 24 epochs；config `input_shape (704,256)`、6 cameras、4 frames、9 LiDAR history、6 future steps、grid 0.4m、pc_range [-40,-40,-1,40,40,5.4]、batch 1。
- **局限**：local consistency 不直接保持 rendered semantic occupancy；fixed Gaussians 不能创建新进入区域 support（3s static 约 19–22% GT voxels 来自源体积外，GT-to-free 93–96% 两臂均同）；static 增益有限；planning L2 未改善；依赖 perception；无 CARLA/闭环/实车；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：论文链接官方 GitHub EmiyaNing/EvoGauss main commit 9e70fb995ddfc98c247df720e27803fd87375432（2026-12-02；7 commits；0 releases/0 tags；created 2026-11-19；pushed 2026-12-02；API 38,859KB；12 stars/0 forks）；full checkout 124 文件/53,320,951B；curated snapshot 根 6 文件 + `code/` 103 文件/626,728B（80 Python/12,099 行；18 native CUDA/C++ 8 `.cu`/7 `.h`/3 `.cpp`；2 shell；2 MD；requirements 1,369B）；排除 21 media/docs 文件/52,694,223B；无 weights/checkpoints/data；README 引用 `ckpts/img_voxel_react_occ3d_fast_v5_lidar10f_img4f.pth`（SHA-256 `f2cf67421965a5276e47c56a48b318cc6094ac0542ceae410ef86135cbe511d7`）未下载；无独立项目页。
2. **许可**：paper **CC BY 4.0**；repo **无 LICENSE 文件 / API None**；外部 GaussianFormer/SparseWorld/SAGFormer/React/OpenMMLab/mmcv/mmdet3d/spconv/torch/nuScenes/Occ3D/AD-MLP/ST-P3/OccWorld 各自条款未下载；权重/数据未下载。
3. **CPU-only 审计（2026-12-18）**：80/80 Python AST 通过（本地 Python 3.14.6 parser；目标 Python 3.8.20/PyTorch 2.0.0+cu118/CUDA 11.8/cuDNN 8.7/RTX4090/4 GPUs）；2/2 shell `bash -n`；15 pinned requirements；本地缺 torch/torchvision/mmengine/mmcv/mmseg/mmdet/mmdet3d/spconv/timm/pyquaternion/tensorboard/ninja；18 native CUDA/C++ 未编译/运行；config `runpy` smoke PASS；无 GPU/数据/权重运行；无 caches；`test_evogauss_contract.py` 通过。
4. **边界**：camera-LiDAR 4D occupancy forecasting + open-loop planning（Occ3D-nuScenes 离线），非 CARLA/闭环/策略、非 S7 fixed-rig6V+5radar/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：camera–LiDAR semantic Gaussian 4D occupancy 预测、局部刚性一致性、开环规划效率 watchlist；不是部署策略/教师。**
- 可借鉴：perception 语义 Gaussians+encoder features 初始化世界模型；固定 Gaussian 数量/协方差/opacity 下演化中心/语义，reg/vel/cls 分支 + ego waypoint 反馈；training-only reliable-neighborhood pairwise-distance consistency 允许共同平移/旋转；camera mask/unmasked 双协议、branch intervention/matched continuation 消融；9.21 FPS/4357MB/32.4M params。
- 不可直接用于 S7/S5：仅 camera-LiDAR Occ3D-nuScenes 离线 4D occupancy + 开环 planning，非 CARLA 闭环策略/教师；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V+5radar/S5/LEAD；依赖 CUDA11.8/PyTorch2.0/mmcv/mmdet3d/spconv/native extensions 与 4 GPUs；repo 无 LICENSE、权重/数据未下载；planning L2 未因局部一致性改善，static/新区域 support 限制；无本地 GPU 复现；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_evogauss_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据）：
- snapshot 根 6 文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`）+ `code/` 103 文件/626,728B；无 caches。
- `cpu_check_output.txt` 与实跑 stdout 一致；关键事实/数值/未实测/S7-S5 路线断言通过。
