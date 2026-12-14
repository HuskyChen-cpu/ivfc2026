# S7 6V pipeline smoke：ModelInput → 6 相机 → mock backend → controller

更新：2026-12-13  
来源：`sdk/examples/ivfc_agent/{contracts.py,controller.py,config.py}`、`s7_camera_model_input.py`、`sparsedrivev2_camera_bundle.py`、fixed-rig 标定。只读/CPU 烟雾测试；未跑 CARLA/GPU。  
结论先行：6V 输入/相机附件/backend 输出/官方 `TrajectoryController` 的**数据管线**已能在 CPU 上跑通：SDK `ModelInput` 保留原字段，6 路相机带 K/lidar2img/BGR 图，mock backend 返回 6×2，controller 输出 finite/in-bounds 的 throttle/brake/steer。这不代表模型精度/CARLA 闭环已通过。  
> **第 114 轮补充**：mock backend 按 fixed-rig 顺序断言；HiP-AD 的 `CAMERA` 是 `FRONT, FRONT_LEFT, FRONT_RIGHT, ...`，必须按 name 重排，不能按位置 zip。见 `S7_6V_MODEL_PREPROCESS_DISPATCH.md`。

---

## 1. 测试流程

```text
SDK ModelInput (route/target/ego_pose/speed/command)
  -> wrap_model_input(bundle)
  -> ModelInputWithCameras(6 cameras: K 3x3, lidar2img 3x4, BGR 900x1600)
  -> Mock6VBackend.infer()
  -> TrajectoryPrediction(traj 6x2 @0.5s, route 20x2)
  -> TrajectoryController.control()
  -> {throttle, brake, steer, reverse, hand_brake}
```

Mock backend 只校验相机/字段，不跑任何神经网络。

---

## 2. CPU-only 校验

```text
OK: S7 6V pipeline smoke (CPU only).
  ModelInput -> 6 cameras (K 3x3/lidar2img 3x4/BGR 900x1600) -> mock6v
  mock6v returns 6x2 @0.5s (straight 5 m/s) + 20x2 route
  controller: throttle=0.100 brake=0.000 steer=0.000
  => S7 6V plumbing works without CARLA; real model/FOV smoke still needed
```

测试断言：

- `ModelInput` 的 `frame_idx/timestamp/route_ego/ego_pose/target_point` 保持；
- 6 路相机顺序、K 3×3、lidar2img 3×4、BGR 900×1600×3；
- mock backend 返回 6×2 + 20×2；
- controller 输出 key 集合 = `{throttle, brake, steer, reverse, hand_brake}`；
- throttle/brake ∈ [0,1]、steer ∈ [-1,1]，全部 finite。

测试：`experiments/ad_models/test_s7_6v_pipeline_smoke.py`。

---

## 3. 证明了什么 / 没证明什么

### 证明

- SDK `ModelInput` 与 6 相机 wrapper 可以共存；
- JPEG→BGR、K/lidar2img 的字段形状正确；
- mock 6V backend 的输出能直接进官方 `TrajectoryController`；
- 6V 数据管线没有类型/形状/字段级 blocker。

### 没证明

- 真实模型推理/精度/显存/延迟；
- FOV 64.3–65.0 vs 70/110 的视觉分布风险；
- 左/右符号与 CARLA 执行层一致性；
- CARLA 闭环、route/target 分布、controller 调参；
- `ModelInput.cameras` 正式 SDK 字段/remote server 已实现（本轮仍是 wrapper + mock）。

---

## 4. 限制

- mock backend 不读图像内容，只校验形状；
- 随机噪声 JPEG，不代表真实 CARLA 图像；
- 未接 remote server；
- 未跑 CARLA/GPU；
- 6V 模型本身的 checkpoint/license/FOV 仍未解决。

---

## 5. 参考

- `experiments/ad_models/test_s7_6v_pipeline_smoke.py`
- `experiments/ad_models/s7_camera_model_input.py`
- `experiments/ad_models/sparsedrivev2_camera_bundle.py`
- `sdk/examples/ivfc_agent/{contracts.py,controller.py,config.py}`
- `S7_CAMERA_MODEL_INPUT_WRAPPER.md`、`S7_CAMERA_BUNDLE_PROTO.md`
