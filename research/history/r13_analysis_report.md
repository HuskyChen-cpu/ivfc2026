# r13 前期分析报告（论文 / 代码 / 数据三方核对）

## 1. 论文核实（2603.14851v3.pdf）

- §3.2 / §4.1：每个样本 **4 帧历史 RGB，2Hz 采样**，预测 3 秒未来轨迹。
- §3.2 Fig.2 / 表 3：轨迹由 **6 个 temporal waypoints（0.5s 间隔）+ 20 个 spatial route points** 组成。
- §3.2 训练损失：AE 对 temporal 和 spatial **分别计算 L1**：
  `L_traj = (1/M)Σ L1(y_pred,y_gt) + (1/N)Σ L1(ȳ_pred,ȳ_gt)`。
- 结论：用户指出的两处 r12 工程错误属实。

## 2. 训练代码核对

- `ivfc_sft.py::compute_sft_loss` 只有 `CE(decision) + traj_weight * L1(traj[6,2])`。
- 数据 spec 只有 `prompt / decision_token / traj / bev_feature`，没有 spatial route 字段。
- `ivfc_model_adapter.py` 已经内置 `ROUTE_QUERY_TOKENS = 20`、`route_loss_indexes`，
  真实 `AutoMoT.forward` 在传入 `route_gt` 时会计算 `F.l1_loss(pred_routes, route_gt)`。
  → **模型侧 20 个 route query 已存在，缺的是数据标签和 batch 里的 `route_gt`**，
  所以这 20 个 query 目前在训练中几乎没有监督信号，直接导致“直行狂魔”。
- `history_rgb`：adapter 缺字段时用 **全零填充**；推理侧 `ObservationBuffer.rgb_sequence`
  在 warmup 不足 4 帧时只用不同帧，**不做当前帧复制补齐**，并记录 `history_degraded=true`。
  → 训练全零 / 推理不足且不同，时序分布不一致。

## 3. 数据核对

- `backup_ws/data/sft_data/r12_mixed.jsonl`：9127 行、94 个 case。
- 字段：`prompt / decision_token / traj(6×2) / bev_feature / source_frame / case_id / source`。
- **含 `spatial_route_points` 的行数 = 0**。
- 但原始数据可复原 20 点：
  - `expert.jsonl` 有 `ego.{x,y,yaw}` 与 `frame_id`；
  - 对应 case 的 `runtime_route.xml` 有世界坐标 dense waypoints；
  - 可复刻 `ivfc_agent/route.py::ego_route(horizon_m=35, step_m=1)` 生成 20 个 ego 系空间点。
  → 不需要重新采集即可补标签。

## 4. 结论与 r13 方案

1. **历史帧**：推理端改为不足 4 帧时用当前帧复制填充 `[f0,f0,f0,f0]`；
   训练端 `history_rgb` 仍为全零占位（原始数据无 RGB 历史帧），这一限制如实记录。
2. **空间点损失**：离线从 `expert.jsonl + runtime_route.xml` 生成 `spatial_route_points[20,2]`，
   写入 `r13_mixed.jsonl`；训练 spec 增加 route 字段，batch 传入 `route_gt`，
   `compute_sft_loss` 增加 20 点 L1。
3. **r13 配置**：rank32/alpha64；Loss = decision CE + 6点 L1 + 20点 L1；
   `left_aux` 回到 1.0~2.0；max epochs=2（首选 1 epoch ≈ 560 步）；`save_steps=100`；
   每 100 步打印 Train/Val CE 与 L1（含 spatial L1）。
4. **红线**：Train CE <0.2 且 Val CE >1.5 → 立即 kill；Loss NaN → 立即 kill。
5. **验收**：每完成 1 epoch 或 500/1000 步，merge checkpoint 后跑极短 S5 绕障 / S1 起步闭环，
   看是否起步、轨迹 y 是否非零；达标即停，不再跑第 2 epoch。
