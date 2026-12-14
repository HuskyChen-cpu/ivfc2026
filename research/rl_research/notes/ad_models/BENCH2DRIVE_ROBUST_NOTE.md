# Bench2Drive-Robust：部署扰动下的闭环鲁棒性基准

更新：2026-12-11  
来源：arXiv 2605.18059v1（2026-05-18）+ GitHub `Thinklab-SJTU/Bench2Drive-Robust` README（只读；未 clone、未跑 CARLA/GPU）。  
结论先行：Bench2Drive-Robust 在 Bench2Drive 220 条闭环路线上注入 **camera-stream 故障、ego-state 噪声、compute-control 延迟**，评估 TCP-traj / UniAD / VAD / SimLingo；结论是 **clean DS 高不代表鲁棒**，SimLingo 在 80% occlusion 或 500ms latency 下 DS 从 85.94 掉到 ~15。对 IVFC S7 的 20Hz 闭环和 fixed-rig 传感器噪声很有参考价值，但它是 CARLA 0.9.15/B2D 数据，不能直接混入训练。

---

## 1. 基本信息

- 论文：Bench2Drive-Robust: Benchmarking Closed-Loop Autonomous Driving under Deployment Perturbations，arXiv **2605.18059**，2026-05-18。
- 作者/机构：Zhiyuan Zhang、Zhenghao Jin、Yanlun Peng、Xianda Guo、Haoran Liu、Shaofeng Zhang、Xingjun Ma、Zuxuan Wu、Junchi Yan、Xiaosong Jia、Yu-Gang Jiang；Fudan TEAI / Great Wall Motor / SJTU / Wuhan Univ / USTC。
- 代码：<https://github.com/Thinklab-SJTU/Bench2Drive-Robust>。
- License：**CC BY-NC-ND 4.0**（仓库 LICENSE + 论文页）；只读评估协议，不要混入 IVFC 训练/再分发。
- 基座：Bench2Drive（CARLA **0.9.15**，220 routes / 44 scenarios）。
- 评估模型：TCP-traj、UniAD、VAD、SimLingo；全部固定 checkpoint，不做鲁棒性微调。

---

## 2. 三类部署扰动

| 类别 | 扰动 | 严重度 |
|---|---|---|
| Camera stream | Burst frame drop（返回最近有效帧，时间戳继续走） | burst 1s / 3s（20/60 ticks @20Hz） |
| Camera stream | Partial observation（随机黑矩形遮挡） | mask ratio 0.5 / 0.8 |
| Ego-state | GPS 高斯噪声 | σ = 5m / 15m |
| Ego-state | Speed 乘性噪声 | η ~ N(μ, 0.2²)，μ = 0.2 / 0.5（低估） |
| Compute-control | Inference latency（FIFO action buffer） | 100 / 200 / 500 ms |

要点：

- **burst frame drop 不是黑屏**，而是返回缓存旧帧，模拟“画面看似正常但时间过期”的相机流故障。
- 遮挡 mask 用 **route-level deterministic seed**，保证不同模型在同一路线上遇到相同遮挡。
- latency 用 FIFO buffer：`a_t = a_{t-τ}`，支持 fixed-delay 和 dynamic wall-clock 两种模式；主实验用 fixed-delay，保证跨机器可比。
- 指标：DS / SR / Eff / Comf，另加 **RD = 1 - DS_pert / DS_clean**。

---

## 3. 关键结果（论文 Table 3）

| 模型 | clean DS / SR | 最严重退化 |
|---|---:|---|
| TCP-traj | 59.90 / 30.00 | GPS 15m → DS 21.12 / SR 0.45（RD 0.65）；latency 200ms → DS 33.43 / SR 0 |
| UniAD | 45.81 / 16.36 | occlusion 0.8 → DS 28.03 / SR 2.27（RD 0.39）；GPS 15m → 20.50 / SR 0（RD 0.55） |
| VAD | 42.35 / 15.00 | latency 500ms → DS 23.55 / SR 2.27（RD 0.44）；GPS 15m → 16.26 / SR 0（RD 0.62） |
| SimLingo | **85.94 / 66.82** | occlusion 0.8 → **DS 14.79 / SR 0**（RD 0.83）；latency 500ms → **15.70 / SR 0**（RD 0.82） |

论文结论：

- **clean 性能与鲁棒性不一致**：SimLingo clean 最高，但严重遮挡/延迟下崩溃；
- **burst frame drop 对 TCP/UniAD/VAD 影响较小**，但 stale frame 仍破坏时序一致性；
- **GPS 噪声会让 route target 与 predicted waypoint 错位**，导致转向偏离；
- **speed 低估会导致红灯前制动不足/转弯不稳**；
- **latency 主要是 perception-action 时序错位**，预测轨迹可能仍“看起来合理”，但执行已经过期。

---

## 4. 对 IVFC / S7 的启示

1. **延迟测试必须做**：IVFC 20Hz（50ms/tick），ORION 7B / MindDrive 3B / SimLingo 的推理延迟可能超过 100ms；应做 FIFO 100/200/500ms 延迟回放，观察闭环是否失稳。
2. **fixed-rig 相机故障模拟**：6V 可注入 burst drop、单路黑屏、随机遮挡；不需要改模型，只在 adapter/评测层做。
3. **ego-state 噪声**：fixed-rig 有 GNSS/IMU/speed；可注入 GPS σ=5/15m、speed 乘性 0.2/0.5，观察 ORION/MindDrive 的 route planner/速度控制。
4. **不要混数据**：Bench2Drive 数据/协议 CC-BY-NC-ND；只借鉴扰动设计/指标，不把 B2D 数据混入 IVFC 训练或再分发。
5. **评测口径**：除了 DS/SR，记录 RD（相对 clean 的退化）；对 IVFC 可定义 `RD = 1 - score_pert / score_clean`。

---

## 5. 复现/适配注意

- 该 benchmark 是 CARLA 0.9.15 + Bench2Drive 220 routes，不是 IVFC fixed-rig；不能直接跑 IVFC case。
- 扰动注入是“包在 policy 外面”的 adapter：相机帧替换/遮挡、GPS/speed 加噪、FIFO action buffer；不需要改模型。
- 如果要在 IVFC 复刻，建议先在 **离线回放/SDK fake** 上实现：
  - `camera_drop(sensor_frames, burst_ticks)`；
  - `occlude(image, ratio, seed)`；
  - `gps_noise(sigma)` / `speed_noise(mu)`；
  - `DelayedController(delay_ticks)`。
- 这些都可以 CPU-only 单元测试，不需要 CARLA/GPU。

---

## 6. IVFC CPU-only 复刻工具

新增 `experiments/ad_models/deployment_perturbations.py`（纯 numpy，无 CARLA/GPU）：

- `apply_burst_drop(frames, start, length)`：把 burst 区间替换为上一帧，模拟 frozen camera；
- `occlude(image, ratio, seed)`：确定性黑矩形遮挡，按 route-level seed；
- `gps_noise(gps, sigma_m, rng)` / `speed_noise(speed, mu, sigma=0.2, rng)`；
- `FIFOActionBuffer(delay_steps)`：固定延迟动作队列；
- `robustness_degradation(ds_clean, ds_pert)`：`RD = 1 - DS_pert/DS_clean`。

自检已通过（`python3 deployment_perturbations.py`）：

```text
OK: burst drop / occlusion / GPS+speed noise / FIFO delay / RD helpers.
```

这些函数只用于离线 S7 鲁棒性测试，不修改主 agent/官方 SDK；B2D 数据/协议仍为 CC BY-NC-ND，不混入训练。

### 6.1 Controller 延迟 smoke

新增 `experiments/ad_models/test_delay_control_stability.py`：

- 使用官方 SDK `TrajectoryController`（纯 numpy）+ 简单 kinematic bicycle；
- 20m 半径圆路线，初速 4 m/s，300 步 @20Hz；
- FIFO delay 0 / 100 / 200 / 500 ms。

结果：

| delay | max cross-track | final cross-track |
|---:|---:|---:|
| 0ms | 1.300m | 1.137m |
| 100ms | 1.314m | 1.136m |
| 200ms | 1.333m | 1.136m |
| 500ms | 1.461m | 1.138m |

结论：在这个温和的合成场景里，控制器在 500ms 延迟下仍稳定，cross-track 只从 1.30m 增到 1.46m；但这只是 controller-level smoke，**不是模型/CARLA 闭环结果**，不能据此判断 ORION/SimLingo 的延迟鲁棒性。

---

## 7. 参考

- 论文：<https://arxiv.org/abs/2605.18059>
- HTML：<https://arxiv.org/html/2605.18059v1>
- 代码：<https://github.com/Thinklab-SJTU/Bench2Drive-Robust>
- Bench2Drive：<https://github.com/Thinklab-SJTU/Bench2Drive>
- `S7_RGB_BGR_CONTRACT.md` / `S7_ROUTE_GPS_CONTRACT.md` / `S7_OUTPUT_ADAPTER.md`（S7 适配）
