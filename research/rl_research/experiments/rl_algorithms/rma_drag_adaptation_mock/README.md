# RMA-lite drag adaptation (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 114 证明 history 估不了绝对 lateral bias；本轮做正面对照：**drag 是动力学参数，history 应该能估**。用 RMA 式“true drag → oracle policy；history → estimated drag”验证。

## 1. 设计

- 参数：`drag ∈ [0.05, 0.35]`，nominal `0.15`；`drag` 直接影响 `accel = throttle*3 - brake*5 - drag*speed`。
- 三个策略：
  - `nominal`：10 维观测，只在 drag=0.15 训练；
  - `oracle`：11 维观测（追加 true drag 归一化），训练时每个 episode 随机 drag；
  - `history`：11 维观测（追加 estimated drag），history MLP 从 20 步 `(obs, action)` 窗口估计 drag。
- 训练：residual PPO α=.15，nominal 和 oracle 各 **200k** 步，3 seeds。
- 估计器数据：240 episodes（180/30/30），oracle policy 采集，1/5 episode 用随机 residual；MLP 128–128，60 epochs。
- 评估：drag ∈ {0.05, 0.10, 0.15, 0.25, 0.35}，每条件 20 episodes；nominal/oracle/history 三种。
- 对照：50k 步的 oracle（见第 4 节）说明训练预算很关键。

## 2. 运行

```bash
cd experiments/rl_algorithms/rma_drag_adaptation_mock
NOMINAL_STEPS=200000 ORACLE_STEPS=200000 SEEDS=0,1,2 \
  ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`（50k）、`run_oracle200k.log`（nominal 50k / oracle 200k）、`run_both200k.log`（seed0，both 200k）、`run_seeds12_200k.log`（seed1/2，both 200k）、`run_alpha05.log`（α=.5 诊断）。

## 3. 结果（3 seeds，mean±std）

### 3.1 Drag 估计 MAE

| 方法 | MAE |
|---|---:|
| nominal（固定 0.15） | 0.0943 |
| history MLP（20 步） | **0.0005 ± 0.0002** |
| oracle | 0 |

- drag 几乎完美可估；history 与 oracle 的闭环结果也几乎重合。

### 3.2 闭环 reward

| drag | nominal | oracle | history |
|---:|---:|---:|---:|
| 0.05 | 74.2 ± 0.3 | 76.9 ± 1.6 | 76.3 ± 1.8 |
| 0.10 | 83.6 ± 0.4 | 84.3 ± 0.0 | 83.9 ± 0.0 |
| 0.15 | 93.1 ± 0.4 | 93.1 ± 0.1 | 93.1 ± 0.2 |
| 0.25 | 72.0 ± 0.4 | **85.9 ± 0.6** | **85.9 ± 0.6** |
| 0.35 | 50.4 ± 0.5 | **81.5 ± 0.3** | **81.4 ± 0.2** |

- 所有条件 **60/60 arrival、0 off-road**（3 seeds × 20 episodes）；差异是速度/舒适，不是碰撞。
- 低 drag 时 nominal 已经接近 target speed，oracle 只有 +0.6~2.7；高 drag 时 nominal 掉速严重（0.35 平均 4.86 m/s），oracle/history 通过增 throttle 把速度拉回 5.55，reward +31。
- history 与 oracle 的差距 ≤0.6 reward，估计误差几乎不传递到闭环。

## 4. 训练预算：50k 的 oracle 是假负结果

`run.log`（both 50k，seed0）：

| drag | nominal | oracle 50k |
|---:|---:|---:|
| 0.05 | 74.5 | **51.2** |
| 0.15 | 93.5 | **68.7** |
| 0.35 | 50.9 | **79.4** |

- 50k 的 oracle 在低/中 drag **明显差于 nominal**，看起来像“RMA 条件化没用/有害”。
- 200k 后 oracle 在 0.15 与 nominal 持平（93.1），高 drag 大幅改善（81.5 vs 50.4）。
- 结论：**RMA 式条件化是样本饥饿的**；50k 单 seed smoke 会误判。至少 200k 或课程/更多并行 env。

## 5. 结论

1. **drag 是可辨识的动力学参数**：20 步 history MLP MAE 0.0005，闭环≈oracle。
2. **RMA-lite 在 mock 上成立**：高 drag 下 reward 50.4→81.5，且 nominal drag 不退化。
3. **与 Round 114 的 lateral bias 形成对照**：动力学参数可以从 `(state, action)` 历史估计；绝对 lateral bias 不能。两者不能混为一谈。
4. **训练预算和 residual 权限是关键**：50k 不够；α=.15 在 drag 0.05–0.35 下 200k 可工作，但低 drag 收益小；更大范围/更多参数可能需要更大 residual 或真正的 base policy 条件化。
5. 仍是 mock；真实 IVFC 的 drag/brake gain/steer gain 可能耦合、时变，且需要足够激励才能辨识。

## 6. 坑

1. 50k oracle 是假负结果；必须报告训练步数。
2. drag 是标量且单参数；真实车辆有 drag、brake gain、steer gain、latency 多参数耦合，不能直接外推。
3. 估计器用 oracle policy 采集，未做 RMA 的迭代/DAgger；drag 太容易，单阶段就够；更难参数需要迭代。
4. 只测 20 episodes/条件、3 seeds；高 drag 的 +31 很大，方向明确，但低 drag 的 +0.6~2.7 方差未细看。
5. α=.15 对 0.05 的低 drag 权限偏小；低 drag 时 nominal 本身已接近 target，收益有限。
6. 所有条件都到终点、无出界；不能把 reward 差异当安全结论。
7. α=.5 诊断（`run_alpha05.log`，both 50k）：drag 0.15 nominal 82.2 / oracle 67.4，仍低于 α=.15 nominal 93.5；更大 residual 权限不自动更好，训练预算/条件化设计更关键。

## 7. 下一步

- 扩到 **brake gain / steer gain / latency**，先单参数，再多参数；检查 history 是否仍能估。
- 比较 α=.15/.3/.5 与训练预算，找“residual 权限 vs 安全”的平衡。
- 若上真实 r16/CARLA：先做系统辨识/激励实验，确认参数可辨识，再训 oracle-conditioned policy。
- 仍 CPU-only，不接 CARLA；RL 主线回到 PPO α=.15 + shield。
