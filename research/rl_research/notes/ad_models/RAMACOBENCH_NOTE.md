# RAMACoBench：CARLA 实时异步闭环基准（世界持续推进 + 在线时间分辨分层指标；async 35.8–36.2 FPS/RTF0.572–0.579/CR0.571–0.579 vs 同步 CR0；TF++ 60.96 / SimLingo 52.95 / SparseDrive-V2 51.84；paper-only 无代码，CARLA 版本未写，async benchmark/指标 watchlist）

更新：2026-12-16  
来源：arXiv **2612.10347v1**（2026-12-07，16 页/6 图/4 表；cs.RO 主类，交叉 cs.CV；paper **arXiv nonexclusive-distrib 1.0**；comments: **Submitted to IEEE Transactions on Intelligent Transportation Systems**，无录用/venue 声明）、论文 PDF/abs 审计；**paper-only：未发现 repo/代码/benchmark/权重链接；GitHub RAMACoBench 检索 0 匹配（2026-12-16）**；`UJS-IDT/RAMACoDrive`（MIT）是不同协作感知框架，不是本基准；未下载权重/数据，无本地 CARLA/异步基准/GPU 运行；结果均论文报告（**未实测**）。  
结论先行：现有 CARLA 闭环基准（Leaderboard/Longest6/Bench2Drive/ Bench2Drive-Robust）多为同步 lockstep 或固定延迟注入，评估时世界冻结把端到端时延/信息过期掩盖掉；RAMACoBench 用**进程分离 + 异步执行**让 CARLA 世界持续推进、传感器采样/数据到达/推理/控制异步，真实 wall-clock 延迟自然影响执行时刻；同时提供 300s 固定 wall-clock 系统级评估（FPS、RTF、p50/p90/p99 wall/sim latency、一致性比 CR=sum Δt_sim/sum Δt_wall）和**长时在线时间分辨**（累积 + 60s 滑动窗）与**分层多维指标**（Efficiency、Safety、Comfort、Traffic Harmony；Quality Q=0.70S+0.15C+0.15H；Composite P=(E/100)·Q）。系统层：数据采集/模型流用共享内存、导航/状态用 ZeroMQ；仿真器独立主机经以太网解耦；保留各基线原生传感器/控制器，只做最小数据/推理/控制适配；另加 dummy simulator-only 传感器平衡渲染负载。评测：中程 6 城镇（Town01/02/03/04/05/10HD）×10 连续路线=60 条固定天气；长时 3 条 Town05 连续路线（密集城市路口/城市-高速混合/更多无信号路口）+ 动态天气调度；60s 无有效进展触发 reset+短暂专家接管（长时用于刻画演化而非重排）；**CARLA 版本论文未写明**。六个基线（UniAD、VAD、TCP-traj、TF++、SimLingo、SparseDrive-V2）结果（论文，未复现）：**系统 Table III（300s）** Async-World/Async-Runtime 世界推进 171.73–173.66s、**FPS 35.78–36.18**、**RTF 0.5724–0.5789**、**CR 0.5714–0.5786**；逐方法 p50/p90/p99 sim-time/wall-clock（ms）：UniAD 384/480/528 vs 679/806/870、VAD 288/320/352 vs 487/533/570、TCP-traj 32/48/48 vs 62/67/77、TF++ 32/32/32 vs 51/55/63、SimLingo 224/304/368 vs 398/523/641、SparseDrive-V2 64/64/80 vs 99/104/114；Sync-World/Async-Runtime ~24.14–24.24s/5.03–5.04 FPS/RTF0.0805–0.0807/CR0–0.0722（延迟被屏蔽）；Sync-World/Gated-Runtime 16.61–24.21s/3.46–5.04 FPS/RTF0.0553–0.0806/CR0。**闭环 Table IV（实时异步，mean）Composite/Efficiency/Quality/Safety/Comfort/Harmony**：**TF++ 60.96**/89.77/67.35/67.50/75.52/58.47；SimLingo 52.95/75.51/68.78/72.90/64.12/54.19；SparseDrive-V2 51.84/80.46/60.34/59.24/68.92/56.85；TCP-traj 44.22/63.73/69.62/68.19/93.63/52.31；UniAD 38.42/58.66/67.36/66.50/85.22/53.54；VAD 35.61/55.20/62.35/60.58/77.21/55.74（std 见论文，如 TF++±20.80、SparseDrive-V2±26.37）；异步下排序与同步基准不同，长时曲线显示碰撞/违规/停滞与多次专家恢复。**边界**：无代码/基准发布链接；CARLA 版本未写；async RTF≈0.57<1:1 实时（渲染/硬件限制，时间压力弱于真实部署；论文目标是不再 lockstep 而非必须 1:1）；六基线最小适配；长时有专家接管；无 S7 fixed-rig 6V 1600×900+LiDAR/radar、无 S7/B2D 0.0.4 传感器契约、无 S5 work-zone；未实测；**S7/S5 实时异步闭环基准/时间分辨指标/远程服务延迟评估 watchlist**（对 S7 20Hz remote backend stale-action 评估与 TF++/SimLingo/SparseDrive-V2 异步排名有直接参考；不改 S7 顺序/SafeDriveVLA fallback）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **RAMACoBench: A Real-Time Asynchronous Closed-Loop Benchmark for Autonomous Driving under Realistic Temporal Constraints** |
| arXiv/状态 | **2612.10347v1**（2026-12-07；16 页/6 图/4 表；cs.RO 主类/cs.CV）；paper **arXiv nonexclusive-distrib 1.0**；comments: Submitted to IEEE T-ITS；无录用/venue 声明 |
| 作者/单位 | Shunyao Zhang、Yingfeng Cai*、Ziheng Lu、Zhuoyi Jiang、Caizhen He、Qilong Wang、Long Chen、Hai Wang*（江苏大学汽车工程研究院/汽车与交通工程学院，镇江） |
| 代码/权重 | **paper-only，无公开 repo/代码/benchmark/权重链接**（arXiv abs/PDF 未发现；GitHub 检索 0 匹配，2026-12-16）；相关 `UJS-IDT/RAMACoDrive`（MIT）是不同协作感知框架；无 commit/LICENSE/权重；未下载/未运行 |
| 许可/依赖 | 论文 arXiv nonexclusive-distrib 1.0；CARLA（版本未写）、UniAD/VAD/TCP-traj/TF++/SimLingo/SparseDrive-V2 上游条款独立 |

---

## 2. 方法/评测/结果

- **三层架构**：System Layer（Main Process+统一信号+异步 CARLA 引擎；仿真器独立主机经以太网分离）；Agent Layer（共享内存传传感器/模型流、ZeroMQ 传导航/状态；统一适配接口保留各方法原生 controller/sensors）；Training Layer（在线闭环样本+特权监督，论文未做训练实验）。
- **异步时序**：决策 n 满足 t_obs,n < t_ready,n ≤ t_act,n；观测到执行之间 ego/交通继续演化；无人工固定延迟注入。三种模式：Async-World/Async-Runtime（原生）、Sync-World/Async-Runtime、Sync-World/Gated-Runtime（传统 lockstep）。
- **协议**：300s 固定 wall-clock 系统级评测；中程 6 城镇×10 路线=60 条固定天气；长时 3 条 Town05 路线+动态天气；60s 无进展 reset+专家接管；60s 滑动窗在线评估。
- **指标**：Efficiency E=(RC/100)·SC；Safety S=0.5Sbase+0.5Srule（有规则机会时）；Comfort C=0.35Cjerk+0.30Clat+0.20Csteer+0.15Ches；Traffic Harmony H=100·clip(Aactual/Aref,0,1)（γ=0.999）；Q=0.70S+0.15C+0.15H；P=(E/100)·Q。
- **结果（论文，未复现）**：

| 方法 | Composite | Efficiency | Quality | Safety | Comfort | Harmony |
|---|---:|---:|---:|---:|---:|---:|
| TF++ | **60.96** | 89.77 | 67.35 | 67.50 | 75.52 | 58.47 |
| SimLingo | 52.95 | 75.51 | 68.78 | 72.90 | 64.12 | 54.19 |
| SparseDrive-V2 | 51.84 | 80.46 | 60.34 | 59.24 | 68.92 | 56.85 |
| TCP-traj | 44.22 | 63.73 | 69.62 | 68.19 | 93.63 | 52.31 |
| UniAD | 38.42 | 58.66 | 67.36 | 66.50 | 85.22 | 53.54 |
| VAD | 35.61 | 55.20 | 62.35 | 60.58 | 77.21 | 55.74 |

- 系统层：async 35.78–36.18 FPS/RTF0.5724–0.5789/CR0.5714–0.5786；Sync-World+Async-Runtime ~5.03 FPS/RTF0.0806/CR0–0.0722；Sync-World+Gated 3.46–5.04 FPS/RTF0.0553–0.0806/CR0。

---

## 3. 审计/许可/边界

1. **paper-only**：无代码/benchmark 链接；GitHub 检索 0；无本地 CARLA/异步/基线运行；CARLA 版本未写。
2. **许可/依赖**：论文 arXiv nonexclusive-distrib 1.0；CARLA 与六基线上游条款独立；无权重下载。
3. **局限**：async RTF~0.57<1:1；渲染/硬件导致时间压力弱于部署；六基线最小适配；长时专家接管；未来工作渲染/物理/调度、更多方法与场景、hardware-in-the-loop；无 S7 fixed-rig 6V+LiDAR/radar/CARLA0.9.16、无 S5 work-zone；未实测。

---

## 4. 对 S7/S5 的判断

**S7/S5：实时异步闭环评测基准 + 时间分辨/远程服务延迟指标 watchlist，不是部署模型。**
- 可借鉴：① 世界持续推进+真实端到端延迟进入闭环（同步 CR=0 对比 async CR≈0.57），直接对应 S7 remote backend 20Hz/延迟/信息过期评估；② 多维分层（Efficiency/Safety/Comfort/Traffic Harmony）和 60s 滑动窗，可补足 S7/B2D 仅 route 聚合分的盲区；③ 对 TF++/SimLingo/SparseDrive-V2 在异步下重排的警示：同步刷分不等于异步部署表现。
- 不可直接用于 S7：无代码/权重；CARLA 版本未写、无 fixed-rig 6V 1600×900+LiDAR/radar 契约；RTF0.57 非真实 1:1；基线需各自环境；无 S5；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD 场景语义/教师证据；仅通用 CARLA 城镇路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_ramacobench_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/权重）：

```text
OK: RAMACoBench paper/license/contract check (CPU only).
  arXiv 2612.10347v1 (2026-12-07, 16 pages/6 figures/4 tables, cs.RO/cs.CV; arXiv nonexclusive-distrib 1.0; Submitted IEEE T-ITS; Jiangsu University)
  paper-only: no repo/code/benchmark/weights link (GitHub search 0); CARLA version unstated; CARLA/baselines not downloaded/run
  async world+runtime vs sync-world async-runtime vs sync-world gated-runtime;
  system 300s async 35.78-36.18 FPS/RTF0.5724-0.5789/CR0.5714-0.5786 vs sync 5.03FPS/RTF0.0806/CR0-0.0722/gated CR0
  60 medium routes (6 towns x10) + 3 long-horizon Town05 routes + 60s sliding window;
  closed-loop Composite TF++60.96, SimLingo52.95, SparseDrive-V2 51.84, TCP-traj44.22, UniAD38.42, VAD35.61
  CARLA version unstated/RTF~0.57/6 baselines/expert takeover; no S7 fixed-rig 6V+LiDAR/radar/S5; async benchmark watchlist; 未实测
```

事实文件：`repos/ad_models/ramacobench/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.10347v1、16 页/6 图/4 表、cs.RO/cs.CV、arXiv nonexclusive-distrib 1.0、Submitted IEEE T-ITS、江苏大学；paper-only 无代码（GitHub 检索 0）；
- 三层异步架构、三种执行模式、300s 系统层数字、60 中程+3 长时 Town05 路线、多维指标、六基线 Table IV 结果；
- 无 S7 fixed-rig 6V+radar/LiDAR、无 CARLA0.9.16/S5、未实测边界。

### 没证明

- 代码/基准复现；S7 固定 rig/6V 迁移或 CARLA0.9.16 集成；S5 work-zone；AR 实时 1:1 时序；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.10347>
- <https://arxiv.org/pdf/2612.10347>
- `repos/ad_models/ramacobench/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_ramacobench_contract.py`
