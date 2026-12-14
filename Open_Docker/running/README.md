# ivfc2026 配置化一键测试（running/）

把“改脚本、改命令行、盯容器”变成“改一个配置文件 + 跑一条命令”。
本目录只做编排，**不修改** `controller.py`、`sdk/`、`ivfc_agent/`、镜像或 systemd 服务。

## 目录内容

| 文件 | 作用 |
| --- | --- |
| `config.sh` | 唯一需要改的配置文件（带中文注释，所有字段都支持环境变量覆盖） |
| `run.sh` | 一键执行：读配置 → 校验 → 设置镜像/环境变量 → 启动 controller → 可选按帧提前停止 → 打印摘要 |
| `stop.sh` | 只读列出 / 精确清理残留的 `competition-test-*` 容器与网络 |
| `output/` | 每次运行的 session 目录、controller 日志、摘要 JSON、短测日志 |

## 快速开始

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker

# 1) 改配置（常用字段见下表）
vim running/config.sh

# 2) 跑（前台运行；日志同时写到 running/output/<时间戳>-<case>.log）
bash running/run.sh

# 3) 临时用另一份配置 / 临时覆盖某个字段
CONFIG_FILE=/path/to/other-config.sh bash running/run.sh
CASE_ID=S9-0003 END_FRAME=0 bash running/run.sh
```

## 配置字段

| 字段 | 默认 | 含义 |
| --- | --- | --- |
| `CASE_ID` | `S1-0001` | 环境镜像公开目录中的场景 ID（必须是 `[A-Za-z0-9_-]+`） |
| `VIEW` | `none` | `none` / `front` / `topdown` / `both`；非 `none` 时录像并启动预览 |
| `AGENT_IMAGE` | `myteam/model:lightweight-v1` | Agent 镜像；若值等于 `AGENT_IMAGE_DEFAULT` 则跟随 `MODEL_SOURCE` 自动选镜像，改成别的值则用户值优先 |
| `MODEL_SOURCE` | `local_lightweight` | 模型来源，见下表 |
| `END_FRAME` | `0` | `0`=不按帧截断；`>0`=轮询 `controls.jsonl` 的 `frame_id`，到达即给 controller 发 TERM |
| `WALL_TIMEOUT` | `600` | 墙钟总超时（秒），同时作为 controller 的 `--timeout`；`run.sh` 自己也按它做看门狗 |
| `STEP_TIMEOUT` | `120` | SDK 单步通信超时（秒），传给 `--step-timeout` |
| `AGENT_CPUS` | `8` | Agent 容器 CPU 配额 |
| `AGENT_GPU` | `none` | Agent GPU 编号；CPU 算法用 `none` |
| `SIM_GPU` | `0` | CARLA 环境容器 GPU 编号 |
| `PREVIEW_PORT` | `8765` | 预览端口；`VIEW!=none` 时不可为 0，且必须未被占用 |
| `WORKSTATION_MODEL_ENDPOINT` | `http://192.168.50.2:50052/infer` | 仅 `workstation_automot` 使用的远端模型地址 |
| `EXTRA_ARGS` | `""` | 原样追加给 controller，如 `"--skip-check --agent-memory 12g"` |
| `PYTHON` | 空（自动探测） | 高级：指定 Python 解释器 |
| `POLL_INTERVAL` | `1` | 高级：`END_FRAME` 轮询间隔（秒，可小数） |
| `CLEANUP_WAIT` | `90` | 高级：发 TERM 后等待 controller 清理并保存 report 的最长时间 |

优先级：**调用方环境变量 > 编辑后的 config.sh > 模型来源推荐镜像**。
例如 `AGENT_IMAGE=myteam/model:remote-v3 bash running/run.sh` 会覆盖配置文件里的镜像。

## 三种 MODEL_SOURCE

| 来源 | 自动选用镜像 | 注入的环境变量 | 说明 |
| --- | --- | --- | --- |
| `local_lightweight` | `myteam/model:lightweight-v1` | 清空残留的 `IVFC_BACKEND` / `IVFC_MODEL_ENDPOINT` / `IVFC_MODEL_TIMEOUT` / `IVFC_MODEL_PERIOD_STEPS` | 本机 ONNX 轻量策略，不访问工作站；适合快速联调 |
| `workstation_automot` | `myteam/model:remote-v2` | `IVFC_BACKEND=remote`、`IVFC_MODEL_ENDPOINT=$WORKSTATION_MODEL_ENDPOINT`、`IVFC_MODEL_TIMEOUT=60`、`IVFC_MODEL_PERIOD_STEPS=4` | 本机 DrivingAgent + 工作站 AutoMoT；`host.py` 检测到 `remote` 后不加 `--internal`，容器才能访问工作站 |
| `local_rule` | `myteam/model:framework-v9` | `IVFC_BACKEND=rule` | 纯规则兜底，不依赖权重/远端服务 |

只要把 `AGENT_IMAGE` 改成其它值（或在命令行 export），上述自动选镜像就会被用户值覆盖，
但环境变量仍然按表中规则注入。

## 输出与停止语义

每次运行创建：

```
running/output/<时间戳>-<case>/                 # controller 的 --output（session.json、0001-<case>/...）
running/output/<时间戳>-<case>.log              # controller stdout/stderr
running/output/<时间戳>-<case>.summary.json     # 一行式结果摘要
```

`END_FRAME>0` 的语义是 **frame_id 到达阈值即停**，不是官方通过判定：

- 轮询文件：`output/<...>/0001-<case>/evaluation/case/controls.jsonl` 最后一行的 `frame_id`；
- 达到后向 controller 发 `SIGTERM`，controller → `sdk.host` → CARLA 环境容器按信号处理清理容器并保存 report；
- 因此 early stop 时 `session.status` 通常是 `cancelled`、`report.status` 可能是 `cancelled` 或 `failed`，
  `driving.status` 可能为空或 `infrastructure_error` —— 这都属预期；`report.json` 与 `controls.jsonl` 才是诊断依据；
- 轮询间隔默认 1s，实际停止帧可能比阈值多 1~2 帧；
- **重要**：`controls.jsonl` 里的 `frame_id` 是 CARLA 全局帧号，评估器有预热期，第一条记录通常不是 1
  （S1-0001 实测第一条是 75，另一轮见过 178）。所以 `END_FRAME=20` 不会在“第 20 条控制”处停，
  而是在评估器第一次写出记录（frame_id≥75）时立即触发；从 TERM 到容器清理完成还会多写若干帧。
  若想按“控制记录条数”停止，请先把 `END_FRAME` 设为该场景的首帧号 + 期望条数（例如 75+20=95）；
- `run.sh` 退出码：`0` = 达到 END_FRAME（或 END_FRAME=0 且自然完成），`3` = 未达到/异常，`2` = 参数或配置错误。

`END_FRAME=0` 时不主动停止，由场景自然结束或 `WALL_TIMEOUT` 触发 controller 的 `docker wait` 超时。

## 短测（≤30 帧、≤180s）

已有 `config.shorttest.sh` 示例；也可直接临时覆盖：

```bash
bash running/run.sh                          # 默认全量（END_FRAME=0）
CONFIG_FILE=running/config.shorttest.sh bash running/run.sh
CASE_ID=S1-0001 VIEW=none MODEL_SOURCE=local_lightweight \
  END_FRAME=20 WALL_TIMEOUT=120 EXTRA_ARGS=--skip-check bash running/run.sh
```

短测完成后看摘要和末行控制量：

```bash
cat running/output/*.summary.json | tail -40
tail -1 running/output/<时间戳>-S1-0001/0001-S1-0001/evaluation/case/controls.jsonl
```

## systemd 跑长任务（前台脚本由 systemd 托管）

脚本本身是前台阻塞的；长仿真用 user service 调用它，关掉 OpenCode 也不受影响。
把下面内容保存到 `~/.config/systemd/user/ivfc-long.service`：

```ini
[Unit]
Description=IVFC configured long run
After=docker.service

[Service]
Type=simple
WorkingDirectory=/home/husky/IdeaProjects/ivfc2026/Open_Docker
Environment=CONFIG_FILE=/home/husky/IdeaProjects/ivfc2026/Open_Docker/running/config.sh
ExecStart=/bin/bash /home/husky/IdeaProjects/ivfc2026/Open_Docker/running/run.sh
KillMode=mixed
TimeoutStopSec=150
StandardOutput=append:/home/husky/IdeaProjects/ivfc2026/Open_Docker/running/output/systemd.log
StandardError=append:/home/husky/IdeaProjects/ivfc2026/Open_Docker/running/output/systemd.err.log

[Install]
WantedBy=default.target
```

```bash
systemctl --user daemon-reload
systemctl --user start ivfc-long.service
systemctl --user status ivfc-long.service
journalctl --user -u ivfc-long.service -f
```

停止服务时 systemd 发 SIGTERM，`run.sh` 会转发给 controller 并等待清理；
若 `TimeoutStopSec` 到点仍未退出，再用 `running/stop.sh --session <输出目录>` 精确兜底。

## 残留清理

```bash
bash running/stop.sh                                  # 只读列出（安全）
bash running/stop.sh --session running/output/<时间戳>-<case>
bash running/stop.sh --network competition-test-1234abcd12
bash running/stop.sh --pid <controller PID>           # 校验 cmdline 后才发 TERM
I_KNOW_WHAT_I_AM_DOING=1 bash running/stop.sh --all   # 仅在你确认没有别人的仿真时用
```

`run.sh` 的兜底清理**只针对本次 session 的 report.json 里记录的容器/网络**，
不会 `docker rm -f competition-test-*` 一把梭，也不会 pkill 自己。

## 已知限制

- `END_FRAME` 轮询粒度 1s，停止帧可能略大于阈值；`frame_id` 由环境容器写入，早期文件尚未出现时帧号按 0 处理。
- 提前停止不会生成完整 GIF（GIF 在场景正常结束时生成）；需要录像请用 `END_FRAME=0` 并留足 `WALL_TIMEOUT`。
- `workstation_automot` 要求工作站 `192.168.50.2:50052` 可达；不可达时 Agent 会等 `IVFC_MODEL_TIMEOUT=60` 后才降级/报错。
- controller.py 要求 `--output` 目录不存在，所以 `run.sh` 只确定唯一路径，不预先创建目录。
- `EXTRA_ARGS` 按空白分词追加，不支持引号内的复杂转义；需要更精细的参数请直接改配置里的字段。
- 并发运行多个 `run.sh` 会共享同一份 `config.sh` 与默认预览端口；长任务请用 systemd 单实例串行执行。

## 短测实测记录（2026-11-29）

配置：`running/config.shorttest.sh`（S1-0001 / VIEW=none / local_lightweight /
END_FRAME=20 / WALL_TIMEOUT=120 / `--skip-check`）。

| 项 | 实测 |
| --- | --- |
| 触发停止时的 frame_id | 75（评估器首条记录，见上文的预热偏移说明） |
| 最终落盘 frame_id | 109（TERM 后 sdk.host 清理容器期间继续写入） |
| 控制记录数 | 35 条，throttle≈0.245、steer≈0.018（非零） |
| 耗时 / controller rc | 78s / 130（提前停止的正常返回码） |
| session / report | `cancelled` / `validation_failed`，driving=`infrastructure_error`（early stop 预期） |
| 容器清理 | `cleanup_ok=true`，本次网络 `competition-test-07f85c3318*` 已全部删除 |
| 产物 | `running/output/20261129T225700-S1-0001/`、`...summary.json`、`shorttest-2.console.log` |

注：`running/output/20261129T222234-S1-0001/` 是第一次尝试，被服务端重启中断（无 controls），
其残留容器已用 `stop.sh --network` 清理；以上成功结果是第二次运行。
