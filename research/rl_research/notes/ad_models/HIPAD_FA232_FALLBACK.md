# HiP-AD × flash-attn 2.3.2：没有 FA2.7 torch1.13 wheel，但有 FA2.3.2 cu117/torch1.13 候选

更新：2026-12-14  
来源：`repos/ad_models/hipad/attention.py`、HiP-AD `requirements.txt`、FA2.3.2 release 资产元数据、FA2.3.2 tag 源码（`flash_attn_interface.py`、`bert_padding.py`）。只读/CPU；未安装 wheel、未 import torch、未跑 CARLA/GPU。  
结论先行：HiP-AD 仍 pin **flash-attn 2.7.0.post2**，而 FA2.7 **没有 torch1.13 wheel**；但 FA2.3.2 有 **cu117/torch1.13/cp38/abiFALSE** 预编译 wheel（30,408,788 B），且 HiP-AD 只用到 4 个 FA 符号，这 4 个在 FA2.3.2 中都存在、`flash_attn_varlen_kvpacked_func` 签名也匹配。因此 **FA2.3.2 是一个可行的 API 级 fallback**，把“无 wheel”变成“有候选 wheel，需 3090 smoke”。但 requirements 仍 pin 2.7，FA2.3.2 更旧、缺少 bugfix，数值/性能未验证；**在 smoke 通过前不要解除 HiP-AD hold**。

---

## 1. 原 blocker

| 项 | 事实 |
|---|---|
| HiP-AD requirements | `flash-attn==2.7.0.post2` |
| FA2.7 torch1.13 wheel | **没有**（release 从 torch2.1 起） |
| HiP-AD import | `attention.py` 顶层 import FA；`sparse_onedecoder.py` 从 attention import，import 模型就会拉 FA |
| 结论 | 标准 wheel 栈不能直接跑；需源码编译/升级 torch/改代码 |

---

## 2. HiP-AD 实际用到的 FA 符号

`repos/ad_models/hipad/attention.py`：

```python
try:
    from flash_attn.flash_attn_interface import flash_attn_unpadded_kvpacked_func
except:
    from flash_attn.flash_attn_interface import flash_attn_varlen_kvpacked_func as flash_attn_unpadded_kvpacked_func

from flash_attn.bert_padding import unpad_input, pad_input, index_first_axis
```

调用：

```python
output = flash_attn_unpadded_kvpacked_func(
    q, kv, cu_seqlens_q, cu_seqlens_k, max_sq, max_sk,
    self.dropout_p if self.training else 0.0,
    softmax_scale=self.softmax_scale, causal=causal
)
```

只有这一个文件使用 FA；没有其他 `flash_attn_*` 调用。

---

## 3. FA2.3.2 的 wheel 与 API

**wheel**（release v2.3.2）：

```text
flash_attn-2.3.2+cu117torch1.13cxx11abiFALSE-cp38-cp38-linux_x86_64.whl
30,408,788 B
https://github.com/Dao-AILab/flash-attention/releases/download/v2.3.2/flash_attn-2.3.2%2Bcu117torch1.13cxx11abiFALSE-cp38-cp38-linux_x86_64.whl
```

**源码**（tag v2.3.2）：

- `flash_attn/flash_attn_interface.py`：`def flash_attn_varlen_kvpacked_func(q, kv, cu_seqlens_q, cu_seqlens_k, max_seqlen_q, max_seqlen_k, dropout_p=0.0, softmax_scale=None, causal=False, window_size=(-1,-1), return_attn_probs=False)`；
- `flash_attn/bert_padding.py`：`unpad_input`、`pad_input`、`index_first_axis`；
- 旧名 `flash_attn_unpadded_kvpacked_func` 在 FA2.3.2 中不存在，但 HiP-AD 的 `try/except` 会回退到 `flash_attn_varlen_kvpacked_func`。

本地快照：`repos/ad_models/hipad/fa232/`。

---

## 4. 候选验证流程（未执行）

如果 3090 空闲，按以下顺序做：

1. 建 HiP-AD 的 **Python 3.8 + torch1.13.0+cu117 + mmcv1.7.1** 环境；
2. 安装 **FA2.3.2 cu117/torch1.13/cp38/abiFALSE** wheel（不要装 FA2.7）；
3. `python -c "import flash_attn; from flash_attn.flash_attn_interface import flash_attn_varlen_kvpacked_func; print(flash_attn.__version__)"`；
4. import HiP-AD 模型，`load_checkpoint`（非 strict 或按原配置），跑单帧 6V forward；
5. 记录显存/延迟/输出 shape；若通过，再考虑单 route CARLA smoke；
6. 与 FA2.7 参考输出的数值差异未知；没有 FA2.7 可对比时，至少确认不 NaN/不崩、轨迹合理。

**未执行**：以上全部是计划，不是结果。

---

## 5. 风险/边界

- requirements pin **2.7.0.post2**；FA2.3.2 是降级，不是官方支持组合；
- FA2.3.2 缺少 2.4–2.7 的 bugfix/特性；attention 数值可能不同；
- HiP-AD 可能在别处隐式依赖 FA2.7 行为（本检查只覆盖 import/调用签名）；
- wheel 是 cu117/torch1.13/cp38/abiFALSE，与 HiP-AD 声称栈一致；ABI/cxx11 仍需按实际 torch 确认；
- 未安装、未 import torch/FA、未跑 GPU/CARLA；
- 在 smoke 通过前，HiP-AD 仍是 **hold**，AlignDrive 仍是 primary。

---

## 6. CPU-only 校验

```text
OK: HiP-AD x FA2.3.2 API compatibility (CPU only).
  HiP-AD pins FA2.7.0.post2 (no torch1.13 wheel)
  FA2.3.2 cu117/torch1.13/cp38 wheel: 30,408,788 B
  varlen_kvpacked + unpad_input/pad_input/index_first_axis all present
  signature matches HiP-AD call style
  candidate only: no install/GPU/numerical validation
```

事实文件：`experiments/ad_models/hipad_fa232_fallback.json`。  
测试：`experiments/ad_models/test_hipad_fa232_fallback.py`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- FA2.7 仍无 torch1.13 wheel；
- FA2.3.2 有 cu117/torch1.13/cp38/abiFALSE wheel（30.4 MB）；
- HiP-AD 只用 4 个 FA 符号，FA2.3.2 全部提供；
- `flash_attn_varlen_kvpacked_func` 签名与 HiP-AD 调用匹配；
- 旧名 import 会走 try/except fallback。

### 没证明

- wheel 能在 HiP-AD 环境安装/import；
- 单帧 forward 能跑、不 NaN；
- 数值/性能与 FA2.7 一致；
- CARLA 闭环可跑；
- 3090 显存/延迟；
- HiP-AD 可解除 hold。

---

## 8. 参考

- <https://github.com/nullmax-vision/HiP-AD>
- <https://github.com/Dao-AILab/flash-attention/releases/tag/v2.3.2>
- `repos/ad_models/hipad/attention.py`
- `repos/ad_models/hipad/fa232/{flash_attn_interface.py,bert_padding.py}`
- `experiments/ad_models/hipad_fa232_fallback.json`
- `experiments/ad_models/test_hipad_fa232_fallback.py`
- `HIPAD_FLASH_DEPENDENCY.md`、`S7_6V_WHEEL_AVAILABILITY.md`、`S7_6V_READINESS.md`
