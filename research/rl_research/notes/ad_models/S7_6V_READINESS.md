# S7 6V readiness scorecard：AlignDrive 先做，SparseDriveV2 等权重 license，HiP-AD 暂缓

更新：2026-12-14  
来源：第 111–125 轮的预处理/输出/checkpoint/license/wheel 结果汇总。只读/CPU 决策表；未跑 CARLA/GPU、未下载权重。  
结论先行：如果 3090/CARLA 窗口现在可用，**先做 AlignDrive**（MIT、wheel 链完整、SR 更高）；**SparseDriveV2 条件性第二**（DS 略高、代码 MIT，但 HF 权重 license 未声明）；**HiP-AD 暂缓**（FA2.7 无 torch1.13 wheel，且 FA 是 import-time 硬依赖）。

---

## 1. 决策表

| 模型 | 代码/权重 | License | 环境 | 输入预处理 | 输出/控制 | 主要 blocker | Tier |
|---|---|---|---|---|---|---|---|
| **AlignDrive** | 代码 MIT；Google Drive 权重（size/哈希未取到） | **MIT** | torch1.13+cu116 / torchvision0.14 / mmcv1.7.1 / **FA2.3.2 wheel 有** | 0.4 → 640×352；全 6 路 x 轴已验 | adapter + controller 已验 | checkpoint size/VRAM、真实图像 smoke、CARLA | **primary** |
| **SparseDriveV2** | 代码 B2D MIT（=upstream）；stage2 846 MiB | B2D 代码 MIT；**权重 license 未声明** | torch2.0.1+cu118 / torchvision0.15.2 / mmcv1.7.1；无 FA | 0.44 → 704×384；全 6 路 x 轴已验 | adapter + controller 已验 | **权重 license**、真实图像 smoke、CARLA | **conditional** |
| **HiP-AD** | 代码 Apache-2.0；1119 MiB | Apache-2.0 | torch1.13+cu117 / mmcv1.7.1；**FA2.7 无 torch1.13 wheel + import-time 硬依赖**；FA2.3.2 cu117/torch1.13 wheel 是候选 fallback（API 已查，运行未测） | 0.4 → 640×352；全 6 路 x 轴已验 | adapter + controller 已验 | **FA2.3.2 fallback smoke**、真实图像 smoke、CARLA | **hold** |

---

## 2. 为什么这样排序

### AlignDrive first

- **MIT**，license 链最干净；
- **SR 73.18**，高于 SparseDriveV2 的 70.00（DS 89.07 vs 89.15，差距很小）；
- 环境 wheel 全有：torch1.13+cu116、torchvision0.14、mmcv1.7.1、FA2.3.2；
- 6V 预处理、全 6 路 x 轴、输出 adapter、官方 controller 都已 CPU 校验；
- 唯一未知是 **Google Drive checkpoint 大小/内容** 和 3090 VRAM/延迟；
- 对提交镜像的 license 风险最低。

### SparseDriveV2 conditional

- DS 89.15，略高于 AlignDrive；ResNet-50 轻量；
- B2D 代码 MIT 与 upstream SparseDrive MIT 一致；
- 但 **HF 权重没有 license 元数据**；代码 MIT 不自动覆盖权重；
- 若拿到作者书面确认，可与 AlignDrive 并列；否则只做本地研究/对照。

### HiP-AD hold

- Apache-2.0、1119 MiB 权重；
- 预处理/输出都通，但 **FA2.7.0.post2 没有 torch1.13 wheel**；
- `attention.py` 顶层 import flash_attn，`sparse_onedecoder.py` 又从 attention import；没有 FA 连 import 都过不了；
- 需源码编译、升级 torch 或改代码 fallback；在环境解决前不做 3090 smoke。

---

## 3. 3090/CARLA 窗口的执行顺序

1. **AlignDrive**：建 wheel-only env → 下载/校验 checkpoint → 单帧 6V smoke（记录 FOV/VRAM/延迟）→ 输出→CARLA。
2. **SparseDriveV2**：等权重 license；若确认，再建 torch2.0.1+cu118 env → 6V smoke。
3. **HiP-AD**：FA2.7/torch1.13 仍无 wheel；先试 **FA2.3.2 cu117/torch1.13 fallback wheel** 的单帧 smoke（API 已查兼容，运行/数值未测）；不通过则继续 hold。

单前视备用仍是 **SafeDriveVLA**（Apache-2.0，单前视 110°；输出需重采样）；它不依赖 6V 接口，但 FOV 64.56 vs 110 是硬风险。

---

## 4. CPU-only 校验

```text
OK: S7 6V readiness scorecard (CPU only).
  tier          model            blockers
  primary      aligndrive      checkpoint size/VRAM, real-image sign smoke, CARLA
  conditional  sparsedrivev2   weight license confirmation, real-image sign smoke, CARLA
  hold         hipad           FA2.7/torch1.13 environment, real-image sign smoke, CARLA
  => AlignDrive primary; SparseDriveV2 conditional on weight license; HiP-AD hold
```

事实文件：`experiments/ad_models/s7_6v_readiness.json`。  
测试：`experiments/ad_models/test_s7_6v_readiness.py`。

---

## 5. 证明了什么 / 没证明什么

### 证明

- 三个 6V 候选的代码/权重/license/env/输入/输出状态可以放在同一张决策表；
- AlignDrive 的 wheel/license 组合最稳；
- SparseDriveV2 的剩余风险是权重 license，不是代码/预处理；
- HiP-AD 的剩余风险是 FA 环境，不是算法/预处理；FA2.3.2 cu117/torch1.13 wheel 是 API 级 fallback，但运行/数值未验证。

### 没证明

- AlignDrive checkpoint 的真实大小/内容；
- 三个模型在 3090 上的 VRAM/延迟；
- 真实图像/CARLA 闭环；
- 权重 license 的最终法律结论。

---

## 6. 参考

- `experiments/ad_models/s7_6v_readiness.json`
- `experiments/ad_models/test_s7_6v_readiness.py`
- `S7_CAMERA_MODEL_INPUT_WRAPPER.md`、`S7_6V_MODEL_PREPROCESS_DISPATCH.md`、`S7_6V_CONTROL_INTEGRATION.md`
- `S7_6V_CHECKPOINT_INVENTORY.md`、`S7_6V_WHEEL_AVAILABILITY.md`、`SPARSEDRIVEV2_LICENSE_AUDIT.md`、`HIPAD_FLASH_DEPENDENCY.md`
- `ALIGNDRIVE_NOTE.md`、`SPARSEDRIVEV2_NOTE.md`、`HIPAD_NOTE.md`
