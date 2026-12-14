# SparseDriveV2 `bev` 接口缺口：ModelInput 没有 512×512 RGB 俯视图

更新：2026-12-12  
来源：`sdk/examples/ivfc_agent/contracts.py`、`sdk/examples/ivfc_agent/models/remote_backend.py`、`repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`。只读；未跑 CARLA/GPU。  
结论先行：SparseDriveV2 需要 **512×512 RGB 俯视 `bev`**；S7 `ModelInput` 只有：
- `bev_rgb`：**前视 RGB**，remote 里编码成 **[384,1024,3]**，给 AutoMoT BEV encoder；
- `lidar_bev`：**(1,256,256)** float32；
- `ivfc_bev_grid`：**(6,256,256)** occupancy/depth/valid。

没有 `bev_image`/`bev_camera`/top-down 字段。因此这不是模型 adapter 能单独解决的，必须新增 `ModelInput` 字段和 remote 协议，或改模型去掉 `bev`。

> **第 88 轮修正（2026-12-13）**：`bev` **只用于 `BEVCamRender` 可视化**；模型、数据集、规划头都不读 `bev_img`。关闭 `bevcam_pred` 并给 agent 加 `use_bev_cam` guard 后，**不需要新增 `ModelInput.bev_image`，也不需要 512×512 相机**。下文“必须新增字段/改模型”的结论只适用于保留 BEV 可视化。详见 `SPARSEDRIVEV2_BEV_VIS_ONLY.md`。

---

## 1. SparseDriveV2 需要什么

`sparsedrive_b2d_agent.py`：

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
- z=50，pitch=-90；
- 作为 `results["bev_img"]` 进入模型。

---

## 2. S7 `ModelInput` 现状

`contracts.py`：

```python
bev_rgb: np.ndarray | None = None  # current front RGB, full resolution (for BEV encoder)
lidar_bev: np.ndarray | None = None  # (C, H, W) float32
ivfc_bev_grid: np.ndarray | None = None  # (6,256,256) float32
```

`remote_backend.py` payload：

```text
"bev_rgb":   PNG, [384,1024,3]   # front RGB for AutoMoT BEV encoder
"lidar_bev": raw, [1,256,256]
```

- `bev_rgb` 是**前视**，不是俯视；
- `ivfc_bev_grid` 是 6 通道 occupancy，不是 RGB；
- 没有 `bev_image`/`bev_camera`。

CPU-only 校验：

```text
OK: SparseDriveV2 BEV interface gap (CPU only).
  ModelInput.bev_rgb = front RGB [384,1024,3] for AutoMoT BEV encoder
  ModelInput.ivfc_bev_grid = (6,256,256) occupancy
  no top-down 512x512 RGB field
  SparseDriveV2 needs 512x512 RGB FOV50 bev -> new field/protocol or task workaround
```

---

## 3. 可选路径

### A. 新增 `bev_image` 字段（推荐原型）

- `ModelInput.bev_image: np.ndarray | None`，shape [512,512,3] uint8；
- remote payload 增加 `"bev_image": {"format":"JPEG20","shape":[512,512,3]}`；
- 采集端/服务端提供 512×512 FOV50 俯视 RGB；
- 需要改 SDK/remote 协议，不能在主训练/官方 SDK 上直接改；只能在隔离分支/实验代码里做。

### B. 塞进 `task`

- `task` 是 dict，nested list 无压缩；
- 6 相机已经 ~99MB/帧，再加 512×512 RGB 会更大；
- 不推荐，且类型不安全。

### C. 改模型去掉 `bev`

- 需要改 SparseDriveV2 模型/权重并重训；
- 成本最高，但可避开新传感器/协议。

---

## 4. 对 S7 的影响

SparseDriveV2 的适配现在是：

1. 6V 接口；
2. K/FOV；
3. 512×512 RGB `bev`（**SDK 接口缺失**）；
4. `lidar2ego` 90° 错误；
5. 输出换轴/速度单位/6×2。

第 3 项不仅是“没有相机”，而是 `ModelInput`/remote 没有字段。需要和 6V `cameras` 扩展一起设计，不能只改模型侧。

---

## 5. 参考

- `sdk/examples/ivfc_agent/contracts.py`
- `sdk/examples/ivfc_agent/models/remote_backend.py`
- `repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`
- `experiments/ad_models/test_sparsedrivev2_bev_interface.py`
- `SPARSEDRIVEV2_BEV_GAP.md`、`S7_MULTICAM_INTERFACE_GAP.md`
