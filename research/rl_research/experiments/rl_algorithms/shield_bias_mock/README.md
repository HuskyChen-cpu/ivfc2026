# Rule shield on/off under constant sensor bias (mock)

**CPU、合成 mock、3 seeds；不是 CARLA benchmark。**  
前面 bias 实验说明常值 lateral/heading 偏置很难靠策略/正则解决。本轮验证现有 **规则 SafetyMonitor（speed/lateral shield）** 是否能缓解 bias。

## 1. 设计

- clean strong base + residual PPO α=.15，50k，3 seeds。
- 评估同一策略，shield off/on：
  - shield 规则与 `shield_replay_mock` 一致：speed > target+0.5、|lateral|>1.2、|lateral|>1.7、throttle/brake mutex；
  - shield 使用带 bias 的观测（模拟真实部署）。
- 条件：clean / lat +0.5 / head +0.1 / both。
- 20 episodes/条件；记录 reward、arrival、off-road、intervention rate、reason counts。
- 对照：clean PPO 92.9、lat 77.65、head 87.83、both 70.90。

## 2. 运行

```bash
cd experiments/rl_algorithms/shield_bias_mock
SEEDS=0,1,2 ../../../envs/rl_smoke/bin/python run.py
```

日志：`run.log`。早期 `diag_double_apply_run.log` 是 eval 里把 raw action 又喂给 residual wrapper 的双重叠加 bug，不作为结果。

## 3. 结果（3 seeds mean reward）

| 条件 | shield off | shield on | 差异 | intervention（on） |
|---|---:|---:|---:|---:|
| clean | 92.93 | 92.93 | 0.00 | 0–100%（仅 mutex） |
| lat +0.5 | 77.67 | 77.67 | 0.00 | 0–100%（仅 mutex） |
| head +0.1 | 87.83 | 87.83 | 0.00 | 0–100%（仅 mutex） |
| both | 70.90 | 70.90 | 0.00 | 0–100%（仅 mutex） |

- 所有条件 arrival 60/60、off-road 0；3 seeds 总耗时 52.7 s。
- shield on/off 的 reward、arrival、off-road 完全一致。
- 唯一触发的是 **mutex**（throttle/brake 同时>0 时清零一个），但 mock env 的 `_postprocess_action` 本来就会做同样的事，所以执行动作不变。
- speed/lateral/hard 规则在 bias 条件下从未触发：lat +0.5 仍低于 |lateral|>1.2 的门槛，heading bias 不直接触发 lateral 规则。

## 4. 结论

1. **现有规则 shield 不是 bias 缓解手段**：它只处理速度/大 lateral 越界，对 ±0.5 m / ±0.1 rad 的常值偏置没有作用。
2. intervention rate 看起来 0–100%，但全是 mutex 冗余操作；不能把“有干预”当成“变安全”。
3. 若要 shield 对 bias 有用，需要：
   - 用去偏后的观测/估计状态；
   - 或加入专门的 bias/校准监控（例如 lateral 持续偏移检测），但不能只靠固定阈值；
   - 或把 shield 阈值收紧到 0.5–0.8 m（会显著增加干预，需重新评估）。
4. 与之前结论一致：**bias 必须在观测/控制器层校准**；shield 只做最后一道安全兜底。
5. 所有条件都到终点、无出界；reward 差异是控制质量，不是碰撞率。

## 5. 坑

1. eval 不能把 raw action 再喂给 residual wrapper（会二次叠加 base+α·residual）；第一版因此 clean 只有 78.8，已修正为 `apply_residual=False`。
2. mutex 规则与 env 自带 mutex 重复；intervention rate 会高估“实际改变动作”的比例。
3. shield 使用带 bias 观测，阈值判断也被 bias 影响；本轮 bias 太小，未触发 lateral。
4. 只测 3 seeds/20 episodes；未扫 shield 阈值。
5. 只测常值 bias；noise/delay 未覆盖。

## 6. 下一步

- 若要在 bias 下用 shield，先做去偏观测，再评估 on/off；
- 或试“bias-aware 监控”（持续 lateral 偏移/估计残差）而不是固定阈值；
- 优先回到 PPO α=.15 + shield 的 clean 基线；
- 仍 CPU-only，不接 CARLA。
