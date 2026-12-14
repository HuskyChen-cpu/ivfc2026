# S7 6V 环境矩阵：SparseDriveV2 / AlignDrive / HiP-AD 需要三套 conda env

更新：2026-12-13  
来源：`repos/ad_models/{sparsedrivev2,aligndrive,hipad}` 的 quick_start / reference-environment / INSTALL / requirements。只读/CPU 扫描；未安装、未跑 CARLA/GPU。  
结论先行：三个 6V 模型共享 **Python3.8 + CARLA0.9.15 + mmcv-full1.7.1 + mmdet2.28.2 + numpy1.23.5**，但 **torch/CUDA/FlashAttention 三套都不同**，不能共用一个 conda env。部署时必须一模型一环境，或至少一 torch 主版本一环境。  
> **第 124 轮补充**：wheel 可用性已核——AlignDrive 的 FA2.3.2 有 cu116/torch1.13 cp38 wheel；HiP-AD 的 FA2.7.0.post2 **没有 torch1.13 wheel**（release 从 torch2.1 起），需源码编译或升级 torch。见 `S7_6V_WHEEL_AVAILABILITY.md`。  
> **第 125 轮补充**：HiP-AD 的 FA 是 import-time 硬依赖（attention.py 顶层 import + decoder import attention + 6× MultiheadFlashAttention）；没有 FA 不能 import。见 `HIPAD_FLASH_DEPENDENCY.md`。

---

## 1. 矩阵

| 组件 | SparseDriveV2 | AlignDrive | HiP-AD |
|---|---|---|---|
| Python | 3.8 | 3.8 | 3.8 |
| CARLA | 0.9.15 | 0.9.15 | 0.9.15 |
| PyTorch | **2.0.1+cu118** | **1.13.0+cu116** | **1.13.0+cu117** |
| TorchVision | **0.15.2+cu118** | **0.14.0+cu116** | **0.14.0+cu117** |
| MMCV-Full | 1.7.1 | 1.7.1 | 1.7.1 |
| MMDet | 2.28.2 | 2.28.2 | 2.28.2 |
| NumPy | 1.23.5 | 1.23.5 | 1.23.5 |
| FlashAttention | **不需要**（deformable_aggregation CUDA op） | **2.3.2**（cu116/torch1.13/abiFALSE） | **2.7.0.post2** |
| CUDA | 11.8 | 11.6 | 11.7 |

---

## 2. 为什么不能共用

- torch 2.0.1 vs 1.13.0：ABI/API 不同；mmcv-full 1.7.1 的 CUDA 扩展需要按 torch 版本编译；
- FlashAttention wheel 绑定 **torch1.13/cu116** 或 **torch1.13/cu117**；混装会 import 失败或静默崩溃；
- SparseDriveV2 的 `deformable_aggregation` 也要按 torch/CUDA 重新编译；
- 不建议在一个 env 里 `pip install` 降级/升级 torch；会破坏已有 CUDA op。

---

## 3. 部署建议

1. **SparseDriveV2 env**（`sparsedrive`）：torch2.0.1+cu118；主 6V 候选；
2. **AlignDrive env**（`aligndrive`）：torch1.13+cu116 + flash-attn2.3.2；MIT，3s 输出；
3. **HiP-AD env**（`hipad`）：torch1.13+cu117 + flash-attn2.7；备用，1.2s 输出；
4. CARLA 0.9.15 可共享安装目录；主环境 0.9.16 需隔离容器/栈；
5. 每个 env 都要编译各自的 CUDA ops；镜像体积/构建时间会明显增加；
6. 如果只做一个 smoke，优先 SparseDriveV2（主候选）或 AlignDrive（MIT/3s）；HiP-AD 只在两者受阻时启用。

---

## 4. CPU-only 校验

```text
OK: S7 6V environment matrix (CPU only).
  common: Python3.8 + CARLA0.9.15 + mmcv1.7.1 + mmdet2.28.2 + numpy1.23.5
  SparseDriveV2: torch2.0.1+cu118 / torchvision0.15.2 / no flash-attn
  AlignDrive:    torch1.13.0+cu116 / torchvision0.14.0 / flash-attn2.3.2
  HiP-AD:        torch1.13.0+cu117 / torchvision0.14.0 / flash-attn2.7.0.post2
  => three separate conda envs; do not co-install or downgrade torch
  checkpoint/VRAM/latency still unmeasured
```

测试：`experiments/ad_models/test_s7_6v_env_matrix.py`。

---

## 5. 限制

- 只读文档/版本，不保证实际 wheel 可下载；
- 3090 驱动/CUDA 版本未核实；cu116/cu117/cu118 需要驱动向后兼容；
- 未实测显存/延迟/吞吐；
- 未下载 checkpoint；
- 未跑 CARLA。

---

## 6. 参考

- `repos/ad_models/sparsedrivev2/docs/quick_start.md`
- `repos/ad_models/aligndrive/reference-environment.json`、`docs/INSTALL.md`
- `repos/ad_models/hipad/README.md`、`requirements.txt`
- `ALIGNDRIVE_ENV.md`、`HIPAD_NOTE.md`
