# PerlAD：向量空间伪仿真 RL，B2D 220 DS 78.70 / SR 57.27，6V SparseDrive 系，无公开代码/权重

更新：2026-12-15  
来源：arXiv **2603.14908v1**（2026-03-16）、论文 PDF、IEEE RA-L 2026 记录。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：PerlAD 用**离线数据的向量空间伪仿真**（无渲染）做闭环 E2E RL：ego 用自行车模型+双 PID、周围 agent 用 ego-plan 条件的 GRU 预测世界模型（PWM）生成反应轨迹、静态 map 折线 + 碰撞/车道/进度/距离奖励；规划器解耦为**横向 IL 路径**（SparseDrive 6 相机、8 模态×6 点@2m）+ **纵向 RL 速度**（REINFORCE 组标准化优势、13 个离散速度、G=32）。论文报 **B2D 220 DS 78.70 / SR 57.27**（SparseDrive IL 44.54/16.71，Raw2Drive 71.36/50.24），DOS 平均 DS **86.83**。但 **未找到公开代码/权重**，B2D 版本在论文文本中未 pin 0.0.3/0.0.4；当前只作 S7/S5 **训练方法参考**，不是可部署候选。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **PerlAD: Towards Enhanced Closed-loop End-to-end Autonomous Driving with Pseudo-simulation-based Reinforcement Learning** |
| arXiv | **2603.14908v1**（2026-03-16，cs.RO） |
| 期刊 | **IEEE Robotics and Automation Letters (RA-L)**，accepted 2026-03-07，online 2026-03-19，Vol.11 Issue 5 (May 2026) |
| 作者 | Yinfeng Gao, Qichao Zhang, Deqing Liu, Zhongpu Xia, Guang Li, Kun Ma, Guang Chen, Hangjun Ye, Long Chen, Da-Wei Ding, Dongbin Zhao |
| 单位 | 北京科技大学；中科院自动化所；小米汽车；中国科学院大学 |
| 论文 license | arXiv **CC BY 4.0** |
| 代码/权重 | **未找到公开 repo/code/weights**（2026-12-15 GitHub 搜索 `PerlAD autonomous driving` 返回 0；arXiv/论文无 code 链接）；无 code/data license |

---

## 2. 方法要点

- **渲染无关的向量空间伪仿真**：直接用离线 B2D 数据的初始运动状态、ego sensor 观测、静态 map 和 agent 轨迹初始化；不启动 CARLA、不做 3DGS/视频渲染，避免 rendering gap 与在线交互成本。
- **Ego Simulation**：自行车运动学 + 两个 PID 控制器，把横向路径 `a_lat` 和纵向目标速度 `a_lon` 转成未来轨迹。
- **Prediction World Model (PWM)**：GRU 自回归、ego future trajectory 条件化的多模态 agent 轨迹预测（`K_pred=6`）；agent 预测 2Hz/3s（`T_pred=6`），按恒速插值到 10Hz/2s（`T_sim=20`）。
- **Static Map**：复用初始折线路网（solid / double solid / broken）。
- **Reward**：
  - collision：vehicle **-30** / pedestrian **-50** / cone **-10**；
  - lane keeping：double solid **-30** / single solid **-10**；
  - progress：最终步归一化路径完成度 `[0,1]`；
  - distance：与 GT future 的负 L2 距离。
- **Decoupled Planner**：
  - 感知：SparseDrive sparse perception encoder，**ResNet-50**，**6 个 surround-view cameras**，`N_a=900` agent queries，`N_m=100` map queries，MLP 宽度 256；
  - 横向：IL 路径分支，`K_path=8` 模态 × `N_lat=6` waypoints，每 2m 一个点；
  - 纵向：RL 速度分支，最大 **12 m/s**，**13** 个离散速度档；**REINFORCE + group-standardized advantage**，每样本采样 **G=32** 个速度，`gamma=0.9`；
  - 导航信息（target points + one-hot driving commands）通过 MLP 注入 path queries；
  - 闭环测试：横向路径→steering、纵向速度→throttle/brake，使用与伪仿真一致的 PID 控制器。
- **训练**：8×H20，batch 256；stage 1 只训 sparse perception 12 epochs lr 4e-4；stage 2 冻结 perception 联训 transformer/path/PWM 18 epochs lr 2e-4；AdamW wd 0.01。B2D-Base 1,000 clips（约 230K frames），eval 12,806 frames；RL 训练只更新纵向策略（论文抽象描述为 pseudo-sim RL）。

---

## 3. 结果

### Bench2Drive 220 routes（论文 Table I）

| 方法 | DS | SR (%) | Efficiency | Comfort | Multi-ability mean |
|---|---:|---:|---:|---:|---:|
| SparseDrive (IL baseline) | 44.54 | 16.71 | 170.21 | 48.63 | 17.45 |
| DriveTrans.-L. | 63.46 | 35.01 | 100.64 | 20.78 | 38.60 |
| Hydra-Next | 73.86 | 50.00 | 197.76 | 20.68 | 53.22 |
| Raw2Drive | 71.36 | 50.24 | 214.17 | 22.42 | 53.34 |
| TakeAD | 71.39 | 40.83 | 193.30 | 22.89 | 43.00 |
| **PerlAD** | **78.70** | **57.27** | 181.16 | 22.37 | **57.20** |

- PerlAD 分项 SR：Merging 40.00 / Overtaking **75.56** / Emergency Brake **68.33** / Give Way 50.00 / Traffic Sign 52.11。
- 相对 SparseDrive IL：DS **+34.16 (+76.7%)**、SR +40.56；相对 Raw2Drive：DS **+7.34 (+10.29%)**、不需在线交互/专家蒸馏。
- **版本注意**：论文只写 official B2D protocol、220 routes；抽取文本未明确 `0.0.3` vs `0.0.4`，与 0.0.4 横比需谨慎；DOS/B2D 结果均为论文数字，未本地复现。

### DOS（Driving in Occlusion Simulation，Table II）

| 方法 | DOS01 | DOS02 | DOS03 | DOS04 | Average |
|---|---:|---:|---:|---:|---:|
| ReasonPlan | 67.77 | 91.65 | 80.57 | 77.85 | 78.02 |
| **PerlAD** | **87.71** | 87.00 | **87.40** | **85.21** | **86.83** |

### 消融

- PWM 反事实碰撞数：logged replay 166/200 → vanilla w/o action 147/200 → **PWM 70/200**。
- 训练策略（Dev10）：IL-lon 32.81/0 → RL-lon 65.01/20 → +LLA 70.28/40 → +RTS **74.00/40**。
- 奖励消融（Dev10）：仅 distance 53.58/20 → +collision 63.54/20 → +lane 67.26/40 → +progress **74.00/40**（去掉 distance 退到 65.66/30）。

---

## 4. 对 S7/S5 的判断

**S7：训练方法参考，不是可部署候选。**

- **6 相机**与 S7 相机数量一致，但论文用 B2D/SparseDrive 6V rig；未验证 fixed-rig extrinsics/FOV/预处理；**无公开代码/权重**，无法做本地单帧 smoke；
- 横向 IL 8×6@2m + 纵向 RL 13 档的**解耦规划**接口与 S7 6×2@0.5s 不同，需要自建 adapter，且不能核坐标；
- 没有 LiDAR 提及（论文实现细节只列 6 个 surround-view camera），比 6V+LiDAR 模型更接近 S7 相机-only 前端；
- 核心价值是**训练配方**：向量空间 pseudo-simulation（无需 CARLA 采样）、ego-conditioned PWM 反应 agent、碰撞/车道/进度/距离奖励、group-standardized REINFORCE 纵向 RL；
- B2D 版本未 pin，不能直接把 78.70/57.27 与 0.0.4 220 结果横排；
- 需等公开代码/权重后重新评审。

**S5：方法参考。**

- 施工区/封路等 safety-critical 场景可以借鉴 reward 与 PWM 反事实 agent 模拟；
- 论文无 work-zone/S5 评测，也没有代码/权重；不改变 S5 教师/采集路线。

---

## 5. CPU-only 校验

`test_perlad_contract.py` 已运行通过（读取 `FACTS.json`/`ABSTRACT.md`/`SOURCE.md`，CPU only）：

```text
OK: PerlAD paper/contract check (CPU only).
  IEEE RA-L 2026 (arXiv 2603.14908v1); CC BY 4.0 paper
  B2D 220: DS 78.70 / SR 57.27; DOS avg 86.83
  6-camera SparseDrive backbone; lateral IL 8x6@2m + longitudinal RL 13 speeds<=12m/s
  vector-space pseudo-sim + reactive PWM; 8xH20 training
  no public code/weights found; no local model/CARLA/GPU
```

事实文件：`repos/ad_models/perlad/FACTS.json`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- IEEE RA-L 2026、arXiv 2603.14908v1、CC BY 4.0、作者/单位；
- 向量空间伪仿真、ego 自行车+PID、PWM（GRU/K=6，2Hz/3s→10Hz/2s）；
- 6 相机 + ResNet-50/SparseDrive 感知；横向 8×6@2m；纵向 13 速≤12m/s，G=32 REINFORCE；
- B2D 220 DS 78.70/SR 57.27、DOS 86.83、PWM 70/200、Dev10 消融；
- 未找到公开 code/weights。

### 没证明

- 权重/代码存在性（可能未公开/私有）；
- 本地模型前向、输出坐标、固定 rig 适配；
- CARLA 0.9.15/0.0.4 运行时、真实闭环；
- B2D 准确版本号；
- 3090 训练/推理可行性、显存/延迟；
- S5 施工区表现。

---

## 7. 参考

- <https://arxiv.org/abs/2603.14908>
- IEEE RA-L record (online 2026-03-19), Vol.11 Issue 5 May 2026
- `repos/ad_models/perlad/{FACTS.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_perlad_contract.py`
