# DRIFT：255M 单前视 VLA，B2D 97.03/89.39，Jetson 无 LM 28.5 FPS，但无 code/weights

更新：2026-12-14  
来源：arXiv **2611.24719**（2026-11-18）、论文 PDF、`drift-e2e/DRIFT` README/API、项目页。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：DRIFT 是目前最强的 **单前视 camera-only** 结果之一：**255M with LM / 120M without LM**，B2D **97.03/89.39**（有 LM，RR=2）和 **95.97/86.52**（无 LM）；无 LM 在 **Jetson AGX Orin 35.07 ms / 28.52 FPS**。它用 **SmolLM2-135M** + surrogate reasoning，可在运行时开关语言推理。但 repo 只有 README，**无 code/weights/LICENSE**。如果发布，它可能成为 S7 1V fallback 的首选，甚至超过 FIVE-VLA；当前不能 smoke。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DRIFT: Detachable Reasoning for Runtime-Flexible and Efficient End-to-End Driving** |
| arXiv | **2611.24719**（2026-11-18，cs.CV） |
| 单位 | Technical University of Munich；BMW Group；University of Glasgow；TU Wien |
| 作者 | Emad Aghajanzadeh, Bethany Anne Wong, Leonhard Kunze, Moritz Thoma, Maximilian Forstenhäusler, Nael Fasfous, Manoj Rohit Vemparala, Pierpaolo Mori, Christos Anagnostopoulos, Daniel Mueller-Gritschneder, Ulf Schlichtmann |
| 项目页 | <https://drift-e2e.github.io/> |
| 代码 | `drift-e2e/DRIFT`（**只有 153-byte README**；无 LICENSE） |
| 权重 | **未发布** |
| 参数 | **255M with LM / 120M without LM** |

---

## 2. 架构

- **SmolLM2-135M** 轻量 LM，做 VQA 和 action commentary；
- 把 driving backbone 的中间表示投影到 language embedding space；
- **surrogate reasoning**：planner 训练时蒸馏 LM 的 reasoning features，推理时可只吃 surrogate；
- **runtime-flexible**：planner 可以条件于 LM reasoning 或 surrogate reasoning；
- reasoning rate (RR) 控制 LM 调用频率；B2D 最优 **RR=2**；
- 输出：spatial path + temporal waypoints + target speed；
- 训练：LEAD 1M frames，8×H100。

输入：

- **front camera only**；
- ego speed、navigation commands、target points；
- 无 LiDAR；
- 不是 fixed-rig 6V。

---

## 3. Bench2Drive

| 配置 | Params | DS | SR (%) |
|---|---:|---:|---:|
| DRIFT w/o LM | **120M** | **95.97 ±0.65** | **86.52 ±1.60** |
| **DRIFT w/ LM (RR=2)** | **255M** | **97.03 ±0.09** | **89.39 ±0.95** |
| LinkVLA | 1B | 91.01 | 74.55 |
| SimLingo | 1B | 85.07 | 67.27 |
| TFv6 | 126M | 95.20 | 86.80 |
| BridgeDrive | – | 96.34 | 89.25 |

注意：

- w/ LM 的 97.03/89.39 是 **3 次闭环均值**；
- 比 LinkVLA **+6.0 DS / +14.8 SR**，参数少约 4×；
- 比 BridgeDrive **+0.7 DS**，在 run variance 内；
- 比 privileged LEAD 96.80/96.60：DS 略高，SR 仍低；比 PDM-Lite 97.02/92.27：DS 基本持平，SR 低；
- 因此不是 overall SOTA，但是 **camera-only SOTA 级**。

---

## 4. 延迟（Jetson AGX Orin）

| 配置 | Params | Latency | FPS | GPU Mem | FLOPs |
|---|---:|---:|---:|---:|---:|
| DRIFT w/o LM | 120M | **35.07 ms** | **28.52** | 0.48 GiB | 150.6 G |
| DRIFT w/ LM (RR=1) | 255M | **172.03 ms** | **5.81** | 1.69 GiB | 308.5 G |
| SimLingo | 1000M | 417.81 ms | 2.39 | 2.89 GiB | 2338.6 G |

- batch 1、MAXN、mixed precision、TensorRT；
- **无 LM 模式**是实时候选：28.5 FPS，0.48 GiB；
- 有 LM 每帧调用只有 5.8 FPS；RR=2 会介于两者之间（论文未给 RR=2 的精确延迟）；
- 运行时切换峰值 1.69 GiB；
- **3090 未测**；按 Jetson/T4 对比，3090 可能更快，但需实测。

---

## 5. NAVSIM / AlpaSim

| 配置 | Params | PDMS | EPDMS | AlpaSim |
|---|---:|---:|---:|---:|
| DRIFT w/o LM | 125M | 87.4 | 32.5 | 89.5 |
| DRIFT w/ LM | 260M | 87.3 | 32.8 | 89.5 |

- 与 Qwen-Drive-1.0 (4B) 比：navtest 差 0.5 PDMS，但参数 1/32；navhard EPDMS 更高（32.5 vs 30.5）。

---

## 6. 对 S7/S5 的判断

**S7：最强 1V fallback 候选，但当前不可用。**

- 120M 无 LM 模式 B2D **95.97/86.52**、Jetson **28.5 FPS**，比 FIVE-VLA（641M、90.95/77.27）更强、更轻；
- 255M 有 LM 模式 B2D **97.03/89.39**，可用于复杂场景/离线教师；
- 单前视，不是 fixed-rig 6V；需要 adapter/重训；
- **repo 无 code/weights/LICENSE**，不能 smoke，也不能确认 3090 延迟；
- 若发布且 3090 无 LM 模式 ≥10 FPS，它可能取代 FIVE-VLA 成为 1V fallback 首选；AlignDrive 仍是 6V primary。

**S5：不直接相关。**

- 无施工区语义；
- 但 runtime reasoning rate / surrogate reasoning 对 S5 在线推理调度有参考价值。

---

## 7. License/可用性

- repo：**无 LICENSE**（GitHub API license null）；
- 论文：arXiv.org perpetual non-exclusive；
- 权重：**未发布**；
- 当前不能复现 97.03/89.39，也不能再分发；
- 发布后需重新确认 code/weights license。

---

## 8. CPU-only 校验

```text
OK: DRIFT contract (CPU only).
  255M with LM / 120M without; SmolLM2-135M; front camera only
  B2D 97.03/89.39 with LM; 95.97/86.52 without LM
  Jetson AGX Orin 35.07 ms/28.52 FPS without LM
  repo README only; no code/weights; no CARLA/GPU
```

事实文件：`repos/ad_models/drift/FACTS.json`。  
测试：`experiments/ad_models/test_drift_contract.py`。

---

## 9. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.24719、TUM/BMW/Glasgow/TU Wien；
- 255M/120M、SmolLM2-135M、surrogate reasoning、RR=2；
- B2D 97.03/89.39（LM）、95.97/86.52（无 LM）；
- Jetson 35.07 ms/28.52 FPS（无 LM）、172.03 ms/5.81 FPS（LM RR=1）；
- NAVSIM 87.4/32.5/89.5（无 LM）；
- repo 只有 README、无 LICENSE、无权重。

### 没证明

- 本地复现；
- 3090 显存/延迟；
- fixed-rig 6V 适配；
- RR=2 的精确延迟；
- code/weights license；
- 实时闭环在 3090 上可行。

---

## 10. 参考

- <https://arxiv.org/abs/2611.24719>
- <https://drift-e2e.github.io/>
- <https://github.com/drift-e2e/DRIFT>
- `repos/ad_models/drift/{FACTS.json,SOURCE.md,ABSTRACT.md,README.md,github_repo_metadata.json,project_page.html}`
- `experiments/ad_models/test_drift_contract.py`
