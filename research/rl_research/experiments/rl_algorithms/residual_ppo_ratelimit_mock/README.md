# Residual PPO α=.15 + hard action rate limits

**重要：合成数据、玩具环境；不是 CARLA benchmark。**  
目的：在 strong PPO α=.15（baseline 92.1）下，收紧 env 的硬动作速率限制（steer/throttle），看能否降低物理动作抖动且不过度损失 reward。

## 1. 设计

- strong base，α=.15，PPO 50k 步，CPU；
- env 的 `IVFCConfig.steer_rate_limit / throttle_rate_limit`：
  - default：0.20 / 0.25（baseline 92.1）；
  - medium：0.10 / 0.15；
  - tight：0.05 / 0.10；
- 训练和评估使用同一限制；
- 每组 3 seeds，固定 eval seeds 123–132；
- 记录 reward、`res_abs_l1`、`res_diff_l1`、`act_diff_l1`。

## 2. 运行

```bash
cd experiments/rl_algorithms/residual_ppo_ratelimit_mock
for cfg in "0.1 0.15" "0.05 0.1"; do set -- $cfg; for s in 0 1 2; do SEED=$s ALPHA=0.15 STEER_LIMIT=$1 THROTTLE_LIMIT=$2 ../../../envs/rl_smoke/bin/python run.py > seed_sl$1_tl$2_s$s.log 2>&1; done; done
```

日志：`seed_sl*.log`。

## 3. 结果（2026-12-12，CPU）

| steer/throttle limit | seed 0 | seed 1 | seed 2 | mean ± sd | base eval | act_diff |
|---|---:|---:|---:|---:|---:|---:|
| 0.20 / 0.25（baseline） | — | — | — | **92.1 ± 1.1（5 seeds）** | 80.3 | ~0.011 |
| 0.10 / 0.15 | 91.9 | 91.7 | 89.1 | 90.9 ± 1.6 | 79.4 | 0.011–0.012 |
| 0.05 / 0.10 | 89.7 | 89.1 | 87.6 | 88.8 ± 1.1 | 78.3 | 0.011–0.012 |

**结论：**

1. 收紧硬速率限制**略降 reward**：medium 90.9±1.6、tight 88.8±1.1，低于 baseline 92.1±1.1。
2. **`act_diff_l1` 没有下降**，仍 0.011–0.012；硬限制没有带来可测的动作平滑收益。
3. base eval 也随限制下降（80.3→79.4→78.3），说明限制改变了闭环动力学，不只是舒适度。
4. 可能原因：策略在更紧的限制下输出更大的 residual/补偿，最终执行动作差分仍由 base/状态变化主导。
5. 合成/proxy/单环境；不能据此选 CARLA 限制。

## 4. 坑 / 注意

1. **限制越紧 ≠ 动作越平滑**：`act_diff` 几乎不变，不能只看限制参数。
2. **限制影响任务性能**：base 和 residual 都受影响，reward 下降。
3. **训练/评估必须用同一限制**，否则策略分布不一致。
4. 评估固定 seeds；单环境/3 seeds。
5. 真实 CARLA 的执行器延迟/动力学不同，限制值必须重扫。

## 5. 对 IVFC 的意义

- 硬速率限制可以作为 SafetyMonitor 的最后一道闸，但**不能假设它会降低 jerk/提升舒适度**；需要实测。
- 如果限制过紧，会伤 progress/reward；应在真实闭环中按 DS/SR/comfort 取舍。
- 当前 mock 证据：default 限制（0.2/0.25）已经够用；更紧没有收益。
- 第一版仍建议：PPO α≈.15 + default 速率限制 + SafetyMonitor；真实 AutoMoT 上重扫。
- 仍 CPU-only，不接 CARLA。

## 6. 下一步

- 在真实 CARLA/控制器上测不同速率限制的 reward/jerk/干预率；
- 用 p95/最大 jerk 而不是 mean；
- 限制与 residual 惩罚联合扫，但不要默认叠加；
- weak base 优先 SAC，并扩 5 seeds；
- 仍不接 CARLA、不占 GPU。
