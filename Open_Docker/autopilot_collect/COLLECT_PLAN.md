# Autopilot 多样化场景采集计划

> 只用脚本编排，不改既有文件；`collect_diverse.sh` 可被 systemd `Type=oneshot` 串行调用。
> 本文件只描述方案与执行顺序，**本身不启动仿真**。

## 1. 现状与目标

当前 `data/sft/autopilot_sft.jsonl` 的 455 条样本全部来自 `S1-0001`，轨迹 100% 直线
（最大转角 0.02°），decision 约 77% `accelerate`，属于典型的单场景直线巡航偏差。
目标是用已构建的 `autocar-environment:autopilot-collect-v1`（BasicAgent 沿官方路线）
批量产出覆盖 **转弯 / 换道 / 交互 / 改道** 的专家数据，让 case 覆盖和 decision 分布都不再一边倒。

`controller.py --mode sequence` 只能从 `CASE_ID` 沿 catalog 顺序连续跑，无法跳到分散的
分层 case。因此 `collect_diverse.sh` **每个 case 调一次 `collect.sh`（`MAX_CASES=1`）**，
仍然走完全相同的镜像 / runner / 输出结构，只是把分散的场景拼成一批。

## 2. 分层采样策略

| 层 | 语义（来自验证集 `scene_semantics`） | 期望覆盖的行为 |
| --- | --- | --- |
| `S1` | 交叉口直行/转弯（`junction`） | 左右转、减速、停车让行 |
| `S2` | 交互场景：对向车/路口交互 | `stop` / `constant` / 避让 |
| `S3` | 换道 / 车道保持（`lanem1`） | `left` / `right` 横向控制 |
| `S4` | 交叉口改道（`detour`） | 连续转弯、较大曲率 |

选 case 规则（`EXCLUDE_VALIDATION` 控制）：

1. **默认 `EXCLUDE_VALIDATION=0`：优先固定验证集**。
   `tools/autopilot_validation_set.json` 里每类 5 个 case，已覆盖 L1–L5 且 towns 轮换，
   是最省事的分层样本；按 JSON 顺序取前 N 个。N 超过该类 5 个时，从官方 `cases.txt`
   同类 case 补齐。
2. **`EXCLUDE_VALIDATION=1`：完全排除验证集**。候选只来自 `cases.txt`，先剔除验证集
   20 个 case_id，在同 level 组内用固定 `SEED=20261130` 打散，组内按 town 轮询、
   再跨 L1–L5 轮询取样，尽量覆盖不同 level 和 town（可复现）。
3. 每次运行写 `case_plan.tsv`（`case_id / scene / level / town / origin`），`origin` 标明
   `validation` 还是 `catalog`，便于事后审计与隔离。
4. 同一个 case 在一次运行中不会被重复选中；多次运行之间靠 converter 的
   `(case_id, frame_id)` 去重兜底（见 `tools/convert_autopilot_sft.py`）。

RNA 注意：验证集 case 虽然分层质量好，但**训练数据不应包含它们**，否则验证指标无效。
做训练集时请设 `EXCLUDE_VALIDATION=1`；默认值只是为了快速跑通和检查数据形态。

## 3. 建议 case 数与预期样本量

单 case 短测（`S1-0001`）：`455` 帧、`VIEW=none`、目录约 `1.3 MB`、`driving.status=passed`。
按 300–600 帧/case 估算：

| 用途 | 每类 case 数 | 总 case | 预期原始帧 | `--stride 2` 后样本 | 磁盘（`VIEW=none`） |
| --- | --- | --- | --- | --- | --- |
| 冒烟（验证集） | 1 | 4 | ~1.5–2k | ~0.8–1k | ~5 MB |
| 推荐训练集 | 6 | 24 | ~8k–14k | ~4k–7k | ~30 MB |
| 加强覆盖 | 10 | 40 | ~12k–24k | ~6k–12k | ~55 MB |

推荐先用**每类 6 个、`EXCLUDE_VALIDATION=1`** 起一批（24 case），跑完看统计再决定是否加到 10。
每类建议分散在 L1–L5（脚本已自动做），不要在同一 scene 里堆同一 town / 同一 seed。

## 4. 磁盘估算

| 项目 | 量级 | 说明 |
| --- | --- | --- |
| 派生环境镜像 | ≈ 30.6 GB | 一次性；增量层只多一个 `remote_agent.py` |
| 单 case `VIEW=none` | ≈ 1.3 MB | `expert.jsonl` + 日志 + 小 json；455 帧约 < 0.5 MB |
| 24 case 一批 | ≈ 30–40 MB | 不含镜像 |
| `VIEW=front` | 再加 0.2–0.5 GB/case | PNG 帧；24 case 可能额外 5–12 GB |
| `DUMP_RAW=1` | ≈ 30–40 GB/case | 20 Hz 全量 6V，**不要**用于批量采集 |

批量采集固定 `VIEW=none`、dump 关闭；如需视觉检查只单独跑 1 个 case 开 `VIEW=front`。
`runs/` 所在盘要留出镜像 + 多批数据的余量；输出根目录用 `OUT_ROOT` 指向大盘即可。

## 5. 与验证集隔离规则

- 固定验证集 `tools/autopilot_validation_set.json` 已冻结（20 case，`--check` 20/20 OK），
  跨轮复测必须保持这个文件不变。
- **用于训练的批量数据必须 `EXCLUDE_VALIDATION=1`**：脚本从 catalog 候选中剔除全部
  20 个验证 case_id，因此 train 与 val 的场景完全不重叠。
- 若只是为了确认 pipeline / 数据形态，可用默认 `EXCLUDE_VALIDATION=0` 跑少量验证集 case，
  但这批数据**只能看、不能进训练集**。
- 审计方式：`case_plan.tsv` / `results.tsv` 的 `origin` 列；也可离线过滤
  `awk -F'\t' '$6=="validation"' <runs>/case_plan.tsv` 确认集合为空。
- 帧级划分另按 `docs/SFT_DATA_PIPELINE.md` 第 8 节的路线分组规则做，不要随机按帧切。

## 6. 合并与转换（全部离线，不跑仿真）

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker

# <runs 根目录> 指 autopilot_collect/runs/diverse-<时间戳>；可一次传多个批次目录
python3 tools/convert_autopilot_sft.py <runs 根目录> -o data/sft/autopilot_diverse.jsonl
python3 tools/autopilot_data_stats.py data/sft/autopilot_diverse.jsonl
```

`convert_autopilot_sft.py` 会递归找 `**/autopilot/expert.jsonl`，按
`(case_id, frame_id)` 去重，统计 decision / case 分布；建议加 `--stride 2` 降相关：

```bash
python3 tools/convert_autopilot_sft.py <runs 根目录> \
  -o data/sft/autopilot_diverse.jsonl --stride 2
```

对比基线：

```bash
python3 tools/autopilot_data_stats.py \
  data/sft/autopilot_sft.jsonl data/sft/autopilot_diverse.jsonl
```

### 多样性验收目标

`autopilot_data_stats.py` 报告里重点看：

- `case_count`：训练集应 ≥ 16（4 类 × ≥ 4），不能退回单 case；
- `trajectory curvature / straight(<2deg)`：明显低于当前 100%，建议 < 60–70%；
- `abs_turn_max` / `per_traj_max_p90`：出现真实转弯（≥ 10°，最好有 20°+ 样本）；
- `decision_token`：`accelerate` 不再占 77%，建议单一类别 ≤ 60–65%，且
  `left` / `right` / `constant` / `stop` 都有非零占比；
- `case coverage` 四类均有样本，S2/S4 不应为 0。

若不达标：优先加 `S3`/`S4` 的 case 数（换道/改道最能拉出横向转角），并确认
`EXCLUDE_VALIDATION=1` 没有把可用 case 池缩得太小。

## 7. 执行顺序建议

1. `bash autopilot_collect/build.sh`（镜像已就绪可跳过；只构建，不跑仿真）。
2. 单 case 短测（已知 OK）：`CASE_ID=S1-0001 MAX_CASES=1 TIMEOUT=600 VIEW=none bash autopilot_collect/collect.sh`。
3. **先 dry-run 看计划，不启动仿真**：
   ```bash
   DRY_RUN=1 N_S1=6 N_S2=6 N_S3=6 N_S4=6 EXCLUDE_VALIDATION=1 \
     bash autopilot_collect/collect_diverse.sh
   ```
   检查输出的 `case_plan.tsv`：四类各 6 个、`origin=catalog`、L1–L5 分散、无验证集 case。
4. 小批冒烟：`MAX_TOTAL_CASES=4 ... bash collect_diverse.sh` → 转一次 + 看 stats，确认链路。
5. 正式批：`N_S1=6 N_S2=6 N_S3=6 N_S4=6 EXCLUDE_VALIDATION=1 TOTAL_TIMEOUT=14400 TIMEOUT=900 bash collect_diverse.sh`
   （`TOTAL_TIMEOUT` 是整批墙钟预算，只在 case 之间检查；单 case 由 `TIMEOUT` 兜底）。
6. 按第 6 节合并转换 + 跑 stats；不达标就追加一批（`OUT_ROOT` 用新时间戳，两个目录都传给 converter）。
7. 训练/评估时仍用官方环境镜像与参赛算法镜像；本目录产物只进 `data/sft/` 的离线路径。

### systemd oneshot 示例

```ini
[Unit]
Description=IVFC autopilot diverse SFT collection (one batch)
After=docker.service

[Service]
Type=oneshot
WorkingDirectory=/home/husky/IdeaProjects/ivfc2026/Open_Docker
Environment=EXCLUDE_VALIDATION=1
Environment=CASES_PER_SCENE=6
Environment=TOTAL_TIMEOUT=14400
Environment=TIMEOUT=900
Environment=VIEW=none
ExecStart=/bin/bash /home/husky/IdeaProjects/ivfc2026/Open_Docker/autopilot_collect/collect_diverse.sh
```

`flock -n` 保证重复触发不会并发；失败 case 写入该批次目录的 `failed_cases.tsv`，
后续 case 继续跑，不会中断整批。

## 8. 环境变量速查

| 变量 | 默认 | 作用 |
| --- | --- | --- |
| `SCENES` | `S1 S2 S3 S4` | 要采的 scene 层 |
| `CASES_PER_SCENE` | `6` | 每类 case 数总开关 |
| `N_S1` / `N_S2` / `N_S3` / `N_S4` | 同 `CASES_PER_SCENE` | 单独覆盖某类数量 |
| `EXCLUDE_VALIDATION` | `0` | `1` = 排除验证集 case（训练集用） |
| `SEED` | `20261130` | catalog 采样固定种子，保证可复现 |
| `TIMEOUT` | `600` | 单 case `docker wait` 超时，透传 `collect.sh` |
| `TOTAL_TIMEOUT` | `0` | 整批墙钟预算（秒），0=不限；case 之间检查 |
| `MAX_TOTAL_CASES` | `0` | 只跑前 N 个 case，0=不限（冒烟用） |
| `DRY_RUN` | `0` | `1` = 只生成计划，不调用 `collect.sh` |
| `VIEW` | `none` | `none` / `front` / `topdown` / `both` |
| `OUT_ROOT` | `runs/diverse-<时间戳>` | 本批输出根目录，必须不存在 |
| `PYTHON` | `python3` | 选 case / 转换用；转换需 numpy 时可指向 conda env |
| `ENV_IMAGE` / `AGENT_IMAGE` | `autocar-environment:autopilot-collect-v1` / `myteam/model:sft-collect-v1` | 透传 `collect.sh` |
| `EXTRA_ARGS` | 空 | 透传 `collect.sh`，如 `--continue-on-error`；不能注入容器 env |
| `CATALOG` / `VALIDATION_SET` | `cases.txt` / `tools/autopilot_validation_set.json` | 覆盖 catalog / 验证集路径 |

## 9. 产物与排错

每次运行产出（位于 `OUT_ROOT`）：

```
case_plan.tsv      分层选出的 case（含 origin）
progress.log       进度 + 汇总（systemd journald 也有同样输出）
results.tsv        逐 case 状态 / 帧数 / 输出目录 / 日志
failed_cases.tsv   仅失败或跳过的 case，含原因与退出码
NNN_<case_id>/     collect.sh 的独立 session 目录（内含 0001-<case_id>/.../autopilot/expert.jsonl）
NNN_<case_id>.log  单次 collect.sh 的完整 stdout/stderr
```

- `另一个实例正在运行`：上一次 systemd 任务还没结束，`flock` 正常保护；不要强行删锁文件。
- `输出根目录已存在`：`controller.py` 要求全新目录；换 `OUT_ROOT` 或删掉旧目录（确认不需要后）。
- 某 case `failed` 或 `no_expert`：看对应 `.log` 和 `session.json`；脚本已记录并继续下一个。
- `WARN: ... catalog 只剩 ...`：该类可用 case 不够，降低 `N_*` 或增加 `SCENES` 覆盖。
