# ExploreVLA：ECCV 2026 单前视 Show-o 世界模型 + 不确定性探索 GRPO，NAVSIM PDMS 90.4/93.7（best-of-6），但只放 Stage 1 SFT 权重

更新：2026-12-15  
来源：arXiv **2604.02714v2**（2026-06-29，ECCV 2026）、论文 PDF、GitHub `zihaosheng/ExploreVLA` commit `8b35212` 源码/config snapshot。只读/CPU；未下载权重、未跑 CARLA/GPU/HUGSIM。  
结论先行：ExploreVLA 在 Show-o（Phi-1.5 + MAGVIT-v2）上用**未来 RGB + 深度 token 生成**做 dense 世界模型监督，并把未来图像 token 分布的**熵**作为探索奖励，经 **PDMS 安全门控 + GRPO LoRA** 微调策略。NAVSIM v1 报告 **PDMS 90.4（single）/ 93.7（best-of-6）**，NAVSIM v2 **EPDMS 88.8**；nuScenes 开环（仅 Stage 1）ST-P3 L2 0.44m/碰撞 0.10%；HUGSIM 3DGS 闭环 zero-shot HD-Score 0.105–0.821。关键限制：**README 只发布 Stage 1 SFT 权重**（对应 PDMS 88.5），93.7 需要 Stage 2 GRPO + best-of-N(N=6)，不能直接用已发布权重复现；单前视 2 帧 256×448、非 6V、HUGSIM 不是 CARLA/B2D，且 `vla_e2e.py` 推理路径仍生成 RGB/depth tokens 并 VQ decode。只进架构/RL 探索 watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **ExploreVLA: Dense World Modeling and Exploration for End-to-End Autonomous Driving** |
| arXiv | **2604.02714v2**（2026-06-29；v1 2026-04-03） |
| 会议 | **ECCV 2026** |
| 作者 | Zihao Sheng, Xin Ye, Jingru Luo, Sikai Chen, Liu Ren |
| 单位 | Bosch Research North America & BCAI；University of Wisconsin-Madison |
| 论文 license | arXiv **nonexclusive-distrib 1.0**（abs 页无 CC license） |
| 代码 | <https://github.com/zihaosheng/ExploreVLA>；**MIT**；commit `8b35212ca7dc0807365f6bc7fbd5fce0c156063e`（2026-12-05） |
| 权重 | <https://huggingface.co/zihaosheng/ExploreVLA>；README 只列 **Stage 1 — SFT**（`unwrapped_model`），注明 additional checkpoints may be added；**未下载/未核** |

---

## 2. 方法要点

- **Backbone**：Show-o（Phi-1.5 LLM + MAGVIT-v2 tokenizer；config `vocab_size=58498`、codebook `8192`、`num_vq_tokens=256`）。
- **Dense world modeling**：Stage 1 同时监督未来 **RGB 图像 + 深度图** 的离散 token 生成；深度图由 Metric3D-ViT-Giant2 生成；动作头是轻量 MLP（`MlpDecoder`）。
- **输入**：当前前视图像 + **0.5s 前历史帧**（2 帧），resize 到 **256×448**；只使用 `CAM_F0`/`CAM_FRONT`；8 维 `ego_status` = velocity(2) + acceleration(2) + command one-hot(4)。
- **Stage 1**：10 epochs 预训练（GT action 条件，仅监督图像生成）+ 15 epochs SFT（联合未来轨迹 + RGB/depth 生成）；lr 3e-5，per-GPU batch 8。
- **Stage 2（GRPO）**：对策略加 LoRA（rank 32，lr 3e-6）训练 5 epochs；group G=8，KL beta=0.01，clip 0.1；奖励：
  - 未来 RGB/depth token 分布的**熵** = 探索不确定性 bonus `b_i`；
  - `R_i = PDMS_i + λ·b_i` 仅当 `PDMS_i > δ`（δ=0.9，λ=0.5），否则只给 `PDMS_i`（安全门控）；
  - 所有实验 4×H200。
- **代码 eval 配置**：`resolution [256,448]`、`context_length=2`、`ctd.fps=10`、`segment_horizon=21`、`views.CAM_F0=/nuscenes_front`（其余 6 路 view 为空）；`add_ego=true`、`add_cmd=true`；`lora_enable=true`；`mixed_precision=bf16`；`max_train_steps=320000`（训练配置，不是推理步数）；需 Show-o（`showlab/show-o-w-clip-vit`、`microsoft/phi-1_5`、MAGVIT-v2 tokenizer）与 HUGSIM。

---

## 3. 输入/输出与代码路径（重要）

`vla_e2e.py` 是 HUGSIM 的 FIFO planner 服务（`vla_e2e.sh` 用 `accelerate launch` 1 GPU DeepSpeed 配置 + `conda activate showo`）：

- `obs_pipe` / `plan_pipe` 命名管道建在 `server_output`；
- `obs_pipe` 读 pickle `(obs, info)`；`obs['rgb']` 含 `CAM_FRONT_LEFT` / `CAM_FRONT` / `CAM_FRONT_RIGHT`，但**模型只使用 `CAM_FRONT`**（另两路只用于可视化拼接）；
- `parse_raw`：取 `obs['rgb']['CAM_FRONT']`（注释为 `(450,800,3) uint8`），Resize/CenterCrop 到 **256×448**，归一化 mean/std 0.5；从 `info` 构造 command one-hot（0=right, 1=left, 2=straight）和 8 维 ego_status；
- 轨迹占位 `future_trajectories = torch.zeros((1, 8, 3))`，模型 `navsim_gen` 输出 `(gen_image_token_ids, traj, ...)`；
- **输出**：`way_points = traj[0,:,:2].cpu().numpy()[:, ::-1]`（`(8,2)`，交换 x/y：模型 x=lateral/y=forward → NAVSIM x=forward/y=lateral），通过 `plan_pipe` pickle 发回；
- **推理仍生成图像 token**：`navsim_gen` 在 `stage != "pretrain"` 下先自回归/并行生成 8 个 action query 轨迹，然后 `for i in range(Tp)` 生成未来帧 token 并 `genframe_token`；`vla_e2e.py` 随后 `vq_model.decode_code(gen_image_token_ids)` 解码预测 RGB/depth 图保存。因此该 eval 路径**不是 action-only**，仍有图像生成/解码成本；
- 需 HUGSIM 的 `obs`/`info` 字段和 FIFO 协议，不是 CARLA agent/Leaderboard/ B2D 接口。

---

## 4. 结果

| Benchmark | 结果 |
|---|---|
| NAVSIM v1 Single | **PDMS 90.4**；NC 98.8 / DAC 98.4 / EP 83.5 / TTC 96.5 / Comf 99.9 |
| NAVSIM v1 Best-of-6 (`†`) | **PDMS 93.7**；NC 99.4 / DAC 98.9 / EP 88.3 / TTC 98.3 / Comf 99.7 |
| NAVSIM v2 | **EPDMS 88.8**（NC 98.8 / DAC 96.2 / DDC 99.6 / TLC 99.8 / EP 87.1 / TTC 98.2 / LK 97.8 / HC 98.3 / EC 86.8） |
| Stage 1 消融（NAVSIM v1） | 无 RGB/depth 86.2；仅 RGB 87.9；仅 depth 87.8；RGB+depth **88.5** |
| Stage 2 奖励消融 | 无 reward（=Stage1）88.50；仅 PDMS 90.19；仅 image 88.53；两种 **90.36** |
| nuScenes（仅 Stage 1，开环） | ST-P3 协议 avg L2 **0.44m** / avg collision **0.10%**；UniAD 协议 avg L2 **0.77m** |
| HUGSIM zero-shot closed-loop（HD-Score） | KITTI-360 **0.105** / Waymo 0.360 / nuScenes 0.517 / PandaSet 0.821；最佳 KITTI-360，Waymo 明显退化 |

**关键 checkpoint 发现**：

- README 权重表只列 **Stage 1 — SFT**；table 5 中 Stage 1 PDMS 为 **88.50**；
- 主结果 **90.4** 对应 Stage 2 GRPO 后单轨迹（消融 90.36），**93.7** 是 **best-of-N (N=6)**；
- 论文未发布 Stage 2 GRPO checkpoint（README 说可能后续加）；因此**用当前发布权重不能复现 90.4/93.7**，只能期望约 88.5 的 Stage 1 基线（未本地验证）。

---

## 5. 代码/许可级发现

- **License**：repo `LICENSE` MIT；论文 arXiv nonexclusive-distrib 1.0；HF 权重 license/大小/hash 未核（HF API 无返回）；
- **Checkpoint**：仅 Stage 1 SFT 在 README 列出；额外 checkpoint "may be added"；不要把 93.7 与发布权重混为一谈；
- **未发布完整训练/推理依赖**：要求 Show-o 环境和 HUGSIM（3DGS 闭环模拟器），`vla_e2e.py` 用 FIFO + pickle 与 HUGSIM 交互；本仓库仅提供推理服务/配置，非 CARLA/B2D agent；
- **推理成本**：`navsim_gen` 同时生成未来 RGB/depth token 并 `vq_model.decode_code`，即使只取轨迹也有图像 token 生成开销；Show-o ~Phi-1.5 级，显存/延迟**未测**；
- **S7/S5**：
  - 单前视 2 帧 256×448、无 LiDAR、非 6V；FOV/标定未对齐；HUGSIM 非 CARLA，无 B2D/CARLA 闭环；
  - 训练方法可借鉴：RGB+depth dense 监督、token entropy 探索奖励、PDMS 安全门控 + GRPO LoRA；
  - 无施工区/work-zone 评测；不改变 S5 教师/采集路线。

---

## 6. CPU-only 校验

`test_explorevla_contract.py` 已运行通过（读 snapshot + 论文 PDF/abs，CPU only）：

```text
OK: ExploreVLA paper/code/checkpoint/contract check (CPU only).
  ECCV 2026; arXiv 2604.02714v2; repo MIT commit 8b35212
  Show-o + future RGB/depth tokens; single front 256x448; 2-frame input; 8x3 traj
  PDMS 90.4 single / 93.7 best-of-6; EPDMS 88.8; Stage1 SFT 88.5
  released checkpoint: Stage1 SFT only; 93.7 needs Stage2 GRPO+best-of-6
  vla_e2e.py HUGSIM FIFO; navsim_gen still generates RGB/depth tokens + VQ decode
  not 6V/CARLA/B2D; weights unverified; no weights/GPU/CARLA
```

事实文件：`repos/ad_models/explorevla/FACTS.json`、`repo_audit.json`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- ECCV 2026、arXiv 2604.02714v2、作者/单位、paper arXiv nonexclusive、repo MIT、commit `8b35212`；
- Show-o/Phi-1.5 + MAGVIT-v2、RGB+depth dense 监督、不确定性熵奖励、PDMS 门控 GRPO（G=8/δ=0.9/λ=0.5/LoRA r=32）；
- NAVSIM v1 90.4/93.7、NAVSIM v2 EPDMS 88.8、Stage 1 88.5、nuScenes 0.44m/0.10%、HUGSIM HD-Score；
- 仅 Stage 1 SFT 权重；`navsim_gen` 仍生成 RGB/depth tokens；HUGSIM FIFO 接口；单前视 256×448 2 帧输入；8×3 轨迹输出及坐标交换。

### 没证明

- 本地权重加载/推理/显存/延迟；
- Stage 2 GRPO checkpoint 可复现性（未发布）；
- HUGSIM 运行时行为/本机安装/无 CARLA 环境；
- S7 fixed-rig 6V 适配/横向符号；
- HF 权重 license/size/hash；
- S5 work-zone 表现。

---

## 8. 参考

- <https://arxiv.org/abs/2604.02714>
- <https://github.com/zihaosheng/ExploreVLA>（commit `8b35212`）
- <https://huggingface.co/zihaosheng/ExploreVLA>（README 链接；未下载）
- `repos/ad_models/explorevla/{FACTS.json,SOURCE.md,ABSTRACT.md,repo_audit.json,README.md,vla_e2e.py,configs/,models/}`
- `experiments/ad_models/test_explorevla_contract.py`
