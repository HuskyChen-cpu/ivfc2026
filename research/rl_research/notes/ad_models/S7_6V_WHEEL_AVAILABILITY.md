# S7 6V wheel availability：AlignDrive/SparseDriveV2 有轮子，HiP-AD 的 FA2.7 没有 torch1.13 轮子

更新：2026-12-14  
来源：download.pytorch.org、download.openmmlab.com、GitHub `Dao-AILab/flash-attention` releases API、三个 repo 的 requirements/ENV note。只做 HTTP 元数据/HEAD；**未下载、未安装、未跑 GPU/CARLA**。  
结论先行：AlignDrive 的 **torch1.13+cu116 / torchvision0.14 / mmcv1.7.1 / flash-attn2.3.2** 全部有 cp38 预编译 wheel；SparseDriveV2 的 **torch2.0.1+cu118 / torchvision0.15.2 / mmcv1.7.1** 也有，且不需要 flash-attn。**HiP-AD 的 flash-attn 2.7.0.post2 没有 torch1.13 的预编译 wheel**（release 从 torch2.1 起），所以它声称的 `torch1.13+cu117 + FA2.7` 组合要么源码编译（未验证/高风险），要么升级 torch（会牵动整个栈）。这降低了 HiP-AD 作为“备用候选”的环境可行性。

---

## 1. 可用 wheel（cp38 / Linux x86_64）

| 组件 | 版本/标签 | 大小 | 状态 |
|---|---|---:|---|
| torch | 1.13.0+cu116 | 1,983,011,483 B | HTTP 200 |
| torch | 1.13.0+cu117 | 1,806,829,842 B | HTTP 200 |
| torch | 2.0.1+cu118 | 2,267,307,488 B | HTTP 200 |
| torchvision | 0.14.0+cu116 | 24,249,189 B | HTTP 200 |
| torchvision | 0.14.0+cu117 | 24,259,305 B | HTTP 200 |
| torchvision | 0.15.2+cu118 | 33,857,478 B | HTTP 200 |
| mmcv-full | 1.7.1 cu116/torch1.13 cp38 | 46,052,919 B | HTTP 200 |
| mmcv-full | 1.7.1 cu117/torch1.13 cp38 | 46,073,834 B | HTTP 200 |
| flash-attn | 2.3.2 cu116/torch1.13/abiFALSE cp38 | 30,617,190 B | asset 存在 |
| flash-attn | 2.7.0.post2 | 182–189 MB | 仅 torch2.1–2.5；**无 torch1.13** |

URL 记录在 `experiments/ad_models/s7_6v_wheel_metadata.json`。

---

## 2. 三个栈

| 栈 | torch | torchvision | mmcv | flash-attn | 预编译可行性 |
|---|---|---|---|---|---|
| SparseDriveV2 | 2.0.1+cu118 | 0.15.2+cu118 | 1.7.1 | 不需要 | **全有** |
| AlignDrive | 1.13.0+cu116 | 0.14.0+cu116 | 1.7.1 | **2.3.2** | **全有** |
| HiP-AD | 1.13.0+cu117 | 0.14.0+cu117 | 1.7.1 | **2.7.0.post2** | **FA 无 torch1.13 轮子** |

HiP-AD `requirements.txt` 明确 `flash-attn==2.7.0.post2`；FA release 的 cp38 资产从 `torch2.1` 开始，没有 `torch1.13`。

---

## 3. 影响

- **AlignDrive**：环境最可复现，wheel 链条完整；MIT；仍是 6V 首选之一。
- **SparseDriveV2**：不需要 FA，torch2.0.1+cu118 wheel 完整；license 权重条款仍待确认。
- **HiP-AD**：
  - 选项 A：源码编译 FA2.7 + torch1.13/cu117 —— 未验证，可能不兼容/耗时长；
  - 选项 B：装 **FA2.3.2 cu117/torch1.13/cp38 wheel**（30,408,788 B）—— API 级兼容已查（4 个符号/签名），但运行/数值/性能未验证；requirements 仍 pin 2.7；
  - 选项 C：升级到 torch2.1+ —— 需要重装 mmcv/mmdet/CUDA ops，并重新验证模型；
  - 选项 D：不作为备用候选，等官方提供 torch1.13 wheel 或环境说明。
- 这不影响 HiP-AD 的算法分数（86.77/69.09），但影响“能不能在 3090 上快速复现”。

---

## 4. CPU-only 校验

```text
OK: S7 6V wheel availability (CPU only).
  stack          torch              mmcv 1.7.1  flash-attn
  sparsedrivev2  2.0.1+cu118        yes         not required
  aligndrive     1.13.0+cu116       yes         2.3.2 cp38 wheel
  hipad          1.13.0+cu117       yes         2.7.0.post2: NO torch1.13 wheel
  => HiP-AD stack needs source build or torch>=2.1; AlignDrive/SparseDriveV2 have wheels
```

测试：`experiments/ad_models/test_s7_6v_wheels.py`。  
元数据：`experiments/ad_models/s7_6v_wheel_metadata.json`。

---

## 5. 证明了什么 / 没证明什么

### 证明

- torch/torchvision/mmcv 的具体 cp38 wheel 存在，URL 200，大小已知；
- AlignDrive 的 FA2.3.2 cu116/torch1.13 cp38 wheel 存在；
- FA2.7.0.post2 release 没有 torch1.13 资产；
- HiP-AD 的 `flash-attn==2.7.0.post2` 与 torch1.13 组合缺预编译 wheel。

### 没证明

- 源码编译 FA2.7 + torch1.13 是否可行；
- 升级 torch2.1 后 HiP-AD 是否仍能加载/运行；
- 实际安装/import/GPU 运行；
- 3090 上的显存/延迟；
- CARLA 闭环。

---

## 6. 参考

- `experiments/ad_models/s7_6v_wheel_metadata.json`
- `experiments/ad_models/test_s7_6v_wheels.py`
- <https://download.pytorch.org/whl/cu116/>
- <https://download.openmmlab.com/mmcv/dist/cu116/torch1.13.0/>
- <https://github.com/Dao-AILab/flash-attention/releases/tag/v2.3.2>
- <https://github.com/Dao-AILab/flash-attention/releases/tag/v2.7.0.post2>
- `S7_6V_ENV_MATRIX.md`、`ALIGNDRIVE_ENV.md`、`HIPAD_NOTE.md`
