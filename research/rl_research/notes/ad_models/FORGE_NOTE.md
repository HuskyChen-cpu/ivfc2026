# FORGE：自适应符号学习多模态神经符号分层动作规划（CAS 自动化所/国科大/同济；命题目录+类型化产生式规则 5,678 条 + Qwen3.5-4B 命题落地 + 可学习 ACT-R 效用 + 符号决策条件化扩散规划器；nuScenes 开环 ST-P3 0.37m/0.09%、UniAD 0.70m/0.23%；paper arXiv nonexclusive；GitHub ReicheAnimation/ns_drive commit a5deba3... 无根 LICENSE、curated snapshot 82 文件/581,595B；S7/S5 planner/knowledge-grounding watchlist）

更新：2026-12-17  
来源：arXiv **2612.22230v1**（2026-12-14；cs.AI；no comments/journal ref；HTML **7 编号表/2 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；作者 Zihao Deng、Peijun Ye（通讯）、Renrui Zhang、Jinyi Huang、Yisheng Lv、Shanguang Chen（通讯）；单位中国科学院自动化研究所（北京 100190）、中国科学院大学人工智能学院（北京 101408）、同济大学道路与交通工程教育部重点实验室（上海 201804）、National Key Laboratory of Human Factors Engineering（北京 100094）；代码 GitHub **`ReicheAnimation/ns_drive`** main 最新 commit **`a5deba38edd05fbfddbdfbfb99ce62d750b2800d`**（2026-12-14T12:52:52Z "Credit Diffusion Planner in the README"；created 2026-04-01T04:58:40Z；pushed 2026-12-14T13:00:34Z；API size 6,250KB；0 stars/0 forks；**无根 LICENSE**/API None；tree **103 entries/86 blobs/46,427,017B raw**）；curated snapshot 6 根文件+`code/` **82 selected code/docs/scripts/catalog files/581,595B**（71 Python/13,061 行；3 MD、3 JSON catalogs、3 SH、.gitignore、requirements.txt）；排除 4 blobs/45,845,422B（`drivelmmo1/DriveLMMo1_TRAIN.json` 32,838,945B、`DriveLMMo1_TEST.json` 7,511,749B、`DriveLMMo1_TEST_action_only.json` 2,430,713B、`question_templates.json` 3,064,015B）；无权重/checkpoint（Qwen3.5-4B 未包含/未下载），无 nuScenes/DriveLMM-o1 数据下载；未跑 GPU/torch/数据/API（**未实测**）。

结论先行：神经符号系统多从预定义知识库/神经网络推符号答案，尚未解决如何从非结构化经验自适应获取显式知识、落地到多模态观测并实现连续动作。**FORGE** 以**可扩展产生式规则系统**作为多模态感知与动作生成的持久接口：① **四阶段自动形式化**把自然语言驾驶经验转成命题目录与类型化产生式规则，构建驾驶知识库（从 **DriveLMM-o1** 提取 **5,678 条模板特定规则**；模板 avoid_collision/least_likely_incident/safest_action）；② **Qwen3.5-4B 多模态命题模型**（SFT+OPSD+GRPO；6×384×216 相机 tiles；top-K scene gates/majority vote）做下一步 token 预测以实例化规则前件；③ 知识库检索兼容规则并用**可学习 ACT-R 风格效用**（top-16 training rules）仲裁，输出**符号决策**；④ 符号决策在**每个去噪步**条件化扩散-Transformer 动作生成器（改造 Diffusion Planner 条件扩散）生成轨迹。公开管线 `run_pipeline.sh` 阶段：annotate（OpenAI-compatible Chat Completions API+skill_harness_pipeline，按整场景 7:1:2 split seed42）→ data（proposition_model data_builder/scene_data，帧/相机不相交检查）→ sft（Qwen3.5-4B，默认 4 GPU）→ cache（vision_cache 1024ch 特征）→ symbolic（ACT-R 效用 20 epochs，验证 micro-F1）→ index（nuScenes train/val 场景索引 v2，train 与 planner held-out 检查）→ planner（Diffusion Planner v3 380 epochs，默认 8 GPU）；离线测试 `python -m unittest test_scene_data`、`smoke_public_training.py`、`smoke_pipeline.py`（合成记录/模拟标注/微型 backbone/CPU planner 更新；需 torch）。结果（论文 HTML，未实测）：**Table 1 命题预测 test** SFT greedy precision/recall/F1 0.416/0.394/0.404；OPSD+GRPO greedy 0.498/0.449/0.472、beam 0.504/0.442/0.471、majority 0.466/0.504/0.482。**Table 2 每模板 top-K F1**（K=8/12/16）：avoid_collision 0.516/0.499/0.483；least_likely 0.621/0.585/0.553；safest_action 0.613/0.581/0.566。**Table 3 终端决策 F1/No match**：full zero 0.5467/0.1%、top-16 zero 0.6298/1.5%、top-12 zero 0.6353/4.1%、full learned 0.7398/0.1%、top-16 learned 0.7405/1.5%、top-12 learned 0.7258/4.1%、top-8 learned 0.7069/7.2%。**Table 4 nuScenes 开环验证规划**：FORGE **ST-P3 L2 1s/2s/3s/Avg 0.19/0.34/0.59/0.37 m，collision 0.04/0.05/0.18/0.09%**；**UniAD L2 0.24/0.59/1.26/0.70 m，collision 0.03/0.05/0.61/0.23%**（row 由 v3 evaluation file 计算）。**Table 5 模板消融**（U-L2/U-Coll/S-L2/S-Coll）：v1 None 0.6957/0.3212/0.3734/0.1258；v2 all three 0.6569/0.3046/0.3443/0.1325；**v3 Avoid 0.6967/0.2326/0.3727/0.0899**；v4 Least 0.6889/0.3932/0.3594/0.2128；v5 Safest 0.7092/0.3212/0.3719/0.2114；v6 Avoid+least 0.6421/0.4375/0.3417/0.1638；v7 Avoid+safest 0.6492/0.4043/0.3425/0.1315；v8 Least+safest 0.7201/0.4320/0.3731/0.1892。**Table 6 效用学习 UniAD collision learned vs zero**：v2 0.3046 vs 0.3710（+22%）；v3 0.2326 vs 0.3877（+67%）；v4 0.3932 vs 0.4365（+11%）；v5 0.3212 vs 0.2658（−17%）。**Table 7 反事实符号干预**：inferred decision U-L2 .6967/U-Coll .2326/S-L2 .3727/S-Coll .0899 vs random decision 1.0812/.4541/.6351/.2160（Δ +.3845/+.2215/+.2624/+.1261）。审计/边界：`test_forge_contract.py` 通过；CPU-only：71 Python AST、3 小 JSON、3 SH `bash -n` 通过；纯 Python `python3 -m unittest test_scene_data` **5 tests OK**（无 torch/数据）；`smoke_public_training.py`/`smoke_pipeline.py` 需 torch/PIL/Qwen/OpenAI 未运行；静态核对 README/run_pipeline 阶段/requirements/scripts/catalog；无 `__pycache__`/`.pyc`；无 GPU/CUDA/权重/数据/API 调用。局限：仅 nuScenes 开环验证规划（无闭环/CARLA0.9.16/Bench2Drive）；命题分布长尾/约 5,000 训练 case/长尾分类困难；仅 3 个模板；知识库来自 DriveLMM-o1；需 Qwen3.5-4B+OpenAI-compatible 标注 API（费用/凭证）+4/1/8 GPU；repo **无根 LICENSE** 且 README 致谢 Diffusion Planner/UniAD 未附许可；4 个 DriveLMM-o1 JSON 45.8MB 排除/权重未包含；无 fixed-rig 6V/LiDAR/radar/S5 runtime/LEAD。**S7/S5：planner/knowledge-grounding watchlist**（显式命题目录+类型化产生式规则+Qwen3.5-4B 落地+可学习效用+符号决策条件化扩散规划器，对可解释规划器结构/驾驶知识复用有参考；不是 S7 6V 模型或 S5 教师；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback、S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **FORGE: Towards Adaptive Symbolic Learning for Multimodal Neuro-Symbolic System with Hierarchical Action** |
| arXiv/状态 | **2612.22230v1**（2026-12-14；cs.AI；no comments/journal ref；HTML 7 编号表/2 图；PDF 未下载；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Zihao Deng、Peijun Ye、Renrui Zhang、Jinyi Huang、Yisheng Lv、Shanguang Chen；中科院自动化所/国科大/同济/National Key Lab Human Factors Engineering |
| 代码/许可 | GitHub `ReicheAnimation/ns_drive` main commit `a5deba38edd05fbfddbdfbfb99ce62d750b2800d`（2026-12-14T12:52:52Z；API size 6,250KB；**无根 LICENSE**；tree 103 entries/86 blobs/46,427,017B raw；curated snapshot 6 根文件+code/ 82 文件/581,595B（71 Python/13,061 行）；排除 4 drivelmmo1 JSON 45,845,422B；无权重/数据） |
| 方法/评测 | 命题目录+类型化产生式规则（5,678 条/3 模板）+ Qwen3.5-4B 命题落地 + ACT-R 效用 + 符号决策条件化扩散规划器；nuScenes 开环 ST-P3 0.37m/0.09%、UniAD 0.70m/0.23% |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法/评测**：见上（自动形式化、Qwen3.5-4B OPSD+GRPO、效用、Diffusion Planner、管线阶段、离线测试）。

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 1 命题 | SFT .416/.394/.404；OPSD+GRPO greedy .498/.449/.472、beam .504/.442/.471、majority .466/.504/.482 | P/R/F1 |
| Table 3 决策 | top-16 learned .7405 vs zero .6298；full .7398 vs zero .5467 | F1/no-match |
| Table 4 规划 | FORGE ST-P3 L2 .19/.34/.59/Avg .37、coll .04/.05/.18/.09%；UniAD L2 .24/.59/1.26/.70、coll .03/.05/.61/.23% | nuScenes 开环 |
| Table 5–7 消融 | v3 Avoid .6967/.2326/.3727/.0899；v2 all .6569/.3046/.3443/.1325；效用 learned vs zero v2 .3046/.3710（+22%）、v3 .2326/.3877（+67%）；random decision 1.0812/.4541/.6351/.2160 | 模板/效用/反事实 |
| 局限/许可 | 开环 nuScenes/3 模板/长尾命题/约5,000 case；Qwen3.5-4B+OpenAI API+4/1/8 GPU；repo 无根 LICENSE；数据 JSON 45.8MB 排除/权重未含；无 CARLA/B2D/fixed-rig/S5/LEAD | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `ReicheAnimation/ns_drive` main commit `a5deba38edd05fbfddbdfbfb99ce62d750b2800d`（2026-12-14T12:52:52Z "Credit Diffusion Planner in the README"；created 2026-04-01T04:58:40Z；pushed 2026-12-14T13:00:34Z；API size 6,250KB；0 stars/0 forks；**无根 LICENSE**/API None；tree **103 entries/86 blobs/46,427,017B raw**）；curated snapshot 6 根文件+code/ **82 文件/581,595B**（71 Python/13,061 行；3 MD、3 JSON、3 SH、.gitignore、requirements.txt）；排除 4 blobs/45,845,422B（`drivelmmo1/DriveLMMo1_TRAIN.json` 32,838,945B、`DriveLMMo1_TEST.json` 7,511,749B、`DriveLMMo1_TEST_action_only.json` 2,430,713B、`question_templates.json` 3,064,015B）；无权重/checkpoint（Qwen3.5-4B 默认 `Qwen/Qwen3.5-4B` 不包含），无 nuScenes/DriveLMM-o1 数据下载；README 致谢 Diffusion Planner/UniAD 未附许可文件；标注使用 OpenAI-compatible API 需 `OPENAI_API_KEY/OPENAI_BASE_URL/ANNOTATION_MODEL` 且可能计费；无 GPU/CUDA/数据/权重/API 调用。
2. **代码级检查**：71 Python AST、3 小 JSON、3 SH `bash -n` 通过；纯 Python `python3 -m unittest test_scene_data` **5 tests OK**（无 torch/数据）；`smoke_public_training.py`/`smoke_pipeline.py` 需 torch/PIL/Qwen/OpenAI 未运行；静态核对 README（stages/inputs/offline checks）、`run_pipeline.sh`（annotate/data/sft/cache/symbolic/index/planner）、`run_sft_v2.sh`（4 GPUs/Qwen3.5-4B/6×384×216 等）、`run_planner.sh`（v3/380 epochs/8 GPUs）、`requirements.txt`（torch>=2.5/transformers>=5.3,<6/openai>=1）、`proposition_catalog_v1.json`、`symbolic_learning/rule_utility_learn.py`（stable_softmax/classification_prf）、`test_scene_data.py`；curated snapshot 无 `__pycache__`/`.pyc`；无 GPU/权重/数据/API。
3. **边界**：FORGE 是 nuScenes 开环神经符号规划器/知识库管线，非闭环控制策略或 CARLA/B2D 环境；无 fixed-rig 6V/LiDAR/radar、无 S5 runtime/LEAD；数据集/权重不包含。

---

## 4. 对 S7/S5 的判断

**S7/S5：planner/knowledge-grounding watchlist，不是部署候选/教师。**
- 可借鉴：① 显式**命题目录+类型化产生式规则**（5,678 条/3 模板）与可学习 ACT-R 效用/top-K gate，让规划决策具备可检查的自然语言→规则→符号决策→连续轨迹 trace，对 S7/S5 可解释规划器/驾驶知识复用有结构参考；② **符号决策在每个去噪步条件化扩散-Transformer** 的层次动作接口（不改变底层的条件扩散机制）可参考用于 S7/S5 规划器约束/规则注入；③ 自动形式化/规则扩展流程（从语言经验到可扩展 KB）与 3 模板/效用消融（v3 Avoid 碰撞最好、效用学习对 collision 影响显著）可作知识库设计与消融实验模板；④ 公开管线/离线合成测试（`test_scene_data` 5 tests 通过）便于隔离复现工程结构。
- 不可直接用于 S7/S5：仅 nuScenes 开环验证规划（无闭环/CARLA0.9.16/B2D0.0.4）；3 模板、约 5,000 训练 case、长尾命题分类困难；知识库来自 DriveLMM-o1；需 Qwen3.5-4B+OpenAI-compatible 标注 API（凭证/费用）+4/1/8 GPU；repo **无根 LICENSE** 且引用 Diffusion Planner/UniAD 无许可文件；DriveLMM-o1 JSON 45.8MB 排除、权重未包含；无 fixed-rig 6V/LiDAR/radar/S5 runtime/LEAD；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_forge_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/GitHub curated 代码元数据与静态/纯 CPU 单元检查，无 GPU/权重/数据/API/模型）：

```text
OK: FORGE paper/HTML/curated GitHub code contract check (CPU only).
  arXiv 2612.22230v1 (2026-12-14, cs.AI, no comments/journal ref, HTML 7 numbered tables/2 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; Zihao Deng/Peijun Ye/Renrui Zhang/Jinyi Huang/Yisheng Lv/Shanguang Chen; CAS Institute of Automation/UCAS/Tongji/National Key Lab Human Factors Engineering)
  repo ReicheAnimation/ns_drive main commit a5deba38edd05fbfddbdfbfb99ce62d750b2800d (2026-12-14T12:52:52Z; created 2026-04-01; API size 6,250KB; NO root LICENSE; tree 103 entries/86 blobs/46,427,017B raw; curated snapshot 6 root files + code/ 82 files/581,595B (71 Python/13,061 lines; 3 MD/3 JSON/3 SH/requirements.txt/.gitignore); excluded 4 drivelmmo1 JSON 45,845,422B (TRAIN 32,838,945B/TEST 7,511,749B/TEST_action_only 2,430,713B/question_templates 3,064,015B); no weights/checkpoints/data downloaded)
  method: adaptive neuro-symbolic auto-formalization: proposition catalog + typed production rules (5,678 template-specific rules from DriveLMM-o1; templates avoid_collision/least_likely/safest_action); Qwen3.5-4B multimodal proposition grounding (OPSD+GRPO); KB retrieval + learned ACT-R utilities/top-K gates -> symbolic decision conditions every denoising step of diffusion-transformer planner (adapts Diffusion Planner) on nuScenes open-loop; pipeline annotate(OpenAI-compatible API)->data->sft(4 GPUs)->cache->symbolic->index->planner(380 epochs 8 GPUs)
  results (paper HTML, 未实测): Table1 proposition test SFT .416/.394/.404 vs OPSD+GRPO greedy .498/.449/.472/beam .504/.442/.471/majority .466/.504/.482; Table3 top-16 learned F1 .7405 vs zero .6298, full .7398 vs .5467; Table4 nuScenes open-loop FORGE ST-P3 L2 .19/.34/.59/Avg .37, collision .04/.05/.18/.09%; UniAD L2 .24/.59/1.26/.70, collision .03/.05/.61/.23%; Table5 v3 Avoid .6967/.2326/.3727/.0899 vs v2 all .6569/.3046/.3443/.1325; Table6 learned vs zero utilities collision v2 .3046/.3710 (+22%), v3 .2326/.3877 (+67%), v4 .3932/.4365 (+11%), v5 .3212/.2658 (-17%); Table7 random symbolic decision U-L2 1.0812/U-Coll .4541/S-L2 .6351/S-Coll .2160
  CPU checks: 71 Python AST pass; 3 JSON parse; 3 SH bash -n; pure-Python `unittest test_scene_data` 5 tests OK; smoke_public_training.py/smoke_pipeline.py need torch/PIL/Qwen/OpenAI not run; static README/stages/requirements/scripts/catalog; no GPU/CUDA/data/weights/API; no __pycache__/.pyc
  caveats: open-loop nuScenes only (no CARLA0.9.16/B2D closed-loop); 3 templates, long-tailed propositions (~5,000 training cases); Qwen3.5-4B + OpenAI-compatible annotation API fees/credentials + 4/1/8 GPUs; repo NO root LICENSE and credits Diffusion Planner/UniAD without license files; data JSON 45.8MB excluded/weights not included; no fixed-rig 6V/LiDAR/radar/S5 runtime/LEAD; S7/S5 planner/knowledge-grounding watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测
```

事实文件：`repos/ad_models/forge/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（82 文件/581,595B；`cpu_check_output.txt` 与测试 stdout 一致）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.22230v1、cs.AI、2026-12-14、no comments/journal ref、HTML 7 编号表/2 图、PDF 未下载、paper arXiv nonexclusive-distrib 1.0、6 作者/中科院自动化所/国科大/同济/National Key Lab；
- GitHub `ReicheAnimation/ns_drive` main commit `a5deba38...`、无根 LICENSE、tree 103 entries/86 blobs/46,427,017B、curated snapshot 82 文件/581,595B（71 Python/13,061 行）、排除 4 drivelmmo1 JSON 45,845,422B；无权重/数据；
- 方法/5,678 规则/Qwen3.5-4B/Table 1–7/局限；71 Python AST/3 JSON/3 SH/test_scene_data 5 tests 通过；smoke 需 torch 未跑；未实测。

### 没证明

- DriveLMM-o1/nuScenes 数据、Qwen3.5-4B/checkpoints、OpenAI-compatible API 标注、smoke 测试/训练/规划器复现、Tables 1–7 数值复现、闭环/CARLA0.9.16/B2D0.0.4/S7/S5/LEAD 迁移。**未实测**。
