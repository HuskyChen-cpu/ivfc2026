# Phase 1 Task 1.3：本地特征提取 / 数据瘦身

把完整范式 case 的 **6.3GB 原始采集（6V BGRA JPEG + 5R + 1L npz）** 在本地转成
只含 `.pt` 特征 + 轻量 JSONL 的数据集，**原始文件只读、不删除、不连工作站、不启动仿真**。

## 新增文件

| 文件 | 作用 |
|---|---|
| `autopilot_collect/preprocess_stream.sh` | 执行入口：串起预计算 → 完整索引 → 轻量索引 → 统计/验收；支持 `DRY_RUN=1` |
| `tools/preprocess_stream_utils.py` | 三个只读/轻量子命令：`estimate`（预估）、`slim`（压缩索引）、`report`（统计 + PASS/WARN） |
| `tools/test_preprocess_stream.py` | 合成假 npz / 假 jpg 的单测；不依赖 torch、不跑真实预处理 |

不修改 `precompute_automot_features.py` / `build_automot_index.py`。

## 快速开始

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker

# 1) 只规划、不写盘（默认已指向 S1-0001 完整范式数据）
DRY_RUN=1 bash autopilot_collect/preprocess_stream.sh

# 2) 确认预估 PASS 后再真实执行（会写 OUT_DIR，但绝不碰 raw/ 与 cameras/）
bash autopilot_collect/preprocess_stream.sh
```

### 环境变量

| 变量 | 默认值 | 说明 |
|---|---|---|
| `EXPERT_JSONL` | `runs/full-20261130T031720/0001-S1-0001/evaluation/case/autopilot/expert.jsonl` | 输入 expert 索引；其所在目录视为原始目录（含 `raw/`、`cameras/`） |
| `OUT_DIR` | `data/precomputed/<case>` | 输出目录；`<case>` 取自 `case.json` 的 `case_id`（如 `S1-0001`） |
| `STRIDE` | `10` | 20Hz → 2Hz 抽帧 |
| `DRY_RUN` | `0` | `1` 时只打印将执行的命令和预估，**零写盘** |
| `HISTORY_FRAMES` | `4` | 历史窗口帧数（4 帧 ≈ 1.5s） |
| `BEV_SIZE` / `HISTORY_H` / `HISTORY_W` | `256` / `256` / `512` | 与预计算工具的默认张量尺寸一致 |
| `CAMERA_ID` / `PYTHON` | `front` / `python3` | 历史前视相机 / Python 解释器 |

## 执行流程

1. `python3 tools/precompute_automot_features.py <expert> -o <OUT_DIR> --stride 10 ...`
   生成每个锚点帧的 `.pt`（`bev_grid [6,256,256] float32` + `history_rgb [4,3,256,512] uint8`）。
2. `python3 tools/build_automot_index.py <expert> -o <OUT_DIR>/index.full.jsonl --feature-dir <OUT_DIR> ...`
   生成**完整审计索引**（和 AutoMoT loader 字段对齐；含 split 副本）。此步不改现有脚本。
3. `python3 tools/preprocess_stream_utils.py slim --input .../index.full.jsonl --output .../index.jsonl`
   产出真正喂给下游的**轻量索引**，每行只有 3 个字段：

   ```json
   {"feature": "S1-0001_frame_000000300.pt", "label_id": 42, "frame_window": [0,100,200,300]}
   ```

   - `feature`：相对 `OUT_DIR` 的 `.pt` 路径；
   - `label_id`：`convert_collect_sft.build_decision_vocab()` 的三段式决策词表 id（125 类）；
   - `frame_window`：4 帧历史原始帧号。
   缺特征 / token 不在词表 / 窗口非法的行直接跳过并计数，不写 null、不伪造标签。
4. `du -sb` 统计原始目录与特征目录字节数、`wc -l` 统计轻量索引行数、计算压缩比；
   特征目录 < 原始目录 **10%** 打印 `[PASS]`，否则 `[WARN]`（默认仍退出 0）。

## DRY_RUN 输出示例（真实 S1-0001）

```text
[preprocess_stream] case=S1-0001 stride=10 history=4
[cmd] python3 .../precompute_automot_features.py .../expert.jsonl -o .../data/precomputed/S1-0001 --stride 10 --history-frames 4 --camera-id front --bev-size 256 --history-size 256 512 --dry-run
[cmd] python3 .../build_automot_index.py .../expert.jsonl -o .../index.full.jsonl --feature-dir ... --train-ratio 1 --val-ratio 0 --test-ratio 0
[cmd] python3 .../preprocess_stream_utils.py slim --input .../index.full.jsonl --output .../index.jsonl
[estimate] frames=455 sampled@stride=46 windows=43
[estimate] per .pt ~= 3147776 bytes (bev 256x256x6 f32 + history 4x3x256x512 u8)
[estimate] projected .pt bytes=135354368, JSONL lines=43 (~8256 bytes)
[stats:estimated] original dir: 6.24 GiB (6702435734 bytes)
[stats:estimated] feature dir: 129.08 MiB (135354368 bytes)
[stats:estimated] compression: 49.5x smaller; feature = 2.02% of original
[PASS] feature dir < 10% of original (数据瘦身 90% 达标)
[DRY-RUN] 未创建/修改任何目录或文件；真实执行请设 DRY_RUN=0。
```

## 磁盘预期与验收

| 项 | 原始 | 瘦身后 | 比例 |
|---|---|---|---|
| S1-0001 单 case（455 帧，stride=10） | 6.24 GiB（raw 5.7G + JPEG 609M） | ≈129 MiB `.pt`（43 个，每个 ≈3.0MiB）+ ≈8 KiB 轻量 JSONL | ≈49.5× 缩小 / 2.02% → **PASS** |

若改用 `BEV_SIZE=128 HISTORY_H=128 HISTORY_W=256`，单特征降到 ≈0.79MiB，
43 帧合计 ≈34 MiB（更贴近“几十 MB”），但会改变喂给训练侧的特征分辨率，需下游同步确认。

## 接到 Phase 2（流式采集）的方式（本次不实现）

Phase 2 的“每采 100 帧提特征后删原始”应复用同一条链路并加一道闸门：

1. 每攒够 100 帧，调用本脚本（`EXPERT_JSONL` 指向该批、`OUT_DIR` 指向该批特征目录）；
2. 先 `DRY_RUN=1` 验证参数与预估，再真实执行；
3. **只有** `report` 打印 `[PASS]` 且 `slim` 的 `skipped(missing_feature=0, ...)`、
   `.pt` 文件数与 JSONL 行数一致时，才允许对该批 `raw/`、`cameras/` 执行删除；
4. 增量传输只 `rsync` `OUT_DIR/*.pt` + `index.jsonl` 到工作站授权目录（Task 2.2）。

本次只完成第 1–2 步的脚本与单测；**任何原始删除都未实现、未执行**。

## 单测

```bash
python3 -m pytest tools/test_preprocess_stream.py -q
bash -n autopilot_collect/preprocess_stream.sh
```

单测使用合成 expert.jsonl / 假 npz / 假 jpg 路径，覆盖抽帧窗口口径、估计公式、
轻量索引字段与跳过统计、PASS/WARN 阈值、shell 参数拼接、DRY_RUN 零写盘与非法输入。
