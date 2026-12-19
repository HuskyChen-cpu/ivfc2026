# RAC-Nav / Benchmarking and Improving Social Robot Navigation in Dynamic Human Environments（arXiv 2612.28726v1；ShanghaiTech/Shanghai Innovation Institute (ESI Lab)/Southeast University/Fudan/USTC/Zhejiang University；RAC-NavBench 32 scenes/1,701,012 m²/269 routes/15.8 km/1,614 PointGoal+VLN episodes + 3 crowd loads；RAC-Harness 10 Hz guard + async waypoint buffer；moderate frontier LLM 78.1% PointGoal/61.7% VLN arrival 但 SafeSR 仅 21.1%/12.5% vs human VLN 28.1%；RAC-Harness pooled SafeSR 5.2×→32.8% real time、RAC-SR@80 4.7→25.0%；40 页，paper arXiv nonexclusive-distrib 1.0；官方 repo SII-ESILab/RAC-Nav MIT LICENSE 1,067B commit 2b117b47c5454ad0c2282ef6f7ce206cbcb762cb；snapshot root 6 + code/ 254 files/3,660,717B（200 Python/43,346 lines；excl 3 webp 8,147,414B）；S7/S5 social-navigation/safety-guard/benchmark watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.28726v1**（提交 2026-12-17T14:05:36Z；cs.RO 主类+cs.AI+cs.CV；comments **40 pages. Project page: this https URL**；无 journal ref；**无 arXiv HTML（HTTP 404）**；PDF 未下载，表格/图未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；8 作者 Mengyang Li*、Shengmin Song*、Youquan Liu、Wenhui Wei、Alan Liang、Yu Yang、Runnan Chen†、Yuexin Ma†（ShanghaiTech University；Shanghai Innovation Institute (ESI Lab)；Southeast University；Fudan University；University of Science and Technology of China；Zhejiang University；* 共同一作，† 通讯；abs 邮箱遮蔽，README 打印单位）；项目页 **`https://rac-nav.github.io/`**（HTTP 200；链接 code/dataset/arXiv）；官方 repo **`https://github.com/SII-ESILab/RAC-Nav`**（**MIT License** LICENSE 1,067B，Copyright (c) 2026 SII-ESILab；main commit **`2b117b47c5454ad0c2282ef6f7ce206cbcb762cb`**，2026-12-18T05:53:14Z "Link to the published RAC-Nav arXiv preprint"；created 2026-12-15T14:57:28Z；pushed 2026-12-18T05:53:32Z；API 8684KB；5 commits/5 stars/0 forks/0 open issues）；tree **257 blobs/11,808,131B**（284 entries；200 Python/43,346 lines、35 JSON、7 MD、3 HTML、2 SVG、2 patch、1 C、1 TOML、1 BIB、1 LICENSE、1 .gitignore、3 webp）；**curated snapshot root 6 + `code/` 254 files/3,660,717B**（排除 3 个 docs webp **8,147,414B**：overview.webp 1,127,356B、scenes.webp 5,869,628B、teaser.webp 1,150,430B；无权重/checkpoint/dataset；HF dataset `SII-ESILab/RAC-NavBench` 仅链接未下载/API 不可达未核验）；**未实测**。

结论先行：RAC-Nav 面向**动态人群中的社交机器人导航**，同时衡量 **Reach（到达）、Avoid（避人）、Comply（守规）**：**RAC-NavBench** 闭环基准 + **RAC-Harness** 实时安全执行框架。Benchmark：**32** 个 indoor/outdoor/transitional 场景（**1,701,012 m²**）、**269** 条路线（**15.8 km**）、三种嵌套人群负载 **Static/Moderate/High**、**1,614** 个配对 **PointGoal + VLN** episodes（README：807 environments/1,614 tasks；validator 期望 269 routes×3 levels×2 tasks=1,614、32 maps、dev_city 6 static routes/1 map；高密度 **7,800 pedestrians**）；PointGoal 给起始机器人系目标向量，VLN 给指令且需在任务半径内显式 **STOP**；UnrealZoo/UE 仿真。**RAC-Harness**：异步 waypoint buffer 让机器人在模型/API 调用期间继续按授权 waypoint 移动；**0.1 s（10 Hz）** 控制周期与前向 RGB-D 预测性 guard 检查候选/计划路径、人体检测/跟踪、不确定性包络与制动尾；支持 **paused / paused_async_guard / realtime_sync / realtime_async / realtime_async_guard**；guard 可在无 LLM 调用下重选/替代/刹停，时间核算把模型延迟计入仿真时钟。指标：**SR / SafeSR（无主动接触）/ Strict-SafeSR（无任何接触）/ RAC-SR@80（SafeSR 且 DCR≥0.80）/ Ped. / RC / SPL / DCR / Latency**；冻结 v1.0 顶层 **SR = Strict-SafeSR**，程序化 `publication_metrics.SR` 为纯到达；PointGoal 0.5 m 水平/1 m 高度阈值，VLN 需显式 STOP；dev/step-limited 不计正式比较；接触起点规则 0.75 m XY/120 cm Z/释放 10 cm×3 步。结果（arXiv abstract + 项目页；**未实测**）：评测 **25 specialized policies、2 open-source VLMs、4 frontier LLMs、human teleoperation**（Paired-32 子集）。中等人群 + local planner：frontier LLMs 平均 **78.1% PointGoal / 61.7% VLN arrival**，但无机器人主动接触的 **SafeSR 仅 21.1% / 12.5%**，低于人类 VLN **28.1%**；delegation 相对 discrete control 降 API 成本至多 **62%**，却在全部 4 个模型上降低 PointGoal SafeSR，而 **10 Hz predictive guard 无 LLM 调用提升 SafeSR**；blocking execution 下 pooled GPT-6.2 Astra SafeSR **17.2% paused→6.3% real time**；**RAC-Harness** async buffering+guard 将 pooled SafeSR **5.2×→32.8% real time**（VLN 28.1% 达人类 SafeSR）、**2.7×→46.9% paused**，real-time **RAC-SR@80 4.7%→25.0%**；项目页称可直接部署 quadruped/humanoid 并避免行人，云调用期间保持移动；项目页示例行 FLUX 102.4 s/4 active contacts/57.0% permitted/Fail，GPT-6.2 Astra+FLUX 105.5 s/2/86.1%/Fail。代码级（CPU-only 2026-12-19）：200/200 Python AST、35/35 JSON、pyproject TOML、CLI --help、`examples/pointgoal.py` + `standard_eval check-policy` **status=passed**（synthetic RGB 360×640×3、depth 360×640、dt 0.1 s、HFOV 90°、action ±1.0 m/s/1.0 rad/s、reset seeds [19,20,19] reproducible）；pytest **334 passed / 1 failed**（确定性失败 `test_agent_realtime.py::test_control_cycles_exclude_waiting_for_the_agent`，`control_cycle.jsonl` 空）；本地缺 shapely/osqp/gym/unrealcv；未跑 UnrealZoo/UE/上游 baselines/Go2/G1/ROS2/GPU/CARLA；无 HF/权重/数据下载。局限：社交机器人导航非 AD/CARLA；40 页论文无 HTML/PDF 未本地核验；HF 数据集未下载/许可未核验；25 baselines 权重未下载；guard 依赖前视 RGB-D+外部人体检测器（默认无后视倒车）；repo 1 个 pytest 失败；**未实测**。**S7/S5 social-navigation benchmark/实时安全 guard/execution-clock watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **RAC-Nav: Benchmarking and Improving Social Robot Navigation in Dynamic Human Environments** |
| arXiv/状态 | **2612.28726v1**（2026-12-17T14:05:36Z；cs.RO 主类+cs.AI+cs.CV；comments 40 页；无 journal ref；**无 HTML**；PDF 未下载；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Mengyang Li*、Shengmin Song*、Youquan Liu、Wenhui Wei、Alan Liang、Yu Yang、Runnan Chen†、Yuexin Ma†；ShanghaiTech/Shanghai Innovation Institute (ESI Lab)/Southeast University/Fudan/USTC/Zhejiang University |
| 项目/代码/许可 | 项目页 `https://rac-nav.github.io/`；官方 repo **SII-ESILab/RAC-Nav** **MIT** LICENSE 1,067B commit `2b117b47c5454ad0c2282ef6f7ce206cbcb762cb`（5 commits/5 stars/0 forks）；snapshot root 6 + code/ 254 files/3,660,717B；HF dataset 链接未下载；无自有策略权重 |
| 方法/评测 | RAC-NavBench（32 scenes/269 routes/1,614 PointGoal+VLN/3 crowd loads）+ RAC-Harness（10 Hz guard+async buffer）；25 baselines/2 VLMs/4 LLMs/human；SafeSR 21.1%/12.5% vs human VLN 28.1%；RAC-Harness pooled SafeSR 5.2×→32.8% realtime；**未实测** |

---

## 2. 方法/结果（arXiv abstract/项目页/README，**未实测**）

- **Benchmark**：32 场景 1,701,012 m²、269 路线 15.8 km、1,614 配对 PointGoal+VLN、Static/Moderate/High、7,800 行人（高密度）、Paired-32；UnrealZoo/UE。
- **Harness**：0.1 s 控制周期；async waypoint buffer；paused vs realtime 执行时钟；10 Hz 预测性 guard（前向 RGB-D、行人跟踪、轨迹重选/刹停）；guard 无 LLM 调用提升 SafeSR；delegation 降 API 成本 62% 但降 PointGoal SafeSR。
- **Results**：moderate frontier LLM 78.1%/61.7% arrival、SafeSR 21.1%/12.5%、human VLN 28.1%；blocking pooled GPT-6.2 Astra 17.2%→6.3%；RAC-Harness pooled SafeSR 5.2×→32.8%（realtime）/2.7×→46.9%（paused），RAC-SR@80 4.7%→25.0%；项目页示例表；完整见 `FACTS.json`/`SOURCE.md`。
- **局限性**：社交机器人导航非 AD/CARLA；无 HTML/PDF 本地核验；HF dataset/25 baselines 权重未下载/未核验；官方 pytest 1 失败；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo **SII-ESILab/RAC-Nav** verified（MIT LICENSE 1,067B；main commit 2b117b47c5454ad0c2282ef6f7ce206cbcb762cb；5 commits；tree 257 blobs/11,808,131B；curated snapshot root 6 + code/ **254 files/3,660,717B** = 200 Python/43,346 lines、35 JSON、7 MD、3 HTML、2 SVG、2 patch、1 C、TOML/BIB/LICENSE；排除 3 个 docs webp 8,147,414B；无权重/数据集；HF `SII-ESILab/RAC-NavBench` 仅链接未下载/API 不可达）。
2. **CPU-only 审计（2026-12-19）**：200/200 Python AST OK；35/35 JSON parsed；pyproject TOML parsed；CLI help 通过；`examples/pointgoal.py` + `standard_eval check-policy` **status=passed**（sample_count=1、reset reproducible、issues=[]、无 UE/几何验证）；pytest **334 passed/1 failed**（`test_control_cycles_exclude_waiting_for_the_agent`，`control_cycle.jsonl` 空；单测复现）；本地 numpy/PIL/yaml/cv2/matplotlib/pytest/scipy/requests/psutil 有，缺 shapely/osqp/gym/unrealcv；未跑 UnrealZoo/UE/上游 baselines/Go2/G1/ROS2/GPU/CARLA；无 HF/权重/数据下载；无 caches；`test_rac_nav_contract.py` 通过。
3. **许可**：paper **arXiv nonexclusive-distrib 1.0**；repo **MIT**；HF data license/gated 未核验；外部 UnrealZoo/UE 与 25 baselines 各自条款未下载。
4. **边界**：仅社交机器人导航（32 场景/UE 人群）；非 AD/CARLA；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：社交机器人导航 benchmark/实时安全 guard/execution-clock/指标设计 watchlist；不是策略/教师。**
- 可借鉴：arrival 与 SafeSR/RAC-SR@80 分离（到达≠无主动接触≠守规≥80%）；paired PointGoal/VLN 同路径比较；paused vs real-time 执行时钟把模型延迟计入仿真；async waypoint buffer + 10 Hz guard 实现“慢模型+快安全层”；delegation 成本收益与安全代价；contact onset 归因、map-cluster bootstrap；publication_metrics.SR vs top-level SR 的冻结契约警示。
- 不可直接用于 S7/S5：仅社交机器人（UnrealZoo/UE 人群、前向 RGB-D 2D 导航/离散 waypoint 或速度控制）；无道路/车辆/6V/LiDAR/radar/CARLA；无自有策略权重；HF 数据集未下载；本地缺 sim 依赖；官方 repo 1 个测试失败；40 页论文无 HTML/PDF 本地核验；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_rac_nav_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6 + `code/` 254 files/3,660,717B**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`；排除 3 docs webp 8,147,414B；无权重/数据集/缓存）。
- 关键事实、repo MIT/commit/文件数、200 AST/35 JSON、quickstart passed、pytest 334/1、HF 未核验、未实测、路线断言通过。
