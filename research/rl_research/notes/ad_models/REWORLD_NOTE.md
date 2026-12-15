# ReWorld：DriveLaW 之上三阶段表征学习，NAVSIM PDMS 90.4、nuScenes FVD 61.9（单前视 2B WAM，watchlist）

更新：2026-12-15  
来源：arXiv **2606.27504v2**（v1 2026-06-25，v2 2026-08-24；稿件页眉“submitted to IEEE TPAMI”，**未录用**）、论文 PDF、GitHub `xiaomi-research/reworld` commit `7dfacf35` snapshot。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：ReWorld 在 **DriveLaW 的 2B Video DiT + 133M Action DiT** 链式 WAM 上加入**三阶段表征课程**（Stage1 中间层未来流监督 + 自引导采样；Stage2 冻结视频分支、Action DiT 与 attended video readout 对齐；Stage3 BeyondDrive 难负样本 RDE 联合微调），NAVSIM Navtest **PDMS 90.4**（无 RL / test-time scoring），nuScenes 视频 **FID 4.4 / FVD 61.9**，UCF-101 冻结线性探针 **80.2%**，每步视频训练成本仅 **1.003×**。但仍是**单前视 768×1344**、2B Video DiT + 133M Action DiT、无 CARLA/B2D/work-zone、无 runtime/GPU 数据；且**代码/论文/配置存在多处不一致**：eval agent 仍硬编码 `num_inference_steps=10`/`num_frames=18`，config `num_inference_step=5`，论文 30 video+5 action；repo 训练配置 60k/50k batch1 与论文 20k global batch64、6k/batch128、10k/batch160 不一致；`setup.py` 还有 **“Free for non-commercial use” classifier vs Apache-2.0** 冲突，HF 权重未核。只进单前视 WAM 表征学习 watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **ReWorld: Representation Learning for World Action Models** |
| arXiv / 状态 | **2606.27504v2**（v1 2026-06-25，v2 2026-08-24）；arXiv 页眉 **submitted to IEEE TPAMI**，非录用；arXiv nonexclusive-distrib 1.0 |
| 作者/单位 | Tianze Xia, Lijun Zhou, Kaixin Xiong, Jingfeng Yao, Zhenxin Zhu, Haiyang Sun, Bing Wang, Guang Chen, Wenyu Liu, Hangjun Ye, Xinggang Wang；华中科技大学/小米 EV；Tianze Xia 与 Lijun Zhou 共同一作，Lijun Zhou project lead，Xinggang Wang 通讯 |
| 代码 | `xiaomi-research/reworld`，根 LICENSE **Apache-2.0**，GitHub API 14,146 KB、26 stars；commit `7dfacf354ac13c41ab5f3f3059beb1b02b1b1d59`（2026-08-24T17:17:32Z，“update readme”）；`pyproject.toml` 包名 `dualflow 0.1.0`，Python ≥3.10，torch≥2.6，diffusers≥0.32.1 |
| 许可冲突 | 根 LICENSE Apache-2.0，但 `DriveLaW-Act/setup.py` classifier `License :: Free for non-commercial use` 与 `license="apache-2.0"` 矛盾（继承 NAVSIM setup 元数据，与 DriveLaW 相同） |
| 权重 | README 称 2026-08-25 code / weights / project page 发布，链接 HF `tz2026/ReWorld`；**2026-12-15 HF API 超时，license/size/hash 未核、未下载**；base LTX-Video-0.9.5，可选 DriveLaW 权重 warm-start；Stage3 难负样本池为 Google Drive 链接或 BeyondDrive 生成，未下载 |
| 构建关系 | 基于 DriveLaW（arXiv 2512.23421）、NAVSIM、LTX-Video、Diffusers、BeyondDrive（难负样本）、Internal Guidance（arXiv 2512.24176） |

---

## 2. 方法

- **基座**：沿用 DriveLaW 链式 WAM：**2B Video DiT**（LTX-Video 初始化，28 blocks，hidden 2048）+ **133M Action DiT**；Action DiT 读取视频去噪**首个离散步**缓存的中间特征 `F`，在多个动作 flow-matching 步间复用，不预先离线提取也不 detach。
- **Stage 1 未来预测性世界表征**：给 Video DiT 中间 block 8 加轻量速度头，预测与最终视频头相同的 future-flow 目标；目标 `L_Gen + λ_Mid L_Mid`。训练后形成中间↔最终速度预测层级，推理时自引导 `v_w = v_i + γ(v_f − v_i)`，`γ=1.4`（仅采样，不改变训练目标）。代码按 Internal Guidance（IG）实现：`LTXVideoTransformer3DModelWithIG` 每 block 独立 `ig_heads`，主配置 `lambda_internal_guidance: 1.0`、block 8、sampling block 8、scale 1.4。
- **Stage 2 世界接地动作表征**：冻结 Video DiT，仅训练 Action DiT，目标 `L_FM + λ_align L_align`。在 Action DiT 第 12 层 cross-attention，用 attendance 权重对视频 value 做加权 readout（stop-gradient），与 post-cross-attention action token 状态做 cosine 对齐；`λ_align=0.05`，`cross_modal_align_grad_video=false`。
- **Stage 3 行为感知动作塑形（RDE）**：联合微调 Video DiT 与 Action DiT，目标 `L_FM + λ_RDE L_RDE`，**不保留 L_align**（config `lambda_cross_modal_align: 0`）。难负样本离线挖掘：训练场景每场景 64 条候选轨迹、NAVSIM PDM 打分，取分数 `< δ=0.6` 的低分集合中在归一化轨迹空间**离 expert 最近**的一条；delta 轨迹表示上做 L1 repulsion（`rde = -mean L1`），`λ_RDE=0.04`。代码 `beyonddrive_loss.py`、`beyonddrive_negatives.py` 与 BeyondDrive 一致，缺负样本时 loss=0。
- **论文训练配比**：Stage 1 20k steps、global batch 64、lr 1e-5、wd 5e-2；Stage 2 从 DriveLaW checkpoint 初始化、6k steps、batch 128；Stage 3 10k steps、batch 160。**仓库示例配置**：Stage 1 60k steps、batch 1、lr 1e-4（1024×512、33 帧、9 条件帧、bf16）；Stage 2/3 各 50k steps、batch 1、lr 3e-5。两套配比未在 repo 说明中调和（可能单卡/多卡差异，但无法确认）。
- **无需外部 encoder / teacher**；论文称每步 Video DiT 训练成本 +0.3%。

---

## 3. 输入/输出契约与代码级发现

| 项 | 事实 |
|---|---|
| 相机 | 论文/eval config **单前视**；front resize **768×1344（H×W）**；代码另有 `surround6`（6 路各 512×256 横拼成 **256×3072**）选项，非 paper eval；无 LiDAR |
| 视频几何 | 论文/Repo：33 帧（9 条件 + 24 未来），1 s 历史 8 帧 @8Hz + 3 s 未来 24 帧；Stage1 示例 config `total_source_frames: 33`、`condition_source_frames: 9`、1024×512、temporal compression 8 / spatial 32；sample config 768×384 |
| Nav 推理输入 | `forward_test` **assert T_cond == 4**；`prompt_frames=9`（feature builder 默认）但 AgentInput 实际给 4 帧；ego `history_trajectory[:4]` + `vel` + `acc` + `driving_command`；`SensorConfig.build_all_sensors(include=[0..11])` |
| 输出 | `action_chunk=8`、`action_dim=3`；输出 `(8,3)` 归一化 x,y,heading，clip[-1,1] 后 `denorm_odo`：x=(norm+1)/2*66.74−1.57，y=...*42−19.68，heading=...*3.53−1.67；`TrajectorySampling` 4s / 0.5s = 8 poses |
| **推理步数/帧数不一致** | `videodrive_agent.py` 仍硬编码 **`num_inference_steps = 10`**、**`num_frames=18`**；config `num_inference_step: 5`；论文 **30 video sampling steps（γ=1.4）+ 5 trajectory flow-matching steps**；三处不一致 |
| fast-WAM 开关 | eval config `fast_wam_inference: false`、`fast_wam_strict: false`；`fast_wam_inference=True` 在 step 0 跳过 video scheduler 更新（`denoised_latents = latents`）；`fast_wam_strict=True` 同时把主 latent frames 从 6 降到 4 |
| 视频分支缓存 | `pipeline_ltx_condition.py`: `compute_video = i == 0 or return_video`；`store_buffer = i == 0 and not return_video`；当 `return_video=False` 仅 step 0 跑 video forward 并缓存 `video_states_buffer`，其余动作步复用；仍有一次 2B Video DiT 前向 + action 步 |
| 训练入口 | `forward_train` 仍 `raise NotImplementedError`；训练走 `run_training_videodrive.py` + stage2/3 shell；脚本占位 `/path/to/...`、`$RESOURCE_GPU`、torchrun |
| 缺失信息 | 论文**无 runtime/latency/GPU 型号**；无本地权重/推理/显存测试；HF API 超时未核 |

---

## 4. 结果

| Benchmark | 结果 |
|---|---|
| NAVSIM Navtest | **PDMS 90.4**（NC 99.1 / DAC 98.2 / TTC 97.7 / Comfort 99.8 / EP 82.0）；DriveLaW 89.1（99.0/97.1/96.7/100/81.3），WorldDrive 89.0，PWM 88.1，DiffusionDrive(cam+lidar) 88.1，Epona 86.2 |
| nuScenes val 视频 | **FID 4.4 / FVD 61.9**；DriveLaW 4.6/81.3；Epona 7.5/82.8；Vista 6.9/89.4；DriveDreamer 52.6/452.0 |
| 消融 | Stage1 标准采样 γ=1.0 FVD **78.9** → γ=1.4 **61.9**；block 2/8/12/16/20 FVD 65.5/61.9/62.7/63.0/64.3；Stage2 align only PDMS 89.5，Stage3 RDE only 89.8，full 90.4；λ_align 0.01/0.03/0.05/0.07/0.10 → 88.8/89.2/89.5/88.2/87.7；λ_RDE 0.02/0.03/0.04/0.05/0.10 → 89.4/89.6/90.4/89.7/85.5 |
| UCF-101 冻结线性探针 | Top-1：LTX-Video 66.8%、DriveLaW 68.3%、ReWorld Stage1 71.7%、ReWorld full **80.2%** |
| 统一 from-scratch 协议 | nuPlan+nuScenes 120k steps、224×224×25、无 text：ReWorld FVD **270.4** vs Vanilla Flow 304.1、SRA 296.9、Self-Flow 283.3、REPA+DINOv2 295.9；每步成本 **1.003×** vs SRA/Self-Flow ~1.4×、REPA ~1.7× |

- 无 CARLA/B2D/DOS/施工区实验；无 runtime 数字。
- 代码实现与论文主结果大体对应（layer 12、block 8、gamma 1.4、lambda 0.05/0.04、threshold 0.6、delta RNE），但 eval/driver 的推理步数/帧数和 stage step/batch 配置存在上述不一致；本地未验证影响。

---

## 5. 对 S7/S5 的判断

**S7：单前视 WAM 表征学习参考，不是 6V 可部署候选。**

- 论文/eval 配置为单前视 768×1344，代码 `surround6` 仅拼接 mosaic（256×3072），无 fixed-rig 标定，不替代 AlignDrive/SparseDriveV2/HiP-AD；
- 2B Video DiT + 133M Action DiT；论文无 H20/4090 延迟数据，继承 DriveLaW 重计算量；eval 仍硬编码 10 steps/18 frames；无法证明 3090/8GB 可跑；
- 输出 8×3@0.5s 可截前 6 点但需坐标/符号 adapter；
- 可借鉴**训练方法**：中间层未来流监督（block 8）、inference self-guidance（γ=1.4）、cross-modal alignment（stopgrad video readout）、BeyondDrive 难负样本 RDE；与 S7 6V 部署无直接兼容；
- `forward_train` NotImplementedError、config/paper 差异、setup license 冲突、HF 权重未核。

**S5：训练方法参考。**

- 难负样本（PDM 打分低分集合中近 expert 样本）+ RDE repulsion 可迁移到闭环 RL/偏好优化；中间层监督可用于 WAM 视频预训练；
- 无 construction/work-zone 评测；不改变 S5 教师/采集路线。

---

## 6. CPU-only 校验

`test_reworld_contract.py` 已运行通过（读 snapshot + 论文/仓库事实，CPU only）：

```text
OK: ReWorld paper/code/license/contract check (CPU only).
  arXiv 2606.27504v2 (TPAMI submitted, not accepted); repo Apache-2.0 commit 7dfacf35; HF weights unverified
  2B Video DiT + 133M Action DiT; stage1 IG block8 gamma1.4, stage2 layer12 align, stage3 BeyondDrive RDE
  NAVSIM PDMS 90.4; FID 4.4/FVD 61.9; UCF-101 probe 80.2; single-front 768x1344, 4 cond frames, 8x3 traj
  eval code still hardcodes 10 steps/18 frames vs config 5/paper 30+5; fast_wam flags false
  repo configs 60k/50k batch1 vs paper 20k/6k/10k global batch64/128/160; setup license conflict
  not 6V/CARLA/B2D; no runtime numbers in paper; no weights/GPU/CARLA
```

事实文件：`repos/ad_models/reworld/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2606.27504v2、submitted to TPAMI（非录用）、作者/单位、paper arXiv nonexclusive；
- repo commit `7dfacf35`、根 Apache-2.0、setup classifier 冲突、HF 链接与发布声明存在但 HF API 未核（超时）；
- 三阶段方法、中间层 block 8/自引导 γ=1.4、layer 12 stopgrad 对齐、BeyondDrive 难负样本 RDE 与 config 值；
- NAVSIM PDMS 90.4、FID 4.4/FVD 61.9、UCF-101 80.2、统一 120k FVD 270.4/1.003×；
- 代码 eval config 单前视 768×1344、4 条件帧、8×3 轨迹、硬编码 10 steps/18 frames、fast_wam 开关、视频缓存逻辑；
- 无本地权重/GPU/CARLA。

### 没证明

- 本地权重加载/推理/显存/延迟；
- HF 权重 license/size/hash；
- 论文 30+5 vs 代码 10/18 vs config 5 对 PDMS 的影响；
- repo config 60k/50k batch1 是否复现论文 20k/6k/10k 配比；
- fixed-rig 6V/坐标符号适配；
- S5 work-zone/CARLA/B2D。

---

## 8. 参考

- <https://arxiv.org/abs/2606.27504>
- <https://github.com/xiaomi-research/reworld>（commit `7dfacf35`）
- <https://huggingface.co/tz2026/ReWorld>（README 链接；未下载）
- `repos/ad_models/reworld/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,...}`
- `experiments/ad_models/test_reworld_contract.py`
