# SafeDriveVLA checkpoint 依赖与 dtype：全量模型需要三份外部资产

更新：2026-12-12  
来源：`safedrive_vla/configs/experiment/*.yaml`、`team_code/agent_safedrive.py`、`team_code/config.py`、`safedrive_vla/models/dreaming.py`、`safedrive_vla/models/backbone.py`、`docs/install.md`、`docs/getting_started.md`。只读；未下载权重、未跑 CARLA/GPU。  
结论先行：**SafeDriveVLA 全量 checkpoint 不是单文件可跑**，除 VLA 权重外还需要 **InternVL3-1B-HF（固定 revision）**、**V-JEPA2 ViT-L encoder**、**world-model predictor** 三份外部资产。`baseline_mode` 去掉 world model，`baseline` 再去掉 mode token；两者可作为 smoke 降级路径。另有两个 preflight 风险：训练配置与发布文档的 predictor 路径不同；`predictor_ckpt=None` 不会报错，而是 **静默使用随机 predictor**。world model 始终被强制为 FP32，不能按 bf16 估算显存。

---

## 1. Checkpoint 矩阵

| 发布目录 | Mode token | World model | 外部依赖 | 用途 |
|---|---:|---:|---|---|
| `safedrive_vla` | ✓ | ✓ | InternVL + V-JEPA2 + predictor | 论文主结果；S7 首选 |
| `baseline_mode` | ✓ |  | InternVL | 无 world model 的消融/降级 |
| `baseline` |  |  | InternVL | 最简消融/降级 |

对应训练配置：

- `safedrive_vla/configs/experiment/safedrive_vla.yaml`
- `safedrive_vla/configs/experiment/baseline_mode.yaml`
- `safedrive_vla/configs/experiment/baseline.yaml`

`baseline_mode` / `baseline` 的 B2D 分数不在本地 README 表格中，**未实测**；只能作为 smoke/降级路径，不能据此替代全量模型。

---

## 2. 全量模型的外部资产

`docs/install.md` / `docs/getting_started.md`：

```text
ckpts/
├── safedrive-vla/
│   ├── safedrive_vla/model.ckpt + config.yaml
│   ├── baseline_mode/model.ckpt + config.yaml
│   ├── baseline/model.ckpt + config.yaml
│   └── world_model/latest.pt          # latent predictor
└── vjepa2/
    └── vitl.pt                        # V-JEPA2 ViT-L encoder
```

另外，InternVL3-1B-HF 由 `load_processor()` / `load_vlm()` 首次使用时下载；revision 固定为：

```text
014c0583a0d4bedf29fbe2dbff4f865eb998e171
```

`load_policy()` 会把 config 中的相对路径重写为仓库根目录：

```python
for key in ("encoder_ckpt", "predictor_ckpt", "action_anchor_path"):
    cfg.model.world_model[key] = _repo_path(cfg.model.world_model[key])
```

因此 `config.yaml` 里的路径应相对 **SafeDriveVLA 仓库根**，不是相对 checkpoint 目录。

---

## 3. 路径不一致：训练配置 vs 发布文档

训练配置：

```yaml
world_model:
  encoder_ckpt: ckpts/vjepa2/vitl.pt
  predictor_ckpt: work_dirs/world_model/latest.pt
  action_anchor_path: safedrive_vla/assets/action_anchors.npz
```

发布文档：

```text
safedrive_vla also reads the world model
ckpts/safedrive-vla/world_model/latest.pt
```

两者不是同一个路径：

- `work_dirs/world_model/latest.pt` 是训练产物路径；
- `ckpts/safedrive-vla/world_model/latest.pt` 是发布权重路径。

**发布目录里的 `config.yaml` 必须在 smoke 前单独核对。** 如果直接拿训练 YAML 配发布权重，会找不到 predictor。本次未下载 HF 权重，released `config.yaml` 内容 **未核对/未实测**。

---

## 4. 静默风险：predictor_ckpt=None

`safedrive_vla/models/dreaming.py`：

```python
self.world_model.predictor = build_predictor(...)
if predictor_ckpt is not None:
    if not os.path.isfile(predictor_ckpt):
        raise FileNotFoundError(...)
    state = torch.load(predictor_ckpt, map_location="cpu")
    self.world_model.predictor.load_state_dict(state["predictor"])
```

如果 `world_model` 已启用但 `predictor_ckpt` 为 `None`：

- 不会报错；
- `build_predictor()` 的随机初始化权重会保留；
- world model 仍然参与 dreaming；
- 结果可能明显变差，但日志里不一定有显式 warning。

因此 smoke 前必须检查：

```python
assert cfg.model.world_model.predictor_ckpt is not None
assert os.path.isfile(cfg.model.world_model.predictor_ckpt)
```

不要只依赖 `load_policy()` 的 `missing` 检查；它只强制检查 `target_point_encoder`、`path_head`、`world_state_projector` 三类 trainable key。

---

## 5. dtype / 显存规划

`load_policy()`：

```python
torch.set_default_dtype(torch.bfloat16)
model = hydra.utils.instantiate(...)
torch.set_default_dtype(default_dtype)
model = model.to(device).eval()
```

`WorldModelDreamer._apply()`：

```python
self.world_model.to(torch.float32)
```

world model forward：

```python
with torch.amp.autocast("cuda", enabled=False):
    ...
```

结论：

- VLM 主体是 **bf16**；
- frozen world model（V-JEPA2 ViT-L + predictor）始终是 **FP32**；
- 不能把 world model 当成 bf16 来估算显存；
- 全量模型至少包含 InternVL3-1B + FP32 V-JEPA2 ViT-L + predictor + 128-token 生成激活；
- 3090 24GB 是否够、单帧延迟是否 <1s，**未实测**。

如果 24GB 紧张，优先用 `baseline_mode` 做接口/预处理 smoke，再单独测全量 world model；不要先改 dtype 绕过，因为 `_apply()` 会强制回到 FP32。

---

## 6. 与 S7 smoke 的关系

全量 SafeDriveVLA 的最小 preflight：

1. 确认 `safedrive_vla/config.yaml` 存在且 `predictor_ckpt` 非空；
2. 确认 `ckpts/vjepa2/vitl.pt` 与 `world_model/latest.pt` 都存在；
3. 确认 InternVL3-1B-HF revision 正确；
4. 记录 `wm_enabled`、`wm_steps=5`、`max_new_tokens=128`；
5. 确认 world model cadence 是 **4Hz**（`frame_subsample = 20/4 = 5`），不是每个 20Hz tick 都更新；
6. 再测 FP16/BF16 VLM + FP32 WM 的峰值显存和单帧延迟。

若全量模型显存/延迟不可接受：

- `baseline_mode` 先验证单前视输入/输出/控制链；
- `baseline` 进一步去掉 mode token；
- 但两者都不是论文主结果，不能直接作为最终 S7 选择。

---

## 7. CPU-only 校验

`experiments/ad_models/test_safedrivevla_checkpoint_deps.py`：

```text
OK: SafeDriveVLA checkpoint dependencies (CPU only).
  full: mode token + world model (V-JEPA2 ViT-L + predictor)
  baseline_mode: mode token only; baseline: neither
  full predictor config: work_dirs/world_model/latest.pt
  released docs: ckpts/safedrive-vla/world_model/latest.pt (verify config.yaml)
  predictor_ckpt=None -> random predictor, no exception
  VLM bf16; frozen world model forced fp32; 128 new tokens; 4 Hz WM cadence
```

不是模型推理结果，是配置/源码契约检查。

---

## 8. 参考

- `repos/ad_models/safedrive_vla/docs/install.md`
- `repos/ad_models/safedrive_vla/docs/getting_started.md`
- `repos/ad_models/safedrive_vla/safedrive_vla/configs/experiment/{safedrive_vla,baseline_mode,baseline}.yaml`
- `repos/ad_models/safedrive_vla/team_code/{agent_safedrive.py,config.py}`
- `repos/ad_models/safedrive_vla/safedrive_vla/models/{dreaming.py,backbone.py}`
- `experiments/ad_models/test_safedrivevla_checkpoint_deps.py`
- `SAFEDRIVEVLA_NOTE.md`、`SAFEDRIVEVLA_PADDING_BUG.md`
