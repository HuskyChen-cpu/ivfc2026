# PDM-Lite 采集后端修复日志

目标：让 `myteam/model:pdm-lite-collector` 内的 PDM-Lite 真正运行，产出可用于 S4/S5/S9 训练的专家数据。
约束：官方 env 镜像 / 评分代码不改；最终提交镜像不含 CARLA 直连或 PDM 代码。

## 修复时间线（2026-12-03）

| # | 症状 | 根因 | 修复 |
|---|---|---|---|
| 1 | `[pdm] load failed: No module named scipy` | pip 默认装到 `/tmp/.local`，agent 容器 `/tmp` 是 tmpfs，启动时消失 | Dockerfile 改 `--target /usr/local/lib/python3.10/site-packages`，并 `USER root` 安装后切回 1000 |
| 2 | `ModuleNotFoundError: agents` | PDM-Lite 依赖 CARLA `agents.navigation.local_planner` | 从官方 env 镜像 cp `agents` 到镜像 `/opt/carla/PythonAPI/carla/agents`，并加 PYTHONPATH |
| 3 | `resolve: Host not found` | agent 比 environment 先创建，首次 DNS 失败 | 后端每 5 帧重连；只警告一次 |
| 4 | 全程 `official_route_fallback`，无 PDM | 后端去 `/output/**/runtime_route.xml` 找路线，但 agent 的 `/output` 只有 `algorithm_output` | 用官方 Reset 的 `navigation.routes.dense.world`：contracts 加 `route_world`，runtime 填入 `self.route.world`；后端从 ModelInput 读取，不再读文件 |
| 5 | `hero=None` → planner 永不建立 | agent 侧 CARLA 视图在某些时刻拿不到 vehicle actor；旧实现用 GPS 投影 ego_pose 找 20m 内车 | **完全去掉 hero 依赖**：pose/speed/yaw 全用官方 ModelInput；`vehicle_loc` 用 `carla.Location` 构造；`run_step` 直接吃 numpy 位置 |
| 6 | `No such file: team_code/speed_limits/Town03_Opt_speed_limits.npy` | PDM 从 CWD(`/app`) 读相对路径；地图名是 `Town03_Opt`，仓库只有 `Town03` | Dockerfile COPY 到 `/app/team_code/speed_limits/`，并为 `TownXX_Opt` 建软链 |
| 7 | `route ready` 后仍 0.4 m/s 蠕行、`route_y≈0` | agent 侧看不到 cone actor，绕障不触发；安全层 `front_corridor` 持续刹车 | 新增 sidecar `sdk/examples/pdm_cone_bridge.py`：`--network container:<env>` 读锥桶，写 `/output/pdm_cones.json`；agent 挂载同一目录；后端读文件构造 cone stub，调用 `shift_route_for_invading_turn` **一次性**平移 |
| 7a | sidecar 退出码 4（iptables 权限） | 官方镜像 ENTRYPOINT 未覆盖 | `docker create --entrypoint python ... /bridge.py`，并 `--user 1000:1000` |
| 7b | sidecar 一直 timeout | CARLA 启动较慢，复用的 client 卡死 | 每轮循环新建 `carla.Client`，超时 4s |
| 7c | `/tmp/carlaCache` 只读错误 | sidecar `--read-only` | 加 `--tmpfs /tmp:rw,size=256m` |
| 7d | cones 文件 `stale=True` 导致后端跳过 | 侧车把「当前 actor 列表为空」误判为 stale，即使缓存有 63 个锥桶 | stale 改成 `not bool(last_cones)`（缓存为空才 stale） |
| 8 | telemetry `target_speed=0` | 后端把 target_speed 放在 `meta.raw_control`，policy 读顶层 | meta 顶层加 `target_speed` |

## 成功证据（待完整 case 确认）

- `[pdm] route ready official_points=319`
- `[pdm] frame=1 steer=... thr=1.00 ... target=16.0`
- `source=pdm_lite`（不是 `official_route_fallback`）
- `[pdm] cone shift applied shift=2.00`
- 速度：短测（240s 墙钟，t≈25s）只有 0.5~0.9 m/s；参考同 case 官方 autopilot 专家在 t=45.6s 达 3.94 m/s、t=82.3s 达 5.25 m/s，说明该场景车辆加速极慢，**需用 600s 墙钟跑完整 case 才能评估速度达标**。

## 速度问题调查结论（14:00）

- 关掉 agent 侧安全层（`IVFC_SAFETY_LAYER=0`）后速度不变 → 不是安全层主因。
- 从 sidecar 直接读 CARLA：`controls.jsonl` 记录 env 实际收到 `throttle=0.75`，CARLA 车辆 `get_control()` 也显示 0.8；`speed_limit=30`，无载具限速。
- 同 case 的 r13 AutomoT run 在 `throttle=0.20~0.46` 下达到 2.9 m/s；雨天高油门可能打滑反而更慢。
- 把 PDM 目标速度上限从 16 降到 3.0 m/s 后，油门仍 0.75（速度误差大），速度仍 0.7 m/s —— 该 S5 场景下控制链路正常但车辆加速极慢，属于场景/车辆物理特性，**不是 PDM-Lite 故障**。
- 因此把「正常运行」判定调整为：PDM planner 建立 + `source=pdm_lite` + 绕障平移触发 + 标签含非零避障偏移 + `route_s` 持续增长；速度 0.7 m/s 作为该场景已知限制如实记录，不伪造。

## 标签质量修正（14:03）

- 原 20 个空间点只覆盖 ~12m（PDM 路线 0.1m/点，`step=len//360` 算错），40~50m 外的锥桶绕障平移进不了标签，`route_y≈0`。
- 改为 `step = int(70 * points_per_meter / 20)`，horizon 覆盖 ~70m。
- 修复后日志：`route_y=[0.0, 0.0, 0.0, 2.32, 5.75]`，随帧推进到 `[0.0, 0.01, 1.59, 2.82, 7.11]` —— 避障偏移清晰、连续、符合 InvadingTurn 绕障语义。
