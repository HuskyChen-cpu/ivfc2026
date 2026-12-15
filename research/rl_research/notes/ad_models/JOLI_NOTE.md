# JoLI：用 360° LiDAR 监督增强 RGB 驾驶世界模型（双流 RGB+LiDAR 生成，LiDAR 推理时可丢弃）；nuScenes FVD 59 / ADE 降低 43%；Apache-2.0 代码、HF 权重私有待权限、非 CARLA/S7 规划器

更新：2026-12-15  
来源：arXiv **2612.17126v2**（2026-12-10 提交，2026-12-14 更新；30 页；cs.CV；paper **CC BY 4.0**；无 venue/录用声明）、论文 PDF、GitHub `stephecw/JoLI` commit `55efd407`（2026-12-14，**Apache-2.0**）README/LICENSE/NOTICE/REPRODUCTION/PROTOCOLS/GENERATION/configs/generate 脚本审计。只读/CPU；**无权重下载、无 CARLA/GPU/生成/训练运行**。  
结论先行：JoLI 是 **双流、动作条件的驾驶世界模型**，在 **LTX-Video 2B** 与 **Wan2.1-T2V-1.3B** 上以 LoRA rank512 适配，联合生成 **RGB 视频 + 360° LiDAR range images**；核心设计是 **ray-based cross-modal attention**、**trajectory-aligned AdaLN + raxel conditioning** 与 **ray-local coordinate system**，配一个由预训练 RGB VAE 初始化的独立 LiDAR VAE（circular azimuth padding）。训练时用 360° LiDAR 监督提升 RGB 生成与轨迹一致性，但推理时 **不需要观测 LiDAR**（intermodal drop 支持直接去掉 LiDAR 分支，或用生成的 LiDAR latent 作跨模态 guidance）。输入是初始 RGB 图（或 MV 的 6 路相机图）+ 57 个 12Hz 规划轨迹位姿（4.75s）+ caption；输出 57 帧 768×448 RGB 视频与可选 360° LiDAR 序列。结果（论文，未复现）：nuScenes 单前视标准 FVD **JoLI-WAN 59.2**（short）/ **JoLI-LTX 69.9**；长时域 FID/FVD **JoLI-WAN 6.2/81.3**、**LTX 8.6/93.1**；长时域 ADE **JoLI-WAN 0.98m、LTX 1.07m、PAI 1.28m**（vs VISTA 3.01、GEM 4.91、MAD 5.62、Epona 1.59、Orbis2 1.35）；论文摘要称 FVD 59、平均 ADE 降低 **43%**（nuScenes）/22%（WOD），FVD 降低 34%。**关键边界**：论文 CC BY 4.0、repo Apache-2.0（NOTICE 含 LTX/Wan2.1 Apache、PRoPE/UCPE MIT）；**无 CARLA/B2D 闭环、不是规划/控制策略**，只是生成式世界模型；**HF `stephecw/JoLI` 权重在 REPRODUCTION 中标明 currently private / 需 read access**，repo 内无权重，未下载/未核；单前视或 6 视角（nuScenes 风格，768×448，57 帧@12Hz），非 S7 fixed-rig 6V 1600×900 + LiDAR/radar；A100 40GB 生成 **JoLI-LTX 43.21s/19.39GiB**（LiDAR-off 21.82s）、JoLI-WAN 202.25s/17.64GiB、JoLI-MV 217.65s/19.85GiB；训练 8×A100 40GB；**无 work-zone/S5**；仅世界模型/合成数据 watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **JoLI: Boosting Driving World Models with LiDAR Supervision** |
| arXiv/状态 | **2612.17126v2**（v1 2026-12-10，v2 2026-12-14；30 页；cs.CV）；paper **CC BY 4.0**；无 venue/录用声明；project page `https://valeoai.github.io/JoLI/` |
| 作者/单位 | Stéphane Eilles-Chan Way*, Nicolas Sereyjol-Garros, Renaud Marlet, Nermin Samet‡, Victor Besnier‡；Valeo.ai Paris / École Polytechnique / LIGM、CNRS、Univ Gustave Eiffel、ENPC |
| 代码/仓库 | `https://github.com/stephecw/JoLI`，commit `55efd4078a425e089d10edb1ee9f4c6def6f1aaf`（2026-12-14 “Label baseline predictions in the video comparisons”），**Apache-2.0**，337 files（含 docs media、LTX-Video-Trainer、joli_pipeline；无权重文件） |
| 权重/数据 | repo 无权重；README 链接 HF `stephecw/JoLI`，`REPRODUCTION.md` 明说该 HF repo **currently private**、需有 read access 的 HF 账号（revision `6f6a8ea7a751b632f68c19ff76420745a936ef42`）；包含 LoRA/dual-branch modules + fine-tuned LiDAR VAE（ltx/mv/wan/pai）；未下载/未核。训练/评测数据 nuScenes/OpenDV/Waymo/PhysicalAI 各自条款 |
| 许可 | 论文 CC BY 4.0；repo root LICENSE Apache-2.0；NOTICE：LTX-Video-Trainer Apache-2.0、Wan2.1 Apache-2.0、PRoPE/UCPE MIT；dataset-derived selections/media 受源数据集条款约束；权重独立条款 |

---

## 2. 方法/训练/输入输出/成本

- **双流 RGB+LiDAR 世界模型**：初始 RGB 帧 + 规划轨迹 + caption 条件下联合去噪 RGB latent 与 LiDAR range image latent；RGB/LiDAR 两流共享同一冻结视频 backbone，各自 LoRA adapter（rank 512, α512），新引入的轨迹条件与跨模态 attention 从零训练；专用 LiDAR VAE 从预训练 RGB VAE 初始化并微调（LiDAR range image 方位角 circular padding，返回有效性通道）。
- **几何/条件机制**：
  - **ray-based cross-modal attention**：RGB 与 LiDAR latent token 用 ray 几何交互；**ray-local coordinate system** 给每条 ray 一个 orthonormal basis（不依赖相机 FOV/布局，统一跨模态方向表示）；
  - **trajectory-aligned AdaLN + raxel conditioning**：将轨迹编码为与视频时空对齐的 raxel maps（VAE-encoded）注入 RGB tokens，提供 spatially explicit motion guidance；
  - **LiDAR supervision**：λlid=0.5 联合 flow-matching loss；intermodal drop 训练时随机关闭 LiDAR→RGB cross-attention（保留双流 loss），使推理可移除 LiDAR 分支；推理可用 generated LiDAR latent 作 guidance（CFG scale 1.5）。
- **输入/输出**：trajectory CSV 表头精确 `x_m,y_m,yaw_deg`，**57 poses @12Hz**（4.75s，x 前/y 左/yaw 正向左，相对第一帧）；单前视（LTX/WAN/PAI）或 6 相机（MV：front/left/backleft/back/backright/right）；可选 `--rig calibration.json` 覆盖外参/内参（相机轴 right/down/forward，刚性 4×4）；默认 LTX/WAN/MV 用 nuScenes scene-0003 rig + 32-line LiDAR，PAI 用 PhysicalAI 128-line rig；输出 57 帧 **768×448 @12Hz** RGB 视频 + 可选 **360° LiDAR** range images/latents；`generate.py` 产物 `custom_clip000_generated.mp4` + `custom_clip000_lidar.pt`（MV 每视角一个视频 + 共享 LiDAR）；`--rgb_only` 去 LiDAR 分支推理，`--no_lidar_output` 联合去噪但不解码 LiDAR。
- **训练**：8× **A100 40GB**，effective batch 32，AdamW，bf16 + gradient checkpointing + ZeRO-1；nuScenes 6,288 train / 1,348 val clips（57 帧@12Hz，stride21，RGB 448×768）与最近 32-beam LiDAR sweep 配对；**JoLI-LTX** 30,000 updates（config batch 2×accum 2，warmup 1000，peak lr 1e-4）；**JoLI-MV** 从 LTX step 30,000 + 10,000 updates（六视角）；**JoLI-WAN** Wan2.1-T2V-1.3B 25,000 steps@384×224 + 5,000 steps@768×448（batch 4）；**JoLI-PAI** PhysicalAI 子集 62,880 clips（~81.6h）+ NCore，150k + cooldown；LiDAR VAE LTX/WAN 9,000 steps、PAI 15,000 steps、effective batch 32；`requirements.txt` torch2.6.0/torchvision0.21.0/diffusers0.33.1/transformers4.52.2/accelerate1.2.1/peft0.14.0（Python 3.10 + FFmpeg + CUDA；分布式另装 DeepSpeed 0.16.2）。
- **推理成本（A100 PCIe 40GB，batch1，含 conditioning+denoise+RGB decode，不含加载/写视频）**：**JoLI-LTX 43.21s / 19.39GiB / 3324 TFLOPs**；LiDAR-off RGB-only **21.82s / 19.39GiB / 1609 TFLOPs**；**JoLI-MV 217.65s / 19.85GiB / 17171 TFLOPs**；**JoLI-WAN 202.25s / 17.64GiB / 21532 TFLOPs**；in-memory world-model params 4.36B（LTX）/3.28B（WAN）。

---

## 3. 结果（论文，未复现）

| 模型 | nuScenes short-horizon FID/FVD（5,369 clips, 25 frames） | long-horizon FID/FVD（1,348 clips, 57 frames） | long-horizon ADE (m) |
|---|---:|---:|---:|
| VISTA | 6.9 / 89.4 | n/a | 3.01 |
| GEM | 10.5 / 158.5 | n/a | 4.91 |
| UniFuture | 11.8 / 99.9 | — | — |
| Epona | n/a | 7.5 / 82.8 | 1.59 |
| Orbis 2 | — | — | 1.35 |
| **JoLI-LTX** | **6.2 / 69.9** | **8.6 / 93.1** | **1.07** |
| **JoLI-WAN** | **3.8 / 59.2** | **6.2 / 81.3** | **0.98** |
| **JoLI-PAI** | **6.7 / 73.5** | **9.7 / 111.5** | **1.28** |

- 论文摘要：nuScenes **FVD 59**（JoLI-WAN short）与平均 ADE 相对最强基线降 **43%**（WOD 降 22%）；正文称 FVD 降 34%；消融称 360° LiDAR 相对 RGB-only baseline 提升视频质量 13%、降低轨迹 adherence error 31%；360° 覆盖优于 frustum-only/no-geometry；LiDAR 生成质量与专用 LiDAR world model 竞争；JoLI-PAI 零样本 WOD（400 clips）/OpenDV（5k clips）。
- 反事实轨迹鲁棒性（100 turning clips，速度×0.5/1.5、yaw rate×0.5/1.5）与 LiDAR/深度一致性、seed 方差等表见论文。

---

## 4. 代码级/许可/审计

1. **生成入口契约**：`recipes/generate.py` 严格校验 CSV 表头 `["x_m","y_m","yaw_deg"]`、恰好 57 个有限位姿；转成相对首帧；检查 `T_ego_cam`/`T_ego_lidar` 为刚性 4×4（orthonormal det 1）；默认 rig `example_rig.json` 或 PAI `physicalai_rig.json`；前视图片经 ffmpeg `scale=768:448` 重复成 57 帧；MV 需按 `CAMERAS` 顺序传 6 张图；输出 MP4 + LiDAR `.pt`。
2. **配置**：`configs/ltx.yaml` LTXV_2B_0.9.6_DEV、LoRA rank512/alpha512、dual_branch_rgb_lidar=true、raxel_dim128、lidar_loss_coeff0.5、modality_drop cross_attn_identity、30,000 steps、batch 2×accum2、bf16、DeepSpeed ZeRO-1；`wan-low.yaml`/`wan-high.yaml` Wan2.1-T2V-1.3B 25k+5k；`mv.yaml` 六视角；`pai-150k/cooldown`；`requirements.txt` 版本如上。
3. **代码结构**：`joli_pipeline/` 含 ray/raxel/LiDAR VAE/dual-branch patch、nuScenes/PhysicalAI/Waymo/OpenDV 数据提取、FID/FVD/cd-FVD/FDD/ADE/LiDAR 指标脚本；`LTX-Video-Trainer/` 为修改后的 Apache-2.0 trainer；docs/media 下有大量对比视频/网页资产（337 files）。
4. **权重私有/论文 stale**：README 链接 HF `stephecw/JoLI`，但 `REPRODUCTION.md` 写明“repository is currently private. Sign in with a Hugging Face account that has read access.”；论文脚注写 code & weights will be released upon acceptance；repo tree 无 `.pt/.pth/.ckpt/.safetensors`；HF 未核/未下载。论文 CC BY 4.0，repo Apache-2.0，NOTICE 保留第三方许可，数据/权重独立条款。
5. **非 CARLA/非规划器**：仓库只做 RGB/LiDAR 世界模型生成与评测，无 CARLA/B2D/F2D 闭环、无轨迹控制策略、无 work-zone/S5；训练/生成需要 CUDA、FFmpeg、8×A100 40GB 训练和 17.6–19.9GiB 生成；本机 5070 8GB/3090 24GB 不满足训练/实时要求；未本地运行（未实测）。

---

## 5. 对 S7/S5 的判断

**S7：世界模型/合成数据 watchlist，不是部署候选。**
- 可借鉴：LiDAR 作为训练监督/几何先验改善 RGB 世界模型（尤其转弯/遮挡）、ray-local cross-modal attention、trajectory-aligned AdaLN/raxel conditioning、可丢弃 LiDAR 分支的 intermodal drop；
- 不可部署：JoLI 是世界模型生成器不是 20Hz 闭环 planner；单前视或 6 视角 nuScenes 风格 768×448 57 帧@12Hz，非 S7 fixed-rig 6V 1600×900 + LiDAR/radar；A100 40GB 生成 43–218s/4.75s clip、17.6–19.9GiB，无实时性；HF 权重 private/unverified；无 CARLA/B2D agent。不改变 AlignDrive→SparseDriveV2→HiP-AD 顺序和 SafeDriveVLA fallback。
- **S5**：无 work-zone/S5 教师或 CARLA harness。

---

## 6. CPU-only 校验

`experiments/ad_models/test_joli_contract.py` 已运行通过（读 snapshot + 论文/源码/配置/文档，CPU only，无 CARLA/GPU/HF/权重）：

```text
OK: JoLI paper/repo/license/contract check (CPU only).
  arXiv 2612.17126v2 (2026-12-14 update, 30 pages, CC BY 4.0, no venue; Valeo.ai/École Polytechnique/LIGM)
  repo stephecw/JoLI 55efd407 Apache-2.0 + NOTICE (LTX/Wan2.1 Apache, PRoPE/UCPE MIT), 337 files, no weights
  HF stephecw/JoLI weights currently private/read-access per REPRODUCTION; unverified/not downloaded
  dual-stream RGB+360 LiDAR world model on LTX-Video 2B / Wan2.1-T2V-1.3B; LoRA rank512; ray cross-attn + raxel AdaLN
  57 poses @12Hz / 768x448 / 57 frames; initial RGB + trajectory + caption; LiDAR optional at inference; no CARLA/B2D
  nuScenes JoLI-WAN FVD 59.2 short / 81.3 long, ADE 0.98m; JoLI-LTX 69.9/93.1, 1.07m; A100 43.2s LTX, 202.3s WAN; watchlist
```

事实文件：`repos/ad_models/joli/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.17126v2、30 页、5 作者/单位、无 venue、论文 CC BY 4.0；
- repo `stephecw/JoLI` commit `55efd407`、Apache-2.0、337 files、无权重；HF 权重目前 private/read-access、未核未下载；
- 双流 RGB+LiDAR 世界模型设计、LTX 2B/Wan2.1 1.3B 变体、LoRA rank512、57 poses@12Hz/768×448/57 帧、LiDAR 推理可选；
- 论文 nuScenes FID/FVD/ADE、生成时延/显存、训练设置与无 CARLA/B2D/S5 边界。

### 没证明

- HF 权重可访问性/许可；本地环境、训练/生成/评测复现；3090/5070 显存/时延；
- 任何真实 CARLA/B2D/S5 闭环或 S7 部署；世界模型生成质量对 S7 规划训练的实际增益。

---

## 8. 参考

- <https://arxiv.org/abs/2612.17126>
- <https://valeoai.github.io/JoLI/>
- <https://github.com/stephecw/JoLI>（commit `55efd407`）
- <https://huggingface.co/stephecw/JoLI>（REPRODUCTION：currently private/read access；未核/未下载）
- `repos/ad_models/joli/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_joli_contract.py`
