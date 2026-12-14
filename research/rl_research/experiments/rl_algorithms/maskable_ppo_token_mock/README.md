# MaskablePPO decision-token mock smoke（5 类 token + action mask）

**目的**：验证 SB3-Contrib `MaskablePPO` 在 **离散 decision token + action mask** 上的链路；对应 IVFC 的 `accelerate/constant/left/right/stop` 高层动作。  
**不是 CARLA benchmark**：底层仍是 mock IVFC，token→控制映射是手写代理。

## 1. 设计

- 底层：`mock_ivfc_env`（连续 3 维控制）。
- `TokenEnv` 暴露 5 个离散 token：

| id | token | 映射控制 |
|---:|---|---|
| 0 | accelerate | `[0.85, 0, 0]` |
| 1 | constant | `[0.45, 0, 0]` |
| 2 | left | `[0.40, 0, 0.6]` |
| 3 | right | `[0.40, 0, -0.6]` |
| 4 | stop | `[0, 1, 0]` |

- mask（toy）：
  - accelerate 仅在 `speed < 10.5` 有效；
  - left/right 仅在 `|lateral| < 1.5` 对应方向有效；
  - stop 仅在 `speed > 0.5` 有效；
  - constant 永远有效。
- `ActionMasker` + `MaskablePPO("MlpPolicy")`，30k 步，CPU。
- 评估：手动读 `action_masks()` 并传给 `predict(action_masks=...)`，统计非法动作次数。

## 2. 运行

```bash
cd experiments/rl_algorithms/maskable_ppo_token_mock
../../../envs/rl_contrib/bin/python run.py
```

日志：`run.log`。

## 3. 结果（2026-12-11，CPU）

| 项 | 结果 |
|---|---|
| 训练 | 30k 步，14.4 s |
| eval mean | 25.3 |
| eval progress | 76.7 m |
| 非法动作 | **0** |
| token 分布 | accelerate 192 / constant 895 / left 0 / right 0 / stop 0 |

**结论：action mask 生效（0 非法动作），但策略塌缩到 accelerate/constant，完全不用 left/right/stop。**  
这说明“有 mask”不等于“高层 token 有用”；token 语义/奖励/动作映射需要重新设计，否则 RL 会选最省事的 token。

## 4. 坑

1. `MaskablePPO` 需要 `ActionMasker` 包装；自定义 env 提供 `action_masks()`。
2. 评估时**必须**把 mask 传给 `predict(action_masks=...)`；否则可能选出非法动作。
3. 本 token→控制映射是手写的，left/right 只在有限范围有效；策略不用它们可能是奖励/动力学问题，不是 MaskablePPO 问题。
4. 30k 步 14.4 s 是 mock；CARLA 下不可比。
5. 单 seed，结果只说明链路。

## 5. 对 IVFC 的意义

- MaskablePPO 可以作为 **decision token 层**的实现，但需要：
  - 定义 token 的语义/可用条件（红灯、到达、低速等）；
  - 奖励要真正奖励变道/停车/转弯，否则策略会塌缩到 constant；
  - 低层仍由控制器/AutoMoT 执行，token 不直接输出 3 维控制。
- 与 continuous residual 相比，离散 token 层更适合“高层意图”，不适合直接替代低层控制。
- 第一版仍优先 continuous residual；token 层可作为第二阶段/可解释性分支。

## 6. 下一步

- 改 reward/token 映射，验证 left/right/stop 是否会被使用；
- 用真实 IVFC decision token 语义（含红灯/到达/低速）设计 mask；
- 3 seeds + 更长训练；仍不接 CARLA、不占 GPU。
