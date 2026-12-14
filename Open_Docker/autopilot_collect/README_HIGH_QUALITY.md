# Phase 2：72 个高质量 case 批量采集

`collect_high_quality.sh` 是 Phase 2 的**批量采集编排脚本**：按
`autopilot_collect/high_quality_cases.tsv`（72 行）逐 case 采集，输出到各自独立目录。
本文件与脚本均为新增；**不改任何既有文件、不启动仿真、不连工作站、不改官方 SDK /
协议 / 镜像**。官方指标拿不到就写 `null`，不伪造。

## 1. 前置条件

| 项 | 要求 |
|---|---|
| 工作目录 | `/home/husky/IdeaProjects/ivfc2026/Open_Docker` |
| 环境镜像 | `autocar-environment:autopilot-jpeg-v1`（已由 `build_jpeg.sh` 构建；`CAMERAS=all`，`DUMP_RAW=1`，`DUMP_CAMERAS=1`，原生 1600×900 JPEG q85 + raw npz 写在镜像 ENV 里，**运行时不可注入**） |
| 算法镜像 | `myteam/model:sft-collect-v1`（`controller.py --mode single` 必需） |
| 工具 | `python3`、`flock`（util-linux）、`docker`、`df`/`du`/`find` |
| 磁盘 | 输出根目录需在大盘（见第 8 节容量估算，整批可能数百 GB ~ 1 TB） |
| 验证集 | `Open_Docker/tools/autopilot_validation_set.json` 必须存在；脚本离线核对零重叠 |

脚本**不构建镜像**（镜像缺失时直接报错退出）；不使用 `collect.sh`，因为后者强制校验
镜像 ENV 为 `front/0/0`，与本批镜像 `all/1/1` 不符。脚本直接调用
`controller.py --mode single`，输出结构与 `collect_full.sh` 完全一致。

## 2. 采样策略与验证集隔离

- 清单来源：`high_quality_cases.tsv`（配套 `high_quality_cases.json` 记录生成规则），
  四类各 18 个，共 72 个：
  - `unprotected_left_turn` 18（S1，无保护左转 / 路口交互）
  - `cut_in_merge` 18（S2 为主，另有 3 个 S3 标为该类的切人/汇入 case）
  - `traffic_light` 18（**S6 代理**：官方目录无字面 traffic_light case，
    S6 `scene6_destination_unavailable` 只保证自车下一盏绿灯，非红灯违规/响应挑战）
  - `weather_lighting_challenge` 18（S3/S4/S5 的暴雨、雾、黄昏、阴天等）
- 过滤按 TSV 的 `category` 列（不是 `scene` 列）：`CATEGORY=cut_in_merge` 会同时包含
  那 3 个 S3 case。`path` 列只作审计元数据，实际选 case 仍用 `controller.py --case <case_id>`。
- **零重叠**：生成计划时脚本读取固定验证集的 20 个 case_id，与清单核对；发现任何重叠
  立即 `exit 2`，不启动仿真。已离线核对：72 个 case 与验证集交集为空。
- 固定验证集本身不改动；训练数据只来自本清单。

## 3. 快速开始

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker

# 1) 只打印计划：不创建目录、不调用 docker、不启动仿真（零写盘）
DRY_RUN=1 bash autopilot_collect/collect_high_quality.sh

# 2) 冒烟：先跑 2 个 case 验证链路（CATEGORY 可换成任一类）
MAX_CASES=2 CATEGORY=unprotected_left_turn \
  bash autopilot_collect/collect_high_quality.sh

# 3) 正式批：72 个 case，单 case 超时 20 分钟，整批墙钟预算 8 小时
TOTAL_TIMEOUT=28800 TIMEOUT=1200 \
  bash autopilot_collect/collect_high_quality.sh

# 4) 边采边提特征（原始 raw/ 与 cameras/ 仍完整保留）
STREAM_PREPROCESS=1 STRIDE=10 \
  bash autopilot_collect/collect_high_quality.sh
```

每次运行默认新建 `autopilot_collect/runs/high-quality-<时间戳>/`；目录已存在时直接报错，
不会覆盖已有数据。

### systemd 长任务（推荐）

只给出单元内容（本任务**不创建服务文件**），由有权限的人写入
`/etc/systemd/system/` 后 `systemctl daemon-reload && systemctl start ivfc-hq-collect`：

```ini
[Unit]
Description=IVFC Phase 2 high-quality 72-case collection
After=docker.service
Requires=docker.service

[Service]
Type=oneshot
WorkingDirectory=/home/husky/IdeaProjects/ivfc2026/Open_Docker
Environment=MAX_CASES=72
Environment=CATEGORY=all
Environment=TIMEOUT=1200
Environment=TOTAL_TIMEOUT=28800
Environment=STREAM_PREPROCESS=0
Environment=VIEW=none
ExecStart=/bin/bash /home/husky/IdeaProjects/ivfc2026/Open_Docker/autopilot_collect/collect_high_quality.sh
StandardOutput=journal
StandardError=journal
```

`flock -n` 保证重复触发不会并发跑仿真（抢不到锁时退出码 3）；进度同时写入
`progress.log` 和 journald（`journalctl -u ivfc-hq-collect -f`）。

## 4. 环境变量

| 变量 | 默认 | 说明 |
|---|---|---|
| `MAX_CASES` | `72` | 本批最多跑几个 case（**不是** controller 的 `--max-cases`；过滤后取前 N 个） |
| `CATEGORY` | `all` | `all` 或四类之一，按 TSV 的 `category` 列过滤 |
| `TIMEOUT` | `1200` | 单 case `controller.py --timeout`（秒） |
| `TOTAL_TIMEOUT` | `0` | 整批墙钟预算（秒），0=不限；只在 case 之间检查，超限的剩余 case 记为 `skipped:total_timeout` |
| `DRY_RUN` | `0` | `1`=只打印计划与命令，不写盘/不连 docker/不跑仿真 |
| `STREAM_PREPROCESS` | `0` | `1`=每 case 完成后调用 `preprocess_stream.sh` 提特征 |
| `STRIDE` | `10` | 透传给流式预处理的抽帧步长（20Hz → 2Hz） |
| `VIEW` | `none` | 录像视角；批量建议 `none`（开录像会额外占大量磁盘） |
| `ENV_IMAGE` / `AGENT_IMAGE` | `autocar-environment:autopilot-jpeg-v1` / `myteam/model:sft-collect-v1` | 环境 / 算法镜像 tag |
| `CASES_TSV` / `VALIDATION_SET` | 清单与验证集默认路径 | 离线核对用 |
| `EXTRA_ARGS` | 空 | 追加给 controller.py，如 `--no-open-browser --agent-gpu none`；不能注入容器 env |
| `PREPROCESS` | `autopilot_collect/preprocess_stream.sh` | 流式特征脚本路径 |
| `OUT_ROOT` | `autopilot_collect/runs/high-quality-<时间戳>` | 输出根目录，必须不存在；相对路径按调用时目录解析 |
| `PYTHON` | `python3` | 解释器 |

## 5. 单 case 执行流程

```
python3 -u controller.py --environment-image <ENV_IMAGE> --agent-image <AGENT_IMAGE> \
  --mode single --case <case_id> --skip-check --view <VIEW> --timeout <TIMEOUT> \
  --step-timeout 120 --output <OUT_ROOT>/<NNN>_<case_id> [EXTRA_ARGS]
```

- 每个 case 一个全新的输出目录 + 同名 `.log`，互不干扰。
- 失败（controller 退出码非 0，或缺少/空的 `expert.jsonl`）写入 `failed_cases.tsv`，
  **继续下一个 case**，不中断整批；失败 case 的原始目录保留供排查。
- 帧数取 `.../evaluation/case/autopilot/expert.jsonl` 行数（找不到时兜底搜索），
  同时统计 `raw/*.npz`、`cameras/**/*.jpg` 数量与目录字节数。
- 结束汇总：总帧数、磁盘占用（含 `df` 剩余空间）、各类别成功/失败/跳过数与帧数、
  `summary.tsv`。退出码：全部成功为 0；有失败或无成功为 1；参数/镜像/重叠问题为 2；
  锁冲突为 3。

## 6. 输出结构

```
OUT_ROOT/
├── case_plan.tsv          # 计划：idx/case_id/scene/level/town/category/tags/path
├── progress.log           # 进度 + 最终汇总（systemd journald 同步）
├── results.tsv            # 逐 case：状态/帧数/npz/jpg/字节/目录/日志/特征状态
├── failed_cases.tsv       # 失败与跳过 case，含原因、退出码、日志路径
├── summary.tsv            # 各类别 + TOTAL 的 case 数、帧数、字节
├── 001_S1-0003/           # controller.py 的独立 session 目录（原始数据）
├── 001_S1-0003.log        # 该 case 完整 stdout/stderr
└── features/001_S1-0003/  # 仅 STREAM_PREPROCESS=1 时存在（.pt + index.jsonl）
```

## 7. 流式提特征（不删原始数据）

`STREAM_PREPROCESS=1` 时，每个 case 采集完成且 `expert.jsonl` 非空后调用：

```
EXPERT_JSONL=<case>/evaluation/case/autopilot/expert.jsonl \
OUT_DIR=<OUT_ROOT>/features/<NNN>_<case_id> STRIDE=<STRIDE> \
bash autopilot_collect/preprocess_stream.sh
```

- 特征写在 `features/` 独立目录，**不碰** `raw/`、`cameras/`、`expert.jsonl`。
- 预处理失败只记 `feature_status=failed:<rc>` 并 WARN，整批继续。
- **Phase 2 的“提完特征删原始”逻辑尚未实现、也未执行**：本脚本保证数据不丢；
  后续删除需另加闸门（PASS + 索引/特征数一致）后再单独做。

## 8. 预期数据量

单 case 帧数：**几百 ~ 几千帧**（参考 `S1-0001`：455 帧）。整批按
`72 × (300~1000) ≈ 2.2万 ~ 7.2万帧` 估算：

| 项 | 估算 |
|---|---|
| 原始 raw + JPEG | 参考实测 455 帧 ≈ 6.24 GiB（≈14 MB/帧：npz 为主 + 6V JPEG）；整批约 **0.3 ~ 1 TB**（若平均 455 帧，约 450 GiB） |
| 轻量特征（stride=10） | 每个窗口 `.pt` ≈ 3 MiB；整批约 **6 ~ 20 GiB**，约为原始的 2%（`preprocess_stream.sh` 的瘦身比参考值 49.5×） |
| 目录条数 | 每 case 每帧 1 个 npz + 6 个 jpg，整批约十几万 ~ 数十万个小文件 |

**先 `df -h` 确认 `OUT_ROOT` 所在盘余量**；容量不足时用
`OUT_ROOT=/home/husky/IdeaProjects/ivfc2026/...` 指向大盘，或调小 `MAX_CASES`
分批跑（不同 `OUT_ROOT` 互不覆盖），并把 `STREAM_PREPROCESS=1` 打开以便后续瘦身。
`VIEW=none` 是批量默认值；开 `VIEW=front/both` 会额外产生录像帧，不建议整批使用。

## 9. 边界与排错

- 本次只编写脚本与文档；**未运行任何仿真**，因此没有官方驾驶指标可填，官方指标一律 `null`。
- `找不到环境镜像 ...`：先 `bash autopilot_collect/build_jpeg.sh`（只构建，不跑仿真）。
- `输出根目录已存在`：换 `OUT_ROOT` 或确认旧数据无用后再处理；脚本不会自动删除。
- `另一个实例正在运行`：上一次批处理未完成，`flock` 正常保护；不要强删锁文件。
- `清单与固定验证集重叠`：立即停止，检查 `CASES_TSV` / `VALIDATION_SET` 是否被改过。
- 某 case `failed:*` / `no_expert`：看对应 `.log` 与 `results.tsv`；原始数据目录保留。
- 工作站共享：本脚本只写自己新建的 `OUT_ROOT` 与锁文件，不 pkill、不动其他容器、不写
  他人目录；所有输出都在授权路径 `/home/husky/IdeaProjects/ivfc2026/` 内。
