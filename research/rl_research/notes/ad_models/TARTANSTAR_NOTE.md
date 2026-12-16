# Tartan*：109 小时手持多模态感知数据集（雷达原始时域/热成像/事件相机+LiDAR/双目RGB；CC BY 4.0；paper/project-page，链接 repo 404；多模态感知数据 scaling watchlist）

更新：2026-12-16  
来源：arXiv **2612.14077v1**（2026-12-08；28 页/12 表/22 图；cs.CV 主类/cs.RO；paper **CC BY 4.0**；abs 元数据无 venue/acceptance；项目页 `https://tartanstar.github.io/`）；作者 Jui-Te Huang*、Parv Maheshwari*、Tianshu Huang*（共同一作）、Jihwan Kim、Eungchang Mason Lee、Ayaan Shaikh、Gunhee Shin、Kritan Bhandari、Mayuri Murugan、Trevor Chartier、Geethika Hemkumar、Bill Chang、Jiting Cai、Brian Ebiyau、Xiang Fei、Sejun Ahn、Hyeokjoon Kwon、Nicholas Leone、Junbin Yuan、Michael Kaess、Shehryar Khattak、Sebastian Scherer、Wenshan Wang、Anthony Rowe（Carnegie Mellon University、KAIST、GIST、FieldAI、Bosch Research）；项目页链接 GitHub **`RadarML/tartanstar`**，但 GitHub API 返回 **HTTP 404 Not Found**、仓库检索 0（截至 2026-12-16），无可访问公开代码/SDK 仓库；论文脚注称数据集 **CC-BY 4.0**、SDK **MIT**；数据集页 `https://radarml.github.io/tartanstar/dataset/` 未下载；无代码/权重/数据本地运行（**未实测**）。  
结论先行：Tartan* 是**手持式大规模多模态感知数据集与基准**（非 AD 规划器/CARLA 环境），针对雷达/热成像/事件相机等“非主流”模态缺乏大规模多样化数据的问题。硬件：紧凑手持 rig（背包 Jetson Orin 计算/电池）集成 **ZED X 双目 RGB**、**OSDome-128 128 线 dome LiDAR**（10Hz，高垂直 FOV）、**TI AWR1843AOPEVM 77GHz mmWave 雷达**（原始时域 I/Q + **continuous-chirp 调制** 1600Hz 3TX×4RX，DCA1000EVM，单芯片 1600Hz/512 samples/chirp）、**双目 FLIR Boson+ 热成像**（640×512，95°×74° FOV，30Hz）、**双目 Prophesee EVK4 HD 事件相机**（1280×720，83°×49° FOV，平均24MEv/s峰值325MEv/s）、**MicroStrain GQ7 GNSS/INS/IMU** 100Hz；三相机模态均共用 12cm 基线双目；硬件时间同步（PTP/PPS/触发）跨相机/LiDAR/IMU；精确跨模态标定；数据由 **22 名操作员约 9 个月**在室内/室外/越野/日夜采集 **109 小时**；train **84.4h（77.5%）**/test **21.3h（19.6%）**；环境占比 **indoor 22.7% / outdoor 42.8% / night 19.6% / off-road 15.0%**；按地理划分 train/test；规模为最大既有 raw radar time-signal / stereo thermal / stereo event 数据集的 **3.8× / 23.1× / 1.8×**（论文结论亦称训练集为 GRT/AnyThermal/GEP 原始训练数据的 3.8×/4.8×/5×）。参考/伪标签：lidar-visual-inertial SLAM 轨迹 **中位 ATE RMSE 5.8cm、旋转 0.51°**（地图中位 ATE 5.8/5.6cm；轨迹长达 **4.8km**）；Fast-FoundationStereo 双目深度、VidEoMT/VIPSeg（124 类映射）全景分割、人体姿态伪标签、经典雷达点云、部分序列地面激光扫描；人脸/车牌匿名化。基准（论文结果，未实测）：Table1 与已有数据集对比；**41 条 test traces 多模态里程计**（RTE/ATE/success across environments/sensor combos；双目事件里程计很少丢跟踪但精度较低；事件+RGB 融合丢跟踪更多；雷达-惯性一致性较差；附录 Table10 完整每环境数值）；**dense perception 数据 scaling**：测试损失与训练数据量满足小指数幂律 **L ∝ D^(−α)，0.08≤α<0.16**；数据从 training set 2%→100% 大幅提升 dense perception（尤其 **radar**，因较少能利用 RGB 预训练模型）；RGB/事件深度在低光退化而 **radar/thermal 保持稳健**；雷达时间孔径/Doppler 分辨率随孔径提升并在 Tartan* 上约 **80ms（128 chirp cycles）** 饱和。局限：宽角短距传感器配置，**不适合长距/感知/规划设置与恶劣天气（rain/snow/heavy fog）**；低分辨率单芯片 TI AWR1843AOP 雷达因数据率/工具限制；手持平台非车载/无人机。代码/数据边界：paper CC BY 4.0；项目页 accessible 且 dataset/SDK 文档页链接存在，但 GitHub `RadarML/tartanstar` 404/search0；论文脚注称 dataset CC-BY4.0/SDK MIT 但代码未获取；数据集未下载；无 GPU/CARLA。**S7/S5 多模态感知数据 scaling watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Tartan*: Scaling Multimodal Perception with 100h of Radar, Thermal, and Event Data** |
| arXiv/状态 | **2612.14077v1**（2026-12-08；28页/12表/22图；cs.CV 主类/cs.RO；paper **CC BY 4.0**；无 venue/acceptance；项目页 `https://tartanstar.github.io/`） |
| 作者/单位 | Jui-Te Huang*、Parv Maheshwari*、Tianshu Huang*（共同一作）、Jihwan Kim、Eungchang Mason Lee、Ayaan Shaikh、Gunhee Shin、Kritan Bhandari、Mayuri Murugan、Trevor Chartier、Geethika Hemkumar、Bill Chang、Jiting Cai、Brian Ebiyau、Xiang Fei、Sejun Ahn、Hyeokjoon Kwon、Nicholas Leone、Junbin Yuan、Michael Kaess、Shehryar Khattak、Sebastian Scherer、Wenshan Wang、Anthony Rowe（CMU、KAIST、GIST、FieldAI、Bosch Research） |
| 代码/数据 | 项目页链接 `https://github.com/RadarML/tartanstar` **HTTP 404** / 仓库检索0（2026-12-16）；论文脚注称 dataset CC-BY4.0、SDK MIT；数据集页 `https://radarml.github.io/tartanstar/dataset/` 未下载；无代码/权重/数据可运行；snapshot 仅 4 元数据文件 |
| 依赖 | 手持传感器 rig（ZED X 双目 RGB、OSDome-128 128线 LiDAR、TI AWR1843AOP 77GHz mmWave 雷达原始时域 continuous chirp、双目 FLIR Boson+ 热成像、双目 Prophesee EVK4 HD 事件相机、GQ7 GNSS/INS/IMU、Jetson Orin）；无本地数据/GPU |

---

## 2. 方法/结果（论文，未实测）

- **数据/传感器/基准**：见上（109h、22 操作员约9个月、train84.4h/test21.3h、环境 indoor22.7/outdoor42.8/night19.6/offroad15.0、3.8×/23.1×/1.8× 最大已有 raw radar/stereo thermal/stereo event；硬件同步/标定；SLAM 轨迹中位 ATE 5.8cm/旋转0.51°/地图5.8/5.6cm/长达4.8km；41 test traces odometry；power-law scaling；dense perception；雷达孔径80ms饱和）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| 数据规模/覆盖 | **109h** 手持多模态；train **84.4h（77.5%）**/test **21.3h（19.6%）**；indoor **22.7%**/outdoor **42.8%**/night **19.6%**/off-road **15.0%**；22 操作员约9个月 | 3.8× 最大既有 raw radar time-signal、23.1× stereo thermal、1.8× stereo event 数据集；训练集 3.8×/4.8×/5× GRT/AnyThermal/GEP 原始训练数据；28页/12表/22图 |
| 传感器/同步 | 双目 ZED X RGB；OSDome-128 128线 dome LiDAR 10Hz；TI AWR1843AOP 77GHz 雷达原始时域 continuous chirp 1600Hz 3TX×4RX（DCA1000EVM，512 samples/chirp）；双目 FLIR Boson+ thermal 640×512 95°×74° 30Hz；双目 Prophesee EVK4 HD event 1280×720 83°×49° 24MEv/s平均/325MEv/s峰值；GQ7 GNSS/INS/IMU 100Hz | 三相机模态共用12cm基线双目；硬件时间同步 PTP/PPS/触发；跨模态标定；人脸/车牌匿名化 |
| SLAM/里程计 | 参考轨迹中位 **ATE RMSE 5.8cm**、旋转 **0.51°**；地图中位 ATE **5.8/5.6cm**；轨迹长达 **4.8km** | 41 test traces 多模态里程计基准（RTE/ATE/success；双目事件少丢跟踪但精度低、事件+RGB更易丢、雷达-惯性较不一致；附录Table10每环境数值） |
| Scaling/dense perception | 幂律 **L ∝ D^(−α)，0.08≤α<0.16**；训练集 2%→100% 大幅提升 dense perception（尤其 radar）；RGB/事件深度低光退化、**radar/thermal 稳健**；雷达时间孔径/Doppler 约 **80ms（128 chirps）** 饱和 | 嵌套时间连续训练子集；VidEoMT/VIPSeg 全景/深度/姿态伪标签；部分序列地面激光扫描；经典雷达点云 |
| 局限 | 宽角短距传感器不适合长距/感知/规划设置与 **rain/snow/heavy fog**；低分辨率单芯片 AWR1843AOP；手持非车载/无人机 | 项目页 GitHub 链接 HTTP 404；dataset/SDK 未下载；无本地训练/推理 |

---

## 3. 代码级审计/许可/边界

1. **可用性**：项目页 `https://tartanstar.github.io/` 可访问，但链接的 GitHub `RadarML/tartanstar` 经 GitHub API 返回 **HTTP 404 Not Found**、仓库搜索 0（2026-12-16）；无公开代码/SDK 可 AST/运行；snapshot 仅 4 元数据文件；`test_tartanstar_contract.py` 静态检查通过；无 GPU/CARLA/数据。
2. **许可**：paper CC BY 4.0；论文脚注称 dataset CC-BY 4.0、SDK MIT；但公开 repo 链接 404、SDK 文件未取得；上游 GRT/AnyThermal/GEP/VidEoMT/VIPSeg/Fast-FoundationStereo 等条款独立未核验。
3. **边界**：手持短距多模态感知数据集/scaling 基准，非 AD 规划器/动作/CARLA 闭环；非车载/S7 fixed-rig6V/S5 work-zone；无 6×2 waypoint；无本地训练/推理/延迟测量。

---

## 4. 对 S7/S5 的判断

**S7/S5：多模态感知数据 scaling watchlist，不是部署候选/教师。**
- 可借鉴：① 109h 雷达原始时域 continuous-chirp + 双目热成像/事件 + LiDAR/RGB 的多模态同步数据集设计与硬件 PTP/PPS 同步/跨模态标定；② 跨模态数据规模幂律与 dense perception 2%→100% scaling 实验；③ 低光下 RGB/事件退化而 radar/thermal 稳健、雷达 Doppler 时间孔径 ~80ms 饱和；④ SLAM 参考轨迹/伪标签/匿名化/数据集文档；⑤ 明确短距/非恶劣天气/单芯片雷达限制。
- 不可直接用于 S7/S5：非 AD 规划/控制/CARLA0.9.16闭环；手持宽角短距传感器数据集明确不适合长距/规划/恶劣天气（rain/snow/heavy fog），非 S7 fixed-rig6V 1600×900+5radar/LiDAR 车载 rig；链接 GitHub 404 无可访问代码/SDK，数据集未下载；无 6×2 waypoint；无 S5 work-zone/LEAD；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_tartanstar_contract.py` 已运行通过（读 snapshot/论文/元数据事实，CPU only，无 GPU/CARLA/数据集/权重）：

```text
OK: Tartan* paper/project-page metadata contract check (CPU only).
  arXiv 2612.14077v1 (2026-12-08, 28 pages/12 tables/22 figures, cs.CV/cs.RO; CC BY 4.0; no venue; CMU/KAIST/GIST/FieldAI/Bosch)
  project page https://tartanstar.github.io/; linked repo RadarML/tartanstar returns HTTP 404 and search 0 (2026-12-16); paper footnote claims dataset CC-BY 4.0 + SDK MIT; dataset not downloaded; no code/weights accessible; no GPU/CARLA
  dataset 109h handheld multimodal: stereo RGB ZED X + 128-beam OSDome lidar + TI AWR1843AOP raw time-domain continuous-chirp mmWave radar + stereo FLIR Boson+ thermal + stereo Prophesee EVK4 HD event + GQ7 IMU, hardware sync/calib, SLAM trajectories up to4.8km median ATE5.8cm/rot0.51deg; 22 operators ~9 months
  results/scaling 3.8x/23.1x/1.8x largest prior raw radar time/stereo thermal/stereo event datasets; train84.4h/test21.3h, indoor22.7/outdoor42.8/night19.6/offroad15.0; 41 test traces odometry; power law alpha0.08-0.16; dense perception 2%->100% improves especially radar; RGB/event depth degrade low light radar/thermal robust; radar aperture saturates80ms
  caveats handheld wide-angle short-range not long-range/planning/inclement weather (rain/snow/heavy fog); low-res single-chip radar; linked GitHub repo 404; dataset/perception dataset watchlist; not planner/CARLA/S7 fixed-rig6V/S5; 未实测
```

事实文件：`repos/ad_models/tartanstar/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.14077v1、28页/12表/22图、CC BY 4.0、作者/单位/无 venue/项目页；
- 项目页链接 GitHub 404/仓库检索 0；论文脚注 dataset CC-BY4.0/SDK MIT；数据集未下载；
- 109h 传感器/同步/SLAM 5.8cm/41 test traces/幂律 α0.08–0.16/低光 radar/thermal 稳健/雷达80ms饱和/局限与无 CARLA/S7/S5 边界。

### 没证明

- 代码/SDK/数据可访问性或复现、训练/推理/里程计/感知基准复现、GPU/带宽/延迟、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.14077>
- <https://tartanstar.github.io/>
- `repos/ad_models/tartanstar/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_tartanstar_contract.py`
