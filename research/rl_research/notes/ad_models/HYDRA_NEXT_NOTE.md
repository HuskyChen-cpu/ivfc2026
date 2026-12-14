# Hydra-NeXt：CC BY-NC-ND 4.0，6V B2D 73.9/50.0，只能做 benchmark 参考

更新：2026-12-13  
来源：`woxihuanjiangguo/Hydra-NeXt`（master，commit `3c01c8f0`）、arXiv **2503.12030**、README/LICENSE/agent/config。只读/CPU 扫描；未跑 CARLA/GPU、未下载权重。  
结论先行：Hydra-NeXt（ICCV 2025）有完整 B2D 代码和 HF checkpoint，6V camera-only，输出 6×2 + 15×2 控制路点；但 **license 是 CC BY-NC-ND 4.0**（非商业、禁止衍生），**B2D DS 73.9/SR 50.0** 也低于 6V 第一梯队。只做 benchmark/reference，不能进提交镜像，也不是 S7/S5 候选。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | Hydra-NeXt: Robust Closed-Loop Driving with Open-Loop Training |
| 会议 | **ICCV 2025** |
| arXiv | **2503.12030** |
| 代码 | `woxihuanjiangguo/Hydra-NeXt`，commit `3c01c8f0` |
| License | **CC BY-NC-ND 4.0** |
| B2D | **DS 73.9 / SR 50.0**（论文） |
| 权重 | Hugging Face `Zzxxxxxxxx/HydraNeXt/hydra_next.pth` |
| 基座 | VAD / Bench2DriveZoo |
| CARLA | 0.9.15（B2D） |

---

## 2. 传感器契约

`team_code/hydra_next_agent.py::sensors()`：

| 传感器 | 数量 | 参数 |
|---|---:|---|
| RGB | 6 | 1600×900；front/left/right/back-left/back-right FOV70；back FOV110 |
| LiDAR | 0 | **不请求**；只用硬编码 `lidar2img/lidar2ego` 做几何 |
| Radar | 0 | — |
| IMU/GNSS/SPEED | 1 each | — |
| BEV debug | 1 | 512×512 FOV50；仅可视化 |

camera-only，与 HiP-AD 类似。

---

## 3. 输出契约

`agent.py`：

```python
all_out_truck = output_data_batch[0]['pts_bbox']['ego_fut_pred'].cpu().numpy()
...
pidcontroller.control_pid(out_truck, speed, local_command_xy)
```

另有：

```python
ctrl_waypoints = output_data_batch[0]['pts_bbox']['ctrl_waypoints']
brake / throttle / steer  # 离散控制类
dp_seq                     # drive-path 选择
```

- `ego_fut_pred` 是 **6×2** 轨迹；
- `ctrl_waypoints` 是 **15×2** 控制路点；
- 还融合 brake/throttle/steer 分类和 DP 选择；
- 不是简单的单一 6×2 输出；接 AutoMoT 需要适配/融合逻辑。

---

## 4. 与 fixed-rig 的差距

| 项 | Hydra-NeXt | fixed-rig |
|---|---|---|
| 相机数/名字 | 6，名字匹配 | 6 |
| 前/侧 FOV | 70 | 64.31–64.96 |
| 后视 FOV | 110 | 89.34 |
| front x/z | 0.80 / 1.60 | 0.307 / 1.477 |
| back x/z | -2.00 / 1.60 | -1.365 / 1.546 |
| LiDAR | 无 | 1（Hydra-NeXt 不用） |
| BEV debug | 512×512 FOV50 | 无（仅可视化） |

6V 名字匹配，但 FOV/K/位置不同；camera-only 省掉 LiDAR 复制。

---

## 5. 为什么不做 S7/S5

1. **License**：CC BY-NC-ND 4.0，非商业、禁止衍生；不能进提交镜像/产品；
2. **分数低**：DS 73.9/SR 50.0，低于 SparseDriveV2 89.15/70.00、AlignDrive 89.07/73.18、SafeDriveVLA 87.29/68.18、HiP-AD 86.77/69.09；
3. **输出复杂**：6×2 + 15×2 + 控制类 + DP，接 AutoMoT 需要额外融合；
4. 没有 S5 施工场景能力。

只做 benchmark/reference，不投入 S7/S5。

---

## 6. CPU-only 校验

```text
OK: Hydra-NeXt contract (CPU only).
  ICCV 2025, B2D DS 73.9 / SR 50.0 (paper)
  6 cameras 1600x900 FOV70/110 + IMU/GNSS/SPEED; no LiDAR/radar
  output ego_fut_pred (6x2) + ctrl_waypoints (15x2) + control classes
  license CC BY-NC-ND 4.0 -> non-commercial, no derivatives
  fixed-rig FOV70 vs 64.3-65.0, back 110 vs 89.3 -> K/FOV risk
  => benchmark/reference only; not an S7/S5 submission candidate
```

测试：`experiments/ad_models/test_hydra_next_contract.py`。

---

## 7. 参考

- <https://github.com/woxihuanjiangguo/Hydra-NeXt>
- <https://arxiv.org/abs/2503.12030>
- 本地快照：`repos/ad_models/hydra_next/`
- `HIPAD_NOTE.md`、`ALIGNDRIVE_NOTE.md`
