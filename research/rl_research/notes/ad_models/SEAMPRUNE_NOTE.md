# SeamPrune：任意驾驶 VLA 的视觉 token 接缝剪枝（电子科技大学；视觉-语言接缝 14 维无宽度统计 + 18,561 参数 MLP 蒸馏 layer-12 注意力，零重训跨 8B→2B/AutoVLA-3B，NAVSIM 11,576 场景 50%/70% 仅 −0.06/−0.05 PDMS、1.27×/1.45×，Bench2Drive 40 路线完成率 +39.4 点 driving 不变，三款 FPS 游戏 88.1% firing；HTML 5 图/4 表；paper arXiv nonexclusive-distrib 1.0；GitHub Yanyeoo/SeamPrune MIT，但仓库只有 training-free selectors+paired-eval harness，无 18,561 参数 scorer/90KB checkpoint/训练代码，torch 缺失未运行；S7/S5 VLA token 裁剪/配对评测协议 watchlist）

更新：2026-12-17  
来源：arXiv **2612.25979v1**（提交 2026-12-16；cs.CV 主类+cs.AI；comments **Project page and code**；无 journal ref；HTML **5 图/4 表**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；作者 Jiayan Deng、Zhengnan Deng、Peng Xu、Pei Long、Shaohua Wan；单位 University of Electronic Science and Technology of China, China；项目页 `https://yanyeoo.github.io/`（仅列 arXiv/GitHub/LICENSE/reproducibility，无 checkpoint 链接）；GitHub **`Yanyeoo/SeamPrune`** main commit **`a2571934e101c9b4867c6c3523d7a8c6b01225c5`**（2026-12-17T06:10:24Z \"Label the paper link as arXiv\"；created 2026-12-07T02:55:25Z；pushed 2026-12-17T06:10:26Z；API size 357KB；1 star/0 forks；5 commits；initial `e80cede9` 2026-12-07T02:00:22Z；0 releases；MIT LICENSE 1,244B，GitHub API Other/NOASSERTION，附第三方不重分发说明；tree **34 entries/25 blobs/396,900B raw**）。Curated snapshot 6 根文件 + `code/` **21 文件/52,815B**（10 Python/690 行；4 MD；3 SH；1 TXT；1 .example；.gitignore+LICENSE）；排除 **4 张 docs 图片/SVG 344,085B**（teaser.png 329,446B + 3 SVG 14,639B）；无权重/checkpoint/数据/训练代码/scorer/PDF。

结论先行：driving VLA 推理花在数千 visual tokens 上；现有剪枝多在 decoder 内读 attention（已付 LM 层成本），或在接缝用固定规则但不迁移为训练 scorer。**SeamPrune** 在 vision-language **接缝** `H^(0)=Proj(ViT(I))`（decoder layer 1 之前）学打分：每 token **14 个无隐藏宽度统计**——layout（归一化 grid x/y、相对帧 t_rel、camera cam、序列位置 seq_rel、离图像中心距离）、redundancy（四邻域 mean cosine、同 camera/cell 其他帧 temporal cosine、8-NN 特征 cosine）、distinctiveness（camera 内标准化 norm、typicality 到 camera-mean 方向、top-3 scene PCA 坐标，4 次 subspace iteration、按三阶矩定号）；单相机单帧 layout 下 `t_rel/cam/temporal_cos` 为常数（正好 3 个退化）→ 训练时遮掉这 3 维的 **11-d masked 变体**用于单帧 nuScenes/Bench2Drive。Scorer 是 **3 层 MLP 14→128→128→1**（含 bias） = **18,561 参数**（74.2KB fp32；存储 checkpoint 22,534 参数/90KB，含不使用的 inert 56→64→5 budget head）。只在 ReCogDrive-8B 上训练一次：蒸馏 **decoder layer-12** prefill text-to-vision attention（视觉块后 text query、跨 head 平均、log 标准化）；ListNet ranking loss τ=1 + top-half binary λ=.5（中位数平移）；20 epochs、7,238 navtrain scenes（6,515/723）、seeds 0/1/2、CPU <20 min。测试时 **cut 前不跑任何 decoder 层/不读 attention**，保留 top `ceil(kN)`，固定 k=.5（budget head 训练塌缩到多数类故 inert）；只返回原始行的 index set，**strip compaction** 同步从 token embeddings/position ids/attention mask 删除同索引，保留 token 值不改；3-D mRoPE backbone 保留原 `(t,h,w)` 坐标（重建连续位置会掉 31.1pp）。零重训迁移：同 MLP+(μ,σ) 直接加载 2B InternVL（1536）/AutoVLA-3B Qwen2.5-VL（2048，同时 6→3 camera grid），无 adapter/目标前向；11-d masked 变体跑单帧 Bench2Drive CARLA；4B Qwen3-VL 游戏 VLA（mRoPE）无游戏数据加载 NAVSIM checkpoint。关键 caveat：**论文/README 主结果依赖的 18,561 参数 MLP/90KB scorer 并未随仓库发布**——仓库只有 training-free selectors（divprune/otprune/seam-adapted vlmpruner/stprune/random/none）+ 配对评测 harness + protocol；README “What is NOT included”、`inference/SEAM_HOOK.md`（“repository does not ship trained scorers”）、`protocol/REPRODUCIBILITY.md`（training code/distillation targets/scoring-head fitting/model weights/training caches/game frames/videos/metric caches/internal result ledgers 不发布）、`tools/check_release.py`（主动拒绝权重/训练脚本）均确认；因此主表 SeamPrune MLP 结果不能仅凭 repo 复现。结果（论文 HTML v1，**未实测**）：Table 1 selector 对比 SeamPrune 唯一 seam/no test-time attention/0 decoder layers/一个 90KB width-free scorer；Table 2 NAVSIM navtest 11,576 paired ΔPDMS：SeamPrune 14-d **−0.06@50%（CI[-0.33,+0.21]）/ −0.05@70%（CI[-0.36,+0.25]）**，2B −0.09、3B −0.62±.26（n=11,574），8B H20 latency **469.4/483.9ms（1.27×）@50% / 411.1/439.3ms（1.45×）@70%** vs vanilla 597.9/630.8ms（1.00×）；random −5.08/−10.34、uniform −4.21、FastV@L2 +0.07/−0.11（p95 916/1043ms，70% 0.79×更慢）、attention oracle +0.21/+0.06（2B −0.29，latency 473.1/483.4ms 1.26×、440.3/458.8ms 1.36×）、PruMerge −29.80、SparseVLM −2.15/−4.41；2B 70% SeamPrune/oracle −0.70/−0.71 oracle parity；prefill FLOPs .59×/.42×、KV .50×/.30×；Table 3 Bench2Drive 官方 evaluator 40 pre-registered routes paired：**SeamPrune（11-d，keep 50%）driving Δ +8.5 CI[-10.2,+27.1]、completion Δ +39.4 [+4.3,+74.6]、penalty Δ −0.05 [-0.23,+0.12]**；random +1.0/+33.9/−0.17、FastV@L2 +1.2/+7.2/+0.02；no-prune mean 12.7（NAVSIM agent 无 CARLA 适配）；绝对分低且 driving CI 含零；Table 4 三款 FPS 游戏 firing（50% keep，135 onset/170 quiet）：no pruning 83.0% [75.7,88.4]/false 0/170/p50 965ms；**driving 14-d 88.1% [81.6,92.6]**/false 1/170；11-d 88.1%/false 0/170/p50 831ms；random 67.4%；FastV@L2 39.3%/1710ms；game L7 teacher 29.6%；game-distilled 14-d 8.1%；5 场 5 分钟 CS2 平均 23 vs 18 kills/round，更平滑/更及时；保留 (t,h,w) 比重建位置 +31.1pp。局限：0.06 PDMS 非无损；2B 70% ~0.70 loss 是 oracle parity 非无损；“any driving VLA”是固定 token layout 结构性主张（仅验证宽度 1536–3584、两 LLM family）；单视图单帧恰好 3 维退化→11-d；长历史仅在 20 帧游戏 firing 任务验证；部分统计是 surround-view 先验，可能不迁移到 manipulation/navigation VLA；固定 k=.5、budget head 塌缩 inert（完美预算上界 +2.7 点@~31% compute）；游戏 scorer 对 stacked history 一次 global top-k；closed-loop 仅 40 条预注册路线/固定 seeds、NAVSIM agent 未适配模拟器、绝对分低且 driving CI 含零，simulator-adapted/真实部署未做；无 scorer 权重/训练代码/checkpoint、外部 ReCogDrive-VLM/planner checkpoints/NAVSIM/NAVSIM-v2/OpenScene/nuPlan/游戏数据未下载；无 CARLA0.9.16/B2D0.0.4 通用适配/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD。**S7/S5 VLA token 裁剪/配对评测协议 watchlist**，不是策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **SeamPrune: One Visual-Token Pruner for Any Driving VLA** |
| arXiv/状态 | **2612.25979v1**（2026-12-16；cs.CV 主类+cs.AI；comments Project page and code；无 journal ref；HTML 5 图/4 表；PDF 未下载；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Jiayan Deng、Zhengnan Deng、Peng Xu、Pei Long、Shaohua Wan；University of Electronic Science and Technology of China, China |
| 项目/代码 | 项目页 `https://yanyeoo.github.io/`（仅 arXiv/GitHub/LICENSE/reproducibility）；GitHub `Yanyeoo/SeamPrune` main commit `a2571934e101c9b4867c6c3523d7a8c6b01225c5`（2026-12-17；5 commits；0 releases；API 357KB；1 star/0 forks；**MIT LICENSE 1,244B** + 第三方不重分发说明；tree 34 entries/25 blobs/396,900B raw）；snapshot 6 根文件+`code/` 21 文件/52,815B（10 Python/690 行；4 MD；3 SH；1 TXT；1 .example；.gitignore+LICENSE）；排除 docs 4 图/SVG 344,085B；**无训练代码/18,561 参数 scorer/90KB checkpoint/权重/数据** |
| 方法/评测 | vision-language 接缝 14 维无宽度统计（layout/redundancy/distinctiveness；单帧 11-d）；18,561 参数 14→128→128→1 MLP（存储 22,534 参数/90KB 含 inert budget head）由 layer-12 attention 蒸馏（ListNet+binary）；strip compaction 保留 (t,h,w)；固定 k=.5；ReCogDrive-8B 训练→2B/AutoVLA-3B 零重训；NAVSIM 11,576 paired PDMS、nuScenes 2,044 开环、Bench2Drive 40 routes 闭环、三款 FPS 游戏 firing/CS2 |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **代码/协议**：`inference/seam_prune.py` `prune_tokens(tokens[N,C], keep_ratio=.5, selector=\"divprune\", seed=0)` 返回升序 long idx+kept；selectors `divprune_selector.py`（farthest-point cosine diversity）、`otprune_selector.py`（2-Wasserstein greedy Cholesky γ=.01）、`vlmpruner_selector.py`/`stprune_selector.py`（seam-adapted，STPRUNE_* env；stprune 明确写 paper 原法在 LLM 内、这里在 seam 单相机→6 pseudo-view）；`inference/SEAM_HOOK.md` 说明接缝位置、strip、3-D mRoPE (t,h,w)、repo 不发 trained scorers；`protocol/PAIRED_EVAL.md` arms np/dp50/ot50/vlm50/st50、paired 统计 diff/se/CI95、strip 契约、seam-adapted 标签、无 scorer；`protocol/REPRODUCIBILITY.md` 记录 backbone/迁移/外部 checkpoints/teacher/scorer/objective/epochs/seeds/caches/eval splits/H20 latency/配对统计/固定预算 + code/data availability（training code、distillation targets、scoring-head fitting、model weights、training caches、game frames、videos、metric caches、internal result ledgers 不发布；3-game/real-time drivers 不发布）；`eval/navsim/` 脚本需外部 ReCogDrive fork、ReCogDrive-VLM-{2B,8B}、ReCogDrive-{2B,8B}-RL planner checkpoints、metric cache、nuPlan maps v1.0、OpenScene sensor blobs；`requirements.txt` torch>=2.4/numpy>=1.26/pandas>=2.0/Pillow>=10.0。
- **结果表**：见上（Table 1/2/3/4 全部数值已核）；核心数字：NAVSIM 11,576 SeamPrune 50%/70% ΔPDMS −0.06/−0.05（CI 含零）、2B −0.09、3B −0.62、latency 469.4/483.9ms 1.27× 与 411.1/439.3ms 1.45×；random −5.08/−10.34；Bench2Drive 40 routes completion +39.4 CI[+4.3,+74.6]、driving +8.5 CI[-10.2,+27.1]、penalty −0.05；games 88.1% firing vs no-prune 83.0%/FastV 39.3%；5×5min CS2 23 vs 18 kills/round。
- **局限**：0.06 PDMS 非无损、2B 70% oracle parity ~0.70；fixed token layout/宽 1536–3584、单帧 3 维退化→11-d、长历史仅游戏 20 帧、surround-view 先验不保证迁移；k=.5 固定、budget head inert（完美预算 +2.7@~31% compute）；closed-loop 40 routes/zero-transfer agent/低绝对分/driving CI 含零；训练代码/scorer/权重大部分不发布；外部 checkpoints/数据未下载；无 CARLA0.9.16/B2D0.0.4 通用适配/fixed-rig6V/LiDAR/radar/S5/LEAD。

---

## 3. 代码/许可/边界

1. **发布状态/许可**：MIT LICENSE 1,244B 版权 2026 The SeamPrune authors + 附第三方 NAVSIM/ReCogDrive/ViZDoom/transformers/external game-VLA 不重分发说明；GitHub API Other/NOASSERTION；paper arXiv nonexclusive-distrib 1.0；0 releases；项目页无 checkpoint。**发布缺口**：README 顶部/摘要宣称 18,561 参数 MLP/90KB checkpoint+112B normalization metadata，但 repo 无 MLP 实现、无 `.pt/.ckpt/.safetensors`、无权重/训练代码；README/SEAM_HOOK/REPRODUCIBILITY/check_release 明确无 trained scorer/training artifacts；只发布 training-free selectors + paired-eval harness + 协议。
2. **CPU-only 审计（2026-12-17）**：10 Python AST（690 行）、3 SH `bash -n`、`tools/check_release.py` PASS（\"RELEASE CHECK OK: no training artefacts, weights, data or internal paths\"）通过；`test_seamprune_contract.py` 通过且 `cpu_check_output.txt` 与 stdout 完全一致；本地缺 torch，selectors import/tests/test_selectors/NAVSIM eval 未运行；无 GPU/NAVSIM/CARLA；无 `__pycache__`/`.pyc`。
3. **边界**：仅为 VLA 视觉 token 裁剪选择器/配对评测协议，不是驾驶策略；需外部 ReCogDrive/VLM/planner 权重、NAVSIM/NAVSIM-v2/OpenScene/nuPlan 数据、torch/H20 等，不能直接部署或用作教师。

---

## 4. 对 S7/S5 的判断

**S7/S5：VLA 视觉 token 接缝裁剪 / 配对评测协议 watchlist，不是部署候选/教师。**
- 可借鉴：接缝处无-decoder 前置打分、14/11 width-free 统计+layer-12 attention 蒸馏、strip compaction/3-D mRoPE 保留原坐标、零重训跨尺度/架构迁移、paired fixed-noise 协议/CI 规则/p95 延迟尾部、单帧 11-d 变体、closed-loop 配对 CARLA 协议、拒绝把随机/均匀或 pad 当等价基线。
- 不可直接用于 S7/S5：无 trained scorer/checkpoint/训练代码/权重；外部 ReCogDrive/VLM/planner checkpoints 与 NAVSIM/NAVSIM-v2/OpenScene/nuPlan 数据未下载；本地 torch 缺失未跑；固定 token layout/宽 1536–3584、k=.5 budget head inert；closed-loop 仅 40 routes 零迁移低绝对分；非 CARLA0.9.16/B2D0.0.4 通用闭环/fixed-rig6V+5 radar/LiDAR/S5/LEAD；不是策略/教师；**不改变 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_seamprune_contract.py` 已运行通过（CPU-only；无 GPU/NAVSIM/CARLA/权重/数据）：
- 快照 6 根文件 + `code/` 21 文件/52,815B；10 Python/690 行；无 `__pycache__`/`.pyc`/权重/checkpoint/图片/PDF/training code；`cpu_check_output.txt` 与测试 stdout 完全一致。
- 事实文件：`repos/ad_models/seamprune/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.25979v1（2026-12-16，cs.CV+cs.AI，Project page and code，HTML 5 图/4 表，paper arXiv nonexclusive-distrib 1.0，5 作者 UESTC）；GitHub Yanyeoo/SeamPrune commit a257193...（MIT 1,244B，5 commits，0 releases，25 blobs/396,900B，snapshot 21 文件/52,815B，10 Python/690 行）；10 AST/3 SH/check_release PASS；**无 18,561 参数 scorer/90KB checkpoint/训练代码**。
- 方法（seam 14/11-d 统计+MLP 蒸馏 layer-12、strip compaction、零重训迁移、single-frame 11-d、Bench2Drive paired protocol）、Tables 1–4 数值、局限与保守 watchlist 边界；未实测。

### 没证明

- selector/tests/NAVSIM/Bench2Drive/games 运行、Tables 1–4/Figures 复现、18,561 参数 MLP/90KB checkpoint、ReCogDrive-VLM/planner 权重、NAVSIM/NAVSIM-v2/OpenScene/nuPlan/游戏数据、torch/H20/CUDA、CARLA0.9.16/B2D0.0.4 通用适配/fixed-rig6V/S5/LEAD 迁移、真实驾驶安全/部署就绪；**未实测**。
