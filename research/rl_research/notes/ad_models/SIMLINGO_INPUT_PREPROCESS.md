# SimLingo 输入预处理：形状兼容，FOV 不兼容

更新：2026-12-12  
来源：`PCLA/pcla_agents/simlingo/{agent_simlingo.py,internvl2_utils.py,simlingo_training/dataloader/dataset_base.py,simlingo_training/config.py}`、`sdk/ivfc_mkz_scene0061_rig.json`。只读；未跑 CARLA/GPU。  
结论先行：SimLingo 的输入 **tensor 形状可以适配**：1600×900 和 1024×512 在底部 30% 裁剪后都走 `(2,1)` 动态切图，得到 **2 张 896×448 图块**（`use_global_img=False` 时无 thumbnail）。但 FOV 仍是 fixed-rig **64.56°** vs SimLingo **110°**；resize/crop 不能加宽 FOV。因此输入 adapter 不是主要 blocker，**FOV 分布差才是**。

---

## 1. 源码流程

`agent_simlingo.py::tick()`：

```python
_, compressed_image_i = cv2.imencode('.jpg', camera)
camera = cv2.imdecode(compressed_image_i, cv2.IMREAD_UNCHANGED)
rgb_pos = cv2.cvtColor(camera, cv2.COLOR_BGR2RGB)
rgb_pos = rgb_pos[:int(rgb_pos.shape[0] - (rgb_pos.shape[0] * 4.8) // 16), :, :]
...
images = dynamic_preprocess(
    image, image_size=448,
    use_thumbnail=self.cfg.model.vision_model.use_global_img,
    max_num=2,
)
```

训练侧 `dataset_base.py` 同样裁掉 `4.8/16`（30%）底部。

`use_global_img` 默认：

```python
use_global_img: bool = False
```

因此 `max_num=2`、无 thumbnail。

---

## 2. 形状计算

| 输入 | 30% 裁剪后 | aspect | target ratio | tiles |
|---|---:|---:|---:|---:|
| fixed-rig 1600×900 | 1600×630 | 2.54 | (2,1) | 2 × 896×448 |
| training 1024×512 | 1024×359 | 2.85 | (2,1) | 2 × 896×448 |

两者都产生 **2 个 896×448 tile**，所以 processor 形状兼容。若 `use_global_img=True`，会多一个 448×448 thumbnail，变成 3 张；必须与训练配置一致。

CPU-only 校验：

```text
OK: SimLingo input preprocessing (CPU only).
  fixed 1600x900 -> crop 30% -> 1600x630 -> 2x1 tiles = 896x448 (2 tiles)
  train 1024x512 -> crop 30% -> 1024x359 -> 2x1 tiles = 896x448 (2 tiles)
  shape compatible; FOV remains 64.56 vs 110 -> resize cannot fix
```

---

## 3. FOV 仍是硬 blocker

- fixed-rig CAM_FRONT FOV = **64.56°**；
- SimLingo 训练 FOV = **110°**；
- 20m 处水平覆盖：fixed 25.27m vs 110° 57.13m（**2.26×**）；
- resize 只改像素密度，crop 只会更窄；
- 所以输入 adapter 可以把图送进模型，但模型看到的是更窄的视野。

详见 `S7_FOV_MISMATCH.md`。

---

## 4. 对 S7 的影响

- SimLingo 的输入 shape/tiling 适配成本低；
- 真正的风险是 FOV 分布差，不能靠 resize 解决；
- 若要认真用 SimLingo，需要 fixed-rig 数据 LoRA/fine-tune，或换更宽的前视相机；
- 当前 SimLingo 仍只是 SafeDriveVLA 的低成本 baseline，不是 S7 首选。

---

## 5. 参考

- `PCLA/pcla_agents/simlingo/agent_simlingo.py`
- `PCLA/pcla_agents/simlingo/internvl2_utils.py`
- `PCLA/pcla_agents/simlingo/simlingo_training/dataloader/dataset_base.py`
- `experiments/ad_models/test_simlingo_input_preprocess.py`
- `S7_FOV_MISMATCH.md`、`SIMLINGO_OUTPUT_ADAPTER.md`
