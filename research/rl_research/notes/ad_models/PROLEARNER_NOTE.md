# proLearner：安全自动驾驶敏捷特技动作学习（NYU Tandon 等，CMDP/SAC + 教练约束安全动作带 + WC 摩擦带认证；CARLA + 真实 G-Mini；CC BY 4.0；paper-only 无代码；S7/S5 safe-RL/agile-control watchlist）

更新：2026-12-16  
来源：arXiv **2612.07925v1**（2026-12-04；cs.RO；8 页/10 图/3 主表；paper **CC BY 4.0**；abs 无 venue/acceptance；HTML 全文解析，PDF 下载超时/部分未完整审计）；作者 Aliasghar Arab¹、Mohammad Rahimi Goloujeh²、Kiruthiga Shekar³、Jingang Yi⁴（¹Agile Safe Autonomous Systems (ASAS) Lab, Tandon School of Engineering, New York University；²University of Florida；³General Autonomy, USA；⁴Rutgers University）；abs/HTML 无代码/数据/项目链接，GitHub 检索 **0 匹配**（2026-12-16），无公开代码/权重/数据；snapshot 仅 4 元数据文件；无 GPU/CARLA/真实车辆运行（**未实测**）。  
结论先行：proLearner 是**面向特技级车辆控制的约束安全 RL 框架**（非固定 rig 城市 AD planner/CARLA benchmark）：将问题建为 **CMDP**，用最大熵 **Soft Actor-Critic (SAC)** 求解；状态 `z=[x,y,psi,v,w]`（位姿/航向、速度、相对环境特征如与停放车辆间隙/相对速度），控制 `u=[转向δ, 油门θ, 服务刹车b_f, 门控手刹b]` @**50Hz**（γ=0.997，τ=0.002）；单轨自行车侧向动力学+摩擦圆 `Fx²+Fy²≤μ²Fz²` 与摩擦带不确定性 `μ∈[μ_L,μ_H]`；稳定包络 `E_v`（侧偏角/横摆角速度）外允许短时不稳定但安全（SUS）偏移，前提是在恢复时间内可恢复且不进入不可逆失效集 `F`（碰撞/损坏）。**职业先验**：LLM 将教练指令编译成阶段课程与近最优 worst-case 安全动作带 `{A_pro^(k)}`，策略支撑受限于动作带；Theorem 1 给出样本效率上界 `K≤(ε_pro+ℓ_V D_pro)/η`（从教练初值 π0∈Π_pro 开始）；Assumption 2 WC 安全带一步可达集对所有 μ∈[μ_L,μ_H] 留在安全集内，由认证阶段验证；每条策略接受前过 **WC 轮胎-路面测试**并认证；超出 `[μ_L,μ_H]` 需重新认证。**多阶段课程** Φ=5：E1 自由空间甩尾旋转 90°/180°（接近距离短→长）；E2 两车之间目标朝向甩尾泊车（间隙松→紧）；E3 最紧车位精修成功率（间隙/末速）；E4 固定策略鲁棒性/奇异性测试（随机种子/扰动初值）；E5 sim-to-reality-to-sim 验证（用真实车 telemetry 辨识摩擦/物理参数后回仿真）；阶段之间**只迁移模型**。训练：SAC 加 CMDP 拉格朗日约束、actor 截断到 `A_pro`；50-episode 窗口成功≥80% 过关；质量随机化约 ±4%。180° 甩尾泊车入 **5.5m** 车位（车长3.81m）。真实测试车 **G-Mini Mini Cooper S**（车顶感知单元、刹车/油门执行器、模块化转向机器人）。评测（CARLA 版本 HTML 未说明 + 真实 G-Mini）：Table II 180° 阶段末 E1 自由空间 vs E3 紧车位；Table III 留出摩擦扫描（180° 每 μ 30 episodes clean +100 noisy-μ；90° μ=0.95/1.00 各50 episodes、μ=1.05 25 episodes）；指标成功率、终点位置/航向误差、峰值侧偏角、速度/横摆/侧向加速度、学习曲线/样本效率；无已发表匹配基线（只报绝对性能）。结果（论文，未实测）：**held-out 90° 泊车在 nominal friction 50 trials 达 100% 成功；clean 180° 摩擦扫描约 83%；训练达约 92% 成功率、5.5m 车位平均终点误差 0.28m/2.2°**；Table II 180° E1 vs E3：成功率 **68%（last 100 99%）vs 92%（last 300 100%）**、终点位置误差 **0.47 vs 0.28m**、航向误差 **3.6° vs 2.2°**、峰值侧偏角 **30° vs 53°**（低于63° committed-drift 阈值）；紧车位中位终距0.26m（成功门限0.68m）、航向门限5°。Table III：180° μ=0.96 50%（0.14m/1.3°）、0.97 63%（0.14/1.3）、0.98 97%（0.13/1.4）、0.99 97%（0.11/1.6）、1.00 100%（0.12/1.3）、1.01 97%（0.12/1.3）、1.02 100%（0.09/1.4）、1.03 83%（0.09/1.0）、1.04 60%（0.08/1.0）、noisy μ 81%（0.11/1.2）；90° μ=0.95 78%（0.11/1.5）、1.00 100%（0.09/1.2）、1.05 68%（0.09/2.2）；180° 中段 μ∈[0.98,1.02] ≥97%，边缘/noisy 较低；保证只在 μ∈[μ_L,μ_H] 内，超出需重认证。真实 G-Mini：90° 演示接近速度约 15m/s、峰值侧向加速度约10m/s²、峰值横摆角速度约83°/s（车长3.81m）；180° 泊车 16–22s 窗口；E5 后仍有 sim-to-real 残差。局限（论文自述）：无已发表匹配基线（只报绝对性能）；E5 后仍有 sim-to-real 残差；职业先验依赖教练指令与 LLM 编译而非从演示学习动作带；课程进度可能长时间停滞；真车 90° 演示仅一个平台；保证仅在建模摩擦带内成立；无代码/权重/数据。**S7/S5 safe-RL/敏捷控制 watchlist**（非 S7 fixed-rig6V planner/S5 teacher；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Learning Stunt Driving for Safe Autonomous Agile Maneuvers** |
| arXiv/状态 | **2612.07925v1**（2026-12-04；cs.RO；8页/10图/3主表；paper **CC BY 4.0**；无 venue/acceptance；HTML 全文解析，PDF 部分未完整审计） |
| 作者/单位 | Aliasghar Arab、Mohammad Rahimi Goloujeh、Kiruthiga Shekar、Jingang Yi（NYU Tandon ASAS Lab；University of Florida；General Autonomy；Rutgers University） |
| 代码/数据 | **paper-only**：abs/HTML 无代码/数据/项目 URL；GitHub 检索 0（2026-12-16）；无公开代码/权重/数据；外部 CARLA/真车 G-Mini/LLM 编译/轮胎模型独立 |
| 依赖/运行 | CARLA（版本未说明）+ 真车 G-Mini Mini Cooper S；proLearner SAC/CMDP + LLM 编译教练带；50Hz 控制；无本地 GPU/CARLA/实车 |

---

## 2. 方法/结果（论文，未实测）

- **方法/协议**：见上（CMDP/SAC、状态/动作50Hz、单轨/摩擦带、SUS包络、教练动作带+LLM编译、Theorem1/Assumption2 WC认证、5阶段E1–E5仅模型迁移、SAC拉格朗日约束、50-episode≥80%过关、±4%质量随机化、CARLA+真车G-Mini、Table II/III）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Abstract/headline | held-out 90° **100% (50 trials, nominal)**；clean 180° 摩擦扫描 **~83%**；训练 **~92% success, 0.28m/2.2°** in 5.5m slot | WC 摩擦带认证；保证仅在 μ∈[μ_L,μ_H] |
| Table II 180° E1 free vs E3 tight | success **68% (99% last100) vs 92% (100% last300)**；pos **0.47 vs 0.28m**；heading **3.6° vs 2.2°**；peak side-slip **30° vs 53°** | 63° committed-drift 阈值；紧车位中位终距0.26m（成功门0.68m），航向门5° |
| Table III 摩擦扫描 | 180° μ0.96 50%、0.97 63%、0.98 97%、0.99 97%、1.00 100%、1.01 97%、1.02 100%、1.03 83%、1.04 60%、noisy 81%；90° μ0.95 78%、1.00 100%、1.05 68% | 180° 中段 μ[0.98,1.02] ≥97%；边缘/noisy 更低 |
| 真车 G-Mini | 90° 演示接近~15m/s、峰值侧向加速度~10m/s²、峰值横摆~83°/s（车长3.81m）；180° 16–22s 窗口 | Mini Cooper S+车顶感知/刹车油门执行器/模块化转向机器人；E5后仍有 sim2real 残差 |
| 局限/边界 | 无匹配基线（绝对性能）；sim2real残差；教练/LLM带非演示学习；课程可停滞；真车90°仅一平台；保证仅建模摩擦带 | 无代码/权重/数据；CARLA版本未说明；非 fixed-rig6V/6×2/B2D/S5 work-zone |

---

## 3. 代码级审计/许可/边界

1. **可用性**：abs/HTML 无代码/数据链接；GitHub 检索 **0 匹配**（2026-12-16）；无代码/权重/数据；snapshot 仅 4 元数据文件；`test_prolearner_contract.py` 通过；无 GPU/CARLA/实车。
2. **许可**：paper **CC BY 4.0**；无公开代码/权重/数据许可；CARLA、G-Mini 真车、LLM 编译器、车辆动力学/轮胎模型条款独立。
3. **边界**：CMDP/SAC 特权低维状态/动作敏捷特技控制（90°/180° parallel drift-parks），非 S7 fixed-rig6V 视觉规划/6×2/控制器/B2D/S5 work-zone/LEAD；CARLA 版本未说明；无代码/权重/数据。

---

## 4. 对 S7/S5 的判断

**S7/S5：safe-RL/敏捷控制 watchlist，不是部署候选/教师。**
- 可借鉴：① CMDP/SAC + 教练约束安全动作带（LLM编译）与 WC 摩擦带认证；② 5 阶段仅模型迁移的课程与鲁棒性/奇异性测试；③ 高低摩擦扫描+真车 Mini Cooper 测试床报告；④ 透明说明无匹配基线/sim2real残差/课程停滞/保证边界。
- 不可直接用于 S7/S5：无代码/权重/数据；特权低维状态+转向/油门/刹车/手刹 50Hz 特技控制非 fixed-rig6V 视觉规划/6×2；CARLA 版本未说明；无 S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_prolearner_contract.py` 已运行通过（读 snapshot/论文/HTML/GitHub API 元数据事实，CPU only，无 GPU/CARLA/真实车辆/数据集/权重）：

```text
OK: proLearner paper-only metadata/license contract check (CPU only).
  arXiv 2612.07925v1 (2026-12-04, cs.RO, 8 pages/10 figures/3 main tables; CC BY 4.0; NYU Tandon ASAS/UF/General Autonomy/Rutgers; no venue; HTML full parsed, PDF partial/timeout)
  paper-only: no code/data URL on abs/HTML; GitHub search 0 (2026-12-16); snapshot 4 files; no code/weights/data; no GPU/CARLA/real vehicle
  method: proLearner safe RL CMDP/max-entropy SAC, state pose/velocity/relative env features, control steering/throttle/service brake/gated handbrake at50Hz, single-track bicycle/friction-circle/friction-band uncertainty, SUS envelope, coach-restricted near-optimal WC-safe action bands compiled by LLM, Theorem1 sample efficiency,5 phases E1 free-space drift→E2 slot→E3 tight refine→E4 robustness→E5 sim-real-sim, only model transfers, SAC Lagrangian constraint,50-episode/>=80% level gate, mass±4%; CARLA (version not stated)+real G-Mini Mini Cooper S
  results (paper): Table II180deg free-space E1 vs tight slot E3 success68%(99 last100) vs92%(100 last300), pos0.47 vs0.28m, heading3.6 vs2.2deg, peak side-slip30 vs53deg; Table III friction sweep180deg mu0.96 50%,0.97 63%,0.98 97%,0.99 97%,1.00 100%,1.01 97%,1.02 100%,1.03 83%,1.04 60%,noisy81%;90deg mu0.95 78%,1.00 100%,1.05 68%; abstract held-out90deg100%50trials nominal, clean180deg~83% sweep, training~92% success0.28m/2.2deg in5.5m slot; real G-Mini90deg ~15m/s peak lat10m/s2 yaw83deg/s; limitations no matched baseline/residual sim2real/coach+LLM bands/curriculum stall/one platform/guarantees only within friction band
  caveats agile drift-park safe-RL control in CARLA+real Mini test-bed not S7 fixed-rig6V/6x2/radar/B2D/S5 work-zone/LEAD; no code/weights/data; safe-RL/agile-control watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/prolearner/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.07925v1、cs.RO、8页/10图/3主表、CC BY4.0、作者/单位、无venue；HTML全文解析；
- 无代码/数据链接、GitHub 检索0；无代码/权重/数据；
- 方法/结果/局限与无 fixed-rig/S7/S5 边界。

### 没证明

- 代码/权重/数据可复现、CARLA 90°/180°训练复现、真实 G-Mini 实验复现、GPU/CARLA/实车时间/安全测量、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.07925>
- <https://arxiv.org/html/2612.07925v1>
- `repos/ad_models/prolearner/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_prolearner_contract.py`
