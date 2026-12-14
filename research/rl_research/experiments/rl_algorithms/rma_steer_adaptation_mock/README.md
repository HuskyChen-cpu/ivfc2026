# RMA-lite steering-gain adaptation (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 115 证明 `drag` 可辨识且 RMA 有大幅收益；本轮换一个动力学参数 **steering gain**（转向增益），检验“可辨识”是否等于“值得适应”。

## 1. 设计

- 参数：`steer_gain ∈ [0.6, 1.4]`，nominal `1.0`；动作的 steer 分量在送入 mock env 前乘 `steer_gain`（再 clip 到 ±1）。
- 三个策略：
  - `nominal`：10 维观测，只在 gain=1.0 训练；评估时动作仍按真实 gain 缩放；
  - `oracle`：11 维观测（追加 true gain），训练时每个 episode 随机 gain；
  - `history`：11 维观测（追加 20 步 history MLP 估计的 gain）。
- 训练：residual PPO α=.15，nominal/oracle 各 **200k**，3 seeds；另跑 50k seed0 对照。
- 估计器数据：240 episodes（180/30/30），oracle policy 采集，1/5 episode 随机 residual；MLP 128–128，60 epochs。
- 评估：gain ∈ {0.6, 0.8, 1.0, 1.2, 1.4}，每条件 20 episodes。

## 2. 运行

```bash
cd experiments/rl_algorithms/rma_steer_adaptation_mock
NOMINAL_STEPS=200000 ORACLE_STEPS=200000 SEEDS=0,1,2 \
  ../../../envs/rl_smoke/bin/python run.py
```

日志：`run_50k.log`（50k seed0）、`run_200k.log`（200k × 3 seeds）。

## 3. 结果

### 3.1 Gain 估计 MAE

| 方法 | MAE |
|---|---:|
| nominal（固定 1.0） | 0.1898 |
| history MLP（20 步） | **0.0341 ± 0.0032** |
| oracle | 0 |

- steer gain 可辨识，但误差比 drag（0.0005）大一个量级；20 步窗口仍能估到约 ±0.03。

### 3.2 闭环 reward（3 seeds，mean±std）

| gain | nominal | oracle | history |
|---:|---:|---:|---:|
| 0.6 | 92.4 ± 0.2 | 92.7 ± 0.1 | 92.7 ± 0.1 |
| 0.8 | 92.8 ± 0.3 | 93.1 ± 0.1 | 93.1 ± 0.1 |
| 1.0 | 93.1 ± 0.4 | 93.3 ± 0.1 | 93.3 ± 0.1 |
| 1.2 | 93.2 ± 0.4 | 93.4 ± 0.2 | 93.4 ± 0.2 |
| 1.4 | 93.3 ± 0.4 | 93.4 ± 0.2 | 93.5 ± 0.2 |

- 所有条件 **60/60 arrival、0 off-road**；速度都 5.86–5.87；`|lat|` 0.03–0.06。
- 均值上 oracle/history 只比 nominal 高 **0.1–0.4 reward**，且逐 seed 方向不一致：seed0 在 gain 1.0 是 nominal 93.3 > oracle 93.1，seed1 反过来 92.5 < 93.4，seed2 基本持平。
- 因此 **不能宣称 steer-gain RMA 有稳定收益**；只能说“没有明显伤害，估计器≈oracle”。

### 3.3 50k 对照

`run_50k.log`（seed0）：history MAE 0.0314；闭环 gain 0.6/0.8/1.0/1.2/1.4：
- nominal 92.8/93.2/93.5/93.6/93.7；
- oracle 91.7/92.0/92.1/92.1/92.2；
- history 91.8/92.0/92.1/92.1/92.2。

- 50k 的 oracle/history 反而低 1.1–1.5；200k 才追平/略超 nominal。
- 与 drag 一致：**条件化策略训练不足会给出假负结果**；但 steer gain 即使 200k 也没有 drag 那样的大收益。

## 4. 结论

1. **steer gain 可辨识，但不值得单独做 RMA**：history MAE 0.034，但闭环收益在 seed 噪声内（≤0.4）。
2. **可辨识 ≠ 有控制收益**：mock 的强反馈 base controller 本身对转向增益有鲁棒性；残差 ±0.15 也足够补偿。drag 在高值时会显著掉速，所以 RMA 收益大；steer gain 没有这种“必须适应”的敏感性。
3. 这给出一个实用判据：**先做参数扰动敏感性测试，再决定是否上 RMA**；不要因为 history 能估一个参数就加一个 adaptation 模块。
4. history≈oracle 说明估计器不是瓶颈；瓶颈是参数对任务的影响太小。
5. 所有条件都到终点、无出界；收益差异是 reward/控制质量，不是安全。

## 5. 坑

1. mock 是直线、低速（target 6 m/s）、强 base controller；真实弯道/高速/弱 base 下 steer gain 可能更重要。
2. gain 范围 0.6–1.4；更宽（0.3–1.7）可能放大差异，但也可能让任务不可行/大量出界。
3. 20 episodes/条件；0.1–0.4 的差异不足以做显著性结论。
4. history 数据来自 oracle policy，未做迭代/DAgger；steer gain 的估计误差 0.03 仍能闭环≈oracle。
5. 200k oracle 与 nominal 的差异可能混有训练随机性/额外输入正则化；不要把它当“RMA 提升”。
6. 所有条件都到达终点；不能把 reward 差异当安全结论。

## 6. 下一步

- 先做 **参数敏感性矩阵**：drag / steer gain / brake gain / max_accel / latency，各扰动 ±30%，看 nominal 的 reward/off-road 掉多少；只对“掉得多”的参数做 RMA。
- 在弯道/高速/弱 base 上重测 steer gain，确认是否仍是中性。
- 若做多参数，先 drag+brake gain，再看 history 是否还能分辨；不要一上来全参数。
- 仍 CPU-only，不接 CARLA；RL 主线回到 PPO α=.15 + shield。
