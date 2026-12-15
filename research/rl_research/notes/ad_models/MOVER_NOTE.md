# MOVER：互补 event-routing（history sensitivity − temporal residual）；nuScenes L2 0.55/CR 0.12%；B2D BridgeDrive-LEAD DS 96.52±0.65 但与 uniform 差异不显著；无 code/weights

更新：2026-12-15  
来源：arXiv **2611.30022v1**（2026-11-23，21 页；cs.CV/cs.RO；paper license **arXiv nonexclusive-distrib 1.0**；arXiv metadata 无 venue/comments）、论文 PDF + supplementary；GitHub 搜索官方 repo 0 结果、无 code/weights/project page。只读/CPU；**未跑 GPU/CARLA/模型**。  
结论先行：MOVER 针对 residual BEV world model 的盲点——时间不变特征（等待行人、停驶车辆）在 temporal residual 路径中被抵消——提出**互补 event-routing**：用 N=8 个 learned spatial events（soft spatial masks，不是检测框/语义类）聚合 ego-aligned history；训练期**history-occlusion teacher** 从共享 history attention 中删去一帧过去观测（保留当前帧），测 event contextual representation 的敏感度 `v_j` 与 pooled temporal residual `d_j`，以 `c_j = z_j(v) − β z_j(d)`（β=1）定义 teacher 优先级分布；**student router** 从无扰动 history 单次前向预测同一分布（KL 蒸馏，λ_KL=1e-3），teacher 不增加推理成本；同一 fixed-mass routing 分布（ρ=0.25）同时缩放低秩未来 BEV 写入并偏置 route/content-compatible trajectory-conditioned event reading；ResWorld 仍提供 future BEV baseline。nuScenes（非 ⋄ 主设置，planner 不直接吃 ego status，但 CAN-bus 仍条件化 BEV encoder）VAD-style L2 **0.2845m/CR 0.0445%**、UniAD-style **0.5528m/CR 0.1172%**（ResWorld 0.65/0.23 → L2 −15%、CR −49%）；加 direct ego status ⋄ 为 0.24/0.03% 与 0.50/0.09%。推理仅增 **+4.1ms/帧 RTX3090**（42.5ms，23.5FPS；296.3 GFLOPs +4.3%；Orin-X 70.5ms/1518MB/14.2FPS）。B2D 适配 **BridgeDrive–LEAD**（CARLA 0.9.15，original 220 routes，LEAD expert）：seed0 **DS 96.61/SR 90.00%（198/220）**，3 seeds **96.52±0.65 / 89.85±1.14%**，高于 uniform routing 95.92±0.40 / 88.64±0.46% 与 matched fine-tuning 95.58±0.42 / 88.18±0.79%；但 paired DS 差仅 **+0.60，95% CI [−0.47,1.67] 不显著**，仅 SR 相对 matched FT 区间 [0.37,2.97] 排除 0；作者明说超出 published BridgeDrive-LEAD 仅 0.18 DS（在 seed spread 内），这是**第二 planner 迁移**而非 closed-loop safety gain。多处 nuance：teacher 是 model-relative 非 object/causal 标签；Fig.1 中 static actors 路由概率 0.131/0.117 接近 uniform 0.125；traffic cohort 增益覆盖 static/dynamic/background 全部而非 selective static；fixed-checkpoint 路由替换仅使 waypoint 偏移 8.2mm/1.6mm，远小于 separately trained B0/B2 的 36.9–75.7mm → allocation 主要是训练期 routing prior。**无 code/weights/checkpoint**；无 6V/fixed-rig/CARLA agent/work-zone；方法 watchlist，非 S7 可部署。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **MOVER: Planning Beyond Motion** |
| arXiv/状态 | **2611.30022v1**（Submitted 2026-11-23；21 页；cs.CV/cs.RO）；arXiv metadata 无 comments/venue；PDF 无 venue/acceptance |
| 许可 | paper **arXiv nonexclusive-distrib 1.0**；无 code/weights license |
| 作者/单位 | Xiangyu Li, Yu Jiang, Tianyi Wang, Qixing Huang, Zhaomiao Guo（UT Austin）；Liang He（ETH Zurich）；通讯 Zhaomiao Guo |
| 代码/权重 | **无官方 repo/project page/code URL/weights**；GitHub search `MOVER Planning Beyond Motion` total_count=0；依赖外部 ResWorld（ICLR 2026）与 BridgeDrive/LEAD（ICLR 2026） |

---

## 2. 方法

- **基础模型**：ResWorld temporal residual BEV world model（ICLR 2026；MOVER 把 event-routing 接口写入其 BEV feature/轨迹读取）。
- **Events**：N=8 个 learned spatial summaries（默认 2×4 Gaussian grid prior）；每个 event 有 soft spatial mask `π_j(u)`，在 current frame 提取内容并在 ego-aligned history pool 对应区域，再经 shared history cross-attention 融合；events 是 overlapping learned regions，不是 detected object/semantic class。
- **Training-only teacher**：
  - 从共享 history attention read 中删去一个 sampled past frame（保留 current observation）；对 event j，`v_j` = event contextual representation 的 squared change（history sensitivity）；`d_j` = current 与 nearest history frame 之间 pooled temporal residual 的 squared norm；两者在 scene 内跨 events 标准化；
  - complementary score `c_j = z_j(v) − β z_j(d)`，β=1；高分 = 依赖 history 但 residual evidence 弱；定义 teacher priority distribution；
  - 注意：删帧会全局扰动 shared history tokens；两个信号覆盖的时间窗不同；teacher 只是 model-relative proxy，不是 object-level/causal 标签。
- **Student router**：从 unperturbed history 一次前向预测 teacher priorities；KL 蒸馏 `λ_KL=10^-3`；teacher 推理时禁用，无额外前向成本。
- **Allocation**：fixed total routing mass `r_j = ρ N q_j^S`，ρ=0.25；同一概率分布：
  1. 缩放未来 BEV features 的低秩 residual write；
  2. 作为 trajectory-conditioned event reading 的 route/content-compatible attention prior；
  ResWorld 仍提供 future BEV baseline；allocation 只是重分配 influence，不删除 events。
- **Losses**：`L = L_base + λ_KL L_KL + λ_pos L_pos + λ_clr L_clr`；`L_pos` 为累计轨迹位置；`L_clr` 用未来 actor annotations 做 clearance（0.2m expansion margin，λ_clr=20）；推理只用 unperturbed history，不用未来标注。
- **输入/输出**：nuScenes 6 camera + CAN-bus features；主 non-⋄ planner **不直接吃 ego status**（CAN-bus 仍条件化 BEV encoder），⋄ 版本加 direct ego status；BEV 200×200 cells、C=256、F=4 帧、N=8；输出 trajectory。B2D 适配在 BridgeDrive–LEAD BEV/读入接口上，CARLA 0.9.15、original 220-route、LEAD expert supervision、3 paired seeds。
- **训练**：AdamW base lr 1e-5/wd 0.01；localized comparison 3 epochs + 每 routing 策略额外 4 epochs；论文未报告训练 GPU 数/时长。

---

## 3. 结果（论文报告，未复现）

| 项 | 结果 |
|---|---|
| nuScenes 主设置 non-⋄（无 direct planner ego status） | VAD-style **L2 0.2845 m / CR 0.0445%**；UniAD-style **L2 0.5528 m / CR 0.1172%**；ResWorld 0.35/0.07、0.65/0.23；L2 降约 19%/15%，UniAD CR 0.23%→0.12%（15,357 obs-horizon 中 18 个 endpoint collisions） |
| nuScenes ⋄（direct ego status） | VAD-style 0.24 m / 0.03%；UniAD-style 0.50 m / 0.09% |
| B2D 220 closed-loop（BridgeDrive–LEAD/CARLA0.9.15/LEAD expert） | MOVER seed0 **DS 96.61 / SR 90.00%（198/220）**，Effi 206.81 / Comfort 19.47 / 五能力均值 84.32（overtaking100/merging85/emergency brake95/give way50/traffic signs91.58）；3 seeds **DS 96.52±0.65 / SR 89.85±1.14%**（seeds 96.61/90.00、95.83/88.64、97.12/90.91）；uniform routing 95.92±0.40 / 88.64±0.46%；matched fine-tuning 95.58±0.42 / 88.18±0.79%；published BridgeDrive–LEAD 96.34±0.55 / 89.25%；本地未改 base seed0 95.35/87.73 |
| B2D paired 统计 | DS vs uniform **+0.60**（SD0.43，95% CI **[−0.47,1.67]** 不显著；seed +0.36/+0.35/+1.10）；SR +1.21pp CI[−1.13,3.55]；vs matched FT DS +0.94 CI[−0.15,2.02]；vs matched FT **SR +1.67pp CI[0.37,2.97]**；作者强调仅比 published mean 高 0.18 DS，在 seed spreads 内，非 closed-loop safety gain |
| B2D seed0 failures（220 routes） | 22 unsuccessful（10.00%）；vehicle collision 9（4.09%）、pedestrian collision 1（0.45%）、static-object collision 0、red-light violation 2（0.91%）、stop-sign violation 0、emergency-vehicle yielding violation 5（2.27%）、runtime termination 2（0.91%）、route deviation record 3、outside-route lane violation 1 |
| nuScenes 组件消融（VAD/UniAD L2 m） | A0 0.3137/0.6037 → A1 0.2970/0.5752 → A2 0.2894/0.5621 → A3 0.2923/0.5649 → A4 0.3012/0.5815 → A5 0.2845/0.5528 |
| routing / teacher 消融（VAD/UniAD L2；CR） | B0 uniform/uniform 0.3214/0.6285，0.0689/0.1888% → B1 learned/uniform 0.3021/0.5842，0.0581/0.1563% → B2 learned/learned **0.2845/0.5528，0.0445/0.1172%**；teacher S0 none 0.3111/0.6073；S1 residual-only −z(d) **0.3238/0.6314（比 S0 更差）**；S2 sensitivity-only 0.3021/0.5864（UniAD CR 不降）；B2 complementary 最好 |
| 推理 profile（Table 11，nuScenes 6cam 200×200 C256 F4 N8 batch1） | ResWorld 284.2 GFLOPs，38.4ms RTX3090 / 24.6ms RTX4090 / 62.5ms Orin-X，1450MB；MOVER **296.3 GFLOPs（+4.3%）**，**42.5ms RTX3090（+4.1ms，23.5 FPS）** / 27.2ms RTX4090（36.8 FPS）/ 70.5ms Orin-X（14.2 FPS），1518MB（+4.7%）；RTX FP16、Orin TensorRT FP16 |

---

## 4. 代码级/可审计性发现

1. **无 code/weights/checkpoint/project page**：GitHub 搜索 total 0；论文无 code URL；ResWorld 与 BridgeDrive/LEAD 是外部项目；无法验证实现、输入预处理、训练循环、checkpoint 加载、B2D 适配代码或复现指标；无 license 可审（paper 仅 arXiv nonexclusive）。
2. **Teacher 只是 model-relative proxy**：作者明确说明删帧对 shared history tokens 全局扰动、两个信号时间窗不同；不是 object-level 或因果相关性标签；静止 actor 不会自动高优先级。
3. **实际静态 actor 路由接近 uniform**：Fig.1 中等待行人与停驶 junction 车辆在 8 events 下路由概率 0.131/0.117，接近 uniform 0.125；traffic cohort 消融显示增益是 broad：waiting pedestrians/stopped/partially occluded +0.12–0.14m L2、high-residual dynamic +0.17m、low-residual background +0.07m，**并非 selective 强化低 residual actor**。
4. **Allocation 主要是训练期 routing prior**：fixed-checkpoint 替换学生路由为 uniform 仅使 waypoint 偏移平均 8.2mm、换成 teacher 路由偏移 1.6mm，远小于 separately trained B0 vs B2 的 36.9–75.7mm；作者明说“不声称推理时 scene-specific allocation 必要”。
5. **统计谨慎**：nuScenes 无 seed variance；collision count 很小（B2 18 个 endpoint collisions；B0/B1/U1/A1 分别 29/31/23 等），精确二项 p=0.14/0.09，directional；B2D 3-seed DS 差 CI 跨 0；只有 SR 相对 matched fine-tuning 区间排除 0；published BridgeDrive–LEAD 与本轮未改 base 有配置差异（local unmodified 95.35 vs published 96.34±0.55）。
6. **传感器/场景范围**：nuScenes 6cam + 200×200 BEV + CAN features（主设置无 direct ego status）；B2D 继承 BridgeDrive–LEAD 协议，无 S7 fixed-rig 6V 标定/FOV/10Hz 契约、无 LiDAR/雷达接口、无 work-zone/S5；MOVER 本身不是 CARLA agent，B2D 适配 pump 到 BridgeDrive–LEAD；无 code 不能核对 B2D 实际 sensor/preprocess。

---

## 5. 对 S7/S5 的判断

**S7：方法 watchlist，不是可部署候选。**

- 无 code/weights/checkpoint/project page；B2D 适配依赖外部 BridgeDrive–LEAD/ResWorld 栈且无代码；无 fixed-rig 6V 接口；
- nuScenes 6cam 200×200 BEV profile 显示 RTX3090 42.5ms/帧（23.5FPS）是少见的 3090 友好推理成本，但这是 ResWorld/MOVER nuScenes 设置而非 S7 6V 10Hz 栈；
- B2D 220 DS 96.52 看似高，但相对 uniform routing 的 DS 增益不显著（CI 跨 0）、作者强调只是第二 planner 迁移/非 safety gain，且依赖 LEAD expert supervision；
- 可借鉴：**training-only occlusion-sensitivity teacher + student router**、**fixed-mass allocation 同时作用于 world write 与 planner read**、**把推理路由影响与训练学习效应分离的 fixed-checkpoint 干预/统计审计方法**；不替代 AlignDrive/SparseDriveV2/HiP-AD。

**S5：方法有概念关联但无 S5 能力证据。**

- 动机是 slow/static evidence（等待行人/停驶车辆），但论文数据表明并不 selective 优先 static actor；无 construction/work-zone 场景、无 S5 评测/教师接口；不能当 S5 方案，只可作“弱 temporal residual 证据补充路由”的研究参考。

---

## 6. CPU-only 校验

`test_mover_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 torch/权重/GPU）：

```text
OK: MOVER paper/code/license/contract check (CPU only).
  arXiv 2611.30022v1 (arXiv nonexclusive; UT Austin + ETH Zurich; no venue stated); no code/weights repo found (GitHub search 0)
  Complementary event routing: history-occlusion teacher v_j vs pooled residual d_j; student router; fixed-mass BEV write + trajectory read
  nuScenes non-diamond UniAD L2 0.5528m/CR 0.1172%; B2D 220 BridgeDrive-LEAD 96.52±0.65 DS/SR 89.85±1.14% vs uniform 95.92±0.40 (DS CI crosses 0)
  RTX3090 42.5ms (+4.1ms, 23.5 FPS) 296.3 GFLOPs; static actors near-uniform 0.131/0.117; route swap <=8.2mm; no 6V/CARLA agent/work-zone; watchlist
```

事实文件：`repos/ad_models/mover/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.30022v1（2026-11-23，21 页，cs.CV/cs.RO，UT Austin + ETH Zurich），paper arXiv nonexclusive，无 venue；无官方 code/weights/project page（GitHub search 0）；
- 方法：N=8 learned spatial events + teacher history-occlusion sensitivity/pooled residual complementary score + student router KL + fixed-mass BEV write/read；nuScenes 非 ⋄/⋄ 主结果、消融、B2D 220 BridgeDrive–LEAD 指标/配对统计/失败表、RTX3090/4090/Orin-X profile；
- 代码/可审计边界：无源码/权重/许可；teacher model-relative；static actor routing 近 uniform；gains broad 非 selective；allocation 主要训练期 prior；nuScenes 无 seed variance、collision 小；B2D DS 差 CI 跨 0；无 6V/fixed-rig/CARLA agent/work-zone；
- 未跑 GPU/CARLA、无权重。

### 没证明

- 官方实现/权重存在性、B2D adaptation 代码/传感器预处理/checkpoint、数值复现、真实训练成本/显存；
- 对 S7 fixed-rig 6V/10Hz 或 S5 work-zone 的可迁移性/安全性；静态障碍物 selective 识别（论文否定了这点）。

---

## 8. 参考

- <https://arxiv.org/abs/2611.30022>
- `repos/ad_models/mover/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_mover_contract.py`
