# Look or Wait：用采样离散度触发驾驶 VLA 传感器获取/等待（Clemson；10B Alpamayo 1.5 前视降级 vs 4 相机 + DiffusionDrive/LiDAR NAVSIM；split-half dispersion 预测误差/传感器收益，25% 预算 τ2.13 开 30% 帧拿 43% 收益；tele 补 86% 远景差距 vs cross 34%；code 计划 repo 404；S7/S5 sensor-uncertainty watchlist）

更新：2026-12-17  
来源：arXiv **2612.04672v1**（2026-12-02；cs.CV；comments **13 pages, 9 figures**；no journal ref；HTML **7 编号表/9 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；脚注 Preprint under review、distribution statement A public release OPSEC 11315）；作者 Cigdem Kokenoz、Alkim Domeke、Christopher Salas、Long Cheng、Mert D. Pesé、Bing Li（Clemson University Department of Automotive Engineering / School of Computing；通讯 ckokeno@clemson.edu）；**代码计划发布 `https://github.com/cigdemkknz/look-or-wait`，截至 2026-12-17 HTTP 404/Not Found；无公开 code/weights/data**；snapshot 4 元数据文件（无 `code/`、无 `cpu_check_output.txt`）。

结论先行：驾驶 VLA 无论给多少传感器都会直接输出轨迹，没有“传感器不够”的原生信号。作者问模型自身的**采样分歧（dispersion，行动前测量）**能否作为该信号：在 10B Alpamayo 1.5（8.2B reasoning VLM+trajectory expert；4 相机×4 帧+1.5s ego 历史，6.4s 轨迹）上，仅给前视相机时，**split-half dispersion 预测 committed plan 误差（ρ=+0.33）以及恢复被扣留相机的收益（ρ=+0.26，收益从最低四分位 +0.58m 到最高 +1.49m）**。校准阈值迁移到未见 clip：**30% 帧开相机捕获 43% 收益**；同一统计量还能驱动 **wait/deferral**（关闭 43% random-to-oracle risk–coverage gap）。相机剂量-响应显示模型需要**看得更远而非更宽**：加一个 tele 相机补 **86%** 的 1→4 相机晚时域差距，两个 cross 相机仅 **34%**，3 相机甚至可能比 2 相机差。第二个模型 DiffusionDrive（NAVSIM，3 前视拼接+LiDAR）上 sampling dispersion 再次胜出（ρ_err +0.24、ρ_gain +0.29、top-25% 预算捕获 68% 收益；LiDAR 恢复价值 +0.22m，side crop +0.01m null）；同时 best-of-K 审计显示逐帧 spread-matched 高斯 null 解释 **92–97%** 的 best-of-8 gap。Ask 实验：语言指令不告诉半盲模型它看不到的东西。局限：模拟式 withhold-then-restore、无切换延迟/cold start、两个模型、仅开放环 ADE、planned code repo 404；**S7/S5 传感器不确定性/主动感知 watchlist**，不是可部署模型或 S5 教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Look or Wait: Dispersion-Gated Sensor Acquisition for Driving Vision-Language-Action Models** |
| arXiv/状态 | **2612.04672v1**（2026-12-02；cs.CV；comments 13 pages, 9 figures；no journal ref；HTML 7 编号表/9 图；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**；footnote Preprint under review / distribution statement A public release OPSEC 11315） |
| 作者/单位 | Cigdem Kokenoz（通讯）、Alkim Domeke、Christopher Salas、Long Cheng、Mert D. Pesé、Bing Li（Clemson University Department of Automotive Engineering; School of Computing） |
| 代码/许可 | **无公开 code/weights/data**：论文脚注称 code/measurement protocol/audit code 将发布于 `https://github.com/cigdemkknz/look-or-wait`，archived samples 将按 dataset license 分享；该 repo 2026-12-17 返回 **HTTP 404/Not Found**。Snapshot 4 元数据文件（FACTS.json/repo_audit.json/ABSTRACT.md/SOURCE.md），无 code/、无 cpu_check_output.txt；外部 Alpamayo 1.5 10B/DiffusionDrive/PhysicalAI-AV/NAVSIM 未下载 |
| 方法/评测 | K=16 采样 split 8/8 → split-half dispersion（一半样本平均成对端点距离）vs 另一半均值 committed plan；Alpamayo 1.5 10B 在 PhysicalAI-AV 768 帧/179 clips（268 turning/150 pre-turn/100 mild/250 straight；4 相机×4 帧+1.5s ego，6.4s 轨迹），1-cam（前视）降级 vs 4-cam；partial +tele / +crosses；Look/Wait/Ask + best-of-K audit；第二模型 DiffusionDrive 在 NAVSIM navtest 790 场景/131 logs（3 前视拼接+LiDAR，K=16 batched，4s horizon） |

---

## 2. 方法/结果（论文 HTML，未实测）

- **测量协议**：每帧采样 K=16 轨迹，分两半 8/8；在一半上算 **split-half dispersion（平均成对端点距离）**，在另一半上取均值作为 committed plan，保证预测与结果不共享样本；CIs 按 clip 聚类 bootstrap，τ 在半数 clip 上校准、另一半 held-out 测试；模型在 native 数据（Alpamayo PhysicalAI-AV validation）上先确认健康（full rig 1–3s ADE 0.48m vs CV 2.54m）。
- **数据分层**：768 帧/179 clips（帧间隔≥2s）：268 turning（|y3s|>4m）、150 pre-turn（|y3s|<2m, |y6s|>5m）、100 mild-curve、250 straight，自然占比 16/7/11/66%。
- **动作**：**Look**：dispersion > τ 时该帧打开 tele 或全 4 相机；**Wait**：无法获取时按同一 ranking 延迟/减速/接管（risk–coverage）；**Ask**：语言指令（正确/错误/反向控制）；**camera dose-response**：1-cam + tele 或 + 两个 cross 相机；**best-of-K audit**：逐帧拟合 spread-matched 各向异性高斯 null 重放 best-of-K gap。
- **Model 2**：DiffusionDrive truncated-diffusion planner，NAVSIM navtest 790 scenes/131 logs，3 stitched front cameras + LiDAR，K=16 一次 batched forward，4s horizon；withhold LiDAR vs side crops；采样 dispersion vs mode spread/confidence entropy；archived samples 可在无 GPU 下重跑分析（论文称）；成本：单张 A100 80GB。

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 1 ADE（1-cam/4-cam/CV/gain） | 1–3s all 768：**1.49/0.48/2.54/+1.01m**（+0.87,+1.15）；turning 2.57/0.52/4.17/+2.06；pre-turn 0.83/0.49/1.63/+0.34；mild 1.37/0.52/2.30/+0.85；straight 0.76/0.42/1.43/+0.34。4–6s all：**8.24/2.64/12.69/+5.60m**（+4.85,+6.38）；turning 13.04/2.77/20.55/+10.27；pre-turn 5.90/2.90/8.93/+2.99；mild 8.33/3.21/12.23/+5.12；straight 4.47/2.13/6.72/+2.35 | full rig 1–3s 0.48m vs CV 2.54 |
| dispersion 相关 | degraded model ρ_err=+0.33（部分给速度后 +0.35），每层均正；full rig dispersion vs own error ρ=+0.31；ρ_gain=+0.26；收益最低四分位 +0.58m → 最高 +1.49m；ego speed ρ=-0.02、token entropy ρ=+0.12；top-25% 预算捕获 37%（random ~25%、oracle 66%），top half 65%（oracle 91%）；pre-turn AUC 0.57 p=0.006（median disp 1.63 vs straight 1.39m） | 行动前即可读 |
| Table 2 阈值迁移 | 10% budget τ2.81m flags12% captures18%（flagged +1.63/not +1.02）；**25% τ2.13m flags30% captures43%**（+1.55/+0.89）；50% τ1.61m flags54% captures69%（+1.38/+0.75） | 43% 收益=摘要口径；deferral 关 43% risk-coverage gap（speed 4%、token entropy 14%） |
| 相机剂量 | 4–6s late ADE：8.24m（1-cam）→ **3.45m（+tele）** → **6.38m（+crosses）** → 2.64m（4-cam）；turn-relevant 帧 tele 补 **86% [83,89]** 的 1→4 差距，crosses **34% [25,44]**；3 相机可差于 2 相机；+tele 5.4s vs full 9.5s per K=16；top-25% 预算捕获 34% tele 收益；dispersion 1.84→0.99m（1→4 相机），但 3 相机更自信却更不准 | 需看远非看宽；只在同配置内排名，不跨配置比较 |
| Table 3 best-of-K | real best-of-8 gap 0.492/0.202m（1-cam/4-cam）；spread-matched Gaussian null 0.452/0.194m；null 解释 **92%/96%**；multimodal frames 6.6%/5.3%；oracle mode choice 恢复 4%/0%。DiffusionDrive archived NAVSIM：null 解释 97% [89,107] camera-only 与 97% full-input gap；真多模态 5–7%；oracle best-of-16 恢复 ≤4%；mean 匹配/优于 medoid | minADE/best-of-K 多是 order statistic |
| Table 4 跨模型 | Alpamayo sampling disp ρ_err +0.33 / ρ_gain +0.26 / cap@25% 37%；DiffusionDrive sampling disp **+0.24 / +0.29 / 68%**；DiffusionDrive mode spread -0.06 / -0.04 / 32%；LiDAR 恢复 +0.22m [+0.17,+0.27]（3–4s +0.44m），side-crop +0.01m null；阈值 flags26% scenes captures78% gain，flagged ~10× unflagged | 第二个架构+不同传感器 |
| Ask（Tables 5–7） | degraded turns/straights 1–3s ADE none/correct/wrong：turning 58 2.79/2.75/2.87（Δ +0.04 [-.03,+.11]）；straight 30 0.94/0.95/0.97（-0.00 [-.11,+.09]）；pre-turn late-window 1-cam 6.82/6.73/6.67；4-cam 4.08/3.62/3.67；controls 4-cam correct +0.46 [+.11,+.82] vs wrong +0.41 [+.13,+.70]；1-cam correct +0.09 [-.37,+.60] vs wrong +0.15 [-.30,+.61]；endpoint |Δy| .84m correct/.91m wrong | 文本通道接线但半盲模型不用内容；instructions steer only what model already sees |
| 成本/局限 | A100 80GB；K=16 3.3s/frame degraded、9.5s/frame full rig vs 1.4s K=1（dose 5.4–7.4s）；m=2 额外样本 ~40% extra latency、约 2/3 trigger 质量（ρ+0.17→+0.26 at m=8）。局限：模拟式 acquisition 无切换延迟/cold start；dose-response 无法区分信息内容 vs 训练配置熟悉度；仅 2 模型；trigger 在 50% 预算捕 65% vs oracle 91%；within-stratum 相关 modest；仅开放环 displacement，闭环 future work；pre-turn AUC .57；planned code 404、权重/数据未下载；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD | 未实测 |

---

## 3. 代码/项目页审计/边界

1. **可用性/许可**：论文脚注明确 code/measurement protocol/audit code 将发布于 `https://github.com/cigdemkknz/look-or-wait`，archived samples 按 dataset license 分享；截至 2026-12-17 该 repo **HTTP 404/Not Found**；无公开 code/weights/data。Paper **arXiv nonexclusive-distrib 1.0**；外部 Alpamayo 1.5 10B、DiffusionDrive、PhysicalAI-AV、NAVSIM 各自条款未下载。Snapshot 4 元数据文件，无 `code/` 或 `cpu_check_output.txt`。
2. **审核内容**：2026-12-17 CPU-only 解析 abs/HTML：arXiv 2612.04672v1（2026-12-02；cs.CV；comments 13 页/9 图；no journal ref；HTML 7 编号表/9 图；PDF 未下载；arXiv nonexclusive-distrib 1.0）；6 作者/2 Clemson 单位；Tables 1–7、方法/结论/局限/成本/asked 控制；无代码执行、无 GPU/权重/数据/CARLA、无 PDF。
3. **边界**：Look or Wait 是 VLA 测试时不确定性与主动传感器获取/延迟方法，不是新驾驶策略或 CARLA 环境；Alpamayo 1.5 是 10B、4 相机、PhysicalAI-AV open-loop 1–3/4–6s ADE；DiffusionDrive 是 NAVSIM 开环 4s；**没有 closed-loop/CARLA/B2D、没有 fixed-rig 6V 1600×900/LiDAR/radar/S5 runtime/LEAD**；K=16 在 A100 上 3.3–9.5s/frame，远超 10Hz 预算，3090 更未知；acquisition 是模拟的，无真实切换延迟；planned code 404；非 S5 教师。

---

## 4. 对 S7/S5 的判断

**S7/S5：sensor-uncertainty / active-perception / fallback 评测 watchlist，不是部署候选/教师。**
- 可借鉴：① **split-half sampling dispersion 作为行动前不确定度**，可用于决定是否采集更多传感器（如 fixed-rig 6V/5 radar/1 LiDAR 中按帧启用昂贵分支）或 **defer/wait**（风险覆盖）；② ** withhold-then-restore 黄金反事实测量**传感器价值，不只看固定全配置指标；③ **far-field tele 价值 > wider cross cameras**，提醒多相机数量不是单调收益，fixed-rig 6V 的窄 FOV/布局需按模型实际价值评估；④ **best-of-K order-statistics audit**：在 S7/S5 报 minADE/best-of-N 前应加 spread-matched null；⑤ **Ask 负结果**：仅给文本/指令不能弥补半盲 VLA 的感知缺失。
- 不可直接用于 S7/S5：无 code/weights（repo 404）；仅 Alpamayo 1.5 4V 10B 与 DiffusionDrive NAVSIM 开环；无 CARLA0.9.16/B2D0.0.4/fixed-rig 6V/5 radar/真实切换延迟；K=16 成本 3.3–9.5s/frame A100、无 3090 延迟/显存；无 S5 work-zone/active_scenarios/ConstructionObstacle/InvadingTurn/LEAD 集成；非策略/教师。**不改变 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_lookorwait_contract.py` 已运行通过（CPU-only 论文/HTML 元数据检查，无 GPU/权重/数据/模型）：
- 快照仅 4 个元数据文件；无 `code/`、无 `cpu_check_output.txt`；无 `__pycache__`/`.pyc`。
- 事实文件：`repos/ad_models/lookorwait/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.04672v1、2026-12-02、cs.CV、13 pages/9 figures comments、HTML 7 编号表/9 图、arXiv nonexclusive-distrib 1.0、6 作者/2 Clemson 单位；
- planned code repo 404/Not Found、无公开 code/weights/data；snapshot 4 元数据文件；
- 方法/Table 1–7/结论/局限/成本/保守边界；未实测。

### 没证明

- planned repo 代码/archived samples、Alpamayo 1.5/DiffusionDrive 权重、PhysicalAI-AV/NAVSIM 数据、Tables 1–7 复现、真实切换延迟/cold-start、A100/3090 延迟显存、closed-loop、CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移。**未实测**。
