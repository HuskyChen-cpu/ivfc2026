# r16 chunk temporal-ensembling smoke

**重要：合成数据、proxy 动作、玩具 MLP；不是 ACT，也不是 CARLA 实验。**  
目的：在上一轮 chunk head / first-action loss 基础上，比较 per-step、open-loop chunk、receding horizon 和 **causal temporal ensembling** 的 action MSE。

## 1. 设计

- 数据/split：16 train / 4 val cases，H=10；
- 模型：
  - per-step：训练全部 944 train transitions，state → 1 action；
  - chunk：800 chunks，state → 10×3 actions；loss 加 first-action 权重 λ=5（上一轮最好）；
- 评估（每个 val episode，目标步 j=0..T-H）：
  - **per-step**：每步 1 次前向，取 action；
  - **open-loop chunk**：每 H 步 1 次前向，开环执行 H 个动作；
  - **receding horizon**：每步 1 次前向，只执行 chunk 第一个动作；
  - **temporal ensembling**：每步 1 次前向，对过去 H 个重叠 chunk 的预测做加权平均，权重 `exp(-decay*(j-i))`；decay=0（uniform）/0.2/0.5。
- 3 seeds（0/1/2）。

## 2. 运行

```bash
cd experiments/rl_algorithms/r16_chunk_ensemble_smoke
for s in 0 1 2; do SEED=$s ../../../envs/rl_smoke/bin/python run.py > run_s${s}.log 2>&1; done
```

日志：`run_s0.log`、`run_s1.log`、`run_s2.log`。

## 3. 结果（2026-12-12，CPU）

| 方法 | mean MSE（3 seeds） | 范围 |
|---|---:|---:|
| **per-step** | **0.000204** | .000193–.000211 |
| open-loop chunk | 0.000367 | .000346–.000407 |
| receding horizon | 0.000239 | .000092–.000485 |
| ensemble uniform（decay=0） | 0.000315 | .000296–.000333 |
| ensemble decay=.2 | 0.000282 | .000256–.000312 |
| **ensemble decay=.5** | **0.000246** | .000203–.000305 |

**结论：**

1. **per-step 仍然最好**（mean .000204）；chunk 变体没有超过它。
2. **receding horizon 方差很大**（.000092–.000485）；seed 0 差、seed 1 很好，不稳定。
3. **temporal ensembling（decay=.5）明显降低方差**（.000203–.000305），mean .000246，接近 receding 的均值，但仍是 per-step 更稳。
4. open-loop chunk 最差（mean .000367）：开环执行 H 步会累积误差，反馈缺失。
5. 玩具 MLP/合成 proxy/3 seeds；不能据此说 ACT 无效；只说明“简单 MLP + chunk + ensembling”仍不足以替代 per-step。

## 4. 坑 / 注意

1. **per-step 基线更强**：同一 state 单步监督更直接；chunk 需要更多容量/结构。
2. **ensembling 的收益主要是稳定**，不是绝对精度；decay 需要调。
3. **open-loop 没有反馈**，误差累积；CARLA 下更危险。
4. **causal 聚合**：只使用过去/当前 chunk，不能用未来 chunk。
5. 动作退化（brake 恒 0、steer 窄）、单 split；真实 r16 要重跑。
6. 玩具 MLP 延迟不代表 AutoMoT+视觉+控制器。

## 5. 对 IVFC 的意义

- 如果要用 action chunking，**receding horizon + temporal ensembling** 比开环执行安全/稳，但每步仍需一次前向，不能拿“10× 吞吐”当默认收益；
- 在玩具数据上，per-step/AutoMoT 仍然更强；不要为了 chunk 而 chunk；
- 真实 r16 可用后，先用专家数据比较 action loss/延迟，再决定是否上 ACT-lite（Transformer+CVAE）；
- 第一版仍不换 AutoMoT；residual RL + SafetyMonitor 仍是主路线。

## 6. 下一步

- 换小 Transformer + CVAE（ACT-lite），同口径比较；
- temporal ensembling 的 decay/窗口扫；
- 真实 r16 到位后替换合成数据；
- 仍不接 CARLA、不占 GPU。
