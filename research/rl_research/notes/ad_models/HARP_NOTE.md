# HARP：通过事后反思自主改进机器人策略（UC Berkeley；VLM hindsight 反思把 rollout 中风险/BAD 动作块重标为修正子任务+新 CoT 训练高层策略；测试时 FLUTE 用 Qwen3.8-27B VLM critic 对 N=4 语言-动作候选做安全门控/最佳选择；Bench2Drive 子集 68.54→74.39 +5.86/+8.5%、Fail2Drive 子集 63.53→74.65 +11.12/+17.5%；paper CC BY 4.0；GitHub harp-flute/harp-flute commit ecda2c1... MIT；VLA post-training/test-time safety mitigation watchlist）

更新：2026-12-17  
来源：arXiv **2612.13865v2**（v1 2026-12-08；v2 2026-12-10；cs.RO；无 comments/journal ref；HTML 全文 **21 编号表/8 图**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**；无 venue/journal ref；项目页 `https://harp-flute.github.io/`）；作者 Catherine Glossop*、Celine Tan*、Surya Krishnapillai、Kyle Stachowicz、Sergey Levine（University of California, Berkeley；*共同一作）；代码 GitHub **`harp-flute/harp-flute`** main 单 commit **`ecda2c160171872c76919d416ec6aac03819d0cd`**（2026-12-10T01:06:21Z "Release HARP and FLUTE for CARLA"；repo created 2026-12-09；API size 20,431KB；**MIT License** LICENSE 1,082B Copyright (c) 2024 OGBench Authors + 嵌套 Apache-2.0 `impls/vlas/internvl2_runtime/LICENSE`/`vendor/openpi/LICENSE` + Gemma Terms of Use `vendor/openpi/LICENSE_GEMMA.txt`；tree **454 entries/425 blobs/82,488,420B raw**；snapshot 6 根文件 + `code/` **190 文件/3,492,517B**（167 Python/60,065 行；4 MD、3 TOML、3 JSON、2 shell、2 lock、2 YAML、1 patch、1 TXT、5 无扩展名=2 gitignore+3 license）；排除 235 数据 blobs/78,995,903B = 12 个 speed-limit `.npy` 78,295,796B + 223 个 `data/` 文件 700,107B（220 B2D split XML + 2 route TXT + weather.xml）；repo 无权重/checkpoint；项目页链接 HF `cltan/steervla`、`cltan/harp-flute-pi`（API 超时未验证）；FLUTE 权重 `Qwen/Qwen3.8-27B` 未下载；未跑 GPU/模型/API/CARLA（**未实测**）。

结论先行：机器人策略需在未见环境/超出训练分布任务中持续改进。**HARP**：用预训练 VLM（**Gemini-3.7-Flash**）对分层策略（高层输出低层语言指令 `ℓ^ll` + 低层语言条件动作）的 rollout 窗口做事后反思：判断各 action chunk 是 good / bad / causal-bad / no-strong-signal，并在坏块提出可执行的修正子任务 + 新 CoT 推理；组成 `D_HARP=D_corrected∪D_correct` 更新高层策略（动作损失 mask；Table 18：**326.1M 可训练参数**、lr 1e-5、KL β .05、batch 64、每 200 env steps 做 10 gradient steps；**10k env steps≈8 分钟模拟交互**，20Hz、1024×512；16-route 子集 ×3 seeds）。**FLUTE**：测试时从高层/低层采样 **N=4** 个语言-动作候选，由本地 **Qwen3.8-27B** critic（先 512px 图像场景描述，再逐候选评分）预测 crash/offroad/traffic violation/goal/progress/correctness；先按安全阈值 `.8` 过滤，再最大化加权效用（crash weight 1 B2D / 8 F2D、其余 .5、progress .1）选一个 chunk 执行。代码配置验证：`HL_UPDATE_EVERY_ENV_STEPS=200`、`HL_UPDATE_NUM_STEPS=10`、`hl_lr=1e-5`、`hl_update_batch_size=64`、SteerVLA 冻结 `.*img.*`/`.*embedder.*`、SimLingo 变体训练 LoRA+vision tower、`gemini_models.py` 默认 `gemini-3.7-flash`、`serve_bon.py` 默认 `Qwen/Qwen3.8-27B`/`--image-size 512`；paper Table 18 CoT temp 0.1 与 SimLingo 代码 eval config `cot_temperature=0.0` 有细微未解差异。结果（paper HTML，未实测）：**Bench2Drive 16-route 子集** base hybrid π0.5AD–SteerVLA **68.54±9.46**；HARP alone **71.01±2.28** (+2.47)、FLUTE **71.97±1.60** (+3.43)、**HARP+FLUTE 74.39±2.49 (+5.86，+8.5%)**；HARP alone π0.5AD 62.64→67.03 (+4.39)、SteerVLA 62.89→72.11 (+9.22)。**Fail2Drive 16-route 子集** base **63.53±4.17**；HARP **60.44±3.83** (−3.09)、FLUTE **66.40±0.12** (+2.87)、**HARP+FLUTE 74.65±3.21 (+11.12，+17.5%)**；HARP alone π0.5AD 28.47→46.50 (+18.03)、SteerVLA 52.62→48.24 (−4.38)。基线：Residual RL 74.67/59.69、YAY Robot 62.93/48.11（HARP+FLUTE B2D 比 Residual RL 低约 0.3，但 F2D 高约 15；比 YAY Robot 高 11.5/26.5）。Table 3 base 推理 ms/query：SteerVLA 1186/144、π0.5AD 329/76；**Table 5 FLUTE 7.66s**（5.50s scene description + 2.16s 评 4 候选，非实时）；Table 6 开环等权改变决策 B2D 177/1,995 (8.87%)、F2D 223/3,394 (6.57%)；Table 7 Qwen3.8-27B **74.65 (77.67) / 74.39 (77.00)** vs Qwen3.5-9B 73.23/71.97、Gemma3-4B 73.68/70.71。审计/边界/局限：MIT 继承 OGBench copyright + 嵌套 Apache/Gemma 条款；外部 CARLA 0.9.16/Bench2Drive 0.0.3 evaluator(commit 2645714...+patch)/Fail2Drive modified CARLA 0.9.15、Gemini API、Qwen3.8-27B、OpenPI/SteerVLA/InternVL2/SimLingo 条款独立；`test_harp_contract.py` 通过；CPU-only：167 Python AST、3 JSON、3 TOML、2 YAML、2 shell 通过；纯 `impls/vlas/test_reanchor_cached_chunk.py` **3 passed in 0.34s**（stub carla + AST 加载 actor 方法，仅 numpy/scipy）；其余 6 个测试文件因缺 jax/ml_collections/torch/py_trees 在 collection 失败；无 GPU/CARLA/权重/模型/API 运行。局限：高层更新受低层可操控性限制（F2D HARP alone 在 hybrid/SteerVLA 回退）；FLUTE 7.66s 太慢；Gemini API+Qwen3.8-27B 依赖；HF 权重未验证；16-route 子集非全 benchmark；无 LiDAR/radar/fixed-rig6V/S5/LEAD；非独立 planner。**S7/S5：VLA post-training/test-time safety mitigation watchlist**（可借鉴事后 VLM 反思修正子任务+CoT、测试时 VLM critic 安全过滤/最佳候选选择；不是 S7 6V 部署模型或 S5 教师；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback、S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **HARP: Hindsight Reflection Autonomously Improves Robot Policies** |
| arXiv/状态 | **2612.13865v2**（v1 2026-12-08；v2 2026-12-10；cs.RO；无 comments/journal ref；HTML 21 编号表/8 图；PDF 未下载；paper CC BY 4.0） |
| 作者/单位 | Catherine Glossop*、Celine Tan*、Surya Krishnapillai、Kyle Stachowicz、Sergey Levine（UC Berkeley；*共同一作） |
| 代码/许可 | GitHub `harp-flute/harp-flute` main 单 commit `ecda2c160171872c76919d416ec6aac03819d0cd`（2026-12-10T01:06:21Z；MIT Copyright 2024 OGBench Authors；嵌套 Apache-2.0 `internvl2_runtime/LICENSE`/`vendor/openpi/LICENSE`、Gemma Terms `vendor/openpi/LICENSE_GEMMA.txt`；tree 454 entries/425 blobs/82,488,420B raw；snapshot 6 根文件+code/ 190 文件/3,492,517B（167 Python/60,065 行）；排除 12 npy/223 data；无权重/checkpoint；项目页 HF `cltan/steervla`、`cltan/harp-flute-pi` 与 `Qwen/Qwen3.8-27B` 未下载/验证） |
| 方法/评测 | 分层 VLA 高层语言命令+低层动作；HARP Gemini-3.7-Flash 事后反思重标 risk/BAD chunks 为修正子任务+新 CoT 更新高层（326.1M trainable/lr1e-5/KL.05/batch64/10steps/200env/10k env≈8min）；FLUTE N=4 候选由本地 Qwen3.8-27B critic 评分+安全阈值.8/加权效用；B2D 0.0.3 CARLA0.9.16 + Fail2Drive modified CARLA0.9.15，16-route 子集×3 seeds |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法**：见上（HARP 事后反思数据生成/高层 LoRA/backbone 更新；FLUTE 测试时 best-of-N VLM 评分与安全门控；base policies SteerVLA/π0.5-AD/hybrid；sim 0.9.16/0.9.15 设置）。

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| B2D 16-route 子集 | base hybrid 68.54±9.46；HARP 71.01±2.28 (+2.47)；FLUTE 71.97±1.60 (+3.43)；**HARP+FLUTE 74.39±2.49 (+5.86, +8.5%)** | Table 1/10；子集均值 ORION57.59/DriveMoE66.11/SimLingo64.24/BLUE73.62/SteerVLA62.89/π0.5AD62.64/hybrid68.54 |
| F2D 16-route 子集 | base hybrid 63.53±4.17；HARP 60.44±3.83 (−3.09)；FLUTE 66.40±0.12 (+2.87)；**HARP+FLUTE 74.65±3.21 (+11.12, +17.5%)** | Table 2/11；子集均值 SimLingo48.51/BLUE48.48/SteerVLA52.62/π0.5AD28.47/hybrid63.53 |
| HARP alone 跨策略 | π0.5AD 62.64→67.03 (+4.39) B2D / 28.47→46.50 (+18.03) F2D；SteerVLA 62.89→72.11 (+9.22) / 52.62→48.24 (−4.38) | Table 8/9；受低层可操控性限制 |
| 基线/推理/消融 | Residual RL 74.67/59.69；YAY Robot 62.93/48.11；FLUTE **7.66s** (5.50 desc+2.16 score4)；Table 6 决策变化 8.87%/6.57%；Table 7 Qwen3.8-27B 74.65(77.67)/74.39(77.00) | Table 3 base ms/query SteerVLA 1186/144、π0.5AD 329/76；Table 4 全 benchmark SteerVLA91.20/81.30、BLUE90.51/79.77 等 |
| 局限/许可 | 低层 steerability、F2D HARP alone 回退、FLUTE 7.66s 非实时、Gemini API/Qwen3.8-27B、HF 权重未验证、16-route 子集、B2D0.0.3+CARLA0.9.16/F2D 0.9.15、无 LiDAR/radar/fixed-rig6V/S5/LEAD | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `harp-flute/harp-flute` main 单 commit `ecda2c160171872c76919d416ec6aac03819d0cd`（2026-12-10T01:06:21Z；repo created 2026-12-09；API size 20,431KB；2 stars/1 fork；MIT License LICENSE 1,082B Copyright (c) 2024 OGBench Authors + nested Apache-2.0/Gemma terms）；tree 454 entries/425 blobs/82,488,420B raw；snapshot 6 根文件+code/ 190 文件/3,492,517B（167 Python/60,065 行；4 MD、3 TOML、3 JSON、2 shell、2 lock、2 YAML、1 patch、1 TXT、5 no-ext）；排除 235 数据 blobs/78,995,903B（12 speed_limits npy 78,295,796B + 223 data files 700,107B）；无权重/checkpoint；项目页链接 HF `cltan/steervla`、`cltan/harp-flute-pi`（API timeout 未验证）；FLUTE `Qwen/Qwen3.8-27B` 未下载；`test_harp_contract.py` 通过；paper CC BY 4.0；外部 CARLA 0.9.16/Bench2Drive 0.0.3/Fail2Drive modified 0.9.15/Gemini/Qwen/OpenPI/SteerVLA/InternVL2/SimLingo 条款独立；无本地 GPU/CARLA/权重/模型/API 运行。 
2. **代码级检查**：167 Python AST 通过；3 JSON、3 TOML (`tomllib`)、2 YAML (`safe_load`)、2 shell (`bash -n`) 通过；纯 `impls/vlas/test_reanchor_cached_chunk.py` **3 passed in 0.34s**（stubs carla、AST 抽取 SteerVLAActor 方法，numpy/scipy）；其余 6 个测试文件 collection 失败：jax 缺（test_action_chunk_feedback_integration/test_flute_agent/test_batched_policy_candidates）、ml_collections 缺（test_window_drop_accounting）、torch 缺（test_simlingo_candidate_batch）、py_trees 缺（test_fail2drive_compat）；无 `__pycache__`/`.pyc`/`.pytest_cache`；无 GPU/CARLA/权重/模型/API 运行。静态代码核对：`pyproject.toml` `carla==0.9.16`/requires-python >=3.11,<3.12；README B2D 0.0.3 evaluator `2645714...`+patch、F2D repo `bceb18af...`、`carla==0.9.15`、`GEMINI_API_KEY`、`generalization-wall-1097`、`GIT_LFS_SKIP_SMUDGE=1`；`FLUTE/pyproject.toml` `torch==2.8.*`/transformers>=5.15.1<6；`gemini_models.py` default `gemini-3.7-flash`；`simlingo_steervla_cast_relabel_train_config.py` update 200 env/10 steps/lr1e-5/batch64/image_viz/cot temp0；`cast_relabel.py` OnlineCastRelabelSession/`credit_source="precursor"`/`action_loss_mask`；`steervla.py` update_hl/`_reanchor_route_to_current_pose`；`flute_agent.py` FluteAgent；`qwen_bon_selector.py` QwenActionSelector `/score`；`FLUTE/vlcritic/bon.py` choose/crash/offroad/traffic thresholds；`serve_bon.py` Qwen/Qwen3.8-27B/image-size 512；`carla_config.yaml` fail2drive_carla_root/host/traffic_manager_seed。
3. **边界**：VLA 后训练/测试时安全缓解框架（非独立 planner/环境；非 CARLA0.9.16 S7 6V+LiDAR+5radar、非 B2D0.0.4、非 S5 work-zone/LEAD）。

---

## 4. 对 S7/S5 的判断

**S7/S5：VLA post-training/test-time safety mitigation watchlist，不是部署候选/教师。**
- 可借鉴：① 用 VLM 事后反思把 rollout 中风险/BAD 以及 precursor chunks 转为修正子任务+新 CoT 监督，无需人工标注，可用于 S7/S5 VLA 失败经验后训练；② FLUTE 测试时 VLM critic 对 N 个语言/动作候选做 crash/offroad/traffic 安全门控+progress/goal utility 重排，与 S7/S5 安全过滤/候选重排思路一致；③ 代码有真实 CARLA 0.9.16/B2D0.0.3 与 Fail2Drive 0.9.15 训练/评测闭环脚手架、HTTP critic 服务与纯 CPU 可验证的 re-anchor/几何测试；④ 失败经验显示 F2D HARP alone 受低层 steerability 限制、FLUTE 7.66s 延迟过高，提示 S5/S7 路线需先保证低层可控性和实时性。
- 不可直接用于 S7/S5：框架依赖 SteerVLA/π0.5-AD/hybrid 等 bench base policy（无 S7 fixed-rig/S5 模型）、使用 B2D0.0.3+CARLA0.9.16 与 F2D modified 0.9.15（非 B2D0.0.4/CARLA0.9.16 S7 固定 rig）、无 LiDAR/radar、无 S5 runtime active_scenarios/ConstructionObstacle/InvadingTurn/LEAD 教师语义；FLUTE 7.66s 非实时+Gemini API/Qwen3.8-27B 依赖；HF 权重未验证、无 GPU/CARLA 运行；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_harp_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/GitHub 代码元数据与静态检查，无 GPU/权重/数据/CARLA）：

```text
OK: HARP paper/HTML/GitHub code contract check (CPU only).
  arXiv 2612.13865v2 (v1 2026-12-08/v2 2026-12-10, cs.RO, no comments/journal ref; HTML 21 numbered tables/8 figures; PDF not downloaded; paper CC BY 4.0; UC Berkeley; 5 authors)
  repo harp-flute/harp-flute main commit ecda2c160171872c76919d416ec6aac03819d0cd (2026-12-10T01:06:21Z; MIT Copyright 2024 OGBench Authors + nested Apache-2.0/Gemma terms; tree 454 entries/425 blobs/82,488,420B raw; snapshot 6 root files + code/ 190 files/3,492,517B (167 Python/60,065 lines) excluding 12 npy/223 data; no weights/checkpoints)
  method: hierarchical VLA high-level language command + low-level action; HARP hindsight reflection via Gemini-3.7-Flash labels chunks/corrects subtask+new CoT, high-level updates (326.1M trainable, lr1e-5, KL.05, batch64, 10 steps/200 env steps, 10k env steps ~8min sim at 20Hz 1024x512); FLUTE N=4 best-of-N candidates scored by local Qwen3.8-27B critic (512px scene description; crash/offroad/traffic/goal/progress/correctness; thresholds .8; weights crash1/8, others.5, progress.1)
  results (paper HTML, 未实测): B2D 16-route subset base 68.54 -> HARP 71.01 (+2.47), FLUTE 71.97 (+3.43), HARP+FLUTE 74.39 (+5.86, +8.5%); F2D base 63.53 -> HARP 60.44 (-3.09), FLUTE 66.40 (+2.87), HARP+FLUTE 74.65 (+11.12, +17.5%); HARP alone pi0.5AD 62.64->67.03/28.47->46.50, SteerVLA 62.89->72.11/52.62->48.24; baselines Residual RL 74.67/59.69, YAY Robot 62.93/48.11; FLUTE 7.66s (5.50 desc+2.16 scoring4)
  CPU checks: 167 Python/60,065 lines AST-pass; 3 JSON/3 TOML/2 YAML/2 shell pass; pure test_reanchor_cached_chunk.py 3 passed in 0.34s; 6 other test files fail collection (jax/ml_collections/torch/py_trees missing); no GPU/CARLA/weights/model/API run
  caveats: low-level steerability limits; F2D HARP-alone regressions; FLUTE 7.66s too slow; Gemini Qwen3.8-27B APIs/models; HF checkpoints cltan/steervla & cltan/harp-flute-pi not downloaded/verified (API timeout); 16-route subsets not full benchmark; B2D 0.0.3 CARLA 0.9.16 + modified F2D CARLA 0.9.15; no LiDAR/radar/fixed-rig6V/S5 work-zone/LEAD; VLA post-training/test-time safety mitigation watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/harp/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（190 文件/3,492,517B）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.13865v2、cs.RO、2026-12-08/v2 2026-12-10、HTML 21 编号表/8 图、PDF 未下载、paper CC BY 4.0、UC Berkeley 5 作者；
- GitHub harp-flute/harp-flute commit ecda2c1...、MIT Copyright OGBench + 嵌套 Apache/Gemma 条款、tree 454/425/82,488,420B、snapshot 190 文件/3,492,517B（167 Python/60,065 行）、无权重/checkpoint；
- 方法/Table 1–21 关键结果/局限；AST/JSON/TOML/YAML/shell/静态检查通过；纯 reanchor 测试 3 passed；未实测。

### 没证明

- GPU/CARLA 0.9.16/0.9.15 训练/推理/闭环复现、B2D/F2D 表格复现、FLUTE/Gemini 实际调用与延迟、HF 权重可用性、剩余 6 个测试文件运行、S7/S5/fixed-rig/B2D0.0.4/LEAD 迁移。**未实测**。
