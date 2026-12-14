# Qwen-Drive-1.0-4B：Apache-2.0 强 VLA，但无 B2D/CARLA agent

更新：2026-12-14  
来源：`QwenLM/Qwen-Drive-1.0` README/LICENSE、HF `Qwen/Qwen-Drive-1.0-4B` 元数据、arXiv **2609.00111**。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：Qwen-Drive-1.0-4B 是 Qwen3.5-4B VLM + BEV perception head + planning expert 的 **Apache-2.0** 模型，代码/权重都公开，NAVSIM v1.1 PDMS **88.2 SFT / 90.7 RL**、Waymo RFS **7.78/7.91**。但 repo **没有 Bench2Drive/CARLA agent 或闭环路线**，只在 NAVSIM/Waymo/open-loop 上评测；因此**不是 S7 部署候选**。它是有价值的 VLA 参考/未来适配对象；全 HF repo **12.83 GiB**，单 planner + base + perception 权重约 **11.66 GB**，3090 是否够仍要看激活/精度。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 模型 | **Qwen-Drive-1.0-4B** |
| 代码 | `QwenLM/Qwen-Drive-1.0`；**Apache-2.0** |
| 权重 | HF `Qwen/Qwen-Drive-1.0-4B`；**Apache-2.0**，not gated |
| 技术报告 | arXiv **2609.00111** |
| 架构 | Qwen3.5-4B VLM + BEV perception head（3D det/occupancy/map）+ planning expert；LLM decoder 保留 |
| 训练 | staged perception/language/planning + RL |

---

## 2. 指标

| Benchmark | SFT | RL |
|---|---:|---:|
| NAVSIM v1.1 navtest PDMS | **88.2**（best-of-6 89.3） | **90.7**（best-of-6 91.4） |
| Waymo Open Dataset E2E RFS | 7.78 | 7.91 |
| NVIDIA PhysicalAI minADE 3 s | 0.34 m | 0.38 m |

注意：

- **best-of-6** 用 GT 选轨迹，不能与 first-sample 指标直接比较；
- 都是 open-loop/NAVSIM，不是 CARLA 闭环；
- 没有 B2D DS/SR。

---

## 3. 资产预算

HF repo 25 files，总计 **13,779,476,625 B / 12.83 GiB**：

| 文件 | 大小 |
|---|---:|
| `model.safetensors`（base VLM） | **9,078,630,512 B** |
| `planner-sft/model.safetensors` | 2,079,739,550 B |
| `planner-rl/model.safetensors` | 2,079,739,550 B |
| `perception/model.safetensors` | 500,368,384 B |
| tokenizer/vocab/assets | 其余 |

单次推理（选一个 planner）：

```text
base 9.08 GB + planner 2.08 GB + perception 0.50 GB ≈ 11.66 GB weights
```

- 只是权重；激活、KV cache、视觉 token、FP16/BF16 开销未计；
- 3090 24GB **可能**能跑，但未实测；
- 若要同时保留 SFT/RL 两个 planner，磁盘 13.78 GB，显存不必同时加载。

---

## 4. 为什么不是 S7 候选

- repo README 中没有 **Bench2Drive / CARLA** agent、route XML、closed-loop eval；
- 评测是 NAVSIM v1.1 + Waymo + PhysicalAI open-loop；
- 输入 demo 是 camera-ring，但**没有 B2D 6V 相机顺序/K/lidar2cam/ego/route 契约**；
- 没有 fixed-rig 适配、输出 adapter、controller；
- 因此只能作为 VLA 架构/训练参考，不能直接接 S7 `ModelInput` 或 CARLA 闭环。

---

## 5. 对 S7/S5 的判断

- **不是 S7 部署候选**：无 B2D/CARLA agent；
- **不是 S5 教师**：没有施工场景语义；
- **可借鉴**：Qwen3.5-4B + perception head + planner 的统一 VLA 结构；Apache-2.0 对研究友好；
- 如果未来要适配 B2D，需要：6V 相机契约、ego/route、CARLA agent、输出 adapter、闭环 controller，以及 3090 显存/延迟 smoke；
- 当前优先级低于 AlignDrive/SparseDriveV2/HiP-AD；只进 watchlist。

---

## 6. CPU-only 校验

```text
OK: Qwen-Drive-1.0 model/asset contract (CPU only).
  Apache-2.0 code+weights; 13.78 GB repo (12.83 GiB)
  base VLM 9.08 GB + planner 2.08 GB + perception 0.50 GB
  NAVSIM 88.2/90.7 PDMS; Waymo RFS 7.78/7.91
  no B2D/CARLA agent; watchlist/reference only
```

事实文件：`repos/ad_models/qwendrive/FACTS.json`。  
测试：`experiments/ad_models/test_qwendrive_contract.py`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- Apache-2.0 代码/权重、HF not gated；
- 全 repo 12.83 GiB、base/planner/perception 大小；
- NAVSIM 88.2/90.7、Waymo 7.78/7.91；
- README 无 Bench2Drive/CARLA agent；
- 单 planner 权重约 11.66 GB。

### 没证明

- 3090 显存/延迟/FP16 可行性；
- B2D 适配成本；
- 6V 相机/K/ego/route 契约；
- 权重/数据再分发条款之外的细节；
- 任何 CARLA 闭环结果。

---

## 8. 参考

- <https://github.com/QwenLM/Qwen-Drive-1.0>
- <https://huggingface.co/Qwen/Qwen-Drive-1.0-4B>
- <https://arxiv.org/abs/2609.00111>
- `repos/ad_models/qwendrive/{README.md,LICENSE,hf_model_metadata.json,FACTS.json}`
- `experiments/ad_models/test_qwendrive_contract.py`
- `GWMDRIVEVLA_NOTE.md`（Qwen-Drive 是其 integration 之一）
