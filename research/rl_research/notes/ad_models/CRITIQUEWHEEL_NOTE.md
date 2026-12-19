# CritiqueWheel：用失败特权的自蒸馏训练驾驶 VLA（Stanford/UT Austin/Waymo；从 base VLA 轨迹失败挖掘 hard examples，VLM 基于 ground-truth 轨迹生成文本 critique，同容量特权 teacher 以 failed trajectory+critique 为 teacher-only context，经特权信息瓶颈 KL 正则向冻结 unprivileged base VLA，再蒸馏到仅用部署输入的同容量 student；WOD-E2E ADE 2.42m/RFS 8.11，NAVSIM Qwen/Gemma PDMS 87.0/86.7，NAVSIM-v2 EPDMS 90.4；paper CC BY 4.0；无公开 code/weights/独立项目 repo，snapshot 4 元数据文件；S7/S5 driving VLA 失败纠正/特权自蒸馏后训练 watchlist）

更新：2026-12-17  
来源：arXiv **2612.02720v1**（2026-12-01；cs.AI 主类 + cs.CV/cs.RO；无 comments/journal ref；HTML **7 图/5 表**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；作者 Milan Ganai（Computer Science Department, Stanford University；work done at Waymo）、Brett Barkley（Department of Electrical and Computer Engineering, University of Texas at Austin；work done at Waymo）、Katie Luo、Dragomir Anguelov、Mingxing Tan、Payam Nikdel、Kaylee Burns（Waymo LLC）；项目/代码：作者个人页 `https://milanganai.github.io` 仅列 CritiqueWheel/arXiv 链接，**无独立项目页/公开实现/权重/数据 repo**；GitHub 精确标题检索 total_count **0**（搜索 "CritiqueWheel" 仅 2 个无关短篇小说 critique web app）。Snapshot 4 元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`），无 `code/`、无 `cpu_check_output.txt`；无权重/数据/PDF 下载。

结论先行：开源 driving VLA 在困难场景会系统性犯错，而继续监督训练甚至加重失败。**CritiqueWheel** 把模型自身失败转化为特权监督：先预训练 driving VLA，rollout 挖掘差轨迹（ADE 超阈值 γ=训练均值 ADE；WOD-E2E 阈值 2.5m；NAVSIM v1 PDMS≤85；NAVSIM v2 EPDMS≤80），由 VLM critic（base VLM Qwen3-VL-2B-Instruct/Gemma-4-E2B-Instruct）输入场景、失败轨迹和投影到图像的 ground-truth 轨迹，生成指出主要错误/场景证据/目标修正的文本 critique；用与 student 同容量、由 base VLA 初始化的 privileged teacher 在 hard examples 上以 `z=(failed trajectory, critique)` 为 teacher-only context；**特权信息瓶颈**用 KL 沿 ground-truth 轨迹前缀把 teacher 正则向冻结的原始 unprivileged base VLA（β=10 for WOD-E2E Tables II/III；β=0.1 for NAVSIM Tables IV/V per appendix text），防止 teacher 过度依赖 student 部署时看不到的信息；student 与 teacher 同容量但独立从 base VLA 初始化，只接收标准部署输入，在 hard examples 用 forward-KL KD 匹配 teacher token 分布、easy examples 保留标准监督轨迹训练；teacher 在 student 优化期间固定；部署不需要 privileged inputs/critique。关键发现：**最准确的特权 teacher 不一定是最佳蒸馏目标**，中间 β 平衡纠正反馈利用与可蒸馏性；支持 4 轮迭代 failure mining/critique/privileged teacher/student distillation（每轮新 student 作为下一轮 base VLA，重新挖掘失败/生成 critique；compute-matched SFT 每轮获得与 teacher+student 合计相同优化预算）。结果（HTML v1，**未实测**）：Table I WOD-E2E test ADE/RFS：HMVLM 3.07/7.74；AutoVLA 2.96/7.56；Poutine 2.74/7.99；Qwen-Driving-1.0 reasoning 2.65/7.78、RL 2.67/7.91；MindVLA-U1 2.67/7.77、RL 2.66/7.87；Gemma-4 VL 2B VLA 2.55/7.97；Continued SFT 2.64/7.92；Reasoning about Critique 2.52/7.97；Privileged SD 2.48/7.99；**Privileged SD w/IB 2.42/8.11**。Table II WOD-E2E val 特权上下文（ADE/FDE/RFS）：unprivileged self-distillation 3.08/7.72/7.96；failed trajectory 3.03/7.61/7.98；future-trajectory description 3.05/7.63/8.00；**failed trajectory+critique 2.95/7.38/8.06**。Table III held-out WOD-E2E val N=479：无 IB KD Fwd 3.05/7.63/8.00、KD Rev 3.00/7.51/8.00、OPSD Fwd 3.01/7.56/7.99、OPSD Rev 2.99/7.57/7.97；**有 IB KD Fwd 2.95/7.38/8.06**、KD Rev 3.00/7.48/8.01、OPSD Fwd 3.03/7.64/7.99、OPSD Rev 3.04/7.67/7.99。Table IV NAVSIM v1 PDMS：Qwen3-VL-2B base 86.1→Continued SFT 86.6→Privileged SD 86.8→**w/IB 87.0**；Gemma-4-E2B base 84.6→84.9→85.8→**86.7**；参考 DiffusionDrive 88.1、ReCogDrive 86.8、Hydra-MDP 86.5、Epona 86.2、DRAMA 85.5、TransFuser 84.0、SpanVLA 82.1、AutoVLA 80.5。4 轮迭代（Fig.6）：Qwen/Gemma 多轮 PDMS 继续提升，早期增益最大、后续变小但总体持续（diminishing returns 非立即饱和）；compute-matched SFT 也提升但更早平台且低于 privileged SD；bottlenecked 变体全程最强。Table V NAVSIM-v2 navtest（更正后官方 EPDMS 实现；EPDMS* 旧实现不报）：Qwen3-VL-4B base 87.8→SFT 87.9→Privileged SD 88.0→**w/IB 90.4**（NC98.8/DAC98.4/DDC99.6/TLC99.8/EP86.1/TTC98.0/LK97.6/HC98.4/EC87.8）；参考 DiffusionDriveV2 87.5、DriveWorld-VLA 86.8、DriveVLA-W0 86.1、ReCogDrive 83.6、SGDrive 86.2、DriveLaW 88.6、Latent-WAM 89.3、DriveFuture 89.9、SimWAM 90.2。局限（Discussion/Conclusion，无独立 Limitations 章节）：特权瓶颈是经验机制非正式 distillability 刻画，需直接度量 teacher 对特权上下文依赖并跨架构/数据集/域验证；critique 依赖 ground-truth 轨迹，只能作为离线训练监督而非可部署安全信号；failure mining 依赖当前 base policy 和 hard-example 阈值；迭代实验仅 4 轮重挖失败，在线 re-mining/更长时域是开放扩展；WOD-E2E/NAVSIM 开环/伪闭环提升不证明真实驾驶安全、分布偏移鲁棒性或部署就绪，CritiqueWheel 需与闭环验证/运行时安全系统/人类监督互补；无公开 code/weights/data；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD。**S7/S5 driving VLA 失败纠正/特权自蒸馏后训练方法 watchlist**，不是策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Learning from Failures via Privileged Self-Distillation in VLAs for Autonomous Driving** |
| arXiv/状态 | **2612.02720v1**（2026-12-01；cs.AI 主类+cs.CV/cs.RO；无 comments/journal ref；HTML 7 图/5 表；PDF 未下载；paper **CC BY 4.0**） |
| 作者/单位 | Milan Ganai（Stanford CS；Waymo 期间工作）、Brett Barkley（UT Austin ECE；Waymo 期间工作）、Katie Luo、Dragomir Anguelov、Mingxing Tan、Payam Nikdel、Kaylee Burns（Waymo LLC） |
| 代码/许可 | **无公开实现 code/weights/独立项目 repo**：arXiv/HTML 无 code 链接；作者个人页 `https://milanganai.github.io` 仅列论文/arXiv；GitHub 精确标题搜索 0（"CritiqueWheel" 仅无关小说 critique web app）；paper **CC BY 4.0**；外部 Qwen3-VL/Gemma-4/WOD-E2E/NAVSIM 条款独立；snapshot 4 元数据文件（无 `code/`、无 `cpu_check_output.txt`） |
| 方法/评测 | driving VLA 失败挖掘（hard threshold WOD-E2E 2.5m/NAVSIM v1 PDMS≤85/NAVSIM v2 EPDMS≤80）+ VLM GT-informed 文本 critique → 同容量 privileged teacher（failed traj+critique teacher-only context）+ 特权信息瓶颈 KL 向 frozen unprivileged base VLA → 独立同容量 student 仅部署输入（hard 用 forward-KL KD，easy 标准监督；无特权推理）；KD vs OPSD、forward/reverse KL、β 消融、4 轮迭代；WOD-E2E/NAVSIM/NAVSIM-v2；Qwen3-VL-2B/Gemma-4-E2B/Qwen3-VL-4B 骨干 |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **CritiqueWheel 流程**：base VLA pretrain → 训练集 rollout 找 hard examples（ADE > γ=训练均值；WOD-E2E 2.5m；NAVSIM v1 PDMS≤85；NAVSIM v2 EPDMS≤80）→ base VLM critic 输入 scene+failed trajectory+ground-truth trajectory（投影到图像）生成 textual critique（主要错误/场景证据/目标修正）→ privileged teacher（base VLA 初始化，同容量）只看 hard examples + privileged `(failed traj,critique)`，加 privileged information bottleneck KL 拉向 frozen 原始 unprivileged VLA（Eq.8；β=10 WOD-E2E Tables II/III，β=0.1 NAVSIM Tables IV/V）→ unprivileged student（独立从 base VLA 初始化，同容量）只看部署输入；hard examples forward-KL KD 匹配 teacher token 分布（ground-truth 轨迹前缀），easy examples 标准监督轨迹 loss；teacher 固定；推理无 critique/特权输入。
- **基线与消融**：compute-matched Continued SFT、Unprivileged Self-Distillation、Reasoning about Critique、Failed trajectory only、Future-trajectory description、KD（训练轨迹）vs OPSD（student 采样轨迹）、forward/reverse KL、w/wo IB、β 扫描；4 轮迭代（每轮新 student 作 base VLA，重挖失败/重生成 critique；SFT 每轮匹配 teacher+student 合计 compute）。
- **结果表**：见上（Table I–V 数值全部核对）；核心：WOD-E2E test Privileged SD w/IB **2.42m ADE / 8.11 RFS**（base 2.55/7.97；SFT 2.64/7.92）；WOD val failed traj+critique **2.95/7.38/8.06**；NAVSIM Qwen2B **87.0 PDMS**/Gemma **86.7**（base 86.1/84.6）；NAVSIM-v2 Qwen4B **90.4 EPDMS**（base 87.8；SFT 87.9；SD 88.0）；4 轮迭代 PDMS 持续提升/早期大后期小、SFT 早平台、bottleneck 全程最强。
- **局限**：特权瓶颈经验非正式；critique 依赖 GT 轨迹→离线训练监督非部署安全信号；failure mining 依赖 base policy/阈值；仅 4 轮迭代、在线 re-mining/长时域未做；WOD-E2E/NAVSIM 开环/伪闭环不证明真实安全/分布偏移/部署就绪；无公开 code/weights/data；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5/LEAD。

---

## 3. 代码/项目页审计/边界

1. **发布状态**：无公开实现/权重/checkpoint/独立项目页；arXiv/HTML 无 code/GitHub/project 链接；作者个人页只列论文/arXiv；GitHub 精确标题搜索 0；搜索 "CritiqueWheel" 仅两个无关短篇小说 critique 应用；snapshot 4 元数据文件；无法运行/复现。
2. **许可**：paper CC BY 4.0；外部 Qwen3-VL/Gemma-4 模型、WOD-E2E、NAVSIM/NAVSIM-v2 代码/数据各自条款；未下载/核验。
3. **边界**：评测为 WOD-E2E 开环与 NAVSIM/NAVSIM-v2 伪闭环规划，不是 CARLA 闭环；backbone 是外部 2B/4B VLA；方法需 ground-truth 轨迹生成 critique、base policy failure mining、GPU VLM/teacher/student 训练、迭代 compute；无部署时 critique/安全认证；无权重/数据/代码。

---

## 4. 对 S7/S5 的判断

**S7/S5：driving VLA 失败挖掘/ground-truth-informed critique/特权 teacher-student 自蒸馏/特权信息瓶颈/迭代失败纠正方法 watchlist，不是部署候选/教师。**
- 可借鉴：把失败诊断转成 teacher-only 特权上下文，同时让部署 student 保持无特权输入；用 KL bottleneck 拉向 frozen 原始 policy 以保护可蒸馏性；teacher 准确率 vs student transfer tradeoff；compute-matched SFT/unprivileged SD 基线；4 轮重挖失败；跨 Qwen/Gemma backbone、WOD-E2E/NAVSIM/NAVSIM-v2 验证。
- 不可直接用于 S7/S5：无公开 code/weights/data；依赖外部 VLA/WOD-E2E/NAVSIM；critique 用 GT future trajectories 不能当运行时安全信号；hard threshold 依赖 policy；瓶颈经验性；仅开环/伪闭环无真实安全/分布偏移证明；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD；不是策略/教师；**不改变 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_critiquewheel_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- 快照仅 4 元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、无 `cpu_check_output.txt`；无 `__pycache__`/`.pyc`。
- 事实文件：`repos/ad_models/critiquewheel/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.02720v1（2026-12-01，cs.AI+cs.CV/cs.RO，无 comments/journal ref，HTML 7 图/5 表，paper CC BY 4.0，7 作者/Stanford/UT Austin/Waymo）；无公开 code/weights/独立项目 repo（GitHub 精确标题 0，作者页仅论文链接）；snapshot 4 元数据文件；Tables I–V 与局限/保守 watchlist 边界。
- 方法（failure mining、GT-informed textual critique、privileged teacher、privileged information bottleneck、unprivileged student forward-KL KD、4 轮迭代）、结果未实测。

### 没证明

- 任何实现/权重/数据/复现、WOD-E2E/NAVSIM/NAVSIM-v2 指标复现、VLA 训练/蒸馏/GPU 成本、真实驾驶安全/分布偏移/部署就绪、CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移；**未实测**。
