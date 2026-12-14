# r16 official mixed 1ch 数据集报告

- 生成日期：2026-12-10（远端工作站时间）
- 工具：`Open_Docker/tools/r16_clean_old_to_1ch.py`
- 数据产物（远端 `root1@192.168.50.2`）：
  - `/home/root1/桌面/autocar/Open_Docker/sft_data/r16_official_mixed.jsonl`
  - `/home/root1/桌面/autocar/Open_Docker/sft_data/r16_official_features/<case>/`
  - `/home/root1/桌面/autocar/Open_Docker/sft_data/r16_official_mixed.split.json`
  - `/home/root1/桌面/autocar/Open_Docker/sft_data/r16_official_mixed.stats.json`
- 本报告只记录数据清洗/合并，**没有启动训练，没有动 GPU，没有删除旧数据或权重，也没有动官方 PID 590025**。

## 1. 结论

| 项目 | 数值 |
|---|---:|
| 旧 r13_mixed 总行数 | 9,091 |
| 旧数据实际可用 | **8,888 行 / 93 case** |
| 旧数据被过滤 | 203 行（r14 val case 148 + 与 r14 重复 55） |
| r14 行（原样保留，1ch） | 1,791 行 / 37 case |
| 合并后总行数 | **10,679 行 / 116 case** |
| train | **10,510 行 / 113 case** |
| val | **169 行 / 3 case**（`S1-0081`, `S2-0033`, `S7-0081`） |
| 缺失场景 | `S4`, `S5`, `S9` |
| 输出 jsonl 大小 | 17.6 MiB |
| 输出 features 逻辑大小 | 18.27 GiB（10,679 个 .pt） |
| 实际新增磁盘 | 约 15.22 GiB（r14 的 3.06 GiB 用硬链接接入，不新增数据块） |

旧数据 9,091 行的 `bev_feature` 路径全部存在；实际进入输出的 **8,888 行全部通过**
shape/通道名/NaN/全零/frame/case 深度校验。被过滤的 148 行（r14 val case）和
与 r14 重复的 55 行不进入输出，未对它们做逐文件深度校验。
进入输出的 8,888 个旧 .pt 的 lidar 通道都在 0-based index=3
（`lidar_occupancy`），8,888/8,888 一致。

## 2. 清洗与过滤口径

### 2.1 case 过滤

| 过滤项 | 旧行数 | 说明 |
|---|---:|---|
| S5 场景 | 0 | 旧数据本来就没有 S5；脚本仍显式排除 |
| `autopilot_validation_set.json` 20 个固定验证 case | 0 | 与旧数据无重叠，已核对 |
| r14 val：`S1-0081`, `S2-0033`, `S7-0081` | 148 | 只有 `S2-0033` 在旧数据中；整 case 排除 |
| 额外排除 | 0 | 本次未启用 `--exclude-cases` / `--exclude-golden-val` |
| 过滤后 | 8,943 | 9,091 - 148 |

### 2.2 与 r14 去重

按 `(case_id, source_frame)` 去重，**r14 行优先保留**：

- 旧数据与 r14 有 15 个 case 同名，但大多数帧不重叠；
- 精确重复仅 **55 行**：`S7-0011` 38 行、`S8-0051` 17 行；
- 旧数据内部重复 0 行；
- 去重后旧候选：**8,888 行**。

### 2.3 旧 .pt 校验结果

| 项目 | 数量 |
|---|---:|
| 缺文件 | 0 |
| shape 非 (6,256,256) | 0 |
| 通道名找不到 `lidar_occupancy` | 0 |
| NaN / Inf（lidar 或 history） | 0 |
| 全零 lidar | 0 |
| 全零 history | 0 |
| frame_id / case_id 与 JSONL 不一致 | 0 |
| **最终可用** | **8,888** |

旧 lidar 非零占比：min 0.008316 / p50 0.018600 / mean 0.022775 / max 0.058746；
与 r14 的 0.004868 / 0.021818 / 0.063980 同量级。
旧 `history_rgb` 非零占比 min 0.590741 / p50 0.999983 / mean 0.965795，没有全黑窗口。

## 3. 旧 decision token 归一化

旧 token 是「纵向+横向」三段式（如 `constant+straight`），当前 r14 只有
`accelerate / constant / left / right / stop`。本次**逐槽位**归一化，三段结构和时序都保留：

| 规则 | 槽位数 | 说明 |
|---|---:|---|
| `speed` | 25,759 | accelerate→accelerate, constant→constant, stop→stop |
| `direction` | 669 | 单独的 left / right |
| `direction_over_speed` | 131 | `constant+left` / `constant+right` 等按转向保留为 left/right |
| `slow_to_constant` | 105 | `slow+straight` → constant（当前 5 类无 slow） |
| 合计 | 26,664 | 8,888 行 × 3 槽位 |

8,888 行旧数据的归一化结果：

| 归一化 token | 行数 |
|---|---:|
| `accelerate, accelerate, accelerate` | 5,363 |
| `constant, constant, constant` | 3,043 |
| `left, left, left` | 136 |
| `right, right, right` | 87 |
| `constant, constant, left` | 69 |
| `stop, stop, stop` | 52 |
| `constant, constant, stop` | 46 |
| `constant, stop, stop` | 45 |
| `constant, right, right` | 28 |
| `accelerate, constant, constant` | 13 |
| `constant, constant, right` | 4 |
| `constant, right, stop` | 1 |
| `left, constant, constant` | 1 |

对应关系（节选，完整表在 `stats.json.tokens.raw_to_normalized`）：

- `constant+straight, constant+straight, constant+straight` → `constant, constant, constant`（997 行）
- `constant+straight, constant+straight, constant+left` → `constant, constant, left`（67 行）
- `constant+straight, slow+straight, stop+straight` → `constant, constant, stop`（36 行）
- `slow+straight, stop+straight, stop+straight` → `constant, stop, stop`（35 行）
- `accelerate+straight, constant+straight, constant+straight` → `accelerate, constant, constant`（13 行）

每行还保留：

- `decision_token_original`：原始 token，未丢失；
- `r16_token_rule`：该行用到的归一化规则列表。

## 4. 合并后分布

### 4.1 场景

| 场景 | 旧数据行 | r14 行 | 合并后行 | 合并后 case |
|---|---:|---:|---:|---:|
| S1 | 1,181 | 340 | 1,521 | 21 |
| S2 | 4,086 | 532 | 4,618 | 34 |
| S3 | 1,319 | 186 | 1,505 | 23 |
| S6 | 366 | 0 | 366 | 3 |
| S7 | 1,147 | 305 | 1,452 | 18 |
| S8 | 789 | 120 | 909 | 14 |
| news8 | 0 | 308 | 308 | 3 |
| **合计** | **8,888** | **1,791** | **10,679** | **116** |

- **缺失：`S4`, `S5`, `S9`**（旧数据和 r14 都没有）。
- `S6` 只来自旧数据，且 366 行全部是 `pure_pursuit`；没有 r14 S6。
- `news8` 只来自 r14。
- 旧数据 source：`carla_autopilot` 8,080 行 + `pure_pursuit` 808 行。
  其中 pure_pursuit 为 S2 442 行、S6 366 行。

### 4.2 train / val

| split | 行数 | case 数 | case |
|---|---:|---:|---|
| train | 10,510 | 113 | 其余全部 case |
| val | 169 | 3 | `S1-0081` 57、`S2-0033` 73、`S7-0081` 39 |

- 按 case 划分，train/val case 无交集（已用 JSONL 复核）。
- val 全部是 r14 行；旧数据的 `S2-0033` 148 行已整 case 排除。
- `S1-0081` / `S7-0081` 在旧数据中本来就不存在。

## 5. 特征产物与校验

每个旧 .pt 的处理：

1. `torch.load` 旧 6ch；
2. 校验 `(6,256,256)`、通道名、frame/case、NaN/Inf、全零；
3. 取 `bev_grid[3:4]`，写 `(1,256,256)` float32；
4. `bev_channel_names=['lidar_occupancy']`；
5. 原样保留 `history_rgb (4,3,256,512)`、`frame_id`、`frame_nums`、
   `history_frames`、`case_id`、`source`；
6. `bev_feature` 写绝对路径，统一为
   `sft_data/r16_official_features/<case>/<case>_frame_<9位>.pt`。

r14 的 1ch .pt 通过硬链接放入同一个 `r16_official_features` 目录（同文件系统，
0 额外数据块；失败会自动复制）。因此训练只依赖 r16 目录，不会混用旧 6ch。

### 5.1 校验结果

- 转换前全量扫描旧 8,888 个源 .pt：全部通过（见 2.3）。
- 写完后随机抽 40 个输出 .pt：shape `(1,256,256)`、history `(4,3,256,512)`、
  channel names、无 NaN/Inf、非全零，**0 失败**。
- 独立复核脚本额外检查：
  - 随机 30 个旧行：输出 `bev_grid[0]` 与源 `bev_grid[3]` **逐元素完全相等**，
    `history_rgb` 完全相等，`frame_id` 一致；
  - 随机 20 个 r14 行：与 `r14_official_features` 同 inode，grid/history 完全相等；
  - 随机 200 个输出 .pt：shape、有限值、非全零全部通过；
  - 10,679 个 `bev_feature` 全部为绝对路径、全部存在、全部位于
    `r16_official_features` 下；
  - 10,679 个 `(case_id, source_frame)` 无重复，旧行与 r14 key 冲突 0。
- 用 `third_party/AutoMoT-release/train/ivfc_sft.py` 的 `SFTJsonlDataset`
  （dummy tokenizer，`decision_gen_segment=True`）实际加载 r16 JSONL：
  **10,679 examples / skipped 0**。

### 5.2 体积

| 项目 | 数值 |
|---|---:|
| 输出 .pt 数量 | 10,679 |
| features 逻辑大小 | 19,619,350,867 B = 18.27 GiB |
| 其中旧数据新写 | 16,328,651,416 B = 15.21 GiB |
| 其中 r14 硬链接 | 3,290,699,451 B = 3.06 GiB |
| r14 实际复制 | 0 B |
| 输出 jsonl | 18,430,314 B = 17.6 MiB |
| 实际新增磁盘 | 约 16,347,081,730 B = 15.22 GiB |

写入后 `/` 剩余约 8.2 GiB（97% 已用）。后续训练 checkpoint/日志要预留空间；
如果空间紧张，可把 `r16_official_features` 放到 `/media/...`（79 GiB 空闲）再软链，
但当前产物已在 `sft_data/` 下，可直接训练。

## 6. 需要人工确认的 token 映射

1. **`slow` → `constant`（105 个槽位）**：
   当前 5 类没有 slow，因此 `slow+straight` 统一按“减速但继续行驶”归到 constant；
   `slow+left` / `slow+right` 共 5 个槽位按转向优先归到 left/right。
   如果希望保留第 6 类 `slow`，需要改 `SPEED_MAP` 并重新生成（约 110 个槽位受影响）。
2. **转向优先（131 个槽位）**：
   `constant+left` / `constant+right` / `slow+left` / `slow+right` 被归为
   left/right，而不是 constant。请确认当前 left/right 的语义确实是“转向动作”，
   而不是“车道内横向偏移”。
3. **混合三段序列被保留**：
   旧数据归一化后有 13 种 token 串，其中 8 种、共 207 行不是 r14 那种三段同值
   （如 `constant, constant, left`、`constant, stop, stop`）。
   如果训练侧只接受同值三段，需要再决定是否把整串压成单一决策类。
4. **类别权重配置**：
   r14 的 `class_weights_by_substring` 依赖 `straight`/`slow` 子串；r16 中这两个词
   已不存在。r15 配置里的
   `straight -> accelerate/constant` 子串映射可以继续用，但建议训练代理按
   `tokens.normalized_counts` 重新确认 straight/turn/stop 的权重。
5. **golden_val_cases 重叠（未自动排除）**：
   `tools/golden_val_cases.json` 的 `S2-0024`、`S2-0035`、`S3-0011` 在旧数据中有
   352 行，当前**仍在 train**。如果 r16 评估要用这套 golden val，需要重跑并加
   `--exclude-golden-val`（会同时排除这 3 个旧 case；r14 自带的 `S3-0011` 23 行
   仍需单独处理，因为 r14 原本就把它放在 train）。
6. **旧行缺少 `conversations` / `image` / `front` 字段**：
   当前 `ivfc_sft.py` loader 只需要
   `prompt/decision_token/traj/bev_feature/spatial_route_points`，所以可直接训练；
   如果后续走官方 AutoMoT 的多图对话路径，旧行没有原图 jpg，需要另行处理。

## 7. 复现命令

远端工作站：

```bash
source ~/anaconda3/etc/profile.d/conda.sh && conda activate ivfc-model
cd /home/root1/桌面/autocar/Open_Docker

# 1. token 映射自检（不需要 torch）
python tools/r16_clean_old_to_1ch.py --token-self-test

# 2. dry-run：只扫描，不写盘
python tools/r16_clean_old_to_1ch.py --dry-run --progress-every 1000

# 3. 实际转换 + 随机校验 40 个 .pt
python tools/r16_clean_old_to_1ch.py --verify-samples 40 --progress-every 1000

# 4. 如需严格隔离 golden val（本次未启用）
python tools/r16_clean_old_to_1ch.py --dry-run --exclude-golden-val
```

脚本只新增 `r16_official_*` 产物；已有的 `r13_mixed.jsonl`、`r14_official.jsonl`、
`r14_official_features/` 和旧权重均未修改。

## 8. 下一步

- 数据已就绪，等训练代理/用户决定 r16 配置（`bev_channels: 1`、官方 1ch 输入、
  LoRA/冻结策略、类别权重、epoch/step）。
- 本次未启动训练，未占用 GPU。
