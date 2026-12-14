# S7 6V checkpoint 盘点：SparseDriveV2 846 MiB、HiP-AD 1119 MiB、AlignDrive 未知

更新：2026-12-13  
来源：Hugging Face mirror API（`wenchaosun/SparseDriveV2`）、GitHub Releases API（`nullmax-vision/HiP-AD`）、三个 agent 源码。只查元数据/HEAD，**未下载权重**；未跑 CARLA/GPU。  
结论先行：SparseDriveV2 stage2 checkpoint **887,103,732 B（846.0 MiB）**，HiP-AD **1,173,535,966 B（1119.2 MiB）**；两者都有 SHA-256，权重文件本身远小于 3090 的 24GB。**SparseDriveV2 CARLA 闭环只需 checkpoint + 6 个 B2D anchor，合计 0.862 GiB**；全 HF repo 5.85 GiB 里的 infos/NAVSIM 权重不是推理依赖（详见 `SPARSEDRIVEV2_EVAL_ASSETS.md`）。AlignDrive 的 Google Drive 在当前网络取不到 size，仍标“未实测”。加载策略差异更值得注意：SparseDriveV2 **strict=True**；AlignDrive 的 inference config 是 **strict_checkpoint=True**（agent fallback 为 False）；HiP-AD 先 `wrap_fp16_model` 再用 **默认 non-strict** 加载。

---

## 1. 文件/大小/哈希

| 模型 | 文件 | 大小 | SHA-256 | 来源 |
|---|---|---:|---|---|
| SparseDriveV2 | `sparsedrive_small_b2d_stage2.pth` | **887,103,732 B / 846.0 MiB** | `f15c889b759734894e6ac906403df55a9973d7e60e3101da3ac71e9091f7b130` | HF `wenchaosun/SparseDriveV2` |
| SparseDriveV2 | `sparsedrive_small_b2d_stage1.pth` | 907,962,561 B / 866.0 MiB | `2b91f953a71b8c58f98107670f23bda4ab9eaf12d476af897f34f42165a09de2` | 同上 |
| HiP-AD | `hipad_stage2.pth` | **1,173,535,966 B / 1119.2 MiB** | `7711b693293533463732d8a3efa8d5148d203344aad727a4661cb84263613956` | GitHub release `weighs` |
| AlignDrive | Google Drive file | **unknown** | unknown | id `1Z91nzvlXuyzKPjxyViKjjfYOpq7RbU6t` |

HiP-AD release HEAD 返回 200，`content-length: 1173535966`；GitHub API 的 `digest` 与上表一致。

---

## 2. 加载策略审计

### SparseDriveV2

```python
checkpoint = load_checkpoint(model, self.ckpt_path, map_location='cpu', strict=True)
```

- `strict=True`：**key 不匹配会直接失败**；这对发现 patch/head 漂移是好事；
- 但任何新增/改名 head、去掉 `bev` 分支、改 `MMDataParallel` 包装，都必须保持 state_dict key 一致；
- 配置里有 `fp16 = dict(loss_scale=32.0)`，但 agent 没有 `wrap_fp16_model`，S7 推理实际按 FP32 走（以 agent 源码为准）。

### AlignDrive

```python
# inference_config.py
strict_checkpoint = True

# b2d_agent.py
checkpoint = load_checkpoint(model, self.ckpt_path, map_location='cpu',
                             strict=cfg.get('strict_checkpoint', False))
```

- B2D eval 用 `projects_sp/configs/inference/aligndrive_inference.py`，其中 **strict=True**；
- 如果误用不含 `strict_checkpoint` 的 config，agent 会 **静默 fallback 到 non-strict**，缺 key 可能不报错；
- 建议在 fork 里显式打印/断言 `missing_keys`/`unexpected_keys`，不要依赖 config 默认。

### HiP-AD

```python
fp16_cfg = cfg.get("fp16", None)
if fp16_cfg is not None:
    wrap_fp16_model(self.model)
checkpoint = load_checkpoint(self.model, self.ckpt_path, map_location='cpu')
```

- 先 FP16 wrap，再加载 checkpoint；mmcv `load_checkpoint` 默认 **strict=False**；
- 缺 key/多余 key 可能只打日志，不会中止；
- 配置 `fp16 = dict(loss_scale=32.0)` 会触发上述路径；
- 建议 preflight 打印 `missing_keys` / `unexpected_keys`，并确认 FP16 转换后 dtype 正常。

---

## 3. 参数/显存粗估

假设 checkpoint 只含 FP32 权重：

```text
SparseDriveV2 stage2: 887,103,732 / 4 ≈ 221.8M params
HiP-AD stage2:       1,173,535,966 / 4 ≈ 293.4M params
```

- 两个权重文件都远小于 24GB；3090 **仅放权重**没有问题；
- 但激活、BEV/注意力峰值、FP16 转换、batch=1 的真实 VRAM 仍未测；
- 不能把“文件大小”当作“3090 一定能跑”的证明；
- AlignDrive 的 checkpoint 大小未知，不能做同样的粗估。

---

## 4. CPU-only 校验

```text
OK: S7 6V checkpoint inventory / load policy (CPU only).
  model          file                          size          ~params  load policy
  SparseDriveV2  sparsedrive_small_b2d_stage2.pth   846.0 MiB   221.8M  strict=True
  HiP-AD         hipad_stage2.pth              1119.2 MiB   293.4M  fp16 + default non-strict
  AlignDrive     Google Drive (id 1Z91nz...) unknown       -       inference strict=True
  SparseDriveV2 sha256 f15c889b759734894e6ac906403df55a9973d7e60e3101da3ac71e9091f7b130
  HiP-AD       sha256 7711b693293533463732d8a3efa8d5148d203344aad727a4661cb84263613956
  => weight files fit 24 GB, but 3090 VRAM/latency still unmeasured
```

测试：`experiments/ad_models/test_s7_6v_checkpoint_inventory.py`。  
元数据：`experiments/ad_models/s7_6v_checkpoint_metadata.json`。

---

## 5. 证明了什么 / 没证明什么

### 证明

- SparseDriveV2/HiP-AD checkpoint 的字节数、SHA-256、下载源；
- 三个 agent 的 checkpoint 加载 strict 策略（含 AlignDrive config fallback 风险）；
- 权重文件本身远小于 24GB；
- AlignDrive 的 Google Drive size 在当前网络不可得。

### 没证明

- 3090 上的真实 VRAM/延迟（未加载权重）；
- AlignDrive checkpoint 大小/哈希；
- checkpoint 是否含非权重 buffer/optimizer state；
- 加载后的精度/CARLA 闭环；
- 下载完整性（未下载，仅 API 元数据）。

---

## 6. 参考

- `experiments/ad_models/test_s7_6v_checkpoint_inventory.py`
- `experiments/ad_models/s7_6v_checkpoint_metadata.json`
- <https://huggingface.co/wenchaosun/SparseDriveV2>
- <https://github.com/nullmax-vision/HiP-AD/releases/tag/weighs>
- `repos/ad_models/{sparsedrivev2,aligndrive,hipad}` 的 agent/config
- `SPARSEDRIVEV2_NOTE.md`、`ALIGNDRIVE_NOTE.md`、`HIPAD_NOTE.md`
