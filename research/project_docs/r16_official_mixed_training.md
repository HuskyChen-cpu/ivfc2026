# r16 official mixed: 10,679 行 / 116 case

## 数据与配置

- 数据：`sft_data/r16_official_mixed.jsonl`
  - 10,679 行 / 116 case；train 10,510 / 113，val 169 / 3
    (`S1-0081,S2-0033,S7-0081`)
  - features：`/media/.../tmp/datasets/sft_data_r16/official_features/`
  - 全量校验：10,679/10,679 个 `.pt` 都是
    `bev_grid=(1,256,256)` + `bev_channel_names=['lidar_occupancy']`，
    无缺失、无全零、无 NaN；`SFTJsonlDataset` 10,679 / skipped 0。
- 配置：`third_party/AutoMoT-release/train/configs/ivfc_sft_r16_official_mixed.yaml`
  - 起点：`sft_out_r14_official/final`（不继承 r15）
  - `bev_channels: 1`，官方 1ch BEV 加载 1146/1146 后冻结，不导出
  - LoRA 继续：lr 1.5e-5
  - 解冻 `route_head,waypoints_head,velocity_head`，`head_lr: 5e-6`
  - UE / AE backbone / BEV 全冻结
  - batch1 × grad_accum16，1 epoch，val/save 每 50 个 optimizer step
- class weights 按实际 token：
  - `straight -> accelerate / constant`
  - `turn -> left / right`
  - `stop -> stop`
  - 无 `slow`；全量日志 `命中={'straight': 10, 'turn': 7, 'stop': 4}`，无未命中 warning。

## 冒烟

- 完整 JSONL：`SFTJsonlDataset` 10,679 行 / skipped 0；split 10,510 train / 169 val。
- 小样本冒烟（`sft_data/r16_smoke.jsonl`，8 行 / 3 case）：
  - 官方 BEV 1146/1146，1ch `(1,256,256)`，无 OOM
  - heads 16 tensors / 9,516,547 params 参与训练
  - 峰值 12.59 GiB；3 个 optimizer step 后 val
    `ce=4.4155 l1=0.3419 route_l1=3.4366`
- 日志：`/tmp/opencode/r16_smoke.log`

## 训练结果

- 可训练参数：17,257,987 = 7,741,440 LoRA + 9,516,547 heads；
  UE/BEV/other 均为 0。
- 峰值显存：12.60 GiB（13527086080 bytes），无 OOM。
- 时长：2026-12-10 23:22:33 → 2026-12-11 00:55:29，约 93 分钟；668 optimizer step。
- 产物：
  - `sft_out_r16_official_mixed/final/adapter_model.safetensors`
  - `sft_out_r16_official_mixed/final/head_params.safetensors`
  - `sft_out_r16_official_mixed/final/sft_args.json`
    (`head_params_exported=true`, `head_params_count=16`)

Validation（169 行 / 3 case）：

| opt step | CE | traj L1 | route L1 | total |
|---:|---:|---:|---:|---:|
| 50 | 5.7672 | 0.4533 | 3.4232 | 9.6437 |
| 100 | 5.0131 | 0.4172 | 3.3742 | 8.8045 |
| 150 | 4.2800 | 0.3908 | 3.3541 | 8.0248 |
| 200 | 3.6340 | 0.3761 | 3.3230 | 7.3331 |
| 250 | 2.3980 | 0.3552 | 3.2939 | 6.0471 |
| 300 | 1.3395 | 0.3412 | 3.2674 | 4.9480 |
| 350 | 0.8459 | 0.3363 | 3.2474 | 4.4297 |
| 400 | 0.7905 | 0.3343 | 3.2236 | 4.3484 |
| 450 | 0.6941 | 0.3306 | 3.1948 | 4.2195 |
| 500 | 0.6358 | 0.3269 | 3.1636 | 4.1263 |
| 550 | 0.6401 | 0.3232 | 3.1399 | 4.1032 |
| 600 | 0.6068 | 0.3207 | 3.0602 | 3.9878 |
| 650 | 0.6217 | 0.3256 | 2.8845 | 3.8317 |
| epoch end | **0.6085** | **0.3243** | **2.8510** | **3.7838** |

与 r14 final（CE 5.0617 / traj L1 0.4360 / route L1 3.3864）：

- CE：5.0617 → 0.6085（**-88.0%**）
- traj L1：0.4360 → 0.3243（**-25.6%**）
- route L1：3.3864 → 2.8510（**-15.8%**）
- total：8.8841 → 3.7838（-57.4%）

route L1 是单调下降的（3.4232 → 2.8510），不是 r15 那种几乎不动；
本轮 head_lr 5e-6 明显比 r15 的 2e-6 更有效。

## S7 闭环 A/B

方式：本地 controller + `myteam/model:remote-v4`，1ch
`IVFC_BEV_MODE=1ch`；服务端 `bev_source=lidar_bev`、`bev_shape=[1,256,256]`。
A = r14 LoRA only；B = r16 LoRA + `head_params.safetensors`。
`/health` 分别确认 `weights_source=lora` / `heads+lora`。

| variant | case | level | driving | steps | safety interventions | controller rc |
|---|---|---|---:|---:|---:|---:|
| r14 | S7-0196 | L1 | task_failed | 1066 | 210 | 0 |
| r14 | S7-0033 | L3 | **passed** | 1015 | 206 | 0 |
| r14 | S7-0035 | L5 | task_failed | 1012 | 206 | 0 |
| r16 | S7-0196 | L1 | task_failed | 1123 | 225 | 0 |
| r16 | S7-0033 | L3 | **passed** | 1022 | 211 | 0 |
| r16 | S7-0035 | L5 | **passed** | 1034 | 210 | 0 |

结果目录：
`autopilot_collect/closed_loop_runs/r16_ab_20261211T005612/ab_summary.json`

解释：
- **L5（S7-0035）从 r14 的 task_failed 变为 r16 的 passed**，是本轮最明确的正向信号。
- L3（S7-0033）保持 passed；L1（S7-0196）两边都 task_failed，未改善。
- 安全层介入次数基本持平（206–225），没有 r15 那种 1800+ 次异常刹车。
- 结论：r16 在离线 val 和 S7 L5 上都优于 r14；但 L1 仍失败，不能宣称全面超过 r14。
  若需要替换默认权重，建议再跑更多 S7/L1 与跨场景 case；当前 r16 可作为首选候选。

## 复现

```bash
# 训练
cd /home/root1/桌面/autocar/Open_Docker
setsid -f bash tools/r14_train.sh train/configs/ivfc_sft_r16_official_mixed.yaml \
  > /tmp/opencode/r16_train.log 2>&1 < /dev/null

# 手动起服务
setsid -f bash tools/r16_service.sh r16 /tmp/opencode/r16_service_r16.log

# S7 L1/L3/L5 A/B（本地 controller；自动起停服务）
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker
bash tools/r16_closed_loop_ab.sh
```

训练终端页面：`tools/train_terminal.py` 已切到
`/tmp/opencode/r16_train.log`、baseline r14、1 epoch / 10,679 samples；
现有后台刷新循环会持续更新 `tools/review_videos/train_terminal.html`。
