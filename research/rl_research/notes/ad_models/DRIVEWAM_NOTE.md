# DriveWAM：视频扩散先验 WAM；单前视 256×448，NAVSIM PDMS 90.1 / PhysicalAI 4s ADE-FDE 0.83/2.47；表 2 为 Full-cache 非 SelectiveKV

更新：2026-12-15  
来源：arXiv **2605.28544v1**（2026-05-27；PDF footer Preprint；arXiv metadata 无 venue；paper license **arXiv nonexclusive-distrib 1.0**）、论文 PDF、GitHub `chenshi3/DriveWAM` commit `3adfdf1e` 代码/配置/脚本 snapshot（Apache-2.0；README/repo description 称 **NeurIPS 2026** accepted）。只读/CPU；**HF 权重与 PhysicalAI 数据未访问/未核验/未下载，未跑 GPU/CARLA/模型**。  
结论先行：DriveWAM 把预训练视频扩散 transformer（**Wan2.2-TI2V-5B**，由 LingBot-VA base 初始化）改成**自回归 video-action policy**：视频 VAE latent 与归一化 ego 动作 chunk 组成统一时序 token 序列，联合 flow-matching 训练；先采样未来视频 latent，再由 action MLP 以生成未来 latent 为条件输出动作（inverse-dynamics readout）。高层语义由**冻结 Qwen3-VL-8B** 生成 chunk 级 scene-evolving guidance，经时间局部化 cross-attention 注入；长时域用 **Selective KV memory**（推理期、免训练、video/action 双池 relevance-redundancy 保留/淘汰）。输入是**单前视相机 256×448**，无 6V/LiDAR；评测为 NAVSIM 开环 PDM 和 PhysicalAI-AV 1,000-clip 开环 ADE/FDE。论文报告 NAVSIM v1 **PDMS 90.1**（NC98.3/DAC98.1/TTC95.2/C100/EP84.3，单前视）；PhysicalAI 1k test **ADE@3s 0.47/FDE@3s 1.35、ADE@4s 0.83/FDE@4s 2.47**（5B+8B）；48×H20 训练；单 H20 每 chunk 125ms VLM+372ms video+765ms action（10 步）≈1262ms（5 步 action 约 871ms）。代码审计：NAVSIM eval 输入因果（只编码当前帧、动作条件为 0、未来动作值不参与），但 **PhysicalAI eval 用 GT video/action 更新 KV cache 并在每 chunk 重置到 GT 位置，输出 full-clip ADE + chunk-end FDE，不是论文 3s/4s 分开指标**；**论文 Table 2 的 0.83/2.47 等于 Table 5 Full-cache 行，SelectiveKV 为 0.89/2.52**（略差但显存/FLOPs 降约 12×）；NAVSIM eval 不跑 Qwen3-VL；README `--checkpoint-path` 与 argparse `--checkpoint` 不一致、`requirements-navsim.txt` 缺失、flash-attn 为 import-time 硬依赖。无 CARLA/B2D agent、无 6V/fixed-rig、无 work-zone；只进视频-动作联合 flow + VLM chunk 引导 + KV 压缩方法 watchlist，非 S7 可部署候选。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveWAM: Video Generative Priors Enable Scalable World-Action Modeling for Autonomous Driving** |
| arXiv/状态 | **2605.28544v1**（Submitted 2026-05-27；17 页；cs.CV）；PDF footer **Preprint**；arXiv metadata **未声明 venue**；README/repo description 称 **NeurIPS 2026** accepted（news 2026-09-25）；paper license **arXiv nonexclusive-distrib 1.0** |
| 作者/单位 | Chen Shi*, Jinrui Xu*, Shaoshuai Shi, Kehua Sheng, Bo Zhang, Li Jiang†；香港中文大学（深圳）、Voyager Research, Didi Chuxing（部分工作为在 Voyager 实习完成） |
| 代码/许可 | repo `chenshi3/DriveWAM` root **Apache-2.0**（`LICENSE.txt`），commit `3adfdf1ea162f3fc0bca4cbf00d7feeb75268e40`（2026-12-09 “Update README news”），2,013 KB / 76 stars / 1 fork / 0 open issues / 128 blobs；默认分支 `main` |
| 发布范围 | 训练代码（NAVSIM + PhysicalAI）、NAVSIM rollout/PDM eval、PhysicalAI rollout/eval、`eval_selective_kv.py`、Qwen3-VL prompt 预处理/场景筛选/子采样脚本、bundled NavSIM eval/metric-caching tree、预生成 `prompts_test_sample_1k.json` + `test_sample_1k.csv`；weights 不在 git |
| 权重点 | README 称 HF `chenchenshi/DriveWAM`（model + dataset）；训练/eval 还需本地 `lingbot-va/lingbot-va-base`（Wan2.2-TI2V-5B 的 VAE/tokenizer/UMT5 text encoder）；sceneevolving guidance 预处理需 Qwen3-VL-8B/vLLM；本环境 HF API 超时，**均未访问/未核验/未下载**，权重/数据许可未核 |

---

## 2. 方法

- **视频 backbone**：**Wan2.2-TI2V-5B** video diffusion transformer，由 **LingBot-VA base**（配置字符串 `lingbot-va/lingbot-va-base`）初始化；论文/README 称微调整个 video transformer + 新增 action/ego-state 模块。
- **统一 video-action 序列**：
  - 观测 video chunk 经预训练 VAE 编码为 latent `z_k`；ego action chunk 为 ego-frame 归一化 `(dx,dy,dheading)` 增量，经 MLP 编码为 action tokens `u_k`；统一时间顺序进入同一 transformer。
  - **joint flow matching**：`L = E[ ||v̂_video − v_video||² + β_a ||v̂_action − v_action||² ]`，`β_a=1.0`；视频项保留预训练时空先验，动作项学习 ego motion。
  - **未来视频 → 动作**：先 flow 采样未来视频 latent `ẑ_{k+1}`（训练用 clean future latent，inference 用生成 latent），action decoder MLP 以生成 latent 为条件解码动作 chunk，实现 inverse-dynamics readout；用 noisy-history augmentation 降低 train-test mismatch。
- **Scene-evolving guidance**：冻结 **Qwen3-VL-8B** 在每个决策 chunk 只接收**因果可得**的上下文（最新观测前视帧、近期 ego motion、route command），输出约两句话的 chunk 级语义 guidance `g_k`；通过**时间局部化 cross-attention** 注入目标 chunk 的 video/action token，防止 attend 到其他/future chunk 的 guidance。训练时 precompute/cache guidance；PhysicalAI eval 用预生成 per-chunk prompts JSON（1000 clips：996 个 chunks 0..4，4 个 chunks 0..3）。
- **PhysicalAI 数据整理**：PhysicalAI-Autonomous-Vehicles（约 1,700h；306,152 条 20s clips；153,625 train / 90,928 val / 61,599 test）。用冻结 Qwen3-VL-8B 对每条 clip 抽 20 帧打四类标签/interest score，取 interest≥2.0 高分 clip + 50% 低分 clip 构造 100k 训练子集；测试从 test split 按 rare-tag / high-interest / common 平衡选 1,000 clips。
- **Selective KV memory**：推理期、免训练的 modality-aware video/action 双 KV 池；池满时按 `Score(j)=λ·Relevance(j) − (1−λ)·Redundancy(j)`（relevance 为当前 query 对 token 的 max-pooled attention，redundancy 为 token 与池内其它 key 的平均相似度）淘汰最低分 token，λ=0.07，video/action 容量 448/160 tokens，first-frame anchor pin；实现为独立 `eval_selective_kv.py`，替代默认 LRU cache（默认 `eval.py` 使用标准 cache/window）。
- **训练设置**：AdamW β=(0.9,0.95)，wd 0.1，lr 1e-5，warmup 10，per-device batch 1，bf16，256×448，SNR shift video/action=5.0/1.0；论文称 **48×NVIDIA H20**。NAVSIM config `num_steps=100000`，lr 在 50k/70k/90k 各乘 0.5；PhysicalAI config `num_steps=50000`；README 超参表写 50k（与 NAVSIM config/论文 100k 不一致），news 称修复 batch-size bug 后 **8×H20 batch=6 跑 100k steps 达 89.9 PDMS**。
- **输入/输出**：NAVSIM 当前帧前视 `cam_f0` 缩放到 256×448（缓存 current+10 future frames，训练用 future image indices [1,3,5,7] 做视频监督）；PhysicalAI 1Hz video frames、10Hz egomotion/action；输出 NAVSIM 8 个增量步（4s，0.5s）积分为 8 waypoint；PhysicalAI 为 40-step（4s）动作 chunk。无 LiDAR/radar。
- **推理**：Euler ODE 3 video steps（τ 1→0.6）+ 10 action steps（τ 1→0）；论文 Table 6 单 H20：Qwen3-VL 125ms + video 372ms + action 765ms ≈1262ms/chunk（5-step action 374ms ≈871ms，ADE/FDE 0.84/2.45 vs 0.83/2.47）；**未报告 VRAM**；released eval 使用预生成 prompts，不执行 Qwen3-VL 在线推理。

---

## 3. 结果（论文/发布文档报告，未本地复现）

| 项 | 结果 |
|---|---|
| NAVSIM v1 PDMS（单前视，256×448） | **90.1**（NC 98.3 / DAC 98.1 / TTC 95.2 / Comfort 100 / EP 84.3；5B+8B 参数口径） |
| PhysicalAI 1k curated test | **ADE@3s 0.47 / FDE@3s 1.35；ADE@4s 0.83 / FDE@4s 2.47**（5B+8B）；对照 VaVAM released ckpt 3s-only 2.31/4.32（1.3B）、Alpamayo-1.5 10B 0.80/2.31@3s、1.44/4.18@4s |
| 数据 scaling（ADE@4s/FDE@4s） | 4k no-SE 1.21/3.65 → SE 1.01/2.95；20k no-SE 0.95/2.94 → SE 0.94/2.65；100k no-SE 0.92/2.75 → SE **0.83/2.47** |
| 视频先验消融（ADE@4s/FDE@4s） | 无预训练 init 1.10/3.26；预训练但去掉 video supervision 1.23/3.79；预训练+video sup **0.83/2.47** |
| KV memory 消融（20s clips，300s profile） | Full **0.83/2.47**，3.07GB，17.37 GFLOPs；FIFO 1.40/3.47，0.25GB，1.05 GFLOPs；Selective **0.89/2.52**，0.25GB，1.44 GFLOPs（~12×显存/FLOPs下降） |
| 单 H20 per-chunk 延迟（论文 Table 6） | Qwen3-VL 125ms + video 372ms + action 765ms（10 步）；5-step action 374ms，总 ~871ms；ADE/FDE 0.84/2.45（5-step） |
| 参数量/显存 | Table 2 写 5B + 8B；**VRAM/本地延迟未报告/未实测** |

---

## 4. 代码级契约/发现

1. **NAVSIM eval 输入因果、无未来泄漏**：`NavSimEpisodeDataset.__getitem__` 确实把 current+future 帧缓存并选出 `[0,2,4,6,8]`（供训练视频监督）；但 `src/navsim/eval.py` `predict()` 只取 `images = batch["images"][:1]`，再只编码 `images[:, :1]`（当前帧）得到 `first_frame_latent`；动作条件为 `zeros_like(batch["actions"][:1,:,0:1])`，`future_action_mask` 只取 GT mask 的 shape/bool；未来视频 latent 与 action chunk 从噪声/当前 ego status/history/command 生成；`num_future_latents=(images.shape[1]-1)//4` 只用 T=5 的 shape 推导出 1 个 future latent，未来图像/动作值不进入模型。无 LiDAR（`cam_f0=True, lidar_pc=False`）。
2. **PhysicalAI eval 是 GT-update teacher-forced rollout，不是自由闭环/不是 3s/4s 分开指标**：`PhysicalAITestDataset` 从 0 开始跑完整约 20s clip，动态计算 `num_future_chunks`；`predict_autoregressive` 每步先预测 1 个 video latent + 1 个 action chunk，然后**把 GT video latent 和 GT action chunk 注册进 KV cache** 再预测下一步；`actions_to_trajectory_with_reset` 在每个 chunk 边界把预测起点重置为 GT 累积位置（docstring 明说防止跨 chunk 误差积累）；`compute_ade_fde` 返回 **full-clip 平均 L2 作为 ADE、每个 chunk 末步 L2 均值作为 FDE**，不是论文 Table 2 的 ADE@3s/FDE@3s/ADE@4s/FDE@4s 两档口径。另 `_gt_ego_cond` 取 `gt_ego_vel_acc[:, :frame_idx]`（截止当前 chunk 的 GT 历史，本身因果但为特权 GT state）。
3. **论文 Table 2 0.83/2.47 = Full-cache 行，不是 SelectiveKV**：Table 5 Full 0.83/2.47、Selective 0.89/2.52；README 说明 `eval_selective_kv.py` 才把默认 LRU eviction 替换成 SelectiveKV（λ=0.07、kernel 7、默认 `--selective-kv`），主 `eval.py` 用标准 cache/window（`attn_window` NavSIM=30、PhysicalAI=24），`eval_selective_kv.py` 为 2026-12-09 commit 新增。
4. **NAVSIM eval 不用 Qwen3-VL**：`NavSimEvaluator` 没有 Qwen/VLM 代码；dataset 用 `command_prompts` 四个固定模板（left/straight/right/unknown）经 Wan base 的 UMT5 text encoder 编码；PhysicalAI eval 从 `prompts_test_sample_1k.json` 按 chunk（chunk 0 为空条件，后续 chunk 用预生成 guidance）读取 prompts，`src/physicalai/vlm_preprocess/` 才调用 Qwen3-VL/vLLM 离线生成。
5. **README/CLI/依赖不一致**：
   - README NavSIM/PhysicalAI eval 示例用 `--checkpoint-path`，但 `src/navsim/eval.py` 和 `src/physicalai/eval.py` 的 argparse 只定义 `--checkpoint`（SelectiveKV README 示例用 `--checkpoint` 正确）→ 按 README 复制会直接 unrecognized argument；
   - README 指示 `pip install -r requirements-navsim.txt`，但 repo tree **不存在该文件**（NavSIM 依赖写在 `environment.yml` 的 optional 列表）；
   - PhysicalAI eval 默认 `--clip-prompts-path="DriveWAM/src/physicalai/eval_data/prompts_test_sample_1k.json"`、`--clip-ids-csv="DriveWAM/src/physicalai/eval_data/test_sample_1k.csv"` 硬编码 `DriveWAM/` 前缀，且 README 主 PhysicalAI eval 命令未传这两个参数；
   - `environment.yml` 注释 “Install Flash Attention (optional…)”，但 `src/modules/model.py` 顶层 `try: from flash_attn_interface import flash_attn_func except: from flash_attn import flash_attn_func`，无 flash-attn 时 import 直接失败；eval worker 硬编码 `attn_mode="flashattn"`；README 固定 `flash-attn==2.8.3`、`torch==2.9.0`/`torchvision==0.24.0` cu126、Python 3.10。
6. **GPU/环境硬编码**：eval `_worker_fn` `device=f"cuda:{rank}"`，`estimate/evaluate` 检查 `torch.cuda.device_count()`，默认 `--num-gpus 8`，`mp.spawn`；无 CPU 路径；每 worker 载入 bf16 5B transformer + VAE + UMT5 text encoder；3090 24GB 单卡显存/延迟未测。S7 三套现有 env（torch1.13/2.0.1）与 torch2.9.0+cu126/flash-attn2.8.3 完全不同。
7. **Checkpoint/base 加载**：`WanTransformer3DNavSimModel.from_pretrained` / PhysicalAI 版本使用 `output_loading_info=True`，对缺失的新模块（ego MLP/command embed/attn3/norm4）做默认初始化，并把 missing/unexpected keys 存到 `model._missing_keys/_unexpected_keys`，eval 路径中无 strict 报错或打印；eval 从 `<checkpoint>/transformer` 读 transformer checkpoint，但 VAE/tokenizer/text_encoder 从本地 `config.wan22_pretrained_model_name_or_path`（`lingbot-va/lingbot-va-base` 拼接 `/vae` 等）读取，因此**即使只做 eval 也必须另有 LingBot-VA base 目录权重**；HF `chenchenshi/DriveWAM` 与 base/Qwen3-VL 均未核验/未下载。
8. **数据/许可**：根 Apache-2.0；paper arXiv nonexclusive；weights（HF `chenchenshi/DriveWAM`、LingBot-VA/Wan2.2、Qwen3-VL）与 PhysicalAI-AV 数据集（需 HF 接受许可 + `physical_ai_av` devkit Python≥3.11）license 未核；NAVSIM/OpenScene/nuPlan 各自单独许可。
9. **无 CARLA/B2D/6V/work-zone**：repo 只有 NAVSIM（nuPlan/OpenScene 派生）和 PhysicalAI-AV 开环代码；无 CARLA/Leaderboard/B2D agent、无 6 相机/fixed-rig 标定接口、无 LiDAR/radar、无 work-zone/S5 评测。

---

## 5. 对 S7/S5 的判断

**S7：方法 watchlist，不是可部署候选。**

- 单前视相机 256×448 + 5B 视频 DiT + 8B 冻结 VLM 口径；非 S7 fixed-rig 6V/10Hz，无 LiDAR/radar；
- eval 硬编码 CUDA + flash-attn（import-time 依赖）+ 默认 8 GPU；torch2.9.0/cu126/Python3.10 独立环境；H20 单卡约 0.87–1.26s/chunk（未含实际 3090 测量），VRAM 未报告；
- 仅 NAVSIM 与 PhysicalAI-AV 开环；PhysicalAI eval 用 GT 视频/动作 KV 更新与 chunk GT 重置，不是自由闭环；无 CARLA/B2D agent，不能产生闭环 DS/SR；
- 可借鉴方法：**视频扩散先验→自回归 video-action flow**、**future latent→inverse-dynamics action decoder**、**冻结 VLM chunk-level guidance 时间局部化 cross-attention**、**modality-aware KV relevance-redundancy 压缩**；不替代 AlignDrive/SparseDriveV2/HiP-AD。

**S5：无关系。**

- 无 work-zone/S5 评测、无 CARLA 控制/教师接口；不改变 LEAD/CaRL 教师路线。

---

## 6. CPU-only 校验

`test_drivewam_contract.py` 已运行通过（读 snapshot + 论文/预生成 prompts JSON，CPU only，无 torch 模型 import/权重/GPU）：

```text
OK: DriveWAM paper/code/license/contract check (CPU only).
  arXiv 2605.28544v1 (paper nonexclusive; README claims NeurIPS 2026); repo Apache-2.0 commit 3adfdf1e
  5B Wan2.2-TI2V/LingBot-VA + 8B Qwen3-VL guidance + selective KV; single front 256x448; NAVSIM PDMS 90.1
  PhysicalAI 1k: ADE/FDE 0.47/1.35@3s, 0.83/2.47@4s; Table 2 equals full-cache, SelectiveKV 0.89/2.52
  NAVSIM eval causal (current frame/zeros cond); PhysicalAI eval GT updates + chunk resets; README CLI/missing req/flash-attn import bug; weights unverified
```

事实文件：`repos/ad_models/drivewam/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,LICENSE.txt,environment.yml,scripts/,src/,navsim/}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2605.28544v1 摘要/17 页/2026-05-27/arXiv nonexclusive、作者/单位、README 称 NeurIPS 2026；repo commit `3adfdf1e`、Apache-2.0、2,013KB/76 stars/128 blobs、发布范围；
- 方法：Wan2.2-TI2V-5B + LingBot-VA base + joint video-action flow + Qwen3-VL chunk guidance + SelectiveKV；单前视 256×448；NAVSIM 90.1 及子指标；PhysicalAI 1k ADE/FDE 0.47/1.35@3s、0.83/2.47@4s；scaling/消融/Table 5 Full vs Selective；
- 代码契约：NAVSIM eval 当前帧 only、action 条件 zeros、未来值不参与；NAVSIM eval 不走 Qwen3-VL；PhysicalAI eval GT-update + chunk reset + full-clip ADE/chunk-end FDE；主 eval.py 非 SelectiveKV；README CLI `--checkpoint-path` vs parser `--checkpoint`；`requirements-navsim.txt` 缺失；flash-attn import-time 依赖；default 8 GPU CUDA；from_pretrained 非 strict；base 权重本地依赖；
- 未下载权重/数据、未跑模型/GPU/CARLA。

### 没证明

- HF `chenchenshi/DriveWAM` / LingBot-VA base / Qwen3-VL 权重可访问性、size/hash/license，PhysicalAI-AV 数据许可/下载；
- 本地推理延迟/VRAM（含 3090）、模型数值复现、PhysicalAI 3s/4s 指标按论文口径重算；
- 6V/fixed-rig/CARLA/B2D/work-zone 适配能力。

---

## 8. 参考

- <https://arxiv.org/abs/2605.28544>
- <https://github.com/chenshi3/DriveWAM>（commit `3adfdf1e`）
- `repos/ad_models/drivewam/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_drivewam_contract.py`
