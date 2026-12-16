# NavHumans：安全关键行人-自车冲突场景生成与 3DGS 闭环后训练/评测（Qualcomm AI Research/TUM；CC BY 4.0；paper-only 无代码；VRU safety-critical scenario watchlist）

更新：2026-12-16  
来源：arXiv **2612.24126v1**（2026-12-15；cs.CV；HTML 全文 **7 表/10 图**；paper **CC BY 4.0**；abs 无 venue/comments；PDF content-length 26,716,844B 未完整下载，页数未本地核验）；作者 Mariia Gladkova（实习于 Qualcomm AI Research）、Jens Petersen、Shashanka Venkataramanan、Davide Abati、Daniel Cremers、Amirhossein Habibian（Qualcomm AI Research, Netherlands；Technical University of Munich）；**paper-only**：abs/HTML 无代码/数据/项目 URL；GitHub 检索 NavHumans **0 匹配**（2026-12-16）；HTML 中 HuggingFace 链接 `nvidia/PhysicalAI-WorldModel-Synthetic-Autonomous-Driving-Scenarios` 为外部参考数据 [25]，不是 NavHumans 发布；snapshot 仅 4 元数据文件；无 WorldEngine/NAVSIM/3DGS/权重/数据/GPU/CARLA 本地运行（**未实测**）。  
结论先行：NavHumans 是**面向行人-自车冲突的安全关键场景生成管线 + 277 场景 3DGS 真实场景闭环 benchmark**（非 planner/CARLA 环境）：从 WorldEngine 中 NAVSIM navtest rare-event 子集 **288 个候选场景**出发，用 **LHM++** 3DGS/SMPL 人体重建 + **GENMO** 文本驱动动画构建动画行人库；程序化生成与原始录制 ego 轨迹相交的行人轨迹，通过运动学放置/运动/**可行性检验**（冲突、制动响应、无碰撞可避让）确保自车有足够反应时间；再用对比度匹配/阴影投影协调外观；277 个场景通过检验（11 个因自车静止/密集交通等无法给出无碰撞行人轨迹而排除）。定义 **NavHumans (hard)** 子集 = 24 个可用制动时间 <3s 的场景。评测采用 **event-centered closed-loop (EC-CL)**：以行人首次移动 ≥0.25m 的帧为 `t_e`，评分窗口 `[t_e−1.5s, t_e+4.5s]`（截断至序列长度），反应式 IDM 其他车辆，指标 **H-Collisions / PDMS / TTC / Progress**；碰撞行人即使非车头接触也自动记 at-fault。后训练：VADv2 与 DriveVLA-W0 用 1k 生成场景 +441 原场景；AutoVLA 用 4,398 生成场景（GRPO 组过滤）+1,388 原场景；视觉编码器冻结；VADv2 对 8,192 词表轨迹算 PDM 子分数 + BCE 头（生成场景 imitation loss=0）；DriveVLA-W0 冻结 Emu3 VLM 主干、flow-matching action expert 用 pseudo-GT 监督 + 8 候选组内奖励加权阶段（安全/路线可行性/软 TTC）；AutoVLA 全 LM SFT（只有 pseudo-GT 轨迹、无推理 token）+ rank-16 LoRA GRPO（16 候选闭环 rollout、碰撞行人惩罚、仅保留有无碰撞且非零 progress 候选的组）；WorldEngine 闭环 MTGS 3DGS 渲染，LQR 运动学自行车跟踪，2Hz 规划 0.5s。补充：10Hz 单独生成集（1,026 生成 +1,182 原生，20 epochs）微调 Alpamayo1.5；Qwen2.5-VL-3B/AutoVLA 行人正检测 ≥50% 帧统计。结果（论文，未实测）：**Table2 277 全量 /24 hard，H-Collisions%/PDMS/TTC/Progress**：VADv2 28.88/33.99/61.01/15.15 → +data **7.22/53.92/90.97/12.45**，hard 50.00/29.89/41.67/15.89 → **20.83/48.33/75.00/15.17**；DriveVLA-W0 47.29/12.29/36.75/10.38 → **20.14/41.56/71.55/19.01**，hard 62.50/7.70/20.83/6.15 → **42.50/37.89/51.67/18.28**；AutoVLA 58.19/10.84/30.25/8.93 → **43.83/18.38/43.10/11.20**，hard 79.17/8.59/15.83/9.27 → **41.67/29.63/50.00/14.62**。**Table3 数据生成消融（VADv2，1k 生成场景）**：baseline 28.88/33.99/61.01/15.15；random placement 13.36/47.40/83.39/10.74；no feasibility check 8.30/50.45/87.73/10.53；ChatSim-style 14.80/48.69/75.81/13.60；**Ours 7.22/53.92/90.97/12.45**。**Table4 无插入行人同 277 场景**（PDMS/Collisions%/TTC/Progress）：VADv2 65.59/5.42/90.61/54.23 → 65.54/3.61/92.78/39.10；DriveVLA-W0 45.57/14.44/83.39/42.57 → **68.42/2.53/95.31/56.33**；AutoVLA 51.77/9.39/88.09/48.73 → 58.38/7.58/89.89/51.81。**Table5 10Hz Alpamayo1.5**：H-Collisions%/PDMS，277 插值 41.16/15.81 → 40.07/16.76；原生 240 场景 51.25/14.70 → 49.17/18.60（论文称碰撞场景 114→111 /123→118，降幅小，归因域差/相机设置）。**Table6 行人正检测**：Qwen2.5-VL-3B 277/277；AutoVLA base 190/277 → finetuned 192/277。**Table7 评测协议**：NAVSIM v1 单 query 固定 4s 模拟计划 vs PDM-Closed 参考；WorldEngine 固定窗口执行 ego vs 记录参考；EC-CL `[−1.5,+4.5]s` 事件窗口执行 ego vs 记录参考，任何行人接触 at-fault，且 WorldEngine/EC-CL 用乘性 progress gate。局限：每场景仅单一行人且运动预定义、不对 ego 反应；无多行人/行为模型；3DGS/NAVSIM 非 CARLA；10Hz 域差使 Alpamayo1.5 碰撞改善小；无公开代码/数据/权重；无 CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone/LEAD。**S7/S5 VRU/pedestrian 安全关键场景生成与闭环评测 watchlist**（3DGS 插入 + 可行性/制动时间检查、277 场景 EC-CL+24 hard、后训练碰撞下降 28.9→7.2/47.3→20.1；可借鉴 S5 VRU/施工区压力测试与 S7 评测设计；非 S7 fixed-rig 可部署/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **NavHumans: Safety-Critical Pedestrian Scenarios for Post-Training and Closed-Loop Evaluation** |
| arXiv/状态 | **2612.24126v1**（2026-12-15；cs.CV；HTML 7 表/10 图；paper **CC BY 4.0**；无 venue/comments；PDF 26,716,844B 未完整下载，页数未核验） |
| 作者/单位 | Mariia Gladkova（Qualcomm AI Research 实习）、Jens Petersen、Shashanka Venkataramanan、Davide Abati、Daniel Cremers、Amirhossein Habibian（Qualcomm AI Research, Netherlands；Technical University of Munich） |
| 代码/数据 | **paper-only**：abs/HTML 无代码/数据/项目 URL；GitHub 检索 NavHumans **0**（2026-12-16）；HF 链接是外部 `nvidia/PhysicalAI-WorldModel-Synthetic-Autonomous-Driving-Scenarios` [25]，非 NavHumans；snapshot 4 元数据文件；外部 NAVSIM/WorldEngine/MTGS/LHM++/GENMO/ChatSim/PhysicalAI-Synth/planner checkpoints 条款独立 |
| 运行/数据 | 3DGS/WorldEngine 闭环（NAVSIM navtest rare-event 子集；MTGS 重建）；2Hz planners；10Hz Alpamayo1.5 补充；无本地 WorldEngine/NAVSIM/3DGS/GPU/CARLA |

---

## 2. 方法/结果（论文，未实测）

- **方法/协议**：见上（288→277 场景 +24 hard；LHM++/GENMO 动画行人；运动学可行性/制动检查；对比度/阴影；EC-CL `[−1.5,+4.5]s`；VADv2/DriveVLA-W0/AutoVLA/Alpamayo1.5 后训练与检测）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table2 闭环 277 /24 hard | VADv2 28.88/33.99/61.01/15.15 → **7.22/53.92/90.97/12.45**（hard 50.00→20.83/PDMS29.89→48.33）；DriveVLA-W0 47.29/12.29/36.75/10.38 → **20.14/41.56/71.55/19.01**（hard 62.50→42.50/7.70→37.89）；AutoVLA 58.19/10.84/30.25/8.93 → **43.83/18.38/43.10/11.20**（hard 79.17→41.67/8.59→29.63） | H-Collisions%/PDMS/TTC/Progress；5 次评测均值 |
| Table3 生成消融 | baseline 28.88/33.99/61.01/15.15；random 13.36/47.40/83.39/10.74；no feasibility 8.30/50.45/87.73/10.53；ChatSim-style 14.80/48.69/75.81/13.60；**Ours 7.22/53.92/90.97/12.45** | VADv2 1k 生成场景；Ours 碰撞最低/PDMS/TTC 最高但 progress 12.45 最低 |
| Table4 无插入行人 | VADv2 65.59/5.42/90.61/54.23→65.54/3.61/92.78/39.10；DriveVLA-W0 45.57/14.44/83.39/42.57→**68.42/2.53/95.31/56.33**；AutoVLA 51.77/9.39/88.09/48.73→58.38/7.58/89.89/51.81 | 同 277 场景移除行人；VADv2 更保守（progress 降） |
| Table5/6 10Hz 与检测 | Alpamayo1.5 interp 277 H-Coll/PDMS 41.16/15.81→40.07/16.76；native 240 51.25/14.70→49.17/18.60；Qwen2.5-VL-3B 277/277；AutoVLA base190→ft192/277 | 10Hz 改善小（域差）；检测非行动差距 |
| Table7 协议/局限 | EC-CL 事件窗 `[−1.5,+4.5]s`，任何行人接触 at-fault；单行人预定义非反应运动；无多行人/行为模型；3DGS/NAVSIM 非 CARLA；无公开代码/数据/权重 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：arXiv abs/HTML 无代码/数据/项目 URL；GitHub 检索 NavHumans **0 匹配**（2026-12-16）；HTML 的 HuggingFace 链接为外部 NVIDIA PhysicalAI-Synth 参考数据 [25]，不是 NavHumans 发布；snapshot 仅 4 元数据文件；`test_navhumans_contract.py` 通过；paper **CC BY 4.0**；外部 NAVSIM/WorldEngine/MTGS/LHM++/GENMO/ChatSim/PhysicalAI-Synth/planner checkpoints 条款独立；PDF 26.7MB 未完整下载；无权重/数据/本地运行。
2. **代码级边界**：无代码可 AST/执行/复现；Table2–7/后训练/场景生成/检测仅论文报告；无法生成 NavHumans 场景或接入 S7/S5。
3. **边界**：3DGS/WorldEngine 闭环 VRU/行人冲突场景生成+评测方法，非 planner/控制/6×2/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone；场景为单行人预定义非反应轨迹；10Hz 域差；无 S5 LEAD 施工区语义。

---

## 4. 对 S7/S5 的判断

**S7/S5：VRU/pedestrian 安全关键场景生成与闭环评测 watchlist，不是部署候选/教师。**
- 可借鉴：① 用 3DGS 真实场景 + 动画人体库做可控行人冲突插入，并以运动学可行性/制动时间保证“可避免”（288→277，24 hard <3s）；② 事件中心 EC-CL 窗口与 H-Collisions/PDMS/TTC/Progress，明确把任何行人接触记 at-fault；③ 生成场景同时用于 SFT/RL 后训练（VADv2/DriveVLA-W0/AutoVLA），碰撞降 28.9→7.2/47.3→20.1，且无插入行人场景不退化/部分改善；④ 消融显示 feasibility/placement 对结果显著（random 13.36/no-feasibility 8.30 vs ours 7.22），仅生成数量不够；⑤ 局限提醒单行人非反应、10Hz 域差、无代码/数据。
- 不可直接用于 S7/S5：仅 3DGS/NAVSIM/WorldEngine 闭环，无 CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone；无代码/数据/权重；非 S7 planner/S5 教师；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_navhumans_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/元数据，无代码/WorldEngine/NAVSIM/3DGS/GPU/CARLA/数据）：

```text
OK: NavHumans paper-only metadata/license contract check (CPU only).
  arXiv 2612.24126v1 (2026-12-15, cs.CV; HTML 7 tables/10 figures; CC BY 4.0; Qualcomm AI Research/TUM; no venue; PDF 26.7MB not downloaded)
  paper-only: no code/data/project URL; GitHub search 0 on 2026-12-16; HF link is external PhysicalAI-Synth reference; snapshot 4 metadata files; no weights/data; no 3DGS/WorldEngine/NAVSIM/GPU/CARLA
  method: procedure inserts animated LHM++/GENMO humans into 3DGS navtest/WorldEngine scenes (288->277 valid, 24 hard <3s); kinematic feasibility/braking checks + contrast/shadows; event-centered closed-loop EC-CL window [-1.5,+4.5]s, t_e displacement>=0.25m; H-Collisions/PDMS/TTC/Progress; post-train VADv2/DriveVLA-W0/AutoVLA; 10Hz Alpamayo1.5
  results (paper): Table2 VADv2 28.88->7.22 H-Coll/PDMS 33.99->53.92 (hard 50.00->20.83/29.89->48.33); DriveVLA-W0 47.29->20.14/12.29->41.56 (hard 62.50->42.50); AutoVLA 58.19->43.83/10.84->18.38 (hard 79.17->41.67); Table3 ours 7.22 vs random13.36/no-feasibility8.30/ChatSim14.80; Table4 no-inserted PDMS 65.59->65.54/45.57->68.42/51.77->58.38; Table5 10Hz interp41.16->40.07 native51.25->49.17; Table6 detection Qwen 277/277 AutoVLA190->192/277
  caveats single predefined non-reactive pedestrian; 3DGS/NAVSIM not CARLA; 10Hz domain gap; no public code/data/weights; not CARLA0.9.16/B2D/fixed-rig6V/S5; VRU safety-critical scenario generation/eval watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/navhumans/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.24126v1、cs.CV、HTML 7 表/10 图、CC BY 4.0、作者/单位、无 venue/comments；PDF 26.7MB 未完整下载；
- 无代码/数据/项目 URL，GitHub 检索 0，HF 链接为外部参考，snapshot 4 元数据文件，无权重/数据；
- 方法/结果/消融/无插入行人/10Hz/检测/协议/局限与无 CARLA0.9.16/B2D/fixed-rig6V/S5 边界。

### 没证明

- NavHumans 场景生成/benchmark 代码数据发布、WorldEngine/NAVSIM/3DGS/人体资产/planner checkpoints 下载、Table2–7/后训练复现、多行人反应行为、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.24126>
- `repos/ad_models/navhumans/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_navhumans_contract.py`
