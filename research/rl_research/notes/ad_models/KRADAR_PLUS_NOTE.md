# K-Radar+（Korea University/KAIST；4D 雷达原始 ADC+阵列物理数据集与 4DRAIN 网络：AFI921 79GHz 12TX×16RX=192 虚拟通道/39.5×43.5λ 孔径，原始 int16 ADC (2048,64,4×16) 与 SR/LR 模式，显式天线坐标 (Yv,Zv)+相位校准；96 序列/35,122 标注帧/58.5min，session A 87 标准安装/session B 9 翻转 180°，133,373 标注（Sedan 83,393/Bus-or-Truck 39,481/Pedestrian 10,499）；LSP+参数-free AINB 物理波束成形+零初始化 RS（989,184 ΔW+2,370 MLP+g）→P2C+57,600 anchors；测试 mAP3D/mAPBEV 47.72/52.38（Normal 57.63/60.64、Overcast 44.61/50.40、Rain 27.98/36.39、Snow 53.47/61.93）优于全部雷达网络（+7.0% mAP3D）、超 LiDAR PV-RCNN 45.55/49.05 与相机 CaDDN 27.96/31.14；翻转安装同一模型 43.26 vs 坐标错配 1.24；paper arXiv nonexclusive-distrib 1.0、宣称数据 CC BY-NC-ND/代码 Apache 2.0；GitHub kaist-avelab/K-Radar-Plus 空占位（2026-12-15 创建、size 0、无 commit/内容/许可），数据 ~1.18TB+阵列信息需研究协议，snapshot 4 元数据文件；S7/S5 原始 ADC 4D 雷达/阵列物理感知 watchlist）

更新：2026-12-18  
来源：arXiv **2612.25174v1**（提交 2026-10-13；eess.SP 主类+cs.CV；无 comments/journal ref；HTML **11 表/9 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；4 作者 Dong-Hee Paek、Seung-Hyun Song、Woong-Chan Byun、Seung-Hyun Kong（Department of Future Mobility, Korea University；CCS Graduate School of Mobility, KAIST；Seung-Hyun Kong 通讯；邮箱 dhpaek@korea.ac.kr、shyun@kaist.ac.kr、woonchan.byun@kaist.ac.kr、skong@kaist.ac.kr）；无独立项目页；论文称 "K-Radar+ and all code will be publicly available"；数据经 Google Drive（原始 ADC ~1.18TB；16.8MB/帧×~35K 帧×2 模式），精确天线坐标+每模式相位校准经研究协议（非商业研究机构向厂商申请）；论文附录 A.5 称数据集 **CC BY-NC-ND**、代码 **Apache License 2.0**；GitHub **`kaist-avelab/K-Radar-Plus`** 于 2026-12-15T09:00:34Z 创建但为**空占位 repo**（size 0KB，default main，license None，0 stars/0 forks；contents API 404 "This repository is empty."；commits API 409 "Git Repository is empty."；无 commit/tag/release）；旧 repo `kaist-avelab/K-Radar`（V1，630 stars，size 240,172KB，license None，pushed 2026-06-26）不包含本次 K-Radar+/4DRAIN 发布；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`），无 `code/`、无 `cpu_check_output.txt`；无代码/权重/数据/PDF 下载。

结论先行：4D 雷达在雨雪雾等退化相机/LiDAR 的天气下仍稳健，但多数公开数据集只发布信号处理链下游的点云或仅功率张量，不可逆地丢失相位与天线阵列信息。**K-Radar+** 与 **4DRAIN** 用同一原则“将阵列物理暴露给学习”：数据上用 AFI921 79GHz MIMO 4D 成像雷达（12TX×16RX=192 虚拟通道，39.5×43.5λ 孔径，方位/俯仰分辨率 1.5°/1.5°）同步采集原始 int16 ADC cube `(2048,64,4×16)`（每模式）+ 显式天线坐标 `(Yv,Zv)` 与相位校准 `cv`、OS2-64 远距/OS1-128 近距 LiDAR、5 环视+1 前长焦相机、事件相机、RTK-GPS、IMU；SR 模式 1.5GHz/59.584µs/0.1m/102.3m/±60°/10FPS，LR 模式 375MHz/53.2µs/0.4m/409.2m/±30°/10FPS；96 序列/35,122 标注帧/58.5min（session A 87 标准安装、session B 9 将雷达翻转 180°；白天 78/夜 18；train 66 序列/23,723 帧、test 30/11,399；天气 Normal 8/6、Overcast 45/19、Rain 7/3、Snow 6/2 序列；133,373 标注：Sedan 83,393、Bus-or-Truck 39,481、Pedestrian 10,499）；每帧原始 ADC 16.8MB（总 ~1.18TB），SP 链（range/Doppler FFT、TDMA/DDMA demux、相位校准、Bartlett 波束成形）随代码/教程释放，可从 ADC 重建 RAED 张量。**4DRAIN** 端到端从原始 ADC 到 3D 框：LSP 用可学习窗+扰动 DFT 矩阵（ADCNet 前端）→ 复 RD 张量 `s(1024,64,4×16)`；AINB **参数-free 物理路径**做 TDMA/DDMA demux（每子阵 3 TX 落在 Doppler 偏移 0/16/32 mod 64）、相位校准与基于显式阵列坐标的 Bartlett 波束成形（161 方位×16 俯仰）；RS 只在物理解上学习**零初始化残差** `w_v=a_v+ΔW_v(θ,φ)+g·MLP(posenc(Yv,Zv))`（`ΔW∈C^{192×161×16}` 989,184 实参 + 34→64→2 MLP 2,370 + 标量门 g，初始化全 0 时与物理一致）；P2C 融合俯仰/多普勒为 2 通道极坐标 RA（总功率+MTI dB），极坐标 CNN（2→32；四阶段 64/128/192/256；stride (2,1),(2,1),(2,2),(2,2)）至 47×41，固定无参数双线性重采样到 0.4m BEV 80×180（x∈[0,72]m、y∈[-16,+16]m），2 层卷积 neck + 57,600 anchors 检测头。单张 RTX 3090 24GiB、PyTorch 1.9.0，batch8/AdamW lr1e-3 cosine/10 epochs。结果（论文 HTML v1，**未实测**）：Table 2 mAP3D/mAPBEV（IoU0.3，Sedan/Bus-or-Truck 两类；Total/Normal/Overcast/Rain/Snow）：**4DRAIN（ADC）47.72/52.38；57.63/60.64；44.61/50.40；27.98/36.39；53.47/61.93**；对比 Total：ADCNet 35.84/40.73、FFTRadNet 40.54/45.63、TransRadar 34.68/39.80、AdaRadar 34.84/40.14、RadarPillars 40.72/44.36、RPC PointPillars 39.45/43.34、RTNH 1%/5%/10% 22.98/25.02, 28.53/31.29, 28.25/31.23、LiDAR PV-RCNN 45.55/49.05（Normal 68.64/70.68 最高）、PV-RCNN++ 44.84/48.00、PointPillars 40.99/45.62、相机 CaDDN 27.96/31.14、BEVDepth 26.50/29.48；4DRAIN 比最强先验雷达网络高 **+7.0% mAP3D**，并超过全部 LiDAR/相机 Total；Overcast 4DRAIN 最佳 44.61/50.40 vs 最佳 LiDAR 40.09/44.06；Rain RPC PointPillars 29.89/38.48 与 PV-RCNN++ 29.86/32.98 略高于 4DRAIN 27.98/36.39，相机崩至 3.44/4.61；Snow 雷达全面主导（RPC PointPillars 54.11/54.68、4DRAIN 53.47/61.93、FFTRadNet 50.65/57.51 vs LiDAR 26.51/29.39、相机 14.33/16.03）。Table 3 翻转安装（session B 测试，单一模型）：坐标错配 1.24/1.24；输出翻转 RS 关 40.69/40.76；RS 开 24.09/24.12；RS+ΔW 同翻 43.26/43.26；按训练坐标默认 43.26/43.26（一致三元组数值等价，错基崩溃）。Table 4 消融：无 AINB/RS（ADCNet）35.84/40.73；AINB 物理-only 无 RS 45.20/50.00；full 47.72/52.38（RS +2.52、显式物理 +9.36）；Table 10 五 seed：36.68±1.27/41.73±1.49 → 44.49±0.48/49.20±0.64 → 47.63±0.08/52.43±0.62（RS +3.14、AINB +7.81）。Table 8 分类：4DRAIN Sedan 58.01/62.28、Bus-or-Truck 37.43/42.47；PV-RCNN 58.79/62.21/32.32/35.88；CaDDN 42.29/45.78/13.62/16.51。Tables 5/6/7/9/11 列出 96 序列、传感器规格、雷达波形、参数量、RS 结构变体（azimuth-only 61,824 参数接近 full；per-channel -3.39）。局限：4DRAIN 天线配置无关（天线信息显式输入）但**非硬件无关**（跨厂商波形/信号格式不同）；**发布未落地**：占位 repo 2026-12-18 仍空（无代码/权重/许可证）；数据 ~1.18TB 经 Google Drive、阵列信息经研究协议（非商业研究机构）；数据 CC BY-NC-ND（禁衍生/非商用）、代码 Apache 2.0 仅承诺；主表单次运行/单 RTX3090、仅 9 条 session-B 序列（3 test）、主指标只评两类；无实时/嵌入式延迟、planner/控制/闭环；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；无安全认证。**S7/S5 原始 ADC 4D 雷达/阵列物理感知 watchlist**，不是策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **K-Radar+: 4D Radar Raw ADC Dataset and Array-Informed Network for Autonomous Driving** |
| arXiv/状态 | **2612.25174v1**（2026-10-13；eess.SP 主类+cs.CV；无 comments/journal ref；HTML 11 表/9 图；PDF 未下载；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Dong-Hee Paek、Seung-Hyun Song、Woong-Chan Byun、Seung-Hyun Kong；Korea University Department of Future Mobility；KAIST CCS Graduate School of Mobility；Seung-Hyun Kong 通讯 |
| 代码/许可 | 论文称 K-Radar+ 与全部代码将公开（数据 Google Drive ~1.18TB，阵列信息研究协议；数据 CC BY-NC-ND，代码 Apache 2.0 承诺）；GitHub `kaist-avelab/K-Radar-Plus` 2026-12-15T09:00:34Z 创建但 **EMPTY 空占位**（size 0，license None，contents 404，commits 409，无 commit/内容/LICENSE）；旧 `kaist-avelab/K-Radar` V1（630 stars，license None，pushed 2026-06-26）非本次发布；snapshot 4 元数据文件（`FACTS.json`、`repo_audit.json`、`ABSTRACT.md`、`SOURCE.md`），无 `code/`、无 `cpu_check_output.txt` |
| 方法/评测 | AFI921 79GHz 4D 雷达原始 ADC (2048,64,4×16) + 阵列坐标/相位校准；96 序列/35,122 帧/58.5min；4DRAIN=LSP+AINB参数-free物理波束成形+零初始化RS+P2C+57,600 anchors；单 RTX3090，mAP3D/mAPBEV IoU0.3 两类 |

---

## 2. 数据/方法/结果（论文 HTML v1，未实测）

- **数据集/传感器/许可**：见上；96 序列（A 87/B 9），35,122 帧/58.5min，133,373 标注；初始 ADC 16.8MB/帧，总约 1.18TB；Google Drive + 阵列信息研究协议；CC BY-NC-ND（数据）/Apache 2.0（代码，承诺）；隐私模糊；标签/校准 GUI。
- **4DRAIN**：见上（LSP；AINB 物理路径+RS；P2C；anchor head；训练配置；单模型兼容翻转安装）。
- **结果表**：Table 2/3/4/8/10 及 Tables 5/6/7/9/11 数值见上；核心：Total 47.72/52.38（+7.0% mAP3D over RadarPillars），Overcast/Snow 优势明显，Normal LiDAR 最强，Rain RPC PointPillars/PV-RCNN++ 略高；翻转 session B 43.26 vs 坐标错配 1.24；RS/AINB 消融与五 seed 一致正向。
- **局限**：见上（非硬件无关、占位 repo 空、数据/阵列许可限制、单次/小 session-B、仅两类、无实时/闭环/安全认证）。

---

## 3. 代码/许可/审计/边界

1. **代码/数据可用性**：论文承诺公开但 `kaist-avelab/K-Radar-Plus` 空占位；无代码、无权重、无数据集、无许可证文件；旧 K-Radar V1 repo 非本发布；实验/SP 链/4DRAIN 目前无法复现。
2. **许可**：paper arXiv nonexclusive-distrib 1.0；承诺数据集 CC BY-NC-ND、代码 Apache 2.0；精确天线阵列坐标+相位校准仅研究协议；旧 K-Radar V1 license None；外部基线/组件各自许可。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（11 表/9 图）+ GitHub metadata（empty repo、old repo）；snapshot 4 元数据文件；无代码/权重/数据/PDF 下载；无执行；无 GPU/CUDA/CARLA；无 `__pycache__`/`.pyc`；`test_kradarplus_contract.py` 通过。
4. **边界**：检测感知数据集/网络，无 planner/控制/世界模型/闭环；非 S7 fixed-rig 6V+5 radar/LiDAR；非 CARLA0.9.16/B2D0.0.4/S5 work-zone/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：原始 ADC 4D 雷达/阵列物理感知数据集与网络 watchlist，不是部署候选/教师。**
- 可借鉴：原始 ADC 替代后处理点云/功率张量以保留相位/阵列信息；显式天线坐标+相位校准作为输入、参数-free 物理波束成形+零初始化残差（物理锚定+可学修正）；单一模型通过切换阵列坐标适配物理翻转安装；跨天气（Normal/Overcast/Rain/Snow）雷达 vs LiDAR/相机对比与消融/多 seed 统计；标注/校准 GUI 与隐私处理。
- 不可直接用于 S7/S5：占位 repo 空（无代码/权重/数据/许可可审计）、数据 ~1.18TB 与阵列信息研究协议、数据 CC BY-NC-ND 禁衍生；硬件/传感器为 AFI921 4D 雷达+双 LiDAR+6 相机+事件相机，非 fixed-rig 6V+5 radar/LiDAR；仅检测无规划/闭环；无 CARLA0.9.16/B2D0.0.4/S5 work-zone/LEAD/安全认证；**不改 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_kradarplus_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- 快照仅 4 元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、无 `cpu_check_output.txt`；无 `__pycache__`/`.pyc`。
- 事实文件：`repos/ad_models/kradar_plus/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.25174v1（2026-10-13，eess.SP+cs.CV，HTML 11 表/9 图，paper arXiv nonexclusive-distrib 1.0，4 作者 Korea University/KAIST）；GitHub `kaist-avelab/K-Radar-Plus` 空占位（2026-12-18；contents 404/commits 409/license None）；snapshot 4 元数据文件。
- 数据规格/统计、4DRAIN 架构/训练配置、Tables 1–11 关键数值、许可/研究协议边界与保守 watchlist；未实测。

### 没证明

- K-Radar+ 数据/ADC/RPC/阵列信息下载与读取、4DRAIN 代码/权重/SP 链复现、Tables 1–11/图1–9 复现、单 RTX3090 训练/推理延迟、Hugging Face/Google Drive 下载、任何 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移或安全认证；**未实测**。
