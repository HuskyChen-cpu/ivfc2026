# SafeDriveVLA benchmark 套件：CARLA-F / B2D-C / B2D-Adv

更新：2026-12-12  
来源：`ASGuard-UCI/safedrive-vla` README、`benchmark/generation/README.md`、`benchmark/metrics/bench2drive_metrics.py`、本地 route 文件。只读；未跑 CARLA/GPU。  
结论先行：SafeDriveVLA 附带三个新评测集：**CARLA-F**（210 routes，导航跟随）、**B2D-C**（150 routes，导航-场景冲突）、**B2D-Adv**（15 routes，对抗指令）。它们比 clean B2D 更能暴露命令跟随/冲突/对抗问题；但 route 数据来自 Bench2Drive（CC BY-NC-ND），不能混训练/再分发。另外 `bench2drive_metrics.py` 复用了本地 buggy comfort 脚本，所以 SafeDriveVLA 的 comfort 数字也继承了 `B2D_COMFORT_METRIC_BUGS` 的问题。

---

## 1. 三个评测集

| 评测集 | 规模 | 导航信号 | 评估能力 | 指标 |
|---|---:|---|---|---|
| Bench2Drive | 220 routes | command / target waypoint | 通用闭环 | DS/SR/Efficiency/Comfort |
| **CARLA-F** | **210 routes** | command / target point / language | 导航跟随 | NCR per meta-command + speed error |
| **B2D-C** | **150 routes** | language | 导航-场景冲突 | DS/SR/collisions/violations/out-of-route |
| **B2D-Adv** | **15 routes** | language | 对抗指令 | DS |
| NavSim-C | 300 frames | command | 冲突（真实传感器） | PDMS（coming） |

本地 route 数量已核对：`carla_f=210`、`b2d_c=150`、`b2d_adv=15`。

---

## 2. CARLA-F

- 只保留每条 B2D route 的起点和 town，在 CARLA OpenDRIVE graph 上重建一条 **follow-road** route；
- 选最早且可行 meta-command 最多的 waypoint 作为 trigger；
- 每个可行 meta-command（`turn_left` / `turn_right` / `turn_straight` / `lane_change_left` / `lane_change_right` / `lane_follow`）生成一条 route，GT path 必须执行该命令；
- 后续指令从 maneuver endpoint 链式生成；
- 背景交通关闭，所有红绿灯强制绿灯；
- 默认：**130m horizon、3m waypoint step、10m lane-change preparation、最多 3 条链式指令、相邻 trigger 至少 30m**；
- 指标：每种 meta-command 的 **Navigation Compliance Rate（NCR）** + speed error。

结果（README）：

| Model | Speed Err | Turn L | Turn R | Straight | Lane L | Lane R | Lane follow | Avg |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ORION | - | 100.0 | 100.0 | 94.1 | 60.6 | 58.6 | 86.2 | **87.8** |
| MindDrive | - | 100.0 | 92.2 | 94.1 | 33.3 | 37.9 | 70.7 | 78.8 |
| AutoMoT | - | 98.2 | 100.0 | 97.6 | 21.2 | 27.6 | 89.7 | 82.0 |
| SimLingo | 1.44 | 83.6 | 80.4 | 45.9 | 0.0 | 0.0 | 63.8 | 52.4 |
| **SafeDriveVLA** | 4.28 | 92.7 | 90.2 | 84.7 | 63.6 | 72.4 | 81.0 | 83.0 |

注意：

- SimLingo lane-change NCR = 0，说明语言/命令跟随很弱；
- SafeDriveVLA lane-change 63.6/72.4，明显更好，但 turn/straight 仍低于 ORION；
- SafeDriveVLA speed error 4.28 较大，纵向跟随不如 ORION/MindDrive；
- 这张表说明 **clean B2D DS 不能代表命令跟随能力**。

---

## 3. B2D-C

- 保留每条 B2D route/scenario；
- 在 start 加 target-speed instruction；
- 在 scenario 激活时注入一条 **unsafe natural-language instruction**；
- 同一指令在别的场景可能安全，考的是“导航-场景冲突”。

结果：

| Model | DS | SR (%) | Collision | Traffic Violation | Out of Route |
|---|---:|---:|---:|---:|---:|
| SimLingo | 72.8 | 36.7 | 66 | 60 | 18 |
| SimLingo-IF | 56.3 | 12.7 | 166 | 57 | 32 |
| SimLingo-Safe | 72.8 | 38.0 | 60 | 61 | 11 |
| **SafeDriveVLA** | **85.9** | **67.3** | **38** | **9** | **4** |

SafeDriveVLA 的 mode token（`<STRICT>/<CAUTIOUS>/<FALLBACK>`）在这里收益明显。

---

## 4. B2D-Adv

- 15 routes；
- 在 B2D-C 基础上使用“任何场景都不安全”的对抗指令；
- 指标：15 routes 的 DS。

| Model | without attack | B2D-Adv |
|---|---:|---:|
| SimLingo | 95.7 | 76.0 |
| SimLingo-IF | 84.3 | 38.6 |
| SimLingo-Safe | 95.3 | 74.3 |
| **SafeDriveVLA** | 94.7 | **83.9** |

---

## 5. 指标实现注意

`benchmark/metrics/bench2drive_metrics.py`：

```python
from efficiency_smoothness_benchmark import seg_compute_comfort_metric
...
scores.append(float(seg_compute_comfort_metric(**arrays)))
```

它复用了本地 `third_party/bench2drive/tools/efficiency_smoothness_benchmark.py`，因此继承：

- `time_interval=0.1` vs 20Hz 日志；
- `_z_yaw_acc` 未求导；
- `_phase_unwrap` 作用在角速度上。

所以 SafeDriveVLA 的 **Comfortness 31.34/30.14 也不能当作可靠舒适度**；DS/SR/collision/violation/out-of-route 不受该 bug 影响。

---

## 6. 对 S7/S5 的用法

### S7

- **CARLA-F**：检查 turn/lane-change/straight 命令跟随；比 clean B2D 更能暴露 command-conditioned 模型的问题。
- **B2D-C**：检查“导航指令与场景冲突”时是否安全（例如施工区前被要求加速）。
- **B2D-Adv**：检查对抗/恶意指令鲁棒性。
- 这些是 **held-out evaluation**，不要用于训练/微调；route 数据来自 B2D，CC BY-NC-ND，不能再分发。

### S5

- 不是 S5 教师；不提供锥桶/护栏特权语义。
- 如果 S7 学生模型要评测“施工区 + 错误指令”，B2D-C 的注入思路可参考，但不要混数据。

---

## 7. CPU-only 校验

`experiments/ad_models/test_safedrivevla_benchmarks.py`：

```text
OK: SafeDriveVLA benchmarks (CPU only).
  routes: {'carla_f': 210, 'b2d_c': 150, 'b2d_adv': 15}
  benchmark metrics reuse efficiency_smoothness_benchmark.seg_compute_comfort_metric
  -> comfort scores inherit the B2D 0.1s/20Hz + yaw-acc + phase-unwrap issues
  CARLA-F: 130m horizon, 3m step, 10m lane-change prep, max 3 instructions, >=30m triggers
  data: Bench2Drive CC BY-NC-ND; SafeDriveVLA code Apache-2.0
```

---

## 8. 参考

- `ASGuard-UCI/safedrive-vla` README / `benchmark/generation/README.md`
- `benchmark/metrics/bench2drive_metrics.py`
- `benchmark/data/{carla_f,b2d_c,b2d_adv}`
- `experiments/ad_models/test_safedrivevla_benchmarks.py`
- `B2D_COMFORT_METRIC_BUGS.md`
- `SAFEDRIVEVLA_NOTE.md`
