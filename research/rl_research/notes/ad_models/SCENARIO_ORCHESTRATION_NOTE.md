# Scenario Orchestration for Closed-loop Policy Evaluation of Autonomous Driving（arXiv 2611.09888v1；University of Toronto/McGill University；Frieda Rong*/Zhaoyue Wang*/Veer Kapadia/Vishaka Rajani/Aren A. Babikian/Xujie Si/Mahsa Golchoubian/Raquel Urtasun/Igor Gilitschenski；CARLA 闭环场景执行/策略评估：通过 constrained optimization 对 non-ego actors 做 re-timing/re-routing/re-assignment 以保持 scenario intent；区分 scenario realization（3 ordered scenes）与 policy failure（5 类）；6 ego policies × 6 scenario families × 4 methods=144 cells；HTML 5 编号图/3 编号表，paper CC BY 4.0；无公开 repo/code/data/weights；snapshot root 4 metadata files only；S7/S5 closed-loop policy evaluation/scenario orchestration watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2611.09888v1**（提交 2026-11-06T18:58:27Z；cs.RO；comments **8 pages, 5 figures**；无 journal ref/DOI；HTML **5 编号图/3 编号表**（Fig. 1–5；TABLE I–III）；PDF 未下载、页数未本地核验；paper **CC BY 4.0**（HTML 页脚 License: CC BY 4.0））；9 作者 Frieda Rong*、Zhaoyue Wang*、Veer Kapadia、Vishaka Rajani、Aren A. Babikian、Xujie Si、Mahsa Golchoubian、Raquel Urtasun、Igor Gilitschenski（University of Toronto CS / McGill University ECE；* 共同一作；通讯 `frieda@cs.toronto.edu`）；**无公开 repo/project page/code/data/weights**（HTML 无 GitHub/项目/数据链接；GitHub 精确标题搜索 total_count 0 on 2026-12-19）；**snapshot root 4 metadata files only**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）。

结论先行：论文研究 CARLA 闭环策略评估中的 **closed-loop drift**：预先 script 的 actor 路线/速度/行为在 ego 策略响应后无法保证目标交互发生；learned/reactive actors 也未必可靠实现特定 scenario intent。提出 **scenario orchestrator**：持续监控 joint traffic state，通过三类 directive 调整 non-ego（“ado”）actors：**re-time an actor**（按 ego 在 conflict point 的预测 occupancy window 调整速度）、**re-route an actor**、**re-assign an actor/hero**（当前 actor 不可行时改派另一 actor 承担 intent）；每步解 constrained optimization `min_{θ∈Θ} J(θ) s.t. I(θ)=1`，J=intervention cost，I=directives D1..D4 的约束指示向量，θ=离散/连续决策参数；目标是在限制干预、保持 traffic feasibility 下保持 intended interaction。另将 **scenario realization** 与 **policy failure** 区分：scenario 由 3 个有序 scene（Initial/Intention/Terminal；全部满足才算 realized；第二→第三 scene 绑定同一 ado actor；阈值示例：box-to-box ≤1m、视野内 ≥0.5s、TTC ≤3s、ego ≤40m、merge 0.5–10m、hard-brake ≤−2.5m/s²、overtake 对向车 ≤4m）定义；policy failure 分 5 类（collision/near-collision/harsh swerving >6m/s/off-road collision/recovery failure）。评测张量 **6 ego policies × 6 scenario families × 4 methods = 144 cells**：ego policies 为 IDM-A（assertive）、IDM-B（basic: IDM+PID+MOBIL）、IDM-C（conservative）、PlanT 2.0（privileged BEV raster）、SimLingo（vision LLM）、TFv6（vision end-to-end）；scenario families 为 red-light/left-turn/right-turn（intersection）与 cut-in/hard-brake/overtake（highway/multi-lane）；methods 为 ProSim（learned reactive actors）、LASER（LLM orchestration）、OSC2Runner（trigger-based scripted）与 Ours（constrained-optimization orchestration）；superscript 为 search budget/attempts 或 scalability（actor 数）。结果（HTML v1，**未实测**）：**Table I scenario success rate（3 scenes 平均，held-out IDM-A/IDM-C，先在 IDM-B 调参）**：Ours 六族全部 **3.0+1**（red light/left turn/right turn/cut-in/hard brake/overtake）vs ProSim 1.0+4 / 2.0+29 / 1.0+3 / 1.0+10 / 2.5+5 / 2.5+1；LASER 2.0+1 / 2.0+3 / 2.0+3 / 2.0+2 / 3.0+1 / 2.5+1；OSC2Runner 1.0+1 / 1.0+14 / 2.0+1 / 1.0+30 / 2.0+9 / 3.0+4。**Table II policy failure rate（out of 5；red light+cut-in 两场景平均；6 ego policies）**：Ours IDM-A 3.0+19.5、IDM-B 2.0+19.5、IDM-C 1.5+18、PlanT 2.0 2.5+17、SimLingo 2.5+15、TFv6 2.0+19.5；ProSim 1.5+5 / 1.0+4 / 1.0+6 / 1.5+6 / 1.5+4 / 2.0+7；LASER 2.0+4.5 / 2.0+4.5 / 1.0+3 / 1.0+3 / 1.5+3 / 1.5+4.5；OSC2Runner 1.5+3 / 1.0+6 / 1.0+3.5 / 2.5+5 / 1.5+4 / 2.0+6。其余观察：ProSim 对不同参数化政策最不 adapt（sensitive to spawn/goal）；OSC2Runner 需更多 attempts 且仍不能可靠完全成功；仅 Ours 在所有 IDM 政策上通过所有场景；OSC2Runner 在 0m 调参后对 actor spawning offset 变化失败（actor 过早/过远），Ours 一次调参可适应；OSC2Runner 在预算内未能对 PlanT 2.0 生成 left-turn collision，而 Ours 在 3/3 random initializations 可生成；定性上 SimLingo/TFv6 采用 evasive maneuvers，PlanT 2.0 是唯一会安全停车再通过交叉口的 policy；red-light 因违规 actor 意外性最难；Ours 对 learned policies 干预更多；**Fig. 4** 通过 TTC threshold 0–2s 展示可控 solvability（left-turn/PlanT 2.0）。局限：无 dedicated Limitations 节；conclusion 明示当前依赖 **manually specified traffic behaviors**（如按 actor 执行 intent 可能性排序），复杂/开放场景不可扩展；未来工作是把 data-driven actor models 与 objectives/constraints 结合；HTML 未写 CARLA 版本/map/Leaderboard/OSC2Runner 版本；无公开 code/data/weights；**S7/S5 closed-loop policy evaluation/scenario orchestration watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Scenario Orchestration for Closed-loop Policy Evaluation of Autonomous Driving** |
| arXiv/状态 | **2611.09888v1**（2026-11-06T18:58:27Z；cs.RO；comments 8 pages, 5 figures；无 journal ref/DOI；HTML 5 编号图/3 编号表；paper CC BY 4.0） |
| 作者/单位 | Frieda Rong*、Zhaoyue Wang*、Veer Kapadia、Vishaka Rajani、Aren A. Babikian、Xujie Si、Mahsa Golchoubian、Raquel Urtasun、Igor Gilitschenski；University of Toronto CS / McGill ECE；* frieda@cs.toronto.edu |
| 项目/代码/许可 | 无公开 repo/project page/code/data/weights（GitHub 搜索 0）；paper **CC BY 4.0**；snapshot root 4 metadata files only |
| 方法/结果 | CARLA closed-loop scenario orchestrator：re-time/re-route/re-assign + constrained optimization；3-scene realization vs 5-category policy failure；Table I Ours 3.0+1 ×6；Table II highest policy failure rate across 6 policies；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **Method**：scenario orchestrator 每步处理 joint traffic state，re-time/re-route/re-assign non-ego actors 以保持 scenario intent（`min J(θ) s.t. I(θ)=1`）；Table III 定义 3 个有序 scene 的有效条件；policy failure 5 类。
- **Results**：Table I 六族 Ours 3.0+1；Table II 6 policies 上 policy failure rate 最高（IDM-A 3.0+19.5 … TFv6 2.0+19.5）；OSC2Runner offset/budget 失败；Ours 3/3 random initializations 对 PlanT 2.0 生成 left-turn collision；Fig. 4 TTC 可控性；Fig. 5 offset 适应性。
- **局限**：手动 traffic behaviors/actor ranking 不可扩展；未来 data-driven actors；CARLA 版本未写；无代码/数据/权重；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：**无公开 repo/code/data/weights**（GitHub 搜索 0）；paper-only snapshot root **4 metadata files only**（无 `code/`、`commits.txt`、`cpu_check_output.txt`）。
2. **CPU-only 审计（2026-12-19）**：HTML 元数据/5 编号图/3 编号表解析；无可执行代码；无 GPU/CUDA/CARLA/数据/权重；无 caches；`test_scenario_orchestration_contract.py` 通过。
3. **许可**：paper **CC BY 4.0**；无 repo/LICENSE；外部 CARLA/policies/baselines 条款独立。
4. **边界**：CARLA 闭环评估/场景执行方法；非 AD policy/planner、无 fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：closed-loop policy evaluation/scenario orchestration watchlist；不是策略/教师。**
- 可借鉴：scenario realization vs policy failure 的分离；3 个有序 scene 的 realization 定义；re-time/re-route/re-assign 与 constrained-optimization orchestration；对 offset/ego variation 的鲁棒性评估；6×6×4 评测张量。
- 不可直接用于 S7/S5：仅 CARLA 场景执行评测方法，无公开代码/权重/数据；CARLA 版本/地图/Leaderboard 未说明；手动指定行为不 scalable；无 S5 work-zone/LEAD/CaRL/CARLA0.9.16/fixed-rig6V；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_scenario_orchestration_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 4 metadata files only**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）。
- 关键事实、Tables I–III 数字、无公开 repo/code、paper CC BY 4.0、未实测、路线断言通过。
