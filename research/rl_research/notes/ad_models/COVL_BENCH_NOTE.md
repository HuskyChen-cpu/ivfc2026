# CoVL-Bench / CoVL-Drive：合作式驾驶的视觉-语言推理与规划基准（V2X-Seq 真实 V2I；CVG+BGCA/VAGRF+BEVFormer+Qwen3-VL；AAAI 2027；repo 仅 README 占位/无 LICENSE；合作式 VLM 基准 watchlist）

更新：2026-12-16  
来源：arXiv **2612.14725v1**（2026-12-09；PDF 15 页含附录；5 主+4 补充图；5 主+4 补充表；cs.AI 主类/cs.RO；paper **CC BY 4.0**；arXiv 元数据无 comments/venue；PDF ©2027 AAAI；官方 repo README 称 **AAAI 2027 accepted**）；作者 Ying Yuan*、Wenze Zhang*（北航）、Chunmian Lin†（北航）、Lei Yang（南洋理工）、Chuang Zhang（清华）、Kan Guo（北京工业大学）、Zhanwen Liu（长安大学）；公开 repo **`buaa-linx/CoVL-Bench`** commit **`eedb97ec21fd3bef144d613301b60b39624c4d6c`**（2026-12-08T06:45:28Z "Update README with project details and citation"；**仅 README.md 1 文件/2466 bytes，无 LICENSE**，GitHub API license null；README 写“Dataset Coming Soon! The official implementation and benchmark resources will be released soon.”）；无代码/数据/权重/benchmark 资源可运行，无 GPU/CARLA/数据下载；论文结果（**未实测**）。  
结论先行：CoVL-Bench/CoVL-Drive 不是 CARLA/闭环驾驶模型，而是**面向真实车-路（V2I）合作的视觉-语言推理+轨迹规划基准与 MLLM 框架**：基于真实 **V2X-Seq** 数据，用 **Gemini-3+人工** pipeline 做异视角对齐/场景语义/理由引导 Q&A/多数投票复核（接受 90.13%/修改 5.23%/拒绝 4.64%），构建 **CoVL-QA**：**>10K 视角特定场景描述、164K 开放式问答**（81.45% 唯一；六类语义：目标感知/车道定位/宏观交通/可见性/风险预测/安全规划；**45 train/21 validation scenes** 按场景划分）；16.92% 车辆问答（11,366 条）与 80.90% 动作问答（24,209 条）需要路侧补充观测，占数据集 **21.60%**。**CoVL-Drive**：Cross-View Grounding（CVG：BEV-guided context aggregation **BGCA** 按标定 C 把 ego BEV 参考点投到基础设施特征图并归一化采样；Validity-Aware Gated Residual Fusion **VAGRF** 用 sigmoid gate+phi 投影更新 ego BEV）+ Adaptive Interaction Modeling（AIM：紧凑合作 BEV token+语言指令+历史 ego 状态 token 输入 MLLM，自回归输出开放回答或 tokenized 轨迹）；两阶段训练（Stage1 BEV 目标级空间监督+ego 辅助检测；Stage2 联合微调 MLLM 下一 token 预测）；BEVFormer+Qwen3-VL，AdamW lr3e-5(MLLM)/3e-6(BEV)，5 epochs，RTX4090；推理用 Qwen3-VL-4B、规划用 Qwen3-VL-2B。论文报告：Q&A 推理平均 **60.10/31.65/30.04/58.07**（BL-1/BL-4/CIDEr/ROUGE-L；GPT Score84.72）超过 GLM4.1-9B 平均（52.70/26.85/27.91/52.17，GPT84.14）；轨迹规划 ST-P3 平均 **0.40m/0.00%**（L2/碰撞）、UniAD 平均 **0.86m/0.01%**，较 UniMM-V2X（1.34m/0.20%）平均 L2 **−35.8%**、碰撞率 **−95.0%**。**关键审计**：论文声称的官方 repo 目前**只有 README 占位**（无代码/训练/评测脚本/CoVL-QA 数据/权重/基准资源），README 明确 “Coming Soon!”；**repo 无 LICENSE**；CoVL-QA 依赖 V2X-Seq 真实数据与 Gemini-3 标注，外部条款独立且未下载；仅 45/21 场景、Q&A 含 GPT Score LLM 评审、规划为 V2X-Seq 上开环 L2/碰撞指标（非闭环 CARLA），无 S5 work-zone/LEAD；**合作式/V2X VLM 推理规划基准 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **See Together, Understand Better, Drive Smarter: A Vision-Language Reasoning and Planning Benchmark for Cooperative Autonomous Driving** |
| arXiv/状态 | **2612.14725v1**（2026-12-09；PDF 15 页含附录；5 主+4 补充图；5 主+4 补充表；cs.AI 主类/cs.RO；paper **CC BY 4.0**；arXiv 无 comments/venue 字段；PDF ©2027 AAAI；官方 repo README 称 AAAI 2027 accepted） |
| 作者/单位 | Ying Yuan*、Wenze Zhang*（Institute of Unmanned System / School of Transportation Science and Engineering, Beihang University）、Chunmian Lin†（Beihang University）、Lei Yang（Nanyang Technological University）、Chuang Zhang（Tsinghua University）、Kan Guo（Beijing University of Technology）、Zhanwen Liu（Chang'an University）；*共同一作、†通讯 |
| 代码/数据 | 论文给 `https://github.com/buaa-linx/CoVL-Bench`；**repo 仅 README.md（1 file/2466 bytes）**，commit `eedb97ec21fd3bef144d613301b60b39624c4d6c`（2026-12-08T06:45:28Z），**无 LICENSE**（GitHub API license null）；README 写 Dataset “Coming Soon!”，官方实现/benchmark 资源将发布但尚未发布；无 code/scripts/data/checkpoints 可下载/运行 |
| 依赖/数据 | CoVL-QA 构建于真实 V2X-Seq 车-路数据；标注 pipeline 用 Gemini-3 + 人工；BEVFormer + Qwen3-VL/InternVL3.5；V2X-Seq/Qwen/InternVL/Gemini-3 上游条款独立；视频/数据/权重未下载 |

---

## 2. 方法/结果

- **CoVL-QA 基准**：基于 V2X-Seq 真实车-路（V2I）数据；human-in-the-loop：异视角对齐、丰富、标注、验证；用 **Gemini-3** 抽取结构化场景语义（结合相对位置线索/先验/约束）；理由引导开放问答；评审多数投票接受 **90.13%**、修改 **5.23%**、拒绝 **4.64%**。统计：**>10K 视角特定场景描述、164K 开放式 Q&A**（81.45% 唯一）；六类语义（object awareness、lane localization、macro traffic、visibility、risk forecasting、safety planning）；场景级划分 **45 train / 21 validation scenes**；16.92% 车辆问答（11,366）与 80.90% 动作问答（24,209）需路侧补充观测（合计 **21.60%**）。相较 V2X-QA 33.2k 限制选择题、V2V-QA/V2V-GoT-QA 仅 V2V，CoVL-QA 覆盖真实 V2I+自由文本+证据来源+宏观交通。
- **CoVL-Drive 框架**：① **CVG**：BEV-guided context aggregation（BGCA）用 learnable BEV 查询与 3D 参考点 R，按标定 C 投影到基础设施多尺度特征图得采样位置 U 与几何有效 mask m，归一化采样得 F̃_inf；Validity-Aware Gated Residual Fusion（VAGRF）用 `G=σ(MLP[F_ego;φ(F̃_inf)])⊙M` 门控融合，`F_co=F_ego+G⊙φ(F̃_inf)`（LayerNorm 后）；② **AIM**：指令 Pt + 历史 ego 状态 St 编码为语言 token，合作 BEV 压成紧凑 BEV token 序列+2D 位置编码，送入 MLLM 自回归生成回答或轨迹 token；同一网络服务两任务；③ **训练**：Stage1 BEV 目标级空间监督+ego 辅助检测（L_det=λcls L_cls+λreg L_reg），Stage2 任务条件下一 token 预测；BEVFormer+Qwen3-VL；AdamW lr3e-5(MLLM)/3e-6(BEV encoder)，5 epochs；RTX4090；Qwen3-VL-4B 用于 Q&A 推理、Qwen3-VL-2B 用于轨迹规划。

| 结果（论文，未实测） | 数值 | 说明/对照 |
|---|---|---|
| Q&A 推理 Table2（Scene/Planning/Average，BL-1/BL-4/CIDEr/ROUGE-L；GPT Score） | CoVL-Drive scene 60.29/31.78/29.59/58.70；planning 59.70/31.35/29.99/56.71；**avg 60.10/31.65/30.04/58.07，GPT84.72** | 最佳基线 GLM4.1-9B avg52.70/26.85/27.91/52.17，GPT84.14；LLaVa1.5-7B52.08/26.20/27.40/51.86(GPT81.46)；InternVL3.5-2B36.93/11.67/14.18/34.22；Qwen3-VL-8B33.78/10.67/15.58/35.12；Qwen3-VL-4B25.67/11.66/22.72/38.28；InternVL3.5-4B24.47/10.95/21.57/35.93；Qwen3-VL-2B23.04/10.37/21.40/35.26；CoVL-4B avg 比 GLM4.1-9B +7.40 BL-1/+4.80 BL-4/+2.13 CIDEr/+5.90 ROUGE-L/+0.58 GPT |
| 轨迹规划 Table3（ST-P3 / UniAD L2 与碰撞率） | CoVL-Drive(Qwen3-2B) **ST-P3 0.14/0.36/0.71s avg0.40m，col0.00/0.00/0.00 avg0.00%**；**UniAD 0.20/0.74/1.64s avg0.86m，col0.00/0.00/0.04 avg0.01%** | UniMM-V2X UniAD avg1.34m/col0.20%；Uni-V2X 2.30m/0.24%；EvoDriveVLA ST-P3 0.42m/0.05%、UniAD0.91m/0.26%；Impromptu-VLA ST-P3 0.89m/0.04%、UniAD1.84m/0.16%；LightEMMA/OpenEMMA GPT-4o ST-P3 0.99/1.00m(col0.03/0.00%)、UniAD2.05/2.08m；UniMM-V2X 对比平均 L2 **−35.8%**、碰撞率 **−95.0%** |
| 消融 Table4/5/S1-S4 | Backbones：Qwen3-VL-2B Q&A59.06/30.78/29.34/57.35，ST-P3 0.40m/0.00%，UniAD0.86m/0.01%；Qwen3-VL-4B Q&A60.10/31.65/30.04/58.07，planning0.41m/0.05%，UniAD0.89m/0.16%；Qwen3-VL-8B Q&A60.20/31.83/30.03/58.28，planning0.41/0.06、0.90/0.10；Qwen2.5-VL-3B 0.52/0.10、1.12/0.32；InternVL3.5-2B/4B/8B BL-1 57.37/58.32/59.50 | 模态 Table5：仅车图 0.42/0.11 ST-P3、0.89/0.39 UniAD；+路侧图0.44/0.09、0.95/0.23；ego+infra BEV **0.40/0.00、0.86/0.01**；直接加路侧图像不稳定。TableS1 BGCA+VAGRF 0.40/0.00、0.86/0.01 vs base0.46/0.06、0.99/0.22；+BGCA0.43/0.04、0.92/0.19；+VAGRF0.44/0.06、0.95/0.16；TableS2 joint vs freeze0.40/0.00、0.86/0.01 vs0.44/0.04、0.95/0.14；TableS3 sinusoidal PE 最佳 L2；TableS4 双BEV推理最佳 RO-L58.07/GPT84.72；Fig5 BEV tokens 非单调，紧凑网格最佳 |

---

## 3. 代码级审计/CPU 检查/许可/边界

1. **Repo/snapshot**：`buaa-linx/CoVL-Bench` commit `eedb97ec21fd3bef144d613301b60b39624c4d6c`（2026-12-08T06:45:28Z；GitHub API files 仅 `README.md`，size 3KB；license null）；snapshot 仅 `code/README.md`（2466 bytes）+ repo_tree/commits；**无 LICENSE、无代码/脚本/数据/checkpoint**；README 写 AAAI 2027 accepted、Dataset “Coming Soon!”、official implementation and benchmark resources will be released soon；no code execution/data download；`test_covl_bench_contract.py` 对论文/README/metadata 做静态检查，无 pycache。
2. **许可/可用性**：paper **CC BY 4.0**；repo **无 LICENSE**（不可假定可复用/再分发）；CoVL-QA 基于 V2X-Seq（外部数据集条款）、Gemini-3 API/模型、Qwen3-VL/BEVFormer/InternVL3.5 上游条款独立；官方实现/benchmark 资源/CoVL-QA 数据/checkpoints 尚未发布；本地无法运行/复现。
3. **方法/结果边界**：V2I 真实数据合作式基准，不是 CARLA/闭环驾驶，不是 S7 单车 fixed-rig 6V 模型；标注依赖 Gemini-3 + 人工复核（4.64% 拒绝）；仅 45 train/21 val scenes；GPT Score 是 LLM 评审指标；轨迹规划为 V2X-Seq 上开环 L2/碰撞率（UniAD/ST-P3 协议），不是闭环 CARLA 仿真；无实时延迟/嵌入式部署/安全认证；无 S5 work-zone/LEAD 语义；无 V2V 覆盖（V2I only）。

---

## 4. 对 S7/S5 的判断

**S7/S5：合作式/V2X VLM 推理+规划基准 watchlist，不是部署候选/教师。**
- 可借鉴：① 场景级划分（45/21）与真实 V2I 场景描述/开放问答/规划联合评测设计；② Cross-View Grounding（BGCA 按标定投影+validity mask 归一化采样、VAGRF 门控融合）把路侧观测对齐到 ego BEV 再进 MLLM；③ 消融显示 ego+infra BEV 优于直接拼路侧原图；BEV token 预算非单调需紧凑网格；④ Q&A+轨迹双任务指标（BLEU/CIDEr/ROUGE-L/GPT Score + ST-P3/UniAD L2/碰撞）。
- 不可直接用于 S7/S5：非 CARLA/闭环/单车 fixed-rig6V；无代码/数据/权重（repo 仅 README 占位、无 LICENSE）；依赖 V2X-Seq/Gemini-3/Qwen3-VL；仅 45/21 场景、开环轨迹评测；无 S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_covl_bench_contract.py` 已运行通过（读 snapshot/论文/README 事实；无代码可执行、无 GPU/CARLA/数据/权重）：

```text
OK: CoVL-Bench / CoVL-Drive paper + placeholder-repo contract check (CPU only).
  arXiv 2612.14725v1 (2026-12-09, PDF 15 pages incl. appendix, 5+4 figures/tables, cs.AI/cs.RO; CC BY 4.0; AAAI 2027 per repo/PDF copyright; 7 authors Beihang/NTU/Tsinghua/BJUT/Chang'an)
  repo buaa-linx/CoVL-Bench commit eedb97e (2026-12-08, 1 file README.md, NO LICENSE/GitHub API null); README 'Dataset Coming Soon! official implementation and benchmark resources will be released soon'
  benchmark/method CoVL-QA real V2X-Seq V2I >10K descriptions/164K QA (45 train/21 val scenes; Gemini-3+human annotation); CoVL-Drive CVG(BGCA+VAGRF)+AIM+BevFormer+Qwen3-VL
  results Q&A avg 60.10/31.65/30.04/58.07 GPT84.72; planning ST-P3 0.40m/0.00% & UniAD0.86m/0.01%; -35.8% avg L2/-95.0% collision vs UniMM-V2X
  no code/data/checkpoints released; V2X/V2I cooperative not CARLA/single-vehicle/S7 fixed-rig6V/S5 teacher; cooperative VLM benchmark watchlist; 未实测
```

事实文件：`repos/ad_models/covl_bench/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/README.md,repo_tree.txt,commits.txt,cpu_check_output.txt}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.14725v1、15 页/5+4 图/5+4 表、CC BY 4.0、AAAI 2027（repo/PDF）、作者/单位；
- repo commit eedb97e 仅 README、无 LICENSE、Coming Soon、无代码/数据/权重；CoVL-QA 规模/划分/标注统计、CoVL-Drive CVG/AIM/两阶段训练与论文结果；
- 非 CARLA/闭环/单车 S7/S5 边界与不可复现状态。

### 没证明

- 官方代码/训练/评测/CoVL-QA 数据/checkpoints 的可复现性；V2X-Seq 数据/标注与 Gemini-3 pipeline；S7 fixed-rig 或 S5 work-zone 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.14725>
- <https://github.com/buaa-linx/CoVL-Bench>
- `repos/ad_models/covl_bench/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/README.md}`
- `experiments/ad_models/test_covl_bench_contract.py`
