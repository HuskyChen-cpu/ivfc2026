# AlignDrive 环境：torch 1.13+cu116 + flash-attn 2.3.2，必须独立 conda env

更新：2026-12-13  
来源：`repos/ad_models/aligndrive/{reference-environment.json,requirement.txt,docs/INSTALL.md}`、`repos/ad_models/sparsedrivev2/{requirement.txt,docs/quick_start.md}`。只读/CPU 扫描；未安装、未跑 CARLA/GPU。  
结论先行：AlignDrive 需要 **Python 3.8 + torch 1.13.0+cu116 + torchvision 0.14.0+cu116 + mmcv-full 1.7.1 + flash-attn 2.3.2（cu116/torch1.13/abiFALSE wheel）+ CUDA 11.6 + CARLA 0.9.15**。SparseDriveV2 是 **torch 2.0.1+cu118 + torchvision 0.15.2**；两者虽然都是 Python3.8/mmcv1.7.1，但 **不能共用同一个 env**，必须独立环境并重新编译 CUDA ops/FlashAttention。

---

## 1. 版本表

| 组件 | AlignDrive | SparseDriveV2 |
|---|---|---|
| Python | **3.8.0** | 3.8 |
| PyTorch | **1.13.0+cu116** | **2.0.1+cu118** |
| TorchVision | **0.14.0+cu116** | **0.15.2+cu118** |
| MMCV-Full | 1.7.1 | 1.7.1 |
| MMDet | 2.28.2 | 2.28.2 |
| FlashAttention | **2.3.2**（cu116/torch1.13/abiFALSE） | 不使用/另装 |
| CUDA | **11.6** | **11.8** |
| CARLA | **0.9.15**（cp38 wheel） | 0.9.15 |
| NumPy | 1.23.5 | 1.23.5 |

---

## 2. 安装要点

`doc/INSTALL.md`：

```bash
conda create -n aligndrive python=3.8 -y
pip install torch==1.13.0+cu116 torchvision==0.14.0+cu116 \
  --extra-index-url https://download.pytorch.org/whl/cu116
pip install -r requirement.txt
pip install mmcv-full==1.7.1 --only-binary=mmcv-full \
  -f https://download.openmmlab.com/mmcv/dist/cu116/torch1.13.0/index.html
pip install --no-deps flash_attn-2.3.2+cu116torch1.13cxx11abiFALSE-cp38-cp38-linux_x86_64.whl
export CUDA_HOME=/path/to/cuda-11.6
(cd projects_sp/mmdet3d_plugin/ops && python3 setup.py build_ext --inplace)
```

- FlashAttention 必须匹配 **torch1.13/cu116/abiFALSE**；版本/ABI 不匹配会 import 失败或静默崩溃；
- `projects_sp/mmdet3d_plugin/ops` 需要用 CUDA 11.6 编译；
- CARLA 0.9.15 Python 3.8 wheel；`carla.pth` 指向 `.egg`；
- 不要用 MMCV 2.x 或 `mmcv-lite`。

---

## 3. 与 SparseDriveV2 / S7 栈的冲突

- SparseDriveV2 的 `quick_start.md` 明确 `torch==2.0.1+cu118` / `torchvision==0.15.2+cu118`；
- AlignDrive 是 `torch==1.13.0+cu116` / `torchvision==0.14.0+cu116`；
- 两者不能在同一 env 共存；`flash-attn` wheel 也绑定 torch1.13/cu116；
- 如果 3090 工作站已有 SparseDriveV2/SafeDriveVLA 的 torch2.x 环境，**不要 pip 降级**；新建 `aligndrive` conda env；
- 如果必须共用 CUDA 12.x 驱动，torch1.13+cu116 仍可跑（驱动向后兼容），但 FlashAttention wheel 必须匹配 torch1.13/cu116；否则要从源码编译，成本高。

---

## 4. 3090 可行性（未实测）

- 3090 24GB 对 6V 1600×900 + ResNet-50 级模型理论足够；AlignDrive 官方只在 RTX4090/L20 测试；
- checkpoint 是 Google Drive 链接，大小未核实；
- 显存/延迟/吞吐**未实测**；
- 训练 3 stage（perception/spatial/lon），batch 8/12 epochs；3090 只适合推理/小规模微调，不适合全量训练；
- CARLA 0.9.15 与主环境 0.9.16 不同；需要隔离 CARLA 栈或单独容器。

---

## 5. Benchmark 口径

- AlignDrive README 的 89.07/73.18 是 **Bench2Drive 旧 220**（与 SparseDriveV2 89.15/70.00 同表）；
- 没有 0.0.4 220 结果；
- S7 最终排序必须在同一 0.0.4 220 上重跑，不能直接横比。

---

## 6. CPU-only 校验

```text
OK: AlignDrive environment contract (CPU only).
  Python 3.8 + torch 1.13.0+cu116 + torchvision 0.14.0+cu116
  mmcv-full 1.7.1 + mmdet 2.28.2 + flash-attn 2.3.2 (cu116/torch1.13)
  CUDA 11.6 + CARLA 0.9.15 + cp38 wheel
  SparseDriveV2: torch 2.0.1+cu118 / torchvision 0.15.2 -> separate env
  => do not co-install; rebuild ops + FlashAttention for the chosen torch
  checkpoint Google Drive size/VRAM/latency still unmeasured
```

测试：`experiments/ad_models/test_aligndrive_env.py`。

---

## 7. 参考

- `repos/ad_models/aligndrive/reference-environment.json`
- `repos/ad_models/aligndrive/docs/INSTALL.md`
- `repos/ad_models/sparsedrivev2/docs/quick_start.md`
- `ALIGNDRIVE_NOTE.md`、`ALIGNDRIVE_OUTPUT_ADAPTER.md`
