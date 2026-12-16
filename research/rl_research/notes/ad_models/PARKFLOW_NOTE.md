# ParkFlow：稳定化感知的端到端自主泊车流匹配（USTC/合肥综合性国家科学中心/澳门大学/香港理工；四路环视+BEV+条件 Rectified Flow + 动作平滑/档位翻转正则；CARLA 64 泊位闭环；paper-only 无代码/权重/数据；low-speed parking/control-stabilization watchlist）

更新：2026-12-16  
来源：arXiv **2612.23959v1**（2026-12-15；cs.RO 主类 + cs.CV；无 comments/journal reference；HTML 全文 **3 个编号表/3 幅图**；PDF 5,351KB 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；无代码/权重/数据 repo）；作者 Sai Li、Rui Yu、Wenhao Yu、Guanting Ye、Junrui Zhang、Mingkai Li、Jianmin Ji（University of Science and Technology of China；Institute of Artificial Intelligence, Hefei Comprehensive National Science Center；University of Macau；Hong Kong Polytechnic University）；snapshot 仅 4 个元数据文件；无本地 CARLA/GPU/模型/权重/数据运行（**未实测**）。  
结论先行：ParkFlow 是**端到端自主泊车控制策略**（非高速 AD planner/CARLA0.9.16 闭环/B2D/S5 work-zone 环境）：针对泊车示范中的异构纠偏行为（确定性回归易平均化不一致动作）以及扩散/流策略在滚动时域闭环中的高频控制变化与档位抖动，提出**稳定化感知的条件 Rectified Flow 框架**。输入 4 路环视 RGB、ego state、目标泊位/目标点；共享 2D backbone + LSS 风格逐像素深度分布/特征提升得到 BEV，经 BEV tokenization/context fusion 编码器送入 **8 层 DiT-style Transformer flow decoder**（AdaLN），输出未来 4 步连续 signed acceleration/steering 与离散 gear；训练损失 = 逐元素 Smooth L1 flow velocity（Eq5）+ gear 交叉熵（Eq12）+ 在单次前向 terminal action estimate 上的连续动作平滑正则（Eq13，λ_smooth=0.1、α1=α2=1）+ gear 翻转反向时间一致性正则（Eq14，λ_flip=0.1）+ 仅训练用 BEV 分割/深度辅助损失；推理用 **20 步 fixed-step Euler ODE**（20 NFE），terminal vector field 取 gear argmax，滚动时域执行首条预测并保持 3 个仿真 tick。数据为 **自采 CARLA 泊车数据集**：布局改自 E2E Parking 场景设计，**64 个泊位（4 行×16）**，目标泊位标红“T”、其余随机放静止车辆；**偶数泊位训练/奇数泊位空间隔离测试**；Xbox 手柄 10Hz 采示范；4 路环视 RGB + 车辆状态 + 目标点，标签 acceleration/steering/gear；CARLA 同步 30Hz，策略 10Hz 重规划，4 条指令间隔 0.1s，首条保持 3 ticks；155 epochs、Adam lr1.5e-4、wd1e-4、BF16、cosine。结果（论文 HTML，未实测）：**Table1** ParkFlow **TSR96.88%、NTSR0.35%、CR0.35%、TR1.74%、OR0.69%、APE0.231、AOE0.864、APT13.278、AIT0.093s** vs Rectified Flow 92.71/3.13/3.13/1.04/0.00/0.219/1.016/15.010/0.103、DDPM-100 92.36/3.47/2.08/1.74/0.35/0.171/1.002/15.029/0.300、ParkFormer 89.58/2.08/3.13/5.21/0.00/0.196/1.340/13.329/0.089、E2E Parking 86.46/1.04/7.29/4.17/1.04/0.190/1.008/14.172/0.088、DDIM-20 86.46/2.08/7.29/4.17/0.00/0.253/1.047/14.276/0.121、TransFuser 85.42/2.08/9.38/3.13/0.00/0.250/1.059/14.346/0.118；ParkFlow 最高 TSR、最低 AOE/APT，但 **APE 不是最低**（DDPM-100 0.171、RF 0.219）、TR/OR 不是最低（RF 1.04/0.00）。**Table2** 消融：Base RF 92.71 TSR/3.13 CR/0.219 APE/4.67 GearFlip → +Smooth 93.75/1.39/0.20/4.86 → +Flip 95.49/1.04/0.24/1.68 → 两者 ParkFlow 96.88/0.35/0.231/1.73；平滑项降低一阶 acc/steer 变化 26.2%/50.1%、二阶 25.2%/50.9%，flip 项将成功 episode 平均换档次数 4.67→1.68（−64.0%）。**Table3** 采样/积分预算：ParkFlow 5/10/20/25 步 TSR81.60/88.89/96.88/95.83、CR6.94/4.51/0.35/1.04、AIT0.0650/0.0720/0.0930/0.1020s；25 步 APE/TR 改善但 TSR 略降，非单调。**审计/边界/局限**：**paper-only** 无论文/HTML 中的 repo/project/dataset URL；GitHub 精确标题检索 **0** 相关 repo（通用 ParkFlow 命中无关停车管理项目）；snapshot 4 元数据文件；`test_parkflow_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；外部 E2E Parking/TransFuser/ParkFormer/DDPM/DDIM/Rectified Flow 条款独立；自采 64 泊位 CARLA 停车场、CARLA 版本未写明、4 路环视相机非 S7 fixed-rig 6V+LiDAR/radar、无实车、无安全/不确定性/OOD 分析、停车专用指标不可与 B2D DS/SR 直接横比、无代码/权重/checkpoint/数据、20 NFE 0.093s/call；无本地 GPU/CARLA。**S7/S5 低速端到端泊车/控制稳定化 watchlist**（可借鉴滚动时域 10Hz 4 步流策略、连续动作平滑+离散档位翻转联合正则、OOD 场景的空间隔离训练/测试与闭环失败分析；非 S7 6V 主/备或 S5 教师，不改 S7 顺序/SafeDriveVLA fallback/S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **ParkFlow: Stabilization-Aware Flow Matching for End-to-End Autonomous Parking** |
| arXiv/状态 | **2612.23959v1**（2026-12-15 07:56 UTC；cs.RO 主类+cs.CV；无 comments/journal reference/venue；HTML 3 编号表/3 图；PDF 5,351KB 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Sai Li、Rui Yu、Wenhao Yu、Guanting Ye、Junrui Zhang、Mingkai Li、Jianmin Ji（USTC；Institute of Artificial Intelligence, Hefei Comprehensive National Science Center；University of Macau；Hong Kong Polytechnic University） |
| 代码/数据 | **paper-only** 无 repo/project/code/weights/data；GitHub 精确标题检索 0 相关；自采 CARLA 泊车数据集未发布；snapshot 4 元数据文件 |
| 任务/I-O | 4 路环视 RGB + ego states + 目标泊车位 → 4 步未来 signed acceleration/steering + binary gear；10Hz 重规划，首条指令保持 3 个 CARLA tick（同步 30Hz） |
| 数据/训练 | 自采 CARLA 64 泊位（4×16；偶数训练/奇数测试）Xbox 10Hz 示范；155 epochs Adam lr1.5e-4/wd1e-4/BF16/cosine；8 层 flow decoder；20 步 Euler ODE；无本地 CARLA/GPU |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法**：见上（条件 Rectified Flow；LSS BEV；BEV token/context fusion；8 层 AdaLN DiT 风格 Transformer；4 步控制序列；Smooth L1 velocity + gear CE + smoothness/flip 正则；20 NFE；CARLA 30Hz/replan10Hz）。
- **关键结果**：

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table1 闭环 | ParkFlow TSR96.88/NTSR.35/CR.35/TR1.74/OR.69/APE.231/AOE.864/APT13.278/AIT.093s；RF92.71/3.13/3.13/1.04/0/0.219/1.016/15.010/0.103；DDPM-10092.36/3.47/2.08/1.74/.35/.171/1.002/15.029/.300；ParkFormer89.58/…；E2E Parking86.46/…；DDIM-20 86.46/…；TransFuser85.42/… | ParkFlow 最高 TSR/最低 AOE/APT；APE/TR/OR 非最优，为成功-安全-稳定-效率折中 |
| Table2 消融 | BaseRF92.71/CR3.13/APE.219/Flip4.67 → +Smooth93.75/1.39/.20/4.86 → +Flip95.49/1.04/.24/1.68 → ParkFlow96.88/.35/.231/1.73 | 连续动作一阶变化 −26.2%/−50.1%、二阶 −25.2%/−50.9%；换档 4.67→1.68（−64.0%） |
| Table3 预算 | ParkFlow 5/10/20/25 步 TSR81.60/88.89/96.88/95.83，CR6.94/4.51/.35/1.04，AIT.065/.072/.093/.102s；DDPM100 TSR92.36/AIT.300s；DDIM20 86.46/.121s | 非单调：25 步 APE/TR 改善但 TSR 略降 |
| 局限/许可 | 单一自采 64 泊位 CARLA 停车场；CARLA 版本未写；4 环视非 fixed-rig 6V；无实车/安全/OOD/不确定性分析；无代码/权重/数据；paper arXiv nonexclusive；停车专用指标不可直接与 DS/SR 横比 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：**paper-only**；arXiv abs/HTML 无 repo/project/dataset URL；GitHub 精确标题“ParkFlow Stabilization-Aware Flow Matching”检索 0，通用 ParkFlow 命中无关停车管理仓库；**无代码/权重/checkpoint/数据**；paper **arXiv nonexclusive-distrib 1.0**；外部 E2E Parking/TransFuser/ParkFormer/DDPM/DDIM/Rectified Flow/LaTeXML 条款独立；snapshot 4 元数据文件；`test_parkflow_contract.py` 通过；无本地 CARLA/GPU/模型。
2. **代码级边界**：无源码/训练配置/数据可 AST 或运行；BEV/flow decoder/正则项/闭环结果/时间均为论文 HTML 报告，无法验证实现或复现。
3. **边界**：低速自主泊车 4 环视相机 + 目标车位；非 B2D 0.0.4/高速 AD planner/S7 fixed-rig 6V+LiDAR/5radar/S5 work-zone/LEAD；CARLA 版本未写明；无实车。

---

## 4. 对 S7/S5 的判断

**S7/S5：低速端到端泊车/控制稳定化 watchlist，不是部署候选/教师。**
- 可借鉴：① 滚动时域流匹配策略同时建模连续 acceleration/steering 与离散 gear；② 对连续动作一阶/二阶变化与 gear 反向翻转联合正则，直接针对高频抖动/档位不稳；③ 成功/非目标成功/碰撞/超时/越界 + 位置/朝向/时间/推理时间多维闭环指标；④ 空间隔离（奇偶泊位）训练/测试与失败可视化；⑤ 论文明确承认 APE/TR/OR 非最优，避免选择性报喜。
- 不可直接用于 S7/S5：无代码/权重/数据；自采 64 泊位单停车场、CARLA 版本未知、4 环视非 fixed-rig 6V、仅低速泊车；非 B2D/CARLA0.9.16/B2D/S5 work-zone/LEAD；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_parkflow_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/元数据，无代码/CARLA/GPU/模型/数据）：

```text
OK: ParkFlow paper/HTML metadata/license contract check (CPU only).
  arXiv 2612.23959v1 (2026-12-15, cs.RO/cs.CV, no comments/journal reference; HTML 3 numbered tables/3 figures; PDF 5,351KB not downloaded; paper arXiv nonexclusive-distrib 1.0; USTC/Hefei Comprehensive National Science Center/University of Macau/HK PolyU)
  paper-only: no official repo/project page/code/weights/checkpoints/data found; GitHub exact-title search 0 relevant; snapshot 4 metadata files; no CARLA/GPU/model
  method: end-to-end autonomous parking in CARLA; 4 surround-view RGB + ego states + target parking goal -> BEV perception (shared 2D backbone + LSS depth lift) -> 8-layer flow decoder -> 4 future steps signed acceleration/steering + gear; conditional Rectified Flow + smoothness/gear-flip regularization; 20-step Euler ODE; CARLA sync 30Hz/replan 10Hz; custom 64-space lot (4x16), even train/odd test, Xbox controller 10Hz
  results (paper HTML, 未实测): Table1 ParkFlow TSR96.88/NTSR.35/CR.35/TR1.74/OR.69/APE.231/AOE.864/APT13.278/AIT.093s vs RectifiedFlow92.71/3.13/3.13/1.04/0/.219/1.016/15.010/.103, DDPM-10092.36/3.47/2.08/1.74/.35/.171/1.002/15.029/.300, ParkFormer89.58/2.08/3.13/5.21/0/.196/1.340/13.329/.089, E2E Parking86.46/1.04/7.29/4.17/1.04/.190/1.008/14.172/.088, DDIM-20 86.46/2.08/7.29/4.17/0/.253/1.047/14.276/.121, TransFuser85.42/2.08/9.38/3.13/0/.250/1.059/14.346/.118; Table2 ablate BaseRF92.71/.219/4.67 -> +Smooth93.75/.20/4.86 -> +Flip95.49/.24/1.68 -> both96.88/.231/1.73; Table3 ParkFlow5/10/20/25 TSR81.60/88.89/96.88/95.83
  caveats single custom 64-space CARLA lot, CARLA version not stated, 4 surround-view cameras not fixed-rig 6V, paper-only no code/data/weights, 20 NFE .093s/call, low-speed parking not B2D/S5; low-speed parking/control-stabilization watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/parkflow/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.23959v1、cs.RO/cs.CV、2026-12-15、无 comments/journal、paper arXiv nonexclusive-distrib 1.0、作者/单位、HTML 3 表/3 图；
- 方法（4 环视+BEV+8 层 flow decoder+Rectified Flow+平滑/翻转正则+20 步 Euler）、自采 CARLA 64 泊位奇偶隔离数据、Table1/2/3 结果；
- 无代码/权重/数据 repo、GitHub 精确标题检索 0、snapshot 4 文件、非 S7 6V/B2D/S5/LEAD 边界；未实测。

### 没证明

- 代码/模型/checkpoint/64 泊位数据/训练配置复现；Table1–3/闭环/时序结果复现；CARLA 版本/其他停车场/实车泛化；S7/S5 迁移。**未实测**。

---

## 7. 参考

- <https://arxiv.org/abs/2612.23959>
- <https://arxiv.org/html/2612.23959>
- `repos/ad_models/parkflow/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_parkflow_contract.py`
