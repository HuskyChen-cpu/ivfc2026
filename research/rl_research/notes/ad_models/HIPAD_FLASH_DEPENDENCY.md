# HiP-AD：flash-attn 是 import-time 硬依赖，不是可选加速

更新：2026-12-14  
来源：`nullmax-vision/HiP-AD` 的 `attention.py`、`sparse_onedecoder.py`、`stage2_config.py`、`requirements.txt`（本地快照）。只读/CPU 审计；未安装 flash-attn、未 import torch/model、未跑 CARLA/GPU。  
结论先行：HiP-AD 不是“有 flash-attn 更快、没有也能跑”的方案。`attention.py` 在模块顶层 import `flash_attn.flash_attn_interface` 和 `flash_attn.bert_padding`；`sparse_onedecoder.py` 又从 `attention` import `gen_sineembed_for_position`，所以**只要 import 模型就会拉 flash_attn**。配置里还有 **6 个 `MultiheadFlashAttention`**，没有 `MultiheadAttention` fallback。结合第 124 轮“FA2.7 没有 torch1.13 wheel”，HiP-AD 的 `torch1.13+cu117+FA2.7` 栈不能直接装 wheel 跑。

---

## 1. 证据

`attention.py` 顶部：

```python
try:
    from flash_attn.flash_attn_interface import flash_attn_unpadded_kvpacked_func
except:
    from flash_attn.flash_attn_interface import flash_attn_varlen_kvpacked_func ...
from flash_attn.bert_padding import unpad_input, pad_input, index_first_axis
```

- 两个分支都依赖 `flash_attn`；没有 fallback；
- `unpad_input` 等也是顶层 import。

`sparse_onedecoder.py`：

```python
from .attention import gen_sineembed_for_position
```

- 即使不改 `MultiheadFlashAttention`，import decoder 也会执行 `attention.py` 的顶层 flash_attn import。

`stage2_config.py`：

```text
type="MultiheadFlashAttention"  x6
type="MultiheadAttention"       x0
```

`requirements.txt`：

```text
mmcv-full==1.7.1
flash-attn==2.7.0.post2
```

第 124 轮：FA release 的 cp38 资产从 torch2.1 起，**没有 torch1.13 wheel**。

---

## 2. 可行路线

| 路线 | 代价 | 风险 |
|---|---|---|
| 源码编译 FA2.7 + torch1.13/cu117 | 编译时间/依赖 | 未验证；FA2.7 可能要求更高 torch/C++ ABI |
| 装 FA2.3.2 cu117/torch1.13/cp38 wheel | 低 | **API 已查兼容**（4 个符号/签名都在）；运行/数值/性能未验证，且 requirements 仍 pin 2.7 |
| 升级 torch>=2.1 + 重装 mmcv/mmdet/CUDA ops | 大 | 需重新验证模型/权重/精度 |
| Patch `attention.py` 用纯 PyTorch fallback，并把 6 个 `MultiheadFlashAttention` 换成 `MultiheadAttention` | 中 | 改代码；速度/显存/精度需重测；不是官方路径 |
| 暂不使用 HiP-AD | 0 | 少一个备用候选 |

对 S7 的建议：

- **AlignDrive**：wheel 链完整（FA2.3.2 cu116/torch1.13），MIT；作为 6V 首选/备用更现实。
- **SparseDriveV2**：不需要 FA，wheel 完整；权重 license 仍待确认。
- **HiP-AD**：FA2.7 仍无 torch1.13 wheel；但 FA2.3.2 cu117/torch1.13 wheel 是候选 fallback（只需 4 个符号，API 兼容已查）。在 3090 smoke 通过前仍 **hold**，不作为 3090 备用首选；算法分数仍记录为 86.77/69.09。详见 `HIPAD_FA232_FALLBACK.md`。

---

## 3. CPU-only 校验

```text
OK: HiP-AD flash-attn hard dependency (CPU only).
  attention.py imports flash_attn at module top (both branches)
  sparse_onedecoder.py imports from .attention -> import-time dependency
  config uses 6x MultiheadFlashAttention; no MultiheadAttention fallback
  requirements pin flash-attn==2.7.0.post2
  + no torch1.13 FA2.7 wheel => source build or code patch required
```

测试：`experiments/ad_models/test_hipad_flash_dependency.py`。

---

## 4. 证明了什么 / 没证明什么

### 证明

- HiP-AD 的 flash-attn 是 import-time 硬依赖；
- 配置有 6 个 `MultiheadFlashAttention`，无 `MultiheadAttention` fallback；
- requirements 明确 pin FA2.7.0.post2；
- 与第 124 轮结合，标准 torch1.13 栈无法直接装 wheel。

### 没证明

- 源码编译 FA2.7 + torch1.13 是否可行；
- 纯 PyTorch fallback 的精度/延迟/显存；
- 升级 torch2.1 后模型是否兼容；
- 实际 import/GPU/CARLA。

---

## 5. 参考

- `repos/ad_models/hipad/attention.py`
- `repos/ad_models/hipad/sparse_onedecoder.py`
- `repos/ad_models/hipad/stage2_config.py`
- `repos/ad_models/hipad/requirements.txt`
- `experiments/ad_models/test_hipad_flash_dependency.py`
- `HIPAD_NOTE.md`、`S7_6V_WHEEL_AVAILABILITY.md`、`S7_6V_ENV_MATRIX.md`
