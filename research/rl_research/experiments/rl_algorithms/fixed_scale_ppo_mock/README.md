# Fixed-scale observation scaling for residual PPO (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 87 的分维度 running norm 没有免费收益；本轮按建议改用**固定尺度缩放**（无 running stats），看能否同时保留 clean 收益和 bias 鲁棒性。

## 1. 设计

- strong base + residual PPO α=.15，50k，3 seeds；PPO 超参与前几轮一致。
- 自定义 `FixedScale`：对选定维度除以固定常数，其余原样；没有统计量、没有 clip。
- 变体：
  - `fixed_all`：speed/6、lat/0.5、head/0.1、target_speed/6、target_x/10、prev_steer/0.2、progress/50；
  - `fixed_speed_only`：speed/6；
  - `fixed_geom`：speed/6、lat/0.5、head/0.1；
  - `fixed_nongeom`：speed/6、prev_steer/0.2、progress/50（保留几何原始尺度）。
- 评估 clean / noise 2.0 / delay 3 / lat +0.5 / head +0.1，20 episodes/条件（seeds 123–142）。
- 对照：Round 65 clean PPO（clean 92.9、noise 85.4、delay 88.7、lat+0.5 77.65、head+0.1 87.8）；Round 87 running norm（all 94.03/79.80/89.77/78.63/78.17；speed_lathead 93.30/84.63/91.67/77.17/82.17）。

## 2. 运行

```bash
cd experiments/rl_algorithms/fixed_scale_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run_seed0.log`、`run_seed12.log`。

## 3. 结果（3 seeds mean reward）

| 条件 | fixed_all | fixed_speed_only | fixed_geom | fixed_nongeom | clean PPO |
|---|---:|---:|---:|---:|---:|
| clean | 89.47 | 92.73 | 91.73 | 89.20 | **92.9** |
| noise 2.0 | 81.07 | **85.20** | 84.93 | 82.77 | **85.4** |
| delay 3 | 68.53 | 87.67 | 88.33 | **88.47** | **88.7** |
| lat +0.5 | 75.20 | **77.27** | 77.07 | 73.73 | **77.65** |
| head +0.1 | 80.70 | **87.37** | 87.00 | 84.07 | **87.8** |

- `fixed_all`：clean 89.47、delay 68.53（seed0 3/20 off-road）、head 80.70；全维固定缩放明显伤任务。
- `fixed_speed_only`：92.73/85.20/87.67/77.27/87.37，与 baseline 基本重合，**没有收益也没有损失**。
- `fixed_geom`：seed0 曾到 93.1，但 3 seeds 为 93.1/91.7/90.4（mean 91.73），head 87.0；**没有稳定 clean 收益**，只是避免了 running norm 的 head 崩到 82.17。
- `fixed_nongeom`：clean 89.20、lat 73.73、head 84.07；归一化 prev_steer/progress 仍伤 clean 和 bias，但没有 Round 87 running-norm 的 delay 崩溃。
- 所有条件 arrival 60/60、off-road 0，除 `fixed_all` delay 3 的 3 次出界。

## 4. 结论

1. **固定尺度缩放也不是免费提升**：唯一稳定的是 `fixed_speed_only`（≈baseline），但它没有 clean 收益。
2. **`fixed_geom` 的单 seed 假象**：seed0 93.1 看起来优于 baseline，3 seeds 掉到 91.73；不能只看单 seed。
3. **running norm 的 head bias 退化不是单纯“尺度放大”**：固定缩放 lat/head 后 head+0.1 为 87.0，远好于 running norm 的 82.17；说明退化更多来自**统计量自适应/中心化**，而不是乘一个常数。但固定缩放也没带来 clean 收益。
4. **对 prev_action/progress 做缩放仍然有害**：`fixed_all`/`fixed_nongeom` clean 掉到 89 左右；`fixed_nongeom` 的 lat/head 也明显变差。
5. 目前没有找到“clean 提升 + bias 不退化”的观测预处理；下一步应转向**显式 bias 估计/校准**或**训练期 bias 课程 + 校准**，而不是继续扫归一化常数。
6. 总耗时 201.9 s（3 seeds，4 variants）。

## 5. 坑

1. seed0-only 会误导：`fixed_geom` seed0 93.1、3-seed mean 91.73；必须看 3 seeds。
2. 固定常数是手工选的（按典型量级），没有扫；不排除某个尺度组合更好，但不应优先投入。
3. `fixed_all` 同时缩放常量/动作维，难以归因；本轮只作为“全维缩放”对照。
4. 所有条件基本都到终点；reward 差异是控制质量，不是任务成功率。

## 6. 下一步

- 显式 bias 估计/校准层（用控制器误差/低通估计）；
- 训练期对称 bias 课程 + 校准，而不是继续调归一化；
- 组合式 SimBa 可继续，但优先级低于 bias 校准；
- 真实 r16/CARLA 前不直接换主栈；仍 CPU-only，不接 CARLA。
