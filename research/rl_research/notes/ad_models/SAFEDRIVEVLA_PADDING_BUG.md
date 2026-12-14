# SafeDriveVLA padding bug：缺失 action token 会被补成“前进”，不是停车

更新：2026-12-12  
来源：`safedrive_vla/assets/action_codebook.pkl`、`safedrive_vla/assets/action_anchors.npz`、`team_code/agent_safedrive.py`、`safedrive_vla/action_tokenizer.py`。只读，未跑 CARLA/GPU。  
结论先行：SafeDriveVLA 的 zero action 是 **codebook index 1089**，不是 0；但 `agent_safedrive.py` 在 action token 不足时用 **index 0** 补齐，而 codebook[0] 是每步约 2m 的前进动作。10 个缺失 token 会生成约 **20.04m** 的前向轨迹，0.5–1.0s 速度目标约 **8.02m/s**，不是停车。这是上游代码的 safety bug；S7 adapter 必须修。

---

## 1. 资产事实

`action_codebook.pkl`：

```text
codebook: (2048, 3)  # dx, dy, dtheta
meta: hz=4.0, dt=0.25, repr='dxdydtheta'
zero action row: index 1089
codebook[0] ≈ [2.0037, 0.0008, 0.0005]  # 前进 ~2m
```

`action_anchors.npz`：

```text
anchors: (6, 5, 3)  # 6 meta commands, 5 world-model steps
rollout_steps: 5
dt_wm: 0.5
meta_names: follow_road, go_straight_intersection, turn_left,
            turn_right, lane_change_left, lane_change_right
```

时间对齐：

- VLA：horizon=10 × 0.25s = **2.5s**；
- world model：5 × 0.5s = **2.5s**。

---

## 2. padding 代码

`team_code/agent_safedrive.py::run_step()`：

```python
indices = [t - self.model.action_start_id for t in generated[0, prompt_len:].tolist()
           if self.model.action_start_id <= t < self.model.action_end_id][: self.horizon]
indices += [0] * (self.horizon - len(indices))
trajectory = self.action_tokenizer.rollout_xy(indices)
```

如果模型只生成少于 10 个 action token（或没生成 `<ACTIONS>`），缺失部分被补成 **index 0**。

`action_tokenizer.rollout_xy()`：

```python
if idx < 0 or idx >= self.num_tokens:
    idx = 0
```

非法 index 也映射到 0。

---

## 3. 数值后果

用 codebook[0] 连续 rollout 10 步（4Hz）：

```text
padding with index 0 -> endpoint 20.04 m, speed target 8.02 m/s (NOT stop)
```

`control_pid()` 的速度目标取 `trajectory[1]` 与 `trajectory[3]` 的距离 ×2，因此 10 个缺失 token 不仅生成约 20m 的前向轨迹，还把纵向目标设为约 **8.02m/s**。如果模型在某个 tick 生成不稳定/少于 10 个 action，车辆会被要求继续加速前进，而不是安全停车。这比“停住”危险得多。

补充：`_predict_path()` 只有在生成序列里出现 `<ACTIONS>` 时才返回 path。若完全没生成 `<ACTIONS>`，`steer_points = trajectory`，转向也使用这条 padding 后的前向轨迹；若生成了 1–9 个 action，path 仍可用于转向，但纵向速度目标仍被 padding 污染。

---

## 4. 正确做法

1. **zero action 用 index 1089**：
   ```python
   ZERO_ACTION = 1089
   indices += [ZERO_ACTION] * (self.horizon - len(indices))
   ```
2. **`rollout_xy` 的非法 index 也映射到 ZERO_ACTION**，不要映射到 0。
3. **没有 `<ACTIONS>` token 时**：
   - 返回停止轨迹/刹车，或
   - 回退到 path head/规则后备，而不是填 0。
4. 如果上游不改，S7 adapter 必须在自己的 wrapper 里：
   - 检查生成 token 数；
   - 用 zero action index 补齐；
   - 对缺失/异常输出触发安全兜底。
5. 不要直接使用 SafeDriveVLA 的 `rollout_xy` 默认行为。

---

## 5. 对 S7 的影响

- SafeDriveVLA 的 20 path + 10@4Hz 输出适配已经需要注意 2.5–3.0s 外推；
- 这个 padding bug 是另一个独立风险：模型输出不稳定时会产生**前向 creep**；
- 在 S7 单帧 smoke 时，应专门测试：
  - 生成 0/1/5/9 个 action tokens；
  - 确认 wrapper 补齐后轨迹不前进；
  - 确认安全层能拦截。
- 不要修改官方仓库；在 S7 adapter/wrapper 里修。

---

## 6. CPU-only 校验

`experiments/ad_models/test_safedrivevla_assets.py`：

```text
OK: SafeDriveVLA action assets (CPU only).
  codebook: (2048, 3) hz 4.0 dt 0.25
  anchors: (6, 5, 3) rollout 5 dt_wm 0.5
  meta_names: ['follow_road', 'go_straight_intersection', 'turn_left',
               'turn_right', 'lane_change_left', 'lane_change_right']
  VLA 10*0.25s = world-model 5*0.5s = 2.5s
  zero-action index: 1089 rollout: (10, 2) all-zero True
  padding with index 0 -> endpoint 20.04 m, speed target 8.02 m/s (NOT stop)
```

---

## 7. 参考

- `Open_Docker/rl_research/repos/ad_models/safedrive_vla/team_code/agent_safedrive.py`
- `Open_Docker/rl_research/repos/ad_models/safedrive_vla/safedrive_vla/action_tokenizer.py`
- `Open_Docker/rl_research/repos/ad_models/safedrive_vla/safedrive_vla/assets/action_codebook.pkl`
- `Open_Docker/rl_research/repos/ad_models/safedrive_vla/safedrive_vla/assets/action_anchors.npz`
- `experiments/ad_models/test_safedrivevla_assets.py`
- `SAFEDRIVEVLA_NOTE.md`
