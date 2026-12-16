# Agent-Guided Ensemble Planning：nuReasoning Challenge 2026 冠军方案（VLA 多样集成 + 模态内均值 + 编码代理跨模态选择；NeurIPS 2026 Workshop；arXiv nonexclusive；repo 仅报告占位无代码/无 LICENSE；VLA ensemble watchlist）

更新：2026-12-16  
来源：arXiv **2612.24279v1**（2026-12-15；cs.RO 主类 + cs.CV；**NeurIPS 2026 Workshop on World Models in Physical AI**；**nuReasoning Challenge 2026 1st Place Solution**；abs comments **8 页/3 图**；HTML **11 表/3 图**；paper **arXiv nonexclusive-distrib 1.0**；PDF ~3.47MB 未完整下载）；作者 Weicheng Zheng*（IIIS, Tsinghua University；Shanghai Qi Zhi Institute）、Qiao Sun*（Shanghai Qi Zhi Institute）、Bin Zhang（Shanghai Qi Zhi Institute）、Baoyun Wang（Tongji University）、Wenbo Wang、Fei Su、Yin Zhou（Guangzhou Automobile Group Co., Ltd.）、Hang Zhao†（IIIS, Tsinghua University；Shanghai Qi Zhi Institute；†通讯 hangzhao@mail.tsinghua.edu.cn；*共同一作）；GitHub **`Tsinghua-MARS-Lab/AgenticDrive`** commit **`58350cf422abf26889eef80d613d2915960b8031`**（2026-12-11；main；**无根 LICENSE**（GitHub API license null）；**报告占位 repo**：tree 8 entries = 6 blobs +2 trees，README.md 6,409B + 4 图片资产 + `docs/Agent-Guided_Ensemble_Planning_nuReasoning_2026.pdf` 3,290,089B，repo API size 4,285KB；README Roadmap `[x]` Technical Report/Demo Video、`[ ]` Full AgenticDrive Paper、`[ ]` Open-Source Codebase & Checkpoints；无源码/权重/checkpoint；snapshot 仅 4 元数据文件，未复制图片/PDF）；无代码/权重/数据/GPU/CARLA 本地运行（**未实测**）。  
结论先行：该文是 **nuReasoning Challenge 2026 冠军方案**（非 CARLA 环境）：挑战同时评分 **5s ego plan（NPS，75%）**与 **scene VQA（25%）**。作者把“从多模态 VLA 采样分布里选一条要执行轨迹”拆成两步：**模态内（within mode）取均值、跨模态（across modes）让编码代理选择**。五个 VLA 成员都基于 **Alpamayo 1.5 10B 视觉-语言骨干**并遵循 DriveMA：输入三个前视相机 `t−0.3..0s`、导航命令、速度、加速度、过去 1.5s ego states、route，模型先写 driving decision（纵向/横向元动作，如“slow down gently; turn left”），再写五个每秒位移，由当前速度做三次样条得到 5s 提交轨迹；采样温度 1.0。五成员各改一个设计（Table 1）：**Joint**（Alpamayo1.5，planning+VQA 联合，driving decision，权重1）；**AD-Pretrain**（AD 知识预训练再 planning，权重1）；**Object**（AD-Pretrain LoRA，写 critical objects 而非 decision，权重2）；**RL**（Joint + leave-one-out GRPO 奖励 `r_i=NPS(mean)−NPS(mean omitting i)`，权重1）；**WOD-init**（WOD-E2E DriveMA 初始化，联合 planning+VQA，权重1）。每成员采 64 条，合计 **5×64=320 条**；同一模态内取点向均值（平方误差下最小 Bayes 风险）；跨模态时用无标签几何量 `δ=min_k (1/5)Σ_t||s_{k,t}−p̄_t||` 判断均值是否落在簇间低密度区，把 δ 最大的片段送 **GPT-6.1-sol Codex CLI 隔离沙盒**中的编码代理（可见截至 t 的全部 8 相机 10Hz 过去约 10s、ego states、route、候选；工具：Python shell+绘图库与图像查看器；多轮回溯时间/在任意相机画候选/放大细节），候选包括 ensemble mean、主要簇加权均值（average linkage，4m 切，权重≥10%）、左/直/右组均值（5s 航向变化 ±30°）；代理返回 choice/ranking/reason，除非另一模态明确更好否则保留均值。VQA 推理侧：从 WOD-E2E checkpoint 联合微调 planning + **1,024,611 QA pairs**（43 类、9,888 clips、1Hz），扩展弱类型（约 200K distance、150K future-motion、115K image-region）同时保留 decision/risk/unsafe-action/numerical/text；合成 scenario/critical-component/counterfactual-risk/map/lead-vehicle/ego-motion/traffic-light 任务；packed QA 仅注意自身 + `t−1` 与 `t` 的共享 8 相机图像。结果（论文，未实测）：**Table 2 Leaderboard Final/Planning/Reasoning**：MARS Lab (ours) **0.8312/0.8292/0.8373（三项全第1）** vs HKUST VIL×DeepRoute.ai 0.8302/0.8286/0.8350、ZSD 0.8258/0.8227/0.8350、SimForge 0.8233/0.8224/0.8260、SSAD Collab 0.7691/0.7953/0.6903、NYCU_CSSP917_Lab 0.7444/0.7455/0.7410、baseline（nuVLA planning + Qwen3.5-4B reasoning SFT）0.6952/0.7294/0.5923。**Table 3 Test planning NPS**：Joint greedy **0.7845** → 64 样本均值 0.8014 → +AD-Pretrain 0.8164/+RL 0.8175 → +Object/+WOD-init 0.8199 → Object 双倍权重 0.8228 → +agent selection top 120 clips 0.8259 → **+top 480 clips 0.8292**（样本平均 +0.017、多样集成 +0.021、最分歧片段上 agent selection +0.006）。**Table 4 Test reasoning**：equal type quotas 167,660 QA → 0.7007；expanded weak types 872,057 → 0.8217；further expanded 1,024,611 + WOD-E2E fine-tune → **0.8373**（弱类型扩展 +0.121）。**样本平均/多样性**：64 样本均值比 greedy 好 +0.016/+0.017、比单样本好 +0.052（medoid 不更好）；同分布才有收益（0.8B VLA 样本仅 +0.006，DrivoR 64 proposals -0.113）；同模型第二个 64 样本 run 变化 <0.002，而两模型各 64 样本比单模型 128 样本好 +0.005；不同训练 lineage 配对最高 +0.013，共享 init/data 几乎无收益。**几何/编码代理**：方向分裂（left/straight/right 中两组各 ≥10%）出现在 **3.6%** validation clips，此时均值 0.698 vs 最佳组 0.841；按 δ 排序的 top 480 clips 覆盖 **32/36** 个分裂和 **75%** oracle 选择头寸；编码代理自己写计划在 top480 比均值差 **0.057**（计划更慢、更不像人）；让代理在 VLA 模态间选择则在 top120 得 **+0.005**（oracle +0.023），对三分之二片段保留均值、帮到片段数是害的两倍；oracle mode selection 在全部 999 validation clips 把 NPS 0.749 提到 0.820；test NPS 在 480 clips 见顶，更多错误切换抵消剩余头寸。局限：**nuReasoning Challenge 开放环 5s ego plan NPS 75% + scene VQA 25%**，非 CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；repo 仅报告占位无源码/权重/checkpoint/无根 LICENSE，Roadmap 全量 AgenticDrive paper/codebase/checkpoints 均未完成；依赖 10B Alpamayo1.5、WOD-E2E/DriveMA/DrivoR、nuReasoning 挑战数据、专有 GPT-6.1-sol Codex CLI 沙盒（8 相机 10Hz 约 10s 历史）；代理自己写计划更差，选择收益仅在 top120–480 分歧片段且有限；无本地 GPU/API/数据/权重运行。**S7/S5 VLA 集成规划/代理式模态选择 watchlist**（10B VLA×64 样本、模态内均值、无标签分裂 δ、跨模态工具代理；可借鉴 S7/S5 test-time compute、跨模态轨迹选择与 VQA 数据配比；非 S7 fixed-rig 可部署/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Agent-Guided Ensemble Planning: nuReasoning Challenge 2026 1st Place Solution** |
| arXiv/状态 | **2612.24279v1**（2026-12-15；cs.RO/cs.CV；**NeurIPS 2026 Workshop on World Models in Physical AI**；**nuReasoning Challenge 2026 1st place**；abs comments 8 页/3 图；HTML 11 表/3 图；paper arXiv nonexclusive-distrib 1.0；PDF ~3.47MB 未完整下载） |
| 作者/单位 | Weicheng Zheng*（IIIS, Tsinghua University；Shanghai Qi Zhi Institute）、Qiao Sun*、Bin Zhang（Shanghai Qi Zhi Institute）、Baoyun Wang（Tongji University）、Wenbo Wang、Fei Su、Yin Zhou（Guangzhou Automobile Group Co., Ltd.）、Hang Zhao†（IIIS, Tsinghua；Shanghai Qi Zhi；通讯）；*共同一作 |
| 仓库/许可 | `https://github.com/Tsinghua-MARS-Lab/AgenticDrive` commit `58350cf422abf26889eef80d613d2915960b8031`（2026-12-11）；**无根 LICENSE**（GitHub API null）；**报告占位 repo**：README+4 图片资产+技术报告 PDF，tree 8 entries/6 blobs，无源码/权重/checkpoint；README Roadmap 仅报告/视频完成，Full AgenticDrive Paper/Open-Source Codebase & Checkpoints 未完成；snapshot 4 元数据文件 |
| 运行/数据 | nuReasoning Challenge 2026（5s ego plan NPS 75% + scene VQA 25%）；5×Alpamayo1.5 10B DriveMA VLA 成员×64 样本；编码代理 GPT-6.1-sol Codex CLI 沙盒（8 相机 10Hz 约 10s+ego/route/候选）；WOD-E2E/DriveMA/DrivoR/nuReasoning 数据；无本地 GPU/API/数据/权重/CARLA |

---

## 2. 方法/结果（论文，未实测）

- **方法/协议**：见上（5 成员 VLA 集成、模态内均值、5×64=320 样本、δ 分裂检测、候选簇/左直右组、编码代理工具选择、VQA 1,024,611 QA 数据配比）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 2 官方 leaderboard | MARS Lab **0.8312/0.8292/0.8373**（Final/Planning/Reasoning，均第1）；HKUST VIL×DeepRoute 0.8302/0.8286/0.8350；ZSD 0.8258/0.8227/0.8350；SimForge 0.8233/0.8224/0.8260；baseline 0.6952/0.7294/0.5923 | 三项全第一 |
| Table 3 test planning | Joint greedy 0.7845→mean64 0.8014→+AD-Pretrain 0.8164/+RL 0.8175/+Object/+WOD-init 0.8199→Object×2 0.8228→agent top120 0.8259→top480 0.8292 | 均值+0.017、多样集成+0.021、agent +0.006 |
| Table 4 test reasoning | 167,660 QA 0.7007→872,057 QA 0.8217→1,024,611 QA+WOD-E2E 0.8373 | 弱类型扩展 +0.121 |
| 样本平均/多样性 | 64 均值 >greedy +0.016/+0.017、>单样本 +0.052；0.8B VLA +0.006/DrivoR -0.113；两模型64+64 >128单模型 +0.005；不同lineage +0.013 | 同分布平均、差异须来自训练 |
| 几何/代理/局限 | 方向分裂 3.6% val，mean .698 vs best group .841；δ top480 32/36 分裂/75% oracle 头寸；代理自写计划 -0.057 top480；代理选模态 +0.005 top120（oracle+.023）；oracle all999 .749→.820；test峰值480；开放环 nuReasoning/VQA；repo 报告占位无代码/checkpoint/无 LICENSE；10B/专有GPT-6.1-sol沙盒；非 CARLA/S7/S5 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：arXiv comment 链接 `https://github.com/Tsinghua-MARS-Lab/AgenticDrive`，但 repo 仅报告占位：tree 8 entries（README.md 6,409B + 4 图片资产 + `docs/Agent-Guided_Ensemble_Planning_nuReasoning_2026.pdf` 3,290,089B），repo size 4,285KB；**无根 LICENSE**（GitHub API license null）；README Roadmap `[x]` Technical Report/Demo Video、`[ ]` Full AgenticDrive Paper、`[ ]` Open-Source Codebase & Checkpoints；无源码/权重/checkpoint；snapshot 仅 4 元数据文件；`test_agent_guided_ensemble_contract.py` 通过；paper **arXiv nonexclusive-distrib 1.0**；外部 Alpamayo1.5/WOD-E2E/DriveMA/DrivoR/GRPO/nuReasoning/GPT-6.1-sol/Codex CLI 条款独立；无代码/权重/数据/GPU/CARLA 本地运行。
2. **代码级边界**：无源码可 AST/执行/复现；Table1–11/leaderboard/test planning/reasoning/样本平均/几何/agent selection 仅论文报告；无法核验 VLA 成员训练、δ 分裂检测、Codex CLI 沙盒工具或挑战提交流程；repo 无 LICENSE，不可再分发/复用其资产。
3. **边界**：开放环 nuReasoning Challenge（5s ego plan NPS 75% + scene VQA 25%），非 CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD；依赖 10B Alpamayo1.5 五成员×64 样本与专有编码代理沙盒；输入为三前视相机/route/ego state（代理沙盒 8 相机 10Hz 约 10s），非 S7 fixed-rig 传感器契约；无 S7/S5 部署。

---

## 4. 对 S7/S5 的判断

**S7/S5：VLA 集成规划/代理式模态选择 watchlist，不是部署候选/教师。**
- 可借鉴：① 将轨迹分布提取拆成“模态内平均（多模型误差去相关）+ 跨模态选择（编码代理用工具回看多相机/时间/画轨迹）”，避免跨左右转均值落入不安全折中；② 无标签几何量 δ 找模态分裂片段，避免对全量 clip 调用昂贵代理；③ 让代理“选模态而非自己写计划”（代理自写计划 -0.057，但选模态 top120 +0.005），并保留均值作为默认；④ 数据配比对 VQA 推理影响巨大（弱类型扩展 +0.121）；⑤ 明确开放环挑战、无代码/权重、10B/专有沙盒与有限选择收益 caveat。
- 不可直接用于 S7/S5：开放环 5s 规划/VQA 挑战非闭环控制/CARLA0.9.16/B2D/S5 work-zone；无代码/权重/checkpoint（repo 仅报告占位无 LICENSE）；10B×5 VLA + GPT-6.1-sol 工具沙盒算力/延迟/数据未测；非 S7 planner/S5 教师；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_agent_guided_ensemble_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/元数据 + repo 审计，无代码/模型/API/GPU/CARLA）：

```text
OK: Agent-Guided Ensemble Planning paper + repo-placeholder metadata/license contract check (CPU only).
  arXiv 2612.24279v1 (2026-12-15, cs.RO/cs.CV; NeurIPS 2026 Workshop on World Models in Physical AI; nuReasoning Challenge 2026 1st place; abs comments 8 pages/3 figures; HTML 11 tables/3 figures; arXiv nonexclusive-distrib 1.0; Tsinghua/Shanghai Qi Zhi/Tongji/GAC)
  repo Tsinghua-MARS-Lab/AgenticDrive commit 58350cf422abf26889eef80d613d2915960b8031 (2026-12-11); NO root LICENSE; report-only placeholder tree 8 entries README+4 image assets+technical report PDF (~4.2MB); README roadmap [x] report/demo [ ] full paper [ ] open-source codebase & checkpoints; snapshot 4 metadata files; no code/weights/data/GPU/CARLA
  method: five diverse Alpamayo1.5 10B DriveMA VLA members x64 samples (Joint/AD-Pretrain/Object LoRA weight2/RL GRPO leave-one-out/WOD-init) on 3 front cameras t-0.3..0s + nav/speed/acc/past1.5s ego/route -> 5s plan; pointwise mean within mode; label-free split delta=min_k 1/5 sum||s_k-pbar||; candidates mean/clusters/left-straight-right groups; coding agent GPT-6.1-sol Codex CLI sandbox 8 cameras 10Hz ~10s+ego/route/candidates with Python shell/drawing library+image viewer picks mode; VQA 1,024,611 QA pairs/43 types/9,888 clips expanded weak types
  results (paper): Table2 leaderboard MARS Lab .8312/.8292/.8373 (1st) vs HKUST VILxDeepRoute .8302/.8286/.8350/ZSD .8258/.8227/.8350/SimForge .8233/.8224/.8260/baseline .6952/.7294/.5923; Table3 test planning Joint greedy .7845 -> mean64 .8014 -> +AD-Pretrain .8164/+RL .8175/+Object+WOD-init .8199 -> Object double weight .8228 -> agent top120 .8259 -> top480 .8292; Table4 reasoning equal quotas .7007/expanded weak .8217/further expanded 1,024,611+WOD-E2E .8373; averaging64 >greedy +.016/+.017 >one sample +.052; two-model 64+64 >128 one +.005; direction splits3.6% val mean.698 vs best.841; δ top480 32/36 splits/75% oracle headroom; agent own plan -.057 top480; mode choice +.005 top120 (oracle+.023) keeps mean2/3 helps twice as many; test NPS peaks480
  caveats open-loop nuReasoning Challenge not CARLA0.9.16/B2D/fixed-rig6V/S5; report-only repo no code/weights/checkpoints/no LICENSE; 10B Alpamayo1.5/challenge data/proprietary GPT-6.1-sol sandbox; agent plans worse; selection gains limited; VLA ensemble/agentic mode-selection watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/agent_guided_ensemble/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.24279v1、cs.RO/cs.CV、NeurIPS 2026 Workshop、nuReasoning Challenge 1st、abs comments 8 页/3 图、HTML 11 表/3 图、arXiv nonexclusive-distrib 1.0、作者/单位；
- GitHub commit `58350cf...`、repo 无根 LICENSE、报告占位（README+4 图片+PDF，无源码/权重/checkpoint）、Roadmap 未完成项；
- 方法/结果/样本平均/几何/代理行为/无 CARLA0.9.16/B2D/S7/S5 边界。

### 没证明

- AgenticDrive 源码/checkpoint 发布、VLA 成员训练/δ 分裂/Codex 沙盒工具/挑战提交流程复现、Table1–11/leaderboard/planning/reasoning 复现、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.24279>
- <https://github.com/Tsinghua-MARS-Lab/AgenticDrive>
- `repos/ad_models/agent_guided_ensemble/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_agent_guided_ensemble_contract.py`
