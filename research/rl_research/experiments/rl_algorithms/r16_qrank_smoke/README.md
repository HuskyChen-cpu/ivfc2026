# r16 synthetic Q-ranking smoke：IQL vs CQL

**重要：合成数据、proxy 动作/奖励，没有真实 r16，也没有碰撞标签。**  
目的：验证“离线 Q 能否把专家动作排在扰动动作之前”，即 Q 作为候选重排/安全 veto 的最小链路。**不是 r16 效果 benchmark。**

## 1. 设计

- 数据与 `r16_offline_val_smoke` 相同：20 cases × 60 frames → 1,180 transitions；
- 按 case 分 **16 train / 4 val**（944 / 236），val cases = S9/S10/S12/S14；
- state 53 / action 3（proxy）；
- 训练 IQL 和 CQL 各 2,000 步，固定 seed 0；
- 对每个 val 样本：
  - 专家动作 = 数据集里的 proxy action；
  - 8 个扰动候选 = 专家动作 + Gaussian noise（σ=.05），clip 到动作范围，并做 throttle/brake 互斥；
  - 用 Q(s,·) 排序，统计：
    - `pair_acc`：专家 Q > 单个扰动 Q 的比例；
    - `top1_acc`：专家 Q 在 1 个专家 + 8 个扰动中排第一的比例；
    - `q_margin`：`mean(Q_expert - mean(Q_pert))`。
- Q 通过 d3rlpy 内部 `_q_func_forwarder.compute_expected_q(..., "min")` 读取（smoke 用，正式实验要封装稳定 API）。

## 2. 运行

```bash
cd experiments/rl_algorithms/r16_qrank_smoke
../../../envs/rl_offline/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

Split：`train=944 / val=236`，val cases S9/S10/S12/S14。

| algo | pair_acc | top1_acc | q_margin | mean Q expert | mean Q pert | wall |
|---|---:|---:|---:|---:|---:|---:|
| IQL | **0.516** | **0.008** | **0.0000** | 0.7489 | 0.7488 | 11.2 s |
| CQL | **0.902** | **0.555** | **0.7854** | -1.1033 | -1.8887 | 43.3 s |

**结论：**

- **IQL 的 Q 几乎是平的**：pair_acc 0.516 ≈ 随机，top1 0.008，margin 0.0000；虽然上一轮 IQL 的 action MSE 很低，但 Q 对“专家 vs 扰动”没有判别力。
- **CQL 的 Q 有明显判别力**：pair_acc 0.902，top1 0.555，margin 0.785；但 top1 只有 55.5%，远不能当可靠 reranker。
- 这说明 **action MSE 低 ≠ Q 可用于重排**；要单独评估 Q 排序，不能只看 actor loss。
- CQL 的 Q 更保守/有区分度，但慢 4×（43.3 s vs 11.2 s）。

## 4. 坑 / 注意

1. **合成/proxy**：扰动是高斯噪声，不是真实候选轨迹；reward 没有碰撞/红灯，Q 的语义有限。
2. **单 seed、单 σ**：σ=.05 只是一个尺度；没有扫 σ=.02/.1。
3. **IQL Q 平**可能是数据/训练步数/expectile 造成，不代表 IQL 在真实 r16 上无用。
4. **CQL top1 55.5%** 不能宣称“安全 veto 可用”；只说明有信号，需要更多数据和校准。
5. **内部 API**：`_q_func_forwarder` 不是稳定公开接口；正式实验要封装/固定 d3rlpy 版本。
6. 没有闭环，不能推断碰撞率/DS/SR。

## 5. 对 IVFC 的意义

- “IQL/CQL Q 做候选重排”路线值得继续，但必须：
  - 用真实 r16 候选（专家轨迹 + 控制器扰动/不同 token 生成），不是高斯噪声；
  - 单独报告 Q 排序指标（pair_acc/top1/margin），不要只看 action MSE；
  - 多 seed、多 σ、按 case 划分；
  - 校准 Q 尺度，避免把 Q 差当成概率。
- 当前合成证据：CQL Q 比 IQL Q 更有判别力，但 top1 仍低；不能据此选 CQL 作为 r16 方案。
- 仍 CPU-only，不接 CARLA。

## 6. 下一步

- 真实 r16 到位后，用专家轨迹 + 扰动轨迹生成候选，重跑 Q ranking；
- 扫 σ、候选数 K、IQL/CQL 步数；
- 加 Q 校准/分布外检测；
- 仍不占 GPU、不改主训练/官方 SDK。
