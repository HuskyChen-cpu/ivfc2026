# DualWM / Feature-Space Planning and Video Generation from a Single Diffusion Network（arXiv 2612.29191v1；CIIRC CTU Prague；DROID/REALM/RoboLab/real Franka；action-conditioned SVD/Ctrl-World video diffusion world model：同一网络首步去噪输出 DINOv2 feature forecast 供 CEM planning + damped-band DINO feedback 生成视频；offline action error 2.6→1.5 cm（ext-only→3-view）vs JEPA-WM 4.3 cm；closed-loop 3-view REALM 9/10 reach/4.3 cm closest/9/9 carry、both sim 16/20 reach/17/19 carry、real robot 24/36 subgoals/4/15 runs；video wrist PSNR 17.18 vs Base 17.14、FID 27.8 vs 28.8；42 页/44 表/13 图，paper CC BY 4.0；GitHub Jai2500/dualwm MIT commit 4007b3e3（snapshot root6+code/ 55 files/508,061B；HF 权重未下载/不可达）；S7/S5 feature-space planning/video world-model watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.29191v1**（提交 2026-12-17；cs.RO 主类+cs.CV+cs.LG；comments **42 pages (11 main + 31 supplementary), 13 figures, 44 tables. Project page: this https URL**；无 journal ref；HTML **44 表/13 图**（Tables 1–4 + S1–S40；Figures 1–3 + S1–S10）；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；4 作者 Jai Bardhan、Elizaveta Isianova、Josef Sivic、Vladimir Petrik（Czech Institute of Informatics, Robotics and Cybernetics (CIIRC), Czech Technical University in Prague；HTML 未打印个人邮箱）；项目页 **https://jaibardhan.com/dualwm/** HTTP 200；官方 GitHub **https://github.com/Jai2500/dualwm**（**MIT**，main commit **4007b3e34d8f5e9250ce35257fcff324fc7d2182**，2026-12-18T10:15:05Z，4 commits，0 releases/tags，0 stars/0 forks，API 180KB，created 2026-12-07，pushed 2026-12-18）；codeload tarball **55 files/508,061B**；snapshot **root 6 + code/ 55 files/508,061B**（41 Python/5,615 lines；docs DATA/EVAL_GENERATION/PLANNING；scripts train/generate/merge_ema/data/eval/plan；configs；environment.yml；pyproject.toml；requirements.txt；uv.lock 181,069B；tests/test_dino_head.py；LICENSE；THIRD_PARTY_NOTICES.md；排除 `.git` 元数据；无权重/数据/assets）；HF **https://huggingface.co/jaibrdhn/DualWM** 在 README 列出 `dualwm_3view_118k.safetensors`/`dualwm_exterior_118k.safetensors`，但 2026-12-19 网络不可达、未下载/未核验（Stable Video Diffusion 衍生权重，**Stability AI Community License**）。

结论先行：特征空间世界模型可预测 DINO 特征供 planner 对比 goal image，但不生成视频；视频扩散世界模型生成视频却需数十步去噪，难用于比较数千候选轨迹的 planner。**DualWM** 用**同一网络**同时做两件事：**首个去噪步**即由 past frames + candidate actions 预测 **DINOv2 特征（DINO forecast）**，planner 单步比较 goal image 特征即可用 **CEM（M=300, R=15）**优化动作且无需生成视频；生成视频时把 DINO forecast 作为额外输入通道反馈（**damped band feedback**，运行均值在 `σ∈[1,20]` 回灌；另有 every step/chain/forecast/none/oracle 变体）。Backbone：DROID 上训练的 **Ctrl-World** action-conditioned Stable Video Diffusion UNet（2 外部相机 + 1 wrist 相机）；每视角 192×320 → SVD latent 4×24×40，三视角沿高堆叠；window 6 历史帧（0.8–4.8 s 前）+ 当前帧 + 5 Hz 未来 4 帧（0.8 s chunk）；UNet 输入 `[noisy latent 4 | current-frame latent 4 | DINO features 768 | confidence 1] = 777` 通道。**DINO head** 读 4 个 decoder block 特征金字塔，预测每 latent cell 的 768-d DINOv2 特征 + confidence；外部相机 **copy gate** 在静态区域复制最新历史帧特征。训练每步两遍：第一遍无梯度、零反馈输入得到 head 估计，第二遍把它作为输入；loss = EDM loss + `0.05` × confidence-weighted cosine loss（对解码真实帧的 DINOv2 特征；`κ=1+exp(s)` 初始 2）；历史帧带真实 DINO 特征（DINO history）；**15%** 样本丢弃 pixel context 以学习仅靠 DINO 特征预测。训练从 DROID 80k step Ctrl-World EMA 权重起，再训 **38k steps、1 节点 8 GPU、global batch 32、H200 约 28 h**；仓库默认 `learning_rate=1e-5`、`train_batch_size=4`+grad accum、`max_train_steps=118000`、`ema_decay=0.9995`、`df_weight=0.05`、`pix_drop_prob=0.15`、`df_head_lr_mult=10`。评测：**DROID 72.3k** 训练 episodes（5 Hz），held-out 固定 windows：offline goal reaching（cloth 110 windows；other tasks 110 windows/55 episodes；JEPA lab 64 windows 仅 18 有 wrist；RoboInter 27 whole subtasks 6–18 action steps=1.6–4.8 s multi-chunk；CEM M=300/R=15，单步 0.27 s；动作误差 E 为规划与记录末端净运动在 x/y/z 的 L1 和）；closed-loop（**REALM/RoboLab** 各 2 场景，success flange/object 距目标 5 cm 内；每轮规划 3 步×0.53 s，执行第一步再重规划，最多 20 轮；**真实 Franka** 5 任务/90 runs）；video（256 held-out windows、10 chunk=8 s rollouts，PSNR/SSIM/LPIPS/FID/FVD）。对比 DINO-WM/JEPA-WM/V-JEPA 2-AC（retrained/released）及同模型 controls（Base/Base+DINO head/predictor-only）。结果（论文 HTML v1，**未实测**）：**Table 1** open-loop action error E（cm，cloth/other/lab/subtasks）：JEPA-WM 4.3±.6/5.6±.8/3.6/26.7±5.4；DINO-WM 6.1±.8/6.8±.6/4.2/40.0±6.1；**DualWM ext-only 2.6±.4/3.7±.5/2.9/11.1±2.2**；**3-view 1.5±.3/2.5±.4/–/12.3±4.1**（摘要 4.3→2.6 cm/1.5 cm）。**Table 2** closed-loop（REALM reach/closest/carry；RoboLab reach/carry；both-sim reach/carry；real robot subgoals/runs）：**DualWM 3-view 9/10、4.3 cm、9/9、7/10、8/10、16/20、17/19、24/36、4/15**；ext-only 8/10、3.9、6/9、8/10、8/10、16/20、14/19、22/35、1/15；baselines REALM reach 0/10、both-sim reach ≤3/20、carry ≤9/19、real runs 0–1/15；文本称 both simulators 16/20 & 17/19（baseline ≤3 & 9）、REALM closest 4.3 cm vs baseline ≥18.0 cm。**Table 3** video（10-chunk 8 s，256 windows，exterior/wrist；PSNR/SSIM/LPIPS/FID/FVD）：Base 22.38/.829/.082/9.1/22.9 与 wrist 17.14/.590/.314/28.8/94.9；**DualWM damped band 22.48/.830/.080/9.0/23.4 与 wrist 17.18/.592/.307/27.8/83.3**；no feedback wrist 16.96/.584/.315/30.1/96.7；every step wrist 16.64/.578/.321/27.5/87.4；oracle upper bound 24.92/.871/.054/7.4/18.6 与 wrist 23.17/.767/.141/19.7/57.7；文本称 9/10 列优于 Base、wrist 最明显；damped band 每列优于 no feedback 并在另 256 held-out windows 复现。**Table 4** controls（offline E cm 0.8s/subtasks；REALM reach/carry）：Base one-step latents 2.2/20.8/–/3/9；Base+DINO head 1.5/9.6/4/10/7/9；predictor-only 2.3/11.5/9/10/9/9；DualWM 1.5/12.3/9/10/9/9；文本称 Base+DINO head offline 相同但 closed-loop 6 vs 16 of 20（p=.004），predictor-only reach/carry 与 DualWM 持平。边界：planner 需同场景 goal image，多数测试以把 arm 带到该图像所示位姿为通过；仅机器人 manipulation/DROID/REALM/RoboLab/Franka；无 AD/CARLA/0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；HF 权重不可达/未下载/未核验（Stability AI Community License）；无 GPU/torch/DROID 运行；**未实测**。**S7/S5 单网络 feature-space planning + video generation/首步 DINO forecast/ damped-band feedback / latent CEM watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DualWM: Feature-Space Planning and Video Generation from a Single Diffusion Network** |
| arXiv/状态 | **2612.29191v1**（2026-12-17；cs.RO 主类+cs.CV+cs.LG；comments 42 页/13 图/44 表 + project page；HTML **44 表/13 图**；PDF 未下载；paper **CC BY 4.0**） |
| 作者/单位 | Jai Bardhan、Elizaveta Isianova、Josef Sivic、Vladimir Petrik — CIIRC, Czech Technical University in Prague；HTML 未印邮箱 |
| 项目/代码/许可 | 项目页 `https://jaibardhan.com/dualwm/` HTTP 200；GitHub **Jai2500/dualwm** **MIT** commit `4007b3e34d8f5e9250ce35257fcff324fc7d2182`；snapshot root 6 + code/ 55 files/508,061B；HF `jaibrdhn/DualWM` 列出但网络不可达未下载/未核验（Stability AI Community License）；paper CC BY 4.0；third-party Ctrl-World MIT/diffusers Apache-2.0/SVD Stability AI/CLIP MIT/DINOv2 Apache-2.0/DROID CC BY 4.0 |
| 方法/评测 | action-conditioned SVD/Ctrl-World WM；首步 DINOv2 forecast + CEM planning；damped band DINO feedback；DROID/REALM/RoboLab/real Franka；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Backbone**：Ctrl-World SVD UNet；DROID 2 外部 + 1 wrist 视角；192×320；6 历史帧+当前+4 未来帧 @5Hz；777 输入通道；DINO pyramid head + copy gate；两遍训练；EDM + 0.05 confidence cosine loss；15% pixel drop。
- **Planning/Generation**：首步去噪输出 DINO forecast；CEM M=300/R=15；0.27 s 开环动作步；closed-loop 3×0.53 s 步；damped band feedback（σ∈[1,20]）；50 Euler steps from σ=700。
- **Results**：见上 Table 1–4；核心：offline E 2.6→1.5 cm（ext→3-view）vs JEPA-WM 4.3 cm；closed-loop 3-view REALM reach 9/10、closest 4.3 cm、carry 9/9；both sim 16/20 reach、17/19 carry；real robot 24/36 subgoals、4/15 runs；video wrist PSNR 17.18 vs Base 17.14、FID 27.8 vs 28.8。
- **局限**：planner 需同场景 goal image，多数测试为把 arm 带到 goal pose；仅机器人 manipulation；HF 权重未核验；无 GPU/torch/DROID 运行；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo `Jai2500/dualwm` MIT commit `4007b3e34d8f5e9250ce35257fcff324fc7d2182`；snapshot root 6 + code/ 55 files/508,061B；无权重/数据/assets；HF 不可达未下载。
2. **许可**：paper **CC BY 4.0**；repo **MIT**（LICENSE 1,075B）；HF checkpoints **Stability AI Community License**（未下载）；THIRD_PARTY_NOTICES 列 Ctrl-World MIT、diffusers Apache-2.0、DINOv2 Apache-2.0、CLIP MIT、DROID CC BY 4.0。
3. **CPU-only 审计（2026-12-19）**：41/41 Python AST OK（5,615 lines）；YAML/TOML/requirements parsed；`bash -n` OK；`dualwm.config`/`dualwm.planning.actions` import + smoke OK（默认值/动作函数）；`tests/test_dino_head.py` 未运行（缺 torch）；本地 numpy/scipy/PIL/yaml/tomli/pytest 有，torch/torchvision/diffusers/transformers/timm/einops/accelerate/safetensors 缺；无 HF/DROID/GPU/CUDA/CARLA 运行；无 caches；`test_dualwm_contract.py` 通过。
4. **边界**：仅机器人 manipulation 世界模型；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：单网络 feature-space planning + video generation、首步 DINO forecast、copy gate、damped-band feedback 与 latent CEM watchlist；不是策略/教师。**
- 可借鉴：同权重同时做低成本 feature-space planning 和高保真视频生成；首步去噪得到 DINOv2 forecast；damped band 反馈；多 chunk DINO-space rollout；copy gate 利用静态区域；Base+DINO head vs predictor-only 控制，说明 entire network 训练在 forecast 上对 closed-loop 精度重要。
- 不可直接用于 S7/S5：仅 DROID/Franka manipulation（动作 7-D 末端位姿，非转向/油门）；需 goal image/大规模 DROID 数据和 8 GPU/H200 训练；HF 权重未下载/未核验（Stability AI 许可）；无 CARLA/固定 rig 6V/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_dualwm_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`）+ **code/ 55 files/508,061B**；无 `__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、代码审计、HF 未核验、未实测、S7/S5 路线断言通过。
