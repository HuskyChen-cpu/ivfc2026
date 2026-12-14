# S7 remote `cameras` payload：raw bytes 过不了 `json.dumps`

更新：2026-12-13  
来源：`sdk/examples/ivfc_agent/models/remote_backend.py`、`sdk/examples/remote_model_service.py`、`s7_camera_model_input.py`、`sparsedrivev2_camera_bundle.py`。只读/CPU 往返测试；未跑 CARLA/GPU、未下载权重、未改 SDK/服务。  
结论先行：第 106 轮的 `add_cameras_to_payload` 把 **原始 `bytes`** 放进 payload，但真实客户端走 `json.dumps(encode_model_input(...))`，`bytes` 会直接 `TypeError`。同时，官方 `encode_model_input` 只读固定字段，**会丢掉** `ModelInputCameras.cameras`；服务端 `decode_model_input` 也会**静默忽略**未知 `cameras` 键。6V remote 需要“客户端显式编码 + 服务端显式解码”两处改动；本轮的 base64 envelope 把这条链路在 CPU 上跑通了。  
> **第 117 轮补充**：已用 127.0.0.1 HTTP loopback 证明 base64 envelope + 服务端 cameras 解码 + 按模型分派（含 HiP-AD 顺序重排）可行；见 `S7_CAMERA_HTTP_LOOPBACK.md`。正式 `remote_model_service.py` 仍未改。

---

## 1. 三个独立的缺口

| # | 位置 | 行为 | 后果 |
|---|---|---|---|
| 1 | 客户端 `encode_model_input` | 只按固定字段构造 dict | `ModelInputCameras.cameras` 被丢弃 |
| 2 | 客户端 `add_cameras_to_payload` | `blob = encode_camera_bundle(...)` 原始 bytes | `json.dumps` 抛 `TypeError: Object of type bytes is not JSON serializable` |
| 3 | 服务端 `decode_model_input` | 只读已知键 | `cameras` 被静默忽略，不报错也不解码 |

这不是模型/FOV 问题，是**传输协议**问题；不补这三处，6V 相机永远到不了远端。

---

## 2. JSON-safe envelope

新增 `s7_remote_cameras_payload.py`，格式：

```json
"cameras": {
  "format": "ivfc_cam1",
  "encoding": "base64",
  "frame_idx": 9,
  "timestamp": 2.0,
  "camera_order": ["CAM_FRONT", "CAM_FRONT_RIGHT", "CAM_FRONT_LEFT",
                   "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT"],
  "blob": "<base64 of IVFCAM1 length-prefixed bundle>"
}
```

- `blob` 内部仍是第 93 轮的 `IVFCAM1`：header + metadata JSON + 每路长度前缀 JPEG，**不重复 base64**；
- 外层 base64 只是为了过 JSON，不改变容器；
- `decode_cameras_json` 校验 `format`/`encoding`/`camera_order`/`frame_idx`/`timestamp`，再走 `decode_camera_bundle` 的 magic/长度/尾字节校验；
- `encode_model_input_with_cameras` 先调用官方 `encode_model_input`，再附加 envelope，避免复制官方字段逻辑。

---

## 3. CPU-only 往返结果

```text
OK: S7 remote cameras payload (CPU only).
  official encode_model_input: `cameras` key absent (subclass field dropped)
  raw add_cameras_to_payload: bytes blob 1684.2 KiB -> json.dumps TypeError
  base64 envelope: 2245.6 KiB ASCII, 6 cameras, order preserved
  wire body: 2246.5 KiB (1.71% of 128 MiB limit)
  json.loads -> decode_cameras_json: K/lidar2img/JPEG identical
  decode_model_input: accepts JSON but ignores `cameras` (server not wired)
  => remote needs an explicit client field + server-side camera decode
```

断言覆盖：

- `encode_model_input(ModelInputCameras)` 结果无 `cameras` 键；
- 原始 bytes envelope 在 `json.dumps` 时失败；
- base64 envelope 经 `json.dumps` → `json.loads` 后，6 路相机顺序、K 3×3、lidar2img 3×4、JPEG 字节全部一致；
- `decode_model_input` 能正常解出旧字段，但没有 `cameras` 属性（服务端未接线）；
- 错误 `format` / 乱序 `camera_order` 会被拒绝；
- 请求体 2246.5 KiB，占服务端 `_MAX_BODY_BYTES = 128 MiB` 的 **1.71%**。

测试：`experiments/ad_models/test_s7_remote_cameras_payload.py`。

---

## 4. 接入路径（下一轮可直接做）

客户端（实验侧，不改 SDK）：

```python
payload = encode_model_input_with_cameras(model_input, bundle)
body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
```

服务端（`remote_model_service.py`，正式改需协调）：

```python
model_input = decode_model_input(payload)
if payload.get("cameras"):
    bundle = decode_cameras_json(payload["cameras"])
    model_input = ModelInputCameras.from_model_input(model_input, bundle)
```

前提是把 `decode_cameras_json` / `ModelInputCameras` 放进服务端可导入的协议模块（当前它们在 `experiments/ad_models/`，服务端只 import `ivfc_agent.models.remote_backend`）。  
正式 SDK 化仍有两条路：

1. 保守：服务端显式读 `payload["cameras"]`，客户端用 `encode_model_input_with_cameras`；
2. 正式：`ModelInput` 加 `cameras` 字段，`encode_model_input`/`decode_model_input` 成对支持；因为字段有默认值，旧请求保持兼容。

---

## 5. 证明了什么 / 没证明什么

### 证明

- raw bytes 不能进当前 JSON 协议；
- base64 envelope 能无损过 `json.dumps`/`json.loads`；
- 官方 `encode_model_input` 不会自动携带子类 `cameras`；
- 服务端当前会静默忽略 `cameras`；
- 6 路 1600×900 JPEG20 的 body 远低于 128 MiB 限制。

### 没证明

- 真实 HTTP 往返（本轮不启服务、不发请求）；
- 服务端解码后模型能消费 6V（服务端未改）；
- 真实图像尺寸/质量下的带宽/延迟；
- 多帧队列、重试、超时、并发；
- CARLA/GPU/模型精度。

---

## 6. 限制

- 合成随机 JPEG；真实相机图像通常更小，但未测；
- 未接 `remote_model_service`，只做 JSON 层往返；
- 未改 SDK/服务端，正式字段仍待合并；
- 128 MiB 是服务端常量，不代表网络/推理延迟预算。

---

## 7. 参考

- `experiments/ad_models/s7_remote_cameras_payload.py`
- `experiments/ad_models/test_s7_remote_cameras_payload.py`
- `experiments/ad_models/s7_camera_model_input.py`
- `experiments/ad_models/sparsedrivev2_camera_bundle.py`
- `sdk/examples/ivfc_agent/models/remote_backend.py`
- `sdk/examples/remote_model_service.py`
- `S7_CAMERA_MODEL_INPUT_WRAPPER.md`、`S7_MODELINPUT_CAMERAS_FIELD.md`、`S7_CAMERA_BUNDLE_PROTO.md`
