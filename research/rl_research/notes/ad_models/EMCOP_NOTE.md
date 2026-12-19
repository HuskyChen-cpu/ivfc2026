# EMCoP（arXiv 2612.29142v1；UC Riverside；V2X 协同感知三任务 detection/segmentation/motion + 单一 PPO 策略联合选择共享比例与组 + 规划反馈 + update-skipping；官方 GitHub UCR-Vision-and-Learning-Group/EMCoP Apache-2.0 commit d637ec0e...，snapshot 6 root + code/ 74 文件/1,177,931B；V2X-Sim EMCoP 26.61% volume/92.44% gain/0.6116 m ADE/8.35% collision；18 场景 CARLA 闭环 route deviation 1.65 m/83.16 Mbps；HF 权重未下载/未核验；S7/S5 多任务协同感知/规划反馈共享/update-skipping watchlist）

更新：2026-12-18  
来源：arXiv **2612.29142v1**（提交 2026-12-17；cs.CV 主类 + cs.LG + cs.RO；无 comments field；无 journal ref；HTML **19 表/8 图**（Tables 1–19；Figures 1–8）；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；6 作者 Advait Gupta、Hasin Us Sami、Basak Guler、Hang Qiu、Srikanth Krishnamurthy、Amit Roy-Chowdhury（University of California, Riverside）；项目页 https://ucr-vision-and-learning-group.github.io/EMCoP HTTP 200（11,736B）；官方 GitHub **UCR-Vision-and-Learning-Group/EMCoP** **Apache-2.0**（LICENSE 11,357B），main commit **d637ec0e907338cf34e895021195b602ee7f7aa7**（2026-12-18T04:50:44Z；10 commits/0 releases/0 tags；created 2026-12-08T06:34:06Z，pushed 2026-12-18T04:50:44Z；7 stars/0 forks；API size 153,531KB）；snapshot 根 6 文件 + `code/` **74 文件/1,177,931B**（45 Python/5,992 行；4 JSON；2 TXT；1 MD；1 shell；1 HTML；1 CSS；1 JS；8 SVG；4 WebP；1 JPG；1 PNG；LICENSE/README/requirements/checkpoints/configs/docs）；无权重/数据下载；`checkpoints/SHA256SUMS` 7 条（config.json + 5 safetensors + rules.json），HF https://huggingface.co/UCR-VLG/EMCoP API 2026-12-18 连接失败/超时未核验；`rules.json` 在 repo 中且 SHA-256 匹配；V2X-Sim 数据未下载。

结论先行：协同感知中检测/分割/运动预测对路径规划有重叠贡献；独立为每任务选择共享会浪费带宽。**EMCoP** 用**单一循环 PPO 策略（EMCoP-RL）**在 5 Hz 每帧为每个 peer sender、每个任务联合选择**共享比例**（0/25/50/75/100%）和**要发送的组**（detection 16 组/256ch、segmentation 16 组/512ch、motion 4×4 网格 16 组/历史 10×11）；26 维场景观测+历史经 GRU(26→128) 上下文、共享 utility/rate heads；奖励由**通信字节比例 + ADE + 碰撞风险**组成，约束保留 ≥90% 全量共享相对 local-only 的 ADE 改善且预测碰撞率 ≤ all-on +1pp；冻结 DiscoNet/CMP/AB3DMOT 与 3 s/15 点@0.2 s 轨迹规划器（base planner + motion 修正支），规划器输出作为 RL 收益/描述。训练后离线配对回放（20 训练场景×6 omission caps=120 trials）拟合**轻量更新跳过规则**（仅当所有 receiver 已有 ≤0.4 s 旧副本且规则匹配时省略 policy 已选组；`checkpoints/rules.json` 2 条规则、action [6,3]；新规则可选 GPT-6 Astra，评测不需要）。结果（论文 HTML v1，**未实测**）：V2X-Sim vehicle-only（79 train/10 val/10 test scenes；官方 test 10 scenes/850 三秒窗口；5 Hz/200 ms；模拟 task-message 延迟 U[0,300) ms、1 s 缓存、motion 最近 0.4 s withheld）：**EMCoP 26.61% volume/92.44% retained gain/0.6116 m ADE/8.35% collision；EMCoP-RL 32.88%/93.12%/0.6109 m/8.59%** vs Local-only 0/0/0.7047 m/11.41%、All-on 100/100/0.6039 m/6.47%、Where2comm 49.84/86.13/0.6179/9.18、CooperTrim 86.83/92.39/0.6116/7.88、When2com 56.42/67.00/0.6372/11.18、Who2com 31.76/38.19/0.6662/10.12、Independent PPO 33.47/29.17/0.6753/11.06；Table 7 V2X-Sim **100.54 Mbps/0.6116 m** vs CoDriving 391.27 Mbps/1.1474 m；**18 场景 CARLA 闭环**（Town01/Town03/Town04/Town05，30 s，0.2 s 步，4 m/s cruise target，同 frozen planner steering+local LiDAR braking；CARLA 版本未写）：**EMCoP-RL route deviation 1.65 m/1/18 collision/83.16 Mbps** vs Where2comm 1.72 m/1/18/273.50、CooperTrim 2.10/1/18/223.57、When2com 1.85/3/18/733.62、Who2com 2.04/3/18/366.92；同一 frozen policy 三个 planner retained gain 93.12/94.62/92.87%、volume 32.88%。audit：无 torch/shapely/nuscenes/mmcv/coperception 等本地依赖，repo tests 未跑；无 GPU/CARLA/数据/权重运行；**未实测**。**S7/S5 多任务协同感知通信分配/规划反馈 RL/规则化 update-skipping/CARLA route-tracking 子集 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **EMCoP: Efficient Multi-Task Cooperative Perception** |
| arXiv/状态 | **2612.29142v1**（2026-12-17；cs.CV 主类 + cs.LG + cs.RO；无 comments/journal ref；HTML **19 表/8 图**；PDF 未下载；paper **CC BY 4.0**） |
| 作者/单位 | Advait Gupta、Hasin Us Sami、Basak Guler、Hang Qiu、Srikanth Krishnamurthy、Amit Roy-Chowdhury — University of California, Riverside |
| 项目/代码/许可 | 项目页 HTTP 200；GitHub **UCR-Vision-and-Learning-Group/EMCoP** **Apache-2.0**（LICENSE 11,357B），main commit `d637ec0e907338cf34e895021195b602ee7f7aa7`；snapshot 根 6 + `code/` 74 文件/1,177,931B；HF 权重未下载/API 不通/权重 license 未核验；外部 V2X-Sim 2.0/CoPerception/DiscoNet/CMP/AB3DMOT/nuScenes-devkit/mmcv 等各自条款 |
| 方法/评测 | V2X-Sim 车车协同感知 detection/segmentation/motion；单一 PPO 策略联合选 peer/task 共享比例与组；规划反馈（ADE+碰撞+字节）；update-skipping 规则；V2X-Sim + 18 CARLA 场景闭环；inference actor 280,338 params；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Setting/frozen stack**：V2X-Sim vehicle-only，≤5 vehicles/scene，无相机图像；检测/分割 32×32 特征图各 16 组（detection 256ch/16ch per group、segmentation 512ch/32ch per group）；motion 由 AB3DMOT 关联 3–60 m 目标并按 4×4 ego 网格 [-40,40) m 分 16 组（histories 10 steps×11 values）；冻结 DiscoNet 检测/分割、CMP 运动预测与 3 s/15 步@0.2 s 轨迹规划器（base planner：64 spatial tokens/width256/3 layers/8heads/FFN512/scorer width384；motion branch：64 tokens/width192/2 layers/6heads/FFN384；输出 3 条候选路径/增量修正）。
- **EMCoP-RL**：5 Hz 每帧对每 peer、每任务选 rate ∈ {0,.25,.5,.75,1} → k=G_sρ 个组，并从 26-d 观测+历史 GRU(26→128) 的 utility 分数无放回选组；奖励 `r_V=-B_t/B_t^all`、`r_E=-E_t/s_E`、`r_C=-q̄_t`；约束 α=.90（保留≥90% all-on 相对 local-only ADE gain）与 ΔC=.01（预测 collision ≤ all-on +1pp）；PPO clip .1/epochs5/entropy .01/lr3e-4/gamma .99/gae .95；500 updates/min50/val interval5/patience10/4 seeds；inference actor 280,338 params、critic 218,883；每 update 采 1 个 85 帧训练场景、5 passes、recurrent state detached。
- **Update skipping**：离线配对回放 20 训练场景×6 个 cap 动作 =120 omission trials；规则在帧 15–70 每 5 帧检查，matched cap 持续 5 帧、到 84 帧回放；省略前提所有 receiver 有 ≤0.4 s 旧副本；拟合要求 ADE 平均 ≤0.002 m、最差单场景 ≤max(0.002,4ε)、collision 不增；`checkpoints/rules.json` 2 条规则（conditions `past3_pending_fraction`/`cache_valid` 等，action [6,3]，mean_bytes_saved 12.62M/13.69M）；新规则可选 GPT-6 Astra 生成（OpenAI API），评测用 frozen released rules。
- **Data/eval**：V2X-Sim 79 train/10 val/10 test scenes（`configs/splits.json` 互斥）；官方 test 10 scenes/850 valid 3s windows；3 s ADE、retained gain %、volume %、predicted collision %；5 Hz replay/200 ms；模拟 task-message delay U[0,300) ms、接收缓存 1 s、motion 最近 0.4 s withheld；4 checkpoint seeds validation retained gain 90.22±4.96 pp、volume 37.05±5.28%。
- **Table 1 task combinations（Rate Mbps/Volume%/Gain%/ADE m/Collision%）**：Det 125.84/33.30/16.30/.6883/11.06；Seg 251.67/66.60/38.63/.6658/11.06；Motion .33/.09/-6.37/.7111/11.06；Det+Seg 377.51/99.89/38.34/.6661/8.59；Det+Motion 126.24/33.40/33.75/.6707/10.59；Seg+Motion 252.00/66.68/42.43/.6619/10.59；All 377.90/100.00/100.00/.6039/6.47。
- **Table 2 main（Volume/Gain/ADE/Collision）**：Local-only 0/0/.7047/11.41；All-on 100/100/.6039/6.47；Where2comm 49.84/86.13/.6179/9.18；CooperTrim 86.83/92.39/.6116/7.88；When2com 56.42/67.00/.6372/11.18；Who2com 31.76/38.19/.6662/10.12；Independent PPO 33.47/29.17/.6753/11.06；**EMCoP-RL 32.88/93.12/.6109/8.59**；**EMCoP 26.61/92.44/.6116/8.35**；EMCoP 比 CooperTrim 少约 69% volume、ADE 相当/collision 略高；EMCoP-RL vs Independent PPO 同 volume 下 retained gain 93.12 vs 29.17。
- **Table 3 closed-loop CARLA 18 scenarios（route deviation m/Collisions/Rate Mbps）**：Where2comm 1.72/1/18/273.50；CooperTrim 2.10/1/18/223.57；When2com 1.85/3/18/733.62；Who2com 2.04/3/18/366.92；**EMCoP-RL 1.65/1/18/83.16**；Town01/Town03/Town04/Town05、30 s、0.2 s、4 m/s cruise target、local LiDAR braking；CARLA version 未在 HTML 说明。
- **Table 4 ablations（Volume/Gain/Collision）**：EMCoP 26.61/92.44/8.35；EMCoP-RL 32.88/93.12/8.59；Spatial groups 12.94/22.96/10.71；Whole messages 41.64/33.31/11.29；Random rates+learned groups 49.80/91.74/7.76；w/o ADE reward 50.70/89.69/8.71；w/o collision reward 32.67/90.63/8.71；Causal speed 32.88/92.57/9.29。
- **Table 5 causal speed（test）**：Local 0/0/12.12；All-on 100/100/7.53；Where2comm 49.84/86.62/10.47；CooperTrim 86.83/92.00/8.82；When2com 56.42/67.39/11.65；Who2com 31.76/38.32/10.82；Independent PPO 33.47/29.22/11.53；EMCoP-RL 32.88/92.57/9.29；EMCoP 26.62/91.97/9.41。
- **Table 6 task quality（AP@.5/mIoU/Coverage/minADE/minFDE）**：Local 44.25/34.35/3.91/2.105/3.112；EMCoP-RL 58.67/41.11/14.69/3.122/5.221；All-on 60.17/41.49/19.48/3.158/5.364。
- **Table 7 rate/ADE**：CoDriving 391.27/1.1474；Where2comm 188.35/.6179；CooperTrim 328.15/.6116；When2com 213.21/.6372；Who2com 120.04/.6662；Independent PPO 126.50/.6753；EMCoP-RL 124.27/.6109；EMCoP 100.54/.6116（比 CoDriving rate −74.3%、ADE 更低）。
- **Table 8 frozen planner**：Local 0/.7047/0/11.41；All-on 100/.6039/100/6.47；Where2comm 49.84/.6179/86.13/9.18；CooperTrim 86.83/.6116/92.39/7.88；When2com 56.42/.6372/67.00/11.18；Who2com 31.76/.6662/38.19/10.12；CoDriving 103.28/.6334/70.75/9.18；EMCoP-RL 32.88/.6109/93.12/8.59；EMCoP 26.61/.6116/92.44/8.35。
- **Table 10 transfer**：同一 frozen EMCoP-RL 在原 planner/alternative1/alternative2 上 retained gain 93.12/94.62/92.87%、volume 32.88%、overlap 8.59/8.47/8.47%，baselines 在相当或更高 volume 下 gain 更低。
- **Delay**：300 ms 时 EMCoP-RL retained gain 89.65%、volume 32.69%；四个延迟设置 ADE 变化 <0.5 cm、collision 8.24% (0 ms)→8.71% (300 ms)。
- **局限/审计**：论文无专门 limitations 节；仅 V2X-Sim vehicle-only（无相机图像）、same-frame controller 输入/决策假设（delay 仅 task messages）、frozen models/planner、离线拟合规则、CARLA 仅 18 场景/route deviation（version 未写）、无真实 V2X 硬件；本地缺 torch/shapely/nuscenes/pyquaternion/mmcv/coperception/gdown/huggingface_hub/safetensors 等，未跑 repo tests；权重未下载/HF API 失败/weight license 未核验；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：项目页 HTTP 200；官方 GitHub `UCR-Vision-and-Learning-Group/EMCoP` Apache-2.0，main commit `d637ec0e...`；snapshot root 6 + `code/` 74 files/1,177,931B（45 Python/5,992 行；docs/assets media 也保留）；10 commits/0 releases/0 tags；HF 权重链接存在但未下载/API 不通；无 `third_party/CoPerception`/`CMP` 子目录（setup 脚本运行时 clone）。
2. **许可**：repo Apache-2.0 LICENSE 11,357B；paper CC BY 4.0；HF 权重卡/权重 license 未核验；外部 V2X-Sim 2.0、CoPerception/DiscoNet、CMP、AB3DMOT、nuScenes-devkit、mmcv、OpenAI API、PyTorch/CUDA 等各自条款未下载。
3. **CPU-only 审计（2026-12-18）**：45/45 Python AST 通过（本地 Python 3.14.6，目标 Python 3.10/PyTorch 2.7.1/CUDA 12.8）；bash -n 通过；4 JSON 解析（splits 79/10/10 互斥；rule_trials 4 proposal/16 fitting/120 trials；rules 2 条；policy 500 updates 等）；requirements 21 条；`checkpoints/rules.json` SHA-256 与 `SHA256SUMS` 匹配；纯模块 import smoke 9/10 通过（layouts 缺 torch）；tests/test_release.py/test_training.py 未运行（缺 torch/huggingface_hub 等）；无权重/数据/GPU/CUDA/CARLA 运行；无 caches；`test_emcop_contract.py` 通过。
4. **边界**：V2X-Sim 车车协同感知研究 + 18 CARLA 场景 route tracking 子集；非 S7 fixed-rig 6V+5 radar/S5/LEAD；不修改主训练/官方 SDK/路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：多任务协同感知通信分配 + 规划反馈 RL + 轻量 update-skipping 规则 + CARLA route-tracking 子集 watchlist；不是部署策略/教师。**
- 可借鉴：跨任务共享权衡以**规划结果**（ADE+collision+bytes）监督单一 RL 策略；按任务/发送者的 rate+group 联合决策；receiver cache freshness/条件规则跳过冗余更新；对任务质量和通信体积的联合消融；18 场景 CARLA 闭环 route-tracking 协议（虽非 B2D/S5）。
- 不可直接用于 S7/S5：仅 V2X-Sim vehicle-only（无相机/RGB/固定 rig 标定/雷达细节）、依赖冻结 DiscoNet/CMP/planner 与多车 V2X 通信假设；same-frame controller 假设、仿真延迟/缓存；仅 18 CARLA 场景（CARLA version 未写、非 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5 work-zone/LEAD）；HF 权重未下载/未核验、本地缺大量依赖/无测试运行；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_emcop_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- snapshot 根 6 文件 + `code/` 74 文件/1,177,931B；无 `.git`、无 `__pycache__`/`.pyc`/`.pytest_cache`；JSON 可解析。
- 关键事实、数值、未实测、S7/S5 路线断言通过。
