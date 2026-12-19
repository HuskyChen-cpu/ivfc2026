# AA-LIO：隧道场景的轴感知 LiDAR-Inertial Odometry（arXiv 2612.26110v1；同济大学；GNSS-denied 隧道纯 CPU LIO：32×256 距离图 4 层 CNN 隧道检测+延迟状态机 + 轨迹斜率面 2-DoF 圆弧轴（Huber NLS）+128×256 横截面 YOLO26 ONNX 单帧动态过滤 + axial/non-axial 分组权重归一化 + 4-DoF gravity-preserving iSAM2 因子图；GEODE 3 seq 3D APE 20.27/51.64/70.70m & alt 1.80/1.53/1.38m；HK-MEMS 14 seq 2D APE 4.41–73.44m（mean 24.28m）& alt 4.35–21.98m；消融 w/o DF HK mean 516.12m、w/o AWN HT3 179.56m、w/o GP 6/17 发散；跨隧道 94.92%/94.71%；CPU 9.25/17.62ms；8 页/6 图/4 表，paper arXiv nonexclusive-distrib 1.0；官方 repo BSD-3-Clause commit 5914dfd8（root6+code/ 95 files/841,771B；2 ONNX 权重+4 PNG 排除）；S7/S5 隧道 LIO 定位 fallback watchlist）

更新：2026-12-19  
来源：arXiv **2612.26110v1**（提交 2026-12-16；cs.RO；comments **8 pages, 6 figures, 4 tables. Code: this https URL**；无 journal ref；HTML **4 表/6 图**（Tables I–IV；Figures 1–6）；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**）；2 作者 Danshu Yan、Zhiguo Zhao（College of Automotive and Energy Engineering, Tongji University, Shanghai 201804, China；emails 2311386@tongji.edu.cn、zhiguozhao@tongji.edu.cn，通讯 Zhiguo Zhao）；官方 repo **https://github.com/yandanshu/AA-LIO** **BSD-3-Clause** commit **5914dfd8c0bd43983e877b4b1011241948be8251**（16 commits；13 stars/3 forks；API 8,231KB；README HF models badge 未下载/未核验）；snapshot **root 6 + code/ 95 files/841,771B**（8 py/883 lines；56 C++/headers；9 YAML；排除 2 ONNX 权重 188,557B+6,256,598B 与 4 docs PNG 2,073,579B；无数据集/.git）。

结论先行：GNSS-denied 隧道 LIO 同时受高速、纵向几何退化、密集动态交通困扰。**AA-LIO** 基于 BIEVR-LIO/COIN-BIEVR bump-image 体素地图 + intensity，紧耦合因子图：① **在线隧道检测**：32×256 球面距离图（360°×[-30°,30°]；occupancy+log min range）→4 层 CNN+GAP+sigmoid→迟滞 τ_in=.7/τ_out=.3/Nc=10；② **局部圆弧轴**：近期轨迹求 slope plane，Huber-robust NLS 估计 `(φ,κ)`；③ **横截面动态过滤**：沿曲轴投到 128×256（0.1m）grid，YOLO26 ONNX 单帧分割滤动态车；④ **axial-aware 分组归一化**：静态残差分 axial/non-axial，总权重守恒归一化；⑤ **4-DoF gravity-preserving**：LiDAR GN 因子投影到 yaw+translation 4-DoF，iSAM2 抑制 roll/pitch 扰动与高度漂移。评测 GEODE 3 seq（VLP-16+MTi-30；3D APE/alt）与 HK-MEMS 14 seq（RoboSense M1+MTi-30；2D APE/alt），9 baselines。结果（论文 HTML v1，**未实测**）：**Table I GEODE** AA-LIO 01 **20.27/1.80**、02 **51.64/1.53**、03 **70.70/1.38**（均第一；较次优降 55.7–94.6%；mean 47.54m；BIEVR-LIO 01 503.89/20.48、02 736.00/14.56、03 fail）；**Table II HK-MEMS** AT1 25.55/11.05、CT1 36.10/-、CT2 64.01/19.52、CT3 12.54/10.72、ET1 33.30/21.98、ET2 18.93/19.34、ET3 73.44/14.09、ET4 14.31/6.54、HT1 15.65/21.49、HT2 18.07/-、HT3 8.85/4.35、WT1 4.88/-、WT2 4.41/10.79（14 seq 2D APE 最低，mean **24.28m**；alt 9/11 第一、2 第二——BIEVR-LIO AT1 2.90m/APE272.22m、DALI-SLAM CT2 7.91m/APE590.46m）。**消融**：w/o DF AT1 6024.27m/HK mean 516.12m；w/o AWN HT3 8.85→179.56m/HK 40.06m；w/o GP 6/17 发散/HK 5232.99m；完整版唯一 17/17 不发散。**跨隧道** 4 fold：检测 mean **94.92%**/F1 94.01%，动态分割 mean **94.71%**/F1 95.47%。**CPU**：GEODE **9.25ms**/frame、HK-MEMS **17.62ms**/frame（10Hz 100ms 内）。边界：无独立 Limitations 节；仅 GEODE/HK-MEMS；4-DoF gravity 假设；ONNX 权重排除、HF 未核验；无 ROS/GTSAM/ONNX/CPU build/数据集运行；**未实测**。**S7/S5 隧道 LiDAR-inertial 定位/动态过滤/高度保持 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **AA-LIO: Axis-Aware LiDAR-Inertial Odometry for Dynamic and Geometrically Degenerate Road Tunnels** |
| arXiv/状态 | **2612.26110v1**（2026-12-16；cs.RO；comments 8 pages/6 figures/4 tables + Code URL；无 journal ref；HTML **4 表/6 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Danshu Yan、Zhiguo Zhao — Tongji University, College of Automotive and Energy Engineering, Shanghai；emails 2311386@tongji.edu.cn/zhiguozhao@tongji.edu.cn（通讯 Zhiguo Zhao） |
| 项目/代码/许可 | 官方 repo **https://github.com/yandanshu/AA-LIO** **BSD-3-Clause** commit **5914dfd8c0bd43983e877b4b1011241948be8251**（16 commits/13 stars/3 forks/8,231KB）；README HF badge 未下载/未核验；snapshot root 6 + code/ 95 files/841,771B（排除 2 ONNX 权重+4 docs PNG）；paper arXiv nonexclusive-distrib 1.0；外部 GEODE/HK-MEMS/ROS Noetic/GTSAM/ONNX Runtime/PCL/OpenCV/Ceres/9 baselines 各自条款未下载 |
| 方法/评测 | 纯 CPU 紧耦合 LIO（32×256 CNN 隧道检测、2-DoF 圆弧轴、128×256 YOLO26 动态过滤、axial/non-axial 归一化、4-DoF gravity-preserving iSAM2）；GEODE 3+HK-MEMS 14 seq vs 9 baselines；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Tunnel detector**：32×256 range image（360°×[-30°,30°]；occupancy+log min range）4-layer CNN+GAP+sigmoid；迟滞 .7/.3/Nc10；训练方位/尺度增强。
- **Local circular-arc axis**：轨迹 slope plane + Huber-robust NLS `(φ,κ)`；墙体法向⊥轴切向。
- **Cross-section dynamic filtering**：128×256（0.1m）grid + YOLO26 ONNX 单帧滤动态。
- **Axial-aware grouped normalization**：axial/non-axial 残差分组、总权重守恒归一化。
- **4-DoF gravity-preserving tightly-coupled**：yaw+translation 4-DoF 投影，iSAM2。
- **Table I GEODE**：AA-LIO 01 20.27/1.80、02 51.64/1.53、03 70.70/1.38；mean 47.54m。
- **Table II HK-MEMS**：2D APE 4.41–73.44m（mean 24.28m），alt 4.35–21.98m；9/11 alt 第一、2 第二。
- **Ablation**：w/o DF HK mean 516.12m（AT1 6024.27m）；w/o AWN HT3 179.56m（HK mean 40.06m）；w/o GP 6/17 发散（HK mean 5232.99m）。
- **Cross-tunnel**：检测 94.92%/F1 94.01%；分割 mIoU 94.71%/F1 95.47%。
- **CPU runtime**：GEODE 9.25ms/frame；HK-MEMS 17.62ms/frame。
- **边界**：无独立 Limitations 节；仅两隧道数据集；4-DoF gravity 假设；ONNX 权重排除；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo `yandanshu/AA-LIO` BSD-3-Clause commit 5914dfd8c0bd43983e877b4b1011241948be8251；snapshot root 6 + code/ 95 files/841,771B（8 py/883 lines；56 C++/headers；9 YAML）；排除 2 ONNX 权重 188,557B+6,256,598B 与 4 docs PNG 2,073,579B；无数据集/.git。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；repo **BSD-3-Clause**（LICENSE 1,624B）；ONNX 权重排除、HF 未核验；外部 GEODE/HK-MEMS/ROS/GTSAM/ONNX Runtime/PCL/OpenCV/Ceres/9 baselines 各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：8/8 Python AST OK；9 YAML 解析（params keys preprocess/map/intensity/registration/imu/backend/tunnel/debug/max_num_threads；8 sensor configs topics/calibration/lidar/intensity）；56 C++/headers 18,675 行；CMakeLists/package.xml 存在；local numpy/yaml 有，ROS/GTSAM/PCL/OpenCV/ONNX Runtime/Ceres/torch/ultralytics 缺；无 build/ROS/ONNX/GPU/GEODE/HK-MEMS/CARLA 运行；无 caches；`test_aa_lio_contract.py` 通过。
4. **边界**：隧道 GNSS-denied LIO 研究；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：GNSS-denied 隧道 LiDAR-inertial odometry、在线隧道检测、局部圆弧轴、横截面动态过滤、axial-aware 归一化、4-DoF gravity-preserving iSAM2 和 CPU 实时性 watchlist；不是部署策略/教师。**
- 可借鉴：距离图 CNN 隧道检测+迟滞；轨迹 slope plane 得 2-DoF 圆弧轴；横截面栅格单帧动态过滤；axial/non-axial 归一化保稀疏纵向约束；LiDAR 因子 4-DoF 投影保 roll/pitch；CPU 9.25/17.62ms；跨隧道 94.92%/94.71% 与消融。
- 不可直接用于 S7/S5：仅 GEODE/HK-MEMS 隧道数据集，无 CARLA/城市/施工区/闭环控制；需 ROS Noetic+C++20/GTSAM/ONNX Runtime/PCL/OpenCV 与数据集；ONNX 权重不在 snapshot、HF 未核验；4-DoF 依赖 gravity 假设；无固定 rig 6V+5 radar/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_aa_lio_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/ROS/权重/数据/CARLA）：
- snapshot **root 6**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`）+ **`code/` 95 files/841,771B**；无 `__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、代码审计、未实测、S7/S5 路线断言通过。
