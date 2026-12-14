# Bias curriculum for residual PPO

**CPU、合成 mock、2 seeds；不是 CARLA benchmark。**  
Round 81/82 的随机化和 oracle bias 特征都失败；本轮试 **课程式 bias**：先 clean，再小 bias，再大 bias。

## 1. 设计

- strong base + residual PPO α=.15，总 50k，2 seeds。
- 课程：
  1. 0–10k：clean（lat/head bias = 0）；
  2. 10–30k：lat ±0.25、head ±0.05；
  3. 30–50k：lat ±0.5、head ±0.1。
- 每 episode reset 时在范围内采样 bias；base controller 和策略都看到 bias。
- 评估固定 clean / lat ±0.2/±0.5 / head ±0.05/±0.10，20 episodes/条件。
- 对照：Round 80 clean PPO、Round 81 bias-randomized、Round 82 oracle bias。

## 2. 运行

```bash
cd experiments/rl_algorithms/bias_curriculum_ppo_mock
SEEDS=0,1 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2 seeds mean reward）

| 条件 | bias curriculum | bias-randomized | oracle bias | clean PPO |
|---|---:|---:|---:|---:|
| clean | 89.3 | 90.65 | 87.1 | **93.2** |
| lat +0.2 | **89.55** | 85.25 | 89.1 | 87.8 |
| lat +0.5 | **79.95** | 75.25 | 79.85 | 77.65 |
| lat -0.5 | 74.8 | 78.3 | 74.65 | 77.3 |
| head +0.05 | 89.75 | 88.4 | 88.65 | **91.0** |
| head +0.10 | **89.55** | 85.25 | 89.1 | 87.8 |
| head -0.10 | 84.85 | 87.5 | 83.25 | 87.45 |

- 所有条件 arrival 40/40、off-road 0。
- 课程在 **正 lat/head bias** 上明显更好（lat+0.2 89.55、lat+0.5 79.95、head+0.1 89.55），但 clean 掉到 89.3（-3.9）。
- **负 bias 反而更差**（lat-0.5 74.8、head-0.1 84.85）；seed 方差大（clean 87.5/91.1，lat-0.5 70.5/79.1）。
- 结论：bias curriculum 是“部分改善”，不是稳定解；需要更对称的课程/更多 seed/校准层，不能只看正 bias。

## 4. 坑

1. 2 seeds；seed 间方差很大，不能用单 seed 选课程。
2. 课程范围/阶段是手工设的；真实 bias 可能不对称/时变。
3. 负 bias 没有单独课程，可能被正 bias 主导。
4. 所有条件都到终点、无出界；reward 差异只是控制质量。

## 5. 下一步

- 对称 bias 课程（正负都覆盖）+ 更多 seed；
- 先 clean→小 bias→大 bias，再回 clean 微调，避免 clean 退化；
- 结合显式 bias 估计/校准层；
- 仍 CPU-only，不接 CARLA。
