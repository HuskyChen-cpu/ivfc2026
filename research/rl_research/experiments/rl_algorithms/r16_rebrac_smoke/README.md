# d3rlpy ReBRAC on r16-like synthetic val split

**合成 53 维 r16-like 数据、CPU；不是 r16 benchmark，也不是闭环效果。**  
目的：验证 d3rlpy 2.8.1 ReBRAC 链路，并看 `actor_beta` 对“小数据”的影响。

## 1. 设计

- 数据/划分复用 `r16_offline_val_smoke`：
  - 20 cases × 60 frames 合成；
  - 16 train / 4 val cases；
  - 944 train / 236 val transitions；
  - 53 维 state，3 维 action。
- ReBRAC 配置（贴近论文）：
  - 3×256 MLP + LayerNorm，batch 256，γ=.999，lr 1e-3；
  - `critic_beta=.01`，`update_actor_interval=2`，n_critics=2；
  - `actor_beta` 扫 .001 / .1 / 1.0。
- 2 seeds；2k/5k 步；指标为 action MSE/MAE（proxy）。

## 2. 运行

```bash
cd experiments/rl_algorithms/r16_rebrac_smoke
SEEDS=0,1 STEPS=2000,5000 ACTOR_BETA=1.0 ../../../envs/rl_offline/bin/python run.py
```

日志：`run_beta0.001.log`、`run_beta0.1.log`、`run_beta1.0.log`。  
脚本默认 `ACTOR_BETA=1.0`；β=.001 是负结果对照，需显式设置。

## 3. 结果（val action MSE）

| actor_beta | seed | 2k | 5k |
|---:|---:|---:|---:|
| .001（默认） | 0 | .36929 | .92259 |
| .001（默认） | 1 | .73860 | .73860 |
| .1 | 0 | **.00026** | .01285 |
| .1 | 1 | .02491 | .01133 |
| 1.0 | 0 | .00029 | .00144 |
| 1.0 | 1 | .00077 | **.00026** |

同数据对照：IQL 2k .00022 / 5k .38248；TD3+BC .01413/.33120；CQL .00208/.00054；Cal-QL .01030/.00104。

- 默认 `actor_beta=.001` 在 944 条小数据上塌缩（val .37–.92），不要直接用。
- `actor_beta=.1` 的 seed0 2k 最好（.00026），但 5k 漂到 .01285；seed1 2k 已 .02491。
- `actor_beta=1.0` 最稳：2k .00029/.00077，5k .00144/.00026；与 CQL/Cal-QL 同量级，优于 TD3+BC 5k。
- 2k/5k best 因 seed/β 而异；必须每 1k 验证/早停，不能固定 5k。
- 预测/history 全部 finite；无闭环/安全结论。

## 4. 坑

1. d3rlpy ReBRAC 默认 encoder 是 2 层且无 LayerNorm；本轮用 3×256 + LayerNorm，但仍需 β 扫描。
2. 默认 `actor_beta=.001` 在小数据上失败；不是“ReBRAC 不行”，是默认不适合 944 条数据。
3. `actor_beta=.1` 的单点 .00026 不能当稳定结果（5k 漂移，seed1 差）。
4. action MSE 低≠闭环好；必须用真实候选/闭环评估。
5. 2 seeds/2k/5k；合成数据，不能外推 r16/CARLA。

## 5. 下一步

- 用真实 r16 数据扫 `actor_beta`/batch/lr，按 case 验证 + 早停；
- 对比 IQL/CQL/Cal-QL/ReBRAC 的 Q 排序/候选重排；
- TD7 只作参考（d3rlpy 无实现）；
- 仍 CPU-only，不接 CARLA。
