# Stereo Visual Navigation：GNSS 受损/拒止下的短时域平面全局位移预测（arXiv 2612.25559v1；NC A&T/Edmonds College/SwRI；SIFT 立体匹配 + chained KLT → 10 stereo-temporal quadruples → 101 维几何特征 → XGBoost 方向分类 + 条件正/负回归；室内 miniature city + VICON；test 分类 88.50/88.00%，3σ 误差 19.54/19.86 mm，轨迹 ATE 210.92 mm/RPE 7.12 mm，CPU 216.8 ms/4.6 Hz；14 页/15 图/10 表，arXiv nonexclusive-distrib 1.0；无代码/权重/数据 URL，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 GNSS-denied stereo 定位 fallback watchlist）

更新：2026-12-19  
来源：arXiv **2612.25559v1**（提交 2026-12-15；cs.RO；comments **14 pages, 15 figures, 10 tables. Submitted to IEEE Transactions on Vehicular Technology on November 23, 2026**；无 journal ref；HTML **10 表/15 图**（Tables I–X；Figures 1–15）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；HTML 注明 submitted to IEEE、copyright may be transferred）；7 作者 Ahmad Mohammadi、Parham Kebria、Frederick Owusu-Ambrose、Ali Karimoddini、Abdollah Homaifar（North Carolina A&T State University ECE）、Vahid Hemmati（Edmonds College Robotics & AI）、Edward Tunstel（Southwest Research Institute）；通讯作者 Abdollah Homaifar（homaifar@ncat.edu），HTML 未打印其他邮箱；无自有项目/代码/权重/数据 URL、无外部 repo 链接；2026-12-19 GitHub 精确标题/相关短语搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：GNSS 在遮挡/干扰/欺骗下不可用或降级时，需要视觉 fallback。本文提出**立体视觉短时域平面全局位移预测**：20 Hz 同步 60 mm baseline 全局快门立体相机（OV9281，225 mm differential-drive 小车，室内 miniature city + 100 Hz VICON 真值）；SIFT 建立左右立体匹配（Lowe ratio .85、ROI 8%、disparity 1–200 px、epipolar 2 px 等筛选）；左图点用 **chained KLT** 从 k 跟踪到 k+n（40×40 window、forward-backward 30√n px），在 k+n 重新关联立体匹配（25 px），得到 **10 个 stereo-temporal quadruples** `(L_k,R_k,L_{k+n},R_{k+n})`；horizon n∈{1..5}=50–250 ms。每 quadruple 10 个特征（k/k+n 图像坐标 4 + 逆视差 2 + 时序位移 du,dv 2 + 位移×逆视差 2）×10 + horizon 1 = **101-d 几何特征**。条件框架：先由独立二分类 **XGBoost** 判 `dx_g`/`dy_g` 符号（排除 ±5 mm 过渡区，72,125 样本，70/15/15 分层），再选择对应正/负 **XGBoost** 回归器（SE objective/early stopping）；预测增量递推重建平面轨迹。结果（论文 HTML v1，**未实测**）：**Table V** classifier test acc dx **88.50%**/dy **88.00%**（AUC 95.50/95.29；val 88.19/88.33）；**Table VII** predictor test MAE/RMSE/R²：neg dx 4.7914/6.6537/.8393、pos dx 4.4592/6.3640/.8619、neg dy 4.9193/6.8539/.7455、pos dy 4.5599/6.3929/.7746；**3σ 位移误差 dx 19.54 mm**（std 6.51，8.68% 车长；单模型 72.12 mm，−72.9%）、**dy 19.86 mm**（std 6.62，8.83%；单模型 62.49 mm，−68.2%）；**Table VIII** 轨迹 ATE RMSE **210.92 mm**/RPE **7.12 mm** vs Kabsch+RANSAC 899.40/38.77；**Table IX** 6 个 VO/SLAM 对比中 proposed 100% coverage 且 ATE/RPE 最低（MAC-VO 3406.71/72.08、DROID-VO 1886.96/9.30、DROID-SLAM 1921.85/11.68、TartanVO 999.93/9.91、DPVO 83.12% coverage 1191.76/85.09、ORB-SLAM3 19.54% coverage 842.78/33.19）；**Table X** CPU-only 216.8 ms（feature 214.8±5.8 ms + classify .8–.9 + regress .8–1.1）≈**4.6 updates/s**（0.15 m/s 下每 32.6 mm / 14.5% 车长一次）。局限：仅室内 miniature city/慢速 0.154 m/s/225 mm 小车；仅短时域平面位移（无 yaw/3D）；60 mm baseline/platform 特定；特征提取主导延迟；动态物体会污染特征；未来 IMU→VINS + YOLO 抑制动态点、扩展到室外。无代码/权重/数据；无 stereo rig/VICON/XGBoost 数据/GPU/CARLA 运行；**S7/S5 GNSS 受损/拒止下立体视觉位移 fallback/轨迹评测 watchlist；非策略/定位/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Stereo Visual Navigation for Global Displacement Prediction of Autonomous Vehicles in GNSS-Compromised Environments** |
| arXiv/状态 | **2612.25559v1**（2026-12-15；cs.RO；comments 14 pages/15 figures/10 tables，Submitted to IEEE TVT 2026-11-23；无 journal ref；HTML **10 表/15 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Ahmad Mohammadi、Parham Kebria、Frederick Owusu-Ambrose、Ali Karimoddini、Abdollah Homaifar（NC A&T State University ECE）；Vahid Hemmati（Edmonds College Robotics & AI）；Edward Tunstel（Southwest Research Institute）；通讯 homaifar@ncat.edu |
| 项目/代码/许可 | 无自有项目页/代码/权重/数据 URL；无外部 repo 链接；自定义室内数据集/VICON 轨迹未公开链接；2026-12-19 GitHub 搜索 0；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0（IEEE submission notice）；外部 SIFT/KLT/OpenCV/XGBoost/Kabsch-RANSAC/VICON/OV9281 + MAC-VO/DROID-VO/DROID-SLAM/TartanVO/DPVO/ORB-SLAM3 各自条款未下载 |
| 方法/评测 | 立体 SIFT + chained KLT → 10 quadruples → 101-d 几何特征 → XGBoost sign classifier + conditional positive/negative XGBoost predictor；20 Hz stereo/100 Hz VICON；室内 miniature city；CPU 216.8 ms；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **平台/数据**：custom 225 mm differential-drive vehicle；OV9281 monochrome global-shutter stereo（60 mm baseline、双 M12 定焦）20 Hz；Raspberry Pi 4 采集；Arduino Uno + 3 路循迹 + 4 驱动电机；室内 miniature city（道路/交叉口/建筑）置于 VICON 动捕区；VICON 100 Hz 提供毫米级真值（仅标签，推理不用）；平均平面速度 **0.154±0.064 m/s**；时间戳对齐；20 Hz 图像与 100 Hz VICON 同步。
- **特征/对应**：time k SIFT stereo 匹配 + Lowe .85、ROI trim .08、disparity 1–200 px、RANSAC F 矩阵 epipolar 2 px、duplicate .5 px、space 50/30 px；左点 chained KLT 到 k+n（40×40、fb 30√n px）；k+n SIFT stereo 重新匹配（25 px）→10 quadruples；n=1..5（50–250 ms）。每 quadruple 10 特征：坐标 4、逆视差 2、时序位移 2、位移/视差交互 2；总 101（Table I：40+20+20+20+1）。
- **条件预测**：±5 mm 过渡区排除后 **72,125 样本**，70/15/15 分层；独立二分类 XGBoost 判 dx_g、dy_g 符号（Table IV：dx 1400 trees/depth6/lr.018/threshold.485；dy 1200/depth6/lr.014/threshold.5075）；再选对应正/负 XGBoost 回归器（Table VI：trees 1800/1600/1800/1800、depth 5/5/4/4、SE objective、early stopping 160）；增量递推轨迹。
- **Table V classifier**（acc/sens/spec/F1/AUC %）：dx val 88.19/87.97/88.39/88.02/95.00、test 88.50/88.06/88.92/88.22/95.50；dy val 88.33/88.45/88.21/88.36/95.30、test 88.00/87.56/88.46/88.21/95.29。
- **Table VII predictor**（MAE mm/RMSE mm/R²）：neg dx val 4.8115/6.7080/.8370、test 4.7914/6.6537/.8393；pos dx val 4.4658/6.3387/.8671、test 4.4592/6.3640/.8619；neg dy val 5.0378/6.9205/.7436、test 4.9193/6.8539/.7455；pos dy val 4.7655/6.6353/.7597、test 4.5599/6.3929/.7746。
- **3σ 位移误差**：dx 19.54 mm（mean −0.05、std 6.51、8.68% 车长；单模型 std 24.04/3σ 72.12，−72.9%）；dy 19.86 mm（mean 0.06、std 6.62、8.83%；单模型 std 20.83/3σ 62.49，−68.2%）。
- **Table VIII 轨迹**：proposed ATE 210.92 mm/RPE 7.12 mm vs Kabsch+RANSAC 899.40/38.77（Table III：depth scale .25、sample 3、min inliers 4）。
- **Table IX VO/SLAM**（5 runs，coverage/ATE/RPE）：proposed 100.00/210.92/7.12；MAC-VO 100.00/3406.71/72.08；DROID-VO 100.00/1886.96/9.30；DROID-SLAM 100.00/1921.85/11.68；TartanVO(mono) 100.00/999.93/9.91；DPVO(mono) 83.12/1191.76/85.09；ORB-SLAM3 19.54/842.78/33.19（片段化，仅跟踪段误差）。
- **Table X 计时**：CPU-only on 12-core/24-thread x86 + 125.5GB RAM + 4×Quadro RTX 6000（GPU 未用于计时）；feature 214.8±5.8 ms；classify .8–.9 ms；regress .8–1.1 ms；total ≈**216.8 ms**（4.6 updates/s；0.15 m/s 下每 32.6 mm、约 14.5% 车长一次）。
- **局限/未来**：仅室内 miniature city + 慢速 + 225 mm 小车；仅短时域平面位移（无 yaw/3D pose）；60 mm baseline/平台特定；4.6 Hz 远低于 20 Hz 采集；动态物体会污染特征；VICON 仅训练标签；未来 IMU→VINS + YOLO 抑制动态物体特征、扩展到更大室外数据；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无自有项目页/代码/权重/数据 URL；无外部 repo 链接；自定义 miniature-city/VICON 数据未公开链接；2026-12-19 GitHub 搜索 total_count 0；snapshot 4 metadata files only。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**（IEEE submission，copyright 可能转移）；无代码/权重/数据 LICENSE；外部 SIFT/KLT/OpenCV/XGBoost/Kabsch-RANSAC/VICON/OV9281 与 MAC-VO/DROID-VO/DROID-SLAM/TartanVO/DPVO/ORB-SLAM3 各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：arXiv v1 abs/HTML（10 表/15 图；comments 14 页/15 图/10 表）+ GitHub 搜索 0；snapshot 4 metadata files only；无代码可执行；无 stereo rig/VICON/miniature city/XGBoost 数据/Quadro RTX 6000/GPU/CUDA/CARLA 运行；无 caches；`test_stereo_visual_nav_contract.py` 通过。
4. **边界**：室内 miniature-city 立体视觉短时域平面位移研究；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：GNSS-compromised/denied 定位 fallback、stereo SIFT/KLT 紧凑几何特征、conditional XGBoost 平面位移、ATE/RPE 轨迹评测、IMU/YOLO 扩展 watchlist；不是部署策略/定位模块/教师。**
- 可借鉴：立体相机 + chained KLT → 10 quadruples 的 101-d 可解释几何特征；独立 sign classifier + positive/negative specialized regressors 降低回归复杂度；多 horizon 50–250 ms；与 Kabsch-RANSAC 及 6 个 VO/SLAM 的 coverage/ATE/RPE 对比；CPU-only 计时拆解；未来 IMU VINS + YOLO 动态物体过滤。
- 不可直接用于 S7/S5：仅室内 miniature city、0.15 m/s 慢速、225 mm 小车、60 mm baseline、VICON 真值环境；仅平面短时域位移（无 yaw/3D/完整 pose）；4.6 Hz 更新率低、动态物体敏感；无公开代码/权重/数据（GitHub 搜索 0）；无室外/真实车辆/GNSS 攻击场地/CARLA 验证；无固定 rig 6V+5 radar/S5 施工区/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_stereo_visual_nav_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- snapshot 仅 4 个元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、`__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、未实测、S7/S5 路线断言通过。
