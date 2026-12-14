# MCL-VLA：单前视 image-only VLA，B2D 92.59/80.76，但 1.58–1.64 s/tick 且未放代码

更新：2026-12-14  
来源：arXiv **2612.17896**（2026-12-11）、论文 PDF、arXiv API。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：MCL-VLA 是目前 **image-only VLA** 的强结果：Bench2Drive **DS 92.59 / SR 80.76**，Fail2Drive Gen **78.5 / 67.0**，模型只有 **644M**（150M trainable），K=3 多假设只比单假设多 **4%** 时间。但它是 **单前视 1024×512 FOV110**，不是 fixed-rig 6V；**1.58–1.64 s/tick** 远超 1s，且 **code/checkpoints 未发布**。当前只能作为 S7 的 image-only 参考/watchlist，不是可部署候选。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **MCL-VLA: Multiple Choice Driving with Vision-Language-Action Models** |
| arXiv | **2612.17896**（2026-12-11，cs.CV） |
| 单位 | APTIKAL/LIG/Université Grenoble Alpes；Valeo.ai；Sorbonne Université |
| 作者 | Amaia Cardiel, Monika Wysoczańska, Sara Meziane, Ellington Kirby, Éloi Zablocki, Elias Ramzi, Eric Gaussier |
| 代码/权重 | **未发布**；论文写 “Code and checkpoints will be released” |
| License | arXiv.org perpetual non-exclusive；code/weights license 未知 |
| 骨干 | FastVLM-0.5B |
| 参数 | **644M total；150M trainable** |

---

## 2. 方法

- **Multiple Choice Learning**：一个短后缀的 learnable queries 在同一 forward 里预测 **K=3** 条轨迹；
- winner-takes-all loss 把 queries 变成 scene-adaptive anchors；
- 同一 pass 的 scoring queries 选择要执行的轨迹；
- 无角色监督下，三条假设自发 specialization 成 **fast / medium / slow**；
- K=3 只比单轨迹多 **4%** 时间。

输入：

- **单前视 RGB 1024×512，FOV 110°**；
- ego speed（文本 token）；
- **无 LiDAR / radar**。

输出：多条候选轨迹 + 评分，选择一条执行。

---

## 3. Bench2Drive（官方 220）

| 方法 | Cam. | DS | SR (%) |
|---|---:|---:|---:|
| ORION | 6 | 77.74 | 54.62 |
| AutoVLA | 1 | 78.84 | 57.73 |
| ORION + GeRo | 6 | 81.90 | 60.10 |
| SimLingo | 1 | 85.07 | 67.27 |
| TakeVLA | 1 | 89.72 | 73.73 |
| AnchorVLA | 1 | 89.92 | 77.28 |
| BLUE | 1 | 90.58 | 76.18 |
| FIVE-VLA | 1 | 90.95 | 77.27 |
| LinkVLA | 1 | 91.01 | 74.55 |
| **MCL-VLA** | **1** | **92.59 ±0.49** | **80.76 ±2.23** |

- 论文声称 **image-only VLA 最高 DS/SR**；
- 比 LinkVLA +1.6 DS、比 AnchorVLA +3.5 SR；
- 单前视超过 6V ORION/ORION+GeRo；
- 仍低于 LiDAR/radar 方法：BridgeDrive 96.34/89.25、TFv6 95.20/86.80。

---

## 4. Fail2Drive（100 对）

| 方法 | In-Dist DS | In-Dist SR | In-Dist HM | Gen DS | Gen SR | Gen HM |
|---|---:|---:|---:|---:|---:|---:|
| HiP-AD | 74.1 | 70.7 | 72.4 | 67.1 | 56.7 | 61.5 |
| AlignDrive | 74.7 | 75.7 | 75.2 | 68.6 | 62.7 | 65.5 |
| SimLingo | 82.6 | 79.3 | 80.9 | 71.7 | 55.0 | 62.2 |
| BLUE | 85.7 | 84.0 | 84.8 | 73.9 | 59.0 | 65.6 |
| **MCL-VLA** | **86.4** | **83.0** | **84.7** | **78.5** | **67.0** | **72.3** |
| BridgeDrive | 91.6 | 95.0 | 93.3 | 81.9 | 75.0 | 78.3 |

- MCL-VLA 的 Gen SR **67.0**，在 image-only 里很强，但 BridgeDrive（LiDAR）仍有 **75.0**；
- Gen 相对 In-Dist：DS −9.2%、SR −19.3%、HM −14.6%；
- 这些是论文数字，不是本地实测。

---

## 5. 延迟/训练

| 项 | 数值 |
|---|---:|
| 单假设 | **1.58 s/tick** |
| K=3（未 post-train） | **1.64 s/tick** |
| K=3 开销 | **+3.8%**（论文写 4%） |
| 训练硬件 | **8× NVIDIA H100** |
| 训练数据 | SimLingo ~15k routes / 2.04M frames + LEAD ~9k routes / 1.04M frames |
| On-policy post-training | 400 routes ×5 seeds = 29 h |

注意：

- **1.58–1.64 s/tick 远超 1s**；S7 AutoMoT AsyncPolicy 的 `max_prediction_age=1.0s` 会直接判 stale；
- 延迟表未标 GPU，不能假设 3090 能实时；
- 644M 权重容量不大，但 VLM/视觉 token 的 3090 显存/延迟未测。

---

## 6. 对 S7/S5 的判断

**S7：image-only 强参考，不是 drop-in。**

- 单前视 FOV110 vs fixed-rig 6V FOV64.5：视野/相机数不匹配；
- 1.58–1.64 s/tick，10Hz 闭环不可能；
- 无代码/权重，无法本地 smoke；
- 但 644M + K=3 多假设 + 4% 开销，是“用多候选提升鲁棒性”的好参考；若未来放代码，可在 3090 上做单帧/低频率 smoke，但不适合作主实时策略；
- 可作为 image-only 上限/蒸馏参考，不能替代 AlignDrive/SparseDriveV2/HiP-AD。

**S5：不直接相关。**

- 没有施工区语义/特权接口；
- 但 Figure 1 展示了 work zone 场景下的 fast/slow/medium 假设切换，对 S5 行为层有参考价值。

---

## 7. License/可用性

- 论文：arXiv.org perpetual non-exclusive；
- 代码/checkpoints：**未发布**，无 GitHub/HF 链接；
- 不能复现 92.59/80.76，也不能再分发权重；
- 当前只进 watchlist。

---

## 8. CPU-only 校验

```text
OK: MCL-VLA contract (CPU only).
  B2D 92.59/80.76 image-only; F2D Gen 78.5/67.0
  single front camera 1024x512 FOV110; 644M params
  1.58/1.64 s per tick; code/checkpoints unreleased
  no weights; no CARLA/GPU
```

事实文件：`repos/ad_models/mclvla/FACTS.json`。  
测试：`experiments/ad_models/test_mclvla_contract.py`。

---

## 9. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.17896、Valeo.ai/Université Grenoble Alpes/Sorbonne；
- FastVLM-0.5B、644M/150M、K=3、4% 开销；
- B2D 92.59/80.76；F2D Gen 78.5/67.0/72.3；
- 单前视 1024×512 FOV110，无 LiDAR；
- 1.58/1.64 s/tick；8×H100 训练；
- code/checkpoints 未发布。

### 没证明

- 本地复现；
- 3090 显存/延迟；
- fixed-rig 6V 适配；
- 实时闭环可行性；
- 代码/权重 license。

---

## 10. 参考

- <https://arxiv.org/abs/2612.17896>
- <https://arxiv.org/pdf/2612.17896>
- `repos/ad_models/mclvla/{FACTS.json,SOURCE.md,ABSTRACT.md}`
- `experiments/ad_models/test_mclvla_contract.py`
- `FAIL2DRIVE_NOTE.md`（F2D 对照）
