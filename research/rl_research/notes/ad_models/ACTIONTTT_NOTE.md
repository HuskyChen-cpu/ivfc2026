# ActionTTT：几何约束 test-time training，B2D 97.07/89.6，但无代码

更新：2026-12-14  
来源：arXiv **2612.11112**（2026-12-07）、论文 PDF。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：ActionTTT 是一个**通用 test-time trajectory correction** 方法：冻结预训练动作模型，保留原 decoder 作 reference，在 backbone 特征上加一个轻量 TTT head，每帧只做 **一次梯度更新** 并立即 reset；用障碍几何/未来点云监督更新后的轨迹。它把 **BridgeDrive backbone** 的 B2D 220 闭环从 95.83/87.9 提到 **97.07/89.6**，但每帧 **256.2 ms（B300）**，且**没有公开代码/权重**。对 S7 是“可插到现有 planner 上的安全修正”参考，不是现成方案。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **ActionTTT: Geometry-Grounded Test-Time Training for Driving Action Models** |
| arXiv | **2612.11112**（2026-12-07，cs.CV） |
| 单位 | Tongji University；Bosch Research Shanghai；USTC；BIT；Tsinghua |
| 作者 | YiZhan Qu, Ziming Liu, Di Yang, Qinghong Sun, Leichen Wang, Hao Sun, Guangyu Gao, Junliang Xing |
| 代码/权重 | **无公开链接**（2026-12-14） |
| License | arXiv.org perpetual non-exclusive |
| 类型 | test-time training / trajectory correction，不是独立 driving model |

---

## 2. 方法

- 冻结预训练 action model 的 backbone 和原 decoder；
- 原 decoder 输出 reference trajectory；
- 在 backbone 特征上加轻量 **TTT trajectory head**；
- 每帧做 **一次梯度步**，更新 head 权重，输出修正轨迹，然后 reset；
- 训练时通过单步更新反传，让 head 学会把几何反馈转成 road-compliant、intent-preserving 的修正；
- camera-only：**DepthTTT** 用一步 depth-head 更新把 2D 图像抬到 3D metric points；
- LiDAR：**PointAhead** 预测 4D time-indexed obstacle points，处理移动车辆让出的空间。

backbone 覆盖：

- DiffusionDrive
- DrivoR
- Qwen-Drive-1.0-RL
- SimWAM-RL
- BridgeDrive

---

## 3. Bench2Drive（220 闭环）

| 方法 | Mod. | DS | SR (%) | Latency (ms) |
|---|---|---:|---:|---:|
| TFv6† | C&L | 95.70 | 87.4 | 122 |
| BridgeDrive† | C&L | 95.83 | 87.9 | 170.7 |
| **ActionTTT（BridgeDrive）** | **C&L** | **97.07** | **89.6** | **256.2** |
| LEAD（privileged） | – | 96.80 | 96.60 | – |
| PDM-Lite（privileged） | – | 97.02 | 92.27 | – |

注意：

- 97.07/89.6 高于同表 reproduced TFv6/BridgeDrive；
- 但仍低于 privileged LEAD/PDM-Lite 的 SR，**不是 overall SOTA**；
- 延迟是 **one B300** 上 256.2 ms/frame，3090 未测；
- B2D 220 结果来自论文，未本地复现。

NAVSIM：

| 配置 | PDMS |
|---|---:|
| camera+LiDAR | **94.8** |
| camera-only | **94.2** |

---

## 4. 对 S7 的判断

**可插到 S7 planner 的安全修正层，但不是 drop-in。**

- 方法本身与 backbone 解耦，理论上可加在 AlignDrive/SparseDriveV2/HiP-AD 上；
- 需要：
  - 对应 backbone 的特征接口；
  - 重新训练 TTT head（离线监督 + 单步更新反传）；
  - 几何输入：LiDAR/深度/未来点云；
- 256.2 ms（B300）对 10Hz 闭环偏慢，3090 更慢；只能低频/异步；
- 无代码/权重，当前不能接入 S7；
- 不是 6V 专用，仍要处理 fixed-rig 6V 的几何/标定。

**S5：不直接相关**，没有施工区语义；但“用几何 clearance 修正轨迹”可借鉴到施工区绕行。

---

## 5. License/可用性

- 论文：arXiv.org perpetual non-exclusive；
- 代码/权重：未发布，无 GitHub/HF 链接；
- 不能复现 97.07/89.6，也不能再分发；
- 当前只进 watchlist，等 code 发布后再评估接入成本。

---

## 6. CPU-only 校验

```text
OK: ActionTTT contract (CPU only).
  B2D 220 closed-loop: 97.07/89.6 (BridgeDrive backbone)
  256.2 ms/frame on one B300; camera+LiDAR
  test-time trajectory head; 5 backbones
  no code/weights; no CARLA/GPU
```

事实文件：`repos/ad_models/actionttt/FACTS.json`。  
测试：`experiments/ad_models/test_actionttt_contract.py`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.11112、Bosch Research/Tongji 等；
- 冻结 backbone + 单步 TTT head + DepthTTT/PointAhead；
- B2D 220：97.07/89.6，256.2 ms（B300）；
- NAVSIM 94.8/94.2 PDMS；
- 5 个 backbone 的跨模型验证；
- 无公开代码/权重。

### 没证明

- 本地复现；
- 3090 延迟/显存；
- fixed-rig 6V 适配；
- 与 AlignDrive/SparseDriveV2/HiP-AD 的接口兼容；
- code/weight license。

---

## 8. 参考

- <https://arxiv.org/abs/2612.11112>
- <https://arxiv.org/pdf/2612.11112>
- `repos/ad_models/actionttt/{FACTS.json,SOURCE.md,ABSTRACT.md}`
- `experiments/ad_models/test_actionttt_contract.py`
