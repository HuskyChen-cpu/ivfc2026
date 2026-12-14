# r17 自动优化训练闭环计划

目标：S7 L1 (`S7-0196`)、L3 (`S7-0033`)、L5 (`S7-0035`) 全部 passed；否则在预算内明确停在数据/方法限制。

## 主验收口径（2026-12-11 更新）

固定 L2 九场景测试集：`autopilot_collect/l2_suite.tsv`

`S1-0032, S2-0012, S3-0002, S4-0002, S5-0004, S6-0003, S7-0057, S8-0032, S9-0006`

- 9 个里 **≥8 passed** = 通过；**5–7** = 及格但继续调；**<5** = 不及格/数据方法限制。
- `S5-0004` 允许失败；其余 8 个必须全过才达到 8/9。
- passed 定义：闭环 `driving=passed`，`CollisionTest.actual=0`，route completion 100，
  且无异常刹车（safety > 1000 或 brake>=0.9 连续 >=400 帧视为异常）。
- 原 S7 L1/L3/L5 保留为回归参考，不再作为主验收。
- 每个候选训练后先跑 `tools/r17_l2_suite.sh`，输出 `l2_summary.{tsv,json}`。

## 当前 best

- r16 final：`sft_out_r16_official_mixed/final`
  - offline val：CE 0.6085 / traj L1 0.3243 / route L1 2.8510
  - S7 A/B：L1 failed，L3 passed，L5 passed
- r14 仍是默认部署权重；r15 已确认闭环退化，不继承。
- 数据：`sft_data/r16_official_mixed.jsonl` 10,679 行 / 116 case（train 10,510 / 113，
  val 169 / 3）。
- 单卡 3090，训练与 CARLA 闭环串行，不并行。

## 代码支持检查

r17 开始前检查 `ivfc_sft.py`：warmup/cosine/grad_clip/Adam beta2/Huber 都没有实现。
已做最小增量、默认关闭/默认 l1 保持旧配置不变：

- `--warmup-steps`、`--lr-schedule {constant,cosine}`、`--min-lr-ratio`
- `--grad-clip`（optimizer.step 前 `clip_grad_norm_`）
- `--adam-beta1` / `--adam-beta2`
- `--traj-loss-type {l1,huber,smooth_l1}`、`--route-loss-type`、`--loss-delta`
  - 训练脚本把类型经 `ivfc_model_adapter` 传给 `AutoMoT.forward`；
  - 默认 `l1` 时与原实现逐项一致。
- 独立 `--head-lr` 已存在（r15 加入）。

## 实验矩阵（最多 4 个训练实验）

| 实验 | 变量 | 起点 | 关键参数 | 输出 |
| --- | --- | --- | --- | --- |
| E1 | 低 LoRA lr + warmup/cosine/grad_clip/beta2 | r14 | lr 5e-6, head_lr 5e-6, warmup 100, cosine, clip 1.0, beta2 0.95 | `sft_out_r17_e1_lowlr_cosine` |
| E2 | E1 + Huber/SmoothL1 traj+route | r14 | 同 E1，`traj_loss_type=smooth_l1`, `route_loss_type=smooth_l1`, delta 1.0 | `sft_out_r17_e2_huber` |
| E3 | 采样/数据权重：S7 L1、turn/stop 加权 | r16 best | 从 r16 adapter+heads 低 lr 继续，或加权采样 | `sft_out_r17_e3_weighted` |
| E4 | 仅在前 3 个方向有明确信号时使用 | 视情况 | 单变量微调（lr/数据/head lr 三选一） | `sft_out_r17_e4_*` |

预算：每个 1 epoch；每次先 2–4 step 冒烟，再完整训练；训练完跑 S7 L1/L3/L5 A/B。
连续 2 个实验无改善则停止，汇报数据/方法限制。

判定：
- 成功：L1/L3/L5 全部 passed，无明显碰撞，安全介入不异常 -> 新 best。
- 失败：任何 case failed；保留全部结果，只改一个主要策略再试。
- 不并行训练/闭环；每次实验独立 config + 输出目录，不覆盖 r14/r16。

## 每个候选的固定流程

1. 独立 config + 输出目录；先 2–4 step 冒烟（`sft_out_r17_*_smoke`）。
2. `setsid` 启动 1 epoch 全量训练；只保留一个训练进程。
3. 训练结束跑 L2 suite：
   ```bash
   ADAPTER=/home/root1/.../sft_out_r17_e1_lowlr_cosine/final \
   HEAD=/home/root1/.../sft_out_r17_e1_lowlr_cosine/final/head_params.safetensors \
   TAG=e1 bash tools/r17_l2_suite.sh
   ```
4. 根据 `l2_summary.json` 的 `passed_count/verdict` 决定：
   - ≥8：停止并汇报通过；
   - 5–7：进入下一个单变量策略；
   - <5：停止，检查数据/输入/闭环，不盲目加实验。
5. 连续 2 个实验 no improvement（passed_count 不增加）即停止，明确数据/方法限制。

## 当前执行状态（2026-12-11 07:24）

- E1 已完成：`sft_out_r17_e1_lowlr_cosine`；val CE 5.7102 / L1 0.4302 /
  route 3.3959，明显差于 r16（0.6085/0.3243/2.8510）-> E1 失败。
- E1 的 public-v1 L2 S1/S2 均 20min 超时（route 40.2%/27.94%，collision 0）；
  r16 public-v1 S1 30min 超时（4781 steps，safety 1490）。
- lean 无效原因已确认：`IVFC_AUTOPILOT_COLLECT=1` 走 BasicAgent；
  已建 `autopilot-eval-lean-v1`（collect=0），S1-0032 确实调用模型
  （618 infer），但 15min timeout（2556 steps，safety 656）。
- public-v1 r16 S1 30min timeout；9-case suite 仍不可跑。
- 按 <5 规则暂停 E2/E3，先修闭环环境/延迟/输入；详见
  `docs/r17_l2_suite_findings.md`。

## E1 命令

```bash
# smoke
cd /home/root1/桌面/autocar/Open_Docker/third_party/AutoMoT-release
python -u train/ivfc_sft.py --config train/configs/ivfc_sft_r17_e1_smoke.yaml

# full
cd /home/root1/桌面/autocar/Open_Docker
setsid -f bash tools/r14_train.sh train/configs/ivfc_sft_r17_lowlr_cosine.yaml \
  > /tmp/opencode/r17_e1_train.log 2>&1 < /dev/null

# S7 A/B (r16 best vs E1)
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker
TAG=e1 bash tools/r17_closed_loop_ab.sh
```
