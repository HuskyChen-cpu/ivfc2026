# Reward design for residual PPO (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
CaRL（CoRL 2025）主张“单一 route completion reward + 终止/乘性惩罚”比复杂 shaped reward 更可扩展。本轮在 mock 上做一个小对照：默认 shaped reward vs 简单 progress+terminal vs 乘性 soft-violation。

## 1. 设计

- strong base + residual PPO α=.15，50k，3 seeds。
- reward 变体：
  - `shaped`：环境默认（progress - speed_err - lateral - steer - action diff - 0.01 + terminal）。
  - `simple`：`progress_delta`，off-road -1、arrival +1；无 dense shaping。
  - `simple_mult`：`progress_delta * (1 - 0.5 * violation)`，其中 `violation = clip((|lateral|-1.0)/1.0, 0, 1)`；off-road -1、arrival +1。
- 训练 clean；评估 20 episodes，记录 reward、progress、arrival、off-road、平均速度、平均 |lateral|、平均 |steer|。
- 对照：默认 shaped PPO（3 seeds）。

## 2. 运行

```bash
cd experiments/rl_algorithms/reward_design_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run_seed0.log`、`run_seed12.log`。

## 3. 结果（3 seeds mean）

| 指标 | shaped | simple | simple_mult |
|---|---:|---:|---:|
| reward（各自定义） | 92.93 | 101.37 | 101.37 |
| progress | 100.3 | 100.4 | 100.4 |
| arrival（/60） | 60 | 60 | 60 |
| off-road（/60） | 0 | 0 | 0 |
| 平均速度 | 5.87 | 6.65 | 6.65 |
| 平均 \|lateral\| | **0.044** | 0.129 | 0.129 |
| 平均 \|steer\| | **0.014** | 0.028 | 0.028 |

- 三个 reward 都完成 60/60、无 off-road。
- `simple`/`simple_mult` 完全一样，因为 `|lateral|` 未超过 1.0 的 soft-violation 阈值，乘性惩罚从未生效。
- 简单 reward 让策略**开得更快**（6.65 vs 5.87 m/s），但**横向偏移和转向幅度约 2–3×**（0.129 vs 0.044、0.028 vs 0.014）。
- 总耗时 86.6 s（3 seeds ×3 modes）。

## 4. 结论

1. **简单 progress reward 能完成任务，但不等于好控制**：arrival/off-road 与 shaped 持平，但速度更高、横向偏移/转向更大；在 IVFC 里 comfort/居中/动作平滑也要计分。
2. **乘性 soft-violation 阈值 1.0 太宽**：mock 策略 lateral 平均只有 0.13，根本触发不到；要测 CaRL 式乘性惩罚，阈值应降到 0.3–0.5，或对速度/转向也加软约束。
3. CaRL 的“简单 reward + 大规模 batch”在 CARLA 上成立，不等于在 IVFC residual 小模型上直接成立；IVFC 仍需 shaped/terminal 组合来保控制质量。
4. 若借鉴 CaRL：保留 progress 主目标 + 终止/乘性惩罚，但**soft constraint 要覆盖 lateral/steer/comfort**，不能只保 lane 边界。
5. 本轮是奖励设计对照，不改变此前“PPO α=.15 + shield”的推荐。

## 5. 坑

1. `reward` 列不可跨变体比较（定义不同）；应看 progress/arrival/off-road/控制指标。
2. `simple_mult` 与 `simple` 同策略，因为阈值未触发；不能据此评价乘性惩罚。
3. 只测 3 seeds/20 episodes；速度/横向差异稳定，但更细的 comfort 指标（jerk、steer rate）未统计。
4. mock 的 lane half=2.0，策略平均 lateral 0.13 很安全；CARLA 的边界/舒适约束更严。
5. 没有扫 batch size；CaRL 的核心是 large batch scaling，本轮只测 batch=256。

## 6. 下一步

- 把 soft-violation 阈值降到 0.3/0.5，重测 `simple_mult`；加速度/steer 软约束。
- 在 mock 上扫 batch 256/1024，验证“简单 reward + 大 batch”是否仍成立。
- 真实 CARLA 上不要直接换 reward；先保留 progress+termination，再加 comfort/安全项。
- 仍 CPU-only，不接 CARLA。
