# OpenCDA-MARL：面向协同自主交叉口管理的 CARLA+SUMO 多智能体 RL 基准环境（RA-L 2026；public repo v2.2.1，代码级/CPU 检查；Apache-2.0 自有代码 + UCLA 学术核心限制；CARLA MARL 环境 watchlist）

更新：2026-12-16  
来源：arXiv **2612.11749v1**（2026-10-30；8 页/4 图/3 表；cs.LG 主类/cs.MA/cs.RO；paper **arXiv nonexclusive-distrib 1.0** + IEEE personal-use notice；**IEEE Robotics and Automation Letters (RA-L) vol.11 no.4 pp.4291–4298, April 2026, DOI 10.1109/LRA.2026.3664656, accepted 2026-01-26**；University of Arizona ECE：Lihao Guo、Louis Liu、Jiahao Tang、Bo Liu、Siyang Cao*）；公开 repo **`radar-lab/OpenCDA-MARL`** commit **`4304580415eaab40fb54500686f98a26f2a87884`**（v2.2.1，2026-10-28/29）；**自有代码 Apache-2.0，vendored OpenCDA core 为 UCLA Academic Software License（仅学术/非营利、禁止进一步转让）**，CARLA 代码 MIT、地图/资产 CC-BY；snapshot 做 CPU 静态/纯 Python 合约检查，无 CARLA/SUMO/GPU/torch 运行，结果均论文报告（**未实测**）。  
结论先行：OpenCDA-MARL 是 **CARLA + SUMO 协同驾驶自动化（CDA）/自主交叉口管理（AIM）多智能体 RL 基准平台**（扩展 OpenCDA），不是 S7 fixed-rig 6V 端到端规划器或 S5 work-zone 环境。论文核心：① **43 维 TTC 增强观测** = 8 维自车特征（rel_x、rel_y、speed、heading_angle、dist_to_intersection、dist_to_front_vehicle、lane_position、waypoint_buffer）+ 5 辆近邻车 ×7 特征（rel_x、rel_y、rel_vx、rel_vy、heading_diff、distance、ttc；恒速 TTC、碰撞半径 4.0 m、max_ttc 10 s；RAL `td3_43d` 配置检测半径 30 m/5 车/max_relative_velocity 40 m/s）；② **cooperative yielding reward**（近邻冲突风险下减速让行奖励；代码 `dense_intersection_v1` 参数 yielding_ttc_threshold 3.0 s/yielding_speed_drop 5.0 km/h/yielding_bonus 0.5，RAL-era 配置用 `simple_progress_v1`）；③ **LSTM 多智能体上下文编码器**（按距离排序邻居序列）；CTDE MARL 基线 **MATD3（8D/43D）、MADQN、MAPPO、MASAC** + rule-based/behavior/vanilla 基线；场景为无信号四岔路口（自定义 `intersection_local_xodr`/`intersection.xodr`），100/200/300 vph 车流（300 vph 时 80–120 辆车、距中心 56 m 生成、目标速度 35–50 km/h ±20%）、5 种车型、**dt=0.05 s（20 Hz）、max_steps=2400（120 s）**、500 episodes。Table III 结果（Success%/Collision%/Throughput veh/h，100/200/300 vph）：MADQN 90.0/10.0/1130、67.5/32.5/1635、63.3/36.7/2400；MAPPO 80.0/20.0/980、65.0/35.0/1589、63.3/36.7/2349；MASAC 100.0/0.0/1259、67.5/32.5/1677、**75.0/25.0/2847**；MATD3 8D 100.0/0.0/1260、70.0/30.0/1739、71.7/28.3/2721；MATD3 43D 100.0/0.0/1260、70.0/30.0/1739、71.7/28.3/2723；Rule-based 90.0/10.0/1128、72.5/27.5/1795、55.8/44.2/2031；Behavior 80.0/20.0/976、65.0/35.0/1599、66.7/33.3/2472。300 vph 时 MASAC 最佳（75% 成功、25% 碰撞、2847 veh/h，吞吐较 rule-based +40.2%）；MATD3-43D 相对 MADQN 8D 提升 13%，但 MASAC 8D 比 MATD3-43D 高 4.6%；300 vph MARL 碰撞率仍有 25–36.7%。代码级检查（commit v2.2.1）：snapshot 440 个 Python 文件/86,782 行全部 AST 通过；52 个 bundled config YAML 解析通过；纯 Python `action_space.py` 合约测试通过（speed_only、path_speed learned/rule_based/decision zone、非法配置抛 ValueError、baseline 默认注入 speed_only）；docs 记录 CARLA **0.9.16 Linux cp310（Ubuntu 24.04）training-validated**、0.9.15 Linux fallback wheel 存在未接线、0.10.0 experimental import-only；repo 还含 SUMO 后端（无需 CARLA）、PCMA 多目标学习者 PCMAPPO/PCMASAC/PCMATD3、PettingZoo 接口、插件机制、web monitor；snapshot 排除且未下载 `.pth` 捆绑权重（tree 列 7 个 RAL checkpoints/22.03 MB）、`*.whl`（CARLA wheels 6 个/82.56 MB）、map/fbx 资产；无 `.pth/.whl/.fbx` 进入快照。边界：策略观测是低维 state/V2X（默认 perception/localization activate:false、V2X off），无 camera/LiDAR/radar；动作是 1D 目标速度（连续 [10,65] km/h，MASAC [0,65]，DQN 离散 [15,30,45,60]；v2.2.1 另有 4 语义路径动作 +速度），不是 6×2 waypoint/steering-throttle；非 B2D 220/0.0.4、Longest6、S7 fixed-rig 传感器、S5 施工区；完整 repo/CARLA 系统受 UCLA 学术许可限制不可进商业提交（public PyPI wheel 去掉 UCLA 路径、仅 SUMO）。论文局限：单一交叉口、理想通信、sim-to-real gap、混合自治与大规模城市协同未解；未来多交叉口/传感器噪声/V2X 延迟/HIL。**S7/S5 CARLA+SUMO 协同交叉口 MARL 环境/benchmark watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **OpenCDA-MARL: A Unified Benchmarking Framework for Cooperative Autonomous Intersection Management with Multi-Agent Reinforcement Learning** |
|  arXiv/状态 | **2612.11749v1**（2026-10-30；8页/4图/3表；cs.LG 主类/cs.MA/cs.RO；arXiv nonexclusive-distrib 1.0；**IEEE RA-L vol.11 no.4 pp.4291–4298, April 2026, DOI 10.1109/LRA.2026.3664656, accepted 2026-01-26**） |
| 作者/单位 | Lihao Guo、Louis Liu、Jiahao Tang、Bo Liu、Siyang Cao*（University of Arizona, ECE） |
| 代码/仓库 | 公开 repo **`radar-lab/OpenCDA-MARL`** commit **`4304580415eaab40fb54500686f98a26f2a87884`**（v2.2.1，2026-10-28/29）；snapshot 为稀疏 `code/` 检出（440 Python/86,782 行、52 YAML、docs/tests/scripts/配置/许可证）；排除未下载 wheels/assets/checkpoints |
| 许可 | **OpenCDA-MARL 自有代码 Apache-2.0**（root `LICENSE`/`NOTICE`）；**vendored OpenCDA core 及其衍生文件 UCLA Academic Software License（仅学术/非营利，禁止进一步转让，商业需联系 UCLA）**；CARLA 代码 MIT；CARLA map/assets CC-BY；public wheel 去掉 UCLA 路径（Apache-2.0 AND MIT，仅 SUMO） |
| 依赖 | Python>=3.10；numpy/torch/loguru/omegaconf/pyyaml/h5py/lxml/eclipse-sumo；可选 `[carla]` networkx/scipy/shapely/matplotlib/opencv-python/open3d；`carla` Python API 由本地 CARLA 发行版提供（repo 含 0.9.15/0.9.16/0.10.0 wheel 未下载）；CARLA server 不在包内（`--carla-bin` 或 Docker）；无本地 CARLA/SUMO/GPU/torch 运行 |

---

## 2. 方法/结果（论文，未实测）

- **环境/方法**：论文 CARLA 0.9.x + OpenCDA 扩展；附件 MARL Adapter Interface、MARL scenario/environment managers、观测/动作空间、基线 agents（rule-based/behavior/vanilla）、CTDE MARL 算法（MATD3/MADQN/MAPPO/MASAC）、LSTM 多智能体上下文编码器（距离排序邻居序列）、TTC 增强 43D 观测（8D 自车 + 5×7 近邻，含恒速 TTC）、cooperative yielding reward。
- **代码级发现（v2.2.1 repo）**：
  - 观测/配置：`td3_43d.yaml` state_dim 43、action_dim 1、nearby max_vehicles 5、features_per_vehicle 7、include_ttc true、detection_radius 30.0 m、max_relative_velocity 40 m/s、max_ttc 10 s；`nearby.py`/`world_snapshot.py` TTC collision_radius 4.0 m、默认 max_ttc 10 s、默认 detection radius 50 m；8D 简化状态（rel_x/rel_y/speed/heading_angle/dist_to_intersection/dist_to_front_vehicle/lane_position/waypoint_buffer）。
  - 动作：`action_space` 模式 `speed_only`（默认）或 `path_speed`（4 语义路径动作 left/straight/right/keep + speed，可选 decision zone approach 30 m）；TD3/MAPPO 连续速度 [10,65] km/h；MASAC [0,65] 用于完全让行；DQN `speed_actions: [15,30,45,60]`；**无 steering/throttle 直接输出、无 6×2 waypoint**。
  - 环境/时序：`marl/default.yaml` `world.fixed_delta_seconds=0.05`（20 Hz）、`sync_mode=true`；`marl/intersection/base.yaml` `max_steps=2400`、`max_episodes=500`、地图 `intersection_local_xodr`、5 车型、flows 300 vph（4 方向、3 车道）；默认 `perception.activate=false`、`localization.activate=false`（ground truth）、`v2x.enabled=false`（MARL 场景不需要 platooning V2X）。
  - 奖励/算法：`api/rewards.py` 内置 profile `simple_progress_v1`（collision -130/success +130/step -0.5/progress）、`dense_intersection_v1`（含 yielding learn：yielding_bonus 0.5、threshold 3.0 s、speed_drop 5 km/h；clearance 0.3/speed bonus；collision -500/success 400）、`cooperative_intersection_v1`、`competitive_intersection_v1/v2`（v2 success +5000、collision -400/step -0.8；ttc/yielding/clearance 为 metric_only）；注册算法 `matd3`、`pcmatd3`、`masac`、`pcmasac`、`mappo`、`pcmappo`、`dqn`、`q_learning`（后加 PCMA 多目标学习者）；插件入口 `opencda_marl.plugins`；PettingZoo `ParallelEnv` 端口。
  - CARLA/SUMO：`docs/carla-version-support.md`：Linux baseline **CARLA 0.9.16 + cp310 wheel（Ubuntu 24.04）training-validated**（MASAC/PCMASAC/MAPPO/PCMAPPO 训练完成、world reload、checkpoint save/resume、并行）；Linux 0.9.15 cp310 fallback wheel 有但未接线；Windows 0.9.16 cp312 默认、0.9.15 cp312 兼容、0.10.0 cp312 experimental import-only（文档说不要宣称支持 0.10.0）；CARLA server 不在 repo；**SUMO backend 打包 eclipse-sumo，可无 CARLA 运行（约 10 ms/step，README）**；public wheel 仅 SUMO。
  - 打包/资产：repo tree 747 条目/637 blob；snapshot 排除并**未下载** `opencda_marl/_bundled/checkpoints/ral/*.pth`（7 个/22.03 MB，含 td3_43d_300vph、td3_8d_300vph_v3/v2、sac_300vph、mappo_300vph、mappo_065_300vph、dqn_300vph）、`dependencies/whl/carla-*.whl`（6 个/82.56 MB）、map/fbx 资产（约 32 MB）、docs images；snapshot 内 `.pth/.whl/.fbx` 计数 0。
- **结果表**：

| 结果（论文，未实测） | 数值（100 / 200 / 300 vph：Success% / Collision% / Throughput veh/h） | 说明 |
|---|---|---|
| MADQN 8D | 90.0/10.0/1130；67.5/32.5/1635；63.3/36.7/2400 | 离散速度 4 档 [15,30,45,60] km/h |
| MAPPO 8D | 80.0/20.0/980；65.0/35.0/1589；63.3/36.7/2349 | on-policy batch32，LSTM128 |
| MASAC 8D | **100.0/0.0/1259；67.5/32.5/1677；75.0/25.0/2847** | 300 vph 最佳；相对 rule-based 吞吐 +40.2%；min_action 0 支持完全让行 |
| MATD3 8D | 100.0/0.0/1260；70.0/30.0/1739；71.7/28.3/2721 | 简化 8D 状态 |
| MATD3 43D | 100.0/0.0/1260；70.0/30.0/1739；71.7/28.3/2723 | TTC 增强 43D 状态；相对 MADQN 8D 300 vph +13%，但低于 MASAC 8D 4.6% |
| Rule-based | 90.0/10.0/1128；72.5/27.5/1795；55.8/44.2/2031 | 非学习基线 |
| Behavior | 80.0/20.0/976；65.0/35.0/1599；66.7/33.3/2472 | 非学习基线 |

- **训练/评测配置**：所有 MARL 算法训练 500 episodes；预生成相同场景保证可复现；策略网络 MATD3-43D LSTM256 actor/critic [512,256]、actor LR1e-4/critic 1e-3/replay100k/batch256；MATD3-8D LSTM256；MADQN LSTM256；MAPPO LSTM128 [256,256] on-policy batch32；MASAC LSTM128 [256,256] LR3e-4/replay25k/batch256；CTDE 执行端仅本地观测 + 35 m V2X 共享信息。
- **局限**：单一无信号交叉口、理想通信；simulation-to-reality gap、混合自治、多交叉口/大规模城市协同未解；300 vph 碰撞率仍 25–36.7%；无真实传感器噪声/V2X 延迟/HIL 验证；代码/文档自述主要在定制地图上测试，不保证其他地图鲁棒性。

---

## 3. 代码级审计/许可/边界

1. **可用性/CPU检查**：commit `4304580415eaab40fb54500686f98a26f2a87884` v2.2.1；snapshot 代码级检出于 `repos/ad_models/opencda_marl/code/`；440 Python/86,782 行 AST 通过；52 bundled config YAML PyYAML 通过；纯 Python `action_space.py` 导入执行测试通过（speed_only/path_speed learned/rule_based+decision zone；缺 action_space、非法 mode、旧 intent_policy、vector interface 均 ValueError；baseline 默认注入 speed_only）；LICENSE/NOTICE/THIRD_PARTY_NOTICES/docs 核对；`test_opencda_marl_contract.py` 通过并写入 `cpu_check_output.txt`；无 CARLA/SUMO/torch 运行。
2. **许可**：自有代码 Apache-2.0；完整 repo/CARLA 运行依赖 vendored OpenCDA core 的 **UCLA Academic Software License**（学术/非营利，禁止进一步转让；商业需联系 UCLA）；CARLA 代码 MIT、地图/资产 CC-BY；PyPI public wheel 去掉 UCLA 路径、仅 SUMO（Apache-2.0 AND MIT）；**完整系统不能进商业提交镜像**；引用论文另有 IEEE personal-use notice。
3. **边界**：是 MARL/CARLA 环境/基准，非 S7 固定传感器端到端规划器；无 camera/LiDAR/radar 观测、无 6×2 轨迹/route XML；非 B2D 220/0.0.4/Longest6/S5 work-zone；无 S5 教师能力；无本地 3090/5070 训练/推理测量。

---

## 4. 对 S7/S5 的判断

**S7/S5：CARLA+SUMO 协同交叉口 MARL 环境/benchmark watchlist，不是部署候选/教师。**
- 可借鉴：① 43D TTC 增强多智能体观测与恒速 TTC 实现（碰撞半径 4 m、max_ttc 10 s）；② cooperative yielding reward/TTC 风险 shaping 与多 profile 奖励工程设计；③ CTDE MARL 基线（MATD3/MASAC/MAPPO/MADQN）+ LSTM 邻车上下文编码；④ CARLA 0.9.16/0.9.15/0.9.10 版本支持矩阵、SUMO fallback/共仿真、PettingZoo/插件接口、matrix launcher/monitor、bundled baseline 配置管理（checkpoints 未下载）。
- 不可直接用于 S7/S5：低维 state/V2X 观测、1D 速度/语义路径动作、自定义单交叉口场景，无 fixed-rig6V 传感器/6×2 waypoint、无 B2D/S5 work-zone；UCLA 学术核心限制不可商业提交；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_opencda_marl_contract.py` 已运行通过（读 snapshot/论文/代码事实，AST/YAML/纯 Python action_space 合约，CPU only，无 GPU/CARLA/SUMO/torch/权重/数据）：

```text
OK: OpenCDA-MARL code-level/metadata/license contract check (CPU only).
  arXiv 2612.11749v1 (2026-10-30, 8 pages/4 figures/3 tables, cs.LG/cs.MA/cs.RO; IEEE RA-L 2026 DOI 10.1109/LRA.2026.3664656; arXiv nonexclusive-distrib 1.0; Univ Arizona)
  repo radar-lab/OpenCDA-MARL commit 4304580415eaab40fb54500686f98a26f2a87884 v2.2.1 (2026-10-29); own code Apache-2.0; vendored OpenCDA core UCLA Academic Software License (academic/nonprofit only, no further transfer); CARLA MIT; map CC-BY
  CPU checks: 440 Python files/86,782 lines AST-pass; 52 bundled config YAML PyYAML-pass; pure-Python action_space resolver contract cases pass (speed_only/path_speed/rule_based/decision zone/invalid configs); snapshot excludes .pth/.whl/.fbx (bundled RAL checkpoints 7 files 22.03MB not downloaded)
  env facts: CARLA0.9.16 Linux cp310 training-validated / 0.9.15 fallback / 0.10.0 experimental; SUMO backend; 43D TTC obs (8 ego + 5x7 nearby; TTC radius4m max10s); 1D speed [10,65] (MASAC0-65; DQN discrete15/30/45/60); optional 4 semantic path actions; 20Hz dt0.05 max2400; custom 4-way intersection; no camera/LiDAR perception in policy
  paper results: 300vph MASAC 75%/25%/2847 veh/h vs rule-based55.8%/44.2%/2031; MATD3-43D 71.7%/28.3%/2723; 100vph MASAC/MATD3 100%/0%; collisions remain25-36.7% at300vph
  caveats: not S7 fixed-rig6V planner (low-dim state, 1D speed/semantic path, custom intersection, no 6x2/B2D/S5 work-zone); full repo/CARLA includes UCLA academic-only core; no local CARLA/SUMO/GPU/torch run; CARLA+SUMO MARL environment watchlist; 未实测
```

事实文件：`repos/ad_models/opencda_marl/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,repo_tree.txt,cpu_check_output.txt,code/}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.11749v1、8页/3表/4图、IEEE RA-L DOI/生效信息、作者/单位、arXiv 许可；
- repo commit/版本/v2.2.1；440 Python AST、52 YAML、action_space 合约、许可证/文档/CARLA 支持矩阵与排除资产（unbundled checkpoints/wheels/assets 未下载）；
- 43D TTC 观测/1D 速度/可选路径动作/20Hz/2400步/单交叉口场景/算法注册/奖励 profile 与论文 Table III 数值。

### 没证明

- CARLA/SUMO 运行、bundled checkpoints 推理、torch 训练/吞吐/显存/延迟、V2X 通信效果、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.11749>
- <https://github.com/radar-lab/OpenCDA-MARL>
- `repos/ad_models/opencda_marl/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/,cpu_check_output.txt}`
- `experiments/ad_models/test_opencda_marl_contract.py`
