# OmniSafe 0.5.0 PPOLag CPU smoke（SafetyPointGoal1-v0）

**CPU、40k steps / 2 epochs；只验证真实 OmniSafe 的 PPOLag/cost critic/λ 链路，不作性能/安全结论。**  
之前只有 OmniSafe-style 手写 PPOLag/PID-Lag；本轮跑真实库。

## 1. 环境

- 新 venv：`envs/rl_omnisafe`
- Python 3.10.22
- omnisafe 0.5.0
- torch 2.8.0+cpu
- gymnasium 0.28.1 / safety-gymnasium 0.4.1 / mujoco 2.3.0
- numpy 1.26.4（pandas 2.0.3 需要 <2）
- `torch.cuda.is_available() == False`；`CUDA_VISIBLE_DEVICES=""`

## 2. 运行

```bash
cd experiments/rl_algorithms/smoke_omnisafe_ppolag
CUDA_VISIBLE_DEVICES="" MUJOCO_GL=osmesa OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 \
  ../../../envs/rl_omnisafe/bin/omnisafe train --algo PPOLag \
  --env-id SafetyPointGoal1-v0 --total-steps 40000 --device cpu \
  --vector-env-nums 1 --torch-threads 2 \
  --log-dir /tmp/opencode/omnisafe_smoke40
```

日志：`run_40k.log`。

## 3. 结果

| epoch | EpRet | EpCost | EpLen | λ | Value/reward | Value/cost | FPS |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | -0.147 | 77.65 | 1000 | 0.036 | 0.0218 | -0.1332 | 292.5 |
| 1 | -0.009 | 64.10 | 1000 | 0.070 | 0.00663 | -0.00697 | 308.0 |

- 40k steps / 2 epochs，CPU **133 s**，约 **308 FPS**。
- PPOLag actor/reward critic/cost critic/λ 更新链路正常；λ 从 .036 升到 .070，EpCost 77.65→64.10。
- 2 epochs 远未收敛：EpRet 仍为负、EpCost 很高；**只证明链路，不作性能/安全结论**。
- 安全环境是 SafetyPointGoal1-v0（Safety-Gymnasium/MuJoCo），不是 CARLA/IVFC。

## 4. 坑

1. CLI 用 **`--env-id`**，不是 `--env_id`；下划线会报 “No such option”。
2. `--log-dir .` 会被 `custom_cfgs_to_dict` 当 float 解析，报 `could not convert string to float: './train'`；必须用**绝对路径**（且不要以 `.` 开头）。
3. 默认 `steps_per_epoch=20000`；`--total-steps 2048` 会 `epochs=0`、`progress.csv` 为空、只保存 `epoch-0.pt`。要至少 40k 才有 2 个 epoch。
4. `numpy 2.2.6` 与 pandas 2.0.3 二进制不兼容（`numpy.dtype size changed`）；pin **numpy 1.26.4**。
5. MuJoCo 无渲染时仍建议 `MUJOCO_GL=osmesa`；不要开 `--render`。
6. 2 epochs/40k 不是算法对比；不要拿 EpRet/EpCost 排序 PPOLag/CPO/PID-Lag。

## 5. 结论

1. **真实 OmniSafe 0.5.0 PPOLag CPU 链路可用**：SafetyPointGoal1-v0 40k/2 epochs、~308 FPS。
2. 它验证了 cost critic + λ 更新的工程链路；与本地手写 PPOLag 互相印证。
3. 仍不是 CARLA/IVFC：观测/动作/成本定义不同；真实闭环要自建 wrapper 并重测。
4. 安全算法选择仍以本地 mock 的 cost critic/Lagrangian 实验为准；OmniSafe 只作参考实现。
5. 全程 CPU、未接 CARLA、未占 GPU。
