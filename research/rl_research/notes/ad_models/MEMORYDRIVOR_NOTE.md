# MemoryDrivoR / DrivoR：有 B2D agent 和权重，但它是审计基线，不是 S7 候选

更新：2026-12-13  
来源：`boschresearch/MemoryDrivoR`（main，commit `f63c2ff0`）、arXiv **2608.31029**、alphaXiv/OpenReview 指标页。只读/CPU 扫描；未跑 CARLA/GPU、未下载权重/记忆库。  
结论先行：MemoryDrivoR（NeurIPS 2026）是**用历史记忆而不是当前场景**做规划的审计基线；公开仓库有真实 CARLA/Bench2Drive agent、checkpoint 和 22.2GB memory bank。但 **B2D DS 34.7 / SR 9.5**，远低于 S7 候选；**AGPL-3.0** 是提交镜像的硬 blocker；4 相机 FOV70/110 也不是 fixed-rig drop-in。只进 watchlist，不作为 S7/S5 候选。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | Driving on Memory |
| 会议 | **NeurIPS 2026** |
| arXiv | **2608.31029** |
| 代码 | `boschresearch/MemoryDrivoR` |
| License | **AGPL-3.0** |
| 基座 | DrivoR（DINOv2 backbone + transformer decoder） |
| B2D agent | 有（`bench2drive/scripts/b2d/drivor_b2d_agent.py`） |
| 权重 | base DrivoR B2D **295.4 MB**；MemoryDrivoR B2D **310.1 MB**；ego-only **273.2 MB** |
| Memory bank | **22.2 GB**（`memory_bank_b2d.pt`） |
| 环境 | Python 3.10；CARLA + Bench2Drive + Bench2DriveZoo |

---

## 2. 方法

- 用**历史驾驶记忆**（episodic memory）而不是当前场景做轨迹预测；
- 论文目的不是刷榜，而是审计 benchmark：如果只用记忆就能得到高分，说明 benchmark 可能没有真正要求模型理解动态场景；
- NAVSIMv1 PDMS 91.1，但 B2D 掉到 **DS 34.7 / SR 9.5**；
- 论文明确说 driving from memory 在 Bench2Drive/RealEngine 上性能下降更大。

---

## 3. B2D agent 契约

`b2d_config.py`：

```python
B2D_CAMERA_ORDER = (
    "CAM_FRONT",
    "CAM_FRONT_LEFT",
    "CAM_FRONT_RIGHT",
    "CAM_BACK",
)
modality = dict(
    use_camera=True,
    use_lidar=False,
    use_radar=False,
    use_map=False,
    use_external=False,
)
```

`b2d_agent.py::sensors()`：

| 传感器 | 数量 | 参数 |
|---|---:|---|
| RGB | 4 | front 0.80/0/1.60 FOV70；front left/right 0.27/±0.55/1.60 FOV70；back -2.0/0/1.60 FOV110 |
| LiDAR | 0 | — |
| Radar | 0 | — |
| IMU/GNSS/SPEED | 1 each | — |
| TOP_DOWN | 1 | 1600×900 FOV110，**debug，不进模型** |

模型输入是 4 路相机 + ego status；没有 LiDAR/radar/map。

---

## 4. 与 fixed-rig 的差距

| 项 | MemoryDrivoR | fixed-rig |
|---|---|---|
| 相机数 | 4 | 6 |
| 前视 | FOV70 | FOV64.31–64.96 |
| 侧视 | FOV70 | FOV64.31–64.96 |
| 后视 | FOV110 | FOV89.34 |
| LiDAR | 无 | 1 |
| 记忆库 | 22.2 GB | 无 |
| License | AGPL-3.0 | — |

即使只取 4 路相机，也要处理 FOV70→64.5、后视 110→89.3、相机位置差异；记忆库 22.2GB 也不适合随镜像分发。

---

## 5. 指标

Bench2Drive 220（论文/第三方报告，**未在本机复现**）：

| Method | Cam | Memory | SR ↑ | DS ↑ |
|---|---|---:|---:|---:|
| DrivoR* | ✓ | ✗ | 30.5 | **61.0** |
| DrivoR*（无相机） | ✗ | ✗ | 2.4 | 11.6 |
| **MemoryDrivoR** | ✗ | ✓ | **9.5** | **34.7** |

对比 S7 候选：

- SparseDriveV2 89.15/70.00；
- SafeDriveVLA 87.29/68.18；
- SimLingo 86.08/65.78；
- MemoryDrivoR 34.7/9.5，差距很大。

---

## 6. 为什么不做 S7/S5

1. **分数低**：DS 34.7/SR 9.5，远低于 S7 候选；
2. **AGPL-3.0**：网络 copyleft，提交镜像/分发风险高；
3. **22.2GB memory bank**：体积和部署复杂度都不合适；
4. **审计基线**：论文目标是证明 benchmark 可被记忆“刷分”，不是生产驾驶模型；
5. **4V/FOV70/110**：与 fixed-rig 6V/FOV64.5/89.3 差异大；
6. 没有 S5 施工场景能力。

---

## 7. CPU-only 校验

```text
OK: MemoryDrivoR / DrivoR contract (CPU only).
  NeurIPS 2026, AGPL-3.0; B2D agent + checkpoints + 22.2 GB memory bank
  B2D paper: MemoryDrivoR DS 34.7 / SR 9.5; base DrivoR* 61.0 / 30.5
  4 cameras FOV70/70/70/110, no LiDAR/radar/map; TOP_DOWN is debug only
  fixed-rig: 6 cameras 1600x900 FOV64.31-64.96 -> 4V/FOV70-110 not drop-in
  => auditing baseline; AGPL + low B2D + memory bank -> watchlist, not S7/S5
```

测试：`experiments/ad_models/test_memorydrivor_contract.py`。

---

## 8. 参考

- <https://github.com/boschresearch/MemoryDrivoR>
- <https://arxiv.org/abs/2608.31029>
- 本地快照：`repos/ad_models/memorydrivor/`
- `SPACEDRIVE_BEVDRIVER_NOTE.md`、`SUMMARY.md` S7 候选表
