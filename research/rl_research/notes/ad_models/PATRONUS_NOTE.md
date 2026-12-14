# Patronus：10B VLA 异步 + 确定性安全层，CARLA 36 episode audit，无 Bench2Drive 分数

更新：2026-12-14  
来源：arXiv **2611.38400**（2026-11-28）、论文 PDF。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：Patronus 是一个 **hybrid neuro-symbolic** 架构：**TONY** 确定性 planner/safety 层每 20Hz tick 生成并验证轨迹菜单，**JARVIS** 异步调用 **Alpamayo 1.5 10B** VLA，只在 TONY 验证过的候选里选；另有 attentiveness monitor、6 层安全 hierarchy、onboard escalation/creep 逃生。10B 用 **4-bit NF4** 放在 **16GB RTX 5080** 上与 CARLA 共用，但 JARVIS 单次 **8.4–24.0s（median 10.9s）**，只能异步。论文是 **36 episodes/39,207 ticks 的 audit**，不是 Bench2Drive benchmark，也没有 code/weights。对 S7 是“慢 VLA + 快安全层”的架构参考；对 S5 是“长尾/死锁不 freeze”的设计参考。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Patronus: A Hybrid-Modular Neuro-Symbolic Architecture for Agentic Driving in Long-Tail Scenarios** |
| arXiv | **2611.38400**（2026-11-28，cs.RO） |
| 作者 | **Meghna Pal** |
| 单位 | Texas A&M University |
| 类型 | 架构/safety paper，不是模型 checkpoint 或 benchmark entry |
| code/weights | **未发布**（无公开实现） |
| License | arXiv.org perpetual non-exclusive |

---

## 2. 架构

| 组件 | 作用 |
|---|---|
| **IRONMAN** | online hybrid 系统 |
| **TONY** | 确定性 planner + safety layer，每 20Hz tick 跑；生成/筛选候选轨迹 |
| **JARVIS** | 异步 VLA，包 **Alpamayo 1.5 10B**（Cosmos-Reason2） |
| **Dr. STRANGE** | offline counterfactual replay/preference learning，under development |
| 安全 hierarchy | life、collision、VRU/emergency vehicles、traffic law、mission、comfort 六层 |
| attentiveness monitor | 按 novelty/reachability/consequence/uncertainty 调度 JARVIS |
| escalation controller | 死锁时 onboard 生成 bounded escape，creep speed 执行 |

核心规则：

- **JARVIS 从不直接驾驶**；
- TONY 先构建候选轨迹菜单，剔除 kinematic/clearance 不通过的选项；
- JARVIS 只在剩余菜单里做 semantic choice；
- 菜单外请求（如 emergency acceleration）必须 TONY 物理 corroborate 才生效；
- 死锁时不等远程人类，escalation controller 用短 escape 序列 creep 出去。

---

## 3. 计算/延迟

| 项 | 数值 |
|---|---:|
| VLA | Alpamayo 1.5 **10B** |
| 量化 | **4-bit NF4 + 16-bit autocast** |
| VLA 显存 | **~7.6 GB** |
| GPU | **RTX 5080 16 GB**（与 CARLA 共用） |
| 框架 | PyTorch 2.7 + CUDA 12.8 |
| 轨迹 horizon | **6.4 s** |
| JARVIS latency | **8.4–24.0 s**，median/mean **10.9 s** |
| 仿真 real-time factor | **0.49**（约半实时） |

关键：

- 10.9s median 已接近/超过 6.4s planning horizon；
- 不能进 20Hz 控制环，只能异步；
- 4-bit 10B 能塞进 16GB，但 latency 是硬伤；
- 3090 24GB 显存更宽裕，但 latency 未测，不能假设更快。

---

## 4. CARLA audit

设置：

- CARLA **0.9.15** synchronous，0.05s step（20Hz）；
- Town01，clear noon；
- 30 vehicles + 15 pedestrians，CARLA Traffic Manager；
- ego Tesla Model 3；
- **ground truth perception**，60m 内 agents；
- random destination ≥180m；
- episode end：session end 或 4,000 ticks（200s）。

结果：

| 项 | 数值 |
|---|---:|
| episodes | **36** |
| control ticks | **39,207** |
| simulated time | 32.7 min |
| real-time factor | 0.49 |
| mean ego speed | 6.9 mph |
| stationary ticks | **48.9%** |
| episodes with collision | **4** |
| Tier 1 activations | 4 次（11 ticks） |
| Tier 2 activations | 1 次（213 ticks） |

执行菜单：

| Candidate | Ticks | Share |
|---|---:|---:|
| MAINTAIN | 35,607 | **90.8%** |
| EMERGENCY STOP | 2,537 | 6.5% |
| NUDGE RIGHT | 534 | 1.4% |
| NUDGE LEFT | 524 | 1.3% |
| LANE LEFT | 5 | 0.1% |

Escalation：

- fired **8** 次；
- 只有 **3** 次到 EXECUTING；
- **22.9%** ticks 在 REQUESTING；
- corroborated veto **0** 次（从未收到请求）。

Audit 结论：

- TONY 确定性层按设计工作：剔除不可行候选、fallback、Tier1/2 emergency braking；
- JARVIS 可用时经常理解正确；8 次 deadlock 中 3 次给出可执行 escape；
- 接口是弱项：veto 从未触发，多数 escalation 卡在等待可用响应；
- 论文明确这是 **audit，不是 benchmark**；单一 town、ground-truth perception、无 Bench2Drive DS/SR。

---

## 5. 对 S7/S5 的判断

**S7：异步安全架构参考，不是可部署模型。**

- 10B VLA 4-bit 能进 16GB，但 8.4–24s/call 远超 S7 1s age limit；
- 正确用法是 **快确定性层 + 慢异步 VLA**：TONY 每 tick 保证安全，JARVIS 低频给 semantic choice；
- 这与 S7 的 AsyncPolicy/安全层方向一致，可作为架构参考；
- 但论文用 ground-truth perception、单 town、无 B2D 分数；没有 code/weights；
- 3090 上 10B 4-bit 显存可行，但 latency/实际传感器未测。

**S5：长尾/死锁设计参考。**

- 论文明确处理“conservative planner either breaks a rule or freezes”；
- escalation/creep escape 对施工区/窄道 deadlock 有参考价值；
- 但 S5 需要施工区语义/场景，Patronus 不提供；
- 可作为 S5 执行层“不要 freeze、允许低速 escape”的设计原则。

---

## 6. License/可用性

- 论文：arXiv.org perpetual non-exclusive；
- code/weights：**未发布**；
- 不能复现 36-episode audit，也不能再分发；
- 当前只进 watchlist/architecture reference。

---

## 7. CPU-only 校验

```text
OK: Patronus architecture/audit contract (CPU only).
  TONY deterministic safety + asynchronous Alpamayo 1.5 10B
  4-bit NF4, ~7.6 GB, 8.4-24.0 s/call (median 10.9 s)
  36 episodes / 39,207 ticks; 4 collisions; MAINTAIN 90.8%
  no code/weights; no Bench2Drive DS/SR; no CARLA/GPU
```

事实文件：`repos/ad_models/patronus/FACTS.json`。  
测试：`experiments/ad_models/test_patronus_contract.py`。

---

## 8. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.38400、Texas A&M、Meghna Pal；
- IRONMAN/TONY/JARVIS/Dr. STRANGE 架构；
- Alpamayo 1.5 10B、4-bit NF4、~7.6GB、6.4s horizon；
- JARVIS 8.4–24.0s、median 10.9s；
- CARLA 0.9.15 Town01 audit：36 episodes/39,207 ticks/32.7min/0.49 RTF；
- 4 collision episodes、MAINTAIN 90.8%、8 escalations/3 executed、veto 0；
- 无 code/weights、无 Bench2Drive 分数。

### 没证明

- 真实传感器（论文用 ground truth）；
- 多 town/多天气；
- Bench2Drive 220 闭环 DS/SR；
- 3090 上的 latency/显存；
- 与 S7 fixed-rig 6V 的接口；
- code/weights license。

---

## 9. 参考

- <https://arxiv.org/abs/2611.38400>
- <https://arxiv.org/pdf/2611.38400>
- `repos/ad_models/patronus/{FACTS.json,SOURCE.md,ABSTRACT.md}`
- `experiments/ad_models/test_patronus_contract.py`
