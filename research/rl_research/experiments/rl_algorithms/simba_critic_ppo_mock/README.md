# SimBa-style critic for residual PPO (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
只替换 SB3 PPO 的 critic trunk（LayerNorm + residual + post-LayerNorm），actor 保持默认；验证 SimBa 是否对 10 维 mock 有帮助。

## 1. 设计

- strong base + residual PPO α=.15，50k，3 seeds。
- 自定义 `SimbaCriticPolicy`：
  - actor 仍用 SB3 `net_arch.pi=[64,64]`；
  - critic trunk：LayerNorm(10) → Linear(128) → 2× residual block（LayerNorm + 4× hidden MLP）→ LayerNorm → Linear(64)；
  - value head 仍 `Linear(64,1)`。
- 评估 clean / noise 2.0 / delay 3，20 episodes（seeds 123–142）。
- 对照：Round 65 clean PPO（3 seeds：clean 92.9、noise 2.0 85.4、delay 3 88.7）。

## 2. 运行

```bash
cd experiments/rl_algorithms/simba_critic_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run_seed0.log`、`run_seed12.log`。

## 3. 结果（3 seeds mean reward）

| 条件 | SimBa critic | clean PPO（Round 65） |
|---|---:|---:|
| clean | 90.6 | **92.9** |
| noise 2.0 | 84.43 | **85.4** |
| delay 3 | 86.97 | **88.7** |

- 所有条件 arrival 60/60、off-road 0。
- SimBa-style critic 在 clean/noise/delay 上**全面略差**（-1.0~-2.3）；seed2 掉到 87.2，方差大。
- 结论：**这个简化 SimBa critic 不是免费提升**；可能因为缺少 RSNorm/正交初始化/超参调优，或 10 维任务太小、额外参数过拟合。
- 不能据此否定 SimBa 论文；只说明“只换 critic trunk”在 mock 上无效。
- 总耗时 66.3 s（3 seeds，含评估）。

## 4. 坑

1. 只替换 `mlp_extractor.value_net`，actor/特征提取器仍是 SB3 默认；不是完整 SimBa。
2. 没有 RSNorm（running obs normalization）、没有专门正交初始化/学习率调参。
3. 3 seeds、20 episodes；seed2 明显低，方差大。
4. 所有条件都到终点、无出界；reward 差异只是控制质量。

## 5. 下一步

- 加 RSNorm/正交初始化/学习率扫描后再比较；
- 或先用 `VecNormalize` 做观测归一化，再试 residual critic；
- 真实 r16/CARLA 前不直接换主栈；
- 仍 CPU-only，不接 CARLA。
