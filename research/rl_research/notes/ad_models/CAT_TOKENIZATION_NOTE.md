# CAT / Control-Aware Tokenization for Video World Models of Physical Interaction（arXiv 2612.28335v1；Georgia Institute of Technology；Haotian Xue/Lama Moukheiber/Yongxin Chen；dynamics-aware tokenizer adaptation：action-conditioned latent prediction + SIGReg + frozen-encoder decoder refinement + channel-wise ZCA；ACWM-Phys 5 physical regimes；robot-arm rollout PSNR 32.77→42.31 dB、较 budget-matched control +1.30 dB；8 编号表/9 图，paper CC BY-SA 4.0；官方 repo xavihart/CAT MIT LICENSE 1,436B + Wan2.1 Apache-2.0 notice commit 33d8c01daaab88b4e21ee58b1391212d42101703；snapshot root 6 + code/ 87 files/595,529B；S7/S5 world-model tokenizer/representation watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.28335v1**（提交 2026-12-17T10:20:36Z；cs.CV；无 comments/journal ref；HTML **8 编号表/9 图**（Tables 1–8；Figures 1–9；13 `<table>`/18 `<figure>`）；PDF 未下载、页数未本地核验；paper **CC BY-SA 4.0**（abs license 链接；HTML 页脚））；3 作者 Haotian Xue、Lama Moukheiber、Yongxin Chen（Georgia Institute of Technology；abs/HTML/project page 未打印邮箱）；项目页 **`https://xavihart.github.io/CAT/`**（HTTP 200；链接 code `https://github.com/xavihart/CAT`、ACWM-Phys `https://github.com/xavihart/ACWM-Phys`、arXiv；interactive playground/metrics；无 HF/checkpoint 链接）；官方 repo **`https://github.com/xavihart/CAT`**（**MIT License** LICENSE 1,436B，Copyright (c) 2026 The CAT Authors；LICENSE 附 third-party notice：`world_model/acwm/model/wan_base` 源自 Wan2.1，保持 **Apache-2.0**；GitHub API license 报 NOASSERTION；main commit **`33d8c01daaab88b4e21ee58b1391212d42101703`**，2026-12-18T08:25:08Z；created 2026-12-01T15:33:36Z；pushed 2026-12-18T08:25:10Z；API 1379KB；2 commits/0 stars/0 forks/1 open issue）；tree **91 entries/91 blobs/1,847,660B**（72 Python/13,549 lines、8 YAML、4 PNG、3 shell、requirements.txt、README.md、.gitignore、LICENSE）；**curated snapshot root 6 + `code/` 87 files/595,529B**（排除 4 assets PNG **1,252,131B**：teaser.png 372,361B、rollouts.png 694,014B、pipeline.png 170,702B、recon_vs_rollout.png 15,054B；无权重/checkpoint/数据集；**未实测**）。

结论先行：论文质疑 latent video world model 依赖的 **frozen per-frame reconstruction image autoencoder**：重建好不等于在控制输入下好预测。提出 **CAT (Control-Aware Tokenization)** 三步 tokenizer 适配：① **Stage 1**（15k steps，batch 24 frame pairs）从 SD-VAE ft-mse 出发微调 encoder+decoder，损失=重建 + **action-conditioned latent prediction** `w_p||P_φ(z_t, a_bar_t)−z_{t+1}||²`（经输入与目标帧反传到 encoder；w_p=1）+ `λ SIGReg(z)`（λ=0.1）；`P_φ` 为 6 层 transformer width 384 + AdaLN，每个 latent frame 一个标准化 action；② **Stage 2**（12k steps）冻结 encoder，仅用 **L1+LPIPS** 重训 decoder+post-quant conv；③ **Stage 3** channel-wise **ZCA** `z'=sΣ^{-1/2}(z−μ)`。之后所有 tokenizer 共用完全相同的 **ACWM-DiT-S**（216M causal DiT，d=768/10 层/12 heads，flow matching+per-frame noise，window 16/17 latent frames frame0 clean，actions via AdaLN，60k steps batch48 lr1e-4，fp32 TF32；单 GPU/run；3 seeds；50 IND test trajectories/env、middle-half window、50 denoising steps、GT actions）。结果（论文 HTML v1/README，**未实测**）：Table 2/4 PSNR **CAT vs budget-matched control**：pour water 28.91 vs 28.84（+0.08±0.18，2/3 seeds）、cloth move 28.61 vs 28.26（+0.35±0.21，3/3）、robot arm **42.31 vs 41.00**（**+1.30±0.45**，3/3；original SD-VAE 32.77→domain FT 41.00）、push rope 41.73 vs 41.48（+0.25±0.13，3/3）、push sand 37.74 vs 37.74（+0.01±0.24，2/3）；original SD-VAE 26.36/27.76/32.77/34.46/34.32；moving-part PSNR CAT 20.81/17.21/27.13/23.41/23.92 vs control 20.74/16.90/25.52/23.22/23.92；pose error 7.8/7.0/3.4/1.8/1.9；Δ0 7.40/6.90/16.10/12.27/15.52。Table 3 逐组件：domain FT 贡献最大（+2.43/+0.44/+8.35/+6.87/+2.91），+control-aware loss（+0.09/+0.46/+1.06/+0.33/+0.71），+decoder refit 主要恢复清晰度（+0.03/−0.05/+0.12/+0.06/−0.19）。Table 6 OOD：CAT 27.63/26.96/23.69/39.00/27.81 vs control 27.40/27.37/23.35/38.87/27.27（cloth 更低、多数优势缩小）。Table 7 scalar vs channel ZCA；Table 8 encoder probes 显示 CAT 更低 participation ratio、更高 top-10% |Δz| motion share，预测训练使 latent speed 与视觉运动对齐并拉直 latent 轨迹；第 6 个 rigid **stack cube** 环境在去掉 stop-gradient 时出现 **temporal motion collapse**（latent 方差收缩数倍但单帧重建仍清晰），提出 scale-free 诊断 `m(E)` 与 channel ZCA/motion floor 缓解。**CPU-only 审计（2026-12-19）**：72/72 Python AST OK（13,549 lines）；8/8 YAML parsed；3/3 shell `bash -n` OK；requirements.txt parsed；repo 无测试套件；静态审计发现 **`scripts/download_ckpts.py` 的 `HF_REPO = "ANONYMOUS/CAT"` 占位符**（"filled in at release time"）→ README 所称 released checkpoints 实际不可解析/未核验；`scripts/download_data.sh` 指向 HF `t1an/ACWM-Phys`（~30 GB）未下载；本地缺 torch/diffusers/transformers/accelerate/safetensors/decord/av/einops/lpips/omegaconf/huggingface_hub；未跑训练/推理/tokenizer 适配/H100/GB300/CUDA/CARLA；无 caches。局限：仅 in-distribution ACWM-Phys 5 环境；OOD 优势大减且排序变化；未消融 action conditioning vs unconditional temporal prediction；单一 per-frame 4-ch SD-VAE + 216M DiT 规模；pose 指标粗（色块质心/Chamfer，不含 cloth 拓扑/接触/闭环规划）；rigid 场景 motion collapse；checkpoints 占位符/数据未下载；**未实测**。**S7/S5 world-model tokenizer/representation 设计与评测协议 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Control-Aware Tokenization for Video World Models of Physical Interaction** |
| arXiv/状态 | **2612.28335v1**（2026-12-17T10:20:36Z；cs.CV；无 comments/journal ref；HTML 8 编号表/9 图；paper CC BY-SA 4.0） |
| 作者/单位 | Haotian Xue、Lama Moukheiber、Yongxin Chen；Georgia Institute of Technology；无邮箱打印 |
| 项目/代码/许可 | 项目页 `https://xavihart.github.io/CAT/`；官方 repo **xavihart/CAT** **MIT** LICENSE 1,436B + Wan2.1 Apache-2.0 notice commit `33d8c01daaab88b4e21ee58b1391212d42101703`（2 commits/0 stars/0 forks/1 open issue）；snapshot root 6 + code/ 87 files/595,529B；无权重/数据集；checkpoint 脚本占位符 `ANONYMOUS/CAT` |
| 方法/评测 | action-conditioned latent prediction + SIGReg + frozen-encoder decoder refit + ZCA；ACWM-Phys 5 regimes/216M causal DiT/50 trajectories×3 seeds；robot arm 32.77→42.31 dB（control +1.30 dB）；**未实测** |

---

## 2. 方法/结果（论文 HTML v1/README，**未实测**）

- **Method**：SD-VAE 域适配 + action-conditioned latent prediction（P_φ 6-layer transformer 384/AdaLN，λ SIGReg=0.1）→ frozen encoder decoder refit（L1+LPIPS）→ channel ZCA；identical ACWM-DiT-S 216M。
- **Results**：CAT 28.91/28.61/42.31/41.73/37.74 vs control 28.84/28.26/41.00/41.48/37.74；seed-paired +0.08/+0.35/+1.30/+0.25/+0.01 dB；robot arm domain FT +8.35 dB、CAT 再 +1.30 dB；OOD 优势缩小；latent speed alignment/trajectory straightening；rigid stack-cube motion collapse + 诊断 `m(E)`。
- **局限**：in-distribution only/OOD 弱；未分离 unconditional temporal smoothness；单一 SD-VAE+216M DiT；粗 pose 指标；checkpoint 占位符/数据未下载；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo **xavihart/CAT** verified（root MIT LICENSE 1,436B + Wan2.1 Apache-2.0 notice，GitHub API NOASSERTION；main commit 33d8c01daaab88b4e21ee58b1391212d42101703；2 commits；tree 91 blobs/1,847,660B；curated snapshot root 6 + code/ **87 files/595,529B** = 72 Python/13,549 lines、8 YAML、3 shell、requirements.txt、README、LICENSE；排除 4 assets PNG 1,252,131B；无权重/数据）。
2. **CPU-only 审计（2026-12-19）**：72/72 Python AST、8/8 YAML、3/3 shell `bash -n`、requirements parsed；无测试套件；静态检查发现 `download_ckpts.py` HF_REPO="ANONYMOUS/CAT" 占位符、`download_data.sh` HF t1an/ACWM-Phys ~30 GB；本地缺 torch/diffusers/transformers 等；未跑训练/推理/GPU/H100/GB300/CUDA/CARLA；无 caches；`test_cat_tokenization_contract.py` 通过。
3. **许可**：paper **CC BY-SA 4.0**；repo **MIT**（含 Wan2.1 Apache-2.0 第三方 notice）；外部 ACWM-Phys 数据与 SD-VAE/DINOv2 权重各自条款未下载。
4. **边界**：仅 ACWM-Phys 仿真视频世界模型 tokenizer 研究；非 AD/CARLA；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：world-model tokenizer/表征设计与评测协议 watchlist；不是策略/教师。**
- 可借鉴：固定 DiT/data/budget 的受控 tokenizer 对比；domain-adapted + channel-ZCA 对照；action-conditioned latent prediction + SIGReg；frozen encoder decoder refit；latent speed/trajectory straightness/m(E) motion-collapse 诊断；direct-control vs passive-dynamics 假设；重建保真≠rollout 可预测性。
- 不可直接用于 S7/S5：仅 ACWM-Phys 仿真（无 AD/CARLA/实机/道路/6V/LiDAR/radar）；OOD 优势小；未分离动作条件 vs 时间平滑；checkpoint 脚本占位符/数据未下载；本地缺 torch 等依赖；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_cat_tokenization_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6 + `code/` 87 files/595,529B**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`；排除 4 assets PNG 1,252,131B；无权重/数据集/缓存）。
- 关键事实、Table 1–8、repo MIT/Wan2.1 notice/commit/文件数、72 AST/8 YAML/3 shell、checkpoint 占位符、未实测、路线断言通过。
