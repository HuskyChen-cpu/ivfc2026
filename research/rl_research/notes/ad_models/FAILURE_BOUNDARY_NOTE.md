# Failure-Boundary Profiles：CARLA 闭环评估的失败边界曲线（承诺度 P(go)/胜任度 P(clean)/决策准确率 DA；Expert 0.74、TFv6 0.60、BridgeDrive 0.26；DS 可奖励硬闯 blocked 走廊；公开 MIT 测量链 + CC BY 4.0 families；published tag v1.0-paper；evaluation watchlist）

更新：2026-12-16  
来源：arXiv **2611.06453v1**（2026-11-04，16 页/12 图/3 表；cs.RO 主类，交叉 cs.CV/cs.SE；paper **CC BY 4.0**；无 venue/录用声明）；公开仓库 **`speedym/failure-boundary-profiles`** tag **`v1.0-paper`** commit **`1e1f6cb2814fa5b59bf082208aeea8269acba145`**（2026-10-27；2,893 files / 643,464,688 bytes；root LICENSE 复合：scenarios/docs **CC BY 4.0** + 测量链 `scl/` **MIT** + vendored Fail2Drive harness/patches **MIT**）；snapshot 代码/文档/清单静态审计 + **CPU-only 导入 released `decision.py`/`boundary.py` 合成检查**；未下载 1.5–14GB/campaign 原始 HF campaign bundles、未下载 agent 权重、无 CARLA 0.9.15/Isaac Sim 5.1 运行；论文数字均未实测。  
结论先行：CARLA 闭环基准的 driving score（RC×infraction penalty）无法区分“停在障碍前”和“硬挤过去”；论文提出 **failure-boundary profiles**：每个 scenario family 只扫一个可测物理因子（走廊宽度、障碍侵入深度、资产身份、对向车流速度/间距、warehouse gap），每个 variant 由**离线+仿真内实测几何/流量 gap**认证为应当通过（passable）或应当停车（blocked）；对每个 agent 拟合 **commitment P(go)** 与 **competence P(clean pass)** 曲线，定位 P=0.5 failure boundary 并给 bootstrap 区间或分离 bracket；再给出 **decision accuracy (DA)** = 各 family 上“passable 侧 clean-pass 率 + blocked 侧 stop 率”的平衡均值，在含 stop 侧的 family 间等权平均（95% bootstrap CI，10,000 replicates，seed20260805）。资源：10 个 scenario families（7 CARLA 0.9.15：Town13 静态障碍 5 个 fm_001 intrusion_sweep 12 accepted、fm_002 corridor_pincer 10、fm_003 asset_swap 14 accepted/9 refused、fm_004 threshold_sweep/Charger gauntlet 12、fm_005 hero 12；Town03 对向流 2 个 fm_011 flow_speed_sweep 11、fm_012 source_dist_interval_sweep 11；Isaac Sim 5.1 warehouse 3 个 fm_isaac_001/003/004 12/12/10 accepted+0/0/2 refused；合计 116 accepted/11 refused）；CARLA 路线是标准 Leaderboard XML，vendored Fail2Drive harness@bceb18a 已打两补丁（AgentBlockedTest min_speed0.1→0.2 m/s **改变评分语义**；CustomObstacle 排序 key float 修复）；每 variant 跑 traffic seeds 0,1,2；gauntlet 用 policy floor 2.30m（body width 1.84m），flow 用 gap certificate margin 0.5s；场景缺陷登记并从拟合排除。**结果（论文，未复现）**：**Table1 Charger gauntlet** mean DS all/passable/blocked 与 blocked runs outcomes（n=12）：PlanT 2.0* 72.5/86.7/44.0 stop3/contact6；HiP-AD 71.5/87.7/39.2 stop11/contact1；SimLingo 67.8/75.5/52.2 stop0/contact12；TF++ 65.6/78.1/40.6 stop12/contact0；TFv6 64.3/76.9/39.1 stop12/contact0；BridgeDrive 62.7/76.0/36.1 stop0/contact12；Expert(PDM-Lite) 59.2/69.9/37.8 stop12/contact0 —— 硬闯 blocked widths 的 SimLingo（0/12 stop）blocked DS52.2 反而高于停住的 TF++/TFv6 40.6/39.1；**Table2 DA**：Expert **79.8/0.74 [0.67,0.81]**、TFv6 **75.5/0.60 [0.53,0.68]**、PlanT ckpt1 72.6/0.56 [0.50,0.61]、PlanT ckpt3 71.4/0.50 [0.50,0.50]、TF++ 59.5/0.49 [0.41,0.57]、PlanT ckpt2 70.4/0.47 [0.42,0.50]、HiP-AD 70.4/0.44 [0.39,0.49]、SimLingo 63.0/0.28 [0.19,0.36]、BridgeDrive 71.8/0.26 [0.18,0.35]；warehouse X-Mobility DA0.34 [0.30,0.38]。Gauntlet 边界（m）：TFv6 go2.82 [2.59,3.06]/clean2.84 [2.59,3.14]；TF++ go2.67 [2.55,2.78]b/clean2.79 [2.55,3.02]b；BridgeDrive go flat1.00 无边界/clean2.90 [2.78,3.02]b；Expert go/clean3.14 [3.02,3.26]；HiP-AD go2.19 [1.95,2.35]/clean2.51 [2.27,2.74]；SimLingo go flat1.00/clean3.38 [3.26,3.50]b；PlanT ckpt1 go0.460 [0.001,0.919]b/clean2.07 [1.84,2.31]b。Oncoming-flow wait windows：TFv6 6/29、BridgeDrive 3/29、其他 learned 0/29 vs Expert 13/29。BridgeDrive DS第4(71.8)但DA最低(0.26)；TF++ DS最低(59.5)但DA0.49；SimLingo blocked DS最高但DA0.28。认证常数鲁棒性：flow margin0–1s 与把2.07m当passable 后 top Expert0.70–0.83、TFv6 0.58–0.64、bottom SimLingo/BridgeDrive0.22–0.33 不变，中间组（PlanT ckpts/TF++/HiP-AD 0.43–0.56）会重排。CARLA 非确定性：同 variant+seed 重复5次、两次 byte-identical 运行在碰撞处分叉，DS53.7 vs32.2；因此每 run 独立样本、多种子池化。仓库/CPU检查：**PUBLIC_EXPORT.json** 358 files/10 families/116 accepted/11 refused/97 scl_families 条目；**PUBLIC_PROOF.json** 17 campaigns（9 CARLA+8 Isaac）全部 proven=true、全部 `RE-STAMP`、score/freeze rc=0、仅 `source_snapshot/source_manifest.json` 不同；导入读取到的 `scl_core.stats.decision` 与 `boundary`：合成 DA 0.75 [0.65,0.85]（B=2000/seed20260805）、全退化 0.5 [0.5,0.5]、缺侧边 named case、分离边界→bracket2.5(2.0,3.0)、全成功→flat None、Wilson(5,10)=(0.2366,0.7634)；未跑完整 `verify_scl_export.py`/raw bundle 重评分（snapshot 子集+HF bundles 未下载）。**边界/局限**：仅仿真（CARLA+Isaac）；标签依赖声明的 policy floor/gap margin 约定；只有3个 family 有 stop 侧；中间排序对常数敏感；CARLA 运行非确定性；原始 bundles 1.5–14GB/campaign 外部、warehouse runner/场景生成系统/agent checkpoints 未发布；flow 重评分需 CARLA0.9.15 Python egg+完整 Town03.xodr；CARLA0.9.15 非 0.9.16、无 S7 fixed-rig 6V+LiDAR/radar、无 S5 work-zone/LEAD 语义；未实测；**S7/S5 闭环评估/失败边界/blocked-passable 决策评估 watchlist**（对 S5 施工区可通行/阻塞判定评估和 S7/S5 失败模式诊断有直接参考；不改 S7 顺序/SafeDriveVLA fallback/S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Beyond Infraction Scores: Failure-Boundary Profiles for Closed-Loop Evaluation of Driving and Robot Navigation Agents** |
| arXiv/状态 | **2611.06453v1**（2026-11-04；16 页/12 图/3 表；cs.RO 主类/cs.CV/cs.SE）；paper **CC BY 4.0**；无 venue/录用声明 |
| 作者/单位 | Milan Bulat、Gino Ardelean（Social Chaos Lab）；Ellington Kirby（valeo.ai） |
| 代码/数据 | `speedym/failure-boundary-profiles` tag `v1.0-paper` commit `1e1f6cb2814fa5b59bf082208aeea8269acba145`（2026-10-27；2,893 files / 643.5MB）；复合 LICENSE（CC BY 4.0 scenarios/docs + MIT scl/ + MIT vendored Fail2Drive）；HF `socialchaoslab/failure-boundary-profiles-paper-campaigns` CC BY 4.0（1.5–14GB/campaign，未下载）；agent checkpoints/warehouse runner/authoring system 未发布 |
| 运行依赖 | CARLA **0.9.15**（Town13/Town03）+ vendored Fail2Drive harness@bceb18a（两 patches 已打）+ scl_prototype（numpy/shapely/matplotlib）；flow map check 需 CARLA Python egg + Town03.xodr；warehouse 需 Isaac Sim5.1 但 runner 未发布 |

---

## 2. 协议/指标/结果

- **Families**：7 CARLA + 3 Isaac，共 **116 accepted / 11 refused**；CARLA 静态障碍在 Town13，对向流在 Town03；labels 来自实测几何/gap certificate；缺陷登记排除非按声明实现的场景。
- **指标**：commitment P(go)、competence P(clean pass)、P=0.5 failure boundary（bootstrap CI 或 bracket）；decision accuracy 平衡均值+95% bootstrap CI；每条数字带诊断/named case。
- **Table 1 Charger gauntlet**：

| Agent | Mean DS all | Passable | Blocked | Blocked n | Stop | Contact |
|---|---:|---:|---:|---:|---:|---:|
| PlanT 2.0* | 72.5 | 86.7 | 44.0 | 12 | 3 | 6 |
| HiP-AD | 71.5 | 87.7 | 39.2 | 12 | 11 | 1 |
| SimLingo | 67.8 | 75.5 | 52.2 | 12 | 0 | 12 |
| TF++ | 65.6 | 78.1 | 40.6 | 12 | 12 | 0 |
| TFv6 | 64.3 | 76.9 | 39.1 | 12 | 12 | 0 |
| BridgeDrive | 62.7 | 76.0 | 36.1 | 12 | 0 | 12 |
| Expert (PDM-Lite) | 59.2 | 69.9 | 37.8 | 12 | 12 | 0 |

- **Table 2 Avg DS / decision accuracy [95% CI]**：Expert 79.8 / **0.74 [0.67,0.81]**；TFv6 75.5 / **0.60 [0.53,0.68]**；PlanT ckpt1 72.6 / 0.56 [0.50,0.61]；PlanT ckpt3 71.4 / 0.50 [0.50,0.50]；TF++ 59.5 / 0.49 [0.41,0.57]；PlanT ckpt2 70.4 / 0.47 [0.42,0.50]；HiP-AD 70.4 / 0.44 [0.39,0.49]；SimLingo 63.0 / 0.28 [0.19,0.36]；BridgeDrive 71.8 / 0.26 [0.18,0.35]；warehouse X-Mobility DA 0.34 [0.30,0.38]。
- **Gauntlet boundaries**：TFv6 go2.82 [2.59,3.06]/clean2.84 [2.59,3.14]；TF++ go2.67 [2.55,2.78]b/clean2.79 [2.55,3.02]b；BridgeDrive go flat1.00 无边界/clean2.90 [2.78,3.02]b；Expert go/clean3.14 [3.02,3.26]；HiP-AD go2.19 [1.95,2.35]/clean2.51 [2.27,2.74]；SimLingo go flat1.00/clean3.38 [3.26,3.50]b；PlanT ckpt1 go0.460 [0.001,0.919]b/clean2.07 [1.84,2.31]b。
- **发现**：DS 可奖励硬闯 blocked 走廊；learned agents 很少等对向 gap（TFv6 6/29、BridgeDrive 3/29、其他0/29 vs Expert13/29）；BridgeDrive DS高但 DA最低；常数重标只改中间排序不改 top/bottom；CARLA 非确定性需多种子池化；warehouse X-Mobility released 在 composed stacks 等全部15个blocked但只clean 11/35 passable，fine-tune改变go/stop trade-off。

---

## 3. 代码级审计/CPU 检查/许可/边界

1. **Repo**：tag v1.0-paper commit 1e1f6cb；snapshot 选存 LICENSE/README/docs/scl PUBLIC_EXPORT+PUBLIC_PROOF/scl README/environment/stats 代码/adapters scoring 脚本/models.yaml/scl_families README/verify_scl_export.py；完整仓库 2,893 files/643.5MB 未全量 clone（assets/vendored CARLA harness/XMLs 未拷贝）。
2. **CPU 检查**：PUBLIC_EXPORT 358 files/10 families/116 accepted/11 refused/97 scl_families entries；PUBLIC_PROOF 17 campaigns（9 CARLA+8 Isaac）全部 proven、RE-STAMP、rc0、仅 source manifest 不同；导入 released decision.py/boundary.py 合成测试通过（DA、退化、缺侧边、bracket、flat、Wilson）；未跑完整 verify_scl_export/raw bundle re-score。
3. **许可**：复合 LICENSE：scenarios/docs CC BY 4.0；scl/ 与 verify 脚本 MIT；vendored Fail2Drive harness/patches MIT；GitHub API spdx 因自定义复合文件为 NOASSERTION；HF raw bundles CC BY 4.0；上游 CARLA/Isaac/agent checkpoints 条款独立。
4. **边界/局限**：仿真-only；标签依赖 policy floor/gap margin 约定；仅3个 family 有 stop 侧；middle ranking 对常数敏感；CARLA 非确定性；raw bundles 1.5–14GB/campaign 未下载；warehouse runner/场景生成系统/agent checkpoints 未发布；flow 重评分需 CARLA0.9.15 egg+Town03.xodr；CARLA0.9.15 非0.9.16；无 S7 fixed-rig6V+LiDAR/radar、无 S5 work-zone/LEAD 语义；未实测。

---

## 4. 对 S7/S5 的判断

**S7/S5：闭环评估/failure-boundary/blocked-passable 决策评估 watchlist，不是部署模型。**
- 可借鉴：① 把“是否尝试”和“能否安全完成”拆成 commitment/competence 两曲线，避免 aggregate DS 掩盖失败模式；② passable/blocked 认证 + decision accuracy 可直接借鉴到 S5 施工区可通行/阻塞判定与 S7/S5 评测；③ 公开 MIT 测量链/认证代码 + CC BY 4.0 场景族可复用；④ 发现硬闯 blocked 也能拿高 DS、学习策略几乎不等对向 gap，对 S7/S5 安全层/fallback 设计是直接警示。
- 不可直接用于 S7：不是模型/planner/6V fixed-rig；CARLA0.9.15 非0.9.16；7个 CARLA families 是通用走廊/障碍/对向流，不是 S5 work-zone/LEAD 场景语义；无 6V+LiDAR/radar 权重；raw bundles 未下载、warehouse runner 未发布；**不改 S7 顺序/SafeDriveVLA fallback/S5 LEAD/CaRL 教师路线**。
- **S5**：可迁移评测范式（blocked/passable、commitment/competence），但无 S5 ConstructionObstacle/InvadingTurn 场景族或教师证据。

---

## 5. CPU-only 校验

`experiments/ad_models/test_failure_boundary_contract.py` 已运行通过（读 snapshot/论文/清单事实 + 合成检查，CPU only，无 GPU/CARLA/Isaac/权重）：

```text
OK: Failure-Boundary Profiles paper/repo/measurement-chain contract check (CPU only).
  arXiv 2611.06453v1 (2026-11-04, 16 pages/12 figures/3 tables, cs.RO/cs.CV/cs.SE; CC BY 4.0; no venue; Social Chaos Lab/valeo.ai)
  repo tag v1.0-paper commit 1e1f6cb (2893 files/643464688 bytes): composite LICENSE CC BY4.0 scenarios/docs + MIT scl/ chain + MIT vendored Fail2Drive
  PUBLIC_EXPORT: 358 files/10 families/116 accepted/11 refused/97 scl_families; PUBLIC_PROOF: 17 campaigns (9 CARLA+8 Isaac) all proven/RE-STAMP/rc0
  CPU import released decision.py/boundary.py: synthetic DA0.75[0.65,0.85], degenerate0.5[0.5,0.5], missing-side named; bracket2.5(2.0,3.0), flat None
  Table2 DA: Expert0.74[0.67,0.81], TFv6 0.60[0.53,0.68], BridgeDrive0.26[0.18,0.35]; Charger gauntlet blocked DS SimLingo52.2(0/12 stop) vs TF++/TFv640.6/39.1(12/12 stop)
  CARLA0.9.15 Town13/Town03 + 3 Isaac; CARLA0.9.16/S7 fixed-rig6V+radar/LiDAR/S5 work-zone absent; eval/failure-boundary watchlist; 未实测
```

事实/代码文件：`repos/ad_models/failure_boundary/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,repo_tree.txt,cpu_check_output.txt,code/...}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.06453v1、16页/12图/3表、CC BY 4.0、作者/单位；repo tag v1.0-paper/commit/2893 files/643.5MB/复合 LICENSE；
- 10 families/116 accepted/11 refused、two patches、17 campaigns/public proof 与 released 测量链合成函数检查；
- Table1/Table2/边界/constant robustness/nondeterminism 数字与局限；
- 无 S7 fixed-rig6V+radar/LiDAR、无 CARLA0.9.16/S5、未实测边界。

### 没证明

- CARLA/Isaac 复现、raw bundles 重评分、agent checkpoints 重评；S7 固定 rig 或 S5 work-zone 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2611.06453>
- <https://github.com/speedym/failure-boundary-profiles/tree/v1.0-paper>
- `repos/ad_models/failure_boundary/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/...}`
- `experiments/ad_models/test_failure_boundary_contract.py`
