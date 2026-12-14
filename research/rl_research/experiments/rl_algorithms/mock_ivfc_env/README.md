# mock_ivfc_env：IVFC 3 维控制接口的 CPU mock

**不是 CARLA，也不是官方 fixed-rig。** 这个 env 只复刻 IVFC 的控制接口，用于在接仿真之前验证 RL 训练、动作后处理、奖励 shaping 和日志链路。

## 接口

```python
obs, info = env.reset(seed=0)
obs, reward, terminated, truncated, info = env.step(action)
```

- 动作 `Box(3)`：`[throttle, brake, steer]`，范围 `[0,1] × [0,1] × [-1,1]`。
- 观测 `Box(10)`：`[speed, lateral_error, heading_error, target_speed, target_x, target_y, prev_steer, prev_throttle, prev_brake, progress]`。
- 后处理：
  - throttle/brake 互斥（大者胜）；
  - throttle/brake 每步变化 ≤0.25；
  - steer 每步变化 ≤0.2。
- 终止：冲出 `|lateral| > 2.0 m`；到达 `progress ≥ 100 m`；超时 300 步（30 s @10Hz）为 truncation。
- 奖励：progress - speed error - lateral - steer/throttle 变化 - 时间惩罚；off-road -1；arrival +1。
- 安全 cost（`info["cost"]`）：`|lateral| > 1.0 m` 的路肩带，每步 0/1；与 reward 分离，供约束 RL/Lagrangian 实验使用。
- 动力学：简化点质量/航向模型，**不物理保真**；不要用它调真实控制器。

## 文件

| 文件 | 作用 |
|---|---|
| `ivfc_mock_env.py` | Gymnasium env + 动作后处理 + 单文件 demo |
| `test_env.py` | 接口/互斥/速率限制/确定性测试 |
| `smoke_sb3_sac.py` | SB3 SAC 5k 步 smoke |
| `smoke_sac.log` | 运行日志 |

## 运行

```bash
cd experiments/rl_algorithms/mock_ivfc_env
../../../envs/rl_smoke/bin/python test_env.py
../../../envs/rl_smoke/bin/python smoke_sb3_sac.py
```

## 结果（2026-12-11）

- 单元测试：`ALL_TESTS_OK`。
- SB3 SAC 5,000 步：`eval_mean=31.7 ± 0.1`，23.2 s CPU。

> 这只是“能跑”的证据，不是算法效果。mock env 的奖励/动力学是玩具，SAC 在 5k 步的数字没有比较意义。

## 下一步

- 把 mock env 的观测替换成从 r16 采样的真实低维特征（speed/target/traj），做离线/在线一致性检查。
- 动作后处理抽成 `ivfc_action_adapter.py`，闭环时与 SafetyMonitor 对接。
- 奖励函数与 `train/ivfc_rewards.py` 的事件语义对齐（collision/red_light/arrival）。
