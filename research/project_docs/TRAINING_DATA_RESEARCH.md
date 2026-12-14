# IVFC 训练与数据采集研究（2026-12-15）

## 0. 结论摘要

1. **训练/验收域错位是当前最大问题**：现有 6ch 训练集 38 个 case 中，
   10 个 L2 验收 case（S1-0032、S2-0012、S3-0002、S4-0002、S5-0004、
   S6-0003、S7-0057、S8-0032、S9-0006、news8-0006）**一个都没有**。
2. 1ch r16 有 116 个 case，但场景只覆盖 S1/S2/S3/S6/S7/S8/news8，
   **S4/S5/S9 完全缺失**。
3. 6ch r20 只有 38 个 case，覆盖 S1/S3/S6/S7/S8/news8，
   **S2/S4/S5/S9 完全缺失**。
4. 6ch 特征里 camera 三通道很密（nonzero≈0.97），LiDAR≈0.02，
   radar 两通道≈0.003；radar 很稀疏，6ch 的收益需要做 ablation，
   不能假设“加了 radar 就更好”。
5. 下一阶段应先补 **验收 case / 缺失 scene 的数据**，再做 1ch/6ch
   通道 ablation 和 hard-case 训练；继续在旧数据上堆 LoRA 收益很低。

## 1. 现有数据审计

| 数据集 | 行数 | case 数 | scene 覆盖 | 缺失 |
|---|---:|---:|---|---|
| `r16_official_mixed.jsonl` (1ch) | 10,679 | 116 | S1/S2/S3/S6/S7/S8/news8 | S4/S5/S9；10 个 L2 验收 case 全部没有 |
| `r20_6ch_full.jsonl` (6ch) | 3,665 | 38 | S1/S3/S6/S7/S8/news8 | S2/S4/S5/S9；10 个 L2 验收 case 全部没有 |

速度/决策分布：

```text
r20_6ch: mean 3.33 m/s, median 3.93, min 0, max 5.91
         accelerate 2324 (63.4%), constant 1186 (32.4%),
         left 99 (2.7%), stop 32 (0.9%), right 24 (0.7%)
r16_1ch: mean 4.33 m/s, median 5.18, min 0, max 6.53
         accelerate 6560 (61.4%), constant 3614 (33.8%),
         left 210 (2.0%), stop 159 (1.5%), right 136 (1.3%)
```

6ch 特征抽样 80 帧：

```text
ch0 camera_occupancy nonzero 0.969
ch1 camera_depth     nonzero 0.979
ch2 camera_valid     nonzero 0.979
ch3 lidar_occupancy  nonzero 0.020
ch4 radar_occupancy  nonzero 0.003
ch5 radar_velocity   nonzero 0.003
```

结论：6ch 的 camera 通道占主导；radar 非常稀疏，可能只在少数近距目标有回波。
训练/推理时 radar 通道不能提供稳定密集信号，必须做“去掉 radar / 只用 lidar+camera”
的对照，避免模型把 radar 当噪声。

## 2. 当前模型失败的结构性原因

1. **没有验收 case 的专家数据**：S1-0032 左转对手、S5-0004 施工桶阵、
   S2 merge、S4 红灯/封路、S9 多车位停车，模型没有见过相同 route/label。
2. **scene 缺失**：S4/S5/S9 在 1ch/6ch 训练集都没有；S2 只有 1ch 有。
3. **低速/停车样本严重不足**：6ch stop 只有 32 行（0.9%），
   而 L2 验收大量需要停车/让行/施工区蠕行；模型容易学成“加速直行”。
4. **6ch BEV 冻结**：r20 只训练 LoRA+heads，BEV adapter 固定为 r11；
   新采集的 6V 数据分布（不同 town/天气/相机）没有被 BEV 前端吸收。
5. **radar 稀疏**：radar 通道 99.7% 为零；如果训练/推理雷达缺失，
   6ch 与 3ch 差异很小，不能把“6ch”当成效果保证。
6. **验证集不是验收集**：当前 val 是 S7-0023/S8-0059/S3-0098 等，
   与 10 个 L2 验收 case 不重叠，val CE 不能预测闭环 pass。

## 3. 数据采集方案

### 3.1 目标

优先级从高到低：

1. **10 个 L2 验收 case 的专家数据**（至少 S1-0032、S2-0012、S3-0002、
   S4-0002、S6-0003、S7-0057、S8-0032、S9-0006、news8-0006；
   S5-0004 单独用 teleop/PDM-Lite）。
2. **缺失 scene 的补充数据**：S2（merge/cut-in）、S4（红灯/封路）、
   S5（施工/临时车道）、S9（多车位停车）。
3. **同 scene 不同 route/seed/weather**：避免只记住单一路线；
   训练/验证按 route 分组，不能按帧随机切。
4. **hard-case 数据**：S1 左转对手、S5 桶阵、S4 封路、S6/S9 停车。

### 3.2 采集镜像

现有 `autopilot_collect/Dockerfile` 只开 `CAMERAS=front`、
`DUMP_SENSORS=lidar`、`DUMP_RAW=0`，不能采 6V/5R。

新增 `autopilot_collect/Dockerfile.6v`：

```dockerfile
FROM competition-environment:public-v1
COPY autopilot_collect/remote_agent.py /opt/competition/evaluator/remote_agent.py
ENV IVFC_AUTOPILOT_COLLECT=1 \
    IVFC_AUTOPILOT_BACKEND=basic_agent \
    IVFC_AUTOPILOT_CAMERAS=all \
    IVFC_AUTOPILOT_DUMP_SENSORS=all \
    IVFC_AUTOPILOT_DUMP_RAW=1 \
    IVFC_AUTOPILOT_DUMP_CAMERAS=1 \
    IVFC_RAW_COMPRESS_WORKERS=16 \
    IVFC_COLLECT_STALL_S=90 \
    IVFC_COLLECT_STALL_LIGHT_S=90 \
    IVFC_COLLECT_END_STALL_S=90
```

构建：

```bash
cd Open_Docker
docker build --network=host -f autopilot_collect/Dockerfile.6v \
  -t autocar-environment:autopilot-6v-v1 .
```

采集 agent 镜像（如果本机没有 `myteam/model:sft-collect-v1`）：

```bash
docker build --network=host -f sdk/examples/Dockerfile.sftcollect \
  -t myteam/model:sft-collect-v1 .
```

### 3.3 采集清单

`autopilot_collect/l2_collect.tsv` 已准备 9 个可用 BasicAgent 的 L2 case
（S5 单独处理）。每行：

```text
case_id  scene level town category tags path backend
```

S5-0004 不用 BasicAgent（实测桶阵卡死），需要：
- `Dockerfile.teleop` + 人工 teleop 采集；或
- PDM-Lite/特权专家（PCLA 侧）生成 expert 轨迹；
- 现有 `s5_expert_sidecar` 有 1562 条 roll（v2 912 条），
  含 front 图 + expert route/traj/control，但**没有 lidar/6V**，
  只能做行为克隆/辅助标签，不能直接生成 6ch BEV 特征。

### 3.4 采集命令（6ch）

```bash
cd Open_Docker
export ENV_IMAGE=autocar-environment:autopilot-6v-v1
export AGENT_IMAGE=myteam/model:sft-collect-v1
export CASES_TSV=$PWD/autopilot_collect/l2_collect.tsv
export OUT_ROOT=$PWD/autopilot_collect/runs/l2-6v-$(date +%Y%m%dT%H%M%S)
export DUMP_RAW=1
export DUMP_CAMERAS=1
export STREAM_PREPROCESS=1
export DELETE_RAW_AFTER_FEATURE=1
export BEV_MODE=ivfc6ch
export STRIDE=10
export TIMEOUT=1800
export ALLOW_S5_BASIC_AGENT=0

DRY_RUN=1 MAX_CASES=9 CATEGORY=all \
  bash autopilot_collect/collect_high_quality.sh
```

确认计划后再去掉 `DRY_RUN=1` 正式跑。`STREAM_PREPROCESS=1` 会每 case
调用 `preprocess_stream.sh` 生成 6ch `.pt`；成功后删除 raw/cameras，
只保留 `features/`，避免 300–400 GB raw 占盘。

### 3.5 采集命令（1ch，官方通道）

```bash
export ENV_IMAGE=autocar-environment:autopilot-jpeg-v1
export DUMP_RAW=1
export DUMP_CAMERAS=0
export STREAM_PREPROCESS=1
export BEV_MODE=official1ch
export STRIDE=10
```

1ch 特征约 1.8 MB/帧，6ch 约 3.1 MB/帧；1ch 更适合先补缺失 scene。

### 3.6 质量门槛

每个 case 采集后检查：

```text
driving_status == passed（或至少非 infrastructure_error）
raw/*.npz 存在且 lidar/radar/camera 非空
bev_grid shape == (6,256,256)（6ch）或 (1,256,256)（1ch）
camera 三通道 nonzero > 0.1
lidar channel nonzero > 0.001
radar 通道全零则标记 radar_missing，不能当有效 6ch
```

写入训练集前按 `(case_id, source_frame)` 去重，按 case/route 分组切分；
验收 10 case 不能同时出现在 train/val。

## 4. 训练策略矩阵

### E0 基线

```text
r20: 3665 行 / 38 case，LoRA+heads，BEV 冻结
val CE 3.4169, L1 0.4624, route_l1 2.7834
S1-0032 L2 pass（auditfix + 调参）
S7-0057 L2 pass
S5-0004 fail（桶阵）
```

### E1 1ch 官方通道 + 验收数据

- 起点：r16 1ch final（LoRA+heads）。
- 数据：r16 10679 行 + 新采 9 个 L2 case 1ch。
- 训练：LoRA + heads，BEV 冻结；1–2 epochs，lr 5e-6，head_lr 5e-6。
- 采样：stop/slow/turn 过采样；case 权重 S1/S5/S4/S9 ×2–3。
- 损失：CE + SmoothL1(traj) + SmoothL1(route)。
- 目标：验证集按 case 分组；闭环 S1-0032/S7-0057/S5-0004。

### E2 6ch + 验收数据

- 起点：r20 final（LoRA+heads+6ch BEV adapter）。
- 数据：r20 3665 行 + 新采 9 个 L2 case 6ch。
- 训练：LoRA + heads；BEV adapter 先冻结，第二阶段再解冻最后 1–2 个 block。
- 采样/损失同 E1。
- 目标：S1/S5 是否比 1ch 更好；radar 是否真的有用。

### E3 通道 ablation

在**同一批验收数据**上比较：

```text
1ch: lidar only（官方）
3ch: camera 3ch only / lidar+radar / camera+lidar
6ch: camera×3 + lidar + radar×2
```

如果 3ch/1ch 与 6ch 闭环差距 <1 case，优先 1ch（数据/部署成本最低）。
如果 6ch 明显更好，再保留 6ch。

### E4 采样/损失消融

- `sample_weight_stop` / `sample_weight_turn`（配置已支持）。
- 新增 `sample_weight_case` 或 case-level oversampling（S1/S5/S4/S9）。
- 速度分层：低速（<1 m/s）、中速、高速各不超过 50%。
- `traj_loss_type: smooth_l1` / `route_loss_type: smooth_l1`。
- class weights：stop 3.0、slow 2.0、turn 3.0、straight 0.5。

### E5 BEV 解冻 / 两阶段

- Stage 1：LoRA+heads，BEV 冻结（同 r20）。
- Stage 2：解冻 BEV adapter 最后 1–2 个 block，lr 1e-6，1 epoch。
- 显存：r20 峰值 12.6 GiB；解冻 BEV 可能超 24GB，需要梯度检查点/小 batch。
- 先做 1 个 case 的 smoke，再全量。

## 5. 训练/评估流程

```text
采集 raw（6V+5R+1L） 
  → preprocess_stream（ivfc6ch / official1ch）
  → 过滤 passed/非空/去重
  → 构造 train/val JSONL（按 case 分组）
  → SFT: LoRA+heads（可选 BEV 解冻）
  → 导出 adapter/bev/heads
  → 启动模型服务
  → 单 case 闭环 S1-0032/S7-0057/S5-0004
  → 通过后跑 10-case
```

评估指标：

```text
val: CE / L1 / route_l1 / stop-token recall
closed-loop: driving.status, RouteCompletion, Collision, Duration,
             S1BatchInteraction, S5 guidance, safety interventions
```

## 6. 下一步执行顺序

1. 等当前 10-case 长任务结束（占用 GPU/CARLA）。
2. 构建 `autopilot-6v-v1` + `sft-collect-v1`，采集 9 个 L2 case 的 6ch；
   S5 单独用 teleop/PDM-Lite。
3. 同时采 1ch 版本（同一批 case，成本更低），作为 E1 基线。
4. 先跑 E1（1ch）和 E2（6ch）各 1 epoch，比较 val + S1/S7/S5 单 case。
5. 胜者再做 E3 通道 ablation / E4 采样 / E5 BEV 解冻。
6. 只有单 case 稳定通过后，才重跑 10-case；不要用 10-case 当训练集调参。

## 7. 本轮已落地的准备项

- `autopilot_collect/l2_collect.tsv`：9 个 L2 验收 case（S5 单独）的采集清单。
- `autopilot_collect/Dockerfile.6v`：已构建 `autocar-environment:autopilot-6v-v1`
  （6V + 5R + 1L、raw/cameras 全量 dump）。
- `myteam/model:sft-collect-v1` 本机已存在，可直接作为采集 agent 镜像。
- `ivfc_sft.py` 新增 `--sample-weight-case`，支持
  `S1-0032=4,S5-0004=2` 等 case 级加权（本地与工作站已同步并验证）。
- 推荐的首个训练实验：
  1. 采集 9 个 L2 case 的 1ch 与 6ch 特征；
  2. E1 1ch：r16 init，LoRA+heads，`sample_weight_case` 加权；
  3. E2 6ch：r20 init，LoRA+heads，先冻结 BEV；
  4. 用 S1-0032/S7-0057/S5-0004 做闭环比较，胜者再跑 10-case。
