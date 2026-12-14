# FIVE-VLA：641M 单前视 VLA，B2D 90.95/77.27，但权重 "Coming soon"

更新：2026-12-14  
来源：arXiv **2609.18623**（2026-09-16）、论文 PDF、`fiveai/five-vla` README/API、项目页。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：FIVE-VLA 是目前最强的 **单前视 camera-only VLA** 之一：**641M** 参数、FastViTHD 把 448×896 压成 **98 tokens**、RAM 复用上一帧 action tokens；B2D **DS 90.95 / SR 77.27**、F2D Gen **77.5 / 67.0**；A100 **29.96 fps**、T4 FP16 **14.2 fps**。它的 SR 高于 AlignDrive 73.18、SparseDriveV2 70.00、HiP-AD 69.09；但 **code/checkpoint 尚未发布**（"Coming soon"），repo 只有 README，不能本地验证。它是 S7 1V fallback 的强候选，不是 6V drop-in。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **FIVE-VLA: Fast and EffectIVE Autonomous Driving with Recurrent Action Memory** |
| 会议 | **NeurIPS 2026** |
| arXiv | **2609.18623**（2026-09-16） |
| 单位 | Robert Bosch GmbH；Five AI Ltd. |
| 作者 | Kemal Oksuz, Alexandru Buburuzan, Yuhan Yao, Puneet K. Dokania |
| 项目页 | <https://www.five.ai/research/five-vla> |
| 代码 | `fiveai/five-vla`（**只有 README + 一个 asset**；无 LICENSE） |
| checkpoint | **"Coming soon"** |
| 参数 | **641M** |

---

## 2. 架构

| 组件 | 参数量 |
|---|---:|
| FastViTHD vision encoder | 125M |
| Qwen2 LLM | 358M |
| vision-language adapter | 3.6M |
| text tokenizer | 136M |
| target-point adapter | 0.6M |
| RAM（encoder 7M + decoder 10M） | 17M |
| path decoder | 0.6M |
| speed decoder | 0.2M |
| **total** | **641M** |

关键：

- **448×896 → 98 vision tokens**，不切 tile；比 SimLingo 的 512 tokens 少 5×；
- **Recurrent Action Memory (RAM)**：上一帧 action tokens 作为当前帧条件；
- efficient driving 模式**不生成 text/CoT**，单 forward 出轨迹；
- 支持 1 camera / 4 cameras；B2D/F2D 用 **front camera only**。

---

## 3. Bench2Drive

| 方法 | Sensors | CoT | DS | SR (%) | Mean Ability |
|---|---|---|---:|---:|---:|
| SimLingo | S | ✓ | 85.07 | 67.27 | 67.03 |
| ORION | M | ✗ | 77.74 | 54.62 | 54.72 |
| AutoVLA | M | ✓ | 78.84 | 57.73 | — |
| HiP-AD | M | — | 86.77 | 69.09 | 65.98 |
| BridgeDrive | S,L | — | 87.99 | 74.99 | 73.15 |
| **FIVE-VLA** | **S** | **✗** | **90.95** | **77.27** | **78.75** |

注意：

- FIVE-VLA 的 **SR 77.27** 高于 AlignDrive 73.18、SparseDriveV2 70.00、HiP-AD 69.09、LinkVLA 74.55；
- **DS 90.95 比 LinkVLA 91.01 低 0.06**，所以“SOTA”取决于看 DS 还是 SR/mean ability；论文的 “surpassing all” 应理解为 SR/mean ability，不是 DS 绝对最高；
- 单前视超过 BridgeDrive（3V+LiDAR）约 +3 DS / +2 SR，是论文强调的点；
- 这些是论文数字，未本地复现。

---

## 4. Fail2Drive

| 方法 | In-Dist DS | In-Dist SR | In-Dist HM | Gen DS | Gen SR | Gen HM |
|---|---:|---:|---:|---:|---:|---:|
| HiP-AD | 74.1 | 70.7 | 72.4 | 67.1 | 56.7 | 61.5 |
| AlignDrive | 74.7 | 75.7 | 75.2 | 68.6 | 62.7 | 65.5 |
| SimLingo | 82.6 | 79.3 | 80.9 | 71.7 | 55.0 | 62.2 |
| **FIVE-VLA** | **86.0** | **83.7** | **84.8** | **77.5** | **67.0** | **71.9** |
| BridgeDrive | 91.6 | 95.0 | 93.3 | 81.9 | 75.0 | 78.3 |

- Gen 相对 In-Dist：DS −9.9%、SR −20.0%、HM −15.3%；
- F2D Gen SR **67.0**，高于 HiP-AD 56.7、AlignDrive 62.7、SimLingo 55.0；
- 仍低于 BridgeDrive 75.0（但 BridgeDrive 是 1+L）。

---

## 5. 效率

| 硬件 | FPS |
|---|---:|
| A100 | **29.96** |
| T4 BF16 | **3.89** |
| T4 FP16 | **14.2** |
| H200 | 56.71 |

- 论文称相对之前方法 **8–30×** 加速；
- 641M + 98 tokens，比 7B ORION 轻很多；
- **3090 未测**；按 T4/A100 区间推测可能在 10–20 fps，但必须实测；
- T4 BF16 只有 3.9 fps，说明低端/边缘设备仍需 FP16 或更小分辨率。

---

## 6. 输入/输出契约

输入：

- 单前视 RGB **448×896**；
- ego velocity（文本）；
- 两个 target points（`2×2`）；
- 文本 prompt；
- RAM 的上一帧 action tokens。

输出：

- **path waypoints**：ego frame，1 m 间隔，用于 steering；
- **speed waypoints**：固定时间间隔，**0.1 s**，用于 longitudinal；
- B2D 图中是 **20 path + 10 speed** action queries（waypoint 数按数据集而定）；
- PID controller 从 path/speed waypoints 生成控制。

对 S7 的含义：

- 输出不是 6×2，而是 path+speed 两套 waypoints；需要 adapter 转成 S7 `TrajectoryPrediction`/controller；
- 输入是 1V FOV?（论文未在正文明确 FOV；448×896 与 SimLingo 同源，需代码确认）；
- fixed-rig 6V 需要改输入，不是 drop-in。

---

## 7. 对 S7/S5 的判断

**S7：强 1V fallback 候选，但还不能上线。**

- 641M、30 fps A100、98 tokens，参数/延迟都比 MCL-VLA 更现实；
- B2D SR 77.27、F2D Gen SR 67.0，优于现有 1V 参考；
- 但 **code/checkpoint 未发布**，不能 smoke，也不能确认 3090 延迟；
- 单前视 FOV 与 fixed-rig 6V 不匹配；
- 若 checkpoint 发布且 3090 能到 ≥10 fps，它可能取代 SimLingo/SafeDriveVLA 成为 1V fallback 首选；但 AlignDrive 仍是 6V primary，直到 6V 接口验证。

**S5：不直接相关**，没有施工区语义；但 RAM + 高效视觉编码对 S5 在线推理有参考价值。

---

## 8. License/可用性

- repo：**无 LICENSE**（GitHub API license null）；
- 论文：arXiv.org perpetual non-exclusive；
- checkpoint：**"Coming soon"**，未发布；
- 当前不能复现 90.95/77.27，也不能再分发；
- 代码/权重发布后需重新确认 license。

---

## 9. CPU-only 校验

```text
OK: FIVE-VLA contract (CPU only).
  641M; 448x896 -> 98 tokens; RAM 17M; single front camera
  B2D 90.95/77.27; F2D Gen 77.5/67.0
  29.96 fps A100; 3.89/14.2 fps T4 BF16/FP16
  no code/weights; checkpoint coming soon; no CARLA/GPU
```

事实文件：`repos/ad_models/fivevla/FACTS.json`。  
测试：`experiments/ad_models/test_fivevla_contract.py`。

---

## 10. 证明了什么 / 没证明什么

### 证明

- NeurIPS 2026、arXiv 2609.18623、Bosch/Five AI；
- 641M、448×896→98 tokens、RAM 17M、path/speed decoders；
- B2D 90.95/77.27；F2D 86.0/83.7/84.8 → 77.5/67.0/71.9；
- A100 29.96 fps、T4 3.89/14.2 fps；
- repo 只有 README、无 LICENSE、checkpoint "Coming soon"；
- 单前视，不是 fixed-rig 6V。

### 没证明

- 本地复现；
- 3090 显存/延迟；
- fixed-rig 6V 适配；
- FOV/标定细节（需代码）；
- 代码/权重 license；
- 实时闭环在 3090 上可行。

---

## 11. 参考

- <https://arxiv.org/abs/2609.18623>
- <https://www.five.ai/research/five-vla>
- <https://github.com/fiveai/five-vla>
- `repos/ad_models/fivevla/{FACTS.json,SOURCE.md,ABSTRACT.md,README.md,github_repo_metadata.json}`
- `experiments/ad_models/test_fivevla_contract.py`
