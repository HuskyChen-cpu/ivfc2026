# History-based sensor-bias estimation (mock)

**CPU、合成 mock、1 个估计器、3 个划分；不是 CARLA benchmark。**  
Round 114 的 RMA-lite probe：用 20 步 ego 观测/动作历史训练 MLP，预测常值 lateral/heading bias；验证“history adaptation 能否替代 reset calibration”。

## 1. 设计

- 先训练 clean residual PPO α=.15（50k，seed 0），作为部署策略。
- 数据：240 episodes，`b_lat~U(-0.5,0.5)`、`b_head~U(-0.1,0.1)`；60% PPO、40% 随机 residual（scale .45）采集。
- 输入：20 步窗口，每步 13 维：
  `speed, lat_meas, head_meas, target_speed, prev_steer, prev_throttle, prev_brake, progress, throttle, brake, steer, Δlat, Δhead`。
- 估计器：MLP 128–128，监督回归 `(b_lat, b_head)`；按 episode 划分 180/30/30。
- 对比：
  - `zero`：不估；
  - `first_obs`：用 reset 首帧测量（≈reset1）；
  - `first_shrink`：首帧测量的线性 shrink（train 上拟合）；
  - `history_mlp`：20 步 MLP；
  - `oracle`：真实 bias。
- 闭环：clean / lat+0.5 / head+0.1 / both，各 20 episodes；方法 none/oracle/first/first_shrink/history/history_head。

## 2. 运行

```bash
cd experiments/rl_algorithms/history_bias_estimation_mock
../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`（首版）、`run2.log`（加 first_shrink）。  
首次运行会训练并缓存 `ppo_clean.zip`；删除后会重训（约 20 s CPU）。

## 3. 离线 bias MAE

| 方法 | lateral MAE | heading MAE |
|---|---:|---:|
| zero | 0.2242 | 0.0464 |
| first_obs | 0.1415 | 0.0238 |
| first_shrink | **0.1218** | 0.0190 |
| history_mlp | 0.1341 | **0.0006** |
| oracle | 0 | 0 |

- **heading bias 几乎完美可估**（0.0006）。
- **lateral bias 没有实质改善**：history 0.1341，略差于 first_obs 0.1415；最好的非 oracle 是 first_shrink 0.1218。

## 4. 闭环 reward（20 episodes/条件）

| 条件 | none | oracle | first | first_shrink | history | history_head |
|---|---:|---:|---:|---:|---:|---:|
| clean | 93.5 | 93.5 | 89.5 | 90.7 | **82.2** | 89.8 |
| lat +0.5 | 77.6 | 93.5 | 89.5 | 88.8 | **60.2** | 89.8 |
| head +0.1 | 87.8 | 93.5 | 89.5 | 90.1 | **81.9** | 89.9 |
| both | 70.8 | 93.5 | 89.5 | 87.5 | **72.6** | 89.5 |

- `history` 同时用 MLP 的 lat/head 估计，**最差**；lat+0.5 仅 5/20 arrival、15/20 off-road。
- `history_head`（lat 用 first obs、head 用 MLP）≈`first`，没有额外收益。
- `first` 全条件 89.5；`first_shrink` clean/head 更好，但 lat+0.5/both 过减。
- 失败主要是横向/出界；任务完成率除 history 外都是 20/20。

## 5. 结论

1. **RMA 式 history adaptation 不能替代 lateral bias 校准**：heading bias 可辨识，lateral bias 与初始横向误差混淆，单条 ego 历史不可辨识。
2. 把 history 估计直接接进 residual 会**过纠**，比 first_obs 更差；clean 上也会预测非零 lateral bias（训练先验的均值），所以它不是免费开关。如果要用，至少用 first_obs/shrink 兜底，并只启用 heading 通道。
3. 这和在线标定文献的“退化运动不可观”一致：直线/匀速地面运动下，绝对横向/外参标定没有足够激励；需要外部参考（车道线、地图、GNSS）或多 reset 先验。
4. 对 IVFC：**RMA 用来估计动力学参数（drag/brake gain/steer gain/latency），不要用来估绝对 lateral bias**；bias 仍走 reset 校准/相对车道感知/冗余传感器。
5. 仍是 mock；不能外推到 CARLA 的真实定位/感知误差结构。

## 6. 坑

1. 估计器用 privileged bias 标签训练，是“有监督上限”，但仍估不准 lateral；真实系统没有这个标签。
2. 数据 60% PPO/40% 随机 residual；策略分布变化会影响估计器，未做 DAgger/在线更新。
3. 只用了 MLP + 20 步窗口；GRU/TCN/更长窗口可能略好，但不改变可观测性结论。
4. `first_shrink` 在随机 uniform bias 上拟合，评估条件包含边界 +0.5；分布外时 shrink 会过减。
5. 闭环只有 20 episodes/条件，reward 方差未细看；但 history 的 off-road 差距很大，方向明确。
6. 没有接真实 r16 的定位/车道感知；真实系统可能有独立参考，结论会不同。

## 7. 下一步

- 如果继续 RMA 方向：改成估计动力学参数（drag/brake gain/steer gain/latency），用 history encoder 输出 latent 给 PPO，而不是估 bias。
- 如果继续 bias：做“相对车道感知 + reset 校准”的联合实验；或显式估计 heading bias（可辨识）并只校正 heading。
- 仍 CPU-only，不接 CARLA；回到 PPO α=.15 + shield 基线。
