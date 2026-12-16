# Improving Obstacle Avoidance in NoMaD：训练无关 goal-fusion 重加权 + 专家引导编码器微调（Waterloo，CARLA 闭环视觉导航；CC BY 4.0；paper-only 无代码；S7/S5 避障/导航 watchlist）

更新：2026-12-16  
来源：arXiv **2612.14329v1**（2026-12-09；cs.RO/cs.CV；paper **CC BY 4.0**；abs 无 venue/acceptance；HTML 全文解析，6 表 I–VI/5 图；PDF 下载超时/部分，未完整审计）；作者 Tzuhsuan Huang、Yi-Tian Hong、Zihao Wang（University of Waterloo）；无 abs/HTML 代码/数据/项目链接，GitHub 标题/作者检索 **0 匹配**（2026-12-16），无公开代码/权重/演示数据；snapshot 仅 4 元数据文件；无 GPU/CARLA 本地运行（**未实测**）。  
结论先行：该文研究 **NoMaD（goal-conditioned 视觉导航 diffusion policy）在 CARLA 闭环中的避障失败**并给两种改进（非 AD 端到端 fixed-rig planner/新 CARLA benchmark）。NoMaD：4 帧连续 RGB 观测 + goal image，经观测/目标 encoder 和 Transformer 得到观测 token `c_{t-3}..c_t` 与 goal-fusion token `c_g`；原 context `z=1/5(sum_{i=0..3} c_{t-i}+c_g)`；diffusion head 从高斯噪声采样 8 条候选轨迹，车辆动作为 8 步归一化 2D 运动增量，部署用原始 NoMaD PD controller。分析：障碍响应 onset（Table I）early CNN **29.46m**→final CNN pre-GAP 23.90m→after GAP 21.50m→observation token **19.70m**；固定姿态位置分类准确率 early block2 **85.19%**/middle block8 **78.52%**；障碍区域特征放大（Table II）baseline/early/middle/deep 均 **0/9** 通过，说明多数失败没有任何候选避开障碍，而合适 conditioning 能让冻结 diffusion policy 产生避障轨迹。方法一 **training-free goal-fusion 重加权**：`z_ours=1/6(sum_{i=0..3} c_{t-i}+2c_g)`（goal-fusion token 权重加倍，每观测 token 相对权重从1/5降为1/6），仍采样8条候选，无重训。方法二 **expert-guided 微调**：混合专家在 CARLA 中结合 NoMaD + **Depth Anything V2** 单目深度 + safety filtering + **Hybrid A*** + **MPPI**，仅在 Town10HD_Opt 收集成功无碰撞 episode（失败/碰撞丢弃）；V2 固定障碍布局58 episodes/21,967 windows + V3 移动障碍位置118 episodes/44,312 windows，总 **176 episodes/66,279 windows**；训练 **57,912 windows/153 episodes**、验证 **8,367 windows/23 episodes**（含 held-out V3 障碍几何）；样本为连续4帧 RGB+goal image→8步归一化2D运动增量。两微调变体均从原 NoMaD 独立开始：**diffusion-only**（image encoders+Transformer 冻结，diffusion head 可训 **3.85M** params、lr1e-5、batch8、clip1.0、best epoch3/6、val MSE0.001519）；**encoder-only**（image encoders+Transformer 可训 **15.18M** params、diffusion head 冻结、lr1e-6、batch8、clip1.0、best epoch10/10、val MSE0.001527）。测试时均只用原 NoMaD PD controller，不用 Hybrid A*/MPPI/depth 在线。评测（CARLA，版本未在 HTML 中说明）：training-free 在 Town03/Town04/Town05 各27 episodes（共81；成功=避开障碍且保持在车道边界内）；Town10HD_Opt 匹配60 trials（3障碍尺寸×4纵向±1.5m/横向±0.15m偏移×5 diffusion seeds 30–34，每个尺寸20 trials/模型；成功=无碰撞到达 goal 2.5m 内，road-boundary 违规另记）；Town04 spawn85/Town05 spawn102 各3尺寸×10 seeds=60 trials/方法（成功=避开障碍且保持在车道边界内）；混合专家作参考。结果（论文，未实测）：**Table IV training-free Town03/04/05** baseline 8/27(29.6%)、4/27(14.8%)、4/27(14.8%) 总 **16/81(19.8%)**→重加权 18/27(66.7%)、5/27(18.5%)、11/27(40.7%) 总 **34/81(42.0%)**；**Table V Town10HD_Opt 60 trials** original NoMaD small2/20(10.0%)/medium0/20/large4/20(20.0%) 总 **6/60(10.0%)**；diffusion-only small6/20(30.0%)/medium19/20(95.0%)/large19/20(95.0%) 总 **44/60(73.3%)**；encoder-only small **16/20(80.0%)**/medium16/20(80.0%)/large15/20(75.0%) 总 **47/60(78.3%)**（encoder-only 小障碍 +50pp vs diffusion-only，但中/大障碍 −15/−20pp，总多3次成功）。**Table VI Town04/Town05/overall** original **26.7%/3.3%/15.0%**；training-free **36.7%/43.3%/40.0%**；encoder fine-tuning **50.0%/66.7%/58.3%**；混合专家 **90.0%/76.7%/83.3%**；Table III 微调设置见上。局限（论文自述）：相机 FOV 与障碍尺寸影响导航（更宽 FOV 利于小障碍但损害大障碍）；中等障碍对学习型方法仍难；深度估计错误影响轨迹安全评估与专家演示质量；评测仅限两个 CARLA town 的固定障碍位置，未知场景泛化未测；CARLA 版本未说明；无代码/权重/演示。**S7/S5 避障/导航策略 watchlist（非 S7 fixed-rig6V planner/S5 teacher；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。**

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Improving Obstacle Avoidance in NoMaD: Training-Free and Expert-Guided Fine-Tuning** |
| arXiv/状态 | **2612.14329v1**（2026-12-09；cs.RO/cs.CV；paper **CC BY 4.0**；无 venue/acceptance；HTML 全文解析 6表 I–VI/5图；PDF 部分未完整审计） |
| 作者/单位 | Tzuhsuan Huang、Yi-Tian Hong、Zihao Wang（University of Waterloo） |
| 代码/数据 | **paper-only**：abs/HTML 无代码/数据/项目 URL；GitHub 标题/作者检索 0（2026-12-16）；无公开代码/权重/演示；外部 CARLA-tuned NoMaD/Depth Anything V2/Hybrid A*/MPPI 独立条款 |
| 依赖/运行 | CARLA 闭环（版本未说明）、NoMaD CARLA-tuned checkpoint、Depth Anything V2、Hybrid A*、MPPI、PD controller；无本地 GPU/CARLA |

---

## 2. 方法/结果（论文，未实测）

- **方法/评测**：见上（NoMaD diffusion policy context、training-free goal-fusion 重加权、混合专家 Town10HD_Opt 演示、diffusion-only/encoder-only 微调、Town03/04/05/Town10HD_Opt 闭环协议）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table I/II 分析 | onset early CNN29.46m→final pre-GAP23.90→after GAP21.50→observation token19.70m；位置准确率 early block2 85.19%/middle block8 78.52%；障碍区域特征放大 baseline/early/mid/deep **0/9** | 多数失败无候选避障，合适 conditioning 可激活冻结 diffusion policy |
| Table IV training-free Town03/04/05 | baseline 8/27(29.6%)、4/27(14.8%)、4/27(14.8%) 总 **16/81(19.8%)**；重加权 18/27(66.7%)、5/27(18.5%)、11/27(40.7%) 总 **34/81(42.0%)** | 各27 episodes，成功=避开障碍且车道内 |
| Table V Town10HD_Opt 60 trials | original **6/60(10.0%)**（small2/20 10% medium0/20 large4/20 20%）；diffusion-only **44/60(73.3%)**（30/95/95%）；encoder-only **47/60(78.3%)**（80/80/75%） | encoder-only 小障碍 +50pp vs diffusion-only，中/大 −15/−20pp；成功=无碰撞到 goal 2.5m 内 |
| Table VI Town04/Town05/overall | original 26.7/3.3/**15.0%**；training-free 36.7/43.3/**40.0%**；encoder fine-tuning 50.0/66.7/**58.3%**；混合专家 NoMaD+Hybrid A*+MPPI 90.0/76.7/**83.3%** | 每方法60 trials（3尺寸×10 seeds/town） |
| Table III 微调设置 | diffusion-only 3.85M params/lr1e-5/epoch3-6/valMSE0.001519（encoders+Transformer冻结）；encoder-only 15.18M/lr1e-6/epoch10-10/valMSE0.001527（diffusion head冻结） | batch8 clip1.0；测试仅 NoMaD+PD，无在线 hybrid/depth |
| 局限/边界 | FOV 与障碍尺寸 tradeoff；中等障碍难；深度错误影响安全评估/专家数据；仅两个 CARLA town 固定障碍位置；CARLA 版本未说明；无代码/权重/演示 | 非 fixed-rig6V/radar/6×2/B2D/S5 work-zone/LEAD |

---

## 3. 代码级审计/许可/边界

1. **可用性**：abs/HTML 无代码/数据/项目链接；GitHub 检索 **0 匹配**（2026-12-16）；无代码/权重/演示；snapshot 仅 4 元数据文件；`test_nomad_obstacle_contract.py` 静态检查通过；无 GPU/CARLA。
2. **许可**：paper **CC BY 4.0**；无公开代码/权重/数据许可；NoMaD/CARLA-tuned checkpoint/Depth Anything V2/Hybrid A*/MPPI/CARLA 条款独立。
3. **边界**：NoMaD goal-conditioned 视觉导航（RGB+goal image、8步2D运动增量、PD controller），非 AD fixed-rig6V/radar/6×2 planner/controller；CARLA 版本未说明；Town03/04/05/Town10HD_Opt 固定障碍位置；无 S5 work-zone/LEAD 语义；无本地 GPU/CARLA。

---

## 4. 对 S7/S5 的判断

**S7/S5：避障/导航策略 watchlist，不是部署候选/教师。**
- 可借鉴：① inference-time conditioning token 重加权（goal-fusion 权重加倍）作为零训练基线；② 冻结 diffusion policy 需要合适 conditioning 才能采样避障轨迹的分析；③ 混合专家（NoMaD+Depth Anything V2+safety filtering+Hybrid A*+MPPI）生成成功演示，encoder-only vs head-only 微调按障碍尺寸的 tradeoff；④ 明确报告 FOV/障碍尺寸/深度/固定障碍位置局限。
- 不可直接用于 S7/S5：视觉导航非 fixed-rig6V/雷达/6×2/B2D/S7 planner；无 S5 work-zone/LEAD；无代码/权重/演示；CARLA 版本未说明；Town04/05 固定障碍位置小规模评测；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_nomad_obstacle_contract.py` 已运行通过（读 snapshot/论文/HTML/GitHub API 元数据事实，CPU only，无 GPU/CARLA/数据集/权重）：

```text
OK: NoMaD obstacle-avoidance paper-only metadata/license contract check (CPU only).
  arXiv 2612.14329v1 (2026-12-09, cs.RO/cs.CV, CC BY 4.0, no venue; University of Waterloo; HTML full parsed 6 tables I-VI/5 figures; PDF partial/timeout)
  paper-only: no code/data/project URL on abs/HTML; GitHub title/author search 0 (2026-12-16); snapshot 4 files; no code/weights/demos; no GPU/CARLA
  method: NoMaD goal-conditioned visual navigation diffusion policy; baseline context z=1/5(sum4 obs tokens+goal fusion token), 8 sampled traj; training-free goal-fusion double weight z=1/6(sum4+2goal); analysis onset early CNN29.46m→observation token19.70m, obstacle-region amplification0/9; expert-guided encoder-only fine-tuning15.18M lr1e-6 (diffusion-only3.85M lr1e-5) from hybrid expert NoMaD+Depth Anything V2+Hybrid A*+MPPI Town10HD_Opt 176 episodes/66,279 windows; train57,912/153ep val8,367/23ep; test time only NoMaD+PD
  results (paper): Town03/04/05 training-free16/81(19.8%)→34/81(42.0%) (Town03 29.6→66.7%, Town04 14.8→18.5%, Town05 14.8→40.7%); Town10HD_Opt 60 trials original6/60(10.0%), diffusion-only44/60(73.3%), encoder-only47/60(78.3%); Town04/Town05 60 trials original15.0%, training-free40.0%, encoder fine-tune58.3%, hybrid expert83.3%; limitations FOV/obstacle-size tradeoff, medium obstacles, depth errors, defined obstacle positions in two towns
  caveats visual navigation obstacle-avoidance in CARLA towns not fixed-rig6V/radar/6×2/B2D/S5 work-zone/LEAD; no code/weights/demos, CARLA version not stated; obstacle-avoidance/navigation-policy watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/nomad_obstacle/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.14329v1、cs.RO/cs.CV、CC BY 4.0、作者/单位、无 venue；HTML 全文6表/5图解析；
- 无代码/数据链接、GitHub 检索0；无代码/权重/演示；
- NoMaD 避障方法/分析/结果/局限与无 CARLA0.9.16/fixed-rig/S7/S5 边界。

### 没证明

- 代码/权重/演示可复现、CARLA/NoMaD 闭环复现、Hybrid A*/MPPI/Depth Anything V2 专家复现、GPU/CARLA 时间/显存测量、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.14329>
- <https://arxiv.org/html/2612.14329v1>
- `repos/ad_models/nomad_obstacle/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_nomad_obstacle_contract.py`
