# DARC / Accelerating Video World Models at the Edge via Defect-Adaptive Reanchoring（arXiv 2612.29444v1；MBZUAI/Linköping University；ICLR 2027；training-free plug-and-play 视频世界模型推理加速：fresh calls 双用（anchor+forecast feedback）、state-conditioned complete-output transport/calibrated secant/blend、defect-exposure budget/adaptive reanchoring；4 world-model families/7 benchmarks；H200 2.26–3.35×、Jetson AGX Thor 2.4–3.0× + 59–70% energy savings、up to 3.8× across 5 GPU platforms；23 编号表/11 图，paper CC BY 4.0；官方 repo umair1221/DARC Apache-2.0 LICENSE 11,358B commit 978bad431ea394472c666e62ef9e254f16a2b7c3；snapshot root 6 + code/ 39 files/479,752B（17 Python/2,088 lines；excl 4 media 23,558,395B）；S7/S5 视频世界模型推理效率/edge watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.29444v1**（提交 2026-12-17T18:59:57Z；cs.CV 主类+cs.AI；comments **Accepted at ICLR 2027**；无 journal ref；HTML **23 编号表/11 图**（Tables 1–23；Figures 1–11；共 50 `<table>`/36 `<figure>` 含公式/算法块）；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；6 作者 Umair Nawaz^1、Ufaq Khan^1、Abdelrahman M Shaker^1、Muhammad Haris Khan^1、Salman Khan^1、Fahad Shahbaz Khan^1,2（1 Mohamed bin Zayed University of Artificial Intelligence；2 Linköping University；HTML/project page 未打印邮箱）；项目页 **`https://umair1221.github.io/DARC-page/`**（HTTP 200；链接 OpenReview `https://openreview.net/forum?id=7lPelnWkM5`、arXiv、GitHub）；官方 repo **`https://github.com/umair1221/DARC`**（**Apache-2.0** LICENSE 11,358B；main commit **`978bad431ea394472c666e62ef9e254f16a2b7c3`**，2026-12-18T07:01:41Z "Updated repos"；created 2026-12-15T04:38:38Z；pushed 2026-12-18T07:01:43Z；API 22,918KB；6 commits/1 star/0 forks/0 open issues）；tree **57 entries/43 blobs/24,038,147B**（17 Python/2,088 lines、7 JSONL/420 records、6 MD、2 SVG、1 YAML、1 CFF、1 TOML、1 patch、1 TXT、.gitignore、LICENSE、2 GIF、2 MP4）；**curated snapshot root 6 + `code/` 39 files/479,752B**（排除 4 media **23,558,395B**：assets/teaser.mp4 10,331,725B、assets/teaser_preview.gif 9,002,356B、assets/demo_sana_wm_preview.gif 3,655,720B、assets/demo_sana_wm.mp4 568,594B；无权重/checkpoint/视频/数据集；`.git` metadata 未纳入；OpenReview PDF 未下载；**未实测**）。

结论先行：DARC 是 **training-free、plug-and-play** 视频世界模型推理加速控制器，位于视频 world model 与 sampler/solver 之间。每步要么 fresh model call（exact），要么用最近两次 fresh outputs（anchors `j0<j1`，含 timestep 与 p=8192 维确定性抽样 latent signature）预测完整输出（transport）：schedule 坐标 `alpha_t`（过 `j1` 后的 timestep 进度）与 state 坐标 `alpha_x`（当前 signature 位移在 anchor chord 上的投影）按位移与 chord 的 squared cosine `rho` 混合；预测 `Yhat=H+beta(S−H)`（hold `H=Y_j1`，secant `S=Y_j1+alpha(Y_j1−Y_j0)`，`beta∈[0,1]` 每次 fresh call 在 solver-facing view 最小二乘重拟合）。**每次 fresh call 用两次**：成为新 anchor + 测量刚被替换 forecast 的相对 RMS defect `d`；defect/exposure 累加 `d_k * gamma_k * (1 + w_ch*chord_deviation + w_q*min(|alpha_x−alpha_t|,q_max)) * w(sigma_k)`，`gamma_k=|t_k−t_{k−1}|/T_norm`（T_norm=1000）、`w(sigma)=1/(1−sigma)`、默认权重 1 / q_max=1；达到 budget `epsilon`、span cap `m` 或生命周期 safeguard 时 reanchor；前 3 步与最后 1 步始终 call model；predicted step 无额外 neural pass，checkpoint/timestep grid/solver 不变；支持 stacked-CFG guided view。代码入口固定上游版本：SANA-WM `NVlabs/Sana` `3009aebf...`、Cosmos-Predict2.5 `18d7de53...`、MiniWorld `e484206b...`+patch、Astra `3fb82e19...`。结果（论文 HTML/README/项目页，**未实测**）：**H200 7 benchmarks**：SANA-Bench SANA-WM 986.2→431.7s（**2.28×**、−60.8% energy），matched-speed PSNR/SSIM/LPIPS 20.79/0.699/0.159→**21.88/0.710/0.139**（+1.09 dB）；VBench-I2V 39.9→11.9s（**3.35×**、−65.0%），27.40/0.876/0.060→**28.52/0.885/0.057**（+1.12 dB）；VBench-T2V Cosmos 289.6→104.3s（**2.78×**、−64.3%），18.11/0.601/0.300→**18.98/0.631/0.254**（+0.87 dB）；PAI-Bench-G 55.0→23.1s（**2.38×**、−32.0%），18.88/0.621/0.237→**19.58/0.661/0.207**（+0.70 dB）；DROID MiniWorld-1B 71.0→31.4s（**2.26×**、−53.5%），38.69/0.985/0.0049→**39.99/0.991/0.0039**（+1.30 dB）；RealEstate10K 72.2→30.7s（**2.35×**、−44.7%），29.91/0.909/0.066→**31.33/0.920/0.057**（+1.42 dB）；Sekai Astra 70.0→28.3s（**2.47×**、−61.8%），31.02/0.864/0.150→**32.35/0.885/0.109**（+1.33 dB）。**跨硬件**：SANA-WM Thor 2.4×/−59.0%、RTX 3090Ti 2.6×/−61.6%、A6000 2.7×/−63.5%、A100 2.7×/−62.3%；Cosmos 2.5×/−61.5%、2.9×/−64.3%、2.6×/−62.2%、3.2×/−68.1%；MiniWorld 3.0×/−69.5%、3.2×/−70.2%、3.6×/−73.5%、2.7×/−63.6%；Astra 2.8×/−64.6%、3.1×/−65.1%、2.6×/−62.6%、3.8×/−71.0%；16/16 最省能、15/16 最快。路由信号 Spearman **rho=0.95** 跟踪自身 reuse error（prior cache ≤0.50），common error **0.61** vs ≤0.36。Jetson AGX Thor：SANA-WM exact 60 calls/11.13 kJ → DARC 21.2 calls/11.14 kJ per call（2.11×、−56.4%）；MiniWorld-1B exact 230 calls/31.1 J → 58 calls/32.1 J（3.03×、−69.5%）。SANA-WM cumulative ablation（~21.5 calls）：periodic hold PSNR19.52/SSIM.698/LPIPS.254 → +state-conditioned secant 20.14/.768/.189 → +online calibrated blend 22.15/.778/.168 → +accumulated defect exposure 22.67/.789/.168 → full DARC **23.18/.792/.162**（CamMC .021→.012）。DARC-FS 4-step distilled：full time 1.45×/stream 1.68×、VBench 79.62/.686 vs exact 78.90/.679、revisit 14.48/.299/.584 vs 15.10/.310/.550；4/8 sampler steps 无 speedup。局限：经验性 exposure score 无 certified trajectory-error bound；依赖中间 latent/timestep 与 per-model integration/pinned commits；weights/datasets 不在 repo/未下载；本地缺 torch 测试未跑；**span cap 默认不一致**（code/README m=10 vs paper Table 8 m=5/8/5/5/5/5）；few-step/distilled 空间有限；仅视频生成质量/延迟/能耗，无闭环驾驶/机器人任务成功/规划/安全指标、无 AD/CARLA/fixed-rig6V/S5/LEAD；**未实测**。**S7/S5 视频世界模型推理效率/edge deployment watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DARC: Accelerating Video World Models at the Edge via Defect-Adaptive Reanchoring** |
| arXiv/状态 | **2612.29444v1**（2026-12-17T18:59:57Z；cs.CV 主类+cs.AI；comments Accepted at ICLR 2027；无 journal ref；HTML 23 编号表/11 图；paper CC BY 4.0） |
| 作者/单位 | Umair Nawaz、Ufaq Khan、Abdelrahman M Shaker、Muhammad Haris Khan、Salman Khan、Fahad Shahbaz Khan；MBZUAI/Linköping University；无邮箱打印 |
| 项目/代码/许可 | 项目页 `https://umair1221.github.io/DARC-page/`（OpenReview `7lPelnWkM5`）；官方 repo **umair1221/DARC** **Apache-2.0** LICENSE 11,358B commit `978bad431ea394472c666e62ef9e254f16a2b7c3`；snapshot root 6 + code/ 39 files/479,752B；无权重/数据集 |
| 方法/评测 | training-free anchor+feedback transport/blend/defect-exposure reanchor；SANA-WM/Cosmos-Predict2.5/MiniWorld/Astra ×7 benchmarks；H200 2.26–3.35×、Thor 2.4–3.0× + 59–70% energy；**未实测** |

---

## 2. 方法/结果（论文 HTML v1/README，**未实测**）

- **Method**：fresh call 双用（anchor+forecast feedback）；state/schedule 坐标混合的 complete-output transport + calibrated secant/blend；defect-exposure budget/span/adaptive reanchoring；不改 checkpoint/solver/timestep grid。
- **Results**：H200 2.26–3.35×、7 benchmarks matched-speed PSNR +0.70–1.42 dB over best prior；Thor 2.4–3.0×/59–70% energy，up to 3.8× across 5 GPU platforms；Spearman 0.95 vs ≤0.50；Table 4/5/22 见 `FACTS.json`/`SOURCE.md`。
- **局限**：无 certified error bound；依赖 per-model integration/torch/外部权重；span cap 默认 code 10 vs paper 5/8/5/5/5/5；few-step 无 headroom；仅视频质量/能耗，无 AD/闭环任务；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo **umair1221/DARC** verified（Apache-2.0 LICENSE 11,358B；main commit 978bad431ea394472c666e62ef9e254f16a2b7c3；6 commits；tree 57 entries/43 blobs/24,038,147B；curated snapshot root 6 + code/ **39 files/479,752B** = 17 Python/2,088 lines、7 JSONL/420 records、6 MD、2 SVG、1 YAML/CFF/TOML/patch/TXT/LICENSE；排除 4 media 23,558,395B；无权重/数据）。
2. **CPU-only 审计（2026-12-19）**：17/17 Python AST、7/7 JSONL/420 records、pyproject TOML、tests.yml/CITATION.cff YAML 通过；pytest 被 `tests/conftest.py` `import torch` 阻塞（torch 缺失、0 tests）；未跑 GPU/H200/Jetson/RTX/CUDA/SANA-WM/Cosmos/MiniWorld/Astra/OpenReview/权重/数据；无 caches；`test_darc_video_wm_contract.py` 通过。
3. **许可**：paper **CC BY 4.0**；repo **Apache-2.0**；外部 world models 各自许可/权重未下载。
4. **边界**：仅视频世界模型推理加速；非 AD/CARLA；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：视频世界模型推理加速/edge deployment watchlist；不是策略/教师。**
- 可借鉴：fresh call 双用为 anchor+forecast error feedback；state-conditioned transport/calibrated secant；defect-exposure budget+adaptive reanchor；matched-speed fidelity/energy/edge 评测协议；no-extra-neural-pass 原则；路由信号与真实 reuse error 的 alignment 分析。
- 不可直接用于 S7/S5：仅视频 world model 生成质量/延迟/能耗（SANA-WM/Cosmos/MiniWorld/Astra），无驾驶/规划/控制/闭环任务/CARLA；依赖外部 torch/checkpoints/GPU/Jetson；span cap 默认不一致；无 certified error bound；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_darc_video_wm_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6 + `code/` 39 files/479,752B**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`；排除 4 media 23,558,395B；无权重/数据集/缓存）。
- 关键事实、Table 1–5/8/16/22、repo Apache-2.0/commit/文件数、17 AST/7 JSONL、torch-missing pytest、未实测、路线断言通过。
