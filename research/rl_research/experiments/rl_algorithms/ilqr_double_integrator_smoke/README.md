# iLQR 2D double-integrator smoke（带障碍，4 初始轨迹，CPU）

**合成确定性最优控制 toy，不是约束 DDP/控制受限 iLQR 的精确求解器，不是 IVFC/CARLA。** 验证 iLQR 反向 Riccati/前向线搜索链路在非线性障碍代价+控制 clipping 下能显著降 cost。

## 1. 问题

- 状态 `x=[px,py,vx,vy]`，控制 `u=[ax,ay]∈[-1,1]`，dt=.1，N=60 步（6 s）：
  `p' = p + dt·v`，`v' = v + dt·a`（线性 double integrator）。
- 起点 `(0,0,0,0)`，目标 `(4,0,0,0)`；障碍中心 `(2,0.55)`、半径 `R=.8`。
- 代价：
  - running：`1.0·||p-goal_pos||² + 0.1·||v||² + 0.05·||u||² + 20·max(0, R-||p-obs||)²`；
  - terminal：`20·||x-goal||²`。
- iLQR：Gauss-Newton 障碍 Hessian（2W·unit·unit^T）、反向 Riccati `k_t,K_t`、前向线搜索 `α∈{1,.5,.25,.125,.0625}`、控制 clip 到 `±1`；`REG=.01`、最多 45 iter。
- 初始轨迹：零控制 + 3 个随机平滑初始控制（seeds 0/1/2）；记录 `J_init`、`J_final`、goal pos err、final speed、min obstacle dist、max |u|、finite。

## 2. 运行

```bash
cd /home/husky/IdeaProjects/ivfc2026/research/rl_research/experiments/rl_algorithms/ilqr_double_integrator_smoke
CUDA_VISIBLE_DEVICES="" \
  /home/husky/IdeaProjects/ivfc2026_data/envs/rl_research_envs/rl_smoke/bin/python run.py
```

日志：`run.log`。

## 3. 结果（4 runs）

| 初始控制 | J_init | J_final | iters | goal pos err | final speed | min_obs_dist | max\|u\| | finite |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| zero | 1280.00 | 271.90 | 45 | .0460 | .2059 | .6869 | 1.000 | True |
| seed 0 | 1457.39 | 271.90 | 45 | .0460 | .2059 | .6869 | 1.000 | True |
| seed 1 | 1310.97 | 271.90 | 45 | .0460 | .2059 | .6869 | 1.000 | True |
| seed 2 | 1014.99 | 271.90 | 45 | .0460 | .2059 | .6869 | 1.000 | True |

- 4 个初始轨迹都收敛到同一局部解：J **1280→271.90**（std 0），goal pos err .046；全部 finite；**0.74 s** CPU。
- 控制边界激活：`max|u|=1.0`；障碍软罚下 `min_obs_dist=.687 < R=.8`（有轻微穿透）；终点速度 `.206` 非零（terminal 权重只 20，未强制停稳）。
- 说明 iLQR 反向/前向链路可跑通；**软罚不保证硬避障，clip 也不是精确控制受限 DDP（boxQP）**。

## 4. 不是什么 / 坑

- 不是 DDP/iLQR 官方实现；没有精确 control-limited DDP、AL/iLQG 硬约束、稠密 QP、二阶 dynamics 导数（`f_xx,f_ux` 忽略，iLQR Gauss-Newton）；动态是线性 double integrator，非车辆动力学。
- 没有噪声/模型误差/延迟；没有学习 dynamics/reward；没有 r16/CARLA/GPU。
- 障碍只是软 penalty；若用于驾驶障碍/停止线/车道边界必须用约束/AL/boxQP + shield，并检查最小距离/终点速度/舒适性。
