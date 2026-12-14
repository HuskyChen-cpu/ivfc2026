# Selective observation normalization for residual PPO (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 86 的全维 `VecNormalize` 提升 clean 但伤 noise/head bias。本轮做**分维度归一化**：只归一化部分维度，保留 lateral/heading 原始尺度，看能否拿到 clean 收益而不放大常值偏置。

## 1. 设计

- strong base + residual PPO α=.15，50k，3 seeds；PPO 超参与前几轮一致。
- 自定义 `SelectiveNorm`（Welford running mean/var），只对选定维度做 running 归一化并 clip ±10；其余维度原样输入。
- 训练时更新统计量；评估时冻结训练得到的统计量（不更新）。
- 变体：
  - `all`：10 维全归一化（自定义实现，用来对齐 Round 86 的 VecNormalize）；
  - `speed_only`：[0] speed；
  - `speed_lathead`：[0,1,2] speed + lateral + heading；
  - `nongeom`：[0,6,7,8,9] speed + prev_steer/throttle/brake + progress（保留几何量原始尺度）。
- 评估 clean / noise 2.0 / delay 3 / lat +0.5 / head +0.1，20 episodes/条件（seeds 123–142）。
- 对照：Round 65 clean PPO（clean 92.9、noise 85.4、delay 88.7、lat+0.5 77.65、head+0.1 87.8）；Round 86 全维 VecNormalize（94.03 / 78.63 / 87.77 / 78.57 / 80.07）。

## 2. 运行

```bash
cd experiments/rl_algorithms/selective_vecnormalize_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。诊断日志：`diag_fixed_allvariants_seed0.log`（固定实现后 8 个变体 seed0）；`diag_buggy_v*_seed0.log`（早期实现 bug，见第 5 节）。

## 3. 结果（3 seeds mean reward）

| 条件 | all（全维） | speed_only | speed_lathead | nongeom | clean PPO |
|---|---:|---:|---:|---:|---:|
| clean | **94.03** | 92.77 | 93.30 | 92.70 | 92.9 |
| noise 2.0 | 79.80 | **84.80** | 84.63 | 81.17 | **85.4** |
| delay 3 | 89.77 | 89.00 | **91.67** | 64.43 | 88.7 |
| lat +0.5 | 78.63 | 77.07 | 77.17 | 76.80 | 77.65 |
| head +0.1 | 78.17 | **87.23** | 82.17 | 87.30 | **87.8** |

- `all`：复现 Round 86 的方向——clean 94.03，但 noise 79.8、head 78.17。
- `speed_only`：clean 92.77（≈baseline），noise 84.8、head 87.23（≈baseline）；**没有 clean 收益，但也没有鲁棒性损失**。
- `speed_lathead`：clean 93.3、delay 91.67（+3.0），noise 84.63 基本持平，head+0.1 仍掉到 82.17（-5.6）；**几何量归一化仍放大 heading bias**。
- `nongeom`：clean 92.7、head 87.3，但 **delay 3 崩到 64.43，25/60 off-road**（seed1 20/20 出界，seed0 5 次）；归一化 prev_action + progress、保留几何原始尺度，对延迟非常不稳。
- 其它条件 arrival/off-road：`all`、`speed_only`、`speed_lathead` 均 60/60 arrival、0 off-road；`nongeom` delay 3 例外。

## 4. 结论

1. **clean 收益和几何量归一化绑定**：只有 `all`/`speed_lathead` 能到 93–94；`speed_only`、`nongeom`（保留 lateral/heading 原始尺度）都只有 ~92.7–92.8，和 baseline 持平。
2. **但几何量归一化正是 head bias 退化的来源**：`speed_lathead` 的 head+0.1 仍只有 82.17；`speed_only`/`nongeom` 保留原始几何尺度，head bias 87.2–87.3，接近 baseline。
3. **没有找到“既提升 clean 又不伤 bias”的组合**：这轮的分维度归一化是**部分负结果**。
4. **新增负结果：delay 下归一化 prev_action/progress 会崩**（`nongeom` 64.43，25/60 off-road）。即使 clean 正常，延迟条件也可能出现大量出界，不能只看 clean。
5. 建议：若要继续，试**固定尺度缩放**（如 lateral/0.5、heading/0.1）而不是 running stats，或用 bias 估计层做条件归一化；不要默认全维/几何 running norm。

## 5. 实现坑（已修复）

第一版 `SelectiveNorm` 的方差更新写成了：

```python
self.var += delta * (x - self.mean) / self.count
```

这不是 Welford 的 `M2`，方差会随步数近似对数增长，导致输入被越压越小；buggy 版本上 `speed_progress`/`nongeom` clean 只有 72.9–76.4，容易误判“分维度归一化本身有害”。正确写法：

```python
self.m2 += delta * (x - self.mean)
self.var = self.m2 / self.count
```

修复后同一变体 clean 回到 93.5/93.6。buggy 日志保留为 `diag_buggy_v*_seed0.log`，不作为结果引用。

## 6. 下一步

- 固定尺度缩放（不做 running stats）对照，特别是 lateral/heading；
- bias 估计/校准层 + 条件归一化；
- 先扫 delay 0–3 再决定是否保留 prev_action 归一化；
- 真实 r16/CARLA 前不直接换主栈；仍 CPU-only，不接 CARLA。
