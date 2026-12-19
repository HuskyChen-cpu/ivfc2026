# Clutch：按后果选择性使用 Chain-of-Thought 的驾驶 VLA（NVIDIA/CMU；6 个驾驶 VLA + Alpamayo-CF；HUGSIM 436 场景闭环 + NAVSIM/nuScenes/PhysicalAI-AV 开环；must-act 时 CoT 有益、keep-going 时有害；双轨迹+激活 MLP 路由 24/24 胜、oracle 37.3%；counterfactual CoT 监督+GRPO；paper CC BY 4.0；无公开 code/weights，项目页 Code 按钮 Coming soon；S7/S5 VLA reasoning watchlist）

更新：2026-12-17  
来源：arXiv **2612.06901v1**（2026-12-04；cs.CV；comments **Project Website**；no journal ref；HTML **19 编号表/12 图**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；作者 Jacob Yeung、Wenyuan Zhang、Nadine Chang、Michael J. Tarr、Deva Ramanan、Jose M. Alvarez、Pichao Wang、Ke Chen（NVIDIA / Carnegie Mellon University）；项目页 https://jacobyeung.org/clutch/ （静态页；Paper/arXiv/Code 按钮 disabled "Coming soon"，仅 Videos `#drives` 可用；GitHub 精确标题搜索 0）；**无公开 code/weights/data**。

结论先行：驾驶 VLA 写 CoT 再出轨迹，但“总用 CoT”收益小甚至变差。Clutch 在 6 个已发布 VLA + 2 个 Alpamayo 1.5 变体上发现：**必须行动（must-act，如绕过停驶车/转弯）时 CoT 帮助，应该直行保持（keep-going）时 CoT 反而变差**；失败原因一是 CoT 错误，二是正确 CoT 也未被执行（decoder 依赖高维视觉输入捷径）。**Clutch** 用 VLA **before/after CoT 激活 + 有/无 CoT 两条候选轨迹**训练小型 MLP 路由，按后果选择执行哪条；**counterfactual CoT 监督**（Alpamayo-CF，只训 trajectory-decoder LoRA rank64、冻结 VLM）迫使 decoder 听从不同动作的 CoT，再 GRPO。路由在全部 24 个开环评测胜出、oracle share 37.3% vs BLUE 4.9%（>7×）。但**无代码/权重发布、仅 HUGSIM（3DGS 非 CARLA）+ 开环**，且每步并行解码两条轨迹，只作 S7/S5 VLA reasoning/selective-CoT watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Clutch: Reasoning by Consequence with Selective Chain-of-Thought for Driving VLAs** |
| arXiv/状态 | **2612.06901v1**（2026-12-04；cs.CV；comments Project Website；no journal ref；HTML 19 编号表/12 图；PDF 未下载；paper **CC BY 4.0**） |
| 作者/单位 | Jacob Yeung、Wenyuan Zhang、Nadine Chang、Michael J. Tarr、Deva Ramanan、Jose M. Alvarez、Pichao Wang、Ke Chen（NVIDIA / Carnegie Mellon University） |
| 代码/许可 | **无公开代码/权重/数据仓库**：项目页 Paper/arXiv/Code 按钮均 disabled "Coming soon"，仅 Videos 锚点可用；GitHub 精确标题搜索 0；项目页为静态站（模板 credits nerfies）。外部 VLA Alpamayo 1.5、Qwen-Drive、Qwen-Drive-RL、OneVL、OpenREAD、dVLM-AD，基准 HUGSIM/NAVSIM/nuScenes/PhysicalAI-AV/BLUE 各自条款，未下载。paper **CC BY 4.0** |
| 方法/评测 | 6 个已发布驾驶 VLA + Alpamayo-SFT/CF；闭环 HUGSIM 436 场景（130 must-act + 306 keep-going，4 难度；3DGS 非 CARLA）；开环 NAVSIM navtest 12,146（PDMS 4s）、nuScenes val 5,502（L2@1/2/3s）、PhysicalAI-AV test 1,500（ADE 5s） |

---

## 2. 方法/结果（论文 HTML，未实测）

- **分析**：CoT 提升 must-act（绕过停驶车、转弯）时所有 VLA HD-Score；keep-going 时 CoT 常编造不必要的 pass/lane change，碰撞率上升。CoT 变差两因：① CoT 错；② CoT 对但轨迹不听话——半数 CoT 变差的开环场景里 CoT 其实 driver-matching，decoder 学会依赖视觉输入捷径（Alpamayo 1.5 给反事实 CoT 时 >4/5 轨迹忽略）。
- **Clutch 路由**：冻结 VLA 同时解码有 CoT/无 CoT 两条轨迹；小型 MLP 集成（20 个 MLP 平均 logits；layer norm；2 hidden layers ×256 GELU；dropout 0.1；每 benchmark 一个 head）输入 **before/after CoT 激活 + 两条轨迹**，预测 CoT 轨迹得分更高概率，执行较高者；按 VLA 训练，outcome-weighted BCE `w_i=min(|b_i|/σ,5)`（按 benchmark 归一总权重），AdamW lr0.003/wd0.01/batch512/4 epochs，官方 NAVSIM/nuScenes/PhysicalAI-AV 训练 split，直接用于 HUGSIM 闭环；HUGSIM 每 0.5s 规划步都并行解码两条轨迹。
- **Counterfactual supervision（Alpamayo-CF）**：仅微调 Alpamayo 1.5 **trajectory decoder LoRA rank64（104M 参数）**，VLM 冻结；PhysicalAI-AV train 约 **50,000 each** original-CoT/no-CoT/counterfactual-CoT；反事实动作与记录轨迹不同，从其他 clip 检索初始速度最接近且执行该动作的最安全记录轨迹（对记录道路使用者无碰撞、≤5% off drivable lanes；**94.5% 搜索通过**），配该 clip 人工 CoT；flow matching 目标轨迹，无 text loss；AdamW lr2e-4/wd0.1/clip1.0、2.5% warmup/cosine→1e-6、batch64 一遍；随后 **GRPO** 在 NAVSIM/nuScenes/PhysicalAI-AV train 上训 decoder（低轨迹误差/无碰撞奖励）。**Alpamayo-SFT** 为同数据/同步数无 counterfactual/GRPO 对照。

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| HUGSIM HD-Score（Table 1） | Never/Always/BLUE/Clutch：Alpamayo 1.5 .234/.238/.238/**.259**；Alpamayo-SFT .361/.363/.361/.368；Alpamayo-CF .341/.330/.360/**.369**；Qwen-Drive .313/.319/.323/.324；Qwen-Drive-RL .268/.272/.272/.284；OneVL .307/.296/.304/.319；OpenREAD .300/.296/.301/.305；dVLM-AD .068/.069/.068/.070 | 436 场景，130/306；每 0.5s 路由 |
| NAVSIM PDMS（Table 1） | Never/Always/BLUE/Clutch：Alpamayo 1.5 60.34/61.96/61.96/68.77；Alpamayo-SFT 87.34/87.17/87.48/90.06；Alpamayo-CF 90.35/89.90/90.35/**91.46**；Qwen-Drive 87.83/87.99/87.99/87.99；Qwen-Drive-RL 90.35/90.62/90.62/90.62；OneVL 85.42/88.23/88.23/88.64；OpenREAD 63.75/63.34/63.75/64.61；dVLM-AD 52.61/46.86/52.80/54.27 | 开环 navtest 12,146 |
| nuScenes L2 / PhysicalAI-AV ADE（Clutch 列） | nuScenes L2：Alpamayo 1.5 **1.41**（Never 1.93）、SFT .65、CF .63、Qwen-Drive .92、Qwen-Drive-RL .93、OneVL .84、OpenREAD .75、dVLM-AD 1.68；PhysicalAI-AV ADE：.99/1.12/1.09/1.35/1.42/3.08/1.28/4.01 | 上界 24% 轨迹误差降幅 vs 更好固定策略 |
| Must-act vs keep-going（Table 2） | HD-Score（Never/Always/Clutch）：8 VLA 平均 must-act **.189/.208/.213**，keep-going **.291/.280/.299**；Alpamayo-CF must .241/.285/**.305**、keep .373/.331/**.382**；SFT .288/.298/.285、.376/.381/.392；Alpamayo 1.5 .189/.197/.175、.254/.257/.290。Table S7 Always−Never 平均：must-act collisions −4.2%、HD +0.019；keep-going collisions +1.4%、HD −0.012 | 个体 VLA 非每格都最优 |
| Router ablation（Table 3） | Clutch（before+after CoT 激活+轨迹+outcome weighted）**24/24 胜、oracle share 37.3%**；去轨迹 24/24、12.2%；仅 before-CoT 激活 24/24、11.3%；BLUE 17/24、**4.9%**（Clutch >7×） | 24 = 8 VLA ×3 开环基准；Table S4 碰撞率 Clutch 对所有 VLA ≤ 两固定策略 |
| Counterfactual（Table 4） | Follows CF CoT / ΔPDMS / must-act gain：Alpamayo 1.5 **15.1% / −0.16 / +0.008**；Alpamayo-SFT 24.8% / +0.31 / +0.010；Alpamayo-CF **44.5% / +1.41 / +0.045** | GRPO 单独不提升 counterfactual 跟随（Table S12） |
| 局限 | 无 code/weights/data；仅 HUGSIM 3DGS 436 场景（非 CARLA）+ 开环；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD；每步并行解码两条轨迹（额外算力，未报 latency/GPU）；路由按 VLA 用 benchmark 得分差训练；counterfactual 仅 Alpamayo 1.5 且用其他 clip 轨迹对记录道路使用者做安全检查；外部 VLA/数据/权重未下载 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：**无公开 code/weights/data 仓库**。项目页 `https://jacobyeung.org/clutch/` 是静态站，publication links 中 Paper/arXiv/Code 都是 disabled "Coming soon"，仅 Videos 可用；GitHub 精确标题搜索 0。论文 CC BY 4.0；外部 VLA/benchmark/BLUE 各自条款，未下载。Snapshot 4 元数据文件（`FACTS.json`、`repo_audit.json`、`ABSTRACT.md`、`SOURCE.md`），无 `code/`、无 `cpu_check_output.txt`。
2. **审核内容**：2026-12-17 CPU-only 解析 abs/HTML/project page：arXiv 2612.06901v1（2026-12-04；cs.CV；comments Project Website；no journal ref；HTML 19 编号表/12 图；PDF 未下载；CC BY 4.0）；8 作者/2 单位；项目页按钮状态；Tables 1–4/S1–S4/S7/S14/S15 与关键正文；无代码执行、无 GPU/权重/数据/CARLA、无 PDF。
3. **边界**：Clutch 是 VLA 推理选择/反事实 CoT 方法，不是新的驾驶基础模型或 CARLA 环境；闭环保真仅 HUGSIM 3DGS 436 场景（130/306，非 CARLA），开环 NAVSIM/nuScenes/PhysicalAI-AV；无 fixed-rig 6V/LiDAR/radar、无 B2D 0.0.4、无 S5 runtime/LEAD；无代码/权重，Alpamayo-CF/路由不可复现；每步并行解码两条轨迹不节省 compute，论文未报 GPU/latency；路由需 per-VLA 用 benchmark 打分差作 outcome 监督；限制明确。

---

## 4. 对 S7/S5 的判断

**S7/S5：VLA selective-CoT / reasoning watchlist，不是部署候选/教师。**
- 可借鉴：① **must-act vs keep-going 诊断**：不要盲目全程开 CoT，长尾施工区/需绕行等 must-act 可能有益，直行跟车场景可能有害；② **双候选轨迹 + before/after CoT 激活的后果路由**（比只看 CoT 文本或只模拟安全轨迹更直接），和 **outcome-weighted BCE**（按收益差加权、按 benchmark 归一）；③ **counterfactual CoT 监督**迫使 trajectory decoder 听从 reasoning，而非依赖视觉捷径；④ 路由在闭环每 0.5s 决策、20 MLP 集成权重很小，部署成本主要在并行解码两条轨迹。
- 不可直接用于 S7/S5：无 code/weights/data（项目页 Code Coming soon；GitHub 0）；仅 HUGSIM 3DGS（非 CARLA）+ 开环；无 CARLA0.9.16/B2D 0.0.4/fixed-rig 6V 标定/雷达/fixed-rig 推理延迟；Clutch 需 VLA 内部激活与两条轨迹，对当前单前视 SafeDriveVLA fallback 需改接口/实测延迟，且无 S5 work-zone/active_scenarios/ConstructionObstacle/InvadingTurn/LEAD 集成。**不改变 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_clutch_contract.py` 已运行通过（CPU-only 元数据/论文/项目页检查，无 GPU/权重/数据/模型）：
- 快照仅 4 个元数据文件；无 `code/`、无 `cpu_check_output.txt`；无 `__pycache__`/`.pyc`。
- 事实文件：`repos/ad_models/clutch/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.06901v1、2026-12-04、cs.CV、Project Website comments、HTML 19 编号表/12 图、paper CC BY 4.0、8 作者/2 单位；
- 无公开 code/weights/data：项目页 Paper/arXiv/Code disabled Coming soon、仅 Videos；GitHub 精确标题搜索 0；snapshot 4 元数据文件；
- 方法/Table 1–4/S1–S4/S7/S15 数值、局限与 S7/S5 边界；未实测。

### 没证明

- Clutch router、Alpamayo-CF/SFT 权重与训练、6 个外部 VLA、HUGSIM/NAVSIM/nuScenes/PhysicalAI-AV 数据、Tables 1–4/S1–S15 复现、latency/GPU/显存、CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移。**未实测**。
