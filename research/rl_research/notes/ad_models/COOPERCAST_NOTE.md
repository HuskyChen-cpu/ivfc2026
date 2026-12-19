# CooperCast：C-V2X Direct 协同感知的数据-网络联合调度（arXiv 2612.20277v1；UC Riverside；商用 C-V2X PC5 上现有系统仅保留 0.34–9.08% 感知增益/PLR>90%；CooperCast 轻量 visibility metadata + 分布式 data-network joint scheduler + metadata loss compensation + spatial padding → 0.16 Mbps（115–462× 降低）、44.29% AP gain（~5× 最优基线）、PLR −94.28%、端到端 58.4 ms；2 表/19 图，paper arXiv nonexclusive-distrib 1.0；无代码/权重/数据 URL，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 C-V2X 协同感知网络/调度 watchlist）

更新：2026-12-19  
来源：arXiv **2612.20277v1**（提交 2026-12-12；cs.NI；无 comments；无 journal ref；HTML **2 表/19 图**（Tables 1–2；Figures 1–19）；HTML byline 显示 “2027 Abstract.”；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；4 作者 Yubin Choi、Ruoshen Mo、Zhaowei Tan、Hang Qiu（University of California, Riverside；HTML emails ychoi149@ucr.edu、rmo008@ucr.edu、ztan@ucr.edu、hangq@ucr.edu）；无自有项目页/代码/权重/数据 URL；2026-12-19 GitHub 精确标题/相关短语搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：协同感知通过 V2X 共享传感器数据扩展视距，但在商用 **C-V2X direct (PC5)** 上现有系统仅保留 **0.34–9.08%** 感知增益、丢包 >90%（冗余数据、传输碰撞、SPS silence period）。**CooperCast** 提出 **network-application co-design**：每车广播轻量 **visibility metadata**（稀疏 visibility map + 每 grid 置信度 + pose，数百字节）；分布式 **visibility-aware data-network joint scheduler** 决定 **what to share / who shares / when**：data scheduler 选互补的 object-relevant feature grids 与发送方，network scheduler 协调 packet handoff 时机避开碰撞与空闲/silence。感知栈：LiDAR→BEV grid（0.8m×0.8m cell）→feature map（PointPillars-style backbone + 2D autoencoder 64× 通道压缩）→visibility map（object-class confidence > threshold）→SSD 3D 检测头；接收端 GNSS/IMU 变换后在范围内 element-wise max 融合；**metadata loss compensation** 用上一窗口外推；**spatial padding r** 扩张 r-hop 邻域补偿调度到传输间的运动；**collaborative region 150m**。商用 Cohda MK6 固件不暴露 RB 选择，故固定 payload **2,100 bytes**（占满一个 subframe）做 temporal scheduling，frequency-domain 留待未来。实现 16.6K 行 Python + Qualcomm acme UDP 广播；现场 outdoor intersection **4 节点**（3 vehicle OBU + 1 RSU），Cohda MK6、20MHz@5.9GHz、GNSS 同步 + PTP、USRP B210 sniffer；OPV2V 数据 traces + trace-driven emulation；baselines NoFusion/Naive/EMP/AutoCast/UniSense。结果（论文 HTML v1，**未实测**）：**Table 1** Unlimited vs C-V2X：Naive 248Mbps/100% vs 1.04Mbps/no gain；EMP 28.59/36.39% vs 1.07/0.34%；AutoCast 18.41/50.92% vs 1.10/5.71%；UniSense 73.9/76.47% vs 1.02/9.08%。CooperCast：带宽 **0.16 Mbps**（115–462× 降低）、C-V2X 下 **44.29% AP gain**（~5× 最优基线，unlimited 最大 **77.14%**）、**PLR −94.28%**、metadata 仅 **1.6%** driving frames 缺失；调度 **1.3ms** avg（1.7ms p90）@4 车、**12.4ms**（13.8ms）@25 车；端到端 **58.4ms** avg（**77.2ms** p95；<100ms 要求）；分项 preproc 10.0/13.3、infer 5.6/9.0、post 21.2/36.8、C-V2X 传输 21.6/34.0（air 1.4）、metadata 23.7/42.0、scheduling 1.3/2.1ms。**Table 2** scheduler 消融（4 nodes/r=1；data vol MB/PLR/交付率/AP gain）：CooperCast 1.59/5.6/95.5/41.8；−Net sched 1.13/8.2/93.9/35.8；−Data sched 3.75/15.5/85.2/34.2；w/o sched 5.72/45.6/58.5/31.8。局限：商用 radio 固件不暴露 RB 控制（仅 temporal handoff、固定 payload）；只支持单一 collaborative region（跨区干扰/共享未解）；非对称 metadata loss 仍可能造成调度不一致；无代码/数据发布；无 C-V2X/USRP/OPV2V/GPU/CARLA 运行；**未实测**。**S7/S5 C-V2X 协同感知网络/调度/延迟评测 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **CooperCast: Coordinating C-V2X Direct Communication for Cooperative Perception** |
| arXiv/状态 | **2612.20277v1**（2026-12-12；cs.NI；无 comments；无 journal ref；HTML **2 表/19 图**；HTML byline “2027 Abstract.”；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Yubin Choi、Ruoshen Mo、Zhaowei Tan、Hang Qiu — University of California, Riverside；emails ychoi149/rmo008/ztan/hangq@ucr.edu |
| 项目/代码/许可 | 无自有项目页/代码/权重/数据 URL；GitHub 搜索 0；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0；外部 OPV2V/PointPillars/EMP/AutoCast/UniSense/Cohda MK6/USRP B210/Qualcomm acme/3GPP-5GAA 各自条款未下载 |
| 方法/评测 | C-V2X PC5 协同感知 network-application co-design：visibility metadata + data-network joint scheduler + loss compensation + spatial padding；4 节点 outdoor intersection testbed（Cohda MK6）+ OPV2V traces；2 表/19 图；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **背景问题**：C-V2X PC5 容量/调度不适配大感知 payload；现有协同感知在 PC5 上仅留 0.34–9.08% 增益、PLR>90%（冗余+碰撞+SPS silence）。
- **CooperCast**：visibility metadata（visibility map+grid confidence+pose，数百字节）；data scheduler 选互补 object-relevant grids + 发送方；network scheduler 协调 packet handoff 时间；metadata loss compensation 外推上帧；spatial padding r（热点运动 10m/s 在 100ms 移 1m > 1 cell）；collaborative region 150m；商用固件无 RB 控制→固定 payload 2,100B 单 subframe、temporal scheduling。
- **感知栈**：LiDAR→0.8m×0.8m BEV grid→PointPillars-style feature map + 2D autoencoder 64× 压缩→visibility map（confidence>τ）→SSD 3D boxes；接收端 GNSS/IMU 变换 + element-wise max；OPV2V dataset traces。
- **Testbed**：16.6K 行 Python + custom UDP over Qualcomm acme；4 C-V2X 节点（3 vehicle OBU+1 RSU）outdoor intersection；Cohda MK6 20MHz@5.9GHz、GNSS 同步、PTP、USRP B210 sniffer；mobility/NLoS/padding/scale（up to 25 vehicles）评估；trace-driven emulation。
- **Table 1**（Unlimited vs C-V2X，吞吐/AP gain）：Naive 248Mbps/100% vs 1.04Mbps/–；EMP 28.59/36.39% vs 1.07/0.34%；AutoCast 18.41/50.92% vs 1.10/5.71%；UniSense 73.9/76.47% vs 1.02/9.08%。
- **主要结果**：0.16 Mbps（115–462× 降低）、44.29% AP gain（~5× 最优基线）、unlimited 最大 77.14%、PLR −94.28%、metadata 缺失 1.6%；调度 1.3/1.7ms（4 车）、12.4/13.8ms（25 车）；端到端 58.4/77.2ms（preproc 10.0/13.3、infer 5.6/9.0、post 21.2/36.8、transmit 21.6/34.0 air1.4、metadata 23.7/42.0、sched 1.3/2.1ms）。
- **Table 2**（4 nodes/r=1）：CooperCast 1.59/5.6/95.5/41.8；−Net 1.13/8.2/93.9/35.8；−Data 3.75/15.5/85.2/34.2；w/o sched 5.72/45.6/58.5/31.8。
- **局限**：固件无 RB 控制/固定 2100B；单 collaborative region；非对称 metadata loss 仍可能不一致；无代码/数据/权重发布；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无自有项目页/代码/权重/数据 URL；GitHub 精确标题/相关短语搜索 total_count 0；snapshot 4 metadata files only。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无代码/数据 LICENSE；外部 OPV2V/PointPillars/EMP/AutoCast/UniSense/Cohda MK6/USRP B210/Qualcomm acme/3GPP-5GAA 各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：arXiv v1 abs/HTML（2 表/19 图；无 comments；HTML “2027 Abstract.”）+ GitHub 搜索 0；snapshot 4 metadata files only；无代码可执行；无 C-V2X radios/USRP/OPV2V/GPU/CUDA/CARLA 运行；无 caches；`test_coopercast_contract.py` 通过。
4. **边界**：V2X 协同感知网络/调度研究；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：C-V2X PC5 协同感知 networking、轻量 visibility metadata、data-network joint scheduling、metadata loss compensation、spatial padding、硬件在环延迟/PLR 评测 watchlist；不是部署策略/教师。**
- 可借鉴：将 visibility map/置信度/pose 作为轻量 metadata；data scheduler 选互补 feature grid/发送方 + network scheduler 调 packet handoff；固定 2100B payload 适配商用 radio subframe；loss compensation 与 spatial padding r；150m collaborative region；OPV2V + 4 节点 outdoor intersection 实测；与 EMP/AutoCast/UniSense 的 throughput/AP gain/PLR/交付率/调度/端到端延迟对比。
- 不可直接用于 S7/S5：仅 V2X 网络/协同感知层，非 CARLA 闭环驾驶/规划/策略/教师；无固定 rig 6V+5 radar/S5 施工区/LEAD；需 Cohda MK6/USRP/OPV2V/射频场地；商用固件无 RB 控制、单 collaborative region、metadata 一致性未解；无代码/权重/数据；无本地 C-V2X/USRP 复现；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_coopercast_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- snapshot 仅 4 个元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、`__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、未实测、S7/S5 路线断言通过。
