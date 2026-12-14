# 6 摄像头 / 6ch 数据集盘点（2026-12-14）

## 结论

当前可训练的最大 6V 数据集是 **ws-expand 6ch features**：

```text
路径:
  /media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/
    ws_collect/runs/ws-expand/features/<NNN_case>/

case 目录: 39
带 index.full.jsonl 的 case: 38
完整标签行: 3665
每帧特征: bev_grid (6,256,256) float32 + history_rgb (4,3,256,512)
来源: CARLA fixed-rig 6V + 5R + 1L，carla_autopilot
```

标签在每 case 的 `index.full.jsonl`：`prompt / decision_token / traj / source_frame`。
`traj` 是 6x2 ego 系轨迹。

完整 JSONL 已生成：

```text
/home/root1/桌面/autocar/Open_Docker/sft_data/r20_6ch_full.jsonl
rows=3665, cases=38
spatial_route_points 3173 行；其余 492 行没有 20 点路线标签
```

## 数据完整性

```text
r10_mixed.jsonl: 1372 行，但只有 86 行 6ch .pt 存在
  -> r18 实际 94% 零 BEV，不可用

r19_6ch_valid.jsonl: 3259 行 / 36 case（r13 过滤后的子集）
r20_6ch_full.jsonl: 3665 行 / 38 case（index.full 全量）
```

## 注意

- 原始 6 路相机 JPEG 没有完整保留；现有数据是**预计算 6ch BEV**，
  `history_rgb` 只有前视 4 帧。
- 要再扩大数据，只能重新跑 CARLA 采集（`autopilot_collect` +
  `precompute_automot_features.py`），不能从现有目录恢复全部 6V 原图。
- `precomputed/high_quality` 的 S1-0003/S1-0011 是额外小集合；
  `precomputed/S1-0001` 另有少量 6ch 特征。
