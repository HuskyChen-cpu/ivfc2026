# IVFC2026 连接 / 联调交接文档（Agent Handoff）

> **用途：给接手的 agent 快速了解本机/工作站连接、官方协议约束、文件位置与禁止事项。**
>
> 本文为指令式交接说明，接手者必须遵守以下全部约束。文中路径均为绝对路径；不确定或文档未写明的信息写 `null`，不得臆造。
> 范围边界：不分析闭环测试结果，不触碰 r13 训练相关代码；只读优先，任何写操作、进程操作、训练/仿真启动都必须先获得用户明确许可。

---

## 0. 红线：绝不触碰 / 必须先问（接手者逐条遵守）

- **绝不停止既有服务**：不得停止 8765 / 8766 预览相关服务，不得停止他人训练、仿真或任何非本次任务启动的进程。
- **sudo 必须先告知用户**：每次使用 sudo 前先向用户说明目的并等待许可；工作站 sudo 密码由用户此前提供，禁止写入本文或任何交付物（值：`null`）。
- **绝不抢占 / 终止他人进程**：GPU 或模型服务启动前必须先用只读命令确认无他人计算进程；发现占用立即放弃本次启动，不 kill、不降速。
- **根目录禁止放大文件**：工作站根盘紧张；数据集、权重、录像、大日志一律放数据盘或授权目录，不得写入根目录。
- **官方 case / route 不准伪造**：`--case` 必须取自官方 `--list-cases`；路线必须使用官方 `start_end` / `dense` 及 world/GPS 配对序列；观测、灯态、指标拿不到一律写 `null` + warning，禁止编造。
- **不得越出授权目录**：可写范围仅 `/home/husky/IdeaProjects/ivfc2026/`（本机）与 `/home/root1/桌面/autocar/`（工作站）；工作站其他环境、数据、网络、驱动、conda、systemd、Docker 配置一律不动，跨目录读写必须先问用户。
- **不得改动官方资产**：官方环境镜像、场景、SDK 协议不改；派生镜像只在本机 `FROM` 官方镜像，官方 tag 不覆盖。
- **系统级操作必须先问**：`modprobe` / `rmmod`、`ip` 写操作、`ethtool -G/-s`、`sysctl -w`、systemd 服务修改、USB/网络配置等一律先获用户批准；参考 `/home/husky/IdeaProjects/ivfc2026/Open_Docker/docs/USB_LINK.md` 第 7 节。
- **输出目录必须不存在**：`--output` 必须是新目录，绝不覆盖历史结果。
- **不要批量清理**：禁止 `docker rm -f competition-test-*` 一把梭、禁止 `pkill` 兜底；只清理本次 session 报告中记录的容器 / 网络 / PID，并先核对命令行。

---

## 1. 官方连接规范（必须遵守）

### 1.1 调用方向与生命周期

- 宿主机 `controller.py` 调度**环境容器**（CARLA、场景、传感器、评测）与**算法容器**（SDK 服务 + 参赛算法）；环境主动调用算法，**算法禁止直连 CARLA 端口**。
- 算法入口为可无参数构造的 `Agent` 类，实现 `reset(request)` / `run_step(request)` / `close()`；顺序固定 **Reset → 多次 Step → Close**，同一服务进程必须支持连续多回合。
- 仿真步长、算法请求间隔、实体传感器采样周期均为 `0.05 s`（20 Hz）；Step 默认墙钟超时 **30 s**。
- 驾驶测试前先做接口自检：**2 个回合 × 每回合 Reset + 6 次 Step + Close = 12 步**；自检后重启算法进程再进入真实场景。
- gRPC 服务名 `competition.v2.Agent`，RPC 路径 `/competition.v2.Agent/Reset`、`/Step`、`/Close`。消息布局：4 字节大端 JSON 头长度 + UTF-8 JSON 头 + NumPy 连续二进制数组；单消息上限 256 MiB，由 SDK 完成封装/解码。

### 1.2 Reset / Step 关键字段

| 阶段 | 字段 | 必须遵守的要点 |
|---|---|---|
| Reset | `api_version` / `sensor_profile` / `sensor_configuration_id` | `"2"` / `"fixed-rig-v1"` / 固定传感器配置 SHA-256；不符报 `Fixed sensor configuration mismatch` |
| Reset | `episode_id`、`simulation_dt`、`sensors`、`map`、`navigation`、`task`、`history`、`coordinates` | `simulation_dt=0.05`；`task` 用 `request.get('task')` 读取；`history` 配置为 `{'max_frames':2,'order':'oldest_to_newest','warmup':'partial'}` |
| Step | `episode_id`、`frame_id`、`simulation_time`、`sensors`、`history`、`history_requested`、`history_available`、`task` | SDK 校验回合 ID 一致、帧号严格递增；`history_requested=2`，`history_available` 回合初按 0→1→2 增长 |
| 单项观测 | `data`、`frame_id`、`timestamp`、`valid` | 必须同时读 `valid` 和来源时间以处理延迟/无效帧 |

- 地图：`map.content` 为 UTF-8 OpenDRIVE XML。
- 路线：`navigation.routes` 同时提供 `start_end`（2 点）与 `dense`（>2 点），每类含 `world`（`x,y,z,yaw,command`）与 `gps`（`lat,lon,z,command`），**默认 `dense`**；schema 为 `competition.route_variants.v1`。

### 1.3 控制字段

`run_step()` 必须返回**恰好**五个字段：

- `throttle ∈ [0,1]`、`brake ∈ [0,1]`、`steer ∈ [-1,1]`：普通 Python `int`/`float`、有限值；`np.clip()` 结果必须显式转 Python 标量。
- `reverse`、`hand_brake`：Python `bool`。
- SDK 自动补应答 `episode_id` / `frame_id`；异常路径返回制动控制，不让 Step 抛异常。

### 1.4 传感器字段

| SDK ID | 数据 | 内容 |
|---|---|---|
| `front`、`rear`、`front_left`、`front_right`、`rear_left`、`rear_right` | `uint8[900,1600,4]` | BGRA 图像（RGB 需 `[:,:,[2,1,0]]` 并 `.copy()`） |
| `radar_front`、`radar_front_left`、`radar_front_right`、`radar_rear_left`、`radar_rear_right` | `float32[N,4]` | depth(m)、altitude(rad)、azimuth(rad)、velocity(m/s) |
| `lidar` | `float32[N,4]` | x、y、z（m）、intensity |
| `gps` | `float64[3]` | latitude、longitude（度）、altitude（m） |
| `imu` | `float64[7]` | ax、ay、az（m/s²）、gx、gy、gz（rad/s）、compass（rad） |
| `speed` | 长度 1 数值数组 | 车速，m/s |

共 14 个实体传感器 + 1 项车速状态 = 15 项；必须处理 `N=0` 的点云/雷达数组。

### 1.5 端口、容器别名与只读约束

- **50051**：算法容器 SDK gRPC 监听 `0.0.0.0:50051`；环境容器经内部 Docker 网络别名 **`agent`** 访问 `agent:50051`；环境容器别名 **`environment`**。每场独立网络 `competition-test-<随机10位>`，默认 `--internal` 禁外网。
- **50052**：**非官方协议端口**，为本机/工作站自建远端模型 HTTP 推理服务（`IVFC_MODEL_ENDPOINT=http://192.168.50.2:50052/infer`，探活 `/health`）；`IVFC_BACKEND=remote` 时 `host.py` 不加 `--internal`。不要与 50051 混淆。
- 算法容器约束：`--read-only`（根文件系统只读）、`--tmpfs /tmp:rw,size=4g`、`--shm-size 1g`、`HOME=/tmp`、`PYTHONDONTWRITEBYTECODE=1`、`CARLA_OUTPUT_DIR=/output`；`/output` 挂载到案例目录 `algorithm_output/`（权限 1777）。Dockerfile **不得声明 VOLUME**；镜像平台须 `linux/amd64`。
- 写入规则：缓存/临时文件写 `/tmp`，保留结果写 `/output`；自检容器同样只读（`/tmp:size=2g`、`user 1000:1000`）。

---

## 2. 本机 / 工作站联调命令模式（接手者照此执行）

### 2.1 标准流程（先查询、再自检、最后场景）

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker
python3 controller.py --list-cases
python3 controller.py --show-interface
docker build -f sdk/examples/Dockerfile -t myteam/model:v1 .
python3 controller.py --agent-image myteam/model:v1 --agent-gpu none --check-only
python3 controller.py \
  --environment-image competition-environment:public-v1 \
  --agent-image myteam/model:v1 \
  --case S1-0001 --view both --sim-gpu 0 --agent-gpu 0
```

- 权限足够时可省略 `sudo`；不足时统一在命令前加 `sudo`，全文保持一致。**工作站每次 sudo 前先告知用户。**

### 2.2 `controller.py` 常用参数（默认值）

| 参数 | 默认 | 说明 |
|---|---|---|
| `--environment-image` | `competition-environment:public-v1` | 本地环境镜像名/ID（Controller 会 pin 成 image ID） |
| `--agent-image` | 测试必填 | 算法镜像名/ID；查询类命令不需要 |
| `--case` | 所选环境第一例 | 必须取自公开场景目录 |
| `--mode` | `single` | `single` / `sequence` / `interactive` |
| `--max-cases` | `0` | 本次最多场数；0 表示运行至模式结束条件 |
| `--sim-gpu` / `--agent-gpu` | `0` / `0` | 仿真 / 算法 GPU 编号；CPU 算法填 `none` |
| `--agent-cpus` / `--agent-memory` | `16` / `20g` | 算法容器 CPU / 内存上限 |
| `--timeout` / `--startup-timeout` / `--step-timeout` | `3600` / `180` / `30` | 单例墙钟 / 服务就绪 / 单步 Step 超时（秒，实际时间，非仿真步长） |
| `--view` | `none` | `none` / `front` / `topdown` / `both` |
| `--preview-port` / `--no-open-browser` | `0` / 关 | 本机预览端口（0 自动分配）/ 只打印地址不自动打开浏览器 |
| `--check-only` | 关 | 只做接口自检，不跑驾驶场景 |
| `--skip-check` | 关 | **本地扩展参数**（官方手册参数表未列）：跳过 SDK 自检 |
| `--continue-on-error` | 关 | 案例失败且资源已清理时继续后续场景 |
| `--output` | 自动生成 | 必须是不存在的新目录 |
| `--list-cases` / `--show-interface` / `--dry-run` | 关 | 查询类命令 |
| `--use-existing-images` | 关 | 兼容旧命令，本入口只用已有镜像 |
| `--agent-host` / `--agent-delay` | `None` / `0.0` | **本地扩展**：远端 Agent IP / 每步转发前节流秒数 |

### 2.3 `--check-only` 与 `--skip-check`（不要混用）

- `--check-only`：环境镜像启动 `sdk.check_client` 做合成自检（2 回合 × 6 Step + Close），不启动 CARLA 环境容器；报告为 `kind=synthetic_interface_only`、`driving.status=not_run`，属正常结果。**先自检通过，再谈驾驶。**
- `--skip-check`：**完全不跑**自检容器，直接进真实场景；仅用于"接口已单独验证过"的本地分布式调试或批量采集，不能用来掩盖接口问题。
- 两者同时给出 → 跳过自检后因 `--check-only` 提前结束，得到无检查的 `not_run` 会话，通常无意义，禁止这样用。

### 2.4 `--view` 与 `RECORD_VIEW`

`--view` 是唯一用户入口；**没有独立 `RECORD_VIEW` 命令行参数**，它是内部派生变量：

1. `controller.py` 将 `--view` 传给 `sdk.host`，生成本机预览视角（`none`→空，`both`→`front+topdown`），启动本机 `127.0.0.1` 预览（约 5 Hz，来自录像 PNG）。
2. `sdk/host.py` 写入 `report.json.record_view=<view>`，并在环境容器注入 `-e RECORD_VIEW=<view>`；`remote_agent.py` 校验其只能是 `none/front/topdown/both`，据此落盘 `front`/`topdown` 帧。
3. 场景结束后按视角生成 `front.gif` / `topdown.gif`；状态 `completed` 但所选视角无有效 gif 帧会标记 `recording_failed`。
4. 批量/离线场景设 `--view none` 省磁盘；远程无桌面机器不要用别的机器的 `127.0.0.1` 访问预览。

### 2.5 分布式调试

`--agent-host <IP>` 时不启动参赛镜像，改由 `tcp_proxy.py` 创建仍别名 `agent`、监听 50051 的透明代理转发到远端 Agent（`UPSTREAM_PORT=50051`），协议不变；配合 `--agent-delay` 节流。该模式网络不加 `--internal`。

---

## 3. 注意事项清单（逐项核对）

- **输出目录必须不存在**：`mkdir(exist_ok=False)`；`--output` 换新目录，绝不覆盖历史。默认 `runs/controller-时间-随机编号/`。
- **`No module named sdk`**：`controller.py` 与 `sdk/` 必须同级，层级为 `Open_Docker/sdk/server.py`，不是 `Open_Docker/sdk/sdk/server.py`；在根目录执行命令。
- **X11 / DISPLAY**：VAD 开发容器用 `--net=host -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix --privileged --gpus all`；正式算法容器不需要 DISPLAY，CARLA 渲染在环境容器，预览是本机 HTTP。GPU 须支持图形/Vulkan。
- **sudo**：权限不足才加，全文统一；工作站 sudo 前必须先告知用户。
- **端口**：50051 官方容器内 gRPC；50052 自建远端模型服务；预览端口由 `--preview-port` 控制，`running/` 默认 8765；**不要停止 8765/8766**。
- **容器网络别名**：算法容器（或调试代理）别名 `agent`，环境容器别名 `environment`；每场独立 `competition-test-*` 网络。算法不得直连 CARLA。`cleanup_ok=false` 时先清理再跑下一场；`Ctrl+C` 后等保存与清理完成。
- **官方 case / route 校验**：`--case` 必须从 `--list-cases` 选，否则 `Case not in selected environment`；路线用官方 `start_end`/`dense` 与 world/GPS 配对序列，禁止编造；Reset 核对 `sensor_configuration_id`（SHA-256），须用配套 SDK。
- **history 帧数不匹配**：官方最多 **2 帧**历史；训练窗口可能需要 31 帧（如 `1+3×10`，stride=10）。前约 15 步凑不齐时只用真实不同帧，必要时以最旧帧近似，**禁止重复填同一帧伪造间隔**；用 `history_degraded=true` / `history_indices` 记录降级。按 `valid`/`timestamp` 处理 S7/S8/S9 类故障注入。
- **只读文件系统**：缓存/编译产物写 `/tmp`，保留输出写 `/output`；不要运行时改 `/root` 下源码或权重；Dockerfile 不写 `VOLUME`。
- **镜像与依赖**：`linux/amd64`；官方最小依赖 `grpcio>=1.60,<2`、`numpy>=1.23,<2`；VAD 示例涉及 NumPy 1.23.5 + 定制 mmcv 声明同步，不要照搬版本号或用通用 mmcv 覆盖定制包。
- **env 不能运行时注入**：`sdk/host.py` 对算法容器只透传固定白名单，环境容器只固定传 `AGENT_ENDPOINT/STEP_TIMEOUT_S/AGENT_STARTUP_TIMEOUT_S/RECORD_VIEW`；`IVFC_AUTOPILOT_*` 等只能写入派生镜像 `ENV` 后重建。Controller 会把环境镜像 pin 成 image ID。
- **GPU / 资源**：启动前 `nvidia-smi` 确认空闲；单卡 sim/agent 都用 0 并预留显存，双卡常用 sim=0/agent=1；CPU 算法 `--agent-gpu none`。不抢他人进程；OOM/退出 137 先看实际内存显存，`--agent-memory` 只是上限。
- **结果判读**：`report.status=completed` 仅代表工作流完成；驾驶成败看 `report.driving.status` 与 `evaluation/case/summary.json`；`agent_error`/`infrastructure_error`/超时/OOM 不是有效驾驶评估。录像仅在对应 `--view` 且有有效帧时生成。
- **大文件磁盘**：原始 dump 极易写满盘（6 路 BGRA 全量约 0.7 GB/s），用 `OUT_DIR` 指向大盘；工作站根盘紧，不放大数据。

---

## 4. 文件位置索引（绝对路径 + 一句话作用）

| 绝对路径 | 作用 |
|---|---|
| `/home/husky/IdeaProjects/ivfc2026/docs/参赛者手册v2.0.zh-CN.md` | 官方协议主文档：Reset/Step 字段、传感器格式、控制量、导航任务、Controller 用法与排错。 |
| `/home/husky/IdeaProjects/ivfc2026/docs/CARLA仿真平台联调指南.zh-CN.md` | 完整命令行参数表、Harbor 拉取、运行模式、预览与结果目录说明。 |
| `/home/husky/IdeaProjects/ivfc2026/docs/carla_vehicle_README_CN.md` | 标准测试车与传感器安装位姿、内外参说明。 |
| `/home/husky/IdeaProjects/ivfc2026/docs/比赛docker准备教程/README.md` | VAD 接入 SDK 的实操记录（自检命令、输出目录必须不存在等坑）。 |
| `/home/husky/IdeaProjects/ivfc2026/docs/比赛docker准备教程/deployment/VAD算法接入与参赛教程.md` | VAD 适配教程：ENTRYPOINT、网络别名 `agent`、常见问题与打包提交。 |
| `/home/husky/IdeaProjects/ivfc2026/docs/比赛docker准备教程/deployment/VAD-SDK接入逐步记录.md` | 目标机复现、导入迁移包、场景测试与提交回执流程。 |
| `/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/examples/ivfc_agent/README.md` | 本地驾驶 Agent 框架：环境变量、history stride、降级策略、镜像构建与测试命令。 |
| `/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/examples/ivfc_agent/OFFICIAL_CONTRACT.md` | 逐条对照官方协议的合规表（生命周期/字段/控制/只读文件系统）。 |
| `/home/husky/IdeaProjects/ivfc2026/Open_Docker/controller.py` | Controller 主入口：参数定义、预览服务、向 `sdk.host` 透传 `--check-only`/`--skip-check`/`--view`。 |
| `/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/host.py` | 容器编排实现：网络别名、50051/RECORD_VIEW 注入、自检与清理流程。 |
| `/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/check_client.py` | 合成自检客户端：连接 `agent:50051`，2 回合 × 6 Step + Close 与五字段校验。 |
| `/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/fixed_sensors.py` | 固定传感器配置与 configuration_id 校验（Reset 匹配失败来源）。 |
| `/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/public_contract.py` | `validate_control` 等控制字段/数值范围校验。 |
| `/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/wire.py` | gRPC 消息头 + NumPy 数组编解码实现。 |
| `/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/examples/Dockerfile` | 官方最小算法镜像入口 `python -m sdk.server --agent /app/agent.py`。 |
| `/home/husky/IdeaProjects/ivfc2026/Open_Docker/autopilot_collect/README.md` | 派生采集镜像与批量 runner，说明 env 无法运行时注入与磁盘估算。 |
| `/home/husky/IdeaProjects/ivfc2026/Open_Docker/autopilot_collect/README_FULL.md` | 完整输入（raw npz + 相机 JPEG）采集配置与容量风险。 |
| `/home/husky/IdeaProjects/ivfc2026/Open_Docker/autopilot_collect/README_HIGH_QUALITY.md` | 72 case 批量采集、systemd 长任务与磁盘预算。 |
| `/home/husky/IdeaProjects/ivfc2026/Open_Docker/autopilot_collect/README_CLOSED_LOOP.md` | ssh 启动工作站 remote 模型服务、GPU 独占检查、50052 与"只停自己 PID"。 |
| `/home/husky/IdeaProjects/ivfc2026/Open_Docker/running/README.md` | 配置化一键运行：预览端口 8765、systemd 托管、`workstation_automot` 端点。 |
| `/home/husky/IdeaProjects/ivfc2026/Open_Docker/docs/USB_LINK.md` | 本机↔工作站 `192.168.50.2` 只读排查、SSH 复核命令与禁止操作清单。 |
| `/home/husky/IdeaProjects/ivfc2026/docs/REMOTE_SSH_CLOUDFLARE.md` | 出差远程 SSH（Cloudflare Tunnel）：公网入口、ssh_config、systemd 服务、排错与安全建议。 |
| `/home/husky/IdeaProjects/ivfc2026/docs/REMOTE_NETWORK_TEST.md` | 2026-12-12 远程链路实测：本机/工作站延迟、丢包、上下行、Cloudflare SSH 成功率与建议。 |
| `/home/husky/IdeaProjects/ivfc2026/docs/IVFC_PHASE_PLAN.md` | 授权目录硬约束、工作站服务清单与数据盘路径。 |
| `/home/husky/IdeaProjects/ivfc2026/backup_ws/BACKUP_MANIFEST.md` | 工作站备份源、本地备份目录与"源端未删改"说明。 |
| `null`（主树 `/home/husky/IdeaProjects/ivfc2026/Open_Docker/tools/closed_loop/README.md` 与 `setup_closed_loop_ws.sh` 不存在） | 备份副本：`/home/husky/IdeaProjects/ivfc2026/backup_ws/code/tools/closed_loop/README.md`（闭环配置与"不碰既有训练服务"）、`/home/husky/IdeaProjects/ivfc2026/backup_ws/code/tools/setup_closed_loop_ws.sh`（`plan` 只打印；`check`/`metrics` 只读）。 |

---

## 5. SSH 连接工作站与远程运行任务注意事项（必须遵守）

### 5.1 连接、目录与磁盘

- 工作站：`root1@192.168.50.2`；本机已可免密登录，使用：

```bash
ssh -o BatchMode=yes root1@192.168.50.2 '<命令>'
```

- 文档 `/home/husky/IdeaProjects/ivfc2026/Open_Docker/docs/USB_LINK.md` 记录过历史 `Permission denied (publickey,password)`；按当前用户上下文免密已可用，用 `-o BatchMode=yes` 避免卡在密码提示。
- 工作站代码根目录：`/home/root1/桌面/autocar/Open_Docker`。
- 数据集根目录：`/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/`（文档记载该 `tmp` 全局可写，无需改权限）。
- Docker 数据根在 1.8T 盘 `/media/root1/fa7919b0-.../docker`；完整 UUID 文档未记录（`null`），以工作站实际挂载为准。
- 工作站根盘紧张：数据集、权重、录像、大日志不得放根目录；输出指向数据盘或授权目录。
- 授权可写范围：`/home/husky/IdeaProjects/ivfc2026/`（本机）与 `/home/root1/桌面/autocar/`（工作站）；其余一律不动。

### 5.2 远程命令与长任务模式

```bash
# 单条远程操作
ssh -o BatchMode=yes root1@192.168.50.2 '命令'

# 多条远程操作
ssh -o BatchMode=yes root1@192.168.50.2 'bash -s' <<'EOF'
# 远程命令
EOF

# 长任务后台 + 日志（日志放 /tmp/opencode/）
nohup <命令> > /tmp/opencode/<任务名>.log 2>&1 &

# systemd 用户服务
systemctl --user daemon-reload
systemctl --user start <service>
systemctl --user status <service>
journalctl --user -u <service> -f
```

- 关掉 OpenCode 后 systemd 用户服务仍继续；工作站训练历史上也用 `nohup` 启动，PID 记在 `sft_train_r*.pid`。
- 日志常见位置：`/tmp/opencode/`（本机与工作站）、各任务自带日志（如 `remote_model_runtime/remote_model_50052.log`、`running/output/*.log`）。
- 结果/日志本地备份路径：`/home/husky/IdeaProjects/ivfc2026/backup_ws/`（含 `code/`、`weights/`、`data/`、`docs/`、`BACKUP_MANIFEST.md`）；备份是副本，源端未删改。

### 5.3 sudo 纪律、既有服务与 GPU 红线

- 每次 sudo 前必须先告知用户并等待许可；工作站 sudo 密码值 `null`，禁止明文记录。
- 不得停止既有服务（8765/8766、他人训练/仿真）；清理只针对本次 session 的容器/网络/PID，先核对命令行再发信号，禁止按进程名批量 `pkill`。
- GPU / 50052 服务启动前必须只读确认无他人计算进程且端口未被占用：

```bash
nvidia-smi --query-compute-apps=pid,used_gpu_memory,process_name
```

- 发现占用立即放弃本次启动，不 kill、不降速。
- 闭环类任务顺序：工作站模型服务 `/health` 正常且权重来源符合预期 → 本机 Agent（`--view none` 单 case 冒烟）→ 再考虑批量。拿不到的指标写 `null`，不伪造。

### 5.4 远程 SSH（Cloudflare Tunnel，出差用）

- 文档：`/home/husky/IdeaProjects/ivfc2026/docs/REMOTE_SSH_CLOUDFLARE.md`
- 连接：`ssh -F /home/husky/IdeaProjects/ivfc2026/tools/ssh_config ws-remote`
- 实测（2026-12-12，详见 `docs/REMOTE_NETWORK_TEST.md`）：
  - 恢复原配置后当前边缘 **HKG**，到 Cloudflare RTT 230–605ms、抖动大；
    工作站测速下行约 2.1Mbps、上行约 3.4Mbps；
  - Cloudflare SSH 3 次 2 成功、1 次 30s banner timeout；成功耗时 6.2 / 10.8s；
  - 1MB 下行 / 512KB 上行各只有 1/2 成功，有效吞吐约 0.065 / 0.035 MB/s；
  - HTTP/2+IPv4、QUIC+IPv4 都试过，比原配置更差；已恢复 `QUIC + auto`；
  - cloudflared 日志有 QUIC timeout、`network is unreachable`（IPv6 边缘）、
    隧道重连；这是 SSH 偶发超时的直接原因。
- 出差建议：
  1. **不要再切 HTTP/2/QUIC+IPv4**；保留原 `QUIC + auto`，单变量实验必须先备份；
  2. SSH 开 `ControlMaster`/`ControlPersist` + `ServerAliveInterval`，远程用 `tmux`；
  3. **传代码只传增量/diff**：`git` 或 `rsync -az --partial`；
     1MB 约 15s，10MB 约 2–3min；数据集/权重/视频不要走这条链路；
  4. 长期考虑香港/新加坡 VPS 或更近的 Tailscale DERP；
  5. 仅密钥登录 + Cloudflare Access，不分享 `ssh.shicaizaizao.me`。

### 5.5 来源说明

- IP、账号、免密方式、磁盘路径、sudo 纪律、8765/8766 与备份路径来自**用户提供的上下文**；文档依据为 `/home/husky/IdeaProjects/ivfc2026/Open_Docker/docs/USB_LINK.md`、`/home/husky/IdeaProjects/ivfc2026/docs/IVFC_PHASE_PLAN.md`、`/home/husky/IdeaProjects/ivfc2026/Open_Docker/autopilot_collect/README_CLOSED_LOOP.md`、`/home/husky/IdeaProjects/ivfc2026/Open_Docker/running/README.md`、`/home/husky/IdeaProjects/ivfc2026/backup_ws/BACKUP_MANIFEST.md`。
- 工作站 sudo 密码值、Docker 数据根完整 UUID、文档未写的具体服务端口归属：`null`。

---

## 6. 接手后第一步建议动作（只读优先，先确认再动手）

按顺序完成以下**只读**检查，再决定下一步；任何写操作、进程操作、训练/仿真启动先问用户。

```bash
# 1) 确认本机代码与关键文件在位
ls -l /home/husky/IdeaProjects/ivfc2026/Open_Docker/controller.py \
      /home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/server.py \
      /home/husky/IdeaProjects/ivfc2026/docs/AGENT_HANDOFF_CONNECTION.md

# 2) 确认本机 Docker / GPU / 镜像状态（只读）
docker info
docker images
nvidia-smi

# 3) 只读查询官方环境与场景/接口（不跑场景）
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker
python3 controller.py --list-cases
python3 controller.py --show-interface

# 4) 只读确认工作站连通与目录/磁盘（免密 BatchMode 避免卡密码）
ssh -o BatchMode=yes root1@192.168.50.2 'hostname; df -h /; df -h /media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets; ls -ld /home/root1/桌面/autocar/Open_Docker'

# 5) 只读确认工作站 GPU 是否被他人占用
ssh -o BatchMode=yes root1@192.168.50.2 'nvidia-smi --query-compute-apps=pid,used_gpu_memory,process_name'

# 6) 只读确认既有服务未被影响（不要停止它们）
systemctl --user status ivfc-check 2>/dev/null || true
```

- 检查点：`controller.py` 与 `sdk/` 同级；环境镜像与算法镜像标签/ID 与用户目标一致；工作站 GPU 无他人进程；磁盘余量满足任务需求；8765/8766 服务状态正常。
- 若发现异常（镜像缺失、GPU 被占、目录不存在、端口冲突），**先报告用户并等待指令**，不要自行修复、清理或重启服务。
- 确认无误后，再按用户批准的范围选择：接口自检（`--check-only`）或单场景冒烟；所有输出使用全新绝对路径目录。
