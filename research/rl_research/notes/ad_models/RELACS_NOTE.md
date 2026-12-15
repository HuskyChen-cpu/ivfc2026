# RELACS / COCA：CARLA 反事实驾驶数据集 + 视频奖励/行为评估模型（从视觉直接评分，用于数据筛选）；零样本真实数据排序优于 Vista/InternVL，过滤 50% 数据保持 Bench2Drive BC 性能；MIT 代码、HF 数据/权重未核、非 S7 规划器

更新：2026-12-15  
来源：arXiv **2612.10382v1**（2026-12-07，18 页；cs.CV；paper **CC BY 4.0**；README 标 **ACCV 2026**）、论文 PDF、GitHub `eraycakar/relacs` commit `20a3c0ee`（2026-12-10 Initial release，**MIT**）代码/文档/许可审计。只读/CPU；**无权重/数据下载、无 CARLA/GPU 运行**。  
结论先行：论文构造 **COCA（Counterfactual CARLA）**：CARLA v0.9.15、Town13 CarlaGarage routes，**10,367 个视频片段**（24–120 帧@4FPS），每类 50 条路线；每条路线 5 个反事实 rollout = PDM-Lite 特权专家 + 四种干预（直行、左转、右转、全油门），覆盖从专家到碰撞/越界/违章的行为谱。用 COCA 训练 **RELACS** 奖励/行为评估模型：Cosmos-0.1-Tokenizer-CV8x16x16 视频 tokenizer → 线性投影 16→64 → 12层 GPT-2（dim64/8heads）→ 4 个 MLP 头（distance covered、infraction penalty、state value、6 类违章），仅从视觉观测打分，不用特权信息/不生成未来视频。零样本真实数据（未用真实标签训练）：Nexar ρ/τ/Δr **0.33/0.27/0.51** vs Vista 0.09/0.08/0.17、InternVL 0.15/0.14/0.21；MM-AU **0.43/0.35/0.76** vs Vista 0.12/0.10/0.23、InternVL 0.38/0.35/0.73。数据筛选：用 RELACS 选 top 50% 片段训练 TransFuser++/BridgeDrive，Bench2Drive 下游性能可保持甚至超过全量；top50% 平均速度低 ~29%、转向幅值低 ~12%。**代码/许可/审计**：repo 36 files，**MIT**（`cosmos_tokenizer/` Apache-2.0），COCA 数据集 MIT（README），RELACS checkpoint 含 Cosmos 衍生权重、按 **NVIDIA Open Model License**；HF `relacsdataset/COCA`（~45GB archives）与 `eraycakar/RELACS` checkpoint 未下载/未核；tokenizer 需接受 HF license。**RELACS 是视频奖励/评估器，不是规划器/控制器，无 CARLA/B2D agent、无 6V/LiDAR/radar/work-zone/S5**；仅**数据筛选/奖励模型 watchlist**。论文/README 报道下游 BC 实验使用外部 TransFuser++/BridgeDrive（batch32×32GPU）和 Bench2Drive 评测，不在本 repo 中。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Counterfactual Reward Learning for Autonomous Driving** |
| arXiv/状态 | **2612.10382v1**（2026-12-07；18 页；cs.CV）；paper **CC BY 4.0**；README citation 标 **ACCV 2026**（arXiv abs 无 venue 字段） |
| 作者/单位 | Eray Çakar, Shadi Hamdan, Jiazhi Yang, Tianyu Li, Hongyang Li, Fatma Güney；Koç University / KUIS AI Center / 香港大学 / 香港中文大学 |
| 代码/仓库 | `https://github.com/eraycakar/relacs`，commit `20a3c0ee2f92418a70f835bae5b37386bf0afdea`（2026-12-10 “Initial release of RELACS code”），**MIT**，36 files；`cosmos_tokenizer/` vendored Apache-2.0；无权重/数据在 repo |
| 数据/权重 | HF `relacsdataset/COCA`（~45GB archives，README 称 MIT）；HF `eraycakar/RELACS` `relacs.pth`（README 称 checkpoint 含 Cosmos 衍生权重，**NVIDIA Open Model License**）；外部 tokenizer `nvidia/Cosmos-0.1-Tokenizer-CV8x16x16`（需接受 HF license 并登录）；**均未下载/未核** |
| 许可 | 论文 CC BY 4.0；根代码 MIT；`cosmos_tokenizer` Apache-2.0；COCA 数据集 MIT（README）；RELACS checkpoint NVIDIA Open Model License；CARLA/CarlaGarage 等上游条款独立 |

---

## 2. 方法/数据/训练/评估

- **COCA 数据**：CARLA v0.9.15，Town13 routes（来自 CarlaGarage benchmark）；**10,367 video clips**，24–120 frames @4 FPS；每条 route 对应一个 scenario type、每类型 50 条不同路线；每条 route 5 个 rollout：1 个 PDM-Lite 特权专家 + 4 个预定义干预（driving straight / turning left / turning right / full throttle）；生成专家到碰撞/off-road/traffic violations 的反事实分支。`train.json` 每帧 `[timestamp, distance, penalty, [infractions]]`；`test.json` 每 clip `distance_covered, infraction_penalty, state_value, infractions`。
- **RELACS 模型**：Cosmos-0.1-Tokenizer-CV8x16x16（temporal compression 8、spatial compression 16；CUDA bfloat16 / CPU float32）编码视频 → 线性投影 16→64 → 因果 GPT-2（`n_positions=4096, n_embd=64, n_layer=12, n_head=8`）→ 4 个 MLP 头：distance covered、infraction penalty、state value、6 类违章（`COLLISION_PEDESTRIAN`, `COLLISION_STATIC`, `COLLISION_VEHICLE`, `OUTSIDE_ROUTE_LANES_INFRACTION`, `STOP_INFRACTION`, `TRAFFIC_LIGHT_INFRACTION`）；state value = `(r0 + r0 r1 + r0 r1 r2)/3`（H=2，惩罚比按 8 帧偏移）；直接从视觉观测输出奖励/行为质量，不需特权信息/未来视频预测。
- **训练**：每个 COCA 视频采 5 个重叠 4s 段；官方 `train.py` 默认 16-frame segments、48-frame window 分 5 个重叠 16-frame 段 stride 8（batch 8 videos → 40 segments），50 epochs，Adam lr 1e-4，batch 8 videos/GPU，**2×L40S GPU**；若视频含 infraction 则窗口以 infraction 为中心，否则均匀采样；短视频重复末帧补齐；loss = `0.5 L1(distance) + 0.5 L1(penalty) + L1(state_value) + 0.5 BCE(infractions)`；环境 Python3.10、torch 2.5.1+cu124、transformers 4.47.0、einops 等。
- **评估协议**：`paper`（默认）补齐到 ≥48 帧后覆盖视频、重叠 stride8（25-frame test → 5 windows）；`windows` 补齐到 16 倍数、非重叠（25-frame → 2 windows）；distance_covered 非重叠窗口求和；infraction_penalty 乘积；state_value 在 `paper` 为所有窗口均值、`windows` 取首窗口；infractions 取并集。`evaluate.py` 输出 MAE/Kendall τ/Spearman ρ、state value 分箱统计、每类违章 P/R/F1/macro/micro-F1。
- **数据筛选应用**：用 RELACS 给 BC 数据段打分，按 retention ratio α=0.1..1.0 选 top α 比例；对 TransFuser++ 与 BridgeDrive 用过滤后子集训练（batch32、32 GPUs，外部协议），在 Bench2Drive 评测；RELACS 过滤 top50% 可保持/超过全量性能，低数据比例优于随机和 InternVL；top50% 平均速度比 bottom50% 低约 29%、转向幅值低约 12%。
- **运行成本**：Cosmos video encoder 每段 **0.07s**（per-image DINOv2 0.12s）；评分需要完整 rollout；无 closed-loop agent/controller。

---

## 3. 结果（论文/README，未复现）

| Zero-shot 真实数据评估 | Nexar ρ / τ / Δr | MM-AU ρ / τ / Δr |
|---|---|---|
| Vista [11] | 0.09 / 0.08 / 0.17 | 0.12 / 0.10 / 0.23 |
| InternVL-2.5-8B [5] | 0.15 / 0.14 / 0.21 | 0.38 / 0.35 / 0.73 |
| **RELACS** | **0.33 / 0.27 / 0.51** | **0.43 / 0.35 / 0.76** |

- 消融：完整 COCA 反事实 vs expert-only Δr 0.39 vs 0.21；Cosmos video tokenizer 0.39/0.57 vs per-frame DINOv2 0.29/0.50；horizon H=2（0.39/0.57）优于 H=1（0.29/0.44）；不加 infraction penalty 的 state value 更差。
- 下游筛选：TransFuser++/BridgeDrive 在 RELACS top50% 子集上 Bench2Drive DS 可保持全量水平，且在低 retention 优于 random/InternVL；论文 Fig.7 报告峰值出现在约 50% 数据。

---

## 4. 代码级/许可/审计

1. **repo 结构（36 files）**：README/LICENSE、`docs/{SETUP,DATASET,TRAINING,EVALUATION}.md`、`requirements.txt`、`download_pretrained_checkpoints.py`、`scripts/{download_dataset,train,test}.sh`、`train.py`/`predict.py`/`evaluate.py`、`src/{model,data,labels}.py`、`cosmos_tokenizer/`（Apache-2.0 vendored）。
2. **`src/model.py` 契约**：`RelacsModel.tokenize` 需 `num_frames % 8 == 0`；编码前 prepend blank frame 使每个保留 latent 覆盖 8 个真实帧；`CausalVideoTokenizer` CV config with spatial16/temporal8；`GPT2Model` 12层/64dim/8heads；四个 MLP 头；`load_checkpoint` 用 `torch.load(..., weights_only=False)` 并加载 `checkpoint["model_state_dict"]`。
3. **数据脚本**：`scripts/download_dataset.sh` 调用 `huggingface-cli download relacsdataset/COCA` 并解压 `archives/train_tars/*.tar.xz` + `archives/test_tars/test.tar.xz` 到 `data/COCA`；`docs/DATASET.md` 定义 train/test JSON 字段；`src/labels.py` 定义 6 类 infraction。
4. **权重/许可边界**：repo 无 `.pt/.pth/.safetensors`/数据；SETUP 要求先接受 `nvidia/Cosmos-0.1-Tokenizer-CV8x16x16` HF license 再运行 `download_pretrained_checkpoints.py`；RELACS checkpoint 通过 `huggingface-cli download eraycakar/RELACS relacs.pth` 获取；README 明确 code MIT、cosmos_tokenizer Apache-2.0、checkpoint NVIDIA Open Model License、COCA dataset MIT；HF 资产未核/未下载。
5. **非规划器/非 CARLA 闭环 agent**：repo 无 CARLA 启动/控制/scenario dispatch/route XML；无 Bench2Drive 训练代码（论文下游 BC 实验依赖外部 TransFuser++/BridgeDrive 配置）；无 6V/LiDAR/radar、无 work-zone/S5 语义；未本地运行（未实测）。

---

## 5. 对 S7/S5 的判断

**S7：数据筛选/奖励模型 watchlist，不是 S7 部署候选。**
- 可借鉴：用 CARLA 反事实分支构造覆盖“专家→危险/碰撞”的行为分布；用视频 tokenizer + 小 GPT-2 回归 distance/penalty/state value/违章，从视觉直接评估行为质量而不用特权信息；可作为离线 BC 数据筛选或 rollout 评分参考。
- 限制：RELACS 是视频奖励/评估器不是规划器/控制器，无 CARLA/6V 控制 agent；需要 ~45GB COCA 数据、Cosmos tokenizer/权重（NVIDIA Open Model License），训练 2×L40S，且需完整 rollout 评分；无 3090 测量；COCA 为 Town13 CarlaGarage 反事实视频（非 S7 fixed-rig 6V/LiDAR/radar），不可直接当 S7 CARLA baseline；不改变 AlignDrive→SparseDriveV2→HiP-AD 顺序和 SafeDriveVLA fallback。
- **S5**：仅 Town13/CarlaGarage routes，无 S5 work-zone 数据、无 `InvadingTurn`/`ConstructionObstacle` 语义；不能作为 S5 教师或证据。

---

## 6. CPU-only 校验

`experiments/ad_models/test_relacs_contract.py` 已运行通过（读 snapshot + 论文/源码/配置/文档，CPU only，无 CARLA/GPU/HF/权重）：

```text
OK: RELACS/COCA paper/repo/license/contract check (CPU only).
  arXiv 2612.10382v1 (2026-12-07, 18 pages, CC BY 4.0; ACCV 2026 per README; Koç/KUIS AI/HKU/CUHK)
  repo eraycakar/relacs 20a3c0ee MIT, 36 files; cosmos_tokenizer Apache-2.0; COCA dataset MIT; checkpoint NVIDIA Open Model License
  COCA: CARLA 0.9.15 Town13 CarlaGarage, 10,367 clips, 24-120 frames @4FPS, 50 routes/type, 5 rollouts (PDM-Lite + 4 interventions)
  RELACS: Cosmos CV8x16x16 -> GPT-2 12L/64/8h -> distance/penalty/state_value/6 infractions; 2x L40S training; 0.07s/segment
  zero-shot Nexar rho0.33/tau0.27/Dr0.51, MM-AU 0.43/0.35/0.76; RELACS top50% data curation preserves Bench2Drive BC; watchlist
```

事实文件：`repos/ad_models/relacs/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.10382v1、18 页、6 作者/单位、paper CC BY 4.0、README ACCV 2026；
- repo `eraycakar/relacs` commit `20a3c0ee`、MIT、36 files、`cosmos_tokenizer` Apache-2.0、无权重/数据；HF 数据/权重/许可边界；
- COCA 构造细节（CARLA 0.9.15/Town13/10,367 clips/4FPS/50 routes/5 rollouts）与 RELACS 模型/训练/评估契约；
- 零样本真实数据排序结果与数据筛选下游应用（论文报告），以及无 CARLA agent/6V/S5 边界。

### 没证明

- HF `relacsdataset/COCA`（~45GB）/`eraycakar/RELACS`/Cosmos tokenizer 可访问性/许可实际状态；本地环境/训练/评分/数据筛选复现；3090/5070 显存/时延；对 S7/S5 的实际增益。

---

## 8. 参考

- <https://arxiv.org/abs/2612.10382>
- <https://github.com/eraycakar/relacs>（commit `20a3c0ee`）
- <https://huggingface.co/datasets/relacsdataset/COCA>（未核/未下载）
- <https://huggingface.co/eraycakar/RELACS>（未核/未下载）
- `repos/ad_models/relacs/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_relacs_contract.py`
