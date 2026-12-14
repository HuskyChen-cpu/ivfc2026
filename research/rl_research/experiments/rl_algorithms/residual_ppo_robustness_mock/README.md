# Residual PPO robustness: observation noise + action delay

**合成 mock、CPU、3 seeds；不是 CARLA benchmark。**

## 1. 设计

- strong base + residual PPO α=.15，50k 步，3 seeds。
- 两种训练：
  - `clean`：无噪声、无延迟；
  - `aug_noise_delay`：训练时 noise_scale=1.0 + 1 步动作延迟。
- 评估 20 个固定 episodes（seeds 123–142），确定性策略：
  - clean；
  - noise_scale 0.5 / 1.0 / 2.0；
  - action delay 1 / 2 / 3。
- 噪声只加 speed/lateral/heading/prev action；target/progress 不加。
- 动作延迟在 residual 组合后延迟执行；warmup 用当前动作。
- 参考：同 wrapper 下 strong base（零 residual）。

## 2. 运行

```bash
cd experiments/rl_algorithms/residual_ppo_robustness_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（3 seeds mean）

| 条件 | clean 训练 | aug 训练 | strong base |
|---|---:|---:|---:|
| clean | **92.9** | 91.9 | 80.5 |
| noise 0.5 | 91.5 | 90.6 | 79.4 |
| noise 1.0 | 89.6 | 89.0 | 78.0 |
| noise 2.0 | **85.4** | 84.9 | 74.8 |
| delay 1 | 92.4 | 91.8 | 80.1 |
| delay 2 | 91.2 | 90.9 | 79.2 |
| delay 3 | **88.7** | 88.5 | 77.1 |

- 所有条件 arrivals 20/20、off-road 0；退化只在 reward/comfort。
- clean 训练 noise 2.0 -7.5（-8.1%）；delay 3 -4.2（-4.5%）；平滑退化，无崩溃。
- `aug_noise_delay` 无收益：所有条件比 clean 低约 0.2–1.0。
- residual 在所有条件下仍比 base 高约 10；但 mock 太简单，不能外推。

## 4. 结论

1. 在 mock 上 clean residual PPO 对中等噪声/延迟已比较稳；不需要先加噪声/延迟增强。
2. 训练时增强反而略降 clean 性能，50k 步内没有看到鲁棒性收益；真实场景需重测。
3. 任务完成率没有变化，不能把“reward 下降但都到终点”当成安全结论。
4. 真实 CARLA 要先测量噪声/延迟分布，再做 DR/延迟感知训练；RARL 放第二阶段。

## 5. 坑

1. 噪声 sigma 是手工设的，不是 r16 实测；只作敏感性分析。
2. 动作延迟是执行端延迟，不是感知延迟；真实链路可能更复杂。
3. 单环境/3 seeds/20 episodes；没有 collision/红灯/行人。
4. 评估固定 seeds，训练环境未严格配对；3 seeds 只作独立重复。
