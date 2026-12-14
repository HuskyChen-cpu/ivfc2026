# AutoMoT：ICML 2026，code+13.44GB 权重已发布，但 1V FOV110 + LiDAR

更新：2026-12-14  
来源：`OscarHuangWind/AutoMoT` release branch、HF `Oscar-Huang/AutoMoT`、`Oscar-Huang/NuSync`、arXiv **2603.14851**。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：AutoMoT 是 ICML 2026 的异步 Mixture-of-Transformers VLA（4B understanding + 1.6B action），**code、13.44 GB checkpoint、PDM-Lite 训练代码和 NuSync 数据集都已发布**，B2D official **DS 87.34 / SR 70.00**。但它输入是 **1× front RGB 1024×512 FOV110 + LiDAR**，不是 fixed-rig 6V；FOV 110 vs 64.56、1V vs 6V 是硬适配缺口。它是目前最“可落地”的 1V+LiDAR 参考之一，但不是 S7 drop-in。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 模型 | **AutoMoT** |
| 会议 | **ICML 2026** |
| arXiv | **2603.14851** |
| 代码 | `OscarHuangWind/AutoMoT`（release） |
| 权重 | HF `Oscar-Huang/AutoMoT`（**Apache-2.0**，not gated） |
| 数据集 | HF `Oscar-Huang/NuSync`（license **未声明**） |
| GitHub root LICENSE | **缺失/null** |
| 代码状态 | B2D 闭环推理、PDM-Lite 训练、checkpoint、NuSync 已发布；Action Refiner 未发布 |

---

## 2. 架构/输入/输出

- **Asynchronous Mixture-of-Transformers**：慢 4B understanding expert + 快 1.6B action expert，KV-cache bridging；
- 输入：
  - **1× front RGB 1024×512 FOV110**，x=-1.5,y=0,z=2.0，4 帧历史；
  - **LiDAR ray_cast**，x=0,y=0,z=2.5，供 BEV encoder；
  - IMU/GPS/SPEED；
  - 512×512 BEV 相机是 debug/可选，不是模型必需；
- 输出：3 秒 spatial-temporal waypoints（B2D agent 转控制）。

**不是 fixed-rig 6V**：fixed-rig 是 6 相机 1600×900 FOV64.5；AutoMoT 是 1V 1024×512 FOV110 + LiDAR。FOV 差异会导致 front 视野覆盖不同，不能只换标定。

---

## 3. Checkpoint/资产

| 文件 | 大小 |
|---|---:|
| `model.safetensors` | **13,441,415,278 B / 12.52 GiB** |
| HF repo total | **13,453,009,155 B / 12.53 GiB** |
| NuSync dataset | 156,840,967 B / 0.146 GiB（4 files） |

- HF repo 包含 `config.json`、`preprocessor_config.json`、`bev_config.json`、tokenizer、model index；
- 单文件 13.44 GB，无分片；
- 3090 24GB 的 FP16 权重约 12.5 GiB，理论上可放，但激活/KV/视觉 token/FlashAttention workspace 未计；**未实测**；
- 训练 README 目标单 **80GB** GPU；3090 只可能推理/小规模适配。

---

## 4. B2D 结果

| 来源 | 变体 | DS | SR (%) |
|---|---|---:|---:|
| AutoMoT README | **AutoMoT official** | **87.34** | **70.00** |
| AgentMoT 表 | AutoMoT+ | 89.42 | 74.09 |

注意：

- **官方 AutoMoT 是 87.34/70.00**；AgentMoT 表里的 89.42/74.09 是 **AutoMoT+**，不是同一个 checkpoint/变体；
- README 只写 220 routes + CARLA 0.9.15，**未 pin** old 220 vs 0.0.4 val；
- 不能把 AutoMoT+ 的 89.42 直接当 AutoMoT 结果。

---

## 5. 环境

README：

- Python **3.10**；
- torch **2.7.1+cu128**、torchvision 0.22.1；
- flash-attn **2.8.3**；
- CARLA **0.9.15** + `carla==0.9.15` Python client；
- 训练目标单 80GB GPU；40GB 用 2+ 卡 FSDP。

3090 是 sm86 + 24GB；torch cu128/FA2.8.3 是否能在 3090 上稳定跑**未验证**；推理显存/延迟**未实测**。

---

## 6. License 边界

- GitHub release 分支**没有 root LICENSE**（API license null）；
- HF 权重卡是 **Apache-2.0**；
- NuSync 数据集卡**没有 license**（只有 task_categories）；
- 第三方代码（CARLA Garage/TransFuser++、SimLingo、BAGEL）各有 license；
- 结论：代码/权重/数据的授权面不一致，不能整体当 Apache-2.0；提交镜像前必须逐项确认。

---

## 7. 对 S7/S5 的判断

- **不是 S7 drop-in**：1V FOV110 + LiDAR，fixed-rig 是 6V FOV64.5；需要重训/大改输入；
- **不是 S5 教师**：没有施工场景语义/特权接口；
- **可作为 1V+LiDAR 强参考**：有 code/weights、B2D agent、训练代码；比纯 paper-only 模型更可复现；
- 若未来做 1V 前视 fallback 或 LiDAR+前视基线，AutoMoT 值得优先评估；
- 但 13.44 GB 权重 + torch2.7/FA2.8.3 + 80GB 训练目标，3090 只适合推理 smoke，不适合全量训练。

---

## 8. CPU-only 校验

```text
OK: AutoMoT code/weight contract (CPU only).
  ICML 2026; B2D agent + 13.44 GB checkpoint + training code
  official B2D 87.34/70.00; AutoMoT+ 89.42/74.09 is a different row
  1x front RGB 1024x512 FOV110 + LiDAR; not fixed-rig 6V
  HF weights Apache-2.0; GitHub root LICENSE missing; NuSync license undeclared
  3090 VRAM/activation untested; no weights/CARLA/GPU
```

事实文件：`repos/ad_models/automot/FACTS.json`。  
测试：`experiments/ad_models/test_automot_contract.py`。

---

## 9. 证明了什么 / 没证明什么

### 证明

- ICML 2026、arXiv 2603.14851、code/weights/NuSync 已发布；
- checkpoint 13.44 GB、HF Apache-2.0、GitHub root LICENSE 缺失；
- 1V 1024×512 FOV110 + LiDAR + IMU/GPS/SPEED；
- official B2D 87.34/70.00；AutoMoT+ 89.42/74.09 是不同变体；
- 环境 torch2.7.1+cu128/FA2.8.3/Python3.10/CARLA0.9.15。

### 没证明

- 3090 推理可行/显存/延迟；
- fixed-rig 6V 适配成本；
- 0.0.4 val 表现；
- 训练成本/复现；
- code/weight/dataset license 的统一性。

---

## 10. 参考

- <https://github.com/OscarHuangWind/AutoMoT>
- <https://huggingface.co/Oscar-Huang/AutoMoT>
- <https://huggingface.co/datasets/Oscar-Huang/NuSync>
- <https://arxiv.org/abs/2603.14851>
- `repos/ad_models/automot/{README.md,mot_b2d_agent.py,hf_model_metadata.json,FACTS.json}`
- `experiments/ad_models/test_automot_contract.py`
