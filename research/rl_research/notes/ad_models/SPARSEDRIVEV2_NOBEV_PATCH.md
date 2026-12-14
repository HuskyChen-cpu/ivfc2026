# SparseDriveV2 no-BEV agent patch：fixed-rig 不再需要 512×512 俯视相机

更新：2026-12-13  
来源：`repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py`（`bench2drive`，commit `e42ea59d`）。只读/离线 patch；未跑 CARLA/GPU。  
结论先行：Round 88 已确认 `bev` 仅用于 `BEVCamRender` 可视化。本轮把它落成一个**最小隔离 patch**：`use_bev_cam=False` 时不再请求 `bev` 传感器、不再读 `input_data['bev']`、不再写四个 `bev*` result key；其余 agent 逻辑不变。patch 已在临时副本上应用并通过 CPU/AST 校验。

---

## 1. 产物

- patch：`experiments/ad_models/sparsedrivev2_nobev.patch`
- 测试：`experiments/ad_models/test_sparsedrivev2_nobev_patch.py`

应用方式（只在隔离 fork/实验副本，不改主 agent/官方 SDK）：

```bash
cd <sparsedrivev2-snapshot>
patch -p1 -i /path/to/sparsedrivev2_nobev.patch
```

> patch 的路径是 `team_code/sparsedrive_b2d_agent.py`（本地快照布局）。若直接在上游仓库应用，文件在 `leaderboard/team_code/sparsedrive_b2d_agent.py`，需调整 patch 路径或 `-p` 级别。

---

## 2. 改动

### 2.1 默认关闭

```python
# [IVFC] SparseDriveV2's 512x512 FOV50 `bev` camera is visualization-only
# (BEVCamRender). The fixed rig has no such camera, so disable it by default.
# Set True only when a B2D-style BEV camera is available.
self.use_bev_cam = False
```

### 2.2 可视化开关

```python
bevcam_pred = self.use_bev_cam,
```

### 2.3 传感器

```python
if IS_BENCH2DRIVE and self.use_bev_cam:
    sensors += [{... 'id': 'bev'}]
```

### 2.4 `tick()`

```python
bev = None
if self.use_bev_cam:
    bev = cv2.cvtColor(input_data['bev'][1][:, :, :3], cv2.COLOR_BGR2RGB)
```

### 2.5 `run_step()`

```python
if self.use_bev_cam:
    results["bev_img"] = tick_data["bev"]
    results["bev2img"] = self.bev2img
    results["bev_extrinsic"] = self.bev_extrinsic
    results["bev_intrinsic"] = self.bev_intrinsic
```

行数变化：**+8**（3 行注释 + `use_bev_cam` + 空行 + 两处 guard 多出的行）；其余逻辑不变。

---

## 3. CPU-only 校验

```text
OK: SparseDriveV2 no-BEV agent patch (CPU only).
  patch applies cleanly to upstream team_code/sparsedrive_b2d_agent.py
  use_bev_cam=False; bev sensor only when True
  bevcam_pred tied to use_bev_cam
  tick() reads input_data['bev'] only inside the guard
  run_step() writes bev_img/bev2img/bev_extrinsic/bev_intrinsic only inside the guard
  line delta: +8 (comments/guard/None); no other logic changed
  => fixed-rig can run without the 512x512 FOV50 BEV camera (runtime smoke still needed)
```

测试做了两层检查：

1. **文本层**：`input_data['bev']` 只剩 1 处且在 `if self.use_bev_cam` 内；`results["bev_img"]` 只剩 1 处且在 guard 内；旧的无条件 8 空格行已不存在。
2. **AST 层**：`sensors()` 的 `if` 同时包含 `IS_BENCH2DRIVE` 和 `self.use_bev_cam`；`tick()` 的 `bev` 赋值在 guard 内；`run_step()` 的四个 `bev*` key 都在同一个 guard 内。

---

## 4. 没有解决的问题

这个 patch 只去掉 **BEV 可视化相机**，不解决：

1. **6V `cameras` 接口**：S7 `ModelInput`/remote 仍只带前视；
2. **FOV/K**：fixed-rig 前/侧 64.3–65.0° vs SDV2 70°，后视 89.3° vs 110°；
3. **`lidar2ego`**：硬编码 yaw -90° vs fixed-rig -0.12°；
4. **输出**：`lat_reg_final` 是 `[lateral, forward]`，`lon_reg_final` 是 m/s；
5. **license**：`bench2drive` MIT vs `main` Apache-2.0；
6. **运行时**：未跑 CARLA，未验证 6V 输入、PID、延迟。

---

## 5. 对 S7 的影响

- SparseDriveV2 的“BEV 接口”从 blocker 降为**已解决（静态）**；
- 下一步可以按以下顺序推进：
  1. 在隔离 fork 应用 patch；
  2. 接 6V `cameras` + fixed-rig K/lidar2ego；
  3. 换轴/6×2 adapter；
  4. 单帧 sign smoke；
  5. CARLA 闭环。
- 仍不能直接进提交镜像：patch 是实验副本，license 未澄清，运行时未验证。

---

## 6. 参考

- `experiments/ad_models/sparsedrivev2_nobev.patch`
- `experiments/ad_models/test_sparsedrivev2_nobev_patch.py`
- `SPARSEDRIVEV2_BEV_VIS_ONLY.md`、`SPARSEDRIVEV2_BEV_INTERFACE.md`
- `SPARSEDRIVEV2_FIXED_RIG_CALIB.md`、`SPARSEDRIVEV2_LIDAR2EGO.md`
- `SPARSEDRIVEV2_NOTE.md`、`S7_MULTICAM_INTERFACE_GAP.md`
