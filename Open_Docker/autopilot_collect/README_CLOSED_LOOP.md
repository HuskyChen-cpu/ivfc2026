# IVFC AutoMoT 闭环部署与冒烟测试（本地 Agent + 工作站 remote 模型服务）

本目录只**新增**两个脚本与本文档，不改动 `sdk/`、`controller.py`、`third_party/` 或任何现有文件。
脚本均为**前台一次性（oneshot）**语义、带 `flock` 单实例串行，可直接被 systemd unit 调用。

| 文件 | 运行位置 | 作用 |
| --- | --- | --- |
| `/tmp/opencode/start_workstation_model.sh` | 本机 → ssh 到工作站 | GPU 独占检查 → 权重检查 → 后台拉起模型服务 → 探活回显 meta |
| `autopilot_collect/run_closed_loop.sh` | 本机 | 复用 `running/run.sh` 的 `workstation_automot` 模式，用 `myteam/model:remote-v3` 跑 controller 闭环并输出摘要 |
| `README_CLOSED_LOOP.md` | 本文档 | 启动顺序、env 清单、验收信号、排查与停止方法 |

## 0. 安全红线（每次执行前必须确认）

- 可写范围只有 `/home/husky/IdeaProjects/ivfc2026/` 与工作站 `/home/root1/桌面/autocar/`；
  工作站是公共的，**不得影响他人任务和数据**。
- 启动模型服务前必须用 `nvidia-smi --query-compute-apps` 确认 GPU 上**没有**他人计算进程；
  只要有任意 compute app，启动脚本即拒绝并报警，且绝不 kill 任何进程。
- PID 与日志只写到工作站授权目录
  `/home/root1/桌面/autocar/Open_Docker/remote_model_runtime/`。
- 不改官方 SDK 核心 / 协议 / 镜像；**官方指标拿不到写 `null`，不伪造**。
- 红灯刹停需要环境侧提供灯态；当前由安全层用 TTC / 前向走廊兜底。

## 1. 启动顺序（严格串行：先工作站服务，后本地 Agent）

### 1.0 前置（只读核查，不出网执行）

```bash
# 本机
docker image inspect myteam/model:remote-v3
bash -n /tmp/opencode/start_workstation_model.sh
bash -n autopilot_collect/run_closed_loop.sh
```

### 1.1 工作站：启动 remote 模型服务

在本机执行（脚本通过 ssh 到工作站；`IVFC_WORKSTATION_SSH` 按实际可用账号设置）：

```bash
IVFC_WORKSTATION_SSH=<user>@192.168.50.2 \
  bash /tmp/opencode/start_workstation_model.sh
```

脚本行为：

1. `flock` 单实例锁；已有本脚本拉起的服务时**幂等返回**，不重复启动。
2. `nvidia-smi --query-compute-apps=pid,used_gpu_memory,process_name`：
   有计算进程 → 打印进程列表 + 报警 + 退出码 3（不启动、不清理）。
3. 检查 50052 端口未被他人占用。
4. 检查 r5 权重齐全：
   `Open_Docker/sft_out_r5/final/{adapter_config.json,adapter_model.safetensors,bev_adapter.safetensors,sft_args.json}`。
5. `cd /home/root1/桌面/autocar/Open_Docker`，设置离线与 `PYTHONPATH` env，
   `nohup python -u sdk/examples/remote_model_service.py` 后台运行；
   PID / 日志写入 `remote_model_runtime/remote_model_50052.{pid,log}`。
6. 轮询 `GET /health` 最长 180 秒（可 `IVFC_HEALTH_TIMEOUT` 覆盖），打印 health 与
   `weights_source`；不为 `lora+bev_adapter` 即报警退出。

systemd oneshot 示例：

```ini
[Unit]
Description=IVFC remote model service (workstation, via ssh)
After=network-online.target

[Service]
Type=oneshot
RemainAfterExit=no
Environment=IVFC_WORKSTATION_SSH=<user>@192.168.50.2
ExecStart=/usr/bin/bash /tmp/opencode/start_workstation_model.sh
```

### 1.2 本机：启动闭环 Agent（单 case 冒烟）

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker
bash autopilot_collect/run_closed_loop.sh            # 默认 S1-0001 / none
bash autopilot_collect/run_closed_loop.sh S3-0001 both   # 位置参数：CASE_ID VIEW
```

脚本通过 `env MODEL_SOURCE=workstation_automot ... bash running/run.sh` 拉起
`controller.py`（镜像默认 `myteam/model:remote-v3`）。输出目录为
`autopilot_collect/closed_loop_runs/<时间戳>-<CASE_ID>/`，每次独立、不覆盖。

systemd oneshot 示例：

```ini
[Unit]
Description=IVFC closed-loop smoke (remote model)
After=network-online.target

[Service]
Type=oneshot
WorkingDirectory=/home/husky/IdeaProjects/ivfc2026/Open_Docker
ExecStart=/usr/bin/bash autopilot_collect/run_closed_loop.sh S1-0001 none
```

## 2. env 清单

### 2.1 工作站模型服务（`start_workstation_model.sh` 内部设置）

| 变量 | 值 | 说明 |
| --- | --- | --- |
| `IVFC_DEVICE` | `cuda:0` | 推理卡 |
| `IVFC_MODEL_PORT` | `50052` | `/health`、`/infer` 端口 |
| `IVFC_LORA_ADAPTER_DIR` | `.../Open_Docker/sft_out_r5/final` | AE attention LoRA rank16，`adapter_model.safetensors` 15MB |
| `IVFC_BEV_ADAPTER_PATH` | `.../final/bev_adapter.safetensors` | 6ch BEV backbone，213MB |
| `AUTOMOT_SRC` | `.../Open_Docker/third_party/AutoMoT-release` | 可用 `IVFC_WS_AUTOMOT_SRC` 覆盖 |
| `AUTOMOT_MODEL_PATH` | `$AUTOMOT_SRC/Automot/checkpoints` | 可用 `IVFC_WS_AUTOMOT_MODEL_PATH` 覆盖 |
| `QWEN3VL_PATH` | `$AUTOMOT_MODEL_PATH` | 可用 `IVFC_WS_QWEN3VL_PATH` 覆盖 |
| `HF_HUB_OFFLINE` / `TRANSFORMERS_OFFLINE` | `1` | 强制离线，不联网下载 |
| `PYTHONPATH` | `sdk/examples/carla_stub` : `Automot/mot` : `sdk/examples` | 按工作站实际布局可用 `IVFC_WS_PYTHON` 指定解释器 |

权重 env 一旦设置而加载失败，服务端**直接退出**，不降级跑 base 模型。

### 2.2 本地 Agent（`run_closed_loop.sh` 注入）

| 变量 | 值 | 说明 |
| --- | --- | --- |
| `IVFC_BACKEND` | `remote` | 走工作站模型服务 |
| `IVFC_MODEL_ENDPOINT` | `http://192.168.50.2:50052/infer` | 可用环境变量覆盖 |
| `IVFC_MODEL_TIMEOUT` | `60` | 单步远端超时 |
| `IVFC_MODEL_PERIOD_STEPS` | `4` | 模型调用周期（步） |
| `IVFC_CAMERA_IDS` | `front,front_right,rear_right,rear,rear_left,front_left` | 6V 全开 |
| `IVFC_BEV_MODE` | `6ch` | 实时构造 6ch BEV（不是 1ch 降级） |
| `IVFC_BEV_ENCODER_DIR` | `/app/automot_src/Automot/mot/modeling/bev_encoder` | 容器内 BEV encoder 路径 |
| `IVFC_SAFETY_LAYER` | `1` | 启用 TTC / 前向走廊硬约束 |
| `IVFC_HISTORY_STRIDE` | `10` | 0.5s 历史窗口，与训练范式对齐 |
| `AGENT_IMAGE` | `myteam/model:remote-v3` | 可被调用方 env 覆盖 |
| `MODEL_SOURCE` | `workstation_automot` | 由脚本强制设置，走 config.sh 推荐配置 |

> **env 透传注意**：当前 `sdk/host.py` 对算法容器只透传固定白名单
> （`IVFC_BACKEND` / `IVFC_MODEL_ENDPOINT` / `IVFC_MODEL_TIMEOUT` /
> `IVFC_MODEL_PERIOD_STEPS` 等）。`IVFC_CAMERA_IDS`、`IVFC_BEV_MODE`、
> `IVFC_SAFETY_LAYER`、`IVFC_BEV_ENCODER_DIR` 需要由 `remote-v3` 镜像的
> Dockerfile `ENV` 内置（或在部署版 host.py 白名单中补充）。脚本会在检测到
> host.py 未包含这些 key 时打印告警；**是否真正生效以验收信号为准**，
> 不能仅凭本机 export 判断。

## 3. 验收信号（冒烟通过判据）

1. **工作站启动日志**：`[service] weights_source = lora+bev_adapter`，
   `/health` 返回 `"ok":true, "weights_source":"lora+bev_adapter"`。
2. **Agent 控制台日志**（`closed_loop_runs/.../agent.log`）：
   `step=... source=... bev=ivfc_bev_live ...`；
   JSONL（`algorithm_output/agent_events.jsonl`）`bev_source=ivfc_bev_live`。
   出现 `ivfc_bev_pt` / `lidar_bev` 说明未走实时 6ch，不算通过。
3. **`/infer` meta**（服务端 infer 日志）：`bev_shape=[6,256,256]`、
   `weights_source=lora+bev_adapter`。
4. **控制合法**：`evaluation/case/controls.jsonl` 的 `requested_control`
   恰含 5 字段 `throttle / brake / steer / reverse / hand_brake`；
   摘要中 `5字段控制 : 合法（invalid=0）`。
5. **闭环结果**：`driving.status`（来自 `report.json:driving.status`）可读；
   摘要中的 `步数 / fps / 安全层介入次数` 有实际值。
   `安全层介入次数` 来自 `agent_events.jsonl` 中 `type=safety_layer` 且
   `applied=true` 的事件计数（无专事件时退回 step 遥测 `safety_source`）。
6. 拿不到的指标一律打印 `null`（例如服务不可达时 `weights_source=null`），
   **不得伪造**。`driving.status=null` 且 report 缺失时不能判定为通过。

脚本结束后会打印如下摘要，并写入 `closed_loop_summary.json`：

```
========== 闭环冒烟摘要 ==========
case_id        : S1-0001
driving.status : passed
步数            : 455
fps            : 20.0
bev_source     : ivfc_bev_live
weights_source : lora+bev_adapter
安全层介入次数  : 3
5字段控制       : 合法（invalid=0）
report         : .../0001-S1-0001/report.json
输出目录        : .../closed_loop_runs/<时间戳>-S1-0001
controller rc  : 0
==================================
```

## 4. 失败排查

| 现象 | 可能原因 | 处理 |
| --- | --- | --- |
| `rc=3` + `GPU 上有计算进程` | 工作站有他人任务 | **放弃本次启动**；不要 kill 任何进程，等对方结束后重试 |
| ssh `Permission denied` | 账号/密钥不可用 | 用 `IVFC_WORKSTATION_SSH=<可用账号>@192.168.50.2` 重试 |
| `权重文件缺失或为空` | r5 final 目录不完整 | 核对 4 个文件是否在 `sft_out_r5/final/`；不要伪造权重 |
| `端口 50052 已被占用` | 他人或其他旧服务占用 | 不抢占；确认归属后再决定 |
| 服务进程提前退出 | adapter 加载失败 / conda 环境缺依赖 | 看 `remote_model_runtime/remote_model_50052.log` 最后 30 行 |
| `weights_source=base` 或非预期 | 权重 env 未生效 / 加载被跳过 | 脚本已报警退出；核对 `IVFC_LORA_ADAPTER_DIR` 与 `IVFC_BEV_ADAPTER_PATH` |
| `/health` 超时 | 13GB 权重加载慢 / 端口不通 | 加大 `IVFC_HEALTH_TIMEOUT`；检查工作站防火墙/路由 |
| `bev_source=lidar_bev` / `ivfc_bev_pt` | 6V 相机未全开 / Reset 内参缺失 / BEV encoder 路径不对 / env 未透传 | 对照 §2.2 的透传注意，确认镜像 ENV；查 `agent_events.jsonl` 的 reset 事件 |
| `source=rule` / 后端不可用 | Agent 侧远端后端初始化失败 | 查 `agent.log`；确认 endpoint 可达、镜像含 remote_backend |
| 红灯未停 | 环境未提供灯态 | 当前只用 TTC/走廊兜底，属已知限制；不要伪造灯态 |
| 摘要字段为 `null` | 对应产物不存在 | 按上表找源文件；不以 `null` 充作通过 |

## 5. 如何停止服务（只停自己的 PID）

**只**使用启动脚本写入的 PID 文件，且先核对进程命令行，绝不按进程名批量 kill：

```bash
# 在本机 ssh 到工作站执行（<user> 同启动时的账号）
ssh <user>@192.168.50.2 'bash -s' <<'EOF'
PID_FILE=/home/root1/桌面/autocar/Open_Docker/remote_model_runtime/remote_model_50052.pid
PID="$(tr -cd "0-9" < "$PID_FILE" 2>/dev/null || true)"
if [[ -z "$PID" ]] || ! kill -0 "$PID" 2>/dev/null; then
  echo "PID 文件无效或进程已退出：$PID_FILE"; exit 0
fi
CMDLINE="$(tr "\0" " " < /proc/$PID/cmdline 2>/dev/null || true)"
case "$CMDLINE" in
  *remote_model_service.py*) kill -TERM "$PID"; echo "已停止自己的服务 PID=$PID" ;;
  *) echo "PID=$PID 不是本脚本服务（$CMDLINE），拒绝停止"; exit 3 ;;
esac
EOF
```

本地闭环脚本若需中途停止，向 `run_closed_loop.sh` 进程发 `SIGTERM`，其 trap 会把
`SIGTERM` 转给 controller，由 controller 只清理本次 session 的容器/网络
（见 `running/run.sh` 的 `cleanup_session`），不触碰其他仿真。

## 6. 备注

- 两个脚本均通过 `bash -n` 语法检查；准备阶段**未**启动服务、未启动仿真、未连接工作站。
- 首次实跑建议顺序：工作站服务就绪 → `VIEW=none` 单 case 冒烟 → 再考虑批量/录像。
