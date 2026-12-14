# ReBRAC validation curve every 500 steps (r16-like synthetic)

**CPU、合成 53 维 r16-like 数据；不是 r16 benchmark。**  
Round 72 只看了 2k/5k 端点；本轮每 500 步评估 val action MSE，找 best checkpoint。

## 1. 设计

- 数据/划分复用 `r16_offline_val_smoke`：944 train / 236 val，16/4 cases，53 维 state、3 维 action。
- ReBRAC：3×256 + LayerNorm，batch 256，γ=.999，lr 1e-3，`critic_beta=.01`，`update_actor_interval=2`。
- `actor_beta` = .1 / 1.0；2 seeds；5k 步；每 500 步评估 val MSE/MAE。
- 指标为 action MSE proxy，不是闭环/安全。

## 2. 运行

```bash
cd experiments/rl_algorithms/r16_rebrac_curve
SEEDS=0,1 BETAS=0.1,1.0 N_STEPS=5000 EPOCH=500 ../../../envs/rl_offline/bin/python run.py
```

日志：`run.log`。

## 3. 结果（val MSE，2 seeds）

### actor_beta=1.0（mean）

| step | 500 | 1000 | 1500 | 2000 | 2500 | 3000 | 3500 | 4000 | 4500 | 5000 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| mean | .000725 | .000443 | .000642 | .000531 | **.000249** | .000497 | .000754 | **.000305** | .000522 | .000851 |

- seed0 best .000191 @ 4000；seed1 best .000169 @ 3500。
- 5k 不是最佳；但 β=1.0 全程都在 .0002–.00085，比较稳。

### actor_beta=0.1（mean）

| step | 500 | 1000 | 1500 | 2000 | 2500 | 3000 | 3500 | 4000 | 4500 | 5000 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| mean | .002459 | .005308 | .013873 | .012585 | .004949 | .003208 | **.002031** | .003069 | .007472 | .012091 |

- seed0 best .000239 @ 2500；seed1 best .002759 @ 500。
- 5k 明显漂移（.0121），不能固定 5k。

**结论：**

1. ReBRAC 需要**每 500–1000 步验证/早停**；固定 5k 不是最佳。
2. `actor_beta=1.0` 比 .1 稳：best mean 在 2.5k/4k，5k 仍可用但不最佳。
3. `actor_beta=.1` 虽有单点 .000239，但 seed 间波动大、5k 漂移；不能只看 best。
4. 当前只是 action MSE proxy；真实 r16 还要看候选重排/闭环。

## 4. 坑

1. 2 seeds；best step 因 seed 而异（β=1.0：3.5k vs 4k）。
2. 每 500 步评估增加时间，但比固定 5k 盲目选 checkpoint 更可靠。
3. 合成数据/53 维 proxy，不是 r16 真实效果。
4. 没有闭环/安全指标。

## 5. 下一步

- 真实 r16 上每 1k 评估 case-level val，保存 best checkpoint；
- 对比 ReBRAC β=1.0 / CQL / Cal-QL 的 Q 排序与候选重排；
- 仍 CPU-only，不接 CARLA。
