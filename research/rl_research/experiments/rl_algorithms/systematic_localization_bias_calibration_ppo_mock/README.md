# Systematic localization bias in known-offset calibration (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 92 测的是零均值 i.i.d. 定位噪声，K 次平均可消掉。本轮测**常值系统性定位 bias ε**：known start pose = true start + ε，校准减掉它后，传感器 bias 估计会残留 +ε，K 平均消不掉。

## 1. 设计

- clean strong base + residual PPO α=.15，50k，3 seeds；训练无 bias。
- 校准：K=10 次 reset；known offset 含常值误差 ε；减 known offset 后估计 bias。
- 方法：`oracle`（真实 bias）、`known_k10`（含 ε 的 known offset）。
- 为避免无关通道的有限样本误差干扰，lat-only 场景只使用 lat 估计、head-only 只用 head 估计；both 使用两通道。
- ε 网格：
  - lat：0 / 0.05 / 0.1 / 0.2 / 0.5；
  - head：0 / 0.02 / 0.05 / 0.1；
  - both：(0,0) / (0.1,0.02) / (0.2,0.05) / (0.5,0.1)。
- 场景：lat+0.5 起点 0/±0.5；head+0.1 起点 0/±0.1；both 起点 0/±(0.2,0.05)。
- 评估 20 episodes/条件，seeds 123–142。

## 2. 运行

```bash
cd experiments/rl_algorithms/systematic_localization_bias_calibration_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。早期 `diag_crosschannel_seed*.log` 是未做通道隔离的版本（head 场景被 lat 估计误差干扰），不作为最终结果。

## 3. 结果（3 seeds，按 3 个起点 offset 取 mean / worst）

### lateral systematic error

| ε_lat | known_k10 mean / worst | oracle mean |
|---:|---:|---:|
| 0 | 90.94 / 90.20 | 91.60 |
| 0.05 | 89.66 / 88.83 | 91.60 |
| 0.1 | 88.20 / 87.37 | 91.60 |
| 0.2 | 85.07 / 84.23 | 91.60 |
| 0.5 | 75.08 / 74.37 | 91.60 |

### heading systematic error

| ε_head | known_k10 mean / worst | oracle mean |
|---:|---:|---:|
| 0 | 92.16 / 91.73 | 92.12 |
| 0.02 | 91.77 / 91.40 | 92.12 |
| 0.05 | 90.27 / 89.93 | 92.12 |
| 0.1 | 87.20 / 86.80 | 92.12 |

### both

| (ε_lat, ε_head) | known_k10 mean / worst | oracle mean |
|---|---:|---:|---:|
| (0, 0) | 91.36 / 91.07 | 92.37 |
| (0.1, 0.02) | 87.06 / 86.87 | 92.37 |
| (0.2, 0.05) | 81.72 / 81.63 | 92.37 |
| (0.5, 0.1) | 68.22 / 68.07 | 92.37 |

- 所有 234 个评估结果 off-road 0、arrival 20/20；总耗时 164.9 s。
- 常值定位 bias **不会被 K 平均消掉**：lat ε=0.5 回到 ~75（no_calib 约 77.6）；head ε=0.1 回到 ~87.2（no_calib 约 87.8）。
- 双通道误差叠加更严重：ε=(0.2,0.05) 只有 81.72；ε=(0.5,0.1) 掉到 68.22，略低于 no_calib ~70.9。
- 与 Round 92 的 i.i.d. 噪声对比：σ=0.2 的 i.i.d. 噪声 K10 还有 88.44；常值 ε=0.2 只有 85.07，且不会随 K 改善。

## 4. 结论

1. **系统性定位 bias 比零均值噪声危险得多**：平均不能消除，直接变成残余传感器 bias。
2. **精度要求**：要维持 ~90+，lateral ε 应 ≲0.05（0.1 已 88.2），heading ε 应 ≲0.02–0.05（0.05 已 90.27、0.1 掉到 87.2）；双通道同时有误差时要求更严（(0.1,0.02) 只有 87.1）。
3. **定位误差不能只靠增加 K 解决**：K 只降随机噪声，不降常值 bias；需要单独估计/校准定位 bias，或用相对车道感知/地图匹配。
4. 若定位有未知常值 bias，reset 校准可能还不如 no_calib（both ε=(0.5,0.1)：68.2 vs 70.9）；必须保留 no_calib 兜底和离线验证。
5. 所有场景都到终点、无出界；reward 差异是控制质量，不是碰撞率。
6. 局限：mock 的 ε 是通道独立常值；真实定位误差可能随位置/朝向变化，且 lat/head 相关。

## 5. 坑

1. 早期版本未做通道隔离：head-only 场景也减掉了 lat 估计的有限样本误差，导致 head ε=0.1 额外掉到 ~85；最终版本已隔离。
2. 常值 ε 与真实起点 offset、传感器 bias 三者都是加法项，单条轨迹内不可区分；只能靠外部参考或假设。
3. 3 seeds 主要改变策略；ε 固定，因此结果跨 seed 很稳定。
4. 只测常值 bias；时变/位置相关定位误差未覆盖。

## 6. 下一步

- 定位 bias 与传感器 bias 的联合可辨识性（需要多少独立参考/激励）；
- 相对车道感知/地图匹配替代绝对定位；
- 真实 r16 定位误差统计（常值 vs 随机、lat/head 相关）；
- 仍 CPU-only，不接 CARLA。
