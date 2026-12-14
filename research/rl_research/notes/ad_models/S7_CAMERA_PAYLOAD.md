# S7 6 相机传输体积：不要用 `task`，JPEG20 才可行

更新：2026-12-12  
来源：`sdk/examples/ivfc_agent/models/remote_backend.py`、`contracts.py`、`tools/precompute_automot_features.py`、`PCLA/pcla_agents/{orion,minddrive}` 的 JPEG20 预处理。只读，未跑 CARLA/GPU。  
结论先行：6 路 1600×900 相机如果塞进 `ModelInput.task`，`_json_safe` 会把 ndarray 变成嵌套 list，约 **99 MB/帧**；`encode_array(image=True)` 只做 PNG，约 **7.3 MB/帧**；JPEG quality 20 约 **0.34 MB/帧**（6 路合计）。S7 远程 6 相机必须走专用的 `cameras` 字段 + JPEG20（或二进制协议），不能复用 `task` 或现有 PNG 编码。

---

## 1. 三种传输方式的实测/估算

用 `tfv5_alltowns+notown13/rgb_front_f00.jpg` 放大到 1600×900 作为样本：

| 方式 | 6 路合计/帧 | 10Hz | 20Hz | 备注 |
|---|---:|---:|---:|---|
| `ModelInput.task` 嵌套 list | **~99 MB** | ~990 MB/s | ~1.98 GB/s | `_json_safe` 把 ndarray 转 list，无压缩 |
| `encode_array(image=True)` PNG | **~7.3 MB** | ~73 MB/s | ~146 MB/s | 现有 remote_backend 只支持 PNG |
| JPEG quality 20 | **~0.34 MB** | ~3.4 MB/s | ~6.8 MB/s | ORION/MindDrive 训练格式 |

CPU-only 输出（`test_s7_camera_payload.py`）：

```text
OK: S7 6-camera payload transport (CPU only).
  sample: rgb_front_f00.jpg resized to 1600x900
  task nested-list estimate: 99.2 MB/frame (6 cams)
  PNG base64: 1.22 MB/frame, x6=7.29 MB
  JPEG20 base64: 56.3 KB/frame, x6=0.34 MB
  JPEG20 10Hz x6: 3.38 MB/s; 20Hz: 6.75 MB/s
```

这是样本估计，不是 fixed-rig 实拍；但数量级足够说明问题。

---

## 2. 为什么 `task` 不行

`remote_backend._json_safe()`：

```python
if isinstance(value, np.ndarray):
    return value.tolist()
```

- 不做 PNG/JPEG 压缩；
- 不做 base64；
- JSON 里每个 uint8 都是数字 + 逗号；
- decode 后 `task` 仍是 list，不是 ndarray，消费方还要自己 reshape。

6 路 1600×900×3 ≈ 25.9M 个数值，按每个 ~3–4 字节 JSON，约 100 MB/帧；20Hz 不可能。

---

## 3. 为什么现有 PNG 也不够

`encode_array(image=True)` 只支持 PNG（Pillow `Image.save(format='PNG')`）：

```python
Image.fromarray(rgb).save(buf, format='PNG')
```

- 自然图像 PNG 仍然较大（样本 6 路 ~7.3 MB/帧）；
- 10Hz 约 73 MB/s、20Hz 约 146 MB/s，HTTP/JSON + base64 开销会更高；
- `remote_backend` 的 `rgb_sequence` 是 4 帧前视，本身已经不小；再加 6 路 PNG 不现实。

---

## 4. 推荐方案

### 4.1 专用 `cameras` 字段 + JPEG20

请求增加：

```json
"cameras": {
  "front":      {"format": "JPEG", "quality": 20, "shape": [900,1600,3], "data": "..."},
  "front_left": {...},
  ...
}
```

- 6 路合计 ~0.34 MB/帧；
- 10Hz 约 3.4 MB/s，20Hz 约 6.8 MB/s，HTTP 可承受；
- 与 ORION/MindDrive 训练时的 JPEG20 分布一致；
- 保留 `rgb_sequence`/`bev_rgb` 给 AutoMoT。

### 4.2 注意双重 JPEG

ORION/MindDrive 的 `tick()` 会对输入再做一次 JPEG20 编解码。如果远程服务已经发了 JPEG20：

- 服务端解码后，pipeline 再 JPEG20 → **双重压缩**；
- 要么在 S7 pipeline 里跳过第二次 JPEG（推荐），
- 要么发送无损但更小的预缩放图，并同步调整标定/FOV。

### 4.3 分辨率

- ORION/MindDrive 训练输入是 1600×900，然后 `resize=0.4` + crop 得到 640×360；
- 如果远程先缩到 640×360 再发，payload 还能降一个量级；
- 但必须在模型 pipeline 里跳过重复 resize/crop，并保证 `lidar2img`/K 使用预处理后的标定（见 `FIXED_RIG_CAMERA_CONTRACT.md`）。

### 4.4 不要用 `task` 作为图像通道

`task` 适合轻量元数据（camera id、格式标记），不适合像素。可以把 `task['camera_layout']`/`task['image_format']` 作为标记，但图像本身走 `cameras` 字段。

---

## 5. 对 S7 部署的影响

1. 6V 模型（ORION/MindDrive/TFv6）远程推理必须有 `cameras` 字段或二进制传输；现有 `ModelInput`/remote 协议不够。
2. JPEG20 是可行格式；PNG 6 路太大；`task` 嵌套 list 完全不可行。
3. 模型周期 10Hz（`model_period_steps=2`）时，JPEG20 约 3.4 MB/s，仍需要稳定内网/本机回环。
4. 若只做单帧 smoke，可以临时用 PNG/task；正式闭环不要。
5. SimLingo 只前视，现有 PNG 前视已经在用；6V 才需要这套。

---

## 6. 参考

- `Open_Docker/sdk/examples/ivfc_agent/models/remote_backend.py`（`_json_safe` / `encode_array` / `encode_model_input`）
- `Open_Docker/sdk/examples/ivfc_agent/contracts.py`（`ModelInput`）
- `PCLA/pcla_agents/orion/orion_agent.py`（JPEG quality 20）
- `PCLA/pcla_agents/minddrive/minddrive_agent.py`（JPEG quality 20）
- `experiments/ad_models/test_s7_camera_payload.py`
- `S7_MULTICAM_INTERFACE_GAP.md`
- `FIXED_RIG_CAMERA_CONTRACT.md`
