# S7 6V native output → adapter → official controller 集成

更新：2026-12-14  
来源：`sparsedrivev2_output_adapter.py`、`aligndrive_output_adapter.py`、`hipad_output_adapter.py`、官方 `ivfc_agent.controller.TrajectoryController`。只读/CPU 校验；未跑 CARLA/GPU、未下载权重。  
结论先行：三个 6V 候选的原生输出经过各自 adapter 变成 6×2 @0.5s 后，都能直接进官方 `TrajectoryController`，输出 finite/in-bounds；SparseDriveV2 的零速度输出会正确触发 `throttle=0, brake=1.0`，不会蠕行。这不代表真实模型/CARLA 已通过，但“输出→控制”层没有 shape/NaN/停止逻辑 blocker。

---

## 1. 输入输出契约

| 模型 | 原生输出 | adapter | 控制输入 |
|---|---|---|---|
| SparseDriveV2 | `lat_reg_final` (15,2) 1m 空间路径 + `lon_reg_final` (6,) m/s | 换轴/符号 → 前置原点 → 速度积分 → 路径插值 | 6×2 @0.5s |
| AlignDrive | `waypoints` (15,2) @5Hz，3s | 换轴/符号 + 时间插值 | 6×2 @0.5s |
| HiP-AD | `plan_speed_5hz` (6,2) @5Hz，1.2s | 前 1.2s 插值 + 后 1.8s 常速度外推 | 6×2 @0.5s |

官方 controller 期望 `route_ego (N,2)` + `traj_ego (6,2)`，点间隔 0.5s，坐标 `[forward, lateral]`。

---

## 2. 测试场景

- 弯曲路线：`route_ego = [x, -0.01 x^2]`，x=0..19；
- 正常输出：前向速度 4 m/s，轻微右弯；
- 控制周期 `dt=0.05`，当前速度 4 m/s；
- 额外：SparseDriveV2 `lon_reg_final=0` 的停车场景。

---

## 3. CPU-only 结果

```text
OK: S7 6V native output -> adapter -> controller (CPU only).
  model          native        endpoint [fwd,lat]   throttle  brake  steer
  sparsedrivev2  ((15, 2), (6,)) ( 11.9,  1.4)      0.100  0.000  -0.027
  aligndrive     (15, 2)      ( 12.0,  0.7)      0.100  0.000  -0.027
  hipad          (6, 2)       ( 12.0,  0.4)      0.100  0.000  -0.027
  SparseDriveV2 zero-speed -> throttle=0, brake=1.0 (stop)
  => all three adapters feed the official controller without shape/NaN issues
```

断言覆盖：

- 三个 adapter 输出均为 `(6,2)`、finite、终点 forward>0；
- controller 输出 key 集合 = `{throttle, brake, steer, reverse, hand_brake}`；
- throttle/brake ∈ [0,1]，steer ∈ [-1,1]；
- 右弯场景 steer<0（-0.027），throttle=0.100，brake=0；
- 零速度 SparseDriveV2 输出全 0 → throttle=0、brake=1.0（停车）；
- `reverse`/`hand_brake` 为 bool。

测试：`experiments/ad_models/test_s7_6v_control_integration.py`。

---

## 4. 证明了什么 / 没证明什么

### 证明

- 三套 adapter 的输出契约与官方 controller 一致；
- 速度积分/时间插值/外推后的 6×2 都能被 controller 消费；
- 零速度不会导致蠕行，会触发刹车；
- 没有 shape/NaN/字段级 blocker。

### 没证明

- 真实模型输出分布/精度；
- controller 在真实 CARLA 中的调参/延迟/安全性；
- 6V 输入预处理/FOV/相机符号（另见第 111–118 轮）；
- 真实停车距离/舒适性；
- CARLA 闭环。

---

## 5. 限制

- 原生输出是合成的，不是模型推理；
- route 是理想曲线，不是 CARLA GPS/route；
- controller 使用默认 `ControlSettings`；
- 未跑 CARLA/GPU；
- 未接 safety layer。

---

## 6. 参考

- `experiments/ad_models/test_s7_6v_control_integration.py`
- `experiments/ad_models/{sparsedrivev2,aligndrive,hipad}_output_adapter.py`
- `sdk/examples/ivfc_agent/controller.py`
- `SPARSEDRIVEV2_OUTPUT_ADAPTER.md`、`ALIGNDRIVE_OUTPUT_ADAPTER.md`、`HIPAD_OUTPUT_ADAPTER.md`
