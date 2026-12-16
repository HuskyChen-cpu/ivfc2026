# FROG：汽车应用里程计-陀螺仪里程计现场报告（多伦多大学 UTIAS 自主空间机器人实验室/ETH Zurich 移动机器人实验室；单轮编码器+三轴陀螺 SE(3) OG；校准/静止零偏/滑移 OGA；>1000km Boreas/Boreas-RT/自采 campus；paper-only 无代码；arXiv nonexclusive；odometry/localization watchlist）

更新：2026-12-16  
来源：arXiv **2612.24759v1**（2026-12-15 16:05 UTC；cs.RO；abs comments **Under review**；HTML 全文 **14 个编号表/11 幅图**；PDF 4,616KB 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；无代码/权重 repo；自采 campus/campus drift 数据承诺发表后公开但尚未发布）；作者 Cedric Le Gentil、Katya M. Papais、Daniil Lisus、Stefan Leutenegger、Timothy D. Barfoot（Autonomous Space Robotics Lab, Robotics Institute, University of Toronto Institute for Aerospace Studies, Canada；Mobile Robotics Lab, ETH Zurich, Switzerland）；snapshot 仅 4 个元数据文件；无本地 Boreas/Boreas-RT/自采数据、车辆、GPU/CARLA 运行（**未实测**）。  
结论先行：FROG 是一篇**汽车轮式里程计+陀螺仪 SE(3) 里程计（OG）现场报告**（经典状态估计方法，非 planner/CARLA 环境）：将固定朝向单轮编码器测得的前向位移与三轴陀螺仪角速度积分得到 SE(3) 轨迹；通过 **5-DoF 编码器-陀螺外参校准**和**车辆静止时陀螺零偏更新**，在 **>1000 km** 汽车数据上给出平均相对平移误差 **0.39%**（Boreas-RT 60 序列平均，旋转 0.07°/100m），Boreas 13 条 hidden-GT leaderboard 序列上 **0.26%/0.05°/100m** 优于 2Fast-2Lamaa（0.27/0.10）、STEAM-ICP（0.45/0.15）、LTR（0.54/0.16）；在 Boreas-RT 上 OG 0.39/0.07、CPU 负载仅 **0.003%**，优于 LTR 0.65/0.11（15.16%）、Fast-LIO2 0.73/0.12（5.20%）、DLIO 1.11/0.24（28.39%）、KISS-ICP 1.72/0.26（8.46%），但 **2Fast-2Lamaa 在该集平均平移误差更低（0.30）**；在几何退化隧道/skyway 中 OG 稳健。陀螺质量（Table5）：仅 yaw 积分（DMU41）1.47/0.65（显著退化）；低成本 Ouster 三轴 0.58/0.17、RealSense 0.44/0.10（需静止零偏估计）。自采 campus 名义 OG 0.27/0.14 vs LIO 0.14/0.07；**campus drift（雪地手刹诱导滑移）OG 退化至 1.18/0.22**，而 **OGA（加加速度计鲁棒损失滑窗估计）恢复至 0.41/0.11**。将 OG 接入两个 LiDAR 定位管线（2Fast-2Lamaa、LTR）可在定位和建图中替代 LiDAR odometry 并保持厘米级精度；里程计先验是双刃剑（LTR tunnel south 先验开 4/4 vs 关 2/4，farm 9/9 vs 2/9，skyway 0/4 仍失败；重注册/不加强先验可保定位）；campus drift 先验开 3/4 长/横 .623/.540 vs 关 4/4 .019/.028。结果（论文 HTML，未实测）：Boreas 13 test Table2 见上；Boreas 31 train OG0.26/0.05、OGA0.27/0.05；Boreas-RT Table4 见上 CPU 负载；Table5 gyro；Table6 campus/drift；Tables7–14 localization RMSE/先验/映射/低质陀螺/漂移消融。**审计/边界/局限**：**paper-only** 无论文/HTML 中的 code/project/dataset URL；GitHub 精确标题检索 **0**；自采数据“will be made publicly available upon publication”尚未公开；Boreas/Boreas-RT 为外部公开数据未下载；snapshot 4 元数据文件；`test_frog_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；外部 Boreas/Boreas-RT、2Fast-2Lamaa/LTR/Fast-LIO2/DLIO/KISS-ICP/STEAM-ICP 条款独立；局限：Boreas GT 用同款编码器可能偏利 OG、自采数据量小、仅标准后轮平台、仅低速 campus 诱导滑移（未测高速公路黑冰/水滑）、OGA 参数在评价用 campus drift 上调参且沿轨损失尺度参考 Boreas-RT 两次 farm 失败、仅铺装/砾石路面（松软越野可能需外感知）、无代码/自采数据未公开；S7 fixed-rig 6V+1LiDAR+5radar+IMU/GNSS 传感器契约**无轮速编码器**、B2D 0.0.4 也无轮编码器数据；无本地 GPU/CARLA。**S7/S5 ego-motion/里程计与定位状态估计 watchlist**（可借鉴低计算量轮式+陀螺 SE(3) 里程计、外参校准与静止零偏更新、加速度计鲁棒滑窗抗滑移、LiDAR 定位先验双刃剑与退化环境分析；非 S7 6V planner/S5 教师，不改 S7 顺序/SafeDriveVLA fallback/S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **FROG: A Field Report on Odometer & Gyroscope Odometry for Automotive Applications** |
| arXiv/状态 | **2612.24759v1**（2026-12-15 16:05 UTC；cs.RO；comments **Under review**；HTML 14 编号表/11 图；PDF 4,616KB 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；无 code/权重 repo） |
| 作者/单位 | Cedric Le Gentil、Katya M. Papais、Daniil Lisus、Stefan Leutenegger、Timothy D. Barfoot（多伦多大学 UTIAS Autonomous Space Robotics Lab；ETH Zurich Mobile Robotics Lab） |
| 代码/数据 | **paper-only** 无 code/project repo；GitHub 精确标题检索 0；自采 campus/campus drift 数据承诺发表后公开但尚未发布；Boreas/Boreas-RT 外部数据未下载；snapshot 4 元数据文件 |
| 方法/I-O | 固定朝向单轮编码器 + 三轴陀螺仪角速度 → SE(3) OG 直接积分；5-DoF 编码器-陀螺外参校准；静止检测陀螺零偏更新；OGA 加加速度计 robust-loss 预积分滑窗；无神经网络/权重/GPU |
| 数据 | >1000 km：Boreas（44 序列，13 hidden-GT test/31 train）、Boreas-RT（60 序列；9 类路线）、自采 campus 5+campus drift 5（2.7km each；雪地手刹滑移）；接入 2Fast-2Lamaa 与 LTR 定位 |
| 评价 | KITTI 平移/旋转误差、SE(3) local RMSE、CPU 负载、滑移 RMS；无 CARLA/车辆/数据集本地运行 |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法**：见上（OG SE(3) 积分、5-DoF 校准、静止零偏、OGA、双 LiDAR 定位管线集成）。
- **关键结果**：

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Boreas Table2 | 13 test：OG 0.26%/0.05°/100m vs 2Fast-2Lamaa 0.27/0.10、STEAM-ICP 0.45/0.15、LTR 0.54/0.16；31 train OG 0.26/0.05、OGA 0.27/0.05 | OG 在 Boreas leaderboard 平移/旋转均第 1；31 train 与 leaderboard 一致 |
| Boreas-RT Table4 | OG 0.39/0.07（CPU 0.003%）、OGA 0.39/0.07（0.11%）、2Fast-2Lamaa 0.30/0.10（3.02%）、LTR 0.65/0.11（15.16%）、Fast-LIO2 0.73/0.12（5.20%）、DLIO 1.11/0.24（28.39%）、KISS-ICP 1.72/0.26（8.46%） | OG 优于多 LiDAR(-inertial) 且计算可忽略；但 2Fast-2Lamaa 平均平移更低；OG 在退化隧道/skyway 稳健 |
| Table5 陀螺 | yaw-only DMU41 1.47/0.65；Ouster 0.58/0.17；RealSense 0.44/0.10（静止零偏后） | 仅 yaw 积分显著差；低成本三轴陀螺可用但需零偏估计 |
| Table6 campus/drift | 名义 campus OG 0.27/0.14 vs LTR/2Fast 0.14/0.07；campus drift OG 1.18/0.22、OGA 0.41/0.11 vs LTR0.14/0.07、2Fast0.13/0.07 | 强滑移使 OG 显著退化；OGA 鲁棒损失大幅缓解 |
| Tables7–14 定位 | OG 替换 2Fast-2Lamaa/LTR 的 LiDAR odometry，定位/建图厘米级；LTR tunnel south 先验开 4/4 vs 关 2/4、farm 9/9 vs 关 2/9、skyway 0/4；campus drift LTR 先验开 3/4（.623/.540）vs 关 4/4（.019/.028） | 先验双刃剑；频繁重注册/无强先验可保滑移定位；skyway 仍失败 |
| 局限/许可 | Boreas GT 用同编码器、自采数据小、标准后轮、低速 campus 滑移、OGA 同数据调参、铺装/砾石；无代码/数据未公开；paper arXiv nonexclusive；无 S7 轮编码器/S5 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：**paper-only**；arXiv abs/HTML 无 code/project/dataset URL；GitHub 精确标题检索 **0**；自采 campus/campus drift 数据承诺发表后公开，尚未；Boreas/Boreas-RT 为外部数据未下载；paper **arXiv nonexclusive-distrib 1.0**；外部 Boreas/Boreas-RT、2Fast-2Lamaa/LTR/Fast-LIO2/DLIO/KISS-ICP/STEAM-ICP 条款独立；snapshot 4 元数据文件；`test_frog_contract.py` 通过；无本地车辆/数据/GPU/CARLA。
2. **代码级边界**：无源码/ROS 节点/参数文件/数据读取器；OG/OGA/校准/定位集成结果均为论文 HTML 报告，无法 AST/执行复现。
3. **边界**：轮式编码器+陀螺 SE(3) 里程计/定位现场报告；非 planner/控制器/CARLA0.9.16/B2D/fixed-rig 6V/S5 work-zone/LEAD；S7/B2D 传感器套件无轮速编码器。

---

## 4. 对 S7/S5 的判断

**S7/S5：ego-motion/里程计与定位状态估计 watchlist，不是部署候选/教师。**
- 可借鉴：① 极低计算量（CPU 0.003%）SE(3) 轮式+陀螺里程计与 5-DoF 外参校准/静止零偏更新；② 低质 MEMS 陀螺 + 静止零偏也可接近高端陀螺，但 yaw-only 退化明显；③ 对滑移采用加速度计 robust-loss 滑窗 OGA，并诚实展示滑移/先验双刃剑；④ Boreas/Boreas-RT 跨季节/天气/路线类型与 CPU 负载对照；⑤ 明确 ground-truth 共用编码器、OGA 调参同数据、低速滑移等偏置。
- 不可直接用于 S7/S5：无代码/权重（经典算法）/自采数据未公开；S7 fixed-rig 与 B2D 传感器套件都无轮速编码器；仅铺装/砾石汽车数据，未覆盖高速黑冰/水滑/松软越野；非 CARLA/S5 work-zone/LEAD；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_frog_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/元数据，无代码/车辆/数据集/GPU/CARLA）：

```text
OK: FROG paper/HTML metadata/license contract check (CPU only).
  arXiv 2612.24759v1 (2026-12-15, cs.RO, Under review; HTML 14 tables/11 figures; PDF 4,616KB not downloaded; paper arXiv nonexclusive-distrib 1.0; University of Toronto Institute for Aerospace Studies/ETH Zurich)
  paper-only: no code/project repo found; GitHub exact-title search 0; self-collected data promised public on publication not yet; snapshot 4 metadata files; no Boreas/Boreas-RT data/vehicle/GPU/CARLA
  method: wheel encoder (fixed-orientation rear wheel) + 3-axis gyroscope -> SE(3) OG direct integration; 5-DoF encoder-gyro calibration + static-stop gyro bias updates; OGA robust sliding-window accelerometer fusion; integrated into 2Fast-2Lamaa and LTR LiDAR localization
  results (paper HTML, 未实测): Boreas 13 test OG 0.26%/0.05deg/100m vs 2Fast-2Lamaa .27/.10, STEAM-ICP .45/.15, LTR .54/.16; Boreas-RT 60 seq OG 0.39/.07, CPU .003% vs 2Fast-2Lamaa .30/.10, 3.02%; LTR .65/.11, 15.16%; Fast-LIO2 .73/.12, 5.20%; DLIO 1.11/.24, 28.39%; KISS-ICP 1.72/.26, 8.46%; yaw-only 1.47/.65, low-cost Ouster .58/.17/RealSense .44/.10; campus nominal OG .27/.14 vs LIO .14/.07; campus drift OG 1.18/.22, OGA .41/.11; localization cm-level, prior double-edged (LTR tunnel south on4/4 vs off2/4, farm9/9 vs2/9, skyway0/4)
  caveats: Boreas GT uses same encoder, small campus data, standard rear-wheel platforms, low-speed slip only, OGA tuned/evaluated same campus drift, paved/gravel only, no code/self-collected data not yet public; wheel encoder absent from S7 6V/B2D sensor suite; ego-motion/odometry/localization watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/frog/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.24759v1、cs.RO、2026-12-15、Under review、paper arXiv nonexclusive-distrib 1.0、作者/单位、HTML 14 表/11 图；
- 方法（OG/OGA/校准/零偏/定位集成）、Boreas/Boreas-RT/campus/campus drift 设置、Table2/4/5/6 与定位消融、局限；
- 无代码/数据 repo、GitHub 精确标题检索 0、snapshot 4 文件、非 planner/S7 6V/B2D/S5/LEAD 边界；未实测。

### 没证明

- 代码/校准/OGA/定位管线复现；Boreas/Boreas-RT/campus 数据与 Table2–14/CPU 负载结果复现；其他车型/黑冰/高速水滑/越野；S7/S5 迁移。**未实测**。

---

## 7. 参考

- <https://arxiv.org/abs/2612.24759>
- <https://arxiv.org/html/2612.24759>
- `repos/ad_models/frog/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_frog_contract.py`
