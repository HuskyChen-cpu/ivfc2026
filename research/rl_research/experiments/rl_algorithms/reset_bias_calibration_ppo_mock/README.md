# Reset-based sensor-bias calibration for residual PPO (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
Round 80–88 反复证明：常值 lateral/heading 偏置比噪声更危险，bias randomization/oracle bias 特征/curriculum/归一化都不能稳定解决。本轮改做**显式 bias 校准**：利用“episode 起点基本在车道中心”的假设，用 K 次 reset 的测量均值估计 bias，并在策略/控制器输入前减掉。

## 1. 设计与可观测性

- 训练：clean strong base + residual PPO α=.15，50k，3 seeds；训练时无 bias、无校准。
- 校准：对每种 bias 条件，用独立 seeds（9000+i）reset K 次，取 `lateral/heading` 测量均值作为 bias 估计；假设真实起点均值为 0。
- 评估：20 episodes/条件，seeds 123–142。条件：
  - clean；lat +0.5；head +0.1；lat +0.5 + head +0.1（both）。
- 方法：
  - `no_calib`：不校准；
  - `oracle`：减去真实 bias（上限）；
  - `reset1/3/10/30`：用 K 次 reset 估计后减掉。
- 关键点：常值 bias 与“未知初始横向/航向偏差”在单条轨迹内是**混叠**的；只有已知起点、跨 episode 零均值起点或独立参考（地图/IMU/里程计）才能区分。本实验测的是“起点零均值”这一最强但常见的假设。

## 2. 运行

```bash
cd experiments/rl_algorithms/reset_bias_calibration_ppo_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run_seed0.log`、`run_seed12.log`。

## 3. 结果（3 seeds mean reward）

| 条件 | no_calib | oracle | reset1 | reset3 | reset10 | reset30 |
|---|---:|---:|---:|---:|---:|---:|
| clean | **92.93** | – | – | – | 91.77 | – |
| lat +0.5 | 77.67 | **92.93** | 88.17 | 92.07 | 91.77 | 92.40 |
| head +0.1 | 87.83 | **92.93** | 88.17 | 92.07 | 91.77 | 92.40 |
| both | 70.90 | **92.93** | 88.17 | 92.07 | 91.77 | 92.40 |

校准估计（3 seeds 相同，true lat=0.5 / head=0.1）：

| K | lat_est（lat 条件） | head_est（head 条件） |
|---:|---:|---:|
| 1 | 0.2826 | 0.1140 |
| 3 | 0.4518 | 0.0922 |
| 10 | 0.4343 | 0.0953 |
| 30 | 0.4595 | 0.0941 |

- 所有条件 arrival 60/60、off-road 0；总耗时 49.4 s。
- **oracle 校准完全恢复 clean 92.93**，说明上限很高、瓶颈在估计而不是策略。
- `reset3` 已到 92.07（lat +14.4、head +4.2、both +21.2），`reset30` 92.40，几乎追平 oracle；`reset1` 88.17，一次 reset 就能恢复大半。
- clean 上用 reset10 估计（lat_est=-0.0657）反而掉到 91.77（-1.16）；校准误差有代价，但很小。
- reset3/10/30 在不同 bias 条件下 reward 几乎相同，因为残余 bias 已小到控制质量饱和。

## 4. 结论

1. **常值 bias 可以校准，但必须借助起点先验/冗余参考**；单条轨迹内 bias 与初始横向/航向误差不可区分。
2. 在“起点零均值”假设下，**3–30 次 reset 平均**就能把 lateral +0.5 从 77.67 拉回 92.07–92.40，把 both 从 70.90 拉回 92+。
3. **oracle 上限是 clean 水平**（92.93）；之前 oracle bias **特征**失败是优化/表示问题，不是“bias 不可修”。
4. **代价**：校准估计有误差时 clean 会掉约 1 分；K 越大越稳，但需要更多 reset。
5. **限制**：
   - 假设起点横向/航向零均值；若真实起点系统性偏移（例如靠边发车），会把起点偏移误当 bias；
   - 假设 bias 在 episode 内恒定；时变 bias 需要在线估计/冗余传感器；
   - mock 的 reset 分布已知且无噪声/遮挡；真实 r16 需验证。
6. 建议 IVFC：如果评测起点稳定在车道中心，先收集 10–30 次起步测量做 lateral/heading 校准；否则不要用 reset 校准，改用地图定位/IMU/里程计等独立参考。

## 5. 坑

1. 校准 seeds 与评估 seeds 必须分开；本轮用 9000+ vs 123+。
2. 校准估计误差会直接进入控制回路；clean 也会被“过度校准”伤害。
3. reset K 次只调用 `reset()`，不 step；真实系统需要车辆静止/低速且车道中心可见。
4. 3 seeds 主要改变策略；校准统计量固定，因此 reset 方法跨 seed 方差很小，不代表真实数据方差小。
5. 所有条件都到终点，reward 差异是控制质量；不能把 reward 当碰撞率。

## 6. 下一步

- 压力测试“起点不居中”（偏移 ±0.2/±0.5），量化 reset 校准的失败边界；
- 在线 bias 估计（里程计/IMU 预测 + 车道测量）或双传感器冗余；
- 真实 r16 起步分布统计：是否零均值、方差多大、能否静止校准；
- 仍 CPU-only，不接 CARLA。
