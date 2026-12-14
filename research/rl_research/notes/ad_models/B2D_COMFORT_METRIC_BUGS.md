# Bench2Drive comfort 指标陷阱：本地脚本复现三处问题

更新：2026-12-12  
来源：论文 **Comfortably Stuck: Evaluation Pitfalls in Bench2Drive's Closed-Loop Protocol**（arXiv **2610.21741**）+ 本地 `third_party/AutoMoT-release/tools/efficiency_smoothness_benchmark.py`。只读，未跑 CARLA/GPU。  
结论先行：论文指出 B2D comfort 指标会“奖励静止”，与 stationary time 相关系数 **r=0.97**；本地 AutoMoT 脚本还能直接复现三处实现问题：**0.1s 时间步 vs 20Hz 日志、`_z_yaw_acc` 没有求导、`_phase_unwrap` 作用在角速度上**。因此 S7/S5 对比时不要把 B2D comfort/smoothness 当作可靠指标；应使用原始 trajectory 重新计算，或采用论文的 distance-based 修正。

---

## 1. 论文结论

- 标题：Comfortably Stuck: Evaluation Pitfalls in Bench2Drive's Closed-Loop Protocol。
- arXiv：**2610.21741**（2026-10）。
- 核心结论：
  - B2D comfort 指标基于 nuPlan，但实现有错误，且分段方式**奖励静止**；
  - 与 stationary time 的相关系数 **r=0.97**（8 个模型）；
  - 提出 corrected **distance-based** metric，把相关性降到 **r=0.06**；
  - 另外两个 harness pitfalls：
    1. 默认 controller 可能用“朝 route target point 的角度”**覆盖模型自己的 steering**；
    2. evaluation 时给的 target point 可能与训练时分布**明显不同**（UniAD/VAD 受影响不同）。
- 论文不是模型/教师，不提供 S5/S7 权重；只是评测协议审计。

---

## 2. 本地脚本复现

`third_party/AutoMoT-release/tools/efficiency_smoothness_benchmark.py`：

```python
def compute_comfort_metric(..., time_interval: float = 0.1):
    ...
    _z_angular_rate = np.array([a[2] for a in angular_velocity])
    _z_yaw_rate = _phase_unwrap(_z_angular_rate)
    ...
    _z_yaw_acc = savgol_filter(
        _z_yaw_rate,
        polyorder=poly_order,
        window_length=window_size,
        axis=-1,
    )
```

### 2.1 `time_interval=0.1` 但日志是 20Hz

`leaderboard/autoagents/autonomous_agent.py::get_metric_info()` 每个 CARLA step 记录：

```python
output['angular_velocity'] = vector2list(self.hero_actor.get_angular_velocity())
```

B2D/CARLA 默认 **20Hz（0.05s）**。脚本默认 `delta=0.1`，所以 jerk / yaw 导数被低估约 **2×**。

数值复现（线性加速度 ramp，真实 jerk=10）：

```text
delta=0.1  -> ~5
delta=0.05 -> ~10
ratio ≈ 2.0
```

### 2.2 `_z_yaw_acc` 没有求导

`_z_yaw_acc = savgol_filter(_z_yaw_rate, ...)` 没有 `deriv=1`，所以它仍然是**平滑后的 yaw rate**，不是 yaw acceleration。`max_abs_yaw_accel` 这个阈值实际作用在 yaw rate 上。

数值复现（yaw rate 从 0.1 线性升到 2.1，真实 yaw accel=2.0）：

```text
_z_yaw_acc(t=0.5) ≈ 1.1   # 实际是 yaw rate
true yaw accel     ≈ 2.0
```

### 2.3 `_phase_unwrap` 用在 angular_velocity 上

`_z_angular_rate` 是 `get_angular_velocity()` 的 z 分量（rad/s），不是 heading（rad）。`_phase_unwrap()` 的注释和实现都假设输入是 heading，用来消除 ±π 跳变；对 rate 做 unwrap 语义错误。它通常不会改变数值（rate 不跨 ±π），但说明实现不是按 nuPlan 的 heading 流程写的。

---

## 3. 对 S7/S5 的影响

1. **不要把本地 B2D `Driving Smoothness` 当作真实舒适度**：它可能主要在衡量“停了多久”。
2. **不要用 comfort 与 DS 的 tradeoff 直接给模型排序**：论文显示在匹配速度后 tradeoff 消失。
3. **S7 评测要保留原始 trajectory/速度/加速度**，用 corrected distance-based metric 或自定义 jerk/lat-acc 重新算。
4. **检查 controller 是否覆盖模型 steering**：B2D harness 的默认 controller 可能用 target-point 角度替换模型输出；IVFC/S7 如果复用类似 controller，需要确认。
5. **检查 target point 分布**：训练采集与评测的 target point 可能不同；对齐 route planner/采样距离后再比较。
6. **S5 教师数据**不受 B2D comfort 影响，但如果用 B2D 指标筛模型，需注意同样的问题。

---

## 4. CPU-only 校验

`experiments/ad_models/test_b2d_comfort_metric.py`：

```text
OK: B2D comfort metric pitfalls (CPU only).
  time_interval=0.1 vs metric_info 20Hz (0.05s): jerk ratio 2.0
  yaw-rate at t=0.5: 1.1 vs true yaw accel: 2.0
  `_z_yaw_acc` has no deriv=1 -> it is smoothed yaw rate
  `_phase_unwrap(angular_rate)` is semantically wrong
  -> do not treat local B2D smoothness as a trustworthy comfort metric
```

这不是 CARLA 结果，是对本地评测脚本的静态/数值检查。

---

## 5. 参考

- 论文：<https://arxiv.org/abs/2610.21741>
- 本地脚本：`third_party/AutoMoT-release/tools/efficiency_smoothness_benchmark.py`
- 日志源：`third_party/AutoMoT-release/leaderboard/leaderboard/autoagents/autonomous_agent.py`（`get_metric_info`）
- `PCLA/pcla_agents/minddrive/minddrive_agent.py`（`get_metric_info`）
- `experiments/ad_models/test_b2d_comfort_metric.py`
- `BENCH2DRIVE_ROBUST_NOTE.md`（部署扰动基准，互补）
- `SAFEDRIVEVLA_NOTE.md`（B2D 分数来源）
