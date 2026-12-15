# DriveVerse：Agentic 驾驶世界模型 + Final90 闭式评测（90 个 Waymo 场景/720 rollouts，8 策略 SR 20–50%；公开代码 commit f0b7340，本地 CPU `driveverse score` 精确复现 Table 2；无根 LICENSE，5 相机 OpenDWM 非 CARLA fixed-rig/无 S5）

更新：2026-12-15  
来源：arXiv **2612.17071v2**（v1 2026-12-10，v2 2026-12-13；13 页；cs.RO 主类/cs.AI；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）、论文 PDF/abs、项目页 `https://young-tianyi.github.io/driveverse/`、GitHub `https://github.com/young-tianyi/driveverse` commit `f0b734018a42723cdfed383eaff98e3044698648`（2026-12-12T03:12:51+08:00，246 tracked files）及 CPU-only 离线复现检查。**无根 LICENSE**（GitHub API license None；raw LICENSE 404）；HF 数据集 `Young857/DriveVerse-Final90`（90 cases 761MB + refs 45MB）未下载；OpenDWM/DriveForge/OmniDreams/SimWAM 模型未下载；无 GPU/CARLA/世界模型/policy 推理（**未实测**；仅 CPU 离线聚合复现）。  
结论先行：DriveVerse 是 **agentic driving world model + 闭式评测环境/benchmark**：共享 harness 协调 3 个 VLM subagent——Scenario Generation（从 Waymo 场景/经验记忆组合复合多事件时间线、参与者 mission、行为交互 profile）、Adversarial Simulation（在线 actor control，响应 ego 并满足运动约束）、Solvability Assessment（配对 privileged reference harness 与 tested policy 的闭式 rollouts，reference-grounded solvability + experience memory）；内层闭环交互 + 外层 solvability-aware 精炼；结构化交通状态演化与多视角视频合成解耦：Final90 用 **OpenDWM 5-camera** 视频世界模型（Waymo/nuScenes；60Hz 运动积分/20Hz 视觉观测/1.25Hz ego 重规划），模块化支持 DriveForge-PAV-AR/OmniDreams/SimWAM。Benchmark **Final90**：**90 个 Waymo-grounded 安全关键场景**（80% 多事件，每个都由 reference rollout 验证可解）；**720 条闭式 rollouts**（8 policy configs ×90）；指标 SR/CR/IV/Comfort/Efficiency/OS；**465 failures（64.58%）**，8 个被测策略 SR 仅 **20–50%**；Table 2：DriveMA-2B SR35.56/CR36.67/OS25.19、dVLM-AD 27.78/33.33/14.42、Fast-dDrive31.11/24.44/18.26、AnchorReasoning(Qwen3)37.78/8.89/17.10、AnchorReasoning(Cosmos)50.00/21.11/19.52、Qwen-Drive38.89/42.22/30.95、Qwen-Drive-R(SFT)42.22/41.11/**OS33.26**、Qwen-Drive-R(RL)20.00/55.56/14.70。CARLA adversarial actor control（Table 3，18 scenario-policy conditions，8s/NPC 4Hz）：DriveVerse target contact **38.89%**/TTC<0.5s **55.56%**/boundary violation0/non-target contact0 vs CCFM33.33/50.00/16.67/22.22、SAFE-SIM5.56/5.56/5.56/0、Rule22.22/27.78/5.56/0、Random11.11/16.67/0/0；VLM swap（Table 5/6）：GPT-6 Astra actor38.89/55.56/0/0、DeepSeek-V4.1-Flash33.33/44.44/0/0、GPT-6-Luna27.78/55.56/0/0、Opus5.5 拒绝；Bench2Drive 220-route oracle reference policy（Table 4/6）DriveVerse **DS91.24/SR76.36%** vs PDM-Lite86.82/74.40、LEAD expert84.10/70.90、CaRL79.30/52.70、Roach50.53/10.45、Think2Drive47.21/20.91；GPT-6 Astra91.24/76.36、DeepSeek-V4.1-Flash88.73/70.45、GPT-6-Luna80.72/54.55；经验记忆 cumulative discovery rate 30.0%@10→峰值 **47.5%@40**→40.0%@60，cap 40 records。**代码级检查**：GitHub repo commit f0b7340（2026-12-12，246 tracked files；API tree 292 entries incl dirs），`source/` CLI（smoke/design/develop/cases/data-check/evaluate/score-run/score/reference-progress）与 docs/configs/tests；`data/results/scored_rollouts.jsonl` 720 行、`score_index.json`、`table2.json`、`policy_names.json` 在 repo 内；**本轮在 cloned repo/source 用系统 Python3 CPU-only 运行 `python3 -m driveverse score --index ../data/results/score_index.json --runs ../data/results/scored_rollouts.jsonl --out table2_repro.json`：exit 0，输出 JSON 与 repo 内 `data/results/table2.json` 完全一致（8 policies×90 cases，720 rows）**；`score.py`/`paper_scores.py`/`benchmark_data.py` 仅 stdlib 路径，无模拟器/GPU/模型；`smoke --multiview-only`/`evaluate`/`data-check` 未运行（需缺失依赖 shapely/transforms3d/av、HF 数据或 GPU 世界模型）。**审计/边界**：**repo 无根 LICENSE/LICENSE 文件**（API license None/raw404），README/docs 要求保留上游 Waymo Open Dataset 与 HarnessDrive 条款；代码/权重许可未澄清；HF Final90 输入/references 未下载；Experience Memory/outer refinement 代码 cleanup in progress；主 benchmark 是 5-camera OpenDWM Waymo/nuScenes 视频世界模型闭环，**不是 CARLA 0.9.x/fixed-rig 6V 1600×900+LiDAR/radar**；CARLA 仅用于单独 adversarial actor control 与 Bench2Drive reference-policy 验证；依赖外部 GPT-6 Astra/Luna/DeepSeek-V4.1 VLM API + GPU 世界模型；仅 90 个 Waymo-grounded 场景，无 S5 work-zone/LEAD `ActiveScenario`/`InvadingTurn`/`ConstructionObstacle` 语义/教师；**闭式评测环境/benchmark watchlist**，非 S7/S5 部署候选，不改 AlignDrive→SparseDriveV2→HiP-AD 顺序与 SafeDriveVLA fallback。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveVerse: Agentic Driving World Modeling for Generation, Simulation and Evaluation** |
| arXiv/状态 | **2612.17071v2**（v1 2026-12-10，v2 2026-12-13；13 页；cs.RO 主类/cs.AI）；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明 |
| 作者/单位 | Tianyi Yang（PKU/BUPT）、Chenjin Wang（PKU）、Zexuan Wen（Sichuan Univ）、Tiangang Luo（BUPT）、Tianle Chen（PKU，project lead）、Zihan Zhou（BUPT）、Jun Gao（UMich/NVIDIA）、Wenzheng Chen（PKU，corresponding）；Peking University / BUPT / Sichuan University / University of Michigan / NVIDIA |
| 项目/代码/数据 | 项目页 `https://young-tianyi.github.io/driveverse/` HTTP 200；GitHub `https://github.com/young-tianyi/driveverse` commit `f0b7340...`（2026-12-12，**246 tracked files**，GitHub API tree 292 entries incl dirs）；**无根 LICENSE**（API None/raw404）；HF dataset `Young857/DriveVerse-Final90` 列出但未下载；相关 DriveForge `linghaiCTL/DriveForge`；无 GPU/模拟器/模型运行 |
| 许可 | 论文 arXiv nonexclusive-distrib 1.0；repo 无根 LICENSE（api license None；raw 404）；README/docs 要求保留 Waymo Open Dataset 与 HarnessDrive 上游条款；外部 OpenDWM/DriveForge/OmniDreams/SimWAM/checkpoint 与 HF 数据条款独立；未下载权重/数据 |

---

## 2. 方法/实验/结果

- **agentic 世界模型框架**：共享 harness + 3 VLM subagent：Scenario Generation（复合多事件 timelines/missions/interaction profiles，经验记忆辅助）、Adversarial Simulation（在线 actor control，物理运动约束，响应 ego）、Solvability Assessment（配对 reference harness 与 tested policy 闭式 rollouts，reference-grounded solvability + capability-gap 经验记忆）；内层闭环交互 + 外层精炼循环。
- **模拟/视觉合成**：结构化交通状态（60Hz 运动积分、20Hz 视觉观测、1.25Hz ego 重规划）由 5-camera OpenDWM 世界模型渲染（Waymo/nuScenes）；可插拔 DriveForge-PAV-AR/OmniDreams/SimWAM；ego 仅用 5 相机观测+proprioception；benchmark config 使用 GPT-6 Astra 担任 3 个 subagent、OpenDWM 生成视觉、Waymo 初始化场景。
- **Final90 benchmark**：90 个 Waymo-grounded 安全关键场景（80% 多事件），每个有成功 reference rollout；用 SimWAM 作为开发策略挖掘困难场景，后人工筛查；720 rollouts（8 policies×90）；465 failures（64.58%）；metrics SR/CR/IV/Comfort/Efficiency/Overall Score（OS=100×mean(0.5C+0.5E if success else 0)）；Table 2 全部 8 policy 数值见上；AnchorReasoning(Qwen3) CR 8.89% 但 SR 37.78%（progress 不足），Qwen-Drive-R(SFT) OS 最高 33.26/Comfort 84.45% 但 CR 41.11%。
- **CARLA adversarial actor control**：6 种交互事件（cut-in/lead braking/crossing/turn-across/junction merge/opposite-side cut-in）×Reactive/TransFuser/SimLingo=18 条件，8s rollouts，NPC 4Hz；DriveVerse valid target contact 38.89%/TTC<0.5s 55.56%/boundary0/non-target0，最高 contact+TTC 且 0 违规/0 non-target；对 CCFM 33.33/50.00/16.67/22.22 等。
- **Bench2Drive reference policy**：oracle 设置，220 routes，DriveVerse DS 91.24/SR76.36%；高于 PDM-Lite86.82/74.40、LEAD84.10/70.90、CaRL79.30/52.70、Roach50.53/10.45、Think2Drive47.21/20.91；VLM swap 显示 VLM 选择敏感（GPT-6 Astra91.24/76.36、DeepSeek-V4.1-Flash88.73/70.45、GPT-6-Luna80.72/54.55）。
- **经验记忆**：60 次有效评估（SimWAM 开发策略）发现率 30.0%@10→47.5%@40→40.0%@60，故 cap 40 records；README 标注 outer refinement/Experience Memory 代码仍在 cleanup（未完全发布）。

---

## 3. 代码级/许可/审计（含 CPU 复现）

1. **仓库快照**：主 repo commit `f0b734018a42723cdfed383eaff98e3044698648`（2026-12-12T03:12:51+08:00 Initial commit），**246 tracked files**；快照保存 README/source README/requirements/driveverse.py/score.py/paper_scores.py/benchmark_data.py/docs/data-results 关键文件 + repo_tree/commit/table2_repro（未下载 HF 数据/模型权重，未保存全 repo）。
2. **CPU-only 复现检查**：系统 Python3 在 `/tmp` clone 的 repo/source 执行 `python3 -m driveverse score --index ../data/results/score_index.json --runs ../data/results/scored_rollouts.jsonl --out table2_repro.json`；**exit 0，输出 JSON 与 checked-in `data/results/table2.json` 完全相等**（8 policies、90 cases、720 rows；Schema `driveverse.score-table.v1`；`scored_rollouts.jsonl` 720 行 `driveverse.scored-rollout.v1`，仅评分输入非相机帧/原始模型输出/完整日志）。仅 score 路径执行；smoke/evaluate/data-check 未跑（缺 shapely/transforms3d/av，或需 HF 数据/GPU 模型）。
3. **代码/依赖**：`source/requirements-closed-loop.txt`: numpy/scipy/opencv-python-headless/pandas/pyarrow/pillow/shapely/transforms3d/av/matplotlib；source README 推荐 Linux/WSL2 Python3.12+FFmpeg（顶层 README 写 Python3.11+）；CLI 命令 smoke/design/develop/cases/data-check/evaluate/score-run/score/reference-progress；`data/results/README` 警告 null 表示不可用不是 0；`data/final90_index.json` / `source/assets/benchmark/final90_index.json` 固定 90 case 序；`score.py`/`paper_scores.py` 校验完整矩阵、重复、success/collision 互斥、有限数值并计算 SR/CR/IV/C/E/OS；HF `Young857/DriveVerse-Final90` 含 90 cases 761MB + refs 45MB 及 SHA256SUMS.txt，未下载。
4. **许可阻断**：repo 无根 LICENSE/LICENSE 文件（GitHub API `license: None`，raw 404）；README/docs 要求遵守 Waymo Open Dataset terms 与 HarnessDrive 条款；论文 arXiv nonexclusive-distrib 1.0 不覆盖代码/数据/模型；外部模型/数据条款独立；未下载权重/数据。
5. **S7/S5 边界**：主 benchmark 5-camera OpenDWM 视频世界模型（Waymo/nuScenes），非 CARLA 0.9.x/fixed-rig 6V 1600×900+LiDAR/radar；CARLA 仅用于单独 adversarial actor control 与 Bench2Drive reference-policy 验证；依赖外部 GPT-6 Astra/Luna/DeepSeek-V4.1 API + GPU 世界模型 + HF 数据；90 个 Waymo-grounded 场景，无 S5 work-zone/LEAD 语义/教师；Experience Memory 代码未完全发布；未实测（除 Table 2 离线聚合复现）。

---

## 4. 对 S7/S5 的判断

**S7：闭式评测环境/benchmark watchlist，不是部署候选/非 planner 替换。**
- 可借鉴：① agentic 场景生成 + reference-grounded solvability 验证（每个场景有成功 reference rollout）+ 5-camera 世界模型闭式评测 + 经验记忆精炼的评估流水线；② 可复现的离线评分器（SR/CR/IV/C/E/OS + 完整矩阵校验，本轮精确复现 Table 2）；③ 安全关键场景下政策能力缺口度量（8 策略 SR 20–50%，465/720 failures）。
- 不可直接用于 S7：无根 LICENSE 代码使用受阻；主评测为非 CARLA 5-camera OpenDWM 视频世界模型（无 LiDAR/radar/fixed-rig 6V 10Hz），CARLA 仅作 actor control/Bench2Drive 参考策略验证；依赖 GPT-6/VLM API 与 GPU 世界模型、未下载 HF 数据；无 3090/S7 集成测量；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD `ActiveScenario`/`InvadingTurn`/`ConstructionObstacle` 语义或教师证据。

---

## 5. CPU-only 校验

`experiments/ad_models/test_driveverse_contract.py` 已运行通过（读 snapshot/论文/repo/code/table2 事实，CPU only，无 GPU/CARLA/世界模型/HF 数据；离线 Table 2 复现已在 /tmp clone 中执行并保存输出）：

```text
OK: DriveVerse paper/repo/license/code-level check (CPU only).
  arXiv 2612.17071v2 (v1 2026-12-10/v2 2026-12-13, 13 pages, cs.RO; arXiv nonexclusive-distrib 1.0; no venue; PKU/BUPT/Sichuan/UMich/NVIDIA)
  GitHub young-tianyi/driveverse commit f0b7340... (2026-12-12, 246 tracked files); NO root LICENSE (API None/raw 404)
  HF Young857/DriveVerse-Final90 not downloaded; OpenDWM/DriveForge/OmniDreams/SimWAM checkpoints external; outer refinement code in progress
  CPU check: offline driveverse score on released 720 rows -> output exactly equals data/results/table2.json (8 policies x 90 cases)
  Final90: 90 Waymo-grounded scenarios/720 rollouts SR20-50%/465 failures (64.58%); Qwen-Drive-R(SFT) OS33.26 best; Anchor(Qwen3) CR8.89
  CARLA adversarial actor 38.89% contact/55.56% TTC<0.5s/0 boundary; Bench2Drive reference DS91.24/SR76.36 vs PDM-Lite86.82/74.40
  main benchmark 5-camera OpenDWM Waymo/nuScenes video world model not CARLA fixed-rig; CARLA only actor study+Bench2Drive; no 6V/LiDAR/radar/S5
```

事实/代码文件：`repos/ad_models/driveverse/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,source/...,data/results/...,table2_repro.json,repo_tree.txt,commit.txt}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.17071v2、13 页、8 作者/五机构、无 venue、paper arXiv nonexclusive-distrib 1.0；
- GitHub repo commit/tree/246 files、无根 LICENSE（API None/raw404）、HF 数据集/模型权重未下载、CLI/依赖/评分实现；
- CPU 离线 `driveverse score` 精确复现 `data/results/table2.json`（8 policies×90 cases，720 rows）；
- 论文 Final90/Table2、CARLA adversarial actor control、Bench2Drive ref policy、VLM swap、experience memory 数字及主 benchmark 5-camera OpenDWM 非 CARLA fixed-rig、无 S5 的边界。

### 没证明

- 代码/权重/数据许可可用性；HF Final90 数据可访问性/复现；OpenDWM/DriveForge/OmniDreams/SimWAM 世界模型与 policy 推理复现；smoke/evaluate/CARLA actor/Bench2Drive 本地复现；S7 6V/radar/CARLA fixed-rig 或 S5 迁移；未实测（仅 Table 2 离线聚合）。

---

## 7. 参考

- <https://arxiv.org/abs/2612.17071>
- <https://young-tianyi.github.io/driveverse/>
- <https://github.com/young-tianyi/driveverse>
- <https://huggingface.co/datasets/Young857/DriveVerse-Final90>（README 链接；未下载）
- `repos/ad_models/driveverse/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_driveverse_contract.py`
