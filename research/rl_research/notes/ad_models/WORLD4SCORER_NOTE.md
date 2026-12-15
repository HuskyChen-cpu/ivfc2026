# World4Scorer：轨迹条件 JEPA scorer，NAVSIM-v1 94.0 PDMS / v2 93.0 EPDMS，B2D 旧 220 适配 DS 73.27（watchlist）

更新：2026-12-15  
来源：arXiv **2609.36438v1**（2026-09-29，28 页）、论文 PDF/abs、GitHub `World4Scorer/World4Scorer` commit `1014600b` snapshot（含 Bench2Drive agent/model_config/route_target/eval scripts）、DrivoR/NAVSIM 代码片段。只读/CPU；未下载权重、未跑 CARLA/GPU/模型。  
结论先行：World4Scorer 是建立在 **DrivoR** 之上的 generate-and-select 规划器：4 相机 DINOv2 ViT-S/14 LoRA 编码场景 → 生成 64 条 8×3 轨迹（0.5s×8=4s）→ **共享 4 层 trajectory-conditioned JEPA predictor** 给每个候选一个状态并由 score heads 读出 NC/DAC/EP/TTC/comfort 分数；训练使用 **模拟器 outcome labels** 监督所有候选（含 CLOVER 16 bank candidates）+ **执行轨迹的 DINOv2 前视 2s 未来 embedding** 锚定真实场景演化；推理不需未来观测/模拟器。NAVSIM-v1 12,146 navtest 场景 **PDMS 94.0**、NAVSIM-v2 **EPDMS 91.4→93.0（inertial re-ranking）**；35.52M 参数，A100 fp32 单前向 106.5ms、A30 batch32 2.6fps/14GiB。Bench2Drive 适配版（官方 1000-clip 子集、**4 相机 1600×900 FOV70/110**、CARLA `hero_actor` 真值 ego state、20m route point、route re-ranking/command retention/creep、0.5s replan PID、**旧 220 `bench2drive220.xml`**）报告 **DS 73.27 / SR 46.36%**，但论文明确是 adapted system、输入未与已发表基线匹配。许可上 **paper CC BY-NC-ND 4.0 vs code Apache-2.0**、`setup.py` classifier Free-for-noncommercial 与 apache-2.0 冲突、HF `pei2333/World4Scorer` 权重未核/未下载；非 fixed-rig 6V、非 S7 可部署；强方法/训练参考 watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **World4Scorer: Outcome-Grounded World Modeling for Autonomous Driving** |
| arXiv / 会议 | **2609.36438v1**（2026-09-29，28 页，14 图 13 表）；arXiv preprint（无 venue/acceptance 信息）；**paper license CC BY-NC-ND 4.0** |
| 作者/单位 | Jieyuan Pei, Meiyi Lu, Sining Ang, Yubo Zhao, Zhangyi Hu, Mingwei Xu, Haokai Ding, Wei Li, Zihan You, Jianwei Zheng, Li Yu, Yifeng Pan, Ji Tao, Rongjunchen Zhang, Yan Wang；清华 AIR、HiThink、HKUST(GZ)、USTC、SMBU、浙大、华盛顿大学、MBZUAI、浙江工业大学、东南大学、长安汽车 |
| 代码 | `World4Scorer/World4Scorer`，根 **Apache-2.0**（LICENSE+NOTICE），commit `1014600b0c007fc05908f3d6799d6a0642d6fd7c`（2026-12-10T02:46:13Z），repo ~107.9 MB/20 stars；基于 DrivoR commit `f026654`、NAVSIM devkit v1.1、nuPlan-devkit、Bench2Drive、LeWM；含 NAVSIM agent/训练评估脚本、inertial reranking、Bench2Drive agent/train/eval、OGBench-Cube head；**CLOVER candidate bank 未再分发** |
| 权重 | HF **`pei2333/World4Scorer`**：`weights/w4s_navsim_ep23.ckpt`（35.5M）、`weights/w4s_b2d_route_tp_ep14.ckpt`、`weights/w4s_b2d_route_blind_ep14.ckpt`、`weights/realized_future_emb_navtrain_f7_camf0.pt`、OGBench `head.pt` + DINOv2 ViT-S/14；README 提供 SHA256；**未下载/未核 HF license**（HF API 超时） |
| 许可冲突 | paper **CC BY-NC-ND 4.0**；repo 根 Apache-2.0；`setup.py` classifier `License :: Free for non-commercial use` 与 `license="apache-2.0"` 冲突（继承 NAVSIM 元数据）；论文 PDF 仍写 “We will release the code upon publication”，但 repo 2026-12-10 已放代码/权重链接（措辞 stale） |

---

## 2. 方法

- **DrivoR generate-and-select 骨架**：4 相机 `cam_f0, cam_l0, cam_r0, cam_b0`（无 LiDAR）；DINOv2 ViT-S/14 reg4 + LoRA rank32 图像编码；图像输入 **1148×672 配置 (W,H) = H×W 672×1148**；生成器输出 **64 条候选 × 8 poses @0.5s（4s，ego 系 x,y,heading）**；NAVSIM-v1 选择权重 `(NC,DAC,DDC,TTC,EP,comfort)=(1,1,0,5,5,2)`，v2 为 `(10,13,6,14,15,2.1)`。
- **World4Scorer scorer**：action encoder 把每个候选轨迹编码为 query，共享 **4 层 predictor（width 256, FFN 1024）** 与场景 tokens cross-attention，每个候选得到 state；score heads 读出各子分；生成器 winner-take-all 模仿 + outcome supervision。
- **Outcome-grounded 监督**：模拟器标签监督所有生成候选 + 16 个来自 **CLOVER bank** 的候选（bank 不随 repo 分发，需从 CLOVER 转换）；候选池 outcome labels 与 `(x,y,heading)`、PDM 子分。**Realized-future anchor**：executed query 的 visual readout 预测冻结 DINOv2 前视相机 **2s 后 embedding**（384-d 预计算目标）；future loss 权重 1、bank weight 0.5，已去掉 current-frame 目标的对比。
- **Inertial re-ranking（NAVSIM-v2）**：用前一帧已选 plan 与当前候选的 LQR rollouts 计算兼容性 `c∈{0,1}`（加速度/jerk/yaw 的 RMS 阈值），log-domain penalty `Ψ=log(0.01+0.99 c)`，`λ=1`；首帧只用 learned score；在固定候选/权重下 **EPDMS 91.4→93.0（+1.6）**、EC 77.0→92.8、EP 几乎不变 90.0→89.8；CPU 64 候选 125.4ms。
- **训练（NAVSIM）**：103,288 examples；25 epochs；4×80GB A800/A100 ~40h；batch 64、peak lr 2e-4、10% warmup + cosine；主 checkpoint epoch 23 seed 3；35,520,926 参数。
- **推理**：单次 A100 fp32 batch1 **106.5 ms**（TF32 75.6 ms、fp16 23 ms）；349.9 GFLOPs（含 attention 927.1）；A30 24GB batch32 2.6 fps、14 GiB peak、全 test split ~1.3h（vision encoder 主导）。

---

## 3. Bench2Drive 适配与代码级发现

| 项 | 事实 |
|---|---|
| 环境/数据 | **CARLA 0.9.15** + Bench2Drive checkout + 官方 **1000-clip Bench2Drive-base** 数据集；`run_b2d_eval.sh` 传 `$BENCH2DRIVE_ROOT/leaderboard/data/bench2drive220.xml` → **旧 B2D 220 XML，不是 0.0.4 val** |
| 相机 rig | **4 相机 1600×900**（不是 6V）：`rgb_front`(x0.80,y0,z1.60,yaw0,FOV70)、`rgb_back`(x−2.0,y0,z1.60,yaw180,FOV110)、`rgb_front_left`(x0.27,y−0.55,z1.60,yaw−55,FOV70)、`rgb_front_right`(x0.27,y+0.55,z1.60,yaw55,FOV70)；无 LiDAR/radar；BGR→RGB `[:, :, [2,1,0]]`，bicubic resize 到 H×W 672×1148，ImageNet norm |
| Ego/route 输入 | 直接用 CARLA `hero_actor` 真值 pose/velocity/acceleration（非 GNSS/IMU）+ route polyline；在 11 维 ego_status 后加入 **20m 前方 route target point (forward,lateral, lateral+left)** 2 维（13 维）；从 route-blind checkpoint 加两列零初始化 warm-start 训练 15 epochs lr 7.5e-5 24 clips/GPU |
| 训练标签 | outcome labels 由 logged agent boxes + drivable raster + trajectory vocabulary 计算（B2D 不用 CLOVER bank）；future loss weight 0.1、梯度 scale 0.05；route-blind + route-point 各 15 epochs |
| 部署规则 | ① **route re-ranking**：候选与 30m 内 route polyline 的 agreement `exp(-mean dist/4)`（后向 waypoint 加权）标准化后加 `4σ`；② **command retention**：route node 只在 ego 通过后退还（不是 15m 内提前丢）；③ **creep**：静止 >12s 给 throttle 0.4 持续 60 ticks，冷却 40 ticks；④ **每 0.5s（10 ticks @20Hz）replan**，PID 每 tick 跟踪 8×3 选中轨迹，返回低层 `carla.VehicleControl`（非轨迹服务输出） |
| 结果 | 旧 220 **DS 73.27 / SR 46.36%**（README/论文 §4.2；论文 Table 3 只列 DS，未列 SR）；论文明确 adapted system、published baselines 输入未 matched；§E.5 说明 Ego pose/vel/acc 来自 CARLA，参考 baseline 从 GNSS/IMU 估；对 8 条 route 有 4000m/2000m map-loading workaround |
| 局限 | 单 seed/adapted 系统、旧 220 非 0.0.4、4V 非 6V、低层 PID/部署规则、无 B2D 0.0.4/S5 work-zone；权重 HF 未核；paper CC BY-NC-ND vs code Apache；训练需 4 GPU + CARLA 0.9.15 生成 drivable sidecar |

---

## 4. 结果

| Benchmark | 结果 |
|---|---|
| NAVSIM-v1 navtest（12,146 scenes） | **PDMS 94.0**（对比 DrivoR 93.7、Drive-JEPA 93.7、ExploreVLA 90.4、DriveVLA-W0 90.2、DiffusionDrive 88.1） |
| NAVSIM-v2 navtest | **EPDMS 91.4**；`+ inertial re-ranking` **93.0**（对比 DrivoR 90.7、Drive-JEPA 90.8、DriveVLA-W0 86.1） |
| 消融 | PDMS 93.01（无 realized future）→ **93.96**（+realized future）；outcome 标签置换维度 acc 64.2%→55.6%→51.5%；inertial rerank EC 77.0→92.8、EP 90.0→89.8、+1.6 EPDMS |
| Bench2Drive 旧 220 适配 | **DS 73.27 / SR 46.36%**（README；SR 46.36% ≈102/220；paper Table 3 DS only）；对照 SafeDrive 66.77、ReCogDrive 71.36、Drive-JEPA 64.52、DriveAdapter 64.22、ThinkTwice 62.44、VAD 42.35；**adapted-system 不可与 matched-input B2D 表混排** |
| 运行/参数量 | 35.52M 参数；A100 fp32 106.5ms/单前向；A30 24GB batch32 2.6fps、14GiB；无 3090 实测 |

---

## 5. 对 S7/S5 的判断

**S7：强方法/训练参考 watchlist，不是 6V 可部署候选。**

- 只用 **4 相机** 1600×900 FOV70/110，不是 fixed-rig S7 6V；模型输入 4 路 672×1148；无 LiDAR/radar；
- B2D agent 依赖 CARLA `hero_actor` 真值 pose/vel/acc、20m route point、route re-ranking/command retention/creep、0.5s replan PID 低层控制；这是 adapted-system，不是 S7 service/6×2 轨迹接口；
- B2D 结果只在 **旧 220 XML**、官方 1000-clip 训练、非 0.0.4 val；与 S7 0.0.4 口径不可混；
- NAVSIM 路径是 4V 无 LiDAR（672×1148）DINOv2-LoRA + 64 候选 scorer；A100 fp32 106.5ms、A30 24GB batch32 2.6fps/14GiB；3090 单帧延迟未测但显存 <14GiB；对 S7 10Hz 需优化/量化，未验证；
- **许可**：paper **CC BY-NC-ND 4.0** vs code Apache-2.0，`setup.py` classifier Free-for-noncommercial vs apache-2.0，HF 权重未核，CLOVER bank 未再分发；复用前需澄清；不适合直接进提交镜像；
- 可借鉴：**trajectory-conditioned JEPA predictor + 模拟器 outcome labels 监督所有候选 + realized-future DINOv2 锚定 + inertial re-ranking** 训练/评分方法；不替代 AlignDrive/SparseDriveV2/HiP-AD。

**S5：方法参考。**

- Outcome-grounded candidate scoring / simulator-label 训练 / 未来 embedding anchor 可用于 S5 候选轨迹选择/安全性打分（需 PDM/场景语义适配）；
- 无 work-zone/S5 评测，无本地 CARLA/GPU；不改变 S5 LEAD/PDM-Lite 路线。

---

## 6. CPU-only 校验

`test_world4scorer_contract.py` 已运行通过（读 snapshot + 源码/配置/许可事实，CPU only）：

```text
OK: World4Scorer paper/code/license/contract check (CPU only).
  arXiv 2609.36438v1 (CC BY-NC-ND 4.0); repo Apache-2.0 commit 1014600b; setup classifier conflict; HF weights unverified
  NAVSIM-v1 PDMS 94.0 / v2 EPDMS 91.4 -> 93.0 inertial reranking; 35.52M params; A100 fp32 106.5ms
  4-cam 1600x900 FOV70/110 B2D agent old-220 DS 73.27/SR 46.36%; hero_actor ground truth + 20m route point
  route re-ranking/command retention/creep; replan 0.5s PID; 4 cams not 6V; paper CC BY-NC-ND vs code Apache
  no local weights/GPU/CARLA; not S7 fixed-rig deployable; method watchlist
```

事实文件：`repos/ad_models/world4scorer/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2609.36438v1、CC BY-NC-ND 4.0、作者/单位、28 页/无 venue；
- repo commit `1014600b`、Apache-2.0、`setup.py` classifier 冲突、基于 DrivoR/NAVSIM/nuPlan/LeWM、代码/权重/CLOVER 分发状态；
- 模型 35.52M 参数、4 相机 672×1148、64 候选 8×3@0.5s 4s、selection weights、inertial re-ranking 公式/耗时、A100/A30 延迟/显存、NAVSIM 94.0/91.4/93.0 与消融；
- B2D agent 4 相机 1600×900 FOV70/110、router 20m target、hero_actor 真值、route re-ranking/command retention/creep、0.5s replan PID、旧 `bench2drive220.xml`、DS 73.27/SR 46.36、15 epochs 训练；
- 无本地权重/GPU/CARLA。

### 没证明

- HF 权重下载/license/size/hash；本地模型加载/推理/3090 延迟；
- B2D 0.0.4 val 结果、真实 CARLA 0.9.15 闭环复现、S7 6V 适配；
- 训练代码完整复现、CLOVER bank 获得；
- S5 work-zone。

---

## 8. 参考

- <https://arxiv.org/abs/2609.36438>
- <https://github.com/World4Scorer/World4Scorer>（commit `1014600b`）
- <https://huggingface.co/pei2333/World4Scorer>（未下载）
- `repos/ad_models/world4scorer/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,bench2drive/,navsim/,scripts/,tools/}`
- `experiments/ad_models/test_world4scorer_contract.py`
