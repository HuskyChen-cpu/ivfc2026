# Combined SimBa critic + orthogonal init + VecNormalize (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 85（只换 SimBa critic）和 Round 86（只加 VecNormalize）都是负结果/部分结果。本轮按 survey 建议把组件组合：**SimBa critic trunk + 正交初始化 + VecNormalize(RSNorm 代理)**，看是否能叠加收益。

## 1. 设计

- strong base + residual PPO α=.15，50k，3 seeds。
- 自定义 `SimbaCriticPolicy`：
  - actor 仍 SB3 `net_arch.pi=[64,64]`；
  - critic trunk：LayerNorm(10) → Linear(128) → 2× residual block（LayerNorm + 4× MLP）→ LayerNorm → Linear(64)；
  - SimBa trunk 的 Linear 层用正交初始化（hidden gain √2、输出 gain 1）。
- 训练 env 外包 `VecNormalize(norm_obs=True, clip_obs=10)`；评估用固定 `obs_rms`。
- 评估 clean / noise 2.0 / delay 3 / lat +0.5 / head +0.1，20 episodes/条件。
- 对照：clean PPO（92.9/85.4/88.7/77.65/87.8）、SimBa-only（90.6/84.43/86.97）、VecNorm-only（94.03/78.63/87.77/78.57/80.07）。

## 2. 运行

```bash
cd experiments/rl_algorithms/simba_norm_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run_seed0.log`、`run_seed12.log`。诊断：`ORTHO=0 SEEDS=0 ...` → `diag_ortho0_seed0.log`。

## 3. 结果（3 seeds mean reward）

| 条件 | SimBa+ortho+VecNorm | clean PPO | SimBa-only | VecNorm-only |
|---|---:|---:|---:|---:|
| clean | 78.27 | **92.9** | 90.6 | **94.03** |
| noise 2.0 | 76.97 | **85.4** | 84.43 | 78.63 |
| delay 3 | 77.70 | **88.7** | 86.97 | 87.77 |
| lat +0.5 | 69.33 | **77.65** | – | 78.57 |
| head +0.1 | 61.83 | **87.8** | – | 80.07 |

- 所有条件 arrival 60/60、off-road 0；3 seeds 总耗时 55.2 s。
- 组合版全面崩：clean 78.27（74.4/83.3/77.1），lat 69.33、head 61.83，方差大。
- **正交初始化不是主因**：ORTHO=0 的 seed0 仍是 clean 74.1、lat 65.5、head 62.5。
- 单独 VecNorm-only clean 94.03，但组合后掉到 78.27；说明 **VecNormalize 与 SimBa trunk 的 input LayerNorm/残差结构存在负交互**，不是简单叠加。
- 该结果不能否定 SimBa 论文：我们用的是简化 trunk（无 residual scaling/zero-init、VecNormalize 代理 RSNorm），且没有调 critic 学习率/层宽。

## 4. 结论

1. **组件组合不是加法**：SimBa-only 90.6、VecNorm-only 94.03，组合 78.27，反而远低于两者。
2. **正交初始化不是原因**；问题更可能在 VecNormalize 后接 input LayerNorm + 残差 trunk 的尺度/优化交互。
3. 因此不能按“先换 critic、再加 norm”的方式直接拼；需要先做单组件消融和 value loss/梯度诊断。
4. 所有条件都到终点、无出界；reward 差异是控制质量，不是碰撞率。

## 5. 消融（Round 95）

针对组合版的负交互，试两个最小修复（seed0 诊断，不作 3-seed 结论）：

| 变体 | clean | noise 2.0 | delay 3 | lat +0.5 | head +0.1 |
|---|---:|---:|---:|---:|---:|
| current（input LayerNorm） | 74.4 | 76.7 | 73.8 | 60.2 | 68.7 |
| project_norm（去掉 input LN，投影后 LN） | 80.0 | 76.8 | 76.9 | 65.6 | 72.9 |
| project_norm + zero-init 最后 residual 层 | 75.1 | 71.6 | 74.4 | 60.7 | 62.4 |

```bash
TRUNK=project_norm SEEDS=0 ../../../envs/rl_smoke/bin/python run.py
TRUNK=project_norm ZERO_INIT=1 SEEDS=0 ../../../envs/rl_smoke/bin/python run.py
```

- `project_norm` 只把 clean 从 74.4 提到 80.0，仍远低于 baseline 92.9；head 72.9 也远低于 87.8。
- 加 zero-init 更差（clean 75.1、head 62.4）。
- 说明 **不是 input LayerNorm 或 residual 初始化单独造成的**；组合版的负交互更可能来自 VecNormalize 与 wide residual critic 的优化/尺度问题，或 PPO 在该 critic 上的 value learning 不稳定。
- 诊断日志：`diag_projectnorm_seed0.log`、`diag_projectnorm_zeroinit_seed0.log`。

## 6. 坑

1. 不是完整 SimBa：缺 residual scaling、zero-init 最后一个 residual block、原论文的 RSNorm 实现和超参。
2. VecNormalize 是 RSNorm 的代理，不是论文实现；clip_obs=10 也可能截断早期 progress。
3. 3 seeds 方差大（clean 74.4–83.3），但都远低于 baseline，结论稳健为负。
4. 没有记录 value loss/gradient norm，无法定位是 critic 过拟合、梯度爆炸还是 LayerNorm 破坏特征；只能作为负结果。
5. 所有条件都到终点；不能把 reward 当碰撞率。

## 7. 下一步

- 去掉 input LayerNorm，只在 Linear 投影后做 LayerNorm；
- residual scaling / zero-init 最后一个 block；
- 记录 value loss、grad norm、explained variance，做单组件消融；
- 若仍无收益，停止 SimBa 组合，回到已验证的 PPO α=.15 + shield；
- 仍 CPU-only，不接 CARLA。
