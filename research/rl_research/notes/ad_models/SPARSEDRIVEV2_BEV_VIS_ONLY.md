# SparseDriveV2 `bev` 只是可视化：不需要 `bev_image` 字段，也不需要 512×512 相机

更新：2026-12-13  
来源：`swc-17/SparseDriveV2` `bench2drive` 分支（commit `e42ea59d`）完整源码快照；`leaderboard/team_code/sparsedrive_b2d_agent.py`、`projects/mmdet3d_plugin/models/**`、`projects/mmdet3d_plugin/datasets/**`、`tools/visualization/{bevcam_render.py,visualize.py}`。只读/CPU 扫描；未跑 CARLA/GPU。  
结论先行：SparseDriveV2 的 512×512 RGB `bev` 相机**只被 `BEVCamRender` 用于把预测框/地图/轨迹画到俯视图上**；模型、数据集、规划头都不读 `bev_img`。因此 S7 **不需要新增 `ModelInput.bev_image` 字段，也不需要 512×512 俯视相机**。只需要在隔离的 agent fork 里关闭 `bevcam_pred`，并给 `tick()`/`run_step()` 加 `use_bev_cam` guard。

---

## 1. 证据：完整源码只有两处 `bev_img`

对完整 `bench2drive` 源码（所有 `.py`）grep：

```text
tools/visualization/bevcam_render.py:75:        image = data["bev_img"]
leaderboard/team_code/sparsedrive_b2d_agent.py:419:        results["bev_img"] = tick_data["bev"]
```

`bev2img`、`bev_intrinsic`、`bev_extrinsic` 也只出现在：

```text
leaderboard/team_code/sparsedrive_b2d_agent.py   # 构造并塞进 results
tools/visualization/bevcam_render.py             # 可视化投影
```

`projects/mmdet3d_plugin/models/**`、`projects/mmdet3d_plugin/datasets/**`、`projects/configs/**` 对这四个 key 的引用数均为 **0**。模型 `forward(img, **data)` 只吃 `img` + `img_metas` 等，`SparseDriveHead` / `Detection3DHead` / `MotionPlanningHeadV13` 都不读 `bev_img`。

---

## 2. 可视化的门控

`bevcam_render.py`：

```python
def render(self, data, result):
    if self.plot_choices["bevcam_pred"]:
        self.reset_canvas()
        self.render_image_data(data)   # data["bev_img"]
        ...
        cam_pred = self.get_fig()
    else:
        cam_pred = None
    return cam_pred
```

`visualize.py`：

```python
self.bevcam_render = BEVCamRender(plot_choices)
...
bevcam_pred = self.bevcam_render.render(data, result)
```

只要 `plot_choices["bevcam_pred"] = False`，`BEVCamRender.render()` 直接返回 `None`，不会碰 `bev_img`。

---

## 3. 当前 agent 仍需一个小 patch

当前 `sparsedrive_b2d_agent.py` 无条件做三件事：

```python
plot_choices = dict(..., bevcam_pred = True, ...)

if IS_BENCH2DRIVE:
    sensors += [{'type': 'sensor.camera.rgb', ..., 'id': 'bev'}]

def tick(self, input_data):
    bev = cv2.cvtColor(input_data['bev'][1][:, :, :3], cv2.COLOR_BGR2RGB)
    ...

def run_step(...):
    results["bev_img"] = tick_data["bev"]
    results["bev2img"] = self.bev2img
    results["bev_extrinsic"] = self.bev_extrinsic
    results["bev_intrinsic"] = self.bev_intrinsic
```

因此即使模型不用，缺 `bev` 传感器也会在 `tick()` 处 `KeyError`。隔离 fork 需要：

```python
# __init__
self.use_bev_cam = False   # 或从配置读取

# sensors()
if IS_BENCH2DRIVE and self.use_bev_cam:
    sensors += [{... 'id': 'bev'}]

# plot_choices
bevcam_pred = self.use_bev_cam

# tick()
bev = None
if self.use_bev_cam:
    bev = cv2.cvtColor(input_data['bev'][1][:, :, :3], cv2.COLOR_BGR2RGB)

# run_step()
if self.use_bev_cam:
    results["bev_img"] = tick_data["bev"]
    results["bev2img"] = self.bev2img
    results["bev_extrinsic"] = self.bev_extrinsic
    results["bev_intrinsic"] = self.bev_intrinsic
```

这属于**隔离 agent fork**，不需要改主 agent/官方 SDK，也不需要新增 remote 协议。

---

## 4. 相机参数确认是可视化 framing

```text
width=512, height=512, fov=5*10.0
fx=548.993771650447, cx=cy=256
FOV = 2*atan(256/548.99377) = 50.0°
z=50, pitch=-90
```

它是一台“高空俯视截图相机”，不是规划模型输入。即使 fixed-rig 没有这台相机，也不影响 SparseDriveV2 的 6V + LiDAR 规划链路。

---

## 5. 对 S7 的影响

### 修正前

`SPARSEDRIVEV2_BEV_INTERFACE.md` 的结论是：

> 必须新增 `ModelInput.bev_image` + remote 协议，或改模型去掉 `bev`。

### 修正后

- **不需要** `ModelInput.bev_image`；
- **不需要** 512×512 RGB 俯视相机；
- **不需要** 改模型/重训；
- 只需要隔离 agent fork 关闭 `bevcam_pred` + guard `bev` 读取；
- 剩余 S7 适配项：
  1. 6V `cameras` 接口；
  2. fixed-rig FOV/K；
  3. `lidar2ego`；
  4. 输出换轴 / 速度单位 / 6×2；
  5. license（`bench2drive` MIT vs `main` Apache-2.0）。

这把 SparseDriveV2 从“必须扩 SDK 协议”降级为“agent fork + 6V 接口”，优先级相对 SafeDriveVLA 更接近。

---

## 6. CPU-only 校验

```text
OK: SparseDriveV2 bev is visualization-only (CPU only).
  bev_img references: agent + tools/visualization/bevcam_render.py only
  model/dataset/config: 0 references to bev_img/bev2img/bev_intrinsic/bev_extrinsic
  BEVCamRender gated by plot_choices['bevcam_pred']
  current agent still reads input_data['bev'] -> isolated fork must guard it
  BEV camera: 512x512, fx=548.994, FOV=50.0 deg (visualization framing)
  => no ModelInput.bev_image / no 512x512 camera needed for planning
```

测试：`experiments/ad_models/test_sparsedrivev2_bev_vis_only.py`。

---

## 7. 参考

- `repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`
- `repos/ad_models/sparsedrivev2/model/**`
- `repos/ad_models/sparsedrivev2/visualization/{bevcam_render.py,visualize.py}`
- `SPARSEDRIVEV2_BEV_INTERFACE.md`（原结论，已被本轮修正）
- `SPARSEDRIVEV2_BEV_GAP.md`、`S7_MULTICAM_INTERFACE_GAP.md`
