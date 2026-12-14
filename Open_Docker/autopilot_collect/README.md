# IVFC Autopilot 数据采集（派生环境镜像 + 批量 runner）

本机专用的**离线数据采集**工具链：拿官方环境镜像 `competition-environment:public-v1`
派生一个只替换 `remote_agent.py` 的镜像，用它配合算法镜像
`myteam/model:sft-collect-v1` 批量跑场景，产出 SFT 原始日志。

**官方镜像本体不动**，所有新增文件只在 `Open_Docker/autopilot_collect/`。
本目录的脚本只构建镜像 / 调用 `controller.py`，不会重建 CARLA，也不会修改
`sdk/`、`controller.py`、`running/` 等现有文件。

## 文件

| 文件 | 作用 |
| --- | --- |
| `Dockerfile` | `FROM competition-environment:public-v1`，覆盖 `remote_agent.py`，写死 `IVFC_AUTOPILOT_*` ENV |
| `build.sh` | 构建派生镜像 `autocar-environment:autopilot-collect-v1`，打印镜像 ID / 大小；**不会启动仿真** |
| `collect.sh` | 批量采集 runner，调用 `controller.py --mode sequence` |
| `remote_agent.py` | 由另一个子代理提供的完整替换版（env 变量 `IVFC_AUTOPILOT_COLLECT=1` 门控）；运行 build 前必须放好 |

## 关键结论：env 透传（务必先读）

已检查 `Open_Docker/sdk/host.py` 与 `Open_Docker/controller.py`：

1. `controller.py` 没有 `--env` 参数；`sdk.host`（`host.py`）也没有。
2. `host.py` 创建**算法容器**时只透传一份白名单：
   `IVFC_BACKEND`、`IVFC_MODEL_ENDPOINT`、`IVFC_MODEL_TIMEOUT`、
   `IVFC_MODEL_PERIOD_STEPS`、`IVFC_FRONT_OBSTACLE_DISTANCE`、
   `IVFC_EMERGENCY_BRAKE_DISTANCE`、`IVFC_FRONT_CORRIDOR_HALF_WIDTH`、
   `IVFC_LIGHT_ENDPOINT`、`IVFC_LIGHT_TIMEOUT` —— **不含任何 `IVFC_AUTOPILOT_*`**。
3. `host.py` 创建**环境容器**（即跑 `remote_agent.py` 的容器）时只传 4 个固定变量：
   `AGENT_ENDPOINT`、`STEP_TIMEOUT_S`、`AGENT_STARTUP_TIMEOUT_S`、`RECORD_VIEW`。
   **没有通用 env 透传，也没有 `-e` 让用户追加。**
4. `controller.py` 还会把环境镜像 pin 成 image ID（`args.environment_image = info['image_id']`），
   所以运行时连“换个 tag 改变 ENV”这条路也没有。

**结论：`IVFC_AUTOPILOT_*` 只能在 Dockerfile 里用 `ENV` 写死。**
`docker create` 时未覆盖的变量会继承镜像 ENV，因此 `IVFC_AUTOPILOT_COLLECT=1` 等
确实能在环境容器内读到。要改取值：编辑 `autopilot_collect/Dockerfile` 的 `ENV` 行，
再跑 `build.sh` 生成新 tag（或修改 `ENV_IMAGE` 指向新 tag）。

`collect.sh` 仍接受 `CAMERAS` / `DUMP_RAW` / `DUMP_CAMERAS`，但它们只是**校验项**：
默认值必须与 Dockerfile 里写死的 `front / 0 / 0` 一致，否则脚本报错退出，
避免“以为开了 dump 其实没开”。确认接受镜像内默认值可设 `ALLOW_BAKED_ENV_MISMATCH=1`。

另一个易错点：`build.sh` 的构建上下文是 `Open_Docker/`（`-f autopilot_collect/Dockerfile .`），
Docker 的 `COPY` 源路径相对上下文根目录解析，所以 Dockerfile 里写的是
`COPY autopilot_collect/remote_agent.py ...`，而不是裸 `remote_agent.py`。

## 构建

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker

# 0) 确认 autopilot_collect/remote_agent.py 已由补丁子代理写好
ls -l autopilot_collect/remote_agent.py

# 1) 只构建镜像，不跑仿真
bash autopilot_collect/build.sh
```

`build.sh` 等价于：

```bash
cd Open_Docker
docker build --network=host \
  -f autopilot_collect/Dockerfile \
  -t autocar-environment:autopilot-collect-v1 .
```

输出示例：`Image ID: sha256:...` 与 `Image size: 30.6x GiB`。
官方 tag `competition-environment:public-v1` 不会被覆盖或删除。

## 单 case 短测（先跑这个）

`controller.py` 要求 `--output` 是**不存在的新目录**；默认 `OUT_DIR` 带时间戳，
所以重复运行不会冲突。

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker

CASE_ID=S1-0001 MAX_CASES=1 TIMEOUT=600 VIEW=none \
  bash autopilot_collect/collect.sh
```

先看 `session.json` 里 `status=completed`、`cases[0].driving_status=passed`，
以及 `0001-S1-0001/report.json` 的 `status`，再放量。

## 批量采集

`--mode sequence` 从 `CASE_ID` 开始按环境目录顺序往下跑，`--max-cases` 控制轮数
（这两个参数在 `controller.py` 中已确认可用：`parser()` 注册，`run_controller()`
里 `choose_next(..., 'sequence')` 自动取下一场，`index >= max_cases` 时停止）。

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker

CASE_ID=S1-0001 MAX_CASES=8 TIMEOUT=900 VIEW=none \
  OUT_DIR=/home/husky/IdeaProjects/ivfc2026/Open_Docker/autopilot_collect/runs/batch-S1 \
  bash autopilot_collect/collect.sh
```

实际执行的命令（脚本会原样打印）：

```bash
python3 -u controller.py \
  --environment-image autocar-environment:autopilot-collect-v1 \
  --agent-image myteam/model:sft-collect-v1 \
  --mode sequence --case "$CASE_ID" --max-cases "$MAX_CASES" \
  --skip-check --view "$VIEW" --timeout "$TIMEOUT" \
  --step-timeout 120 --output "$OUT_DIR"
```

### 可配置项

| 变量 | 默认 | 说明 |
| --- | --- | --- |
| `CASE_ID` | `S1-0001` | 起始场景，必须在环境目录里 |
| `MAX_CASES` | `1` | 最多跑几场；从 `CASE_ID` 起顺序取 |
| `TIMEOUT` | `600` | 单场 `docker wait` 超时（秒） |
| `OUT_DIR` | `autopilot_collect/runs/$(date +%Y%m%dT%H%M%S)` | 必须是不存在的新目录；相对路径按调用时工作目录解析 |
| `VIEW` | `none` | `none` / `front` / `topdown` / `both` |
| `PYTHON` | `python3` | 可指向 `/home/husky/anaconda3/envs/ivfc2026/bin/python`（转换脚本要 numpy） |
| `ENV_IMAGE` | `autocar-environment:autopilot-collect-v1` | 派生镜像 tag |
| `AGENT_IMAGE` | `myteam/model:sft-collect-v1` | 算法镜像 tag |
| `CAMERAS` / `DUMP_RAW` / `DUMP_CAMERAS` | `front` / `0` / `0` | 仅校验，运行时不可注入；见上文结论 |
| `EXTRA_ARGS` | 空 | 追加给 `controller.py` 的参数，如 `--no-open-browser --agent-gpu none --continue-on-error`。**不能传容器 env** |

## 输出目录结构

```
OUT_DIR/
├── session.json                     # 会话总览：环境镜像 ID、mode、每场状态
├── 0001-S1-0001/
│   ├── report.json                  # 单场总报告（status / driving / cleanup）
│   ├── agent.log / environment.log  # 容器日志（cleanup 时导出）
│   ├── *_state.json                 # 容器最终状态
│   ├── evaluation/case/
│   │   ├── summary.json             # 驾驶结果（passed / task_failed ...）
│   │   ├── published_navigation.json
│   │   ├── controls.jsonl
│   │   ├── environment.json / visualizations.json
│   │   └── front_frames/            # 仅 VIEW != none 时存在
│   └── algorithm_output/
│       └── agent_events.jsonl       # SFT 样本的主输入
├── 0002-...
└── 0001-S1-0001.log                  # 该轮子进程完整输出
```

采集结束后 `collect.sh` 会打印后续离线转换命令：

```bash
cd Open_Docker
python sdk/examples/ivfc_agent/tools/collect_sft.py \
  "$OUT_DIR" --out "$OUT_DIR/sft_samples.jsonl"
python tools/convert_collect_sft.py \
  "$OUT_DIR/sft_samples.jsonl" -o "$OUT_DIR/automot_sft.jsonl"
```

`collect_sft.py` 也支持 `--stride 2`、`--case` 等，详见
`docs/SFT_DATA_PIPELINE.md`。若用了算内 dump，可加 `--dump-labels`。

## 磁盘估算

| 配置 | 每场量级 | 说明 |
| --- | --- | --- |
| 镜像 | ≈ 30.6 GB | 派生层只多一个 `remote_agent.py`，增量几乎可忽略 |
| `VIEW=none`、dump 关闭 | 几十 MB | `agent_events.jsonl` / `controls.jsonl` / 日志，20 Hz 文本 |
| `VIEW=front` | 再 + 数百 MB | 录像 PNG 帧，`both` 约翻倍 |
| `DUMP_RAW=1` 且全 6 路 | ≈ 0.7 GB/s | 6V BGRA 900×1600×4 ≈ 34.6 MB/帧 + LiDAR；20 Hz 全量，极易写爆磁盘 |

建议：先用 `VIEW=none` + dump 关闭跑通；确实需要原始大数组时只开 front、
限制帧数/采样间隔，并确认剩余磁盘远大于 `场数 × 时长 × 写入速率`。
`runs/` 已在本机数据盘之外的大目录时可用 `OUT_DIR` 指定到目标盘。

## 关闭 autopilot / 与官方提交流程隔离

- **关闭 autopilot**：不要使用本派生镜像，直接用官方
  `--environment-image competition-environment:public-v1`（不注入任何
  `IVFC_AUTOPILOT_*`）。本目录的 `Dockerfile` 才会写 `IVFC_AUTOPILOT_COLLECT=1`；
  官方镜像里没有这个变量，补丁版 `remote_agent.py` 也不会被 COPY 进去。
- **隔离**：派生镜像是独立 tag `autocar-environment:autopilot-collect-v1`，
  官方 tag 不改；输出全部落在 `autopilot_collect/runs/`（或指定的 `OUT_DIR`），
  不写 `Open_Docker/runs/`、`running/`、`data/`。
  `collect.sh` 调用的是现有 `controller.py`，不改 SDK、不改提交用的镜像/脚本。
  官方提交流程照旧用官方环境镜像和参赛算法镜像，与这里完全解耦。

## 排错

- `找不到环境镜像 ...`：先跑 `bash autopilot_collect/build.sh`。
- `缺少 autopilot_collect/remote_agent.py`：等补丁子代理写完文件再构建。
- `输出目录已存在`：换一个 `OUT_DIR`，或删掉旧目录（确认不需要后）。
- `Case not in selected environment`：换 `CASE_ID`，可用
  `python controller.py --environment-image autocar-environment:autopilot-collect-v1 --list-cases` 查看。
- `CAMERAS/DUMP_RAW/DUMP_CAMERAS ... 无法在运行时注入`：这是预期保护，改 Dockerfile ENV 并重构建。
