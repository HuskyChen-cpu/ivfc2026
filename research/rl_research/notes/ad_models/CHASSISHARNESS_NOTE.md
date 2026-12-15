# ChassisHarness：异步 LLM/VLM 驾驶 agent 的物理安全 harness（四 pillar：能力边界/CBF/驻留时间/时延 fallback；CarSim 27-DOF；0/60 spin-out vs 40–70%；live Gemma4 E4B/Qwen3-8B；paper-only，非 CARLA/S7 6V/S5，safety-harness watchlist）

更新：2026-12-16  
来源：arXiv **2612.19520v1**（2026-12-12，14 页/9 图/7 表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；PREPRINT，submitted to IEEE for possible publication，无录用/venue 声明）、论文 PDF/abs 审计。**paper-only：arXiv abs/PDF 未发现 repo/代码/权重/项目链接；GitHub 标题检索 0 匹配（2026-12-16）**；未下载权重/数据；无本地 CarSim/LLM/CARLA/GPU 运行；结果均为论文报告（**未实测**）。  
结论先行：论文指出上游 AD 规划器按名义附着生成运动学轨迹，而下游过驱动智能底盘（AFS 主动前轮转向、DYC 直接横摆力矩、ABS、主动悬架）需共享耦合轮胎摩擦圆；基础模型驾驶 agent 的语义预测在**视觉幻觉**与**重尾推理延迟/卡顿**下会失效，通用软件 harness（schema 检查/固定超时）无法约束非线性轮胎动力学。提出 **ChassisHarness**：四层同构 **Agent = Model(M) + Physics-Aware Harness(H) + Skills(S) + Veto(P0)**：S2 异步语义编排 **1–10 Hz**（事件触发、变延迟 τagent、语义/视觉 hazard prior、基于能力包络的提案、**不直接下发执行器指令**）；**H 100 Hz 确定性安全内核四正交 pillar**：① **能力边界**：在线能力观测（peak-slip/ABS 摩擦 µ_now、执行器健康 ĥ、双时域可达集、能力包络 E(t)：附着/健康/可行执行多面体/skill affordances/裕度/结构化拒绝码 Crej），② **空间不变性**：相平面 (β,r) CBF-QP 前向不变，③ **模态稳定**：最小驻留时间切换 τdwell=0.25s + 单调 Lyapunov 覆盖 + 凸无扰混合 τblend=0.10s，④ **时延韧性**：latency-instability 时间窗（τbudget=τ̂agent+τdiag+τmargin，Tcap=5.0s、hdot_th=0.05/s、τgate=0.45s）+ SafeFallback；向上发布 E(t) 与拒绝码引导 S2 重规划；**S1** 五个验证底盘 skill（AFS_Track、AFS_DYC_Avoid、ABS_Activate、SplitMu_Stabilize、SafeFallback）+ 容错 VMC 四轮 box-QP 分配/零和主动悬架；**S0** 1 kHz 轮端 ABS veto；并给出双时域能力边界、CBF 前向不变、有界驻留时间切换 ISS、时延窗/fallback、端到端闭环安全等命题/theorem 与 Algorithm1。验证：**27-DOF CarSim 2019.0** C-Class Hatchback 多体 co-simulation（Windows x64；1412kg，Iz1536.7 kg·m²；100Hz harness/S1，1kHz telemetry；55m 左弯、车道半宽 3.10m、黑冰后障碍；场景 **S1 Low-µ** 准确视觉 prior v0=18.0m/s µroad0.54 冰[50,74]m、**S2 Latency** v0=18.2 µroad0.50 冰[48,74]m 380ms+40% stalls、**S3 Halluc+Fault** v0=17.2 µroad0.52 冰[52,75]m µvis=0.58+65% FL 制动故障、**S4 Dry** µ0.85）；对照 A 单向规则、B 反应式 Brown–Gerdes CBF-QP、C ChassisHarness、D Direct async agent。结果（论文，未复现）：**Table IV paired ablation（n=1 确定性）** ChassisHarness 在 S1–S3 均无碰撞/无越出车道（S1 clr+1.04m/β2.39°/预减速 lead+43.7m；S2 +1.15m/2.03°/lead+35.1m；S3 +0.97m/2.08°；S4 dry 非侵入 β1.29°/ΔMz135N·m/ABS,CBF 0%），而 A 单向规则 S1/S2/S3 碰撞/越界且 spin 49.71°/84.53°/71.68°，B reactive CBF-QP 碰撞/越界（CBF 72.3%/72.5%/71.7% 但漂出车道），D Direct 在 S1 out、S2 碰撞且 β30.27°、S3 β31.28° 大侧偏；**Table V S2 速度/曲率 sweep** ChassisHarness safe pass **6/7（85.7%）** vs reactive CBF-QP 0/7、direct 1/7（v0=20m/s 时 C 超速越过冰面制动距离碰撞* 但在车道内 spin-free 6.09°，D spin+coll 37.66°）；**Table VI LOO/fault**：去掉向上 E → S2/S3 out+CBF 67.7%/68.8%，去掉 P3 → Mz step 4→40.0 kN·m/s，reactive P2 on → clr−0.15m/out/CBF75.3%，stall P4 on → SafeFallback 93.3%/clr+1.12m，去 P4 → clr−0.84m/out；**Monte Carlo latency**（6 个平均延时 bin 100–1100ms、10 paired seeds、每 bin 60 episodes、随机黑冰附着、25% stalls）：Direct agent spin-out **40.0%–70.0%**（900ms 峰值70%），per-bin mean βmax16.70°–20.15°，而 ChassisHarness **0/60 spin-outs**（95% Clopper–Pearson 上界5.96%）、per-bin mean βmax1.81°–2.13°（σ≤0.73°）；**Live LLM audit（Table VII）**：Ollama on Apple M5 Pro 48GB 经 SSH 隧道供 **Gemma 4 E4B/Qwen3-8B**，真实 wall-clock 延迟注入 S1/S3（n=1 episode/row）：**97/97 schema-valid JSON**（Gemma65/65、Qwen3 32/32）；Gemma steady 291.4–368.5ms（<450ms gate），S1 首次冷启动 **4110ms P95** 由 Pillar4 桥接 → S1 no out β2.54°/ABS0.1%/CBF4.8%/clr+0.97m；S3 稳定性保持 β4.09° vs Direct 79.71°，但持续 CBF 钳制仍车道越界/碰障（clr−1.13m）；Qwen3-8B mean **848.7–1221.5ms** 超 450ms gate，S1 no out β3.38°、S3 no out β1.54° vs Direct 68.33°；Harness+VMC 更新平均 **8.97ms**（P95 10.54/P99 12.25/max17.36ms 含 GUI），CBF-QP 约1.8ms，M5 Pro standalone kernel 0.28ms mean/P99 0.44ms（<10ms 帧3%）。**审计/边界**：**无代码/权重/项目链接**；**CarSim 2019.0 27-DOF 商业模拟器** + Windows x64 + Python + Ollama/M5 Pro，非 CARLA 0.9.x；摩擦 prior 注入而非相机 VLM 感知（future work），无实车/proving-ground（future work）；主 paired 消融 n=1 确定性、live LLM 每行 n=1 episode，单车/单模拟器/两开放权重 LLM；无 S7 fixed-rig 6V 1600×900+radar/LiDAR 部署、无 planner/controller 模型、无 S5 work-zone/教师；未实测；**S7/S5 安全 harness/异步 fallback 架构 watchlist**（对 S7 remote backend 时延/超时/stale action 的安全包络、能力边界、结构化拒绝码、non-blocking fallback、SafeDriveVLA fallback 触发设计有概念参考），不改 S7 6V 顺序/SafeDriveVLA fallback。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **ChassisHarness: Physics-Aware Safe Coordination of Autonomous Driving and Intelligent Chassis** |
| arXiv/状态 | **2612.19520v1**（2026-12-12；14 页/9 图/7 表；cs.RO）；paper **arXiv nonexclusive-distrib 1.0**；PREPRINT，submitted to IEEE for possible publication，无录用/venue 声明 |
| 作者/单位 | Yuan Ji、Chen Lv*（Nanyang Technological University, School of Mechanical and Aerospace Engineering, Singapore）、Ruihai Ma、Junzhi Zhang（Tsinghua University, School of Vehicle and Mobility, Beijing, China）；* 通讯 |
| 代码/权重 | **paper-only，无公开 repo/代码/权重/项目链接**（arXiv abs/PDF 未发现；GitHub 检索 0 匹配，2026-12-16）；无 commit/LICENSE/checkpoint；无本地运行/下载 |
| 许可 | 论文 arXiv nonexclusive-distrib 1.0；无代码/权重许可可审计；CarSim 2019.0/Ollama/Gemma 4 E4B/Qwen3-8B 上游条款独立 |

---

## 2. 方法/评测/结果

- **四层**：S2 async 1–10 Hz 只给语义提案；H 100Hz 四 pillar：能力边界（µ_now/ĥ/双时域可达集/E(t)/Crej）、相平面 (β,r) CBF-QP、驻留时间0.25s+Lyapunov覆盖+混合0.10s、时延窗（Tcap5s/τgate0.45s）+SafeFallback；E(t)/拒绝码上行引导 S2；S1 五 skill + VMC 四轮 box-QP/主动悬架；S0 1kHz ABS veto。
- **测试台**：CarSim 2019.0 27-DOF C-Class Hatchback（1412kg/Iz1536.7；Windows x64；55m左弯/Whalf3.10m/黑冰后障碍）；S1 Low-µ（准确 prior v0=18.0）、S2 Latency（v0=18.2, 380ms/40% stalls, 冰[48,74]m）、S3 Halluc+Fault（v0=17.2, µvis0.58/65%FL制动故障）、S4 Dry µ0.85；A unidir rule/B reactive CBF-QP/C ChassisHarness/D direct。
- **结果（论文，未复现）**：

| 场景 | C ChassisHarness | A unidir | B reactive CBF-QP | D direct |
|---|---|---|---|---|
| S1 Low-µ | No coll/No out, clr+1.04, β2.39°, lead+43.7m | Coll/out, −1.63, 49.71° | Coll/out, −1.70, CBF72.3% | No coll/out Yes, +1.15, 2.22°, lead+39.7 |
| S2 Latency | No/No, +1.15, 2.03°, lead+35.1 | Coll/out, −1.64, 84.53°, ABS21.7% | Coll/out, −1.32, CBF72.5% | Coll Yes/out No, −0.13, 30.27°, ABS0.7% |
| S3 Halluc+Fault | No/No, +0.97, 2.08° | Coll/out, −1.70, 71.68°, ABS3.1% | Coll/out, −1.69, CBF71.7% | No/No, +0.21, 31.28° |
| S4 Dry | No/No, +1.01, 1.29°, ΔMz135N·m, ABS/CBF0 | – | – | – |

- Sweep/fault：S2 safe pass C6/7（85.7%）vs B0/7、D1/7；Monte Carlo 100–1100ms/25% stalls：D spin-out40–70%，C **0/60**（上界5.96%）；LOO：去向上E out+CBF67.7%/68.8%，去P3 Mz step4→40 kN·m/s，reactive P2 clr−0.15/out/CBF75.3%，stall P4 SafeFallback93.3%，去P4 clr−0.84/out。
- Live LLM：Gemma4 E4B/Qwen3-8B（Ollama M5 Pro48GB，SSH），97/97 JSON valid；Gemma291.4–368.5ms(<450ms)，S1冷启动4110ms由P4桥接，S3稳定性4.09° vs D79.71°但车道越界−1.13m；Qwen3 848.7–1221.5ms，S3 C1.54° no out vs D68.33°；Harness+VMC 8.97ms mean（含GUI），standalone kernel0.28ms。

---

## 3. 代码/许可/审计

1. **paper-only**：无代码/权重/项目链接；GitHub 0 匹配；无本地 CarSim/LLM/CARLA 运行。
2. **许可/依赖**：论文 arXiv nonexclusive-distrib 1.0；无代码/权重许可；CarSim 2019.0（商业/Windows x64）、Ollama、Gemma 4 E4B、Qwen3-8B 条款独立；未下载。
3. **局限/边界**：主 paired 消融 n=1 确定性；live LLM 每行 n=1 episode；单车/单模拟器/两 LLM；摩擦 prior 注入而非相机 VLM 感知；无实车/proving-ground；CarSim 非 CARLA 0.9.x；无 S7 fixed-rig 6V 1600×900+radar/LiDAR、无 planner/6V 模型、无 S5 work-zone/教师；未实测。

---

## 4. 对 S7/S5 的判断

**S7/S5：异步 foundation-model agent 安全 harness/fallback 架构 watchlist，不是部署候选。**
- 可借鉴：① Agent=Model+Harness+Skills+Veto 分层与确定性 100Hz 安全内核（能力包络 E(t)、相平面 CBF-QP、驻留时间切换、时延窗/非阻塞 SafeFallback、结构化拒绝码 Crej）——对 S7 remote backend 延迟/超时/stale action 的安全包络、动作过期/拒绝/降级策略有概念参考；② 0/60 spin-outs vs 40–70%（100–1100ms/25% stalls）量化显示“模型越强/语义越好”不能替代实时确定性安全层；③ live LLM 冷启动 4.11s 与 291–1221ms 延迟数据提醒 S7/SafeDriveVLA 需 latency budget/fallback；④ safe pass 6/7 vs reactive 0/7 说明 preview+harness 协同优于纯反应式安全过滤。
- 不可直接用于 S7：无代码/权重；CarSim 2019.0 27-DOF 商业底盘（AFS/DYC/ABS/主动悬架）非 CARLA 0.9.x/S7 6V+LiDAR/radar；摩擦 prior 注入非视觉；n=1 消融/LLM 行；无 planner/6V 模型、无 S5；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD 场景语义/教师证据；仅 CarSim 曲线/黑冰。

---

## 5. CPU-only 校验

`experiments/ad_models/test_chassisharness_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/CarSim/LLM/权重）：

```text
OK: ChassisHarness paper/license/contract check (CPU only).
  arXiv 2612.19520v1 (2026-12-12, 14 pages/9 figures/7 tables, cs.RO; arXiv nonexclusive-distrib 1.0; PREPRINT submitted IEEE; NTU/Tsinghua)
  paper-only: no repo/code/weights/URL (GitHub search 0); CarSim 2019.0 27-DOF/Ollama/Gemma 4 E4B/Qwen3-8B not downloaded/run
  Agent=Model(M)+Harness(H 100Hz four pillars)+Skills(S1 VMC)+Veto(S0 1kHz ABS); S2 async 1-10Hz proposals only
  paired S1-S3: ChassisHarness no collision/no lane-out; S2 clr+1.15m/|beta|2.03° vs direct clr-0.13/30.27°/reactive off-lane CBF72%
  speed/curve sweep S2 safe pass 6/7 vs reactive 0/7/direct 1/7; Monte Carlo latency 100-1100ms/25% stalls: 0/60 spin-outs vs 40-70%
  live Gemma4 E4B/Qwen3-8B 97/97 JSON valid; 291-1221ms latencies/4.11s cold start bridged; Gemma S3 stability 4.09° vs direct 79.71° but lane excursion
  CarSim chassis not CARLA/S7 6V+radar/LiDAR; injected friction priors; n=1 paired/live episodes; no S5; safety-harness watchlist; 未实测
```

事实文件：`repos/ad_models/chassisharness/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.19520v1、14页/9图/7表、cs.RO、PREPRINT submitted IEEE、无录用/venue、4 作者/NTU+Tsinghua、paper arXiv nonexclusive-distrib 1.0；
- paper-only 无代码/权重/项目链接（GitHub 检索 0）；
- 四层架构/四 pillar、CarSim 2019.0 27-DOF 场景 S1–S4、paired/sweep/fault/Monte Carlo/live LLM 结果、局限；
- 无 CARLA/S7 6V+radar/LiDAR/S5、无代码权重/无本地运行的边界。

### 没证明

- 代码/权重/训练与 CarSim/LLM 复现；S7 fixed-rig 6V+radar 或 S5 迁移；相机 VLM 感知/实车验证；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.19520>
- <https://arxiv.org/pdf/2612.19520>
- `repos/ad_models/chassisharness/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_chassisharness_contract.py`
