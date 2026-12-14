# SimLingo 输入契约：target point 模式不吃 20 route / command tensor

更新：2026-12-12  
来源：`PCLA/pcla_agents/simlingo/{agent_simlingo.py,config_simlingo_base.py,simlingo_training/utils/custom_types.py}`。只读，未加载权重、未跑 CARLA/GPU。  
结论先行：SimLingo 默认 `eval_route_as='target_point'`；`DrivingInput` 只有 **单个 `target_point` (B,2)**，没有 `route` / `command` 字段。prompt 里用两个 `<TARGET_POINT>` 占位符承载 near/far 目标点。**20×2 route 是输出，不是输入**；`result['command']` 虽然被计算，但没有进入 `DrivingInput`，在 target point 模式下不参与模型前向。

---

## 1. `DrivingInput` 的真实字段

`simlingo_training/utils/custom_types.py`：

```python
class DrivingInput(NamedTuple):
    camera_images: Tensor        # [B, T, N, C, H, W]
    image_sizes: Tensor
    camera_intrinsics: Tensor    # [B, N, 3, 3]
    camera_extrinsics: Tensor    # [B, N, 4, 4]
    vehicle_speed: Tensor        # [B, S]
    target_point: Tensor         # [B, 2]
    prompt: LanguageLabel
    prompt_inference: LanguageLabel
```

没有：

- `route` 字段；
- `command` 字段；
- `next_target_point` 字段。

`next_target_point` 只通过 prompt 的两个 `<TARGET_POINT>` 占位符进入语言模型：

```python
target_points = [ego_target_point, ego_next_target_point]
target_points_np = np.array(target_points)  # (2,2)
result['route'] = torch.from_numpy(target_points_np).unsqueeze(0)
placeholder_values = {'<TARGET_POINT>': target_points_np}
prompt_tp = "Target waypoint: <TARGET_POINT><TARGET_POINT>."
```

`result['target_point']` 是单个 `(1,2)`，进入 `DrivingInput.target_point`。

---

## 2. command 在 target point 模式下不参与前向

`agent_simlingo.py` 仍计算：

```python
one_hot_command = t_u.command_to_one_hot(self.commands[-2])
result['command'] = torch.from_numpy(one_hot_command[np.newaxis])...
```

但 `result['command']` 没有写入 `DrivingInput`，也没有在 `run_step` 里被读取。`eval_route_as='target_point'` 时，prompt 只用 target points 和 speed，不使用 command 文本。

只有 `eval_route_as='command'` 时，command 才进入 prompt 文本：

```python
prompt_tp = f'Command: {command}{next_command}.'
```

因此：

- target point 模式：不需要给 SimLingo 传 command；
- command 模式：需要字符串/模板，不是 6 维 one-hot；
- `result['command']` 的 one-hot 是遗留计算，不能假设它被模型消费。

---

## 3. 与 AutoMoT `ModelInput` 的映射

| AutoMoT `ModelInput` | SimLingo `DrivingInput` / prompt | 说明 |
|---|---|---|
| `target_point` (2,) | `target_point` (1,2) + prompt 第 1 个 `<TARGET_POINT>` | near 目标点，单位米，ego 系 |
| `next_target_point` (2,) | prompt 第 2 个 `<TARGET_POINT>` | far 目标点 |
| `speed` | `vehicle_speed` | scalar |
| `rgb_sequence[-1]` / `bev_rgb` | `camera_images` | 1 前视；需 RGB→BGR + JPEG + crop + dynamic preprocess |
| `route_ego` (N,2) | 不直接输入 | 仅用于生成 near/far target point；20×2 route 是输出 |
| `command` (str) | target point 模式不用 | command 模式才用文本 |

建议适配：

```python
target_point = model_input.target_point       # near, ego
next_target_point = model_input.next_target_point
# prompt target points: np.stack([target_point, next_target_point]) -> (2,2)
# DrivingInput.target_point: target_point[None] -> (1,2)
```

---

## 4. 相机输入仍需覆盖

`agent_simlingo.py`：

```python
self.DrivingInput["camera_intrinsics"] = get_camera_intrinsics(W, H, 110)
self.DrivingInput["camera_extrinsics"] = get_camera_extrinsics()  # [-1.5, 0, 2.0]
```

固定 rig 前视 FOV64.56、安装 x=0.307/z=1.477；必须覆盖这两个函数或用标定矩阵。并且：

- fixed-rig SDK 输出 RGB，SimLingo 期待 CARLA BGR → 先 `img[..., ::-1]`；
- JPEG quality 20；
- 底部约 30% 裁剪（`4.8/16`）；
- InternVL2 `dynamic_preprocess(image_size=448, max_num=2)`。

---

## 5. 模型前向实际只读 `camera_images` + prompt

对 `simlingo_training/models/**/*.py` 做 AST 扫描，`driving_input.<attr>` 只出现：

```text
['camera_images', 'prompt', 'prompt_inference']
```

没有读取：

- `target_point`
- `vehicle_speed`
- `camera_intrinsics`
- `camera_extrinsics`
- `image_sizes`

也就是说 `DrivingInput` 里的这些字段是**冗余/供可视化**的；真正进入模型的是：

- `camera_images`（InternVL2 图像 token）；
- prompt 文本中的 `Current speed: ...`；
- prompt 两个 `<TARGET_POINT>` 占位符（near/far）。

因此 adapter 不能只填 `DrivingInput.target_point`/`vehicle_speed` 就以为模型拿到了目标点和速度；必须构造正确的 prompt/placeholder。反过来，只填 `target_point` 字段、prompt 里没有目标点，模型也看不到。

---

## 6. `camera_intrinsics` 的 448 vs 1024 潜在错误

`agent_simlingo.py`：

```python
B, T, num_patches, C, H, W = processed_image.shape  # H=W=448 after dynamic preprocess
...
self.DrivingInput["camera_intrinsics"] = get_camera_intrinsics(W, H, 110)
```

而训练 `datamodule.py`：

```python
T, C, H, W = img_tmp.shape  # original image size, e.g. 1024x512
...
camera_intrinsics = get_camera_intrinsics(W, H, 110)
```

所以在 agent 侧，`camera_intrinsics` 用的是 **448×448** 的 dynamic-preprocess tile 尺寸，训练侧用的是 **原始图像尺寸**。用 FOV110 计算：

- 448 → fx ≈ **156.8**；
- 1024 → fx ≈ **358.5**。

这是一个潜在不一致。当前 `driving.py`/`adaptors.py` **不读取 camera_intrinsics**，所以对规划输出没有直接影响；但：

- 如果模型/可视化用 `camera_intrinsics` 投影 waypoint，会明显错误；
- 如果后续版本把 intrinsics 接入模型，必须修；
- fixed-rig adapter 无论如何都应覆盖 `get_camera_intrinsics/extrinsics`，并使用 fixed-rig K 和原始图像尺寸，不能依赖 agent 的 448。

---

## 7. CPU-only 校验

`experiments/ad_models/test_simlingo_input_contract.py` 用 `ast` 读取 `DrivingInput` 字段和 agent 源码：

```text
OK: SimLingo input contract (CPU only).
  DrivingInput fields: ['camera_images', 'image_sizes', 'camera_intrinsics',
                        'camera_extrinsics', 'vehicle_speed', 'target_point',
                        'prompt', 'prompt_inference']
  target_point: (2,) single; prompt target points: (2,2)
  no command/route input field; 20x2 route is output
  target_point mode prompt: Target waypoint: <TARGET_POINT><TARGET_POINT>.
  command one-hot (LANEFOLLOW): [0.0, 0.0, 0.0, 1.0, 0.0, 0.0] index 3
```

这不是模型推理结果，是源码/形状契约校验。

`experiments/ad_models/test_simlingo_actual_input.py` 进一步做 AST 扫描：

```text
OK: SimLingo actual input usage (CPU only).
  model reads: ['camera_images', 'prompt', 'prompt_inference']
  unused tensor fields: target_point, vehicle_speed,
                        camera_intrinsics, camera_extrinsics, image_sizes
  prompt carries speed + target points: present
  agent intrinsics uses 448 -> fx=156.8; training uses 1024 -> fx=358.5
  model currently ignores intrinsics; fixed-rig adapter should override K.
```

---

## 8. 参考

- `PCLA/pcla_agents/simlingo/agent_simlingo.py`（`result['target_point']` / `result['route']` / prompt）
- `PCLA/pcla_agents/simlingo/config_simlingo_base.py`（`eval_route_as='target_point'`）
- `PCLA/pcla_agents/simlingo/simlingo_training/utils/custom_types.py`（`DrivingInput`）
- `PCLA/pcla_agents/simlingo/transfuser_utils.py`（`command_to_one_hot`）
- `experiments/ad_models/test_simlingo_input_contract.py`
- `experiments/ad_models/test_simlingo_actual_input.py`
- `SIMLINGO_SPEED_WPS_CONTRACT.md`（上一轮输出契约）
