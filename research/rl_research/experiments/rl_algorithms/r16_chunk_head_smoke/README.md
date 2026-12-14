# r16 合成 action-chunk head smoke：per-step vs chunk

**重要：合成数据、proxy 动作、玩具 MLP；不是 ACT，也不是 CARLA 实验。**  
目的：验证上一轮 ACT/Diffusion survey 里的最小问题——**一次预测 10 步动作**相比“每步一次前向”，在 CPU 上是否更省推理、first-action 精度是否受损。

## 1. 设计

- 合成 20 cases × 60 frames → 16 train / 4 val cases（同 r16 离线实验）；
- state 53 维（traj 12 + route 40 + token 1），action 3 维（proxy）；
- 从每个 episode 切 **H=10** 的动作 chunk：
  - train chunks = 800，val chunks = 200；
- 两个 MLP（53→128→128→输出）：
  - per-step：输出 1 个 action；
  - chunk：输出 10×3 actions（一次前向）；
- 输出激活：throttle/brake sigmoid，steer tanh；
- 训练：300 epochs，batch 128，Adam 1e-3，weight decay 1e-4；
- 指标：val first-action MSE、chunk 全量 MSE、CPU latency（batch=1，100 次平均）。

## 2. 运行

```bash
cd experiments/rl_algorithms/r16_chunk_head_smoke
../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

```text
CHUNK_SPLIT train=800 val=200 horizon=10 state_dim=53 val_cases=['S10','S12','S14','S9']
CHUNK_RESULT per_step_first_mse=0.000463 chunk_first_mse=0.000800
             chunk_all_mse=0.000389
             latency_step_ms=0.028 latency_chunk_ms=0.030
             latency_chunk_per_action_ms=0.003
             wall_s=3.1
```

| 指标 | per-step | chunk (H=10) |
|---|---:|---:|
| first-action MSE | **0.000463** | 0.000800（更差） |
| 全 chunk MSE | — | 0.000389 |
| 单次前向 latency | 0.028 ms | 0.030 ms |
| 每动作 latency | 0.028 ms | **0.003 ms（约 10× 更低）** |

**结论：**

1. 玩具 MLP 上，chunk head 的 **first-action MSE 反而更差**（.0008 vs .000463）；把容量分给 10 步会牺牲第一步精度。
2. chunk 全量 MSE .000389 不能和 first-action MSE 直接比；它说明 10 步平均拟合尚可。
3. chunk head 一次前向输出 10 步，**每动作推理成本约 10× 更低**；但 0.03 ms 是玩具 MLP，真实 CARLA 的 base/视觉推理会主导延迟，不能外推。
4. 这不是 ACT：没有 Transformer、CVAE latent、temporal ensembling；只是验证“action chunk”接口和成本。

## 4. 坑 / 注意

1. **first-action 精度下降**：chunk head 不是免费午餐；需要 temporal ensembling 或混合 loss 才能兼顾。
2. **动作退化**：proxy action 的 brake 恒 0、steer 很窄；真实 r16 需要控制器反推。
3. **玩具 MLP**：0.03 ms 不能代表完整 AutoMoT+视觉+控制器链路。
4. **没有闭环**：action MSE 不是碰撞/进度/舒适度。
5. **单 seed/单 split**：结果只说明趋势，不能选型。

## 5. 对 IVFC 的意义

- action chunking 的**推理吞吐优势**成立；如果 AutoMoT/视觉 base 是瓶颈，chunk head 的相对收益会被稀释。
- first-action 精度损失意味着不能直接用“10 步 MLP”替换 AutoMoT 的单步/轨迹头；需要：
  - temporal ensembling（ACT）；
  - 或 chunk + first-action loss 加权；
  - 或 receding horizon 只执行前 1–2 步。
- 真实 r16 可用后，先用专家轨迹做离线 action loss/延迟对比，再决定是否上 Transformer/CVAE。
- 仍 CPU-only，不接 CARLA。

## 6. 下一步

- 加 temporal ensembling / first-action loss 权重，看能否追平 per-step；
- 换小 Transformer（ACT-lite）做同口径对比；
- 真实 r16 到位后替换合成数据；
- 仍不占 GPU、不改主训练/官方 SDK。
