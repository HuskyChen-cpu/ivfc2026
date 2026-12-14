# TD-SRFT：用 expert takeover 做单阶段 post-training，SimLingo 86.06→91.41，但无 code

更新：2026-12-14  
来源：arXiv **2612.17955**（2026-12-11）、论文 PDF。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：TD-SRFT 是一个 **takeover-driven、single-stage post-training** 方法：把 expert takeover 数据、expert-anchored SFT、pseudo-simulation RL 放在同一阶段，并用 **CODA** 过滤无信息 RL 更新、优先采样弱场景；反复收集/训练形成迭代课程。它把 **SimLingo 从 86.06/68.52 提到 91.41/77.78**，把 **TFv5 从 79.04/67.58 提到 85.01/68.98**，Longest6 v2 从 **29/65 到 36/76**。但它 **没有公开 code/weights**，单轮就要 **8×H20、146.93 GPU-hours**；对 S7 是“用接管数据持续改进”的方法参考，不是现成可跑方案。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Learning from Expert Takeovers: Adaptive Single-Stage Post-Training for Closed-Loop Autonomous Driving** |
| arXiv | **2612.17955**（2026-12-11） |
| 会议 | **AAAI 2027**（PDF copyright） |
| 单位 | CAS Institute of Automation；UCAS；Guangzhou Zaofu Intelligent Technology |
| 作者 | Deqing Liu, Yinfeng Gao, Xueyi Liu, Yiqing Zhang, Xun Yang, Wenxin Wen, Zichong Gu, Dong Pan, Ningyu Che, Jie Ling, Qiankun Yu, Qichao Zhang, Dongbin Zhao |
| 类型 | post-training method，不是新 driving model |
| code/weights | **未发布**（无 GitHub/HF 链接） |
| License | AAAI 2027 + arXiv.org perpetual non-exclusive |

---

## 2. 方法

- **Takeover-triggered collector**：部署当前 policy，在 safety-critical/long-tail 场景触发 expert takeover，记录 policy-conditioned failure；
- **Expert-anchored SFT**：以 expert 动作为 anchor，稳定学习；
- **Pseudo-simulation-based RL**：在重建/伪仿真里探索 alternative actions；
- **CODA**：
  - sample-level **RL gate**：只对提供有效信息的 rollout 开 RL；
  - scenario-level **adaptive sampling**：优先弱场景；
- 单阶段联合优化 SFT + RL，避免 sequential SFT→RL 的初始化和成本问题；
- 多轮：收集新 takeover → 再 post-train → 迭代课程。

数据：

- takeover rollouts 来自 SimLingo/LEAD collection pool；
- 与 evaluation routes **disjoint**。

---

## 3. Bench2Drive

| 方法 | DS | SR (%) |
|---|---:|---:|
| SimLingo† | 86.06 | 68.52 |
| **SimLingo + TD-SRFT** | **91.41** | **77.78** |
| TFv5† | 79.04 | 67.58 |
| **TFv5 + TD-SRFT** | **85.01** | **68.98** |
| DRIFT w/ LM | 97.03 | 89.39 |
| FIVE-VLA | 90.95 | 77.27 |

注意：

- TD-SRFT 是 **post-training**，不是新模型；比较的是同一 base policy 的前后；
- SimLingo + TD-SRFT 的 91.41/77.78 略高于 FIVE-VLA 90.95/77.27，但低于 DRIFT 97.03/89.39；
- 不同 base/protocol，不能直接排总榜；
- 论文称 post-trained SimLingo 是当时的 VLA SOTA；DRIFT/FIVE-VLA 是后续结果。

---

## 4. 多轮与 CODA

多轮 SimLingo：

| Round | DS | SR (%) |
|---|---:|---:|
| R0 base | 86.06 | 68.52 |
| R1 | 89.94 | 75.00 |
| R2 | 90.80 | — |
| R3 | 91.21 | 78.70 |
| R4 | 91.41 | 77.78 |

- 第 1 轮增益最大（+3.88 DS / +6.48 SR）；
- 后续递减：+0.86、+0.41、+0.20 DS；
- SR 在第 3 轮达到 78.70，第 4 轮略降 0.92；
- 说明迭代收集有效，但收益递减、需要早停/选轮。

CODA 单轮 ablation：

| RL Gate | Adaptive Sampling | DS | SR (%) |
|---|---|---|---:|
| ✗ | ✗ | 87.54 | 71.30 |
| ✓ | ✗ | 89.13 | 74.07 |
| ✗ | ✓ | 88.68 | 73.61 |
| ✓ | ✓ | **89.94** | **75.00** |

---

## 5. Longest6 v2

| 方法 | DS | RC (%) |
|---|---:|---:|
| SimLingo† | 29 | 65 |
| **SimLingo + TD-SRFT** | **36** | **76** |

- 长程路线增益 +7 DS / +11 RC；
- 说明 recovery behavior 能维持 route progress，不只短程 scenario。

---

## 6. 计算成本

| 项 | 数值 |
|---|---:|
| GPU | **8× NVIDIA H20** |
| 单轮 | **146.93 GPU-hours** |
| 多轮 | 更高（论文未给完整总时） |
| 3090 | **未测**，显存/时间未知 |

对 S7 的含义：

- 需要能 rollout + takeover + RL 的闭环训练栈；
- 8×H20 单轮 147 GPU-hours，3090 单卡会慢很多；
- 没有 code，无法直接复现；
- 但“takeover 数据 + 单阶段 SFT/RL + CODA”是 S7 迭代改进的好框架。

---

## 7. 对 S7/S5 的判断

**S7：方法参考，优先级中高。**

- 可直接用于 AlignDrive/SparseDriveV2/HiP-AD 的 takeover 后训练；
- 需要 expert takeover 数据、闭环 rollout、RL 伪仿真；
- 3090 单卡成本高，建议先小规模/单场景验证；
- 没有 code/weights，当前不能接入；
- 不是 6V 专用；S7 6V 仍要自己接传感器/控制。

**S5：间接相关。**

- 施工区/长尾接管数据正是 S5 需要的；
- 但 TD-SRFT 不提供施工区语义，只提供“如何用接管数据改进”的方法。

---

## 8. License/可用性

- 论文：AAAI 2027 + arXiv.org perpetual non-exclusive；
- code/weights：**未发布**；
- 不能复现 91.41/77.78，也不能再分发；
- 当前只进 watchlist/method reference。

---

## 9. CPU-only 校验

```text
OK: TD-SRFT contract (CPU only).
  AAAI 2027; takeover-driven single-stage post-training
  SimLingo 86.06/68.52 -> 91.41/77.78; TFv5 79.04/67.58 -> 85.01/68.98
  Longest6 SimLingo 29/65 -> 36/76
  8x H20, 146.93 GPU-hours/round; no code/weights; no CARLA/GPU
```

事实文件：`repos/ad_models/tdsrft/FACTS.json`。  
测试：`experiments/ad_models/test_tdsrft_contract.py`。

---

## 10. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.17955、AAAI 2027、CAS/UCAS/Zaofu；
- TD-SRFT 的单阶段 takeover 方法；
- SimLingo 86.06/68.52 → 91.41/77.78；TFv5 79.04/67.58 → 85.01/68.98；
- Longest6 29/65 → 36/76；
- 多轮/CODA ablation/8×H20 146.93 GPU-hours；
- 无公开 code/weights。

### 没证明

- 本地复现；
- 3090 单卡可行性/时间；
- fixed-rig 6V 适配；
- 与 AlignDrive/SparseDriveV2/HiP-AD 的接口兼容；
- 多轮完整成本；
- code/weights license。

---

## 11. 参考

- <https://arxiv.org/abs/2612.17955>
- <https://arxiv.org/pdf/2612.17955>
- `repos/ad_models/tdsrft/{FACTS.json,SOURCE.md,ABSTRACT.md}`
- `experiments/ad_models/test_tdsrft_contract.py`
