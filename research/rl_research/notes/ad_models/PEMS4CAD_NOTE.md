# PEMs4CAD：CARLA-SUMO + Autoware 标定的开放 LiDAR 感知误差模型（MIT；Python/MATLAB；代码级审计发现 MATLAB 常数 bug；perception-error watchlist）

更新：2026-12-16  
来源：arXiv **2612.23484v1**（2026-12-15；cs.RO 主类 + cs.AI；PDF 5 页/2 表/5 图；paper **CC BY 4.0**；abs 无 venue/journal reference）；作者 Luca Lusvarghi、Miguel Sepulcre、Javier Gozalvez、Sergio Alacid Riquelme、Jaime Torres Gisbert（Networked Systems Laboratory, Universidad Miguel Hernández (UMH), Elche, Spain）；GitHub **`umh-networked-systems-lab/PEMs4CAD`** commit **`a186c7a1a0f386b55a29ca9e8b4bfb31d736286c`**（2026-12-15T08:45:50Z，\"Delete Matlab/getPositionEstimationError.asv\"；default branch main；**root LICENSE MIT**，Copyright (c) 2026 Luca Lusvarghi；tree 16 entries/14 blobs/382KB = 12 text/code 文件 + 2 PNG 图；0 releases）；snapshot `code/` 12 text/code 文件/0.07MB（排除 2 PNG），无 calibration dataset/bridge/weights 下载；无 GPU/CARLA/SUMO/Autoware/MATLAB 本地运行（**未实测**）。  
结论先行：PEMs4CAD 是**面向 CAV 虚拟测试/大规模仿真的开放统计感知误差模型（Perception Error Models, PEMs）**，不是驾驶模型/规划器/CARLA 闭环环境。标定来源：CARLA-SUMO 联合仿真 + **Autoware Universe**（`autoware:humble-2024.01-cuda-amd64`，经 CARLA-Autoware-Bridge ROS bridge，CenterPoint 检测）；CARLA **Town04** 单向 4 车道高速（16m 宽）；自车 Tesla Model 3 静止在随机车道，目标 Tesla Model 3 从后方 250m 以 50km/h 行驶到前方 250m（随机起终车道），10Hz 记录；单个车顶 LiDAR 模拟 Ouster **OS2-128 / OS2-64 / OS1-64**（Table I：128/64/64 通道，2,621,440/1,310,720/1,310,720 pts/s，最大 300m，垂直 FOV ±11.25/±11.25/±25°，水平 360°，20Hz，噪声 std 0.08/0.08/0.05m）；比较 Autoware detection（CenterPoint）与 validation（过滤道路外/点数不足 ghost objects）两阶段输出；估计位置距 GT 5m 内算检测到。模型：目标检测概率 Bernoulli `p=exp(-(a*d)^b)`；纵/横向位置误差 Gaussian μ/σ（detection 纵向 shifted exponential `a+exp((b*d)^c)`，validation 纵向与所有横向 linear `a*d+b`）；heading 误差 Gaussian shifted exponential；existence probability（检测置信度）Gaussian linear 截断到 [0,1]；参数只依赖 1D 距离 d，按角度折叠 mod180 的域 `D_lim(theta)` 限制：`[0,15)∪[165,180)` 为 `D_max=250m`，`[15,45)∪[135,165)` 为 50m，`[45,135)` 为 20m（检测概率）；位置/heading/existence 仅对 detected objects 且在各 LiDAR/阶段检测范围内有效（README Table 1/code `D_max`：OS2-128 detection 240m/validation 170m；OS2-64 190m/160m；OS1-64 120m/100m）；**108 个拟合参数**见 repo README Tables I–VI。结果（论文，未实测）：检测概率 max RMSE **<0.069**、max KL **3.5e-3**；纵向/横向位置误差 max RMSE **<0.027m**、max KL **9.8e-3 / 3.7e-2**；heading max RMSE **<0.3°**、max KL **9.1e-3**；existence probability max RMSE **<0.02**、max KL **1.3e-2**；Table II 汇总 KL 3.5e-3/9.8e-3/3.7e-2/9.1e-3/1.3e-2；检测概率拟合 a/b：OS2-128 detection 0.0057/7.05、validation 0.0081/9.65；OS2-64 detection 0.0079/6.05、validation 0.0113/6.1；OS1-64 detection 0.0145/7.1、validation 0.018/4.8；论文 Fig.3 称 OS2-128 检测阶段 >0 到约 220m、validation 后降至零约 150m（repo 域/表界限仍为 240m/170m）；无下游规划/闭环评测；合成单目标高速标定，不代表真实世界标定。**代码级审计发现**：Python `pems.py`（NumPy 2.4.6）纯 CPU 运行通过（6 配置检测概率、确定性 RNG、向量输入、域边界/错误 ID）；静态对比 Python/MATLAB/README 发现 `Matlab/getHeadingEstimationError.m` 的 **OS1-64 validation heading mean 写成 `mean = 0038 + exp(...)`（=38.0）**，而 Python 与 README 为 **1.0038**（两者不一致的真实 bug；MATLAB 未本地执行）；README 的 arXiv 徽章/引用/论文链接仍是 **`XXXX.XXXXX` 占位**；repo 无 calibration dataset、CARLA-SUMO/Autoware bridge 或权重。**S7/S5 perception-error/虚拟测试 watchlist**（MIT 轻量 Python/MATLAB 统计 PEM 可作感知误差注入/域检查参考；非 S7 fixed-rig 6V+1×70m LiDAR+5 radar 资产，非 CARLA0.9.16 闭环/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。  

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Open Perception Error Models for Connected and Autonomous Driving** |
| arXiv/状态 | **2612.23484v1**（2026-12-15；cs.RO/cs.AI；5 页/2 表/5 图；paper **CC BY 4.0**；abs 无 venue/journal reference） |
| 作者/单位 | Luca Lusvarghi、Miguel Sepulcre、Javier Gozalvez、Sergio Alacid Riquelme、Jaime Torres Gisbert（Networked Systems Laboratory, Universidad Miguel Hernández (UMH), Elche, Spain） |
| 仓库/许可 | `umh-networked-systems-lab/PEMs4CAD` commit `a186c7a1...`（2026-12-15）；**MIT License**（Copyright 2026 Luca Lusvarghi）；tree 16 entries/14 blobs/382KB（12 text/code + 2 PNG）；snapshot code/ 12 文件/0.07MB；0 releases；无 calibration dataset/bridge/weights |
| 依赖/数据 | Python3 + NumPy 与 MATLAB 两套等价实现；标定自 CARLA-SUMO + Autoware Universe（humble-2024.01）+ CenterPoint + CARLA-Autoware-Bridge；3 个 Ouster 车顶 LiDAR 模拟；synthetic Town04 4 车道高速单目标数据；无本地 CARLA/SUMO/Autoware/MATLAB/GPU |

---

## 2. 方法/结果（论文，未实测）

- **标定协议**：见上（Town04 4 车道 16m 高速、静止自车、单目标 250m 后→250m 前 50km/h、10Hz、detection/validation 两阶段、OS2-128/OS2-64/OS1-64、5m 检测半径、108 参数 README Tables I–VI、角度/距离域 `D_lim`）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| 拟合质量 | 检测概率 max RMSE<0.069、KL 3.5e-3（Bernoulli）；位置 max RMSE<0.027m、KL 9.8e-3/3.7e-2（长/横，Gaussian）；heading max RMSE<0.3°、KL 9.1e-3；existence max RMSE<0.02、KL 1.3e-2 | Table II 汇总；无下游规划/闭环指标 |
| 检测概率拟合 / 范围 | a/b：OS2-128 det .0057/7.05、val .0081/9.65；OS2-64 det .0079/6.05、val .0113/6.1；OS1-64 det .0145/7.1、val .018/4.8；误差/置信域 240/170、190/160、120/100m（det/val）；检测概率域 `D_max=250m`（±15°）、50m（15–45°/135–165°）、20m（45–135°） | Fig.3 文本 OS2-128 检测阶段 >0 到 ~220m、validation 后 ~150m 降至零（与 repo 域/表 240/170 的差别保留） |
| LiDAR 配置 Table I | OS2-128 128ch 2,621,440pts/s 300m ±11.25° 360° 20Hz noise .08m；OS2-64 64ch 1,310,720pts/s 300m ±11.25° 360° 20Hz .08m；OS1-64 64ch 1,310,720pts/s 300m ±25° 360° 20Hz .05m | 仅模拟三家 Ouster 参数；非 S7 70m LiDAR |
| CPU Python 检查 | NumPy 2.4.6：p(100m,0°) OS2-128 det .981172 / val .877321；OS2-64 .786440/.121535；OS1-64 8.427e-7/5.057e-8；`set_seed(42)` OS2-128 det 100m 位置 (0.768434,0.019250)、heading 2.178665、existence 0.610127；向量/域/错误 ID 测试通过 | 仅纯 Python 运行；MATLAB 未执行 |
| 局限/仓库 | 合成单目标高速标定；仅 detected objects 且域内有效；无真实数据标定/下游评测；repo 无 dataset/bridge/权重；README arXiv 占位 `XXXX.XXXXX`；MATLAB OS1-64 val heading mean `0038` vs Python/README `1.0038` | perception-error watchlist，非 planner/CARLA 闭环/S7 fixed-rig/S5 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub commit `a186c7a1a0f386b55a29ca9e8b4bfb31d736286c`（2026-12-15）MIT；snapshot `code/` 12 text/code 文件（LICENSE、README、.gitignore、index.html、Python `pems.py`+`PEMs_Example.py`、6 个 MATLAB `.m`）排除 2 张 PNG；`commits.txt` 10 条历史（最近更新 Python/MATLAB/README 参数）；0 releases；paper **CC BY 4.0**；外部 CARLA/SUMO/Autoware/Ouster/CenterPoint 条款独立；无 calibration dataset/bridge/weights；`test_pems4cad_contract.py` 通过（CPU only）。
2. **代码级兼容性检查**：Python `pems.py` 纯 NumPy 可导入运行；验证了 6 个 LiDAR/阶段概率、确定性随机采样、标量/数组广播、existence 在 [0,1]、域边界（如 15° 处 50m 接受、>50m 拒绝；error/confidence 使用 240/170 等更紧范围而 detection probability 用 250m 域）及错误 ID（notSupported/badStage/negativeD/badNumeric/sizeMismatch/badDmax/outOfDomain）。**发现 MATLAB `getHeadingEstimationError.m` OS1-64 validation `mean = 0038 + exp(...)`（38.0）与 Python/README `1.0038` 不一致**；README arXiv 链接仍为 `XXXX.XXXXX` 占位；MATLAB 未本地执行，无法核对其余 RNG/数值输出。
3. **边界**：统计 PEM 只输出检测概率/置信度/位置与 heading 误差采样，不含传感器仿真/点云/规划/控制/6×2 动作接口；标定来自 CARLA-SUMO 单目标 Town04 高速，不能直接迁移到 S7 fixed-rig（6V 1600×900 + 1×70m LiDAR + 5 radar、CARLA 0.9.16/B2D）或 S5 work-zone；需要重新标定/域映射。

---

## 4. 对 S7/S5 的判断

**S7/S5：perception-error / virtual-testing watchlist，不是部署候选/教师。**
- 可借鉴：① MIT 开放的 Python/MATLAB 轻量统计 PEM API（检测概率 Bernoulli + 位置/heading/existence Gaussian）可作为感知误差注入/虚拟测试参考；② detection vs validation 两阶段差异与距离/角度域限制；③ 用 RMSE/KL 检验统计误差模型拟合，而非把合成统计模型当真实感知；④ 代码许可/实现一致性审计（发现 MATLAB 常数 bug 与 README 占位）。
- 不可直接用于 S7/S5：不是 planner/动作/6×2/闭环；未覆盖 S7 70m LiDAR/6 相机/5 radar/CARLA0.9.16/B2D；合成单目标 Town04 高速标定、无真实数据/无 bridge/无 dataset；MATLAB bug；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_pems4cad_contract.py` 已运行通过（纯 CPU，NumPy 2.4.6；无 CARLA/SUMO/Autoware/GPU/MATLAB）：

```text
OK: PEMs4CAD code-level/metadata/license + Python/MATLAB/README audit check (CPU only).
  arXiv 2612.23484v1 (2026-12-15, cs.RO/cs.AI, 5 pages/2 tables/5 figures; CC BY 4.0; UMH Elche, Spain; no venue)
  repo umh-networked-systems-lab/PEMs4CAD commit a186c7a1a0f386b55a29ca9e8b4bfb31d736286c (2026-12-15); root LICENSE MIT; tree 16 entries/14 blobs/382KB; snapshot code/ 12 text/code files/0.07MB excluding 2 PNGs; 0 releases; README arXiv XXXX.XXXXX placeholders; no calibration dataset/bridge/weights
  method: CARLA-SUMO + Autoware CenterPoint Town04 4-lane highway stationary ego + single target 250m behind->250m ahead 50km/h 10Hz; 3 Ouster rooftop LiDAR emulations OS2-128/OS2-64/OS1-64; Bernoulli detection p=exp(-(a*d)^b), Gaussian position/heading/existence at detection+validation stages, angle/distance domain D_lim, 108 fitted parameters README tables I-VI
  reported fit: detection max RMSE<0.069 KL3.5e-3; position max RMSE<0.027m KL9.8e-3/3.7e-2; heading<0.3deg KL9.1e-3; existence<0.02 KL1.3e-2; no downstream planner/closed-loop eval
  CPU checks: Python/NumPy 2.4.6 runtime tests pass (6 configs, deterministic RNG, vector inputs, domain/error IDs, schema/path checks); static comparison confirms MATLAB OS1-64 validation heading mean='0038' (=38.0) vs Python/README 1.0038; MATLAB not executed; no CARLA/SUMO/Autoware/GPU
  caveats synthetic single-target stationary-ego highway; statistical abstraction only not planner/CARLA closed-loop/S7 fixed-rig6V/70m LiDAR/S5 work-zone; watchlist; 未实测
```

事实文件：`repos/ad_models/pems4cad/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（12 text/code 文件）。输出亦保存在 `cpu_check_output.txt`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.23484v1、cs.RO/cs.AI、5 页/2 表/5 图、CC BY4.0、作者/单位；
- GitHub `umh-networked-systems-lab/PEMs4CAD` commit `a186c7a1...` MIT、12 text/code 文件、无 dataset/bridge/weights、0 releases、README 占位；
- Python `pems.py` 纯 CPU 可运行与 6 配置/域/错误处理通过；静态对比确认 MATLAB OS1-64 validation heading mean `0038` vs `1.0038` 不一致；
- 论文结果/局限与无 CARLA 闭环/S7/S5 边界。

### 没证明

- CARLA/SUMO/Autoware 标定复现、真实数据泛化、MATLAB 运行结果、108 参数全量拟合误差复现、CARLA0.9.16/B2D/S7/S5 集成；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.23484>
- <https://github.com/umh-networked-systems-lab/PEMs4CAD>
- `repos/ad_models/pems4cad/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}`
- `experiments/ad_models/test_pems4cad_contract.py`
