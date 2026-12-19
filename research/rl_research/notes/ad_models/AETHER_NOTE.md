# AETHER：高保真环境重建的自动驾驶闭环评测 testbed（同济大学；3D Gaussian 共享几何相机+LiDAR、NVR 离日志视图恢复、检测保持率 fidelity flag、路线锚定地面/悬架、反应式交通 IDM、交互行人/骑行者 hazard+动作匹配；nuScenes/PandaSet 上 UniAD/VAD/LTF/GaussianFusion 闭环；HTML 18 图/21 表/4 算法；paper CC BY 4.0；GitHub siyingli99/Aether 研究-only 非商用许可，snapshot 291 文件/1,643,400B 仅静态+CPU子集测试、无权重/数据，CUDA12.8/torch2.7/gsplat/nvdiffrast 未运行；S7/S5 Gaussian 闭环评测 testbed/仿真环境 watchlist）

更新：2026-12-17  
来源：arXiv **2611.37062v1**（提交 2026-11-27；cs.CV；无 comments/journal ref；HTML **18 图/21 表/4 算法**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；作者 Siying Li、Yujia Zhao、Yuanbiao Cao、An Xie、Yuhang Chen、Jie Sun、Jian Sun、Ying Ni（通讯）、Haotian Shi（通讯）；单位 College of Transportation, Tongji University, China；无独立项目页，论文代码链接 `https://github.com/siyingli99/Aether`；GitHub **`siyingli99/Aether`** main commit **`7ae745c2bbd5d24dc6d6ceec5c6dcc6d43ffb575`**（2026-11-30T14:10:21Z \"Add AETHER paper header to README\"；created 2026-08-11T10:14:49Z；pushed 2026-11-30T14:10:24Z；API size 3,380KB；8 stars/0 forks；13 commits；initial `193f16f` 2026-08-11T10:20:45Z；0 releases；**AETHER RESEARCH-ONLY LICENSE** 2,304B，GitHub API Other/NOASSERTION；tree **1330 entries/1168 blobs/9,321,802B raw**）。Curated snapshot 6 根文件 + `code/` **291 文件/1,643,400B**（230 Python/31,633 行；49 YAML+1 YML；5 SH；3 MD；1 TXT；.gitignore+LICENSE）；排除 **877 文件/7,678,402B** = `third_party/` 845/6,317,446B（DriveStudio/OmniRe、SplatAD gsplat、UniAD sim、Difix3D；各自上游许可由 THIRD_PARTY_NOTICES 记录）+ `assets/` 6/616,887B + `web/` 26/744,069B；snapshot 无权重/数据/checkpoint/PDF/图片。

结论先行：闭环评测 E2E 驾驶时，ego 一旦偏离记录轨迹，传感器观测须保持忠实，道路使用者须对 ego 反应而非机械重放。**AETHER** 把真实驾驶日志变成可交互的 3D Gaussian 环境：静态背景/刚体车辆/可形变人用共享 Gaussian 几何同时渲染相机与 LiDAR（局部平面求交而非中心距离混合，避免掠射偏差；per-Gaussian feature/normal + 小 MLP 解码 intensity/ray drop；联合优化）；**NVR** 用 under-converged 重建在 logged views 上合成退化训练恢复 off-log 渲染（单步、appearance-only、不改几何/LiDAR）；**fidelity flag** 按每个 planner 检测保持率 ρ(δ) 校准 lateral 半径 δ*（τ=0.9）与 heading 界 ψ_max（论文 10°），报告 trusted step 与碰撞时 trust 状态；**route-anchored ground** 用渲染深度+logged 轮迹接触残差+footprint 平面+临界阻尼悬架；**反应式交通**记录车辆沿原路径/速度直到被 ego/他车阻挡后 IDM 跟车减速再回原时间线，稀疏处补 IDM 车辆保持 ~5 辆运动车；**交互行人/骑行者** behavior/root/body 三层：approach/wait/start/cross + hesitate/run/retreat 状态机，道路进入离散步 hazard `1-exp(-lambda dt)`（log-linear gap/yielding/wait/crosswalk/kerb distance/speed，nuScenes 7,147 decisions/1,138 crossings MLE 拟合，yield 仅 1.2% 用先验），root 速度/朝向有界响应，body mocap motion matching+planted-foot ground contact IK；骑行者 kinematic bicycle lean `arctan(v^2 kappa/g0)`，手/盆骨/脚附着手把/座垫/踏板，yield/stop/brake hazard；planner adapters UniAD（6 相机 800×450 渲染放大）、VAD（6 相机）、TransFuser/LTF（前+前左右）、GaussianFusion（4 相机+LiDAR）、VLA 与自定义 FIFO/进程内接口；CLI `run/bench/eval/scenes/agents/import/map/doctor/studio`。结果（论文 HTML v1，**未实测**）：Table 1 AETHER 是唯一 real sensing/RT/camera/LiDAR/off-log restoration/fidelity flag/interactive traffic/grounded vehicles/interactive VRU 全 ✓ 的 testbed；Table 2 17 HUGSIM 场景 camera FID 0m/3m AETHER **16.9/25.5** vs HUGSIM 37.4/60.7、OmniRe 47.2/65.3、StreetGS 42.2/63.0、PVG 56.8/76.7、NeuroNCAP 40.4/60.0、UniSim 136.4/162.1；UniAD mAP .265/.242、VAD .170/.149、ADE .41/.38（Real mAP .380/.202）；NVR 降 ADE 27–55%、median optical flow .05px、+15% detectable actors、UniAD trusted radius 3m/VAD 2m；Table 3 held-out PandaSet LiDAR CD .314/F .474/RMSE 2.85/MedSE .0066/Int .0626/Drop .966 vs SplatAD .337/.470/3.75/.0082/.0588/.967、NeuRAD .414/.183/7.53/.0388/.0887/.957；S11 全 6 序列 CD .336 vs SplatAD .350；S12 ground height error 5.2/14.5cm vs top-down 26.7/31.0；Table 4 VRU root ADE .267/facing 6.9/W1a .083/W1ω .015，body skate 10.3/penetration .00/jerk 88/jump 19.0，interaction collision .008/reacts 1.00/earlier .92/negctrl 0.0m，rider contact .3/pedal 1.00/brake .00/stop 1.5；Table 5 消融 sparse IDM .52/.45 flip、UniAD score .590 vs full .439、w/o NVR .372、coarse ground .409、w/o suspension .417、nominal extrinsics .410；Table 6 55 held-out scenes replay/reactive at-fault 113/139、not-at-fault 195/9、trusted 78%、at-fault in trusted 64%（TransFuser 28/32、50/1、79%；UniAD 26/29、52/0、76%；GaussianFusion 24/32、58/8、59%；VAD 35/46、35/0、51%）；replay 事故多为非 planner 责任（98% rear-end），reactive 消除 195→9 非自车碰撞，自车碰撞变化 +0.04 CI[-.02,.10] 不显著；Table S4 17-scene PSNR/SSIM/LPIPS AETHER 24.37/.746/.232 vs HUGSIM 24.22/.755/.319、OmniRe 23.21/.674/.356；S7 NVR FID 46.4/46.9/48.8/55.1/79.2 vs none 85.4–122.7；S8 replay UniAD mAP real .415/raw .199/NVR .221 ADE .71/.46；S13 anchored depth pose .636°/3.09cm；S15 paired reactive-replay not-at-fault −0.28 CI[-.38,-.20]。局限：fidelity flag 仅测 planner detection 相对 on-log 渲染的保持，不代表真实世界 fidelity、不覆盖 maps/motion forecasts、无 detection head 的 planner 未校准；离 log 数米后仍衰减（NVR 下 UniAD score on log .52 vs 无 NVR .47、3m .25 vs .23，但 0→3m 仍减半）；无交通灯/天气；reactive traffic 只沿原路径让行、稀疏处加 IDM、无换道，真实性未对真实驾驶验证；行人行为在 nuScenes 拟合且条件于最终过街、yield 先验；骑行者全程先验；ground 远离走廊精度降；短片段 camera position 未超过单平面；LiDAR intensity/ray drop 略逊 SplatAD；78% trusted steps（主要受 heading 限制）、64% 自车碰撞在 trusted step；无权重/数据/checkpoint；研究-only 非商用许可；CUDA12.8/torch2.7/gsplat/nvdiffrast 外部依赖；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD。**S7/S5 Gaussian 重建相机+LiDAR 闭环评测 testbed/仿真环境 watchlist**，不是策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **AETHER: An Autonomous-driving Evaluation Testbed with High-fidelity Environment Reconstruction** |
| arXiv/状态 | **2611.37062v1**（2026-11-27；cs.CV；无 comments/journal ref；HTML 18 图/21 表/4 算法；PDF 未下载；paper CC BY 4.0） |
| 作者/单位 | Siying Li、Yujia Zhao、Yuanbiao Cao、An Xie、Yuhang Chen、Jie Sun、Jian Sun、Ying Ni*、Haotian Shi*；College of Transportation, Tongji University, China |
| 代码/许可 | GitHub `siyingli99/Aether` main commit `7ae745c2bbd5d24dc6d6ceec5c6dcc6d43ffb575`（2026-11-30；13 commits；0 releases；API 3,380KB；8 stars/0 forks；**AETHER RESEARCH-ONLY LICENSE** 2,304B 非商用研究/教育；THIRD_PARTY_NOTICES：DriveStudio MIT、SplatAD gsplat Apache-2.0、UniAD Apache-2.0、Difix3D NVIDIA NC、VAD script Apache-2.0、LimSim GPL-3.0 未包含；tree 1330 entries/1168 blobs/9,321,802B raw）；snapshot 6 根文件+`code/` 291 文件/1,643,400B（230 Python/31,633 行；49 YAML+1 YML/5 SH/3 MD/1 TXT/.gitignore+LICENSE）；排除 877 文件/7,678,402B（third_party 845/6,317,446 + assets 6/616,887 + web 26/744,069）；无权重/数据/checkpoint/PDF |
| 方法/评测 | 真实日志→3D Gaussian 场景（静态背景/刚体车辆/可形变人）；共享几何相机+LiDAR（局部平面 range、intensity/ray-drop MLP）；NVR off-log 恢复；检测保持率 fidelity flag/trusted steps；route-anchored ground+悬架；反应式记录车辆+IDM 补车；交互行人/骑行者 hazard+动作匹配/IK；UniAD/VAD/TransFuser/GaussianFusion/VLA/FIFO adapters；nuScenes 58 pool/55 held-out/17 HUGSIM camera/20 subset/8 pose/10 ground/1,083 pedestrian tracks + PandaSet LiDAR 6 序列；PDM/B2D-style score、collision attribution、trusted 统计 |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **代码/配置**：`aether/config.py` strict pydantic `SimConfig dt=.25 max_steps=40 seed=0 tracker pure_pursuit|ilqr`；`RefineConfig enabled=True required=False model=\"nvidia/difix\" max_side=1024 timestep=199 dtype=bf16`；`TerminationConfig stop_on=[vehicle_collision,static_collision,off_scene]`；`NavigationConfig lookahead_s=3.0 lateral_threshold=2.0`；`LidarConfig required_source auto|depth|splatad|v2`；`AgentConfig extrinsics rig|scene`。`configs/scenarios/nuscenes-0383.yaml` dt .25/max_steps 39/LimSim port 8766/3DRealCar asset/refine required。`configs/agents/uniad.yaml` tuple protocol 6 cameras 800×450 render upscaled, output dt .5 lidar/rfu；`vad.yaml` 6 cameras；`ltf.yaml` 3 cameras；`gaussianfusion.yaml` 4 cameras+LiDAR；`vla.yaml` 3 cameras。`aether/eval/metrics.py` PDM `score=NC*DAC*(5*TTC+2*C+5*EP)/12`，`driving_score=RC*Π penalty`（ped .50/vehicle .60/static .65/off_road .70/wrong_route .70），TTC horizon .9s；`eval/boundary.py` 参数扫描 boundary/safe_auc；`aether/sim/env.py` AetherEnv/BicycleModel/CollisionChecker；`aether/rl/traffic.py` ReactiveTraffic（记录路径/速度→被挡 IDM 跟车回原时间线）；`aether/vru/behavior.py` HazardModel（b0 -2.089/b_gap .197/b_novehicle .889/b_yield 2.0 先验/b_wait .093/b_cw .621/b_dist -4.474/b_speed 2.024/cap 12；7,147 decisions/1,138 crossings，b_gap CI .10-.30）与 PedestrianBehavior；`render/lidar_v2.py` LidarV2Head/blended_plane_range/fuse_return_range；`scene/ground.py` GroundModel；`refine/__init__.py` DifixDaemon/`nvidia/difix`；`scripts/download_demo.py` HF `mikkochi/AETHER_Demo`（2 scenes + vehicles/pedestrians/bikes，~700MB，SHA-256 manifest 校验）。
- **依赖**：environment.yml Python 3.10、torch==2.7.0+cu128/torchvision==0.22.0+cu128/torchaudio==2.7.0+cu128、xformers==0.0.30、timm==0.9.5、numpy==1.26.4、gymnasium>=0.29、shapely>=2.0、moviepy>=2.0、PyYAML>=6.0、diffusers==0.25.1、transformers==4.38.0、peft==0.9.0、huggingface-hub==0.25.1；需自建 gsplat v1.3.0、nvdiffrast、DriveStudio smplx；RTX50 系需按 sm_120 重建。
- **结果表**：见上（Table 1/2/3/4/5/6 与 S4/S7/S8/S11/S12/S13/S14/S15 全部数值已核）；核心数字：camera FID 16.9/25.5；LiDAR CD .314/RMSE 2.85；VRU root ADE .267/interaction coll .008；ablation sparse IDM .590 vs full .439；closed-loop 55 scenes at-fault 113/139、not-at-fault 195/9、trusted 78%、at-fault trusted 64%。
- **局限**：fidelity 仅 detection retention/非真实 fidelity/不覆盖 maps/motion forecasts/无 detection head 未校准；离 log 数米衰减；无交通灯/天气；reactive 无换道/真实性未验；行人拟合/条件于最终过街/yield 先验；骑行者先验；ground 远离走廊降；LiDAR intensity/ray-drop 略逊 SplatAD；78% trusted steps/64% at-fault trusted；无权重/数据/checkpoint；研究-only 非商用；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5/LEAD。

---

## 3. 代码/许可/边界

1. **许可**：AETHER RESEARCH-ONLY LICENSE 2,304B 仅非商用研究/教育、保留版权/致谢、不得商业/生产使用、再分发须排除无权数据/模型；THIRD_PARTY_NOTICES 4,510B 列 DriveStudio MIT、SplatAD gsplat Apache-2.0、UniAD Apache-2.0、Difix3D NVIDIA 非商用、VAD Apache-2.0、LimSim GPL-3.0 独立；数据/模型：nuScenes CC BY-NC-SA 4.0、PandaSet 独立条款、SMPL/BEDLAM/AMASS 不重分发、3DRealCar Apache-2.0、uCO3D CC BY 4.0、UniAD/VAD/TransFuser/GaussianFusion/Difix 权重不提供；paper CC BY 4.0。
2. **CPU-only 审计（2026-12-17）**：230 Python AST、50 YAML safe_load、5 SH `bash -n` 通过；`unittest tests.test_boundary tests.test_sumo_export` 6 tests OK；selected pytest `test_trust_scope/test_adapter_color_contract/test_adapter_sdk/test_rectified_targets/test_footprint_basis` 13 passed/2 failed（缺 shapely）；`test_aether_contract.py` 通过且 `cpu_check_output.txt` 与 stdout 完全一致；本地缺 torch/shapely/gsplat/nvdiffrast/moviepy/omegaconf/huggingface_hub/gymnasium/trimesh/pyquaternion，完整 57 tests/渲染/闭环未运行；无 GPU/CUDA/CARLA；无 `__pycache__`/`.pyc`。
3. **边界**：仅 nuScenes/PandaSet 重建场景评测，不是 CARLA/B2D 通用封闭环境；需要外部 DriveStudio 场景 checkpoint、planner 权重、Difix、~700MB demo 数据/数据集与 CUDA 栈；研究-only 非商用 + 多第三方 NC 数据/模型；不能部署为 S7/S5 策略/教师。

---

## 4. 对 S7/S5 的判断

**S7/S5：Gaussian 重建相机+LiDAR 闭环评测 testbed / 仿真环境 watchlist，不是部署候选/教师。**
- 可借鉴：共享几何相机+LiDAR 渲染、NVR+deviation-aware fidelity flag/trusted steps、route-anchored ground+悬架姿态、记录车辆 IDM 反应式交通（消除 log replay 非自车碰撞伪影）、hazard-model 交互行人/骑行者（gap acceptance/motion matching/foot IK/bicycle lean）、FIFO planner adapter/tuple protocol、PDM/B2D-style 指标与 boundary 参数扫描、collision attribution。
- 不可直接用于 S7/S5：无权重/数据/checkpoint；研究-only 非商用许可 + Difix3D NVIDIA NC + nuScenes CC BY-NC-SA + BEDLAM/AMASS 限制；需 CUDA12.8/torch2.7/gsplat/nvdiffrast/DriveStudio 外部栈；仅 nuScenes/PandaSet 重建场景非 CARLA0.9.16/B2D0.0.4/fixed-rig6V+5 radar/LiDAR/S5/LEAD；fidelity 离 log 数米衰减、traffic/VRU 限制、78% trusted/64% at-fault trusted；不是策略/教师；**不改变 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_aether_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- 快照 6 根文件 + `code/` 291 文件/1,643,400B；230 Python/31,633 行；无 `__pycache__`/`.pyc`/权重/图片/PDF/data；`cpu_check_output.txt` 与测试 stdout 完全一致。
- 事实文件：`repos/ad_models/aether/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.37062v1（2026-11-27，cs.CV，无 comments/journal ref，HTML 18 图/21 表/4 算法，paper CC BY 4.0，9 作者同济大学）；GitHub siyingli99/Aether commit 7ae745c...（研究-only 非商用，13 commits，0 releases，1168 blobs/9,321,802B raw，snapshot 291 文件/1,643,400B，230 Python/31,633 行）；230 Python AST/50 YAML/5 SH 静态校验与 6 unittest+13 pytest 子集通过。
- 方法（shared Gaussian camera+LiDAR、NVR、fidelity flag/trusted、grounded vehicles/reactive IDM、hazard pedestrians/riders）、Tables 1–6/S1–S15 数值、局限与保守 watchlist 边界；未实测。

### 没证明

- 模型/渲染/闭环仿真运行、Tables/Figures 复现、CUDA12.8/torch2.7/gsplat/nvdiffrast/DriveStudio 环境、nuScenes/PandaSet/HF demo ~700MB/DriveStudio 场景 checkpoint/planner 权重/Difix 权重（未下载/未验证）、完整 57 tests、CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移、真实世界安全/fidelity 认证；**未实测**。
