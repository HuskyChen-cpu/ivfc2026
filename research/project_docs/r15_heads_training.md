# r15 heads: 解冻 route / waypoints / velocity heads

## 变更

`third_party/AutoMoT-release/train/configs/ivfc_sft_r15_heads.yaml`

- 数据：`sft_data/r14_official.jsonl`（37 case / 1791 行，1ch `lidar_occupancy`）
- 起点：`sft_out_r14_official/final`（rank16 LoRA）
- `bev_channels: 1` + `bev_real_forward: true`，官方 1ch BEV 从 checkpoint
  加载（1146/1146）后冻结，不导出。
- `freeze_ue/ae/base: true`，新增 `unfreeze_heads:
  route_head,waypoints_head,velocity_head`，只解冻这 16 个张量。
- 新增 `head_lr: 2.0e-6`（LoRA 仍为 `lr: 1.5e-5`）；`head_lr` 用独立 AdamW
  param group。官方 head 对 lr 很敏感：先用 1.5e-5 跑了一轮审计，val traj L1
  从 0.44 被推到 0.88，已移到 `sft_out_r15_heads_highlr_audit`。
- `save_steps/val_steps: 10`，2 epochs，batch1 × grad_accum16。
- decision class weight 按实际 token 修正：
  - `straight` -> `accelerate` / `constant`
  - `turn` -> `left` / `right`
  - `stop` -> `stop`
  - 删除无样本的 `slow`
  - 日志：`hit={'straight': 2, 'turn': 2, 'stop': 1}`，无未命中 warning。

训练脚本新增：
- `load_official_bev_state()`（r14 已加）始终把官方 `bev_encoder.*` 装进 1ch adapter；
- `unfreeze_named_params()` + `assert_ae_frozen(allow_patterns=...)`，只放行指定
  head，不放开 AE/backbone；
- `--head-lr` 参数组；
- 保存时额外导出 `head_params.safetensors`（16 tensors）；
- 训练/验证日志追加 `route_l1=`。

部署侧 `sdk/examples/remote_model_service.py` 新增
`IVFC_HEAD_PARAMS_PATH`，在套 LoRA 之前把 head params 装回 base AutoMoT。

## 训练结果

- 可训练参数：`ae` 17,257,987 = 7,741,440 LoRA + 9,516,547 heads；
  `ue` 0、`bev` 0、`other` 0。
- 峰值显存：12.60 GiB（13525849088 bytes），无 OOM。
- 2 epochs / 224 optimizer steps，约 36 分钟。
- 最终产物：
  - `sft_out_r15_heads/final/adapter_model.safetensors`（288 LoRA tensors）
  - `sft_out_r15_heads/final/head_params.safetensors`（16 head tensors）
  - `sft_out_r15_heads/final/sft_args.json`（`head_params_exported=true`）

Validation（169 行 / 3 case）：

| step | CE | traj L1 | route L1 | total |
| --- | ---: | ---: | ---: | ---: |
| 10 | 5.9652 | 0.5305 | 3.4206 | 9.9163 |
| 50 | 5.1096 | 0.4876 | 3.3886 | 8.9858 |
| 100 | 4.3112 | 0.4660 | 3.3686 | 8.1458 |
| epoch1 end | 4.2837 | 0.4618 | 3.3648 | 8.1103 |
| epoch2 end | **3.2538** | **0.4070** | **3.3461** | **7.0069** |

与 r14 final 对比：

- CE：5.0617 -> 3.2538（-35.7%）
- traj L1：0.4360 -> 0.4070（-6.7%）
- route L1：3.3864 -> 3.3461（-1.2%）
- total：8.8841 -> 7.0069（-21.1%）

结论：CE 明显下降，traj L1 小幅下降，**route L1 仅下降 1.2%，不能算“明显下降”**。
route head 的 L1 有约 3.35 的尺度基线，继续训练收益很小。

## S7 闭环 A/B

真实闭环：本地 controller + `myteam/model:remote-v4`，1ch
`IVFC_BEV_MODE=1ch`，服务端 `bev_source=lidar_bev`、`bev_shape=[1,256,256]`。
A = r14 LoRA only；B = r15 LoRA + `head_params.safetensors`。
服务 `/health` 分别确认 `weights_source=lora` / `heads+lora`。
`running/run.sh` 实际把 `IVFC_MODEL_PERIOD_STEPS` 固定为 4（A/B 两边一致，
不是混淆变量）；安全层开启（`IVFC_SAFETY_LAYER=1`）。

| variant | case | level | driving | steps | safety interventions | controller rc |
| --- | --- | --- | --- | ---: | ---: | ---: |
| r14 | S7-0196 | L1 | task_failed | 1069 | 212 | 0 |
| r14 | S7-0033 | L3 | **passed** | 1035 | 210 | 0 |
| r14 | S7-0035 | L5 | task_failed | 1060 | 212 | 0 |
| r15 | S7-0196 | L1 | task_failed | 1052 | 209 | 0 |
| r15 | S7-0033 | L3 | **task_failed** | 1087 | 219 | 0 |
| r15 | S7-0035 | L5 | report failed / cancelled | 2676 | 1827 | 3 |

A/B 输出：`autopilot_collect/closed_loop_runs/r15_ab_20261210T212532/ab_summary.json`

解释：
- r15 没有在闭环上超过 r14；S7-0033 从 passed 退化为 task_failed。
- S7-0035 在 r15 下出现长时间刹车/阻塞：2676 步、1827 次安全层介入，controller rc=3。
- 因此 r15 heads 目前**不建议替代 r14** 作为默认部署权重；它只在离线 val 上
  改善了 CE/小幅 traj L1，route 改善很小，闭环行为反而退化，存在过拟合/分布偏移。
- 训练本身成功（无 OOM/无字段错误/1ch 正常），负结果已如实记录。

## 复现

```bash
# 训练
cd /home/root1/桌面/autocar/Open_Docker
setsid -f bash tools/r14_train.sh train/configs/ivfc_sft_r15_heads.yaml \
  > /tmp/opencode/r15_train.log 2>&1 < /dev/null

# A/B（本地 controller；工作站 service 自动拉起/停止）
bash tools/r15_closed_loop_ab.sh
```
