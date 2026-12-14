# S7 RGB/BGR 通道顺序契约（fixed-rig → ORION/MindDrive/SimLingo）

更新：2026-12-11  
来源：`Open_Docker/sdk/examples/ivfc_agent/sensors.py` + `PCLA/pcla_agents/{orion,minddrive,simlingo}`。只读，未跑 CARLA/GPU。  
结论先行：**fixed-rig SDK 给的是 RGB，ORION/MindDrive/SimLingo 都按 CARLA 的 BGR 处理**；直接把 fixed-rig RGB 喂给 agent 会 R/B 互换。适配层必须先 `rgb[..., ::-1]` 转 BGR。

---

## 1. fixed-rig SDK 输出是 RGB

`sdk/examples/ivfc_agent/sensors.py`：

```python
image = Image.frombuffer('RGB', (width, height), arr, 'raw', 'BGRX', 0, 1)
return np.asarray(image, dtype=np.uint8)
```

`contracts.py` 也明确写：

```python
rgb_sequence: list[np.ndarray]  # oldest -> newest, RGB uint8
bev_rgb: np.ndarray | None      # current front RGB
```

所以官方 `ModelInput` 里的图是 **RGB**。

---

## 2. ORION/MindDrive 按 BGR 处理

两个 agent 的 `tick()`：

```python
img = input_data[cam][1][:, :, :3]      # CARLA sensor -> BGRA/BGR
_, img = cv2.imencode('.jpg', img, [JPEG_QUALITY, 20])
img = cv2.imdecode(img, cv2.IMREAD_COLOR)  # -> BGR
```

pipeline：

```python
NormalizeMultiviewImage(mean=[123.675,116.28,103.53],
                        std=[58.395,57.12,57.375],
                        to_rgb=True)
```

`to_rgb=True` 会把 BGR 翻成 RGB，再减 ImageNet mean/std。

如果直接把 fixed-rig RGB 喂进来：

```text
RGB(10,20,30) --to_rgb--> (30,20,10)  # R/B 互换
```

模型看到的颜色顺序就错了。

---

## 3. SimLingo 也按 BGR 处理

`agent_simlingo.py`：

```python
_, compressed_image_i = cv2.imencode('.jpg', camera)
camera = cv2.imdecode(compressed_image_i, cv2.IMREAD_UNCHANGED)
rgb_pos = cv2.cvtColor(camera, cv2.COLOR_BGR2RGB)
```

同样假设 `camera` 是 BGR。fixed-rig RGB 直接喂会变成 BGR。

---

## 4. 修复方式

适配层统一：

```python
# fixed-rig SDK -> agent
img_bgr = np.ascontiguousarray(img_rgb[..., ::-1])
```

然后：

- ORION/MindDrive：`tick`/`test_pipeline` 的 `to_rgb=True` 会把它恢复成 RGB；
- SimLingo：`COLOR_BGR2RGB` 会把它恢复成 RGB。

不推荐把 ORION/MindDrive 的 `to_rgb` 改成 `False` 再改 mean/std 顺序：权重是按 RGB ImageNet 统计训练的，容易引入隐蔽偏差。

---

## 5. 其他相关细节

- **JPEG quality 20**：ORION/MindDrive `tick` 会 `cv2.imencode('.jpg', ..., 20)` 再 `imdecode`；如果 fixed-rig 直接喂原始 PNG/数组，分布会不同。S7 smoke 应先复现 JPEG20 再谈性能。
- **`bev` 伪相机**：ORION/MindDrive 的 `bev` 只用于 `save()` 调试，不进 `results`/`inference_only_pipeline`/模型；fixed-rig 没有 top-down 相机也不会影响模型（PCLA 端口已改成可选）。不需要为了模型单独 spawn `bev`。
- **SimLingo 图像预处理**：除 BGR→RGB 外，还有底部裁剪 + InternVL2 `dynamic_preprocess`；不要只做通道转换。

---

## 6. 复现

`experiments/ad_models/test_rgb_bgr_agents.py` 已运行通过：

```text
RGB (SDK)      : (10, 20, 30)
BGR (agent)    : (30, 20, 10)
ORION direct   : (30, 20, 10) -> WRONG
ORION with BGR : (10, 20, 30) -> OK
SimLingo direct: (30, 20, 10) -> WRONG
SimLingo + BGR : (10, 20, 30) -> OK
```

---

## 7. 参考

- `Open_Docker/sdk/examples/ivfc_agent/sensors.py`
- `Open_Docker/sdk/examples/ivfc_agent/contracts.py`
- `PCLA/pcla_agents/orion/orion_agent.py`（`tick`）
- `PCLA/pcla_agents/minddrive/minddrive_agent.py`（`tick`）
- `PCLA/pcla_agents/simlingo/agent_simlingo.py`（`BGR2RGB`）
- `experiments/ad_models/test_rgb_bgr_agents.py`
