# LiDAR Bend / The Bend Is in the Data：公开 LiDAR 数据集的 beam elevation 误差与重力估计（arXiv 2612.28101v1；University of Almería；5 个开源 LIO 在 13 个公开数据集上轨迹相对重力弯曲，源于 LiDAR 单位恒定 beam elevation 误差 0.075–0.24°；用 accelerometer 重力测 bend/null 无 GT 估计校正：Odyssey +0.101、VBR car −0.084、VBR backpack +0.122、GrandTour −0.075、Newer College 2020 −0.110、FoMo −0.114、MCD ATV −0.238、KITTI raw +0.202；pooled 119 pairs |K| 0.29→0.03°/100m、90/119 APE 降 >3%、z ratio 0.48；开源 lidar_bag_correction 工具；22 页/6 图/11 表，paper arXiv nonexclusive-distrib 1.0；官方 repo BSD-3-Clause commit 5477b6d2（root6+code/ 10 files/70,251B）；S7/S5 LiDAR 标定/数据集审计 watchlist）

更新：2026-12-19  
来源：arXiv **2612.28101v1**（提交 2026-12-17；cs.RO 主类+cs.CV；comments **22 pages, 6 figures, 11 tables. Submitted to the Journal of Field Robotics**；无 journal ref；HTML **11 表/6 图**（Tables 1–11；Figures 1–6）；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**）；单作者 José Luis Blanco-Claraco（Department of Engineering and CIESOL, University of Almería, Spain；jlblanco@ual.es）；开源工具 **https://github.com/MOLAorg/lidar_bag_correction** **BSD-3-Clause** commit **5477b6d237aeffd925c36606fc6f442d14df25e8**（1 commit/1 star/0 forks/API 24KB；created 2026-12-06/pushed 2026-12-15）；论文发布 Table 3 校正与工具；trajectories/per-run results 仅向作者合理索取；snapshot **root 6 + code/ 10 files/70,251B**（4 Python；config examples；README/LICENSE/AUTHORS/.gitignore；无权重/数据/bag）。

结论先行：公开 LiDAR/LIO 数据集通常把发布点云与标定当正确，残余系统误差被计入算法。本文统一协议在 **13 个公开数据集**跑 5 个开源 LIO（**CIO-LIO、DLIO、FAST-LIO2、GLIM、MOLA-LIO-CV**），发现多数数据集中所有方法轨迹都相对重力**弯曲**：倾角随起点距离线性增长（每 100m 零点几度，bowl/dome），符号/大小跟 **LiDAR 单位**不跟方法；发布点云如同每束 beam elevation 恒定偏 **0.075–0.24°**，使平地呈浅锥。方法：均匀 δ 绕传感器旋转 return；平地成斜率 δ 锥；里程计配准使新 sweep 错倾，bend `θ=Ks`。作者不用 GT 轨迹，而是用数据集自带 **accelerometer 重力**在轨迹 blocks 测 bend，把让方法 bend/null 归零的 elevation offset 作为单位校正（单角度/单位）。工具 `lidar_correct_bag.py` 写 ROS1 `.bag`/ROS2 `.mcap`/`.db3` 校正副本（per-topic 一致或 per-ring `d_elevation_deg` + 可选 `beam_origin_m`；绕传感器旋转点；`.partial` 后 rename；`--start/--duration/--dry-run`；Python3+numpy/PyYAML/lz4/zstandard，无需 ROS；~80MB/~50MB/s；verify 需 rosbags/mcap）。评测 13 数据集；**6 数据集 7 台单位**校正（Odyssey OS1-128、VBR car OS1-64、VBR backpack OS0-128、GrandTour Hesai XT32、Newer College 2020 OS1-64、FoMo RoboSense Ruby Plus、MCD ATV OS1-128）+ KITTI raw/odometry 验证。结果（论文 HTML v1，**未实测**）：**Table 3** 校正（deg）Odyssey **+0.101±0.010**、VBR car **−0.084±0.009**、VBR backpack **+0.122±0.041**、GrandTour **−0.075±0.056**、Newer College 2020 **−0.110±0.040**、FoMo **−0.114±0.016**、MCD ATV **−0.238±0.012**、KITTI raw **+0.202±0.014**（held-out +0.200；既有 0.205–0.22）、KITTI benchmark MOLA +0.204±.003（loaders +0.205）；五方法在 0.02° 内抵消 bend（除某方法两台单位）；held-out 6/7 台确认 0.02° 内。**Table 2** pooled 119 pairs：median |K| **0.29→0.03°/100m**；APE 降/平/升 **90/20/9**（90/119 降 >3%，9 升）；ratio 0.84；**z ratio 0.48**；bend 116/118 降。**Table 4 KITTI odometry**：CIO-LIO 4/6 worse/geo mean APE 0.85/bend −0.77→0.00；DLIO 10/11/1.75/−0.76→+0.09；GLIM 11/11/1.92/−0.69→+0.03；MOLA 11/11/2.27/−0.75→0.00。**Table 5** 其他标定问题（LiDAR-IMU rotation .5–1.2°、GEODE yaw ~3°、time lag 数 ms/FoMo·VBR 20–33ms、beam origin/VLP-16、clock offset 等）。局限：单角度/单位；VBR backpack test 过校正；其他单位序列间 bend 变化未校正；校正从 odometry 行为估而非传感器测量；共同 bias 可移动所有 null（gain 1.5–2× 松约束、MOLA map 挪 null 达 0.012°、探索性弱配准 MOLA-CV gain 4× 更小 null +0.150 vs +0.107）；dose 线性假设；trajectories/per-run 未公开；COI（开发 MOLA-LIO+工具）；无 ROS/bag/数据集/GPU/CARLA 运行；**未实测**。**S7/S5 LiDAR elevation 标定/数据集审计/校正工具 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **The Bend Is in the Data: LiDAR Beam Elevation Errors in Six Public Datasets, Estimated from Gravity** |
| arXiv/状态 | **2612.28101v1**（2026-12-17；cs.RO 主类+cs.CV；comments 22 pages/6 figures/11 tables，Submitted to Journal of Field Robotics；无 journal ref；HTML **11 表/6 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | José Luis Blanco-Claraco — Department of Engineering and CIESOL, University of Almería, Spain；jlblanco@ual.es |
| 项目/代码/许可 | 开源工具 **https://github.com/MOLAorg/lidar_bag_correction** **BSD-3-Clause** commit **5477b6d237aeffd925c36606fc6f442d14df25e8**（1 commit/1 star/API 24KB）；snapshot root 6 + code/ 10 files/70,251B；paper arXiv nonexclusive-distrib 1.0；外部 13 数据集/5 LIO/wrappers 各自条款未下载；trajectories/per-run upon request |
| 方法/评测 | 5 开源 LIO 在 13 数据集的重力 bend 审计；accelerometer 重力 null 估单角度校正；6 数据集 7 单位+KITTI 验证；lidar_bag_correction 工具；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Finding**：13 数据集/5 LIO；轨迹 bend 随距离线性（bowl/dome 零点几度/100m）；sign/size 随 LiDAR 单位；发布点云如同 beam elevation 偏 0.075–0.24°。
- **Method**：均匀 δ 绕传感器旋转；`θ=Ks`；accelerometer 重力在轨迹 blocks 测 bend/null；校正=让 null 归零 dose；无需 GT；单角度/单位。
- **Tool**：ROS1 bag/ROS2 mcap/db3 校正；uniform/per-ring `d_elevation_deg`+`beam_origin_m`；`.partial` rename；`--start/--duration/--dry-run`；Python3+numpy/PyYAML/lz4/zstandard 无需 ROS；verify 需 rosbags/mcap。
- **Table 3**：校正见上；一致性 0.02°，held-out 6/7。
- **Table 2**：119 pairs |K| .29→.03°/100m；90/20/9 APE；ratio .84；z .48；bend 116/118；per-unit Odyssey .39→.04、GrandTour .20→.07、Newer College .42→.05、FoMo .22→.02、MCD ATV .99→.01、VBR car horiz1.07/tilt.28、VBR backpack .65→.28、KITTI raw .69→.03。
- **Table 4**：KITTI odometry 4–11 seq 改善，geo mean APE .85–2.27m，bend −.69..−.77→~0。
- **Table 5**：other calibration findings rotation/time lag/beam origin/VLP-16/clock offsets。
- **局限**：单角度、VBR backpack overshoot、其他单位未校正、odometry 估非传感器测、common bias、弱配准挪 null、dose 线性假设、COI、trajectories/per-run 未公开；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo `MOLAorg/lidar_bag_correction` BSD-3-Clause commit 5477b6d237aeffd925c36606fc6f442d14df25e8；snapshot root 6 + code/ 10 files/70,251B；无权重/数据/bag。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；repo **BSD-3-Clause**（LICENSE 1,541B）；外部 13 数据集/5 LIO/wrappers 各自条款未下载；trajectories/per-run results 未公开。
3. **CPU-only 审计（2026-12-19）**：4/4 Python AST OK；YAML 示例解析；CLI `--help` OK；import 模块 OK（本地 numpy/PyYAML/lz4/zstandard）；Correction attrs origin/table/uniform；correct_cloud/corrected_xyz 存在；`verify/unit_test.py` 未运行（缺 rosbags/mcap）；无 ROS/bag/数据集/GPU/CARLA 运行；无 caches；`test_lidar_bend_contract.py` 通过。
4. **边界**：LiDAR 标定/数据集审计/ROS bag 校正工具；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：LiDAR beam elevation 标定/公开数据集误差审计、重力 bend/null 估计、ROS bag 校正工具、corrected-dataset benchmark 公平性 watchlist；不是策略/教师。**
- 可借鉴：检查 S7/S5 LiDAR 数据是否存在 0.075–0.24° 恒定 elevation 偏差；用加速度计重力+bend 做无 GT 校正估计；用 `lidar_bag_correction` 对 ROS1/2 录制写校正副本统一输入；注意单角度模型、VBR backpack overshoot、common bias。
- 不可直接用于 S7/S5：仅离线公开数据集审计/ROS bag 改点工具，非 CARLA 闭环/策略/教师；无固定 rig 6V+5 radar/S5/LEAD；校正从 LIO 行为估而非传感器直接测量；共同 bias/弱配准/线性假设；trajectories/per-run 需索取；无数据/ROS/GPU/CARLA 运行；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_lidar_bend_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/ROS/权重/数据/CARLA）：
- snapshot **root 6**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`）+ **`code/` 10 files/70,251B**；无 `__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、代码审计、未实测、S7/S5 路线断言通过。
