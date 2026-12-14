# 闭环策略参数搜索：修复与新搜索空间

## 1. Bug 与修复

`tools/rl_policy_search.py` 的 `SPACE` 中，`IVFC_MODEL_PERIOD_STEPS`（AE 推理周期，step）和
`IVFC_HISTORY_STRIDE`（历史帧采样步长，step）是**整数**参数，但 `sample_params()` 原先对所有维度
调用 `random.uniform()`，写出 `1.86`、`13.215` 这类浮点值；派生镜像的 `ENV` 把浮点写进容器后，
`config.py` 的 `_env_int()` 用 `int('1.86')` 解析失败并**静默回退默认值**。结果这两个维度看似在
搜索，实际一直没生效。工作站 `state.json`（trial=10）中 `best_params` 存的就是
`3.5465` / `13.215`，是这一 bug 的直接证据。

修复内容：

1. 用 `ParamSpec(lo, hi, default, kind)` 显式区分 `INT` / `FLOAT` 维度。
2. `sample_params()`：INT 维度用 `random.randint(lo, hi)`，精英扰动分支也先裁剪再 `int(round(v))`；
   FLOAT 维度保持浮点。
3. `normalize_params()`：兼容旧 `state.json`，补齐新增维度（缺失键用默认值）、丢弃已删维度，
   并把历史遗留的浮点整数值纠正为整数，避免 `KeyError` 和继续写出非法 ENV。
4. `env_literal()`：Dockerfile `ENV` 中 INT 写整数字符串，FLOAT 用 `%g`。
5. `sdk/examples/ivfc_agent/config.py`：在 `ControlSettings.from_env()` 中新增 8 个控制参数 env
   覆盖（未设置时保持原默认值）；`sdk/host.py`：把同名变量加入 agent 容器 env 白名单。

## 2. 搜索空间（20 维）

| 参数 | 范围 | 默认值 | 类型 | 范围来源 |
| --- | --- | --- | --- | --- |
| `IVFC_MAX_SPEED` | 3.0–12.0 | 8.0 | float | 原搜索空间（m/s） |
| `IVFC_TARGET_SPEED` | 2.0–8.0 | 4.5 | float | 原搜索空间（m/s） |
| `IVFC_MAX_THROTTLE` | 0.4–1.0 | 0.75 | float | 原搜索空间 |
| `IVFC_FRONT_OBSTACLE_DISTANCE` | 2.0–8.0 | 5.0 | float | 原搜索空间（m） |
| `IVFC_EMERGENCY_BRAKE_DISTANCE` | 0.8–3.0 | 2.5 | float | 原搜索空间（m） |
| `IVFC_FRONT_CORRIDOR_HALF_WIDTH` | 1.0–2.5 | 1.6 | float | 原搜索空间（m） |
| `IVFC_MODEL_PERIOD_STEPS` | 1–4 | 1 | **int** | 原搜索空间；step 数，必须整数 |
| `IVFC_HISTORY_STRIDE` | 5–15 | 10 | **int** | 原搜索空间；20Hz 下 5=0.25s / 10=0.5s |
| `IVFC_LOOKAHEAD_MIN` | 3.0–10.0 | 6.0 | float | 本地默认值；上限覆盖 TF++ 动态预瞄量级 |
| `IVFC_LOOKAHEAD_MAX` | 10.0–24.0 | 18.0 | float | 本地默认值附近 |
| `IVFC_LOOKAHEAD_GAIN` | 0.4–1.5 | 0.8 | float | 本地默认值；0.097 km/h 系数换算约 0.35 (m/s)⁻¹，区间覆盖 |
| `IVFC_STEER_KP` | 0.3–1.6 | 0.65 | float | 本地默认值；上限覆盖 TF++ 横向 1.25 |
| `IVFC_STEER_KI` | 0.0–0.8 | 0.02 | float | 本地默认值；上限覆盖 TF++ 横向 0.75 |
| `IVFC_STEER_KD` | 0.0–0.5 | 0.15 | float | 本地默认值；上限覆盖 TF++ 横向 0.3 |
| `IVFC_BRAKE_KP` | 0.3–1.5 | 0.80 | float | 本地默认值附近的 P 增益扫描 |
| `IVFC_SPEED_DEADBAND` | 0.05–0.8 | 0.35 | float | 本地默认值附近（m/s） |
| `IVFC_AUTOMOT_BRAKE_SPEED` | 0.1–1.0 | 0.4 | float | TF++ 公开值 `brake_speed=0.4` |
| `IVFC_AUTOMOT_BRAKE_RATIO` | 1.0–1.6 | 1.1 | float | TF++ 公开值 `brake_ratio=1.1` |
| `IVFC_DYNAMIC_LOOKAHEAD` | 0–1 | 0 | **int** | TF++ `d=0.097v+0.692`（km/h）；0=AutoMoT 原预瞄 |
| `IVFC_SAFETY_CREEP_RELEASE` | 0–1 | 1 | **int** | 静止障碍死锁蠕行；0=旧行为（永久刹停） |

说明：控制器中的 `steer`/`brake` 是归一化到 `[-1, 1]` / `[0, 1]` 的量，与 TF++ 论文中的物理量纲
不完全一致，因此范围取“本地默认值 + TF++ 公开数值”的并集，不做等比例换算假设。

## 3. 公开资料要点（来源：论文 / 代码阅读，非推测）

- **TF++ / TransFuser 控制器**：横向 PID `Kp=1.25, Ki=0.75, Kd=0.3`；纵向
  `Kp=5.0, Ki=0.5, Kd=1.0`；制动 `brake_speed=0.4`、`brake_ratio=1.1`；动态预瞄
  `d = 0.097·v + 0.692`（`v` 单位 km/h）用于选择轨迹 checkpoint。
- **AutoMoT 官方实现**：AE 输出 meta actions、6 个 temporal waypoints（间隔 0.5 s）与
  20 个 spatial route points；使用 4 帧历史、2Hz；UE 与 AE 异步运行。
- 上述数值均来自公开的论文/代码阅读记录，未据此臆测未公开的实现细节。
- 当前权重：`/app/weights/automot/`（已 md5 确认是 r13_merged），搜索不训练权重。

## 4. 架构改动（让参数真正生效 + 修掉刹死）

只读日志证据（S2-0066, trial=2）：`agent_events.jsonl` 中连续数百帧
`telemetry.reason='front_obstacle'`、`brake=1.00`、`speed≈0`，同时
`IVFC_SAFETY_LAYER=0`（基础镜像 ENV）使规则安全层的 `creep_release` 完全不起作用。

1. **`AutomotAgentBackend.control_pid`（`models/automot_agent_backend.py`）**
   - 原实现用 `|traj[1]-traj[0]|*2` 估计期望车速，首点抖动（实测 0.02~2.0 m）
     会把期望速度打到 0.1 m/s 以下，触发 `desired_speed < brake_speed` 永久刹车。
     改为与 `TrajectoryController` 共用 `estimate_traj_speed()`（6 点相邻间距中位数）。
   - `desired_speed` 现在受 `IVFC_MAX_SPEED` / `IVFC_TARGET_SPEED` 约束；
     油门受 `IVFC_MAX_THROTTLE` 约束。此前这些搜索维度对 `automot_agent` 后端
     **完全无效**（`policy.py` 优先使用后端 `direct_control`，绕过 `TrajectoryController`）。
   - 刹车判据改为：`(desired_speed <= brake_speed && speed > 0.10)` 或
     `(speed > desired_speed * ratio && speed - desired_speed > deadband)`。
     静止时不再因为 traj 首点异常而持续抱死；与 SafetyMonitor 的前向障碍刹车
     不再无意义叠加。`IVFC_DEBUG_AUTOMOT_BRAKE=1` 可打印刹车判据。
   - 横向 PID 支持 TF++ 动态预瞄 `IVFC_DYNAMIC_LOOKAHEAD=1`，
     用 `IVFC_LOOKAHEAD_MIN/MAX` 夹住；默认关闭，保持 AutoMoT 原公式。
   - 新增 `configure_control()`，由 `runtime.py` 在创建/复用后端后注入配置；
     未注入时（如独立 selftest）行为与旧版一致。

2. **`SafetyMonitor.safety.py`（静止死锁蠕行）**
   - `_front_obstacle_brake` 拆出 `_front_obstacle_info`，额外返回最近障碍距离。
   - 新增 `creep_release`（默认开）：静止超过 `creep_wait_s=2s`、障碍距离大于
     `creep_min_distance=0.7m` 时给 `creep_throttle=0.22`、松刹 `creep_duration_s=1s`，
     窗口内不被短暂提速打断。`IVFC_SAFETY_CREEP_RELEASE=0` 恢复旧行为。
   - 这修掉了 `stuck_reverse` 判据要求 `obstacle_brake < 1.0` 导致永久刹停的死锁。

3. **统一刹车诊断**：`IVFC_DEBUG_BRAKE_CONFLICT=1` 时，后端已刹车且安全层又覆盖
   会打印一次汇总（只记录，不改控制量），便于定位双重刹车。

4. **空间 route / temporal traj 对齐**：AutoMoT 20 个空间点间距约 1 m，控制器按
   弧长插值到 0.1 m 再取前视点；6 个 temporal 点按 0.5 s 间隔。两处现在共用
   同一个速度估计，动态预瞄使用 TF++ 公式换算后仍落在同一米制尺度上。

所有新开关默认保持原行为或仅修复死锁；Env 覆盖均在 `config.py`，白名单在 `sdk/host.py`。

## 5. 部署与镜像注意事项

- 工作站部署：scp `config.py`、`host.py`、`rl_policy_search.py` 以及上面改过的
  `controller.py`、`policy.py`、`safety.py`、`runtime.py`、
  `models/automot_agent_backend.py` 到 `/home/root1/桌面/autocar/Open_Docker/` 对应路径。
  不碰官方 SDK 协议文件、env 镜像、评分代码；Reset/Step 五字段契约不变。
- **无需重建 base 镜像**：`run_trial()` 每轮从 `/tmp/ivfc_rl_build` 构造派生镜像，
  现在会把上述已修改的 agent 文件 `COPY --chown=1000:1000` 覆盖进
  `/app/ivfc_agent/`，再追加 ENV。因此下一轮搜索即可用上新代码，且不会触碰
  当前正在运行的容器 / 自动唤醒任务 / PID 590025。
- 若最终提交需要把这些改动固化进 `myteam/model:automot-agent-port`，
  **等当前 case 结束后**由用户确认再执行：

```bash
# 工作站，仅覆盖 agent 代码，沿用镜像 ENV 与权重
cd /home/root1/桌面/autocar/Open_Docker
mkdir -p /tmp/ivfc_port_agent
cp sdk/examples/ivfc_agent/{config.py,controller.py,policy.py,safety.py,runtime.py} /tmp/ivfc_port_agent/
mkdir -p /tmp/ivfc_port_agent/models
cp sdk/examples/ivfc_agent/models/automot_agent_backend.py /tmp/ivfc_port_agent/models/
cat > /tmp/ivfc_port_agent/Dockerfile <<'EOF'
FROM myteam/model:automot-agent-port
COPY --chown=1000:1000 config.py controller.py policy.py safety.py runtime.py /app/ivfc_agent/
COPY --chown=1000:1000 models/automot_agent_backend.py /app/ivfc_agent/models/
EOF
docker build -f /tmp/ivfc_port_agent/Dockerfile -t myteam/model:automot-agent-port-new /tmp/ivfc_port_agent
# 确认无误且无搜索 case 在跑后：
docker tag myteam/model:automot-agent-port-new myteam/model:automot-agent-port
```
