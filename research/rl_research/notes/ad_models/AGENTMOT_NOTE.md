# AgentMoT：agentic MoT，B2D v0.0.3 94.48/85.45、v0.0.4 92.33/82.73，但无 code/weights

更新：2026-12-14  
来源：arXiv **2611.30389v1**（2026-11-23）HTML。只读/CPU；未跑 CARLA/GPU、未下载代码/权重。  
结论先行：AgentMoT 用 **Agentic Mixture-of-Transformers**（Qwen3-VL-2B agent expert + world expert + action expert）和 Router/self-scheduler，在 B2D **v0.0.3 94.48/85.45**、**v0.0.4 92.33/82.73**。这是目前看到的最强 PDM-Lite-trained 模型之一，且 v0.0.4 是新 220；但 **没有公开 code/weights**，输入是 front RGB + LiDAR + rear RGB（不是 fixed-rig 6V），103.57 ms/tick 是 **RTX 5090 估计**，不是 3090 实测。paper-only watchlist，不是 S7 可部署候选。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | AgentMoT: An Agentic Mixture-of-Transformers for End-to-End Autonomous Driving |
| arXiv | **2611.30389** |
| 提交 | 2026-11-23 |
| 作者 | Qihang Huang 等 |
| 会议 | 未标注（arXiv preprint） |
| License | arXiv.org perpetual non-exclusive license；code/weights 未声明 |
| 代码/权重 | **无公开链接** |

---

## 2. 方法

- 三个 expert：**agent**（Qwen3-VL-2B，28 layers/width 2048）、**world**（28 layers/width 1024）、**action**（28 layers/width 1024）；
- 三条 native pathway：
  - **A**：direct action（只用 action expert）；
  - **VLA**：action + agent；
  - **WAM**：action + agent + world；
- **Router** 读 64 BEV tokens + ego/navigation/context features，决定是否从 A 升级到 VLA/WAM；0.84M 参数；
- agent self-scheduler 根据 execution feedback 决定是否 reconsider；
- 输出：**6 个 XY waypoint / 3s + 20 点 spatial route**；
- world expert 预测 6 张 64×64 BEV semantic map（13 类，1m cell）；
- agent 用 role-specific LoRA adapter，backbone/ native planning 参数冻结。

输入：

- **front RGB + LiDAR**；
- 可选 **rear RGB**（two-view query）；
- speed/navigation/route command。

不是 fixed-rig 6V；LiDAR 是必需输入之一。

---

## 3. Bench2Drive

| 版本 | DS | SR (%) |
|---|---:|---:|
| **v0.0.3** | **94.48** | **85.45** |
| **v0.0.4** | **92.33** | **82.73** |

对比（v0.0.3）：

| 方法 | DS | SR (%) |
|---|---:|---:|
| AutoMoT+ | 89.42 | 74.09 |
| LinkVLA | 91.01 | 74.55 |
| **AgentMoT** | **94.48** | **85.45** |

注意：

- v0.0.4 的 **LEAD 95.59/87.28** 仍更高（外部 0.0.4 表）；
- 论文声称的是 **SOTA among PDM-Lite-trained models**，不是所有方法；
- v0.0.4 结果是新 220，比旧 220 更接近当前 S7 评测口径；
- 但无 checkpoint，不能本地复现。

---

## 4. 计算

- 论文估计从 **209.25 → 103.57 ms/tick**（−50.51%），来自 Router + self-scheduling；
- 测量：**RTX 5090**、batch 1、warmed model calls、GPU synchronization；
- **不含** input preprocessing、transport、execution-layer CPU work；
- 不是 3090 实测；3090 的 absolute latency/VRAM 未知。

---

## 5. 对 S7/S5 的判断

- **不是 S7 部署候选**：无 code/weights；输入 front+LiDAR+rear，不是 fixed-rig 6V；无 CARLA agent；
- **不是 S5 教师**：没有施工场景语义/特权接口；
- **强参考**：agentic MoT + Router/self-scheduler 是“按场景选择计算”的好思路；如果未来 code/weights 发布，值得优先评估；
- 训练数据 476 episodes、264 development routes；闭环 agent learning，复现成本未知；
- 当前只进 watchlist。

---

## 6. CPU-only 校验

```text
OK: AgentMoT paper contract (CPU only).
  arXiv 2611.30389; Qwen3-VL-2B + world/action experts; no code/weights
  B2D v0.0.3: 94.48/85.45; v0.0.4: 92.33/82.73
  LEAD v0.0.4 95.59/87.28 is higher; AgentMoT claim is PDM-Lite subset
  front RGB+LiDAR+rear RGB; 103.57 ms/tick on RTX 5090, not 3090
  paper-only watchlist; not S7-deployable
```

事实文件：`repos/ad_models/agentmot/FACTS.json`。  
测试：`experiments/ad_models/test_agentmot_contract.py`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.30389、Agentic MoT + Router/self-scheduler；
- B2D v0.0.3 94.48/85.45、v0.0.4 92.33/82.73；
- 输入 front RGB + LiDAR + optional rear RGB；
- 103.57 ms/tick 是 RTX 5090 估计；
- 无公开 code/weights。

### 没证明

- 本地复现任何指标；
- 3090 显存/延迟；
- fixed-rig 6V 适配；
- 训练成本/数据规模细节；
- code/weights 是否存在/何时发布；
- license。

---

## 8. 参考

- <https://arxiv.org/abs/2611.30389>
- `repos/ad_models/agentmot/{SOURCE.md,FACTS.json}`
- `experiments/ad_models/test_agentmot_contract.py`
- `BENCH2DRIVE_004_VAL.md`、`INTERACTVLA_NOTE.md`、`BLUE_NOTE.md`
