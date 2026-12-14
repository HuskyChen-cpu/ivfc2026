# SWIFT：双 GPU 异步世界-动作系统，6V B2D 80.30/56.36，前景 109.9 ms

更新：2026-12-15  
来源：arXiv **2611.23813**（2026-11-18）、论文 PDF/HTML。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：SWIFT 是 **部署导向的双 GPU 异步 world-action 系统**：后台 **2B Video DiT** 慢速更新 surround-view 世界 K/V，前台 **0.3B Action DiT** + freshness carrier（16.97–19.23ms）用当前 6 相机图像做实时动作。Bench2Drive **6 相机 288×512** 上 **DS 80.30±0.32 / SR 56.36±0.79**，前景延迟 **109.9 ms**；DS 低于 AlignDrive/SparseDriveV2，但在 camera-only world-action 方法里最高。无 code/weights，双 H20 GPU，单 3090 部署未测。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **SWIFT: Slow World, Instant Freshness, and Timely Action for Asynchronous Autonomous Driving** |
| arXiv | **2611.23813**（2026-11-18，cs.CV） |
| 单位 | Hello Robotaxi；Zhejiang University；Tongji University |
| 作者 | Jiazhe Wang, Tianyi Yang, Ruihang Li, Fan Lu, Xianming Zeng, Jianyun Xu, Xingliang Liu, Lei Yang |
| 类型 | 异步 world-action 系统 |
| code/weights | **未发布**（无 GitHub/HF code/checkpoint 链接） |
| License | arXiv.org perpetual non-exclusive |

---

## 2. 架构

| 组件 | 事实 |
|---|---|
| 后台 GPU | **2B Video DiT**（28 layers，Cosmos-Predict2.5 初始化）；stream clean surround-view history → cached world K/V + residuals |
| 前台 GPU | **0.3B Action DiT**；结合最新 world K/V 与 live freshness K/V 出轨迹 |
| Freshness carrier | 冻结 multi-camera encoder + gated K/V adapter；**16.97–19.23 ms** |
| Scorer | 可选 **5.2M** visual trajectory scorer |
| 加速 | 相对 synchronous execution **4.7×**（matched accuracy） |
| 硬件 | **2× NVIDIA H20**（background world + foreground action） |

核心：

- 把慢 world update 移出 observation→action critical path；
- 前台每步用当前 surround-view 图像更新 gated K/V，不用等 Video DiT；
- 世界上下文年龄约 1.0–1.9s，仍能保持 matched accuracy；
- 可选 scorer 对候选轨迹打分。

---

## 3. 传感器

| Benchmark | 配置 |
|---|---|
| Bench2Drive | **6 cameras 288×512** |
| NAVSIM | **7 cameras 240×416** |
| LiDAR | 无 |
| fixed-rig 6V | **否**（是 B2D 6 相机协议，不是 IVFC fixed-rig） |

注意：SWIFT 是 6 相机 B2D 协议，相机安装/标定不是 IVFC fixed-rig；但它是目前少见的 **6V 异步**参考。

---

## 4. Bench2Drive

| 方法 | DS | SR (%) | Emerg. Brake | Give Way | Latency (ms) |
|---|---:|---:|---:|---:|---:|
| MindDriver | 65.48 | 39.55 | – | – | 1000.0 |
| Raw2Drive | 71.36 | 50.24 | 60.00 | 50.00 | 604.0 |
| World4Scorer | 73.27 | 46.36 | – | – | – |
| MomWorld | 74.07 | 50.00 | 61.71 | 50.00 | – |
| GraphWorld | 76.71 | 44.22 | 49.09 | 50.00 | – |
| PerlAD | 78.70 | 57.27 | 68.33 | 50.00 | – |
| WPT (teacher) | 79.23 | 54.54 | 65.00 | 50.00 | – |
| UniDrive-WM | 79.31 | 56.42 | 79.98 | 40.00 | 2500.0 |
| **SWIFT** | **80.30 ±0.32** | **56.36 ±0.79** | **88.33** | **60.00** | **109.9** |

注意：

- SWIFT 是 camera-only world-action 方法里 **DS 最高**；
- 但 DS 80.30 低于 AlignDrive 89.07/SparseDriveV2 89.15/HiP-AD 86.77；
- 前景 109.9ms 比同步 world-action 604–2500ms 快很多；
- 6 相机、无 LiDAR；3 seeds；
- 论文数字，未本地复现。

---

## 5. NAVSIM / Waymo / nuScenes

| Benchmark | 结果 |
|---|---|
| NAVSIM | **94.2 PDMS** at **198.4 ms**（with scorer） |
| Waymo E2E hidden | **8.0050 RFS** |
| nuScenes | **0.54 m** endpoint, **0.03%** collision |

- NAVSIM 94.2 是 with scorer；without scorer 88.5–89.9 视 pretraining；
- scaling：Cosmos-Predict2.5 init 88.5 without scorer；1M clips 89.9；10M clips 90.7；final with scorer 94.2；
- 这些是论文结果，不是本地实测。

---

## 6. 对 S7/S5 的判断

**S7：6V 异步架构参考，不是 drop-in。**

- 6 相机 B2D 协议，比 1V 模型更接近 S7 的多相机形态；
- 前景 109.9ms + 后台世界更新异步，和 S7 AsyncPolicy/慢世界模型方向一致；
- 但需要 **2× H20**；单 3090 需要顺序跑或降频，未测；
- DS 80.30/56.36 低于 AlignDrive/SparseDriveV2/HiP-AD；
- 无 code/weights，不能 smoke；
- 6 相机安装/标定不是 IVFC fixed-rig；需要适配；
- 可作为 S7 异步 world-action 架构参考，不改变 AlignDrive primary。

**S5：不直接相关。**

- 无施工区语义/特权接口；
- 但异步 world context + live freshness 对施工区动态变化场景有参考价值；
- 不是 S5 教师/评测集。

---

## 7. License/可用性

- 论文：arXiv.org perpetual non-exclusive；
- code/weights：**未发布**；
- 不能复现 80.30/56.36 或 94.2；
- 当前只进 watchlist/异步架构参考。

---

## 8. CPU-only 校验

```text
OK: SWIFT async world-action contract (CPU only).
  2B background Video DiT + 0.3B foreground Action DiT
  B2D 80.30/56.36 at 109.9 ms; six 288x512 cameras
  NAVSIM 94.2 PDMS; two H20 GPUs; no code/weights
  no CARLA/GPU
```

事实文件：`repos/ad_models/swift/FACTS.json`。  
测试：`experiments/ad_models/test_swift_contract.py`。

---

## 9. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.23813、Hello Robotaxi/Zhejiang/Tongji；
- 双 GPU 异步架构：2B Video DiT + 0.3B Action DiT + freshness carrier + 5.2M scorer；
- B2D 6 cameras 288×512，80.30/56.36，foreground 109.9ms；
- NAVSIM 94.2 PDMS at 198.4ms；Waymo hidden 8.0050 RFS；nuScenes 0.54m/0.03%；
- 4.7× faster vs synchronous；
- 2× H20；无 code/weights。

### 没证明

- 本地复现；
- 单 3090 可行性/延迟；
- fixed-rig 6V 适配；
- CARLA 运行时；
- code/weights license；
- S5 场景效果。

---

## 10. 参考

- <https://arxiv.org/abs/2611.23813>
- <https://arxiv.org/html/2611.23813>
- `repos/ad_models/swift/{FACTS.json,SOURCE.md,ABSTRACT.md}`
- `experiments/ad_models/test_swift_contract.py`
