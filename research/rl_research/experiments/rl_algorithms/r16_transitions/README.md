# r16 转移构造器（合成数据原型）

**重要：没有真实 r16 数据参与。** 本目录只定义并测试 `JSONL → (s,a,r,s',done)` 的构造逻辑；合成行由脚本生成，不读/不改远端 r16。  
目的：在数据挂载前把接口、动作代理、奖励代理和 episode 切分固定下来，避免后面边写边改。

## 1. 假设（必须显式）

| 项 | 当前做法 | 状态 |
|---|---|---|
| state | `traj 6x2` 展平 12 + `route 20x2` 展平 40 + token id 1 = 53 | 原型；真实特征要加 BEV/ego |
| action | 由 traj 首点推 3 维代理控制：`steer=-1.5*y/max(x,1)`，`throttle=clip(x/3,0,1)`，`brake=0` | **代理**，不是日志控制 |
| reward | `0.1*Δx + 0.1*clip(x/3,-1,1) - 0.05*|Δsteer|` | **proxy**，无碰撞/红灯 |
| done | case 最后一帧，或 frame gap > 5 | 真实数据要按 case/到达/超时重定义 |
| episode | 按 `case_id` 分组、`frame_id` 排序 | 真实数据要按 case 分 train/val |

**不能**把这些 proxy 数值当作 r16 的真实奖励/动作；它们只用于跑通离线管线。

## 2. 运行

```bash
cd experiments/rl_algorithms/r16_transitions
../../../envs/rl_smoke/bin/python build_transitions.py
../../../envs/rl_smoke/bin/python test_build.py
```

- 默认用 3 cases × 12 frames 的合成数据；
- `--jsonl path` 可以指向真实 r16 JSONL，但会假设同样的字段/几何；先用 `--synthetic` 验证。

## 3. 结果（2026-12-11，CPU）

- 合成 3×12：`episodes=3, transitions=33, state_dim=53`；
- action 在 `[0.333,0.5]×[0,0]×[0,0]`（合成 traj 首点全在正前方，steer=0）；
- reward mean 0.0483；
- 单测 `ALL_TESTS_OK`：shape/done、gap 切分、steer 符号、坏行跳过。

## 4. 坑 / 注意

1. 真实 r16 没有原始 throttle/brake/steer；只能用控制器反推或把 traj 当动作。当前是**极简代理**。
2. 真实 r16 没有碰撞/红灯/到达标签；reward 事件缺失，不能做安全结论。
3. frame gap 可能不是 1；`max_gap=5` 只是原型，真实数据要统计。
4. state 用 53 维只是原型；真实训练要加 1ch BEV、ego speed/target point。
5. 按 case 分 train/val，不能按帧随机分；否则相邻帧泄漏。

## 5. 下一步（数据可用后）

- 用真实 JSONL 跑 `--jsonl`，统计 episodes/transitions/gap/动作范围；
- 用现有控制器（`controller.py`/`AutomotAgentBackend`）反推动作，替换 `derive_control`；
- 加 ego speed/target point/route 摘要；BEV 用降采样；
- 奖励事件从 CARLA/日志补齐；
- 输出 `MDPDataset`/npz 给 d3rlpy IQL/TD3+BC；合成数据链路已在 `../r16_offline_smoke/` 跑通。

## 6. 状态

- 真实 r16 数据本机不可用（远端 `/home/root1/.../sft_data`），因此本轮**只做合成原型 + 单测**；
- 合成 1,180 transitions → d3rlpy IQL/TD3+BC 链路已在 `../r16_offline_smoke/` 跑通；加 case-level val 的 IQL/TD3+BC/CQL/Cal-QL 在 `../r16_offline_val_smoke/`（IQL/TD3+BC 5k 漂移，CQL/Cal-QL 5k 稳定但慢）；指标不稳定，不能当作真实离线效果；
- 不接 CARLA、不占 GPU、不改主训练/官方 SDK。
