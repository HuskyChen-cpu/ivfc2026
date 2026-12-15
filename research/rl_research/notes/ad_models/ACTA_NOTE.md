# ACTA：自然语言反馈的 LLM agent 控制器调参（CARLA 0.9.16 MPC+path planner 21 参数；fast 终止 39.5→30.8s、cautious 39.5→44.9s，held-out 无接触；代码公开、README 声称 MIT 但无根 LICENSE；controller tuning watchlist）

更新：2026-12-16  
来源：arXiv **2612.22550v1**（2026-12-14，32 页/10 图；cs.RO 主类，交叉 cs.AI/eess.SY；paper **CC BY 4.0**；无 venue/录用声明）、论文 PDF/abs、GitHub **`my-rice/acta-agentic-control`**（commit `7ff1281db9d8d8044e7b10451973fb125361d368`，2026-12-11T15:21:33Z，default branch `master`，328 files/104,584,865 bytes）静态/代码级审计 + snapshot 内 **CPU-only params/records 检查**。未下载 CARLA/LLM/渲染/大资产，未跑 CARLA 0.9.16/LLM 调参；除本地 21 参数/记录一致性检查外结果均为论文报告（**未实测**）。  
结论先行：ACTA 是 **LLM/coding agent 闭环调参框架**（不是端到端 AD 规划器）：任务规格、评估 pipeline、硬约束、held-out 评估全部冻结，agent 根据当前 incumbent、历史实验记录与反馈提出候选控制器配置，冻结评估器闭环合成/测量；定量模式用标量 design cost + 考虑训练 seed 波动的接受规则；定性模式由人对同组设计实例的 paired evidence 判断并给自由文本反馈；搜索结束才跑一次 held-out；每次迭代记录候选实现、指标、反馈、解释/假设/接受与否。论文三案例：(i) **orca_inhand** PPO 灵巧手方块重定向（定量，ACTA 用 1/3 训练 runs 超过 random search/贝叶斯优化，held-out design cost 0.177 自主/0.190 人环 vs random 0.271/TPE 0.305）；(ii) **carla_overtake**（CARLA 0.9.16，Lincoln MKZ，Town01 spawn20→30 约352m 两 90°弯，2 辆 4–8m/s 慢车，dt0.1/seed0）：固定两层栈 = Paden 系 path planner（曲率速度剖面 vc/a_lat_max/a_long_max、FOLLOW→LC_LEFT→PASS→LC_RIGHT→SETTLE 状态机、trigger_dist/corner gate fzone/return gap/pass clear）+ MPC（运动学自行车 L=2.86m、horizon N、权重 Q_cte/Q_psi/Q_v/R_steer/R_acc/dR_steer/dR_acc/obstacle_W、SLSQP 热启动）+ 独立 runtime safety filter（执行器/速率/横向加速度限幅，同车道 TTC<2.5s 制动）；agent 只能改 **21 个有界参数**（12 planner+9 MPC，schema 校验/不变量 trigger_dist≥1.5*acc_safe_d，不能改代码/运行代码），返回含解释/假设/新参数值的 JSON；保留规则=无碰撞/无接触并到达终点（任意 overtake 次数含 0 均可，pace/comfort/可行性不计入门控），由人看 CARLA 视频/曲线后给下一句反馈，不用标量指标选择；**fast 4 句反馈**：终止 **39.5→30.8s（−22%）**、均速 **8.88→11.41m/s（+28%）**、最高 15.7→18.8、RMS jerk **3.53→2.89（−18%）**、steer 0.185→0.181、速度误差 2.37→1.51、min TTC **2.34→3.78s**、首次 pass 22.0s[137m]→4.2s[14m]（fzone1.0→0.87→0.80、dtrig18→36、vc16→19、qv2000→2800、a_lat_max3.0→3.6）；**cautious 5 句反馈**：终止 **39.5→44.9s（+14%）**、均速 **8.88→7.84（−12%）**、最高 15.7→10.9、jerk **3.53→2.24（−37%）**、steer 0.185→0.175、速度误差 2.37→1.30、TTC **2.34→4.63s**、首次 pass 22.0s[137m]→25.8s[153m]（dsafe10→13/Lret32→24/dtrig18→19.5、fzone1.0→1.3、dpass10→14、vc16→11、rΔδ6000→12000、rΔa30→90；最后一步 jerk−11% 但 steering rate +10% 0.159→0.175，只满足一半；cautious iter4/5 有 simulator 导致 −19/−27m/s² 约0.3s 减速度归因、+约2s 终止）；**held-out Town01 路线**（无 agent 跑一次）：fast 515m/4 慢车/3-of-4 overtakes/46.0s/均速11.2/TTC3.26/无接触；cautious 836m/5 慢车/3-of-5/107.3s/均速7.8/TTC3.67/无接触；(iii) **nanodrone** 四 Crazyflie 人环安全通过 1.5%/2.3%→95.4%/95.1%、violations5.692/5.830→0.094/0.222、settling9.00→3.52s。**代码级审计**：repo 可访问，328 files/104.6MB；README 末尾声明 **MIT**，但 **无根 LICENSE 文件（GitHub API license None）**，仅 nanodrone 网格资产有单独 LICENSE；snapshot 存 32 个 CARLA 案例/代码/论文脚本文件 + repo_tree/commits/cpu_check（大资产/STL/视频/manual/uv.lock 未拷贝）；`carla_overtake/pyproject.toml` **Python≥3.10,<3.13**，deps `anthropic>=1.0`、**`carla==0.9.16`**、matplotlib≥3.7、numpy≥1.24、rich≥13.0、scipy≥1.10（可选 imageio/imageio-ffmpeg/Pillow）；`agent.py` 用 Anthropic API，默认 **`claude-opus-5`**（README 可选 `--model claude-sonnet-5`），需 **`ANTHROPIC_API_KEY`**，JSON output schema 由参数 bounds 实时生成，max_tokens16000；`prepare.py` TUNING_SCENARIO Town01 spawn20→30/2 慢车/dt0.1/seed0；`model.py` 加载/校验/保存 21 参数并在拒绝时回滚；`train.py` 一轮反馈→LLM 提案→CARLA episode→keep/revert→记录+git commit；`test.py` 最终测试；`PROGRAM.md`/`agent_prompt.md` 定义冻结/可编辑边界；`stack/` 含 path planner/MPC/CARLA interface/simulator/config/safety；`records/iter_000.json`、`records/test_01.json`、`results.tsv`、`test_results.tsv`、`retained.json`、`feedback_scripts.json`；**本地 CPU-only 检查**：21 参数（12+9）、9 个 MPC 参数全部在 `mpc_params.py` bounds 内、不变量 18≥15、baseline record Town01/2慢车/dt0.1、race_time 39.6s/overtakes2/collisions0/finish1.0、`test_results.tsv` rerun pass 39.6s/无碰撞；**发现论文/仓库小差异**：论文 Table5 baseline 写 39.5s/steering rate 0.185，master `records/iter_000.json`+`results.tsv` 是 **39.6s/0.1815**，rerun `test_results.tsv` 是 **39.6s/0.1859**；论文 fast/cautious 最终 session 记录在分支 `carla_overtake/paper/fast`、`/cautious`，不在 master snapshot。**边界/风险**：controller 调参框架非 AD 规划/6V 模型；CARLA 0.9.16 Town01 控制超车实验（几何借对向车道、无通用 lane-legality query），非 S7 fixed-rig 6V 1600×900+LiDAR/radar、非 Bench2Drive 路线、非 S5 work-zone；需 CARLA 0.9.16 服务 + Python3.10–3.12 + SciPy SLSQP + Claude API/网络；每候选单一确定性 episode、每案例单 campaign、simulation-only 无硬件；人反馈主观/LLM 预训练污染使搜索不可完全复现（所选控制器可重训/重评）；仅在 21 个有界参数内调、stack/safety filter/场景/指标冻结；README 声称 MIT 但无根 LICENSE；未跑 CARLA/LLM；**S7/S5 控制器调参/人类偏好校准/CARLA MPC+planner watchlist**（对 S7/S5 PID/MPC/轨迹控制器参数调优与人类自然语言偏好校准有参考；不改 S7 6V 顺序/SafeDriveVLA fallback）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Agentic Controller Design from Quantitative and Natural-Language Feedback** |
| arXiv/状态 | **2612.22550v1**（2026-12-14；32 页/10 图；cs.RO 主类，交叉 cs.AI/eess.SY）；paper **CC BY 4.0**；无 venue/录用声明 |
| 作者/单位 | Davide Risi*（SUPSI/IDSIA, Lugano, Switzerland）、Cristian Brugnara、Manas Mejari、Marco Forgione、Loris Roveda（SUPSI/IDSIA；Politecnico di Milano）、Dario Piga（SUPSI/IDSIA）；* 通讯 |
| 代码/数据 | GitHub **`my-rice/acta-agentic-control`** commit `7ff1281db9d8d8044e7b10451973fb125361d368`（2026-12-11T15:21:33Z，master，328 files/104,584,865 bytes）；README 末尾称 **MIT** 但 **无根 LICENSE 文件（GitHub API license None）**，bundled assets 独立；snapshot 32 文件 + tree/commits/cpu_check；大资产未拷贝 |
| 权重/依赖 | 无预训练控制器权重；使用 Anthropic API（默认 `claude-opus-5`，`ANTHROPIC_API_KEY`）+ CARLA 0.9.16 服务/资产；Python 3.10–3.12、scipy SLSQP；未下载/未运行 |

---

## 2. 方法/结果

- **ACTA 协议**：task/eval/hard constraints/held-out 冻结；agent 每轮由 incumbent+反馈+历史提出候选配置；冻结 pipeline 合成/闭环测量；定量模式标量 design cost + 考虑训练 seed 波动的接受规则；定性模式人类看同组设计实例 paired evidence 并给自由文本反馈；搜索结束运行一次 held-out；记录候选/指标/反馈/解释/假设/接受。
- **CARLA 0.9.16 案例**：Town01 spawn20→30（约352m、两90°弯），2 慢车 4–8m/s，initial 4m/s、dt0.1、seed0；固定 path planner（vc/a_lat_max/a_long_max、触发/弯道门/回车道规则）+ MPC（L=2.86m、N=7 baseline、SLSQP、权重）+ runtime safety filter（TTC<2.5s 制动）；21 有界参数（12+9），不变量 trigger_dist≥1.5*acc_safe_d；agent 只返回结构化参数 JSON，不改代码/不运行代码；keep=无接触且到终点，pace/comfort 不计门控；由人看视频给反馈，无标量选择。
- **结果（论文，未复现）**：

| Driver | 反馈句数 | 终止(s) | 均速(m/s) | 最高速度 | RMS jerk | RMS steer rate | 速度误差 | Min TTC(s) | 首次 pass |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Baseline | – | 39.5 | 8.88 | 15.7 | 3.53 | 0.185 | 2.37 | 2.34 | 22.0s[137m] |
| Fast | 4 | **30.8（−22%）** | **11.41（+28%）** | 18.8 | **2.89（−18%）** | 0.181 | 1.51 | **3.78** | **4.2s[14m]** |
| Cautious | 5 | **44.9（+14%）** | **7.84（−12%）** | 10.9 | **2.24（−37%）** | 0.175 | 1.30 | **4.63** | **25.8s[153m]** |

- Held-out（Table 6）：fast 515m/4 慢车/3-of-4/overtakes/finish46.0s/mean11.2/TTC3.26/无接触；cautious 836m/5 慢车/3-of-5/finish107.3s/mean7.8/TTC3.67/无接触。
- 其他：orca_inhand ACTA held-out design cost 0.177 自主/0.190 人环 vs random 0.271/TPE 0.305（1/3 训练 runs）；nanodrone safe success design/held-out 1.5%/2.3%→95.4%/95.1%，violations 5.692/5.830→0.094/0.222，settling9.00→3.52s。

---

## 3. 代码级审计/许可/边界

1. **repo**：`my-rice/acta-agentic-control` commit 7ff1281、328 files/104.6MB；README 声明 MIT 但无根 LICENSE 文件（API None），仅 bundled nanodrone mesh LICENSE；snapshot 32 文件（root README、carla_overtake README/PROGRAM/agent/agent_prompt/model/prepare/train/test/params/records/results/test_results/feedback_scripts/manifest/pyproject、stack files、paper scripts）；pyproject `carla==0.9.16`、`anthropic>=1.0`、scipy/numpy/matplotlib/rich、Python≥3.10,<3.13；agent.py 默认 `claude-opus-5` + `ANTHROPIC_API_KEY` + JSON schema；`train.py`/`test.py`/`model.py`/`prepare.py`/`strip` 固定边界清晰。
2. **CPU-only 检查**：21 参数、9 MPC bounds 内、invariant18≥15、planner 12 keys、baseline record Town01/2 slow/dt0.1/race39.6s/overtakes2/collisions0/finish1.0、test_results rerun pass 39.6s/无碰撞；**paper Table5 baseline 39.5s/0.185 vs master record/results 39.6s/0.1815（rerun 0.1859）**；最终 sessions 在 `carla_overtake/paper/fast`、`/cautious` 分支不在 master snapshot。
3. **边界/局限**：非 AD 端到端/6V 规划器；CARLA0.9.16 Town01 对向车道超车（无通用 legality 检查），非 S7 fixed-rig 6V+LiDAR/radar、非 B2D/S5；需 CARLA 服务+Claude API；每候选单确定性 episode/每案例单 campaign/simulation-only；人反馈主观+LLM 预训练偏差；仅 21 有界参数、stack/safety filter/场景/指标冻结；无根 LICENSE 文件；未跑 CARLA/LLM；未实测。

---

## 4. 对 S7/S5 的判断

**S7/S5：LLM/agentic 控制器调参 + CARLA 0.9.16 MPC/path-planner watchlist，不是部署候选/非 6V 规划器。**
- 可借鉴：① 自然语言驾驶偏好→有界控制器参数（21 个）的闭环 agent 调参流程，fast/cautious 两种相反风格（终止时间 −22%/+14%，min TTC 2.34→3.78/4.63s，无碰撞）并迁移到 held-out 路线；② 冻结评估/硬约束/held-out、schema 参数校验、不变量保护、keep/revert 与实验记录/分支审计，可参考用于 S7/S5 controller/PID/MPC 参数调优和人类偏好校准；③ CARLA 0.9.16 + SciPy MPC/path planner 代码结构参考。
- 不可直接用于 S7：不是端到端 AD 模型/6V planner；CARLA 0.9.16 Town01 特定超车实验（借对向车道、无通用车道合法性），非 S7 fixed-rig 6V 1600×900+LiDAR/radar、非 Bench2Drive/S5；需 CARLA+Claude API；单确定性 episode/单 campaign，人类反馈主观，LLM 预训练污染；无根 LICENSE（README 仅声明 MIT）；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD 场景语义/教师证据；仅 Town01 通用两慢车超车。

---

## 5. CPU-only 校验

`experiments/ad_models/test_acta_contract.py` 已运行通过（读 snapshot/论文/代码/params/records 事实，CPU only，无 GPU/CARLA/LLM）：

```text
OK: ACTA paper/repo/CARLA-controller snapshot check (CPU only).
  arXiv 2612.22550v1 (2026-12-14, 32 pages/10 figures, cs.RO/cs.AI/eess.SY; CC BY 4.0; no venue; SUPSI/IDSIA/Politecnico di Milano)
  code: my-rice/acta-agentic-control commit 7ff1281... (328 files/104,584,865 bytes); README declares MIT, NO root LICENSE file
  32-file snapshot; carla_overtake Python>=3.10,<3.13 carla==0.9.16 anthropic>=1.0 scipy; default claude-opus-5 + ANTHROPIC_API_KEY
  CARLA Town01 spawn20->30, 2 slow cars, dt0.1, seed0; 21 bounded params (12 planner + 9 MPC), invariant trigger_dist18>=1.5*acc_safe15
  paper fast finish 39.5->30.8s(-22%)/mean11.41/TTC3.78/first pass4.2s; cautious 39.5->44.9s(+14%)/mean7.84/TTC4.63/first pass25.8s
  held-out fast 515m/4veh/3-of-4/finish46.0s/TTC3.26; cautious 836m/5veh/3-of-5/finish107.3s/TTC3.67; no contact
  CPU check: baseline record/results 39.6s/0.1815 vs paper 39.5s/0.185 (rerun 0.1859); final sessions on branches paper/fast, paper/cautious
  controller tuning not 6V planner; CARLA0.9.16 + Claude API needed; single campaigns; no S7 fixed-rig/S5; watchlist; 未实测
```

事实/代码文件：`repos/ad_models/acta/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,repo_tree.txt,cpu_check_output.txt,code/...}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.22550v1、32页/10图、cs.RO/cs.AI/eess.SY、CC BY 4.0、无 venue、SUPSI/IDSIA/Politecnico di Milano；
- repo commit 7ff1281、328 files/104.6MB、README-MIT 无根 LICENSE、carla_overtake CARLA 0.9.16/21 参数/冻结栈/agent Claude API/records；
- fast/cautious 调参结果、held-out Town01 迁移、orca_inhand/nanodrone结果、paper vs 仓库 baseline 小差异、局限；
- 无 S7 fixed-rig 6V+radar/LiDAR/S5、无代码级 CARLA/LLM 运行、未实测边界。

### 没证明

- CARLA/Claude API 调参复现；fast/cautious 分支完整记录；S7/S5 控制器/6V 迁移；无根 LICENSE 下的复用许可；未实测（除 CPU 参数/记录一致性检查）。

---

## 7. 参考

- <https://arxiv.org/abs/2612.22550>
- <https://github.com/my-rice/acta-agentic-control>
- `repos/ad_models/acta/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/...}`
- `experiments/ad_models/test_acta_contract.py`
