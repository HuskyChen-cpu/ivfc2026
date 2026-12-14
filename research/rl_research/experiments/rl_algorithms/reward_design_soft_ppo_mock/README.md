# CaRL-style soft constraints for residual PPO (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 110 的简单 progress reward 能完成任务但控制变差；本轮把 lateral/速度/steer soft-violation 阈值收紧，验证“乘性软约束”能否保住控制质量。

## 1. 设计

- strong base + residual PPO α=.15，50k，3 seeds。
- reward 变体：
  - `shaped`：环境默认。
  - `simple`：`progress_delta` + off-road -1 + arrival +1。
  - `mult_lat`：`progress_delta * (1 - 0.5 * lat_v)`，`lat_v=clip((|lat|-0.5)/1.5,0,1)`。
  - `mult_all`：再乘 `(1 - 0.2 * speed_v - 0.2 * steer_v)`，`speed_v=clip((speed-6.5)/3,0,1)`、`steer_v=clip((|steer|-0.05)/0.2,0,1)`。
- 训练 clean；评估 20 episodes，记录 progress/arrival/off-road/速度/`|lateral|`/`|steer|`。
- 对照：Round 110 shaped/simple。

## 2. 运行

```bash
cd experiments/rl_algorithms/reward_design_soft_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（3 seeds mean）

| 指标 | shaped | simple | mult_lat | mult_all |
|---|---:|---:|---:|---:|
| reward（各自定义） | 92.93 | 101.37 | 101.40 | 97.77 |
| progress | 100.3 | 100.4 | 100.4 | 100.4 |
| arrival（/60） | 60 | 60 | 60 | 60 |
| off-road（/60） | 0 | 0 | 0 | 0 |
| 平均速度 | 5.87 | 6.65 | 6.66 | 6.65 |
| 平均 \|lateral\| | **0.044** | 0.129 | 0.165 | **0.351** |
| 平均 \|steer\| | **0.014** | 0.028 | 0.021 | 0.031 |

- 所有模式 60/60 arrival、0 off-road；总耗时 174.6 s。
- **收紧 soft 阈值没有改善居中**：`mult_lat` lateral 0.165（比 simple 0.129 更差），`mult_all` 0.351（更差约 8× vs shaped）。
- `mult_all` 的 steer 0.031，也比 shaped 0.014 大；速度仍 6.65。
- 乘性惩罚降低“高 lateral 时的 progress 权重”，但没有给居中/舒适足够信号；策略仍选择更快、更大偏移。

## 4. 结论

1. **CaRL 式乘性 soft constraint 在 residual mock 上不保控制质量**：收紧阈值反而让 lateral 更大；直接 additive penalty（shaped）最稳。
2. 原因：乘性惩罚只是缩放 progress，不改变“偏移 0.3 m 仍能拿大部分 progress”的激励；需要 additive 的 lateral/steer/comfort cost，或硬约束。
3. 速度 soft 约束没有降低速度（仍 6.65）；steer 约束也没有稳定降低转向。
4. 结论：**CaRL 的简单 reward 设计不能直接移植到 IVFC residual 控制**；若借鉴，必须保留 addtive comfort/safety 项或明确硬约束。
5. 所有模式都到终点、无出界；reward 差异是控制质量，不是碰撞率。

## 5. 坑

1. `mult_lat`/`mult_all` 仍是“progress 乘性缩放”，不是 Lagrangian/cost critic；不能代表 constrained RL。
2. 阈值 0.5 仍高于策略平均 lateral 0.1–0.35，信号弱；再降可能过度保守，需扫。
3. 只测 3 seeds/20 episodes；lateral 差异稳定但方差未细看。
4. 没有扫 batch size；CaRL 的 large-batch 结论未验证。
5. shaped reward 的绝对 reward 不可跨变体比较；看任务/控制指标。

## 6. 下一步

- 停止在 mock 上继续调乘性 reward；若做 comfort，直接用 additive cost（lateral/steer/jerk）或 Lagrangian。
- 若继续 CaRL 方向，先做 batch 256/1024 对照，且用 additive 软约束。
- 回到 PPO α=.15 + shield 可靠基线；仍 CPU-only，不接 CARLA。
