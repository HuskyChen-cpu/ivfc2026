# UNIVERSE：NeurIPS 2026 视频-动作 DiT，code+9.33GiB 权重，但 B2D 只是开环

更新：2026-12-14  
来源：arXiv **2607.05133**、`xiaomi-mlab/UNIVERSE` README/config、HF `mengmengliu1998/UNIVERSE` 元数据。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：UNIVERSE 是 NeurIPS 2026 的**统一视频-动作 Diffusion Transformer**，代码 **Apache-2.0**，HF checkpoint **9.33 GiB**（另需 Wan2.2-TI2V-5B 基座）。它的 Bench2Drive 结果是**前视单相机、零样本开环 L2/collision**，不是 CARLA 闭环 DS/SR；输入 **480×832、5 历史帧、2 Hz、3 步采样**。因此它是视频-动作预训练/表示参考，不是 S7 闭环 drop-in。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **UNIVERSE: Unified Video Action Models for Autonomous Driving with Flexible Mask-Modulated Modality Generation** |
| 会议 | **NeurIPS 2026** |
| arXiv | **2607.05133**（2026-07-06） |
| 单位 | University of Twente；Xiaomi EV；Cambridge；Bath |
| 代码 | `xiaomi-mlab/UNIVERSE`（**Apache-2.0**；已迁移到 `xiaomi-research/universe`） |
| 权重 | HF `mengmengliu1998/UNIVERSE`（**无 license card**） |
| checkpoint | `step-200-ema.safetensors` **10,021,749,854 B / 9.33 GiB** |
| 额外依赖 | **Wan2.2-TI2V-5B** 基座 |

---

## 2. 架构

- 单个 **mask-modulated Diffusion Transformer (DiT)**；
- future video latents 与 ego-trajectory tokens **共享参数** 联合训练；
- **Modality-Decoupling Visibility Mask**：允许两类 future token 共享历史上下文，但阻止 future video 与 future trajectory 互相注意；
- 支持 video-only、trajectory-only、joint video-trajectory 三种推理；
- trajectory-only 推理比 coupled video-action rollout **快 4.3×**，精度相当。

---

## 3. Bench2Drive（开环零样本）

| 方法 | Finetune | L2 avg (m) | Collision avg (%) |
|---|---|---:|---:|
| DriveVLA-W0 | ✗ | 3.00 | 2.52 |
| PWM | ✗ | 2.80 | 3.76 |
| **UNIVERSE** | **✗** | **1.33** | **1.19** |

注意：

- 这是 **NAVSIM-trained checkpoint 直接 zero-shot** 到 B2D，无 target fine-tune；
- **开环** L2/collision，不是 CARLA 闭环 DS/SR；
- 因此不能和 AlignDrive/SparseDriveV2/HiP-AD 的 B2D 220 闭环分数横比；
- NAVSIM PDMS **91.0**。

---

## 4. B2D 输入契约（代码级）

`examples/wanvideo/UNIVERSE_infer/configs/bench2drive.yaml`：

| 项 | 值 |
|---|---:|
| 分辨率 | **480×832** |
| history frames | **5** |
| future frames | **8** |
| 采样步数 | **3** |
| target FPS | **2** |
| B2D 原始 FPS | 10 |
| 相机 | **CAM_FRONT only** |
| LiDAR | 无 |
| fixed-rig 6V | **否** |

- 零样本推理用 front-camera history + ego velocity + high-level command；
- 不使用 camera intrinsics/extrinsics、map、box、depth、occupancy 或 LiDAR 监督；
- 因此与 S7 的 6V + LiDAR fixed-rig 输入契约差距很大。

---

## 5. 对 S7 的判断

**不是 S7 drop-in。**

- 单前视 480×832，不是 fixed-rig 6V；
- B2D 只有开环 L2/collision，没有闭环 DS/SR；
- 权重 9.33 GiB + Wan2.2 5B 基座，3090 24GB 的显存/延迟未测；
- 2Hz、3 步 diffusion，实时性未知；
- 代码/权重可用，但需要改数据 loader、相机/标定、输出 adapter，成本高。

**可作为：**

- 视频-动作联合预训练/表示参考；
- “future video 正则化轨迹” 的架构参考；
- 如果未来要做 1V 前视 fallback，可在 3090 上做单帧 smoke，但不是当前 S7 主路径。

---

## 6. License

- 代码：**Apache-2.0**；
- HF checkpoint：**无 license card**（`cardData` 缺失，tags 只有 `region:us`）；
- 基座 Wan2.2-TI2V-5B license 未在本次核验；
- 代码可用；权重/基座再分发前需确认 license；
- 未下载任何权重。

---

## 7. CPU-only 校验

```text
OK: UNIVERSE code/checkpoint contract (CPU only).
  NeurIPS 2026; Apache-2.0 code + 9.33 GiB checkpoint
  B2D is open-loop front-camera zero-shot: L2 1.33 m, collision 1.19%
  480x832, 5 history frames, 2 Hz, 3 sampling steps
  not closed-loop DS/SR; no weights downloaded; no CARLA/GPU
```

事实文件：`repos/ad_models/universe/FACTS.json`。  
测试：`experiments/ad_models/test_universe_contract.py`。

---

## 8. 证明了什么 / 没证明什么

### 证明

- NeurIPS 2026、arXiv 2607.05133、Apache-2.0 code；
- HF checkpoint 9.33 GiB、无 license card；
- 单 mask-modulated DiT、共享视频/动作参数、4.3× trajectory-only；
- B2D 开环 zero-shot L2 1.33m、collision 1.19%；
- B2D 输入 480×832/5 history/2Hz/3 steps/front camera；
- NAVSIM 91.0 PDMS。

### 没证明

- CARLA 闭环 DS/SR；
- 3090 显存/延迟；
- fixed-rig 6V 适配；
- 权重/基座 license；
- 本地推理/复现。

---

## 9. 参考

- <https://arxiv.org/abs/2607.05133>
- <https://github.com/xiaomi-mlab/UNIVERSE>
- <https://github.com/xiaomi-research/universe>
- <https://huggingface.co/mengmengliu1998/UNIVERSE>
- `repos/ad_models/universe/{FACTS.json,SOURCE.md,README.md,bench2drive.yaml,hf_model_metadata.json}`
- `experiments/ad_models/test_universe_contract.py`
