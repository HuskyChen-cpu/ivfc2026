# DriveVLA-W0：ICLR 2026 世界模型 VLA，单前视 256×144，NAVSIM PDMS 88.4/90.2/93.0，代码部分发布且根 LICENSE 缺失

更新：2026-12-15  
来源：arXiv **2510.12796v2**（2025-12-18）、论文 PDF、GitHub `BraveGroup/DriveVLA-W0` commit `a55766ce` 代码/config snapshot。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：DriveVLA-W0 用**未来图像预测作为 dense 训练监督**补充稀疏动作监督，支持两种 VLA 范式：Emu3 8B + AR world model（VQ）与 Qwen2.5-VL 7B + latent diffusion world model（ViT），并用 **500M MoE action expert**（query / AR / flow-matching 三头）降低推理延迟。NAVSIM v1 单前视报告 **PDMS 88.4（query）/ 90.2（query+anchors）/ 93.0（AR best-of-6）/ 87.2（flow matching）**，NAVSIM v2 EPDMS **86.1**；H200 上 query MoE 74.3ms（基线 117.8ms 的 63.1%）。但代码仓库**只发布了 reviewed 部分、根目录没有 LICENSE**、`train/` 目录缺失、README quick start 只列 flow-matching 87.2 checkpoint，HF 权重/许可未核；且是单前视 256×144、非 6V、无 CARLA/B2D。当前仅作 S7/S5 世界模型训练与 action-expert 架构参考。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveVLA-W0: World Models Amplify Data Scaling Law in Autonomous Driving** |
| arXiv | **2510.12796v2**（2025-12-18，cs.CV） |
| 会议 | **ICLR 2026** |
| 作者 | Yingyan Li, Shuyao Shang, Weisong Liu, Bing Zhan, Haochen Wang, Yuqi Wang, Yuntao Chen, Xiaoman Wang, Yasong An, Chufeng Tang, Lu Hou, Lue Fan, Zhaoxiang Zhang |
| 单位 | 中科院自动化所 NLPR；引望智能技术有限公司 |
| 论文 license | arXiv **CC BY 4.0** |
| 代码 | <https://github.com/BraveGroup/DriveVLA-W0>；commit `a55766ce46ee55d9035b93816e57b8d933166482`（2026-02-11），约 40MB；**仅 reviewed 部分**（README: "Due to company policy, only the reviewed part of our codebase is available."） |
| 代码 license | **根目录无 LICENSE**（GitHub API license `null`）；内嵌 `reference/Emu3`、`reference/Qwen2.5-VL`、`reference/transformers`、`inference/navsim/navsim` 为 Apache-2.0 |
| 权重 | README 链接 <https://huggingface.co/liyingyan/DriveVLA-W0>；quick start 列 `Emu3_Flow_Matching_Action_Expert_PDMS_87.2` 与 `navsim_emu_vla_256_144_test_pre_1s.pkl`；**未下载/未核** |

---

## 2. 方法

- **问题**：VLA 参数量大但动作监督稀疏（supervision deficit）。
- **世界模型监督**：
  - DriveVLA-W0 (VQ)：**Emu3 8B** VLM + 自回归 world model，预测离散 visual tokens；
  - DriveVLA-W0 (ViT)：**Qwen2.5-VL 7B** + latent diffusion world model，预测未来帧；训练联合动作损失 + 世界模型损失；
  - 推理时**不生成未来图像**（只做 action inference；图像生成仅可视化/反事实分析）。
- **MoE Action Expert**：**500M** transformer，与 VLA expert 做 joint attention，并 prefill previous-action features；三种 action head：
  - **query-based**：可学习 action queries + MLP 直接回归，单次 forward；
  - **autoregressive**：动作 token 自回归生成，FAST detokenizer 转连续轨迹；
  - **flow matching**：连续向量场 ODE 去噪（10 步）。
- **训练**：NAVSIM ~100k frames（约 103k），NuPlan pretrain 8k steps + NAVSIM finetune 4k steps，256×144 输入；8×L20 40GB，约 16h，global batch 48，bf16。

---

## 3. 输入/输出契约（从代码 snapshot 核对）

| 项 | 事实 |
|---|---|
| 相机 | **单前视 RGB 1×Cam**，256×144（README/权重名 `256_144`；论文实现细节） |
| 帧 | `frames: 1`；`pre_action_frames: 3`；`cur_frame_idx: 3` |
| 动作/输出 | `action_frames: 8`，`action_dim: 3` → **8×3** 归一化 waypoint/action；`model.sample_actions(..., action_frames, action_dim)`；query 直接回归、flow 采样、AR 用 FAST decode |
| 归一化 | `norm_stats.libero` 的 `q01`/`q99` 均 3 维；脚本 `0.5*(x+1)*(q99-q01)+q01` 反归一化 |
| tokenizer | 需要外部 `physical-intelligence/fast` / `action_tokenizer` 路径 |
| 测试数据 | 需要外部预处理 pkl `navsim_emu_vla_256_144_test_pre_1s.pkl`；仓库不提供 |
| 运行环境 | requirements: `transformers==4.44.0`, `flash-attn==2.5.7`, `tiktoken==0.6.0`, pillow, gradio；Python 3.10 + CUDA 12.4/12.8；`inference/vla/config.py` 把 `reference/Emu3` 加入 `sys.path`（Emu3 包已 vendored，非缺失） |
| 脚本 | quick-start 脚本用 `torchrun --nproc_per_node=8`；默认路径是作者内部 `/mnt/vdb1/...`、`/mnt/nvme0n1p1/...`，可用 env/config 覆盖 |
| 坐标/符号 | 未验证；NAVSIM 轨迹坐标转 S7 `[forward,lateral] +y右` 需要单独检查 |

---

## 4. 结果

### NAVSIM

| 配置 | 结果 |
|---|---|
| NAVSIM v1 query-based (1×Cam) | **PDMS 88.4**（NC 98.7 / DAC 96.2 / TTC 95.5 / C 100.0 / EP 82.2） |
| NAVSIM v1 query+anchors | **PDMS 90.2** |
| NAVSIM v1 AR + best-of-6 | **PDMS 93.0** |
| NAVSIM v1 flow matching | **PDMS 87.2**（NC 98.4 / DAC 95.3 / TTC 95.2 / EP 80.9） |
| NAVSIM v2 | **EPDMS 86.1** |

### 延迟（H200，论文）

| 配置 | 延迟 | 备注 |
|---|---:|---|
| Baseline DriveVLA-W0（无 MoE） | 117.8 ms | PDMS 85.6 |
| + query-based MoE（500M） | **74.3 ms** | PDMS 88.4，基线的 **63.1%** |
| + flow matching MoE | ~145 ms | 10 denoising steps |
| + AR MoE（NAVSIM 平均 5.6 tokens） | ~95 ms | in-house 17.8 tokens 时 170ms（baseline 240ms） |
| MoE 三头 NAVSIM PDMS | query 88.4 / flow 87.2 / AR 85.3 | 大 70M 数据上 AR 反超（query 1.1248 ADE / flow 1.0362 / AR 1.0069） |

- 70M in-house scaling：VQ baseline ADE 1.4829 → +WM **1.0563**；collision 4.88% → 3.92%；ViT collision 3.59% → 3.02%。

---

## 5. 代码/许可级发现

测试 `test_drivevlaw0_contract.py`（CPU-only）读取 snapshot 验证：

- **根 LICENSE 缺失**：`repo_audit.json` 显示 `root_license_file=false`、GitHub API `license=None`；仅 vendor 的 Emu3/Qwen2.5-VL/transformers/NAVSIM 带 Apache-2.0；**实际复用前必须向上游澄清**；
- **代码部分发布**：README 明确 only reviewed part；tree 中没有 `train/` 目录，但 `config.py` 的 `get_project_root()` 以 `train/`+`reference/` 为标记（找不到时回退 `DRIVEVLA_ROOT` 或父目录），且实际 vendored `reference/Emu3` 在 `setup_paths_early()` 注入；训练脚本不在/不完整；
- **推理路径依赖外部文件**：`--emu_hub`、`--test_data_pkl`、`--output_dir`、`action_tokenizer`、`norm_stats`、`token_yaml` 必需；缺 config 会直接报错；HF 权重仅 README 链接，quick-start 权重名是 flow-matching **87.2**（不是 93.0 AR/90.2 anchor），HF 内容/license/hash 未核；
- **环境重**：8B/7B VLM backbone + 500M expert；官方训练 8×L20 40GB/16h；inference 脚本默认 8 GPU `torchrun`；3090 24GB/8GB 本机均未实测，不能当轻量单前视。
- 与 S7：单前视 256×144 非 fixed-rig 6V；FOV/分辨率/标定不同；`8×3` 输出可作 adapter 参考但坐标符号需单帧验证；无 CARLA/B2D 闭环；不替代 AlignDrive/SparseDriveV2/HiP-AD。
- 与 S5：世界模型 dense supervision + 轻量 action expert + 动作解码器 scaling 研究是训练/架构参考；无 work-zone/S5 评测。

---

## 6. CPU-only 校验

```text
OK: DriveVLA-W0 code/config/license check (CPU only).
  ICLR 2026; 1x front 256x144; config 8x3 actions; 8B/7B VLM + 500M MoE expert
  NAVSIM PDMS: query 88.4 / anchor 90.2 / AR best-of-6 93.0 / flow 87.2
  H200: query MoE 74.3ms (63.1% of 117.8ms baseline); flow ~145ms
  partial code; root LICENSE missing; embedded Apache-2.0; HF weights unverified
  not 6V/CARLA; no weights/GPU/CARLA
```

累计新增 2 个 CPU-only 检查（PerlAD + DriveVLA-W0）。

---

## 7. 证明了什么 / 没证明什么

### 证明

- ICLR 2026、arXiv 2510.12796v2、CC BY 4.0、作者/单位；
- VQ=Emu3 8B+AR world model，ViT=Qwen2.5-VL 7B+diffusion world model；500M MoE action expert；query/AR/flow 三头；
- NAVSIM v1 88.4/90.2/93.0/87.2、v2 EPDMS 86.1；H200 74.3ms vs 117.8ms；
- 代码 commit `a55766ce`；部分发布；根 LICENSE 缺失；嵌入式 Apache-2.0；HF 权重未核；
- 推理配置 frames=1、action_frames=8、action_dim=3、norm stats 3 维、外部 pkl/tokenizer 必需。

### 没证明

- 本地模型推理/权重加载；
- HF 权重内容/license/size/hash；
- 3090/8GB VRAM/延迟；
- 固定 rig 6V 适配；
- 轨迹坐标与 S7 横向符号；
- CARLA/B2D 闭环；
- 70M in-house 数据可获取性/复现。

---

## 8. 参考

- <https://arxiv.org/abs/2510.12796>
- <https://github.com/BraveGroup/DriveVLA-W0>（commit `a55766ce`）
- <https://huggingface.co/liyingyan/DriveVLA-W0>（README 链接；未访问/未下载）
- `repos/ad_models/drivevlaw0/{FACTS.json,SOURCE.md,ABSTRACT.md,README.md,repo_audit.json,configs/,inference/,models/}`
- `experiments/ad_models/test_drivevlaw0_contract.py`
