# WAMology / What Matters in World Action Modeling（arXiv 2612.29375v1；robot manipulation WAM 大规模实证研究：>200 policies、>3M closed-loop trials；LIBERO family/RoboDojo/RoboLab/MolmoSpaces + real Franka；Wan 2.1 1.3B / Wan 2.2 5B + frozen RynnBrain 1.1 2B；六大耦合架构；发现 video loss 在 DROID 训练时 RoboLab 38%→3%、video pretraining 低数据/强扰动重要、future conditioning 泛化重要、coupling 对成功影响小、history+frozen VLM 强、VAE 压缩隐藏 backbone scaling、semantic targets 强；WAMology-1 1.3B DROID-only RoboLab-120 49.9%、MolmoSpaces 53.6%、RoboDojo 23.8%、~15× 更少训练算力；real Franka 80.0% vs DreamZero 71.3%/pi0.5 46.3%；23 表/30 图，paper CC BY-SA 4.0；无公开代码/权重/数据，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 WAM 设计证据 watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.29375v1**（提交 2026-12-17；cs.RO 主类 + cs.AI + cs.CV + cs.LG；无 comments/journal ref；HTML **23 表/30 图**（Tables 1–23；Figures 1–30）；PDF 未下载、页数未本地核验；paper **CC BY-SA 4.0**（相同方式共享））；6 作者 Elie Aljalbout、Moritz Reuss、Alperen Degirmenci、Jenai Xuning Yang、Yashraj Narang、Fabio Ramos；**arXiv abs/HTML 未打印单位与邮箱**（HTML author block 仅有姓名与 malformed `Corresponding author: X`）；**无项目页/自有代码/权重/数据 URL**；HTML 外链仅 `https://bfl.ai/blog/flux-3` 与 `https://robodojo-benchmark.com/report/simulation-lessons`；2026-12-19 GitHub 精确标题/`WAMology`/`World Action Modeling WAMology` 搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无权重/数据下载。

结论先行：世界动作模型（**WAM**：联合预测未来视频与动作，通常基于预训练语言条件视频模型）训练昂贵、设计选择多且常被后续工作沿用。**WAMology** 做**大规模系统实证**：训练 **>200 个 policy**、在四个 benchmark family（**LIBERO-based suites、RoboDojo、RoboLab、MolmoSpaces**）+ 真实 Franka 上运行 **>3 million closed-loop trials**；数据三源且不混训：**LIBERO demos**（Franka 单臂）、**RoboDojo demos**（ARX-X5 双臂）与 **DROID** 真机遥操作（DreamZero idle filter；Franka 单臂），模型从视频预训练 backbone 起步、无 robot mid-training（除非消融随机初始化）。基准配置：**Wan 2.1（1.3B）** 视频预训练 DiT + flow matching 联合视频/动作训练 + 独立 action DiT 交叉注意 intermediate video features，条件于冻结 **RynnBrain 1.1（2B）** features；AdamW lr 1e-4、2k warm-up、wd .01、grad clip 1.0、bf16、EMA .999；seeds 3 个（DROID/LIBERO 42/43/44，RoboDojo 2 个 42/75/94）；checkpoint LIBERO 5k、RoboDojo 20k、DROID-trained 60k；global batch 512（8 GPU）/2048（16 GPU）/1024（16 GPU）；去噪步 2（LIBERO）/4（其他），chunk 32/36/32，执行动作 16/24/24。研究轴：① **5.1 world-modeling 组件**（full WAM vs no video pretraining/no future conditioning/no video loss/action-only）；② **5.2 六种 video-action 耦合架构**（Action Image、Fused Token、Token Sequence、MoT、Intermediate、SimpleWAM 去掉最后 33% video blocks 与未来视频预测）；③ **5.3 冻结 VLM vs VLA**（RynnBrain 1.1 2B 4 层冻结特征经 zero-init cross-attn 每 2 个 Video-DiT block 注入 vs 全量微调 RynnBrain VLA baseline）；④ **5.4 backbone size vs VAE 空间压缩**（Wan 2.1 1.3B + 8×8 VAE 480 tokens/latent vs Wan 2.2 5B + 16×16 VAE 120 tokens/latent）；⑤ **5.5 视觉表征目标**（pixel VAE latents vs 冻结 DINOv2 语义特征/point tracks，从零训练）；⑥ **5.6 序列设计**（稀疏 history：首帧+过去 8 帧相隔 1s+当前 → 3 个 clean context latents vs 默认 1；7s；未来 horizon：3 个 future latents stride 3 = 2.4s/12 帧@0.2s）。**WAMology-1 recipe**：Wan 2.1 1.3B + 8×8 VAE + frozen RynnBrain 1.1 + 3-latent 7s history + 3 future latents stride 3，MoT（Action Image 亦可），AdamW lr 1e-4 warmup 2k/cosine，仅各目标数据集训练、无 robot pretraining。结果（论文 HTML v1，**未实测**）：**主要发现**：① 去掉 joint video loss 对 LIBERO 几乎无影响，但 DROID 训练时 **RoboLab 成功率 38%→3%**；DROID 上移除三个组件任一使 RoboLab-40 掉 **21.5–32.7 分**；② video pretraining 在低数据/强视觉扰动下最重要，数据规模增大后相对重要性下降；③ future-observation conditioning 对泛化最重要；④ coupling 架构对成功影响很小（五个保留未来视频预测的架构平均相互差 **≤2.1 分**；Action Image 40.8、MoT 40.7、Token Sequence 39.9、Intermediate 39.5、Fused Token 38.7；serving latency 差至 1.6×；**SimpleWAM** 去掉未来视频预测，所有 benchmark 最弱，平均 **23.0%**、RoboLab-120 **1.3%**）；⑤ observation history 与 frozen VLM features 显著提升成功；⑥ 重 spatial compression 的 video encoder 掩盖更大 backbone 收益，固定算力下更多 spatial tokens 优于更大模型；⑦ semantic targets 即使无 video pretraining 也能很强。**Table 3 frozen VLM**：平均 Action Image/MoT 在 DROID 零样本迁移提升 **RoboLab-120 +9.3、MolmoSpaces +6.9、MolmoSpaces-CS +3.8** 分；但在 LIBERO-Plus/PRO/RoboDojo（训练指令复用）无增益（MoT ≤1.0）；VLA-only baseline 低于 video-only WAM（RoboLab-120 17.6% vs 30.7–32.0%；RoboDojo 6.0% vs 14.3–14.6%）；VLM 仅增 5–6% 训练 FLOPs 但 +57–65 ms serving latency。**Table 4 real Franka**（8 任务×20 trials=160，平均成功率/inference ms @GB300）：pi0.5 46.3/17、Cosmos 3-Nano 61.9/399、DreamZero 71.3/1974、WAMology-1-DINO 45.0/156、WAMology-1 (MoT, no history) 60.6/238、**WAMology-1 (MoT, with history) 80.0/237**；stirring 80 vs 60、pouring 85 vs 55、orange & lid 70 vs 40；no-history 61 vs history 80；history 模型每 chunk 执行 15 动作 vs no-history 24。**WAMology-1 1.3B 仅 DROID 训练**：RoboLab-120 **49.9%**（11 个 open-weight 零样本无 RoboLab 训练模型第 1；Praxis-1 46.2、FLUX 3 Action 42.9、Cosmos 3-Nano 36.8、pi0.5 28.0）；MolmoSpaces 9-task mean **53.6%**（10 中第 1；ZoeInside-VLA 49.5、Cosmos 3-Nano 39.0、WALL-OSS-0.5 38.6）；MolmoSpaces-CS **26.2%**（pi0.5 7.5、DreamZero 6.6）；RoboDojo **23.8%**（无 robot pretraining 第 1，next best 10.3%，matches InternW0-Δ 23.9%）；训练算力 **2.5 ZFLOPs** vs Praxis-1 ~38 ZFLOPs（~**15× 更少**）；RoboDojo **0.41 ZFLOPs** vs InternW0-Δ ≥17.3 ZFLOPs（≥42×）；from-scratch semantic-target 5B 模型 RoboLab-120 可达 **35.0%**。**Practical recommendations**：保留 video pretraining+video loss+future conditioning；勿只看饱和 LIBERO；按算力选 coupling；新指令/物体加 frozen VLM；固定算力优先 spatial tokens 而非更大 backbone；从零训练可用 semantic targets；加 7s 稀疏 history（+51–59% 训练 FLOPs）；预测 ~2.4s 未来。边界：仅机器人 manipulation（LIBERO/RoboDojo/RoboLab/MolmoSpaces/DROID/真实 Franka），非 AD/CARLA；无公开代码/权重/数据；HTML 未打印单位/邮箱；每组训练 8–16 GPU；**未实测**。**S7/S5 WAM 设计证据 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **WAMology: What Matters in World Action Modeling** |
| arXiv/状态 | **2612.29375v1**（2026-12-17；cs.RO 主类+cs.AI+cs.CV+cs.LG；无 comments/journal ref；HTML **23 表/30 图**；PDF 未下载；paper **CC BY-SA 4.0**） |
| 作者/单位 | Elie Aljalbout、Moritz Reuss、Alperen Degirmenci、Jenai Xuning Yang、Yashraj Narang、Fabio Ramos；arXiv abs/HTML 未打印单位与邮箱 |
| 项目/代码/许可 | 无项目页/代码/权重/数据 URL；外链仅 bfl.ai blog 与 robodojo report；GitHub 搜索 0；snapshot 4 metadata files only；paper CC BY-SA 4.0；外部 Wan/RynnBrain/LIBERO/RoboDojo/RoboLab/MolmoSpaces/DROID 各自条款未下载 |
| 方法/评测 | >200 policies/>3M closed-loop trials；LIBERO family/RoboDojo/RoboLab/MolmoSpaces/Franka；Wan 2.1 1.3B 参考配置 + 六耦合架构 + 5.1–5.6 设计轴；WAMology-1 recipe；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Setup**：Wan 2.1 1.3B 视频预训练 + flow-matching 联合视频/动作 + 独立 action DiT intermediate cross-attn + frozen RynnBrain 1.1 2B；AdamW lr1e-4/warmup2k/wd.01/grad clip1.0/bf16/EMA.999；8–16 GPU，batch 512/2048/1024，5k/60k/20k steps；六耦合架构与 5.1–5.6 消融；WAMology-1 recipe（8×8 VAE、7s history、2.4s future stride3、MoT）。
- **Results**：见上关键发现/Table 2–4/recipe：RoboLab loss 38→3%、SimpleWAM 23.0%、frozen VLM +9.3/+6.9/+3.8、real Franka 80.0%、WAMology-1 49.9%/53.6%/26.2%/23.8%、~15× 更少算力。
- **局限**：仅机器人 manipulation；无代码/权重/数据；HTML 未打印单位/邮箱；8–16 GPU/组；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 repo/URL；GitHub 搜索 0；snapshot 4 metadata files。
2. **许可**：paper **CC BY-SA 4.0**（share-alike）；无 repo/LICENSE；外部 Wan/RynnBrain/LIBERO/RoboDojo/RoboLab/MolmoSpaces/DROID 各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：abs/HTML 23 表/30 图；无代码可执行；无 LIBERO/RoboDojo/RoboLab/MolmoSpaces/DROID/Wan/RynnBrain/GPU/CARLA 运行；无 caches；`test_wamology_contract.py` 通过。
4. **边界**：仅机器人 WAM 设计研究；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：WAM 设计证据（video loss/pretraining/future conditioning、coupling vs compute、frozen VLM、spatial tokens vs backbone、semantic targets、7s history/2.4s horizon）watchlist；不是策略/教师。**
- 可借鉴：若 S7/S5 引入 world-action/policy，保留联合视频损失与未来条件、优先 spatial tokens/数据规模、稀疏 history、冻结 VLM 仅在 unseen instructions/objects 时加；避免只在小而饱和 benchmark 上选架构；报告训练 FLOPs/serving latency。
- 不可直接用于 S7/S5：仅 LIBERO/RoboDojo/RoboLab/MolmoSpaces/Franka 机械臂 manipulation；7-D 操作动作非驾驶转向/油门；需 Wan/RynnBrain/DROID 与 8–16 GPU 训练；无公开代码/权重；paper CC BY-SA 4.0；无 CARLA/固定 rig 6V/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_wamology_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`；无 caches。
- 关键事实、数值、无代码审计、CC BY-SA 许可、未实测、S7/S5 路线断言通过。
