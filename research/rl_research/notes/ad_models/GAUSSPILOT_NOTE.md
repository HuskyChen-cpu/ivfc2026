# GaussPilot：查询高斯未来的端到端规划（NAVSIM v1 93.9 PDMS / v2 91.3 EPDMS / NavSafe-∞ DS71.92/SR57.71%，3 前视+LiDAR）；无代码/权重、非 CARLA/6V/S5，planner watchlist

更新：2026-12-15  
来源：arXiv **2612.05215v1**（2026-12-03，35 页；cs.RO；paper **CC BY 4.0**；无 venue/录用声明）、论文 PDF、项目页 `https://gausspilot.github.io` 审计。项目页 HTTP 200，仅链接论文 PDF/arXiv、视频、作者主页与 UCLA/NVIDIA/Stanford logo；**未发现 GitHub/HF/代码/权重链接**；无公开 repo/commit/LICENSE/checkpoint；无本地 NAVSIM/NavSafe-∞/GPU/CARLA 运行，结果均为论文/项目页报告（**未实测**）。  
结论先行：GaussPilot 是**用不完美未来预测做稳健规划的端到端框架**：冻结 **GaussianFusion** encoder 从 **3 个前视相机 + LiDAR** 点云提取每帧 1024 个 Gaussian token；**Gaussian Scene Forecaster（GSF，12 层 spatiotemporal Transformer，宽 1152/8 heads/128 track queries）** 从 4 个历史观测（跨 1.5s）预测未来 **8 个 Gaussian 表征（4s 视野）**（训练用 logged future 相机/LiDAR 经同 encoder 的 token 作 teacher；不重建未来图像/occupancy）；**Predictive Trajectory Generator（PTG）** 结合历史+预测 Gaussian 记忆生成 **64 条候选轨迹**（1 nominal + 63 perturbations，可微平面运动学 rollout）；**Latent Simulator Proxy（LSP）** 用 waypoint queries 在 observed+predicted 高斯记忆上做时空 attention，预测官方 NAVSIM PDM 子分数并选出轨迹，同时以 LSP 分数指导 PTG 优化（20 轮 v1/10 轮 v2）。模型 **551.7M 参数**；输入 C+L；评测 64 候选每场景 batch1 ≥11.06 TFLOPs（不含 custom CUDA deformable attention）。结果（论文，未复现）：NAVSIM v1 navtest **93.9 PDMS**（NC 97.9/DAC 98.8/TTC 94.4/Comfort 100/EP 93.4；超 RAP-DINO 93.8、ChainFlow-VLA 93.6、DriveSuprim 93.5、DrivoR 93.1、DriveVLA-W0 93.0、SparseDriveV2/GaussianFusion 92.0）；NAVSIM v2 navtest **91.3 EPDMS**（NC98.1/DAC98.5/DDC99.7/TLC99.8/EP92.7/TTC97.7/LK97.3/HC98.4/EC80.6；超 GeoWorldAD 90.4、SparseDriveV2 90.1、CoWorld-VLA 90.0）；**NavSafe-∞ 闭环**（280 场景/28 类安全事件，3 seeds，新 plan 每 0.5s、10Hz controller 跟踪、周边车 reactive）：**DS 71.92±1.18、SR 57.71±1.79%**（DE203.90/Comfort93.53/TC59.19/VRUC50.83/TV60.00/TI53.33；优于 SparseDriveV2 65.26/48.81、DrivoR 64.74/50.71、GTRS-Dense-V2-99 64.27/49.52、SimWAM 57.53/37.50、AutoVLA 51.05/29.52；人类参考 100/100，Comfort 75.15）。预测误差鲁棒性（定位误差/表征噪声/漏检至 75%/假阳性 3 phantom）：GaussPilot 在所有误差类型与强度下 PDMS 最高，严重扰动 **94.82 vs 89.60**（future-only Gaussian querying），75% 漏检 **95.24 vs 92.13**（BEV 替代）；自然预测质量最差组仍超最强 baseline **1.85/0.79 PDMS**。消融：Full 93.9；w/o GSF（无 Gaussian futures）92.3（−1.6）；w/o prediction-guided training/去 LSP 87.0（−6.9）；Imitation Planner 91.1；GaussianFusion proposals 91.0；LSP-optimized planner 90.9。**审计/边界**：**无代码/权重**；仅 3 前视相机+LiDAR（非 S7 fixed-rig 6V 1600×900+LiDAR/radar）；NAVSIM v1/v2 是 2Hz 开环非反应式（4s horizon/8 poses@0.5s），NavSafe-∞ 是独立 photorealistic 闭环 benchmark（**非 CARLA**；具体 renderer 未核）；551.7M 参数、无公开 latency/3090/训练 GPU 实测；LSP 学到的 reward 在碰撞指标 vs ego progress 间权衡，single future 预测对不确定运动目标/小障碍（cone/<1m）有失效模式；无 S5 work-zone/教师证据；**planner/world-model 规划研究 watchlist，非 S7 部署候选，不改 AlignDrive→SparseDriveV2→HiP-AD 顺序与 SafeDriveVLA fallback**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **GaussPilot: Querying Gaussian Futures for End-to-End Autonomous Driving** |
| arXiv/状态 | **2612.05215v1**（2026-12-03；35 页；cs.RO）；paper **CC BY 4.0**；无 venue/录用声明 |
| 作者/单位 | Rui Song*, Yuhan Zhou*, Tianhui Cai*（UCLA）；Yuxiao Chen, Maximilian Igl（NVIDIA Research）；George Wilfert, Yun Zhang（UCLA）；Wenhao Ding（NVIDIA Research）；Boris Ivanovic†（NVIDIA Research）；Marco Pavone（NVIDIA Research/Stanford）；Jiaqi Ma（UCLA）；* equal contribution，† project lead；项目页 logo/链接确认 UCLA/NVIDIA/Stanford |
| 项目/代码/权重 | 项目页 `https://gausspilot.github.io` HTTP 200，仅论文 PDF/arXiv、视频、作者链接与机构 logo；**未发现 GitHub/HF/code/weights 链接**；无公开 repo commit/tree/LICENSE/checkpoint；无本地运行 |
| 许可 | 论文 CC BY 4.0；无代码/权重许可可审计；依赖 frozen GaussianFusion encoder、NAVSIM v1/v2、NavSafe-∞ 等上游条款；未下载 |

---

## 2. 方法/设置/结果

- **GSF**：冻结 GaussianFusion encoder 处理 3 前视相机图像 + LiDAR 点云；每帧 1024 个 Gaussian token；4 个历史观测间隔 0.5s（1.5s）；GSF 12 层 spatiotemporal Transformer（宽 1152，8 heads，128 auxiliary track queries）预测未来 8 个 Gaussian 表征（4s，当前 ego 系，features+BEV centers/orientations/geometry residual）；训练 teacher token 来自 logged future 传感器帧（仅训练），未来 ego pose 对齐几何；smooth-L1 feature/geometry/track losses（λtrk=0.01，center/shape 权重 0.05/0.1）；GSF 8 epochs Adam lr6.4e-4 batch64；之后冻结；推理时所有候选共享一次 GSF forecast。
- **PTG/LSP**：共享 scene memory = observed+predicted Gaussian tokens + ego token；PTG 3 层 decoder（1 planning query+30 auxiliary agent queries）生成 nominal+63 perturbations（64 候选）并经可微平面运动学 rollout（加速度/路径曲率）；LSP 3 层 decoder，每个候选 8 个未来 poses 作 waypoint queries，对 observed+predicted 高斯记忆做时空 attention（3D 空间偏置+时间编码），预测 PDM 子分数（NC/DAC/TTC/comfort/EP 等）；用官方 NAVSIM PDM scorer 对 nominal+15 perturbations/scene 的分数监督；3 轮 PTG imitation 后 20 轮 v1（10 轮 v2）planner training rounds；AdamW lr 1e-4 LSP/scene embedding、2e-5 PTG，λS=5，λbc=0.8^r；LSP 1 epoch 后指导 PTG，再每轮 2 epochs。
- **规模/数据**：全模型 **551.7M 参数**；64 候选 batch1 评测 ≥11.06 TFLOPs/场景（不含 custom CUDA deformable attention ops）；正文/附录未给出推理延迟或具体训练 GPU 数；NAVSIM navtrain 留出 5% drives，训练用 **99,513 scenes**；评测 **navtest 12,146 scenes**（v1 PDMS devkit 1.1.0；v2 one-stage EPDMS corrected official scorer）；v1/v2 分别训练 planner；NavSafe-∞ [1]：**280 场景/28 类安全事件/3 seeds**，短 log replay 后每 0.5s 请求新 plan，benchmark controller 以 **10Hz** 仿真跟踪选中 plan，可跟随车辆对 ego 做出反应，模拟器从更新后的 ego/actor 状态渲染下一相机视角（基础设施失败 episode 剔除）；**NavSafe-∞ 是独立 photorealistic 闭环 benchmark，不是 CARLA**（具体 renderer/来源未在本轮核）。

**结果（论文，未复现）**：

| 评测（GaussPilot 输入 C+L） | 结果 | 说明 |
|---|---:|---|
| NAVSIM v1 navtest PDMS | **93.9** | NC97.9/DAC98.8/TTC94.4/Comfort100/EP93.4；RAP-DINO 93.8、ChainFlow-VLA 93.6、DriveSuprim 93.5、DrivoR 93.1、DriveVLA-W0 93.0、SparseDriveV2 92.0、GaussianFusion 92.0 |
| NAVSIM v2 navtest EPDMS | **91.3** | NC98.1/DAC98.5/DDC99.7/TLC99.8/EP92.7/TTC97.7/LK97.3/HC98.4/EC80.6；GeoWorldAD 90.4、SparseDriveV2 90.1、CoWorld-VLA 90.0、DriveFuture 89.9 |
| NavSafe-∞ 闭环（3 seeds） | **DS 71.92±1.18 / SR 57.71±1.79%** | DE203.90±5.25/Comfort93.53±1.15/TC59.19±3.17/VRUC50.83±2.89/TV60.00±2.73/TI53.33±6.67；SparseDriveV2 65.26/48.81、DrivoR 64.74/50.71、GTRS-Dense-V2-99 64.27/49.52、SimWAM 57.53/37.50、AutoVLA 51.05/29.52；人类参考 100/100（DE316.52/Comfort75.15） |

- **预测误差鲁棒性**：受控扰动（localization error/representation feature noise/missed detections 至 75% agents 移除/false positives 3 phantom vehicles）下 GaussPilot 在所有误差类型/强度 PDMS 最高；严重扰动 full 94.82 vs future-only 89.60；75% 漏检 95.24 vs BEV-based 92.13；自然预测质量按 token accuracy / critic-region dynamic IoU 分 Best/Good/Fair/Poor 四等份，最差组仍超最强替代 1.85/0.79 PDMS。
- **消融（Table 3）**：Full 93.9；w/o GSF（无 Gaussian futures）92.3（−1.6）；w/o prediction-guided training（去 LSP）87.0（−6.9）；Imitation Planner 91.1（−2.8）；GaussianFusion Proposal 91.0（−2.9）；LSP-Optimized Planner 90.9（−3.0）。
- **失效模式（附录）**：GSF 每场景只预测一个未来，运动目标轨迹不确定时可能丢失（占与运动道路使用者碰撞的 58%）；另一失败组 73% 道路使用者在 t0 仍在当前帧范围外；11 个静态小目标场景（cone/小于 1m 物体）未检测；81% 的 lane departure 仍位于 decoded drivable area 内（一半越界 ≤0.2m）；未来方向为多未来 GSF 与更长距离/更细几何场景记忆。

---

## 3. 代码级/许可/审计

1. **无代码/权重**：arXiv abs/PDF 与项目页均无 GitHub/HF/checkpoint 链接；项目页仅论文/视频/作者/机构链接；无 repo commit/tree/LICENSE；paper CC BY 4.0 不覆盖未发布代码/权重；无法本地复现。
2. **非 S7/S5 部署**：输入为 **3 前视相机 + LiDAR（C+L）**，非 S7 fixed-rig 6V 1600×900 + LiDAR/radar；NAVSIM v1/v2 是 2Hz 开环（8 future poses@0.5s/4s horizon），NavSafe-∞ 每 0.5s plan/10Hz 跟踪但是独立 photorealistic 闭环 benchmark（非 CARLA/Bench2Drive）；无 CARLA 闭环/6V/radar 接口，无 S7 控制/标定集成；模型 551.7M、64 候选 ≥11.06 TFLOPs/场景，未报告 latency/3090 测量；无 S5 work-zone/LEAD 场景语义/教师证据。
3. **限制**：依赖学习到的 LSP reward，在碰撞相关指标与 ego progress 间权衡，固定 reward 可能无法覆盖多目标；单一 future 预测缺陷、小/远障碍检测不足、边界小偏差；输入/评测数据（NAVSIM/NavSafe-∞/GaussianFusion）条款与许可独立；未实测。

---

## 4. 对 S7/S5 的判断

**S7：planner / world-model 规划研究 watchlist，不是 S7 部署候选/非规划器替换。**
- 可借鉴：① 用 observed+predicted Gaussian 共享 scene memory + 轨迹候选 query 的 robust planning 设计（对不完美未来预测的鲁棒性评测：定位误差/漏检/假阳性/预测质量分层）；② NAVSIM v1 93.9 PDMS / v2 91.3 EPDMS / NavSafe-∞ DS71.92/SR57.71% 的强指标；③ 未来预测不需显式 occupancy/RGB 重建，LSP 以 simulator 子分数监督 + 可微优化 PTG 的训练范式。
- 不可直接用于 S7：无代码/权重；3 前视相机+LiDAR 非 fixed-rig 6V；NAVSIM 2Hz/NavSafe-∞ 非 CARLA 闭环，无 6V/LiDAR/radar/10Hz S7 接口；无 3090 延迟数据；无 S5 施工区；**不改变 AlignDrive→SparseDriveV2→HiP-AD 顺序，不改变 SafeDriveVLA 单前视 fallback 定位**。
- **S5**：无 S5 work-zone/LEAD `ActiveScenario`/`InvadingTurn`/`ConstructionObstacle` 语义或教师证据。

---

## 5. CPU-only 校验

`experiments/ad_models/test_gausspilot_contract.py` 已运行通过（读 snapshot/论文/项目页事实，CPU only，无 GPU/CARLA/NAVSIM/NavSafe-∞/权重）：

```text
OK: GaussPilot paper/project-page/license/contract check (CPU only).
  arXiv 2612.05215v1 (2026-12-03, 35 pages, cs.RO; paper CC BY 4.0; no venue; UCLA/NVIDIA/Stanford)
  project page gausspilot.github.io; no GitHub/HF/code/weights link; paper/project-page only
  GSF 12-block predicts 8 future Gaussian frames over 4s from 3 front cameras+LiDAR (4 history obs/1.5s); PTG 64 candidates; LSP scorer; 551.7M
  NAVSIM v1 navtest PDMS 93.9 (NC97.9/DAC98.8/EP93.4); v2 EPDMS 91.3 (EC80.6); C+L input; 99,513 train scenes/12,146 navtest
  NavSafe-inf closed-loop 3 seeds: DS71.92+/-1.18, SR57.71+/-1.79% (best vs SparseDriveV2 65.26/48.81, DrivoR 64.74/50.71, SimWAM 57.53/37.50)
  perturb robustness 94.82 vs 89.60 future-only / 95.24 vs 92.13 BEV @75% missed detection; ablation w/o LSP 87.0, w/o GSF 92.3
  3C+LiDAR not fixed-rig 6V/radar; NAVSIM 2Hz+NavSafe-inf (not CARLA); no code/weights/latency/3090; no S5; planner watchlist
```

事实文件：`repos/ad_models/gausspilot/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.05215v1、35 页、11 作者/三机构、无 venue、paper CC BY 4.0；
- 项目页 HTTP 200 无 GitHub/HF/code/weights 链接，paper/project-page only；
- 方法（GSF/PTG/LSP、frozen GaussianFusion 3 前视+LiDAR、64 候选、551.7M 参数、GSF/planner 训练设置、NAVSIM/NavSafe-∞ 协议）与 NAVSIM v1 93.9/v2 91.3、NavSafe-∞ DS71.92/SR57.71%、鲁棒性/消融/失败模式数字；
- 无代码/权重、非 CARLA/6V/S5、无 S7 部署的边界。

### 没证明

- 代码/权重存在性/可复现性/许可；NAVSIM/NavSafe-∞/GaussianFusion 数据与模型可访问性；训练 GPU/延迟/3090 测量；S7 fixed-rig 6V 或 CARLA 闭环迁移效果；S5 施工区/教师能力；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.05215>
- <https://gausspilot.github.io>
- <https://arxiv.org/pdf/2612.05215>
- `repos/ad_models/gausspilot/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_gausspilot_contract.py`
