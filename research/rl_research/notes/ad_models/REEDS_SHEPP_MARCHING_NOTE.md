# Kinematically Constrained Marching for Optimal Reeds–Shepp Nonholonomic Path Planning on 2-D Cartesian Grids（arXiv 2612.07939v1；IEEE T-RO vol.42 pp.2215–2230 2026；KU Leuven/Flanders Make；Ibrahim Ibrahim/Wilm Decré/Jan Swevers；visibility-based kinematically-constrained marching：连续解析 Reeds–Shepp 距离函数 + reachable/unreachable regions + pivots + GD turning-angle 优化 + 连续几何碰撞检查；one-to-all 距离场/one-to-one 路径；Waffle 551×771 Exp A–D 33/50/65/195 paths 最短距离/lower roughness vs Smac/Hybrid A*；RRT*/RRTConnect 对比 100% success/0.424ms；README geometric version 0 collision paths vs paper 1,439,134；HTML 4 编号表/13 图，paper arXiv nonexclusive-distrib 1.0；官方 repo IbrahimSquared/reeds-shepp-marching Apache-2.0 LICENSE 11,357B commit b77004f226f932bc4dc4f0b6868da5a49e602735；snapshot root 6 + code/ 86 files/8,569,392B；11 Python AST/10 JSON/3 CSV OK；CMake 构建因缺 Boost/SFML 阻塞；S7/S5 nonholonomic path-planning watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.07939v1**（cs.RO；提交 2026-12-04；comments **16 pages, 13 figures, 4 tables. Accepted author manuscript**；journal ref **IEEE Transactions on Robotics, vol. 42, pp. 2215-2230, 2026**；DOI **10.1109/TRO.2026.3695992**；HTML **4 编号表/13 图**（Tables I–IV；Figures 1–13）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**（HTML 页脚 arXiv.org perpetual non-exclusive license））；3 作者 Ibrahim Ibrahim、Wilm Decré、Jan Swevers（MECO Research Team, KU Leuven + Flanders Make@KU Leuven；emails 打印；Ibrahim Ibrahim 通讯）；官方 repo **`https://github.com/IbrahimSquared/reeds-shepp-marching`**（**Apache-2.0** LICENSE 11,357B；main commit **`b77004f226f932bc4dc4f0b6868da5a49e602735`**，2026-12-11T20:57:05Z；created 2025-12-12T09:51:04Z；pushed 2026-12-11T20:57:15Z；API 7,781KB；5 stars/1 fork/0 open issues；15 commits）；tree **141 entries/113 blobs/11,445,066B**（20 .cpp；23 .hpp incl vendored nlohmann/json.hpp；11 Python/2,710 lines；10 JSON；3 CSV；4 MD；5 TXT；CI build.yml；CITATION.cff；Dockerfile；package.xml；config；GUI HTML/CSS/JS；26 PNG+1 JPEG）；**curated snapshot root 6 + `code/` 86 files/8,569,392B**（排除 27 images 2,875,674B；无 weights/datasets；**未实测**）。

结论先行：论文在 2D Cartesian occupancy grid 上为 car-like Reeds–Shepp 非完整车辆计算 **one-to-all 距离场**（到各目标位置的路径长度，终止朝向自由）及 **one-to-one** 固定起终配置路径；不离散朝向轴，而是用 **visibility-based marching**、连续解析 Reeds–Shepp turning distance functions、reachable/unreachable region 判定、pivots 处的 turning-angle 梯度优化（k=5，tol 1e-1 px/deg）与连续几何碰撞检查（当前 repo 几何实现）；路径为 Reeds–Shepp primitive 序列并可 JSON 导出；当前 repo 相对论文实现新增 geometric collision checking 与浏览器 GUI（原论文实现位于 `paper-version` tag，未下载/未审计）。结果（论文 HTML v1，**未实测**）：**Table I** Waffle 551×771（424,821 pixels）Exp A–D（33/50/65/195 paths）Proposed 平均距离最短、roughness 最低（Exp D avg **18.708** vs Smac 19.126/Hybrid A* 19.081；total 3647.991 vs 3729.524/3720.872；roughness **21.057** vs 36.030/57.654；Exp A avg 24.797 vs 25.198/25.377）；**Table II** Goal reach **10/10** vs RRT* 2/10、RRTConnect 7/10；Success **100%** vs 20%/70%；mean time **0.424 ms** vs 100.343/36.570 ms；mean gap **0.0%** vs 7.86%/42.95%；**Table III** Smac primitive generation 66.175–246.703 s（diff）/66.391–244.879 s（ackermann）；**Table IV** 查询 mean 270.9/140.4/214.4 µs vs Smac 31,762.4/14,801.4/133,156.6 / Hybrid A* 32,984.9/16,615.7/112,637.6（Benchmark/Lommel/Lab）；README current geometric version vs paper implementation：marching 2.958 vs 3.889 s、init+march 3.128 vs 9.922 s、peak memory 36.6 vs 139.6 MiB、0 vs 1,439,134 collision paths、Laplacian 0.01365 vs 0.02564、gear changes 73,227 vs 927,916、3,932,064 free cells 全部到达；900 fixed queries **900/900 valid** vs Smac Hybrid A* 428/900、Smac State Lattice 443/900（median length 188.70 vs 192.61/195.48；cusps 0.594 vs 0.675/0.741；roughness 0.171 vs 2.803/0.603）。**CPU-only 审计（2026-12-19）**：11/11 Python AST OK（2,710 lines）；10/10 JSON；3/3 CSV（cases 900 rows/11 cols；results 8,100 rows/50 cols；batch_timings 810 rows/18 cols）；`cmake -S . -B build -DCMAKE_BUILD_TYPE=Release`（g++ 14.2.0/CMake 3.31.6）因 **find_package(Boost REQUIRED) 缺 Boost_INCLUDE_DIR** 失败，且无 `/usr/include/SFML/Graphics.hpp`、`pkg-config sfml-graphics`；未装包/未构建 C++/GUI/benchmark；本地 Python numpy/PIL/matplotlib/rtree/flask import OK；无 GPU/CUDA/CARLA / 权重/数据下载；无 caches。局限：one-to-one 路径计算慢于成熟优化方法；对 occupancy-grid 噪声及退化几何（小/高曲率障碍、转弯半径接近障碍特征）敏感；圆形碰撞包络对细长/矩形机器人窄通道保守；未集成车辆动力学/安全约束；论文结果基于原 paper implementation，当前 repo 为几何扩展；**S7/S5 nonholonomic path-planning watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Kinematically Constrained Marching for Optimal Reeds–Shepp Nonholonomic Path Planning on 2-D Cartesian Grids** |
| arXiv/状态 | **2612.07939v1**（cs.RO；2026-12-04；comments 16 pages/13 figures/4 tables accepted author manuscript；journal **IEEE T-RO vol.42 pp.2215–2230 2026**；DOI 10.1109/TRO.2026.3695992；HTML 4 编号表/13 图；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Ibrahim Ibrahim、Wilm Decré、Jan Swevers；KU Leuven MECO + Flanders Make@KU Leuven；Ibrahim Ibrahim 通讯；emails 打印 |
| 项目/代码/许可 | 官方 repo **IbrahimSquared/reeds-shepp-marching** **Apache-2.0** LICENSE 11,357B commit `b77004f226f932bc4dc4f0b6868da5a49e602735`（15 commits/5 stars/1 fork；paper-version tag 未审计）；snapshot root 6 + code/ 86 files/8,569,392B |
| 方法/结果 | visibility-based marching + analytic Reeds–Shepp distance + pivots + continuous collision checking + GUI；Table I shortest/lowest roughness vs Smac/Hybrid A*；RRT*/RRTConnect 100% vs 20%/70%；query 270.9µs vs 31,762µs；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **Method**：2D Cartesian occupancy grid 上的 Reeds–Shepp 非完整车（前进/后退、最小转弯半径）；one-to-all 距离场/one-to-one 路径；连续朝向解析处理；visibility threshold 0.5；reachable/unreachable regions；pivots + 连续解析 turning distance + GD（k=5/tol 1e-1）；continuous geometric collision checking（current repo）；JSON 导出；C++20/CMake/Boost/SFML + Flask GUI。
- **Results**：Waffle 551×771 Exp A–D：Proposed 最短总距离（Exp D 3647.991 vs 3729.524/3720.872）且 roughness 最低（21.057 vs 36.030/57.654）；RRT*/RRTConnect 10/10、100%、0.424 ms、0% gap vs 2/10、20%、100.343 ms、7.86% 与 7/10、70%、36.570 ms、42.95%；query mean 270.9/140.4/214.4 µs。README geometric vs paper implementation + 900-query comparison。
- **局限**：one-to-one 较慢；噪声/退化几何敏感；圆形包络保守；未集成车辆动力学/安全约束；paper-version tag 与当前几何扩展不同；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo **IbrahimSquared/reeds-shepp-marching** verified（Apache-2.0 LICENSE 11,357B；main commit b77004f226f932bc4dc4f0b6868da5a49e602735；15 commits；tree 141 entries/113 blobs/11,445,066B；curated snapshot root 6 + code/ **86 files/8,569,392B**，排除 27 images 2,875,674B；无权重/datasets）。
2. **CPU-only 审计（2026-12-19）**：11/11 Python AST OK（2,710 lines）；10/10 JSON；3/3 CSV（900/8,100/810 rows）；CMake configure 失败（缺 Boost_INCLUDE_DIR；SFML 也缺）；未装包/未编译；本地 Python deps import OK；未跑 GPU/CUDA/CARLA；无数据/权重下载；无 caches；`test_reeds_shepp_marching_contract.py` 通过。
3. **许可**：paper arXiv nonexclusive-distrib 1.0；repo **Apache-2.0**；vendored nlohmann/json.hpp MIT；Boost/SFML/Python deps 外部条款；IEEE 正式版 publisher terms。
4. **边界**：离线 2D occupancy grid 路径规划；非 AD policy/planner stack；无 CARLA0.9.15/0.9.16 B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：nonholonomic Reeds–Shepp 2D occupancy-grid path-planning 参考 watchlist；不是策略/教师。**
- 可借鉴：visibility-based marching + pivot；连续朝向/解析距离函数；one-to-all 共享距离场；continuous collision checking；JSON API/GUI；Smac/Hybrid A*/RRT* 基准与 benchmark 数据；C++20 工程结构。
- 不可直接用于 S7/S5：离线 2D 栅格路径规划，非道路驾驶策略/CARLA 闭环；无车辆动力学/安全约束；噪声/退化几何敏感；圆形包络保守；C++ build 本地缺 Boost/SFML；无 CARLA/fixed-rig/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_reeds_shepp_marching_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6 + `code/` 86 files/8,569,392B**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`；排除 27 images 2,875,674B；无权重/数据集/缓存）。
- 关键事实、Tables I–IV、repo Apache-2.0/commit/文件数、11 AST/10 JSON/3 CSV、CMake Boost 缺失败、未实测、路线断言通过。
