# IVFC Autopilot「完整输入范式」单 case 采集（新派生镜像）

本目录新增一套**独立**的镜像与脚本，专门验证「完整输入」采集链路：同一帧同时落盘
**全部传感器数组的 npz** 和 **相机 JPEG**。所有新增文件只在
`Open_Docker/autopilot_collect/`，**不改任何现有文件**（包括原 `Dockerfile`、
原镜像 tag、`controller.py`、`sdk/`、`running/`、`data/`）。

> 本文只描述新增的 `Dockerfile.full` / `build_full.sh` / `collect_full.sh`。
> 批量采集、分层抽样与常规 SFT 转换请看同目录的 `README.md` / `COLLECT_PLAN.md`。

## 1. 与 v1 镜像的区别

| 项目 | 原 v1（不动） | 本「完整输入」镜像（新增） |
| --- | --- | --- |
| Dockerfile | `autopilot_collect/Dockerfile` | `autopilot_collect/Dockerfile.full` |
| tag | `autocar-environment:autopilot-collect-v1` | `autocar-environment:autopilot-full-v1` |
| base | `competition-environment:public-v1` | 同左（官方本体不动） |
| `remote_agent.py` | 同一份补丁文件 | 同一份补丁文件 |
| `IVFC_AUTOPILOT_COLLECT` | 1 | 1 |
| `IVFC_AUTOPILOT_BACKEND` | `basic_agent` | `basic_agent` |
| `IVFC_AUTOPILOT_CAMERAS` | `front` | `front`（可改 `all`） |
| `IVFC_AUTOPILOT_DUMP_RAW` | **0** | **1** |
| `IVFC_AUTOPILOT_DUMP_CAMERAS` | **0** | **1** |
| 每帧落盘 | 仅 `expert.jsonl` + 小 json | 额外 `raw/<frame>.npz` + `cameras/<id>/<frame>.jpg` |

**关键前提：`IVFC_AUTOPILOT_*` 无法运行时注入。** `sdk/host.py` 创建环境容器时只透传
`AGENT_ENDPOINT / STEP_TIMEOUT_S / AGENT_STARTUP_TIMEOUT_S / RECORD_VIEW`；`controller.py`
没有 `--env`，还会把环境镜像 pin 成 image ID。所以开关只能写进新镜像的 `ENV`。
构建上下文是 `Open_Docker/`（`-f autopilot_collect/Dockerfile.full .`），
Dockerfile 里的 `COPY` 源路径必须写 `autopilot_collect/remote_agent.py`。

落盘位置（每个 case 目录下）：

```
OUT_DIR/0001-<CASE_ID>/evaluation/case/autopilot/
├── expert.jsonl                # 每行一帧：control / ego / traj / target_point ...
├── manifest.json               # 帧数、设置、camera_ids
├── raw/<000000001>.npz         # np.savez_compressed，key = sensor id（含全部相机/LiDAR/radar/IMU...）
└── cameras/<id>/<000000001>.jpg# PIL RGB，quality=85；CAMERAS=front 时只有 front 目录
```

## 2. 三种配置怎么切换（raw / jpeg / both）

 env 只能写死在镜像里，因此**换配置 = 改 `Dockerfile.full` 的 ENV + 用一个新 tag 重建**；
绝不要覆盖已经在用的 tag。`build_full.sh` 支持 `TAG` 覆盖默认值，便于同时保留多份镜像。

```dockerfile
# A) 只落 npz（完整多传感器数组，不写 jpg）
ENV IVFC_AUTOPILOT_COLLECT=1 IVFC_AUTOPILOT_BACKEND=basic_agent \
    IVFC_AUTOPILOT_CAMERAS=front \
    IVFC_AUTOPILOT_DUMP_RAW=1 IVFC_AUTOPILOT_DUMP_CAMERAS=0

# B) 只落 JPEG（轻量、人眼可查，但没有 LiDAR/radar 原始数组）
ENV IVFC_AUTOPILOT_COLLECT=1 IVFC_AUTOPILOT_BACKEND=basic_agent \
    IVFC_AUTOPILOT_CAMERAS=front \
    IVFC_AUTOPILOT_DUMP_RAW=0 IVFC_AUTOPILOT_DUMP_CAMERAS=1

# C) 全开（当前 Dockerfile.full 的默认，完整输入范式）
ENV IVFC_AUTOPILOT_COLLECT=1 IVFC_AUTOPILOT_BACKEND=basic_agent \
    IVFC_AUTOPILOT_CAMERAS=front \
    IVFC_AUTOPILOT_DUMP_RAW=1 IVFC_AUTOPILOT_DUMP_CAMERAS=1
```

需要全部 6 路相机时，把 `IVFC_AUTOPILOT_CAMERAS` 从 `front` 改为 `all`
（补丁版 `remote_agent.py` 支持 `front` 或 `all`；`all` 的磁盘/CPU 开销约翻数倍）。
改完后：

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker
TAG=autocar-environment:autopilot-full-rawonly bash autopilot_collect/build_full.sh
# 然后 CASE_ID=... ENV_IMAGE=autocar-environment:autopilot-full-rawonly \
#   bash autopilot_collect/collect_full.sh
```

> 不要直接重跑同一 tag 覆盖旧镜像；先确认旧镜像不再被任何采集任务使用，再换名构建。

## 3. 构建与单 case 测试流程

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker

# 1) 只构建镜像（--network=host），打印 Image ID / 大小；本步骤不会启动仿真
bash autopilot_collect/build_full.sh

# 2) 单 case 采集测试（唯一一次仿真）；结束后自动打印容量统计
CASE_ID=S1-0001 TIMEOUT=1200 bash autopilot_collect/collect_full.sh
```

`collect_full.sh` 实际调用：

```bash
python3 -u controller.py \
  --environment-image autocar-environment:autopilot-full-v1 \
  --agent-image myteam/model:sft-collect-v1 \
  --mode single --case "$CASE_ID" --skip-check --view none \
  --timeout "$TIMEOUT" --output "$OUT_DIR"
```

| 变量 | 默认 | 说明 |
| --- | --- | --- |
| `CASE_ID` | `S1-0001` | 中等帧数 case（约 455 帧）。**待容量估算子代理确认后替换默认值** |
| `TIMEOUT` | `1200` | `docker wait` 超时秒数；dump 全开比常规采集慢，故比 v1 的 600 更宽松 |
| `OUT_DIR` | `autopilot_collect/runs/full-<时间戳>` | 必须是不存在的新目录；相对路径按调用时 cwd 解析 |
| `ENV_IMAGE` / `AGENT_IMAGE` / `PYTHON` / `VIEW` | 见脚本头部 | 可覆盖；`VIEW=none`，避免再叠加录像 PNG |

脚本结束后打印：输出目录、`expert.jsonl` 行数、`raw/*.npz` 数量与总大小、
`cameras/*.jpg` 数量与总大小、整目录 `du`、以及用 `df` 前后对比得到的磁盘净消耗
（并打印最终 `df -h`）。即使 `controller.py` 失败也会打印统计，然后原样返回退出码。
**脚本不删除任何文件、不 pkill、不停止或改动其他容器。**

先核对 `session.json` 的 `status=completed`、单场 `report.json` 的 `status=passed`，
以及统计里的 `expert 行数 ≈ manifest.json 的 frames`，再决定是否放量。

## 4. 容量风险提示

- 本机当前约 **425 GB 可用**。镜像本体约 30.6 GB（派生层只多一个 `remote_agent.py`，增量可忽略）。
- 现有估算：`VIEW=none`、dump 关闭时单 case 约 1.3 MB；`DUMP_RAW=1` 且 6 路全开约
  **30–40 GB/case**（20 Hz 全量数组，`cameras=front` 时显著低于这个值）。
  `cameras/<id>/*.jpg`（quality=85）每帧每路约数十~数百 KB，量级远小于 npz，但不可忽略。
- 因此本配置**只用于单 case 验证**，不要直接套到 24/40 case 的批量采集；
  跑之前确认 `df -h "$OUT_DIR 所在盘"` 的余量远大于「单 case 预计用量 × 计划 case 数」。
- 用 `OUT_DIR` 把输出指向大盘；`raw/` 与 `cameras/` 都在这个目录里，
  统计行里的「磁盘净消耗」是本次真实增量，用它外推下一批的容量。
- 如果空间紧张，优先改用「只落 JPEG」配置，或把 `IVFC_AUTOPILOT_CAMERAS=front` 保持为
  `front`、缩短 case / 提高 `--stride`；`precompute` 工具在缺 jpg 时会自动回退读 npz。

## 5. 把 raw npz 喂给预计算工具

`tools/precompute_automot_features.py` 的输入是 `expert.jsonl`（或其 glob / runs 根目录），
它按 `load_metadata` 找到同目录的 `autopilot/`，再用其中的：

- `raw/<frame>.npz`：BEV 的多传感器数组（LiDAR / radar / 所有相机 BGRA）；
- `cameras/<id>/<frame>.jpg`（缺文件时自动回退 `raw/<frame>.npz`）：4 帧历史前视 RGB。

所以**三种配置都能跑**：only-raw（历史帧从 npz 的 front 数组读）、only-jpeg（BEV 只有相机）、
both（最佳）。先离线 dry-run 规划，再真正写 `.pt`：

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker
EXPERT="$OUT_DIR/0001-S1-0001/evaluation/case/autopilot/expert.jsonl"

# 只规划文件名，不需要 torch / 不写盘
python3 tools/precompute_automot_features.py "$EXPERT" \
  -o "$OUT_DIR/features" --stride 10 --cameras all --dry-run

# 真正写 .pt（需要 PyTorch 与 third_party/AutoMoT-release/.../ivfc_bev_adapter.py）
python3 tools/precompute_automot_features.py "$EXPERT" \
  -o "$OUT_DIR/features" --stride 10 --history-frames 4 --camera-id front --cameras all
```

`--stride 10` 是默认 2 Hz；`--cameras` 控制 BEV 用哪些相机，`--camera-id` 控制历史 RGB
用哪一路（默认 `front`，要求该路 jpg 或 npz 存在）。产物是 6 通道 BEV 栅格 + 4 帧历史
RGB 的预处理缓存，**不是** AutoMoT 官方 `bev_features` 编码特征；细节见工具文件头注释。
随后可用 `tools/build_automot_index.py` 建索引（这两个步骤都离线，不跑仿真）。
