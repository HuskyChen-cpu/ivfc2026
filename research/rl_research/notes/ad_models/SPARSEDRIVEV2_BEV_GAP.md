# SparseDriveV2 的 `bev` 不是现有 SDK BEV：512×512 RGB vs 6×256×256 occupancy

更新：2026-12-12  
来源：`repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`、`sdk/ivfc_mkz_scene0061_rig.json`、`sdk/examples/ivfc_agent/{bev.py,ivfc_bev.py,contracts.py}`。只读；未跑 CARLA/GPU。  
结论先行：SparseDriveV2 需要一个 **512×512、FOV50、z=50、pitch=-90 的 RGB `bev` 相机**；fixed-rig 没有这个传感器。SDK 现有的 `ivfc_bev` 是 **(6,256,256) float32 occupancy/depth/valid**，`bev.py` 是 **256×256 1ch LiDAR histogram**，都不是 512×512 RGB。因此 `bev` 不能靠改名/reshape 复用，必须新增 RGB BEV 渲染器或改模型分支。

> **第 88 轮修正（2026-12-13）**：`bev` **只用于 `BEVCamRender` 可视化**，模型/数据集/配置 0 引用。关闭 `bevcam_pred` + agent `use_bev_cam` guard 即可，**不需要新增 RGB BEV 渲染器，也不需要 512×512 相机**。下文“必须新增/改模型”的结论只适用于保留 BEV 可视化。详见 `SPARSEDRIVEV2_BEV_VIS_ONLY.md`。

---

## 1. SparseDriveV2 的 `bev`

`sparsedrive_b2d_agent.py::sensors()`：

```python
if IS_BENCH2DRIVE:
    sensors += [{
        'type': 'sensor.camera.rgb',
        'x': 0.0, 'y': 0.0, 'z': 50.0,
        'roll': 0.0, 'pitch': -90.0, 'yaw': 0.0,
        'width': 512, 'height': 512, 'fov': 5 * 10.0,
        'id': 'bev'
    }]
```

- 512×512 RGB；
- FOV50；
- 俯视 z=50；
- `IS_BENCH2DRIVE` 时才添加；
- `tick()` 里 `bev = cv2.cvtColor(input_data['bev'][1][:,:,:3], COLOR_BGR2RGB)`；
- 之后作为 `results["bev_img"]` 进入模型。

---

## 2. fixed-rig 与 SDK 现状

| 来源 | 形状/类型 | 语义 |
|---|---|---|
| fixed-rig JSON | **无 `bev`** | 只有 6 相机 + 1 LiDAR + 5 radar + IMU/GNSS |
| `ivfc_bev.py` | **(6, 256, 256) float32** | `camera_occupancy`, `camera_depth`, `camera_valid`, ... |
| `bev.py` / `BEVConfig` | **256×256, 4 px/m, 1ch** | LiDAR histogram |
| SparseDriveV2 | **512×512 RGB uint8** | B2D 训练用的俯视 RGB 图 |

CPU-only 校验：

```text
OK: SparseDriveV2 BEV gap (CPU only).
  SparseDriveV2 bev: 512x512 RGB FOV50 at z=50
  fixed-rig: no bev sensor
  SDK ivfc_bev: (6,256,256) float32 occupancy/depth/valid, not RGB
  SDK lidar BEV: 256x256 1ch histogram, not 512x512 RGB
  => need a new 512x512 RGB BEV renderer or retrain without bev
```

---

## 3. 可选路径

### A. 新增 CARLA RGB 俯视相机

- 在 fixed-rig 场景/录制端加一个 512×512 FOV50、z=50、pitch=-90 的 RGB 相机；
- 优点：最接近 SparseDriveV2 训练分布；
- 风险：
  - 需要改场景/传感器配置，不能只改客户端；
  - 增加渲染/传输成本；
  - 需要确认固定 rig 的 z=50 俯视是否被场景遮挡；
  - 官方 SDK/评测是否允许新增传感器需确认。

### B. 从 LiDAR/地图/相机 occupancy 合成 RGB BEV

- 用现有 `ivfc_bev` 6 通道或 LiDAR histogram 上色；
- 优点：不加新相机；
- 风险：颜色/高度/遮挡分布与 B2D 的 `bev` 不一致，模型可能退化；
- 需要设计颜色映射并做单帧对比。

### C. 改模型分支，去掉 `bev`

- 需要改 SparseDriveV2 模型/权重，不是 adapter；
- 需要重新训练/微调；
- 成本最高，但可以避开新传感器。

**推荐**：先做 A 的单帧离线渲染对比；若 B2D `bev` 与合成 BEV 差异过大，再考虑 C。

---

## 4. 对 S7 的影响

- SparseDriveV2 的适配成本从“6V + 标定”升级为“6V + 标定 + 新 RGB BEV”；
- SafeDriveVLA 仍然更容易先跑（单前视，无 `bev`）；
- SparseDriveV2 的分数/算力优势只有在 `bev` 解决后才成立；
- 6V 接口、FOV/K 差异、`bev` 缺失是三个独立 blocker，不能只解决一个。

---

## 5. 参考

- `repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`
- `sdk/ivfc_mkz_scene0061_rig.json`
- `sdk/examples/ivfc_agent/ivfc_bev.py`
- `sdk/examples/ivfc_agent/bev.py`
- `sdk/examples/ivfc_agent/contracts.py`
- `experiments/ad_models/test_sparsedrivev2_bev_gap.py`
- `SPARSEDRIVEV2_FIXED_RIG_CALIB.md`、`S7_FOV_MISMATCH.md`
