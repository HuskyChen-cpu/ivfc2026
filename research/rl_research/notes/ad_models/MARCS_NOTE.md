# MARCS：用多 Agent GPT 6 Luna 把 WOMD-Reasoning 自然语言场景转成 YAML→Specification→Scenic→CARLA；46 场景 0 碰撞/97.8% 机动/96.2% 让行；无代码/权重、仅 Town05 四叉口、非 S7/S5

更新：2026-12-15  
来源：arXiv **2612.22690v1**（2026-12-14，24 页；cs.RO；paper **CC BY-NC-ND 4.0**；arXiv abs comment “Prepared for the Undergraduate Research Journal at UC Merced”）、论文 PDF 审计。**无公开 repo/code/data/权重链接**（arXiv/PDF 未发现），无本地 CARLA/Scenic/LLM API 运行。  
结论先行：MARCS 是 **CARLA 场景生成流水线**：输入 WOMD-Reasoning JSON（自然语言 Q&A 描述真实 Waymo 场景），先用 **4 个 GPT 6 Luna agent** 顺序填固定 YAML 模板（environment / ego / surrounding vehicles / interactions，各有 `SKILL.md` 指南、只改自己 section、缺失字段留空、输出校验），再由**规则步骤**将 YAML 转成 simulator-ready specification（记录默认值/假设，如 Town05、PRIMARY_4WAY、Lincoln MKZ 2017、距离 4–45m 等），最后由**第 5 个 GPT 6 Luna agent** 根据 specification 调用已验证 CARLA 行为库写 **Scenic 2.1.0b4** 程序，在 **CARLA 0.9.13** 运行。数据流：本地 WOMD-Reasoning **51,854** JSON → 四叉口且 1–3 周围车 **5,246** → 选 50 → **46** 成功转换并评测（4 skipped：2 ego 已在退出路口、2 U-turn）。结果（论文，未复现）：CARLA Town05、dt0.02s、70m/20s 窗口内 **46/46 完成、0/46 碰撞、45/46（97.8%）ego 完成指定机动、25/26（96.2%）应让行车辆减速≥50%**；长窗口 150m/40s：46/46 ran、2/46 collisions、46/46 maneuver、26/26 yields。基线（GPT-6.1 直接写 Scenic）：zero-shot A 0/50 无修复通过 Scenic、24/50 运行、19 转弯场景 0 完成、0 yield、median ego 5.2m；few-shot B 23/50 通过、23 ran、21/23 完成机动、50.1m median、6/23 碰撞、只有 2 个 ego yield；MARCS 0 rejected、46/46 ran、0/46 碰撞、45/46 maneuver、25/26 yields。**审计/边界**：**paper-only，无公开代码/数据/权重**；依赖外部 **GPT 6 Luna**（五 agent）和 **GPT-6.1**（baselines）API、**CARLA 0.9.13**、**Scenic 2.1.0b4**；仅 **Town05 一个四叉口、1–3 辆周围车、单一 Lincoln MKZ 2017**，不处理 traffic lights/crosswalks/U-turn/ego exiting，只评测 46 场景且有 LLM 输出方差；作者自述输入注释本身 LLM 写（~92% 人类判正确）、默认值会近似真实位置，窗口选择影响结果；**不是驾驶策略/规划器、无固定 rig 6V/LiDAR/radar、无 S5 work-zone/场景语义**；仅 **CARLA 场景生成/环境 watchlist**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **MARCS: Multi-Agent Reasoning for CARLA Simulations of Autonomous Driving from the Waymo Open Motion Dataset** |
| arXiv/状态 | **2612.22690v1**（2026-12-14；24 页；cs.RO）；paper **CC BY-NC-ND 4.0**；arXiv abs comment：**Prepared for the Undergraduate Research Journal at UC Merced**；无同行评审 venue/录用声明 |
| 作者/单位 | Nitya Narahari, Prerana Somarapu, Ayush Pandey；University of California, Merced（Computer Science and Engineering / Electrical Engineering） |
| 代码/权重 | **未发现公开 repo/code/data/weights 链接**（arXiv abs/PDF 均无 GitHub/HF/project URL）；附录含 prompt/behavior 表但未作为文件发布；paper-only 审计 |
| 依赖/许可 | paper CC BY-NC-ND 4.0；无 repo LICENSE；运行依赖外部 **GPT 6 Luna**（5 agents）、**GPT-6.1**（baselines）、**CARLA 0.9.13**、**Scenic 2.1.0b4**、WOMD-Reasoning 数据（上游条款） |

---

## 2. 方法/实验/结果

- **输入**：WOMD-Reasoning JSON（scenario metadata、environment、ego、surrounding vehicles、interactions 的 Q&A 自然语言；数据集约 2.94M Q&A over ~63k Waymo scenes）。
- **多 agent 抽取**：4 个 **GPT 6 Luna** agents 依次填固定 YAML 模板：Environment Agent、Ego Vehicle Agent、Surrounding Vehicle Agent、Interaction Agent；每个有 `SKILL.md` guide、只改自己的 YAML section、注释未说明字段留空、拒绝 malformed/out-of-schema 输出；普通代码每次验证只有该 section 改变，否则标失败。YAML 含 metadata、environment（Town05/`PRIMARY_4WAY`）、ego（approach/lane/distance/speed/intent）、最多 3 个 surrounding agents、interaction list。
- **规则 YAML→Specification**：无 LLM 的确定性步骤填默认值/假设并记录（例如默认速度 8 m/s；距离 clamp 4–45m；仅四叉口；ego 起始 approach；跳过 ego 已离开路口/U-turn；不建模红绿灯/斑马线）；每个 assumed value 写入 verification report。
- **Scenic writer agent**：第 5 个 GPT 6 Luna agent 依 specification 写 **Scenic 2.1.0b4** 程序，调用预先在 CARLA 测试过的行为库（6 种：如 `FollowTrajectory`、`YieldTo`、`YieldToEgo`、`DrivesUntilNearIntersection`、`AccelerateWhenClose` 等；常量含制动减速度 4 m/s²、cleared margin 15m、stopped 判定等），放置 ego/adversary 到 approach lane 并写 termination（70m/20s；长窗口 150m/40s）。
- **仿真**：CARLA 0.9.13、Town05、单一车型 Lincoln MKZ 2017、dt=0.02s（最多 6000 steps），每批最多 9 个场景重启模拟器；记录每车位置/朝向/速度；自动脚本检测碰撞（4.9m×1.9m boxes overlap）、ego 机动（heading change 与期望差 <30°）、让行（速度下降≥50%，只算曾 >1m/s 的车）。
- **Baselines**：GPT-6.1 直接由 raw JSON 写 Scenic；Baseline A zero-shot（无 lane structure/behavior library）；Baseline B few-shot（system prompt 给 4 个正确示例程序，不做行为修复；A 仅 mechanical syntax repair）。
- **结果（论文，未复现）**：

| Metric（CARLA 0.9.13 Town05） | Baseline A zero-shot | Baseline B few-shot | MARCS |
|---|---:|---:|---:|
| Scenic accepted without repair | 0/50 | 23/50 | — |
| Runs in CARLA | 24/50 | 23/50 | **46/46** |
| Ego completes intended maneuver（70m/20s） | 0/19 turn scenarios | 21/23 runs（8/9 turns） | **45/46（97.8%）** |
| Yields observed | 0 | 2/2 that ran（仅 ego） | **25/26（96.2%）** |
| Collisions | N/A | 6/23 runs | **0/46** intersection window；2/46 long window |
| Median ego distance | 5.2 m | 50.1 m | 135.8 m |

- 46 评测场景：straight 19 / left 14 / right 13；初速 3–20 m/s；70 辆 surrounding vehicles（6 场景 0 辆、20 场景 1 辆、10 场景 2 辆、10 场景 3 辆）；35 场景含至少一个 yield；46 程序只用 `FollowTrajectory` + yield behaviors。长窗口 150m/40s：46/46 ran、2/46 collisions（均在路口窗口外，车辆继续同车道）、46/46 maneuver、26/26 yields。

---

## 3. 代码级/审计/限制

1. **无公开代码/数据可审计**：arXiv abs/PDF streams 未发现 GitHub/HF/project URL；没有 repo commit/tree/LICENSE；附录给出 baseline prompt、agent guides/behavior tables，但不是可运行包；依赖外部 API 与 CARLA/Scenic 环境。
2. **评估范围窄**：只支持 four-way intersections + 1–3 surrounding vehicles + 固定 ego 起始 approach；跳过 ego 已在 exit 路口（2）和 U-turn（2）；不建模 traffic lights/crosswalks；只 Town05 + CARLA 0.9.13 + Lincoln MKZ 2017；46 场景样本小；LLM 输出 run-to-run 可变；窗口选择影响 collision/maneuver/yield；源 WOMD-Reasoning 注释由 LLM 生成（作者引 ~92% human judged correct），默认值导致近似而非精确还原轨迹。
3. **非 S7/S5 规划器**：只生成 CARLA 场景，不输出驾驶轨迹/控制；无 fixed-rig 6V/LiDAR/radar 输入或 S7 接口；无 work-zone/LEAD `ActiveScenario`/`InvadingTurn`/`ConstructionObstacle` 语义；未本地 CARLA/Scenic/GPT 运行（未实测）。

---

## 4. 对 S7/S5 的判断

**S7：CARLA 场景生成/环境 watchlist，不是部署候选/规划器。**
- 可借鉴：将文本/真实驾驶场景注释转成结构化 YAML→规则 specification→Scenic/CARLA 场景的分解；固定行为库 + 逐步 verification + assumption logging，可用于构造 policy stress test / corner-case 场景。
- 限制：仅 Town05 四叉口、CARLA 0.9.13、单一车型、46 场景、外部 GPT 6 Luna API、无代码/权重；无 S7 6V fixed-rig 接口/闭环 policy 评测；不改变 AlignDrive→SparseDriveV2→HiP-AD 顺序和 SafeDriveVLA fallback。
- **S5**：无 work-zone/S5 场景语义或教师能力；路口/让行场景≠施工区。

---

## 5. CPU-only 校验

`experiments/ad_models/test_marcs_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 CARLA/Scenic/LLM API）：

```text
OK: MARCS paper/license/contract check (CPU only).
  arXiv 2612.22690v1 (2026-12-14, 24 pages, CC BY-NC-ND 4.0; UC Merced undergrad research journal note)
  no public repo/code/data/weights links; paper-only audit
  4 GPT 6 Luna agents fill YAML (environment/ego/surrounding/interactions) -> rule-based spec -> 5th GPT 6 Luna writes Scenic 2.1.0b4
  CARLA 0.9.13 Town05 Lincoln MKZ 2017 dt0.02s; 51,854 files -> 5,246 four-way -> 50 selected -> 46 evaluated
  MARCS 46/46 ran, 0/46 collisions (70m/20s), 45/46 maneuver (97.8%), 25/26 yields (96.2%); long window 2/46 collisions
  baselines GPT-6.1 zero-shot 0/50 accepted, few-shot 23/50 accepted (6/23 collisions); Town05-only/no S7/S5; environment watchlist
```

事实文件：`repos/ad_models/marcs/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.22690v1、24 页、3 作者/UC Merced、paper CC BY-NC-ND 4.0、UC Merced undergrad journal note；
- 无公开 code/data/weights 链接（paper-only）；
- 多 agent YAML→规则 specification→Scenic 流水线、CARLA 0.9.13/Town05 设置、46 场景结果与 GPT-6.1 基线对比；
- 无 S7/S5 部署/教师边界与 paper 限制。

### 没证明

- 任何本地/外部代码或数据可复现性；GPT 6 Luna 输出稳定性/API 成本；更多地图/场景/施工区支持；对 S7/S5 的实际收益；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.22690>
- `repos/ad_models/marcs/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_marcs_contract.py`
