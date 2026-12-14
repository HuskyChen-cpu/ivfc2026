# S7 6V camera HTTP loopback：客户端 → JSON → 服务端 → 模型分派 → mock 6×2

更新：2026-12-14  
来源：`s7_remote_cameras_payload.py`、`s7_6v_model_preprocess.py`、`s7_camera_http_service.py`、官方 `remote_backend` 编解码。只读/CPU 本地回环；未跑 CARLA/GPU、未下载权重、未改官方 service。  
结论先行：6V 相机从客户端到“按模型分派”的服务端，已经能在 **127.0.0.1 HTTP JSON** 上跑通：官方 `encode_model_input` + base64 `cameras` envelope → 官方 `decode_model_input` + cameras 解码 → 按 name 重排（HiP-AD 前左/前右交换）→ SparseDriveV2/AlignDrive/HiP-AD 各自 K/裁剪/`lidar2cam` 预处理 → mock backend → 官方 `encode_prediction` 返回 6×2/20×2。请求体 2246.5 KiB。这不代表真实模型/CARLA 已通过，但协议/分派层没有 blocker。

---

## 1. 链路

```text
client
  ModelInput
  + CameraBundle (6 x 1600x900 JPEG20, native K/lidar2img)
  -> encode_model_input (official)
  -> add_cameras_to_payload_json (base64 ivfc_cam1)
  -> json.dumps / POST http://127.0.0.1:<port>/infer

server
  json.loads
  -> decode_model_input (official, base fields)
  -> decode_cameras_json (base64 -> IVFCAM1 -> 6 JPEG/K/lidar2img)
  -> reorder by model camera names
  -> preprocess_package(model) (K scale/crop, lidar2cam transpose/standard, 3x4/4x4)
  -> mock 6V backend (validates order/shape, returns 6x2)
  -> encode_prediction (official)
  -> JSON response
```

`remote_model_service.py` **没有修改**；这是隔离的 harness，用来证明服务端应该在哪里插入 cameras 解码/模型分派。

---

## 2. 三模型回环结果

```text
OK: S7 6V camera HTTP loopback (CPU only).
  model          body KiB  order_map          final     lidar2img  lidar2cam
  sparsedrivev2    2246.5  [0, 1, 2, 3, 4, 5] 704x384    3x4      transposed
  aligndrive       2246.5  [0, 1, 2, 3, 4, 5] 640x352    3x4      transposed
  hipad            2246.5  [0, 2, 1, 3, 4, 5] 640x352    4x4      standard
  client: official encode_model_input + base64 camera envelope
  server: official decode_model_input + cameras decode + name reorder + model preprocess
  response: official encode_prediction -> 6x2/20x2
```

断言覆盖：

- HTTP 200，响应 `traj` 6×2、`route` 20×2、`frame_idx`/`timestamp` 与请求一致；
- 三模型请求体均为 **2246.5 KiB**（6 路 JPEG20 + 元数据）；
- 服务端记录：
  - SparseDriveV2：order `[0,1,2,3,4,5]`，704×384，3×4，`lidar2cam` 转置；
  - AlignDrive：order `[0,1,2,3,4,5]`，640×352，3×4，转置；
  - HiP-AD：order `[0,2,1,3,4,5]`，640×352，4×4，标准；
- 每路图像解码后 `900×1600×3`，K 3×3，native `lidar2img` 3×4；
- mock backend 只有通过顺序/形状校验才返回预测。

测试：`experiments/ad_models/test_s7_camera_http_loopback.py`。  
服务 harness：`experiments/ad_models/s7_camera_http_service.py`。

---

## 3. 证明了什么 / 没证明什么

### 证明

- base64 `cameras` envelope 能过真实 HTTP JSON（不是只在内存里）；
- 官方 `decode_model_input` 能解 base 字段，cameras 需要额外解码；
- 按 name 重排可以正确处理 HiP-AD 的前左/前右顺序；
- 三个模型的 K/裁剪/`lidar2cam`/`lidar2img` 分派在服务端可执行；
- 官方 `encode_prediction` 的响应能被客户端 `decode_prediction` 复原。

### 没证明

- 真实 `remote_model_service.py` 已接线（本轮是隔离 harness）；
- 真实模型推理/精度/显存/延迟；
- 真实 JPEG 质量/带宽/网络抖动；
- 多帧队列、超时、重试、并发；
- CARLA 闭环；
- 相机 x 轴左右符号（仍需真实图像/单帧 sign smoke）。

---

## 4. 对正式服务的最小改动

服务端在 `decode_model_input(payload)` 之后加：

```python
if payload.get("cameras"):
    bundle = decode_cameras_json(payload["cameras"])
    # reorder by model name, then preprocess_package(model)
```

需要把 `decode_cameras_json` / `s7_6v_model_preprocess` 放进服务端可导入的协议模块；`remote_model_service.py` 本身只 import `ivfc_agent.models.remote_backend`。  
正式 SDK 化仍需 `ModelInput.cameras` + remote 字段；本 harness 证明逻辑可行。

---

## 5. 限制

- 合成随机 JPEG；真实图像通常更小，但未测；
- 本地回环，无真实网络延迟；
- mock backend 不跑神经网络；
- 未改官方 service，未接 6V checkpoint；
- 未跑 CARLA/GPU。

---

## 6. 参考

- `experiments/ad_models/test_s7_camera_http_loopback.py`
- `experiments/ad_models/s7_camera_http_service.py`
- `experiments/ad_models/s7_remote_cameras_payload.py`
- `experiments/ad_models/s7_6v_model_preprocess.py`
- `sdk/examples/ivfc_agent/models/remote_backend.py`
- `S7_REMOTE_CAMERAS_PAYLOAD.md`、`S7_6V_MODEL_PREPROCESS_DISPATCH.md`、`S7_6V_PIPELINE_SMOKE.md`
