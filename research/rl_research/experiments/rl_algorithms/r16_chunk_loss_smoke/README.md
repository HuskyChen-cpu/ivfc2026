# r16 chunk-head first-action loss smoke

**重要：合成数据、proxy 动作、玩具 MLP；不是 ACT，也不是 CARLA 实验。**  
目的：上一轮 chunk head 的 first-action MSE 比 per-step 差；本轮给 chunk loss 加 **first-action 权重**，看能否追平 per-step 精度，同时保留 chunk 结构。

## 1. 设计

- 数据/split 同 `r16_chunk_head_smoke`：16 train / 4 val cases，H=10，800 train / 200 val chunks；
- per-step 基线：state → 1 action；
- chunk 模型：state → 10×3 actions；
- chunk 训练 loss：

```text
MSE(all 10 actions) + λ * MSE(first action)
```

- λ = 0 / 5 / 20 / 100；300 epochs，batch 128，Adam 1e-3；
- 指标：val first-action MSE、全 chunk MSE。

## 2. 运行

```bash
cd experiments/rl_algorithms/r16_chunk_loss_smoke
../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-12，CPU）

| 模型 | first-action MSE | 全 chunk MSE |
|---|---:|---:|
| per-step 基线 | **0.000463** | — |
| chunk λ=0 | 0.000944 | 0.000394 |
| chunk λ=5 | **0.000763** | 0.000372 |
| chunk λ=20 | 0.000823 | 0.000362 |
| chunk λ=100 | 0.000865 | 0.000378 |

**结论：**

1. first-action 加权有一点帮助（λ=5：.000944→.000763），但**仍追不平 per-step .000463**。
2. λ 再大（20/100）没有继续改善 first-action MSE，反而略差；全 chunk MSE 在 .00036–.00039 之间，变化很小。
3. chunk 结构的吞吐优势仍只在“一次执行整段/跳过前向”时成立；如果每步都重新前向（receding horizon/temporal ensembling），10× 吞吐优势会消失。
4. 玩具 MLP/合成 proxy；不能据此说 ACT 无效，只说明“简单 chunk + first-action loss”不足以替代 per-step。

## 4. 坑 / 注意

1. **per-step 基线更强**：同样的 state，单步模型专注一个动作；chunk 模型要把容量分给 10 步。
2. **first-action 加权不是万能**：λ 过大也没有提升；可能需要 temporal ensembling/Transformer/CVAE。
3. **吞吐前提**：chunk 的 10× 延迟优势是“一次前向出 10 步”；若每步都 replan，就没有这个优势。
4. **动作退化**：brake 恒 0、steer 窄；真实 r16 需要控制器反推。
5. **单 seed/单 split**；不能据此选型。

## 5. 对 IVFC 的意义

- 简单 MLP chunk head + first-action loss **不足以**在精度上替代 per-step/AutoMoT；
- 如果要走 ACT 路线，需要真正的 Transformer/CVAE + temporal ensembling，而不是玩具 MLP；
- 若目标是省推理，可以“chunk 开环执行 + 定期 replan”，但要接受反馈延迟/安全性风险；
- 第一版仍不换 AutoMoT；residual RL + SafetyMonitor 仍是主路线。

## 6. 下一步

- 实现 temporal ensembling（重叠 chunk 聚合）再比较；
- 换小 Transformer（ACT-lite）+ CVAE latent；
- 真实 r16 到位后替换合成数据；
- 仍不接 CARLA、不占 GPU。
