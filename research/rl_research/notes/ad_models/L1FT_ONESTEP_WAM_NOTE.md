# L1FT / You Only Denoise Once: L1 Fine-Tuning for One-Step Action Prediction in World Action Models（arXiv 2612.27170v1；UCSD/Adobe；L1-loss 直接微调预训练 WAM native one-step action sampler，无 teacher distillation/额外 critic/架构改动；固定共享 action noise；CUDA Graphs+selective compilation+task-condition precomputation；FastWAM/ImageWAM/FasterWAM on LIBERO/RoboTwin 2.0 + Unitree G1 动态抓取；9 表/4 图，paper arXiv nonexclusive-distrib 1.0；官方 repo `adobe-research/ASimpleWAM` Adobe Research License commit a606f7cb，snapshot root 6 + code/ 166 files/1,653,370B；HF 模型不可达未下载；robot manipulation WAM watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.27170v1**（提交 2026-12-16；cs.RO 主类+cs.CV；comments **Project page: this https URL**；无 journal ref；HTML **9 表/4 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；13 作者 Haodong Li、Shaoteng Liu、Wei Huang、Tianyu Wang、Chongjian Ge、Shuai Yang、Chenzhi Liu、Zanyi Wang、Xi Chen、Xiaojuan Qi、Yukang Chen、Zhe Lin、Manmohan Chandraker（UCSD/Adobe；HTML 无作者邮箱；footnote 标注 project lead 与 HL 在 Adobe 实习期间完成）；项目页 **https://haodong2000.github.io/L1FT** HTTP 200（Paper/arXiv/Code/Model 链接）；**官方 repo** `https://github.com/adobe-research/ASimpleWAM`，**Adobe Research License**（LICENSE 2,307B；仅非商业研究/教学、可撤销、修改再分发也仅限非商业；非 OSI 开源），main commit **`a606f7cb4bb980f4c1158eeaebf6c75d6f90d6a9`**（2026-12-12T17:42:41Z；created 2026-12-04；pushed 2026-12-12；API 2259KB；53 stars/7 forks；14 commits；0 open issues）；GitHub tree **166 blobs/1,653,370B**；**curated snapshot root 6 + `code/` 166 files/1,653,370B**（128 Python/20,128 lines；12 JSON；7 shell；4 Markdown；3 gzip case assets；2 TOML；LICENSE；.gitignore；MANIFEST.in；.txt；.yaml；.lerobot）；排除仅 `.git` metadata（不在 snapshot）；repo 同时包含 **L1FT/（106 files）与 FAR/（44 files，A Simple World Action Model，arXiv 2612.07966）** 共享代码；**无权重/checkpoint/数据集在 repo**；HF 模型 `haodongli/L1FT`（`download_checkpoints.py` 固定 revision `10b93f1a738186654d4cde557593cb954fbc9693`，6 个 model.pt+fixed_noise.pt 对）在项目页/README 列出但 2026-12-19 本机网络不可达、未下载/未核验；**未实测**。

结论先行：**L1FT** 针对 WAM 的 action denoising 仍是 inference 主要开销（FastWAM/ImageWAM/FasterWAM 中多步 action denoising 占推理时间约 **84%/71%/78%**）且直接把步数降到 1 会严重掉成功率的问题，提出简单 fine-tuning 配方：**直接 fine-tune 预训练 WAM 的 native one-step action sampler**，只用对专家动作 chunk 的**平均 L1 动作损失**（`L_act = (1/d_a)(1/H) Σ_h ||â_{t+h} − a_{t+h}||_1`）；**不需要 teacher distillation、额外 critic/score model 或架构改动**；保留原架构、任务条件和非动作训练目标（ImageWAM 保留 image flow-matching loss 权重 0.5；继承的 text encoder/VAE 冻结）；使用**固定共享 Gaussian action noise**（fixed noise + L1 比 fresh noise + L1 再高 0.46/0.76/0.57 分）。推理加速：**CUDA Graphs** 捕获固定 shape 的视觉编码与动作预测 + **selective compilation** 融合 elementwise 算子 + **task-condition precomputation**；保持原精度且同输入动作 chunk bitwise identical。结果（论文 HTML v1，**未实测**）：RoboTwin 2.0 平均 SR：FastWAM original 91.20 → native 1-step 69.10 → **L1FT 91.30**（Clean 92.24/Random 90.36；P50 131.35 ms vs 562.31 ms）；ImageWAM 93.45 → 36.16 → **93.54**（93.64/93.44；94.36 vs 314.73 ms）；FasterWAM 92.38 → 67.93 → **92.50**（92.64/92.36；116.52 vs 421.60 ms）；相对 native one-step 提升 **+22.2/+57.4/+24.6 分**，eager E2E **3.3–4.3×** 加速。LIBERO 平均 SR：FastWAM 96.45→97.30，ImageWAM 97.50→98.50，FasterWAM 98.75→98.90；P50 133.36/99.04/116.70 ms。硬件加速 RoboTwin P50：FW 131.35→34.53→25.82 ms（no-I/O 23.09）；IW 94.36→70.10→26.84 ms（no-I/O 20.18）；FrW 116.52→37.15→28.38 ms（no-I/O 25.72）；全部优化后 GPU 计算（不含 I/O）相对原多步 **15.6–24.4×** 加速。真机 **Unitree G1** 传送带（3.0 cm/s）动态抓杯：FastWAM L1FT yellow/orange/blue **16/20、14/20、14/20（80%/70%/70%）** vs original 15/20、12/20、8/20 vs native 1-step 7/20、5/20、4/20；单 chunk 延迟 **565.04→131.74 ms（4.3×）**，推理期间杯移动 ~1.70→0.40 cm。局限：仅加速**已训练任务的短时程 next-action-chunk 预测**；未来工作与高层 agentic planning 结合；仅机器人 manipulation（LIBERO/RoboTwin/Unitree G1），非 AD/CARLA；需 CUDA GPU+EGL、torch>=2.7、LIBERO/RoboTwin 仿真器与数据集（~34 GB/~415 GB）及 6 个 checkpoint；Adobe Research License 非商业；HF 不可达；无 GPU/LIBERO/RoboTwin/CARLA 运行；**未实测**。**S7/S5 WAM 单步推理/微调方法 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **You Only Denoise Once: L1 Fine-Tuning for One-Step Action Prediction in World Action Models** |
| arXiv/状态 | **2612.27170v1**（2026-12-16；cs.RO 主类+cs.CV；Project page comment；无 journal ref；HTML 9 表/4 图；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Haodong Li、Shaoteng Liu、Wei Huang、Tianyu Wang、Chongjian Ge、Shuai Yang、Chenzhi Liu、Zanyi Wang、Xi Chen、Xiaojuan Qi、Yukang Chen、Zhe Lin、Manmohan Chandraker — UCSD/Adobe；HTML 无邮箱；LLM usage statement（GPT-6 Astra） |
| 项目/代码/许可 | 项目页 HTTP 200；官方 repo **adobe-research/ASimpleWAM** 共享 L1FT+FAR，**Adobe Research License** LICENSE 2,307B，commit **a606f7cb4bb980f4c1158eeaebf6c75d6f90d6a9**（14 commits/53 stars/7 forks）；snapshot root 6 + code/ 166 files/1,653,370B；HF 模型 haodongli/L1FT 列出但网络不可达/未下载/未核验 |
| 方法/评测 | 直接 L1 loss 微调 native one-step sampler + fixed noise + CUDA Graphs/selective compilation/precomp；FastWAM/ImageWAM/FasterWAM on LIBERO/RoboTwin 2.0 + Unitree G1 动态抓取；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Method**：`L_act=(1/d_a)(1/H)Σ_h||â_{t+h}−a_{t+h}||_1`；无 teacher distillation/critic/架构改动；保留非动作目标（ImageWAM image flow-matching weight 0.5）；fixed shared Gaussian noise；CUDA Graphs + selective compilation + task-condition precomputation（bitwise identical outputs）。
- **Simulated（native eager P50 on 1×H100 batch1）**：
  - RoboTwin 2.0：FastWAM original 91.20/native 69.10/**L1FT 91.30**（562.31→131.35 ms）；ImageWAM 93.45/36.16/**93.54**（314.73→94.36）；FasterWAM 92.38/67.93/**92.50**（421.60→116.52）；native +22.2/+57.4/+24.6 分；3.3–4.3×。
  - LIBERO：FastWAM 96.45/native 96.10/**97.30**；ImageWAM 97.50/96.20/**98.50**；FasterWAM 98.75/98.60/**98.90**；P50 133.36/99.04/116.70 ms。
  - 消融（Table 5–7）：L1 vs L2 +2.10/+2.30/+2.44；fixed noise +0.46/+0.76/+0.57。
- **Hardware acceleration（Table 8/9）**：RoboTwin E2E FW 131.35→34.53→25.82（no-I/O 23.09）；IW 94.36→70.10→26.84（20.18）；FrW 116.52→37.15→28.38（25.72）；全部优化 GPU 计算 15.6–24.4×（不含 I/O）；LIBERO 类似。
- **Real world（Table 4）**：Unitree G1 传送带 3.0 cm/s 抓杯，FW original 15/20,12/20,8/20；native 7/20,5/20,4/20；**L1FT 16/20,14/20,14/20**；延迟 565.04→131.74 ms（4.3×），杯移动 ~1.70→0.40 cm。
- **局限**：只加速已训练任务短时程 next-action-chunk；仅机器人 manipulation；需 CUDA GPU/EGL、LIBERO/RoboTwin 数据与 checkpoint；Adobe Research License 非商业；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo **adobe-research/ASimpleWAM** verified（commit a606f7cb4bb980f4c1158eeaebf6c75d6f90d6a9；166 files/1,653,370B；L1FT 106 + FAR 44 + configs 7 + assets 6；无权重/数据；仅 .git metadata 未纳入）；**Adobe Research License**（非商业、可撤销；LICENSE 2,307B）；第三方 FastWAM/ImageWAM/FasterWAM/FLUX2/lerobot 各带 LICENSE。
2. **CPU-only 审计（2026-12-19）**：128/128 Python AST OK（20,128 lines）；12/12 JSON、2/2 TOML、7/7 shell bash -n OK；`l1ft.config` import smoke OK（6 组 Settings 参数）；本地缺 torch/torchvision/transformers/diffusers/safetensors/einops/timm/accelerate；训练/推理未跑（需 CUDA GPU+EGL+仿真器+数据+checkpoint）；HF 不可达未下载；无 GPU/LIBERO/RoboTwin/CARLA 运行；无 caches；`test_l1ft_onestep_wam_contract.py` 通过。
3. **边界**：仅机器人 WAM 推理效率/单步微调；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：WAM 单步动作预测/微调与推理加速 watchlist；不是策略/教师。**
- 可借鉴：直接用 L1 loss fine-tune native one-step sampler（无需蒸馏/critic/架构修改）；保留原非动作训练目标；固定共享 action noise；CUDA Graphs+selective compilation+task-condition precomputation；报告 eager 与 no-I/O latency、成功率和 bitwise identical 检查。
- 不可直接用于 S7/S5：仅机器人 manipulation（LIBERO 7-D/RoboTwin 14-D bimanual 动作）与 Unitree G1 抓杯；非驾驶转向/油门；需 CUDA GPU/EGL、仿真器与 ~34/~415 GB 数据、6 个 checkpoint；Adobe Research License 非商业；无权重/数据集下载；无 CARLA/fixed-rig/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_l1ft_onestep_wam_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6 + `code/` 166 files/1,653,370B**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`）；无 weights/datasets；无 caches。
- 关键事实、repo 许可/commit/文件数、128/128 AST、6 组 Settings smoke、未实测、路线断言通过。
