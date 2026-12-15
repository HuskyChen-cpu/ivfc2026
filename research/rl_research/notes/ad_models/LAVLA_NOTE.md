# LaVLA：证据–动作链接的潜在推理 VLA（NAVSIM v1 PDMS 89.6 / +Planner 90.2；PAI-AV 1.21/3.88m；AlpaSim 300 闭环 0.16/0.25；paper-only 无代码/权重、3 相机×4 帧/非 CARLA/无 S5，VLA latent-reasoning watchlist）

更新：2026-12-16  
来源：arXiv **2612.21471v1**（2026-12-14，11 页/7 图/7 表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）、论文 PDF/abs 审计。**paper-only：arXiv abs/PDF 未发现 repo/代码/权重/项目链接；GitHub 标题检索 0 匹配（2026-12-16）**；未下载权重/数据；无本地 GPU/CARLA/NAVSIM/PAI-AV/AlpaSim 运行；结果均为论文报告（**未实测**）。  
结论先行：LaVLA 针对显式 CoT 需逐 token 生成推理文本增加解码开销、而 latent CoT 对完整 trace 统一重建又不区分规划相关性 token 的问题，提出从 **evidence–action links**（连接视觉证据与 ego 动作/驾驶约束，如“行人出现→减速让行”）学习潜在推理：(1) 监督构造：用 **GPT-6-Astra** 作为 instructor/extractor/verifier、**Qwen-Drive-1.0-4B** 写/修 trace 的 generate–verify–revise pipeline；原始 trace 平均 26.68 blocks PDMS 85.6，抽取 evidence-action links 缩短到 5.03 blocks PDMS 86.8（block 级事实错误 12.58%→3.90%），完整 pipeline 5.27 blocks **88.2 PDMS**（同长度比仅抽取 links +1.4）；(2) 架构/训练：主 VLM **Qwen-Drive-1.0-4B**，输入 **12 张图**（front/front-left/front-right 3 相机 × 当前+3 历史帧，2Hz 覆盖 1.5s）+ ego history + navigation command，预测 4s **8 waypoints**；附加 **K=8 latent tokens** 单次 prefill；辅助 **Qwen3.5-0.8B** 文本 decoder 仅从线性投影 latents 重建证据–动作监督 trace（训练时无视觉特征 prefix；推理不需要 decoder/reference trace/reconstruction weights，也不生成显式推理文本）；无需未来帧视觉监督；(3) 容量受限 decoder：0.8B/2B/4B 中 4B 重建 loss 更低（train 0.482 vs 0.597）但 PDMS 更差（79.64 vs 83.05）、ADE 更差（1.28 vs 1.10），因此选 0.8B；去掉 visual prefix 在 uniform CE 下提升 4B 86.1→87.7、0.8B 87.4→88.2；(4) evidence-oriented reconstruction weights 结合 mismatched-latent 概率 p^α 与 mismatch loss（α=0.5、stop-gradient/per-trace normalization，λ=0.1）——uniform 88.2、p^α 89.2、mismatch-loss 88.8、组合 **89.6**（Ḡ 0.585→1.406）；三阶段训练：LoRA 微调主 VLM（rank8/scale16，vision encoder/visual alignment 冻结）、训练 auxiliary decoder、三模块联合（epochs 1/1/5，约 3/3.5/20h；16×NVIDIA A800-SXM4-80GB，batch64，lr1e-4，85,109 训练样本/数据集，NAVSIM 18,179 val/12,146 test；NAVSIM/PAI-AV 分别训练）；LaVLA+Planner 在三阶段后用 query+latent hidden states 模仿学习训练 diffusion planner。结果（论文，未复现）：**NAVSIM v1 navtest** **LaVLA PDMS 89.6**（NC98.7/DAC98.9/TTC95.9/Comfort100/EP84.5，超 OneVL 88.8 +0.8、Qwen-Drive-SFT-VQA 86.0 +3.6），**LaVLA+Planner 90.2**（NC98.9/DAC96.1/TTC95.9/Comfort100/EP86.2，超 Qwen-Drive-SFT 88.2 +2.0、DiffusionDrive 88.1）；**PAI-AV open-loop（OneVL 700 帧 test）**：LaVLA 2.58/7.49m ADE/FDE（差于 Qwen-Drive-SFT 1.32/3.97，略好于 OneVL 2.62/7.53），**LaVLA+Planner 1.21/3.88m** 最优（vs Qwen-Drive-SFT 1.32/3.97、Cosmos-Reason 2.86/7.42、Coconut3.29/9.48、SIM-CoT3.40/9.85、SFT-VQA5.49/10.72）；**AlpaSim 300 个 PAI-AV-NuRec 26.02 闭式场景**：LaVLA+Planner CER all37.7/at-fault17.3、OR20.0、progress40.0%、Score all0.16/at-fault0.25（LaVLA 38.3/17.7/23.7/39.7/0.11/0.20；OneVL 48.0/26.0/10.0/36.0/0.12/0.17；QD-VQA 40.0/12.0/26.0/36.5/0.09/0.17；QD-SFT 58.7/13.3/41.3/36.2/0.10/0.19）——LaVLA+Planner 总体/at-fault Score 与 progress 领先且总体 CER/OR 优于 QD-SFT，但 at-fault CER 17.3 差于 QD-SFT13.3/QD-VQA12.0，OR20.0 高于 OneVL10.0。**审计/边界**：**无代码/权重/项目链接**；无显式 Limitations 章节；自回归 LaVLA 在 PAI-AV 差于 Qwen-Drive-SFT；output mechanism（自回归 vs diffusion planner）与闭式指标表现不一致；每数据集分别训练；16×A800 重训练；依赖 Qwen-Drive-1.0-4B、Qwen3.5-0.8B、GPT-6-Astra、NAVSIM v1、PAI-AV/NuRec 26.02、AlpaSim；**3 前视相机×4 帧（12 图）非 S7 fixed-rig 6V 1600×900+LiDAR/radar、非 CARLA 0.9.x**；无 S5 work-zone/教师；未实测；**VLA latent reasoning 研究 watchlist**（对 SafeDriveVLA/Orion-Lite VLA 效率/潜在推理有参考），不改 S7 6V 顺序/SafeDriveVLA fallback。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **LaVLA: Learning Latent Reasoning from Evidence–Action Links in Autonomous Driving** |
| arXiv/状态 | **2612.21471v1**（2026-12-14；11 页/7 图/7 表；cs.CV）；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明 |
| 作者/单位 | Dongqian Guo*/Yucheng Zhou*（SKL-IOTSC, Department of AI, University of Macau）、Xingtai Gui/Jikai Wang（University of Macau）、Wencheng Han（Shandong University）、Zhongying Qiu（Farizon Commercial Vehicle Technology Co., Ltd.）、Jianfei Yang（University of Macau）、Jianbing Shen（University of Macau，通讯）；* 共同一作 |
| 代码/权重 | **paper-only，无公开 repo/代码/权重/项目链接**（arXiv abs/PDF 未发现；GitHub 检索 0 匹配）；无 commit/LICENSE/checkpoint；无本地运行/下载 |
| 许可 | 论文 arXiv nonexclusive-distrib 1.0；无代码/权重许可可审计；Qwen-Drive-1.0-4B/Qwen3.5-0.8B/GPT-6-Astra/NAVSIM/PAI-AV/NuRec/AlpaSim 条款独立 |

---

## 2. 方法/评测/结果

- **Evidence–action supervision**：GPT-6-Astra instructor 抽取视觉证据/核验，Qwen-Drive-1.0-4B writer/revise；raw 26.68 blocks PDMS85.6 → links 5.03 blocks PDMS86.8（block factual error 12.58%→3.90%）→ full 5.27 blocks PDMS88.2；block 类型 B_ans/B_irr/B_rel/B_link。
- **Model/training**：Qwen-Drive-1.0-4B + K=8 latent tokens + Qwen3.5-0.8B latent-only decoder（训练用，无 visual prefix）；输入 3 相机×4 帧=12 图 + ego history + nav command→4s 8 waypoints；三阶段 LoRA rank8/scale16（vision/alignment 冻结）→decoder→joint（λ=0.1, α=0.5），epochs1/1/5，16×A800，batch64，lr1e-4，85,109 样本/数据集；LaVLA+Planner diffusion planner 模仿学习；推理无 decoder/推理文本/未来帧。
- **结果（论文，未复现）**：

| 基准 | LaVLA | LaVLA+Planner | 对照 |
|---|---:|---:|---|
| NAVSIM v1 PDMS | **89.6**（NC98.7/DAC98.9/TTC95.9/C100/EP84.5） | **90.2**（NC98.9/DAC96.1/TTC95.9/C100/EP86.2） | OneVL88.8、Qwen-Drive-SFT88.2、DiffusionDrive88.1、SFT-VQA86.0 |
| PAI-AV ADE/FDE（m） | 2.58/7.49 | **1.21/3.88** | Qwen-Drive-SFT1.32/3.97；OneVL2.62/7.53；Cosmos-Reason2.86/7.42；Coconut3.29/9.48；SIM-CoT3.40/9.85；SFT-VQA5.49/10.72 |
| AlpaSim 300 闭式（CER all/at-fault、OR、Prog%、Score all/at-fault） | 38.3/17.7、23.7、39.7、0.11/0.20 | 37.7/17.3、20.0、40.0、**0.16/0.25** | OneVL48.0/26.0、10.0、36.0、0.12/0.17；QD-VQA40.0/12.0、26.0、36.5、0.09/0.17；QD-SFT58.7/13.3、41.3、36.2、0.10/0.19 |

- 消融：decoder capacity 0.8/2/4B → PDMS 83.05/81.03/79.64、ADE 1.10/1.17/1.28（重建 loss 4B 更低但规划更差）；decoder design 4B vision+CE86.1→4B no-vision CE87.7→0.8B vision+CE87.4→0.8B no-vision CE88.2→4B ours88.5→0.8B ours89.6；weights uniform88.2/p^α89.2/ℓ̃88.8/组合89.6（Ḡ0.585→1.406）。

---

## 3. 代码/许可/审计

1. **paper-only**：无代码/权重/项目链接；GitHub 检索 0；无本地运行/下载。
2. **许可/依赖**：论文 arXiv nonexclusive-distrib 1.0；无代码/权重许可；Qwen-Drive-1.0-4B、Qwen3.5-0.8B、GPT-6-Astra、NAVSIM v1、PAI-AV/NuRec 26.02、AlpaSim 条款独立；未下载。
3. **边界/局限**：无显式 Limitations 章节；自回归 LaVLA PAI-AV ADE/FDE 差于 Qwen-Drive-SFT；AlpaSim at-fault CER 17.3 差于 QD-SFT13.3/QD-VQA12.0、OR20.0 高于 OneVL10.0；输出机制/闭式指标不一致；每数据集分训；16×A800 重训练；3 前视相机×4 帧（12 图）非 S7 fixed-rig 6V 1600×900+LiDAR/radar、非 CARLA 0.9.x；无 S5 work-zone/教师；未实测。

---

## 4. 对 S7/S5 的判断

**S7：VLA latent-reasoning 研究 watchlist，不是部署候选。**
- 可借鉴：① 用 latent tokens 替代显式 CoT 文本解码（推理不需要 decoder/推理文本/未来帧视觉监督），对 SafeDriveVLA/Orion-Lite/DriveZip 等 VLA 效率/潜在推理有方法参考；② evidence–action link 监督构造/容量受限 decoder/evidence-oriented reconstruction weights（NAVSIM 89.6/90.2 PDMS，PAI-AV 1.21/3.88m，AlpaSim progress40.0%）；③ 闭式指标显示 at-fault/OR 权衡，提醒不能只看一个 Score。
- 不可直接用于 S7：无代码/权重；3 相机×4 帧（3 前视）输入非 S7 fixed-rig 6V 1600×900+LiDAR/radar；非 CARLA/Bench2Drive 闭环（NAVSIM/PAI-AV/AlpaSim）；at-fault CER/OR 部分基线更好；16×A800 训练；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD 场景语义/教师证据。

---

## 5. CPU-only 校验

`experiments/ad_models/test_lavla_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/NAVSIM/PAI-AV/AlpaSim/权重）：

```text
OK: LaVLA paper/license/contract check (CPU only).
  arXiv 2612.21471v1 (2026-12-14, 11 pages/7 figures/7 tables, cs.CV; arXiv nonexclusive-distrib 1.0; no venue; Univ Macau/Shandong/Farizon)
  paper-only: no repo/code/weights/URL (GitHub search 0); Qwen-Drive-1.0-4B + Qwen3.5-0.8B + GPT-6-Astra/NAVSIM/PAI-AV/AlpaSim not downloaded/run
  evidence-action link supervision (raw26.68 blocks/85.6 -> 5.03/86.8 -> full 5.27/88.2 PDMS); 8 latent tokens; Qwen3.5-0.8B latent-only decoder
  12 images (3 front cams x current+3 history @2Hz/1.5s)+ego+nav -> 8 waypoints/4s; 3-stage LoRA/decoder/joint; 16xA800; lambda0.1 alpha0.5
  NAVSIM v1 PDMS 89.6 (LaVLA)/90.2 (+Planner) vs Qwen-Drive-SFT 88.2; PAI-AV ADE/FDE 2.58/7.49 and 1.21/3.88 (+Planner) vs 1.32/3.97
  AlpaSim 300 closed-loop: +Planner Score0.16/0.25, progress40.0%, CER all37.7/at-fault17.3; at-fault CER worse than QD-SFT13.3/QD-VQA12.0
  no CARLA/6V fixed-rig+radar/LiDAR, no S5; 3-camera input; no code/weights; VLA latent reasoning watchlist; 未实测
```

事实文件：`repos/ad_models/lavla/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.21471v1、11 页/7 图/7 表、cs.CV、无 venue、8 作者/澳门大学/山东大学/远程商用车、paper arXiv nonexclusive-distrib 1.0；
- paper-only 无代码/权重/项目链接（GitHub 检索 0）；
- evidence–action links、GPT-6-Astra+Qwen-Drive 监督构造、K=8 latent tokens、Qwen3.5-0.8B latent-only decoder、三阶段训练、NAVSIM/PAI-AV/AlpaSim 结果与消融、局限；
- 无 CARLA/6V/radar/LiDAR/S5、无代码权重/无本地运行的边界。

### 没证明

- 代码/权重/训练复现与许可；CARLA 0.9.x/S7 fixed-rig 6V+radar/LiDAR 或 S5 迁移；at-fault/OR 同时最优；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.21471>
- <https://arxiv.org/pdf/2612.21471>
- `repos/ad_models/lavla/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_lavla_contract.py`
