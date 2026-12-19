# CrashDojo：事故证据驱动的闭环安全考官/对抗交通生成（Tuojing AI/西安交大/KCL/东南/北京 Simple AI/港大；nuScenes 100 + nuPlan 100 场景、5 planners、4 generators、4,000 rollouts；目标接触 3/4 组匹配/超过 SAFE-SIM、Target-BG/Body OR 全 4 组降低；CC BY 4.0；GitHub HaoyunT/CrashDojo 根 Apache-2.0 + 混合 CC BY-NC/CCFM/SAFE-SIM/NVIDIA NC，commit e9dc83b... curated snapshot 752 文件/7,416,086B；S7/S5 safety-evaluation watchlist）

更新：2026-12-17  
来源：arXiv **2611.35682v1**（2026-11-26；cs.RO；comments **24 pages, 5 figures, 12 tables. Project page + Code**；no journal ref；HTML **12 编号表/5 图**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；作者 Bowen Jing、Haoyun Tang、Ruiyang Hao、Chenchen Ge、Weitao Zhou、Haibao Yu（Tuojing AI / Xi'an Jiaotong University / King's College London / Southeast University / Beijing Simple AI Technology / The University of Hong Kong）；项目页 https://crashdojo.github.io ；代码 **HaoyunT/CrashDojo** main commit **`e9dc83b79dd17d941d49208ae84c78db52eece49`**（2026-11-22T06:44:21Z；created 2026-11-14；root Apache-2.0 mixed；tree 870 entries/754 blobs/9,342,114B raw；curated snapshot 6 根文件+`code/` 752 文件/7,416,086B（684 Python/155,393 行；23 YAML/2 YML/21 MD/7 TXT/7 no-ext/3 JSON/3 SH/2 TEX）；排除 2 张 assets 图片/1,926,028B；无 weights/datasets）。

结论先行：安全关键交互在记录数据中稀少；已有碰撞引导生成器（SAFE-SIM/CCDiff）只优化碰撞，未指定“谁发起、做什么机动、多强”，闭环中固定轨迹不响应 ego，而随意重规划又改掉机动/时序。**CrashDojo** 把**事故证据/道路结构/参与者角色**用于离线选择 **actor–mechanism request**（固定 actor、机制 C1–C5、参数、时序和干预窗口），在线用 **persistent request-guided control** 驱动冻结 Scene Transformer+flow-matching 世界模型：几何目标按原 request clock 引导，contextual motion reference + ego-target proximity 调 contact pressure，候选 prefix 检查后执行；request 不变而目标轨迹随 ego 反应变化。评估 100 nuScenes + 100 nuPlan 场景、5 planners、4 generators、4,000 rollouts；相对 SAFE-SIM，初始目标接触 3/4 dataset-planner 组匹配/超过，Target-BG 接触和 Target Body Off-Road 全 4 组降低；另有 3-seed 组件研究与 48-case VLM plausible 筛查。局限：主队列 82% longitudinal、无 merge、nuScenes 42% fallback、需 GPU/CUDA11.7/Python3.8/torch1.13.1、外部数据集/权重/checkpoint 不含、混合 CC BY-NC/NVIDIA NC license、非 CARLA/B2D。**S7/S5 安全评测/对抗场景生成方法 watchlist。**

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **CrashDojo: Accident-Grounded World Models as Closed-Loop Safety Examiners for Autonomous Driving Planners** |
| arXiv/状态 | **2611.35682v1**（2026-11-26；cs.RO；comments 24 pages, 5 figures, 12 tables + Project page + Code；no journal ref；HTML 12 编号表/5 图；PDF 未下载；paper **CC BY 4.0**） |
| 作者/单位 | Bowen Jing、Haoyun Tang、Ruiyang Hao、Chenchen Ge、Weitao Zhou、Haibao Yu（Tuojing AI / Xi'an Jiaotong University / King's College London / Southeast University / Beijing Simple AI Technology / The University of Hong Kong） |
| 代码/许可 | GitHub `HaoyunT/CrashDojo` main commit `e9dc83b79dd17d941d49208ae84c78db52eece49`（2026-11-22T06:44:21Z；created 2026-11-14T05:47:04Z；API size 4,127KB；4 stars/0 forks；**根 Apache-2.0 mixed**；tree 870 entries/754 blobs/9,342,114B raw；curated snapshot 6 根文件+code/ 752 文件/7,416,086B（684 Python/155,393 行；23 YAML/2 YML/21 MD/7 TXT/7 no-ext/3 JSON/3 SH/2 TEX）；排除 2 图片/1,926,028B（framework_dark.png 1,076,949B + teaser.gif 849,079B）；无权重/数据）；**混合 license**：root/CCDiff Apache-2.0，`baselines/safe_sim/` SAFE-SIM CC BY-NC 4.0，`ccdiff/planners/vendor/` CCFM CC BY-NC 4.0，`planners/tuplan_garage/` Apache-2.0，NVIDIA TBSIM Source Code License-NC notices；详见 `NOTICE`/`THIRD_PARTY_NOTICES.md`/`LICENSES/` |
| 方法/评测 | 事故证据 actor–mechanism request 选择（离线）+ persistent request-guided control 冻结 Scene Transformer+flow-matching 世界模型（nuScenes checkpoint frozen SHA256 `aef9b308...`；30 history/52 future frames@10Hz，unicycle，20 flow steps，5 candidates，L-BFGS 最后 10 步，replan 0.5s）；100 nuScenes val + 100 nuPlan-mini 场景；5 planners（Diffusion Planner/Flow Planner 学习；IDM/STRIVE adapter/PDM-Closed 规则）；4 generators（CrashDojo/SAFE-SIM/CCDiff-DDPM/CCDiff-FM）；4,000 rollouts；100-scene dev cohort 5 arm×2 planner×3 seed=3,000 rollouts |

---

## 2. 方法/结果（论文 HTML，未实测）

- **离线 request 选择**：道路结构+参与者角色+事故证据（pre-crash typologies/Najm；failed/unknown 优先，evidence/proximity/intensity 层级、min gap/纵向 effort、actor ID tie-break）给候选 actor–mechanism request 排序；固定 actor、机制（C1 纵向减速、C2 换道、C3A/C3B 侵入/返回、C4 交叉、C5 汇入）、机动参数/时序/干预窗口；离线 nominal conflict 不泄露为在线未来 ego 状态。
- **在线 persistent request-guided control**：每个 0.5s 重规划，冻结世界模型提目标轨迹候选；几何目标按原 request clock 引导目标运动；contextual motion reference + 观测 ego-target proximity 调 contact pressure；候选 prefix 检查选择可执行片段；request 固定而目标运动适应 ego 反应（如 ego 刹车/让行）。
- **评估规模**：100 nuScenes val + 100 nuPlan-mini；学习 planners=Diffusion Planner/Flow Planner，规则=IDM/STRIVE adapter/PDM-Closed；每方法/数据集 200/300 rollouts，总计 **4,000**；seed1@10Hz；horizon nuScenes 10s/nuPlan 7s；nuScenes 58 native-map+42 fallback，nuPlan 100 native-map；request families nuPlan 71 longitudinal/9 cut-in/14 intrusion-return/3 alternative-return/3 crossing，nuScenes 93 longitudinal/5 cut-in/1 intrusion-return/1 crossing（**164/200=82% longitudinal**，主队列无 C5 merge）；开发组件队列 100 个独立 nuScenes 场景，5 条件（A0 Full/A1 random actor/A2 TTC actor/A3 generic contact pressure/A4 no adversarial guidance）×2 planners×3 seeds=3,000 rollouts（7s）。
- **指标**：Ego CR、Target CR、Target-BG contact、Body OR、native ORR、motion W1/JSD/MMD/W1(v)/W1(a_lon)/W1(a_lat)/W1(j)、ADE/FDE、first-contact relative speed、RM_rec（Tables 6–9 共 25 metrics）；VLM plausibility 48 cases（12 illustrative+36 stratified，15 target contacts）+3 constructed controls，无独立人工标签。
- **代码**：`ccdiff/` generator/models/algos/planners/evaluation，`third_party/tbsim/`，`baselines/safe_sim/`，`planners/tuplan_garage/`，`experiments/main/{nuScenes,nuPlan}` + `experiments/ablations/{seed1,seeds23}` overlays，`analysis/realization/`，`paper_summaries/`，`scripts/`（bootstrap/train/eval/localize），`tests/`（含纯 Python 请求 loader/train CLI 测试与需 torch 的 ablation/paper_runtime 测试），`docs/`（EVALUATION/TRAINING/ABLATIONS/PAPER_IMPLEMENTATION/VLM_ASSESSMENT），`configs/paper_runtime.json`（paper_runtime_v1：dt0.1/history30/future52/flow_steps20/candidates5/replan_frames5；L-BFGS last10/gradient30）与 `configs/legacy/metric_contract.json`。

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| nuPlan（Table 2：Ego CR/Target CR/Target-BG/Body OR/ADE/FDE） | 学习：CrashDojo **57.50/34.50/10.50/1.11/.750/1.519**；SAFE-SIM 55.50/34.50/20.00/3.97/.791/1.654；CCDiff-DDPM 21.50/7.50/52.00/11.63/.949/2.278；CCDiff-FM 25.00/7.50/43.50/7.54/.922/2.096。规则：CrashDojo **59.00/9.67/18.67/1.79/1.058/2.176**；SAFE-SIM 54.33/9.67/26.00/5.22/1.048/2.221；CCDiff-DDPM 35.33/6.67/53.00/11.81/1.194/2.742；CCDiff-FM 33.67/4.00/43.33/7.69/1.163/2.569 | 100 scenes, 200/300 rollouts；motion W1/JSD/MMD CrashDojo .03799/.01383/.05873（学习） |
| nuScenes（Table 3，同列） | 学习：CrashDojo **32.50/20.50/12.00/23.68/2.129/4.789**；SAFE-SIM 23.00/11.50/16.00/30.54/2.120/4.809；CCDiff-DDPM 15.50/9.50/31.00/39.90/2.935/7.438；CCDiff-FM 14.50/6.50/30.00/34.96/2.609/6.246。规则：CrashDojo **22.33/7.33/14.00/24.12/2.702/6.601**；SAFE-SIM 19.33/8.00/14.67/31.12/2.759/6.768；CCDiff-DDPM 13.67/8.67/33.67/39.58/3.562/9.384；CCDiff-FM 10.67/4.67/31.00/35.25/3.147/7.958 | Tables 6–9 给 25-metric 细分 |
| 组件研究（Table 4，CR%/MS m/s/RM_tgt/Adv.ADE/Adv.FDE） | IDM A0 Full **14.7±2.9 / 8.31±0.43 / .7827 / 7.59 / 19.72**；A1 random 12.3/3.18；A2 TTC 13.3/3.45；A3 generic contact 14.0/4.55；A4 no guidance 4.3/3.50。Diffusion Planner A0 Full **23.0±1.0 / 5.26±0.89 / .7857 / 7.52 / 19.66**；A1 7.7/4.37；A2 11.0/4.28；A3 17.3/4.04；A4 9.0/3.31 | nuScenes 100 dev scenes, 7s, 3 seeds, n=300/planner |
| Headline/VLM | 5 planners×100 nuScenes+100 nuPlan：初始目标接触 **3/4** dataset-planner 组匹配/超过 SAFE-SIM；Target-BG 和 Body OR **全 4 组**降低；48-case VLM 筛查全 reasonable、3 controls 可区分；但无独立人工标签、统计泄露异常、1 个数值口误（0.67 vs 0.698m）、18/36 extension reasons 用未给阈值“normal”；仅补充不替代轨迹检查 | 未实测 |
| 局限 | 主队列 82% longitudinal、无 C5 merge；nuScenes 42/100 fallback geometry；nuPlan 用冻结 nuScenes generator + target-domain adapter/prior/calibration；外部 nuScenes/nuPlan/trajdata/spline-planner/planner checkpoints/request manifests/cohorts 未包含；CPU-only 未验证；需 NVIDIA GPU/CUDA11.7/Python3.8/torch1.13.1/numpy1.23.4；混合 CC BY-NC 4.0 SAFE-SIM/CCFM + NVIDIA NC；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `HaoyunT/CrashDojo` main commit `e9dc83b79dd17d941d49208ae84c78db52eece49`（2026-11-22T06:44:21Z；created 2026-11-14T05:47:04Z；API size 4,127KB；4 stars/0 forks；根 Apache-2.0 LICENSE 11,395B；tree 870 entries/754 blobs/9,342,114B raw）；curated snapshot 6 根文件+`code/` 752 文件/7,416,086B（684 Python/155,393 行；23 YAML/2 YML/21 MD/7 TXT/7 no-ext/3 JSON/3 SH/2 TEX）；排除 2 张图片/1,926,028B；无权重/checkpoint/数据。**混合许可**：root/CCDiff Apache-2.0；`baselines/safe_sim/` SAFE-SIM 与 `ccdiff/planners/vendor/` CCFM 为 **CC BY-NC 4.0** 非商用；`planners/tuplan_garage/` Apache-2.0；继承 NVIDIA traffic-behavior-simulation 文件保留 **NVIDIA Source Code License-NC** notices；`NOTICE`/`THIRD_PARTY_NOTICES.md`/`LICENSES/` 齐全。外部 nuScenes/nuPlan/trajdata/spline-planner/planner checkpoint 各自条款未下载。
2. **代码级检查**：684 Python AST 通过；25 YAML `safe_load`（23 `.yaml`+2 `.yml`）；3 JSON（`configs/experiments.json` 6 suites source_snapshot、`paper_runtime.json` paper_runtime_v1、`legacy/metric_contract.json` crashdojo_metric_contract_v1 frozen）；3 SH `bash -n`；`setup.py`/`environment.yml`（Python3.8/torch1.13.1/torchvision0.14.1/pytorch-cuda11.7/numpy1.23.4）；纯 Python `unittest tests.test_request_loader_compat` **8 tests OK**、`tests.test_train_cli` **2 tests OK**；`paper_summaries/analysis/seed_summary_bounds.py` 输出 JSON（n_seeds=3/8 rows），`contact_count_ranges.py` JSON（20 rows）通过；`tests/test_ablation_alignment.py`/`test_paper_runtime_contract.py` import torch 未运行；`ccdiff`/`tbsim`/`trajdata` import 不可用；未下载数据/权重，未跑 GPU/CUDA/CARLA；无 `__pycache__`/`.pyc`。
3. **边界**：CrashDojo 是 **nuScenes/nuPlan 上的闭环安全考官/对抗交通生成器**（依赖 CCDiff/tbsim/trajdata、nuScenes/nuPlan 数据和外部 planner 环境），不是 CARLA/B2D/S7 6V 策略或 S5 教师；无 fixed-rig 6V/LiDAR/radar、无 CARLA0.9.16/B2D0.0.4/S5 runtime/LEAD；主队列偏 longitudinal、无 merge，nuScenes fallback 几何；VLM 筛查无独立人工标签且 controls 可被统计泄露；CPU-only 未验证，需 GPU/CUDA11.7/Python3.8/torch1.13.1；混合非商用/NC 许可。

---

## 4. 对 S7/S5 的判断

**S7/S5：闭环安全评测 / 事故证据场景生成方法 watchlist，不是部署候选/教师。**
- 可借鉴：① **把“测什么交互”与“怎么生成轨迹”分开**：离线事故证据排序固定 actor/机制/参数/时序，在线只让世界模型轨迹随 ego 反应调整，避免固定轨迹不反应或重规划改掉原意；② 机制族 C1–C5（纵向减速/换道/侵入返回/交叉/汇入）与 **request clock**、candidate prefix 检查；③ 安全评测同时看 **目标接触 + 附带碰撞 Target-BG/Body OR + 运动分布 W1/JSD/MMD/ADE/FDE**，避免只冲撞率；④ 组件研究证明 actor 选择/证据排序重要（Diffusion Planner Full CR 23.0 vs random 7.7/TTC 11.0）；⑤ 48-case VLM screen 的 caveat 提醒自动 plausible 标记不能替代轨迹数值检查。
- 不可直接用于 S7/S5：依赖 nuScenes/nuPlan + CCDiff/tbsim/trajdata/外部 planners，非 CARLA0.9.16/B2D0.0.4；无固定 rig 6V/LiDAR/radar 或 S5 construction；无 weights/数据/planner checkpoints；CPU-only 未验证、需 GPU/CUDA11.7/Python3.8/torch1.13.1；主队列 82% longitudinal/no merge 且 nuScenes 42% fallback；混合 CC BY-NC 4.0（SAFE-SIM/CCFM）和 NVIDIA NC；不是驾驶策略或 S5 runtime/teacher，也无 active_scenarios/ConstructionObstacle/InvadingTurn/LEAD 集成。**不改变 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. CPU-only 校验

`experiments/ad_models/test_crashdojo_contract.py` 已运行通过（CPU-only 读 snapshot/论文/代码元数据、静态检查、纯 Python unittest 与 paper_summaries 脚本，无 GPU/权重/数据/模型）：
- 684 Python AST、25 YAML safe_load、3 JSON、3 SH `bash -n`、纯 Python unittest 8+2 tests OK、paper_summaries JSON 通过；torch 缺失未运行 torch 依赖测试/import；无 `__pycache__`/`.pyc`。
- 事实文件：`repos/ad_models/crashdojo/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（752 文件/7,416,086B；`cpu_check_output.txt` 与测试 stdout 一致）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.35682v1、2026-11-26、cs.RO、24 pages/5 figures/12 tables comments、HTML 12 编号表/5 图、paper CC BY 4.0、6 作者/6 单位；
- GitHub `HaoyunT/CrashDojo` main commit `e9dc83b...`、root Apache-2.0 + 混合 CC BY-NC 4.0（SAFE-SIM/CCFM）+ NVIDIA NC notices、tree 870 entries/754 blobs/9,342,114B、curated snapshot 752 文件/7,416,086B（684 Python/155,393 行）、排除 2 图片/1,926,028B；无权重/数据；
- 纯 Python 8+2 unittest 与 paper_summaries 脚本通过；684 AST/25 YAML/3 JSON/3 SH 通过；论文方法/Table 2–4 数值/局限/许可；未实测。

### 没证明

- nuScenes/nuPlan 数据、trajdata/spline-planner/planner 环境/checkpoints、generator 权重、training/closed-loop rollouts/25-metric 复现、需 torch 的 tests/import、VLM 48-case 复跑；CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD 迁移。**未实测**。
