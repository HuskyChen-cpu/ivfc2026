# DeLL：ECCV 2026、MIT、B2D 86.86/68.63，但 1V+LiDAR 不是 fixed-rig drop-in

更新：2026-12-14  
来源：`Mooncakebro/DeLL`（main）、arXiv **2603.14354**（ECCV 2026）、README/config/sensor_agent。只读/CPU 扫描；未跑 CARLA/GPU、未下载权重。  
结论先行：DeLL（ECCV 2026，**MIT**）是基于 CARLA Garage/TransFuser++ 的 lifelong E2E 框架；B2D full-data **DS 86.86 / SR 68.63 / multi-ability 68.90**，lifelong 74.69/50.73；论文报告推理 **1.69GB / 26.29ms**，效率很有吸引力。但它使用 **1 路前视 1024×512 FOV110 + LiDAR**（LiDAR 在 `(0,0,2.5)`、yaw **-90°**），fixed-rig 是 **6V 1600×900 FOV64–89 + LiDAR**（`(-0.45,0,1.81)`、yaw≈0）；传感器契约差太大，不是 drop-in。且**没有最终 B2D checkpoint 发布**，只有 pretrained backbone + mini dataset + 训练脚本；只进 watchlist/效率参考。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | Deconfounded Lifelong Learning for Autonomous Driving via Dynamic Knowledge Spaces |
| 会议 | **ECCV 2026** |
| arXiv | **2603.14354** |
| 代码 | `Mooncakebro/DeLL`（main） |
| License | **MIT**（root；dataset CC BY 4.0） |
| 基座 | CARLA Garage / TransFuser++，CARLA 0.9.15，Bench2Drive 220 |
| 方法 | DPMM 轨迹/融合特征知识空间 + front-door 因果调整 + evolutionary trajectory decoder |
| 训练 | full-data：4×L40、batch 64、约 64h |

---

## 2. B2D 结果（paper，未复现）

| 设置 | DS | SR (%) | Multi-Ability (%) |
|---|---:|---:|---:|
| DeLL full-data | **86.86** | **68.63** | **68.90** |
| DeLL lifelong（after 5 abilities） | 74.69 | 50.73 | 52.08 |

对比：

| 模型 | DS | SR |
|---|---:|---:|
| HiP-AD | 86.77 | 69.09 |
| **DeLL** | **86.86** | **68.63** |
| AlignDrive | 89.07 | 73.18 |
| SparseDriveV2 | 89.15 | 70.00 |

DeLL DS 略高于 HiP-AD，但 SR 略低；仍低于 SparseDriveV2/AlignDrive。

效率（论文报告，未实测）：

```text
inference VRAM: 1.69 GB
forward:        26.29 ms  (~38 Hz)
```

这是 3090 友好的量级，但依赖 1V+LiDAR 输入和 TransFuser++ 预处理；不能直接套到 fixed-rig 6V。

---

## 3. 传感器契约

`core_team_code/config.py`：

```python
self.camera_pos = [-1.5, 0.0, 2.0]
self.camera_rot_0 = [0.0, 0.0, 0.0]
self.camera_width = 1024
self.camera_height = 512
self.camera_fov = 110
self.cropped_height = 384
self.cropped_width = 1024

self.lidar_pos = [0.0, 0.0, 2.5]
self.lidar_rot = [0.0, 0.0, -90.0]
self.lidar_points_per_second = 600000
```

`team_code/sensor_agent.py`：

```python
for camera_pos in ['front']:
    ...
sensors.append({'type': 'sensor.lidar.ray_cast', ...})
```

即：**1 路前视 + 1 LiDAR，无 radar**。

fixed-rig 对比：

| 项 | DeLL | fixed-rig |
|---|---|---|
| 相机 | 1× 1024×512 FOV110 | 6× 1600×900 FOV64.3–89.3 |
| 前视 FOV | 110° | 64.56°（2.26× 差） |
| 相机位置 | (-1.5, 0, 2.0) | 见 rig；前视位置不同 |
| LiDAR | (0,0,2.5), yaw -90° | (-0.45,0,1.81), yaw≈-0.12° |
| radar | 无 | 5× |

结论：不能只换标定；FOV/相机数量/LiDAR 安装角/位姿都不同，需要重训练或至少大规模 fine-tune。若强行只用 fixed-rig 前视 + LiDAR，视觉分布和 LiDAR BEV 都会偏。

---

## 4. Checkpoint 状态

- GitHub **没有 release**（`releases=0`）；
- README 的 `Dell_material` 提供 **mini dataset + pretrained backbone**，最终 B2D 模型由 `core_team_code/online_dpmm/my_train_ability_wTFFdeQtd_online.py` 训练产生；
- `TEAM_CONFIG` 需要目录里含 `config.json` + `latest.pth`；
- **未找到最终 B2D checkpoint 直链**；
- 复现 86.86 需要 4×L40 约 64h（full-data），3090 不现实；只能等作者发布或做小规模 fine-tune。

---

## 5. CPU-only 校验

```text
OK: DeLL contract (CPU only).
  ECCV 2026, MIT; built on CARLA Garage/TransFuser++
  B2D full-data: 86.86/68.63 (multi-ability 68.90)
  B2D lifelong:  74.69/50.73
  sensor: 1 camera 1024x512 FOV110 + LiDAR at (0,0,2.5), yaw -90
  paper inference: 1.69 GB / 26.29 ms (<100 ms)
  no final B2D checkpoint release; training script only
  fixed-rig 6V 1600x900 FOV64-89 + LiDAR (-0.45,0,1.81) yaw~0 -> not a drop-in
  => watchlist / efficiency reference; not S7
```

事实文件：`repos/ad_models/dell/FACTS.json`。  
测试：`experiments/ad_models/test_dell_contract.py`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- DeLL 的 B2D full-data 86.86/68.63、lifelong 74.69/50.73（论文）；
- 传感器是 1V 1024×512 FOV110 + LiDAR（源码）；
- 与 fixed-rig 6V/1600×900/FOV64–89/LiDAR 位姿差异大；
- 没有最终 B2D checkpoint release，只有训练脚本/backbone；
- 论文报告 1.69GB/26.29ms。

### 没证明

- 本地复现指标；
- 真实 3090 延迟/显存；
- 1V 前视 + fixed-rig LiDAR 的可迁移性（未 fine-tune）；
- checkpoint 是否后续发布；
- CARLA 闭环。

---

## 7. 参考

- <https://github.com/Mooncakebro/DeLL>
- <https://arxiv.org/abs/2603.14354>
- `repos/ad_models/dell/{README.md,LICENSE,core_team_code_config.py,team_code_sensor_agent.py,FACTS.json}`
- `experiments/ad_models/test_dell_contract.py`
- `SPARSEDRIVEV2_NOTE.md`、`ALIGNDRIVE_NOTE.md`、`HIPAD_NOTE.md`
