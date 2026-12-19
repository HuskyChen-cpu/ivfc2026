# Incomplete-Map Navigation LVLM / When Maps Are Incomplete: Evaluating Vision-Language-Guided Navigation Against Nav2（arXiv 2612.29172v1；Mississippi State University/University of Alabama；ICMLA 2026；Isaac Sim + ROS2/Nav2 共享栈；office/maze/warehouse 配对 true/test 地图；Nav2 baseline vs double-LVLM（global+local GPT-5.4）vs single-global LVLM；每方法每环境 5 trials；Table I 结果：Office Nav2 100% vs Single 60%/Double 40%；Maze Single 100% vs Double 40%/Nav2 20%；Warehouse Double 20%/others 0%；官方 repo `bfitz-research/incomplete-map-navigation-lvlm` BSD-3-Clause commit 3524b68b，curated snapshot root 6 + code/ 72 files/395,407B（15 Python/5,433 lines）；6 页/8 图/1 表，paper arXiv nonexclusive-distrib 1.0；S7/S5 VLM 高层路线重解释 + Nav2 几何执行分离 watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.29172v1**（提交 2026-10-08；cs.RO 主类+cs.AI+cs.ML；comments **6 pages, 8 figures, 1 table. Accepted and presented at the 25th IEEE International Conference on Machine Learning and Applications (ICMLA 2026), Rochester, MI, October 5-7, 2026. Code and simulation assets: this https URL**；无 journal ref；HTML **8 图/1 表**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；3 作者 Brian Fitzpatrick（Mississippi State University, Mechanical Engineering；bnf159@msstate.edu）、Noorbakhsh Amiri Golilarz（The University of Alabama, Computer Science；namirigolilarz@ua.edu）、Soroush Korivand（Mississippi State University, Mechanical Engineering；skorivand@me.msstate.edu）；官方 repo **`https://github.com/bfitz-research/incomplete-map-navigation-lvlm`**（**BSD-3-Clause**，LICENSE 1,501B；main commit **`3524b68b83a4031f5fcd016995c6003417cb1292`**，2026-07-17T20:08:32Z；created 2026-03-23；pushed 2026-07-17；API 3935KB；0 stars/0 forks；8 commits；0 open issues）；tree **72 blobs/395,407B**；**curated snapshot root 6 + `code/` 72 files/395,407B**（15 Python/5,433 lines；8 YAML；7 Markdown；6 PNG 地图；3 prompt TXT；2 shell；1 RViz；LICENSE；29 `.gitkeep`）；排除仅 `.git` metadata；repo **无 VLM 权重/checkpoint/数据集/API key**；README 测试环境 Ubuntu 24 + ROS 2 Jazzy + NVIDIA Isaac Sim 5.1.0；脚本通过 `OPENAI_API_KEY` 调 OpenAI API，默认模型 `gpt-5.4`；**未实测**。

结论先行：论文在 Isaac Sim 中做**不完整先验地图下的室内移动机器人导航**受控评测。平台：Clearpath **Ridgeback R100** 全向底盘（所有试验用差速运动模型、planar D6 joint）+ 前装 **Franka Research 3** 机械臂 + 双 ZED 相机。所有方法共享 **ROS 2/Nav2** 栈：**AMCL** 定位、**NavFn** 全局规划、**MPPI** 局部控制、前向 2D LiDAR 更新 local/global costmap。三个 Isaac Sim 环境各有一对 **complete true map**（仅用于 oracle 路径与事后分析）与 **incomplete test map**（所有试验实际使用）：**office**（3 个沙发障碍从 test map 省略，其中一个挡住看似可通的 lobby-to-hallway 路线；goal (-15.75, 21.0)）、**simple maze**（省略一堵墙使 test map 显示短直通路径；goal (2.5, 14.0)）、**shelved warehouse**（多条下层货架通道在 test map 看似可通但实际堵塞；goal (21.0, 1.2)）。三种方法：① **Nav2 baseline**：test map + LiDAR costmap + 单 map-frame NavigateToPose goal，仅靠 costmap 更新/几何重规划/局部避障，无 RGB/VLM；② **Double-VLM**：两个 **GPT-5.4** 模块（OpenAI API）——global VLM 从 goal/robot state/prior plan/RGB/blocked-region memory/overlay 决定 maintain/revise/avoid 路线，local VLM 选择 monitor subgoal / 新矩形 image-space subgoal region / 请求 global replan；选中像素先用当前 costmap 确定性检查安全，合法则转 map-frame NavigateToPose 给 Nav2；③ **Single-Global VLM**：单个 **GPT-5.4** 模块读 global overlay/RGB/runtime state/waypoint queue/rejection memory，输出约束 JSON 动作 `keep_plan`/`replace_plan`/`ratify_goal_reached`；`replace_plan` 生成有序 image-space waypoint pixels→map-frame 坐标、可行性检查后依次提交 Nav2；周期性及空队列/停滞/失败时重规划；Nav2 仍负责定位/costmap/执行。每方法每环境 **5 trials**（共 45）；成功=无碰撞/超时/执行失败到达 goal（VLM 方法还需 ratify goal）；timeout 为约 2 分钟振荡/停滞/无进展（若仍在进展则继续）；指标 success/timeout/collision、T_goal、执行路径长度（仅成功）、oracle 路径偏差 mean/max。结果（论文 HTML v1，**未实测**）：Table I：**Office** Nav2 **5/5 (100%)** vs Single-Global VLM **3/5 (60%)** vs Double-VLM **2/5 (40%)**；**Maze** Single-Global VLM **5/5 (100%)** vs Double-VLM **2/5 (40%)** vs Nav2 **1/5 (20%)**；**Warehouse** Double-VLM **1/5 (20%)** vs Nav2 **0/5**、Single-Global **0/5**（Nav2/Double/Single 全部 timeout 数见 Table I：office 0/3/2、maze 3/3/0、warehouse 5/4/5；Nav2 maze 1 collision，其余 0）。具体数值：Office Nav2 8:02.8 [7:54.9–8:36.6]、62.98 m [62.66–64.27]、dev 2.22/10.62 m；Double 23:13.3、98.63 m、5.77/11.50 m；Single 16:30.4、82.93 m、2.48/10.64 m。Maze Single **5:01.6 [4:25.4–7:54.3]、39.45 m [35.27–54.06]、dev 0.56/1.90 m**；Double 17:33.8、55.28 m、1.33/2.85 m；Nav2 8:54.7 (n=1)、43.41 m (n=1)、4.25/5.36 m。Warehouse Double 46:18.3 (n=1)、272.26 m (n=1)、9.40/17.79 m；Nav2 0/5 dev 7.96/10.39 m；Single 0/5 dev 6.46/10.42 m。结论：隐藏障碍若早发现且有余量，Nav2 足够（office 100%）；一旦 test map 让机器人承诺进入受限无效路线，几何重规划不可靠（maze/warehouse）；VLM 擅长**高层路线重解释/识别阻断路径**（Single-Global maze 100% 且最短路/最低偏差），但仍依赖**可行 subgoal/waypoint 落地、局部执行与路线承诺稳定性**（Double-VLM 能识别阻断但局部执行失败；warehouse 仅 Double 1/5 且路径极长）。局限：仅 3 个室内仿真环境、每方法每环境 n=5；依赖闭源 OpenAI GPT-5.4 API/API key/延迟；无实机；无 CARLA/AD/fixed-rig6V/S5/LEAD；本地缺 rclpy/isaacsim，未跑 ROS2/Isaac Sim/OpenAI API；**未实测**。**S7/S5 VLM 高层路线重解释 + Nav2 几何执行分离/不完整地图评测 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **When Maps Are Incomplete: Evaluating Vision-Language-Guided Navigation Against Nav2** |
| arXiv/状态 | **2612.29172v1**（2026-10-08；cs.RO+cs.AI+cs.ML；ICMLA 2026 accepted/presented；无 journal ref；HTML 8 图/1 表；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Brian Fitzpatrick（Mississippi State University ME）、Noorbakhsh Amiri Golilarz（University of Alabama CS）、Soroush Korivand（Mississippi State University ME）；HTML 打印邮箱 |
| 项目/代码/许可 | 官方 repo **bfitz-research/incomplete-map-navigation-lvlm** **BSD-3-Clause**（LICENSE 1,501B），commit **3524b68b83a4031f5fcd016995c6003417cb1292**（8 commits/0 stars/0 forks/API 3935KB）；snapshot root 6 + code/ 72 files/395,407B；无 VLM 权重/数据集/API key |
| 方法/评测 | Isaac Sim + ROS2/Nav2（AMCL/NavFn/MPPI/2D LiDAR costmap）；office/maze/warehouse 配对 true/test map；Nav2 vs Double-VLM（GPT-5.4）vs Single-Global VLM；5 trials/method/env；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Stack**：Ridgeback R100 + Franka Research 3 + dual ZED；差速运动模型；AMCL/NavFn/MPPI + LiDAR-informed costmaps；三环境 true/test maps（0.05 m 分辨率），goals (-15.75,21.0)/(2.5,14.0)/(21.0,1.2)。
- **Methods**：Nav2 baseline；Double-VLM（global+local GPT-5.4，image-space region→costmap-safe pixel→NavigateToPose）；Single-Global VLM（GPT-5.4 JSON `keep_plan`/`replace_plan`/`ratify_goal_reached`，waypoint pixel→map-frame 顺序 Nav2 goals）。
- **Results**：Office Nav2 100%、Single 60%、Double 40%；Maze Single **100%**（5:01.6/39.45m/dev 0.56m）、Double 40%、Nav2 20%；Warehouse Double 20%、Nav2/Single 0%；Table I 完整数值见 `FACTS.json`/`SOURCE.md`。
- **局限**：3 室内环境×5 trials；GPT-5.4 API 闭源依赖；无实机；无 CARLA/AD；本地无 rclpy/isaacsim；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：官方 repo **bfitz-research/incomplete-map-navigation-lvlm** verified（BSD-3-Clause LICENSE 1,501B；commit 3524b68b83a4031f5fcd016995c6003417cb1292；8 commits；tree 72 blobs/395,407B；snapshot root 6 + code/ 72 files/395,407B = 15 Python/5,433 lines、8 YAML、7 MD、6 PNG 地图、3 prompt TXT、2 shell、1 RViz、29 .gitkeep；仅 .git metadata 未纳入；无权重/数据集/API key）。
2. **CPU-only 审计（2026-12-19）**：15/15 Python AST OK；8/8 YAML parsed；2/2 shell bash -n OK；`make_overlay.py`/`make_multi_overlay.py --help` OK；`common.py` import + synthetic mask/nearest/euclidean/yaw smoke OK；本地 numpy/yaml/PIL/cv2/matplotlib/openai/requests 有，**rclpy/nav2_simple_commander/isaacsim 缺**；未跑 ROS2/Nav2/Isaac Sim/LVLM loops/OpenAI API/GPU/CARLA；无 caches；`test_incomplete_map_nav_contract.py` 通过。
3. **许可**：paper **arXiv nonexclusive-distrib 1.0**；repo **BSD-3-Clause**；外部 ROS2/Nav2/Isaac Sim/OpenAI API/平台模型各自条款未下载。
4. **边界**：仅室内移动机器人不完整地图导航评测；非 AD/CARLA；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：VLM 高层路线重解释 + Nav2 几何执行分离/不完整地图评测 watchlist；不是策略/教师。**
- 可借鉴：共享确定性底层（AMCL/NavFn/MPPI/costmap）隔离 VLM 高层路线推理贡献；VLM 输出 image-space region/waypoint 经 costmap 安全校验后再落地；paired true/test map + oracle path/deviation/success/timeout/collision 指标；失败模式（早发现可恢复 vs 承诺阻断路线后失败、局部执行/落地/route commitment 限制）；VLM 与几何 planner 分工结论。
- 不可直接用于 S7/S5：仅 3 个室内 Isaac Sim 场景×5 trials；依赖 OpenAI GPT-5.4 API/API key；无实机；无驾驶/车辆/道路/ CARLA/fixed-rig6V/S5/LEAD；无 VLM 权重/数据集；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_incomplete_map_nav_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 6 + `code/` 72 files/395,407B**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`、`commits.txt`、`cpu_check_output.txt`）；无 weights/datasets/API keys；无 caches。
- 关键事实、Table I、repo BSD-3-Clause/commit/文件数、15/15 AST、YAML/shell/纯 Python smoke、未实测、路线断言通过。
