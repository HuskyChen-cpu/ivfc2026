# GeRo：NeurIPS 2026、ORION + scenario rollout，论文-only watchlist

更新：2026-12-13  
来源：arXiv **2601.11475**（v2）、NeurIPS 2026 slides、arXiv HTML（license 标注）。只读/CPU 扫描；未跑 CARLA/GPU、未下载权重、未找到公开代码。  
结论先行：GeRo（NeurIPS 2026，**CC BY-NC-ND 4.0**）是面向 VLA 的 plug-and-play **训练/rollout 框架**，不是新的 6V agent。B2D 上 GeRo (ORION) **81.9/60.1**，开 inference-time rollout 后 **85.7/63.9**，但延迟从 **0.306 s/frame** 升到 **0.940 s/frame**（3.1×，仍远高于 10Hz 的 0.1s 预算）。分数仍低于 SparseDriveV2/AlignDrive/HiP-AD；且无公开代码/权重，只进 watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | Generative Scenario Rollouts for End-to-End Autonomous Driving |
| 方法 | GeRo |
| 会议 | **NeurIPS 2026** |
| arXiv | **2601.11475**（v2，2026-11-10） |
| 作者 | Rajeev Yasarla et al.（Qualcomm AI Research） |
| License | **CC BY-NC-ND 4.0**（论文） |
| 代码/权重 | **未找到公开版本**（GitHub 搜索 0；论文页无 code link） |
| 输入 | 多视角图像 + scenario description + ego-action questions |
| 基座 | Qwen2.5-VL / ORION |
| 方法要点 | latent scenario tokens、autoregressive rollout、rollout-consistency loss、GRPO |

CC BY-NC-ND 是**提交镜像红线**：非商业、禁止衍生；即使后续放代码，也不能直接进提交镜像。

---

## 2. Bench2Drive 数字（paper/slide，未复现）

| 配置 | DS ↑ | SR (%) ↑ | s/frame ↓ |
|---|---:|---:|---:|
| GeRo (Qwen2.5) | 79.60 | 57.80 | — |
| GeRo (ORION) | **81.90** | **60.10** | **0.306** |
| GeRo (ORION) + inference rollout | **85.70** | **63.90** | **0.940** |
| GeRo (ORION) ‡ | 87.20 | 68.80 | — |

‡ 是 NeurIPS slide 里的变体，定义需回论文确认；在确认前不与正式表混排。

对比（已记录的 B2D 数字）：

| 模型 | DS | SR |
|---|---:|---:|
| ORION | 77.74 | 54.62 |
| **GeRo (ORION)** | 81.90 | 60.10 |
| **GeRo (ORION) + rollout** | 85.70 | 63.90 |
| HiP-AD | 86.77 | 69.09 |
| AlignDrive | 89.07 | 73.18 |
| SparseDriveV2 | 89.15 | 70.00 |

结论：GeRo 把 ORION 从 77.74/54.62 推到 81.9/60.1，rollout 再到 85.7/63.9，但仍低于三个可部署的 6V 候选；‡ 的 87.2/68.8 也未超过 AlignDrive 的 SR 73.18，且定义未确认。

---

## 3. 延迟

```text
off:  0.306 s/frame
on:   0.940 s/frame
ratio: 3.07x
10Hz budget: 0.100 s/frame
```

- 即使不开 rollout，0.306 s/frame 也只有约 **3.3 Hz**；
- 开 rollout 后 0.940 s/frame ≈ **1.06 Hz**，比 10Hz 预算慢约 **9.4×**；
- 对 S7 的 10Hz 控制回路不可接受；
- 0.940/0.306 与 slide 的 “3.1x” 一致。

---

## 4. 对 S7/S5 的影响

- **不是 S7 候选**：没有公开 agent/checkpoint，输入是 language-conditioned rollout，延迟远超 10Hz；
- **不是 S5 教师**：没有施工场景语义/特权接口；
- 可作为 **ORION 家族上限参考**：GeRo 证明 ORION + 生成式 rollout 能提升 B2D，但代价是 3× 延迟；
- 若未来放代码，也只能做离线/研究，不能进 CC BY-NC-ND 提交镜像；
- 当前 S7 仍优先 SparseDriveV2 / AlignDrive / HiP-AD 这些可部署候选。

---

## 5. CPU-only 校验

```text
OK: GeRo paper contract (CPU only).
  NeurIPS 2026, arXiv 2601.11475; license CC BY-NC-ND 4.0
  no public code/weights found; paper-only watchlist
  B2D GeRo (ORION): 81.90/60.10, 0.306 s/frame
  B2D + rollout:    85.70/63.90, 0.940 s/frame
  rollout latency is 3.1x and >100 ms/frame -> not 10 Hz
  below SparseDriveV2/AlignDrive/HiP-AD in DS and SR
  => watchlist only; not S7/S5
```

事实文件：`repos/ad_models/gero/FACTS.json`。  
测试：`experiments/ad_models/test_gero_contract.py`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- GeRo 的论文/会议/license/无公开代码状态；
- B2D 81.9/60.1、rollout 85.7/63.9、0.306/0.940 s/frame；
- rollout 延迟 3.1×，远高于 10Hz；
- 分数低于三个可部署 6V 候选。

### 没证明

- 论文数字的本地复现；
- ‡ 变体的定义/公平性；
- 真实 3090 延迟/显存；
- 代码/权重是否会发布；
- CARLA 闭环。

---

## 7. 参考

- <https://arxiv.org/abs/2601.11475>
- <https://neurips.cc/media/neurips-2026/Slides/155620.pdf>
- `repos/ad_models/gero/FACTS.json`、`SOURCE.md`
- `experiments/ad_models/test_gero_contract.py`
- `ORION`/`SparseDriveV2`/`AlignDrive`/`HiP-AD` 相关 note
