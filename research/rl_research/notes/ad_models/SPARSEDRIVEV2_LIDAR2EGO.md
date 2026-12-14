# SparseDriveV2 `lidar2ego`：硬编码 -90° LiDAR 与 fixed-rig 不匹配

更新：2026-12-12  
来源：`repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`、`sdk/ivfc_mkz_scene0061_rig.json`。只读；未跑 CARLA/GPU。  
结论先行：SparseDriveV2 硬编码的 `lidar2ego` 假设 LiDAR 在 `(-0.39, 0, 1.84)`、yaw **-90°**；fixed-rig 的 `LIDAR_TOP` 在 `(-0.4499, 0, 1.8068)`、yaw **-0.12°**。两者 yaw 差约 **89.9°**，x 差 **6cm**，z 差 **3.3cm**。必须用 rig 的 `T_actor_from_sensor_carla` 替换，否则 ego/global pose 和 `lidar2img` 都会不一致。  
> **第 111 轮修正**：这里的 -90° **不是 LiDAR 的物理 yaw**，而是 B2D LiDAR 轴系（x=left, y=forward）相对 CARLA（x=forward, y=right）的轴变换 `C=[[0,1,0,0],[-1,0,0,0],[0,0,1,0],[0,0,0,1]]`。物理安装 yaw 仍是 -0.12°。正确替换是 `rig_lidar2ego_carla @ C`（以及 `lidar2cam_carla @ C` 后转置），**不是直接把 raw rig 矩阵赋给 agent**；见 `SPARSEDRIVEV2_PREPROCESS_CONVENTION.md`。

---

## 1. 硬编码值

`sparsedrive_b2d_agent.py`：

```python
self.lidar2ego = np.array([[ 0. ,  1. ,  0. , -0.39],
                           [-1. ,  0. ,  0. ,  0.  ],
                           [ 0. ,  0. ,  1. ,  1.84],
                           [ 0. ,  0. ,  0. ,  1.  ]])
```

- 平移：`(-0.39, 0, 1.84)`；
- 旋转：yaw ≈ **-90°**；
- 这是 B2D 训练时 LiDAR 的安装方式。

## 2. fixed-rig

`ivfc_mkz_scene0061_rig.json` 的 `LIDAR_TOP`：

```text
T_actor_from_sensor_carla =
[[ 0.99997,  0.00568,  0.00564, -0.44988],
 [-0.00568,  0.99998, -0.00084,  0.0    ],
 [-0.00564,  0.00081,  0.99998,  1.80675],
 [ 0, 0, 0, 1]]
```

- 平移：`(-0.4499, 0, 1.8068)`；
- yaw ≈ **-0.12°**；
- 与硬编码 yaw 差 **89.9°**。

CPU-only 校验：

```text
OK: SparseDriveV2 lidar2ego gap (CPU only).
  hardcoded: t=[-0.39,0,1.84], yaw=-90.00 deg
  fixed:     t=[-0.4499,-0.0000,1.8068], yaw=-0.12 deg
  diff: dx=0.060 m, dz=0.033 m, dyaw=89.9 deg
  => replace hardcoded lidar2ego with rig T_actor_from_sensor_carla
```

---

## 3. 影响

SparseDriveV2 用 `lidar2ego` 参与：

- `ego2global = invert(world2lidar) @ invert(lidar2ego)`；
- `global2ego = lidar2ego @ world2lidar`；
- 后续 `pos`、route/target point、`lidar2global` 等。

如果继续用硬编码：

- ego 位置会偏约 6cm；
- yaw 偏 90°，导致 route/target point 方向错；
- 与 fixed-rig 的 `lidar2img` 也不一致（`lidar2img` 是 LiDAR 帧到图像，`lidar2ego` 是 LiDAR 到 ego；两者必须来自同一套外参）。

---

## 4. 正确替换

```python
self.lidar2ego = np.array(rig["sensors"]["LIDAR_TOP"]["T_actor_from_sensor_carla"])
```

同时：

- `lidar2cam`/`lidar2img` 用 fixed-rig 的 `fixed_rig_lidar2img.json`；
- `bev_extrinsic`/`bev_intrinsic` 单独合成；
- 不要再混用 SparseDriveV2 的硬编码矩阵。

---

## 5. 对 S7 的影响

SparseDriveV2 的 fixed-rig 适配现在有五个明确项：

1. 6V 接口；
2. K/FOV；
3. 512×512 RGB `bev`；
4. `lidar2ego`（本轮）；
5. 输出换轴/速度单位/6×2。

`lidar2ego` 是纯 CPU 可修的，但如果不修，ego/route 方向会直接错 90°。

---

## 6. 参考

- `repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`
- `sdk/ivfc_mkz_scene0061_rig.json`
- `experiments/ad_models/test_sparsedrivev2_lidar2ego.py`
- `SPARSEDRIVEV2_FIXED_RIG_CALIB.md`、`SPARSEDRIVEV2_BEV_GAP.md`、`SPARSEDRIVEV2_NOTE.md`
