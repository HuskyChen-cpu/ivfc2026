# SparseDriveV2 输出适配：15×2 是 1m 空间路径，不是 15 个时间点

更新：2026-12-13  
来源：`repos/ad_models/sparsedrivev2/projects/configs/sparsedrive_stage2.py`、`projects/mmdet3d_plugin/models/motion/decoder.py`、`tools/kmeans/interp_traj.py`、`team_code/pid_controller.py`。只读/CPU 实现与校验；未跑 CARLA/GPU。  
结论先行：`lat_reg_final` 是 **15 个 1m 间隔的空间路径点** `[lateral, forward]`，`lon_reg_final` 是 **6 个 0.5s 速度**（m/s）。正确的 6×2 @0.5s 转换不是把 15 点直接降采样，而是：换轴/符号 → 前置 ego 原点 → 对速度积分得到累计距离 → 在路径上按距离插值。参考实现与上游 `interp_traj.py` 完全一致。

---

## 1. 配置事实

`sparsedrive_stage2.py`：

```python
lat_fut_ts = 15
lon_fut_ts = 6
time_points = [(0, 0.5), (0.5, 1), (1, 1.5), (1.5, 2), (2, 2.5), (2.5, 3)]
plan_config = dict(
    lat=dict(interval=1, num_pts=15,
             anchor="data/kmeans/path_1m_pts_15_1024_b2d_new_ego.npy"),
    lon=dict(time_points=time_points,
             anchor="data/kmeans/vel_seq_K256_t30.npy"),
)
```

即：

- `lat_reg_final`：**(15, 2)**，`[lateral, forward]`，**1m 间隔**，第一点约 1m；
- `lon_reg_final`：**(6,)**，m/s，每点覆盖 **0.5s**，总时长 3s；
- 不是“15 个 0.5s 时间点”。

`pid_controller.py` 也直接读：

```python
lon = "lon_reg_final"
desired_speed = output[lon][0].numpy()
lat = "lat_reg_final"
local_pos = output[lat].numpy()
```

---

## 2. 正确转换

### 2.1 换轴/符号

SparseDriveV2 的 `lat_reg_final` 是 `[lateral, forward]`，AutoMoT 需要 `[forward, lateral]`：

```python
path_fwd_lat = np.stack([lat[:, 1], -lat[:, 0]], axis=-1)
```

### 2.2 前置 ego 原点

`lat_reg_final` 第一点约 1m，不在原点；插值前补 `(0, 0)`：

```python
pad_path = np.concatenate([np.zeros((1, 2)), path_fwd_lat], axis=0)
seg = np.linalg.norm(np.diff(pad_path, axis=0), axis=-1)
s = np.concatenate([[0.0], np.cumsum(seg)])
```

### 2.3 速度积分

```python
target_d = np.cumsum(lon_reg_final * 0.5)  # 6 个累计距离
```

### 2.4 路径插值

```python
x = interp1d_extrap(target_d, s, pad_path[:, 0])
y = interp1d_extrap(target_d, s, pad_path[:, 1])
traj_6x2 = np.stack([x, y], axis=-1)
```

超出 15m 时用**线性外插**，与上游 `tools/kmeans/interp_traj.py` 的 `interp1d_extrap` 一致；不要用 `np.interp` 直接夹紧，否则高速时轨迹会停在 15m。

---

## 3. 参考实现

`experiments/ad_models/sparsedrivev2_output_adapter.py`：

```python
from sparsedrivev2_output_adapter import latlon_to_automot_6x2

traj = latlon_to_automot_6x2(
    output["lat_reg_final"].numpy(),   # (15,2)
    output["lon_reg_final"].numpy(),   # (6,)
)
# traj: (6,2) [forward, lateral] @0.5s
```

---

## 4. CPU-only 校验

```text
OK: SparseDriveV2 planning-output adapter (CPU only).
  config: lat 15 pts @1m, lon 6 speeds @0.5s
  [lateral, forward] -> [forward, lateral] = [lat[:,1], -lat[:,0]]
  speed integration d_k = cumsum(v*0.5); path interpolated at d_k
  straight 5m/s -> 2.5..15m; zero -> origin; 20m/s -> 10..60m extrapolated
  parity with upstream interp_traj.py on curved paths
  => 15x2 + 6 speed -> 6x2 @0.5s, not a plain 15->6 resample
```

测试覆盖：

- 直路 5m/s → 2.5, 5, 7.5, 10, 12.5, 15m；
- 零速 → 原点；
- 20m/s → 10..60m，线性外插；
- 变速 2/4/6/8/10/12 → 累计距离 1/3/6/10/15/21m；
- 曲线路径与上游 `interp_traj.py` 逐点一致；
- 形状错误抛 `ValueError`。

---

## 5. 对 S7 的影响

- 修正了“15×2 直接降到 6×2”的错误做法；
- 输出适配现在有可复用参考实现；
- 仍需 CARLA 单帧 smoke 验证：
  - 左/右符号；
  - 路径/速度与 PID 的一致性；
  - 高速外插是否会造成控制抖动；
  - 6×2 到 AutoMoT `TrajectoryPrediction` 的字段映射。
- 未跑 CARLA/GPU；**未实测**。

---

## 6. 参考

- `experiments/ad_models/sparsedrivev2_output_adapter.py`
- `experiments/ad_models/test_sparsedrivev2_output_adapter.py`
- `repos/ad_models/sparsedrivev2/projects/configs/sparsedrive_stage2.py`
- `repos/ad_models/sparsedrivev2/team_code/pid_controller.py`
- `SPARSEDRIVEV2_NOTE.md`、`SPARSEDRIVEV2_BEV_VIS_ONLY.md`、`SPARSEDRIVEV2_NOBEV_PATCH.md`
