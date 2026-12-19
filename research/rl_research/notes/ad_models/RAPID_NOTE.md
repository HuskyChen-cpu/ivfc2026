# RAPID：路线条件扩散的可控多车运动生成（南科大/岭南大学/中科大；增量 Frenét 潜空间 + 路线感知高斯原型先验 + 车辆专属 reference route 条件的联合扩散，无推理时优化/预定义语义模式；AV2/WOMD RCR 99.775%/99.144%、ORR 0.169%/0.815%，off-road 相对最强基线 -88%/-94%，控制 CSR 0.998；paper arXiv nonexclusive-distrib 1.0；GitHub Joe12138/RAPID-Codebase Apache-2.0，代码 48 文件/330,769B 无权重/数据/checkpoint，torch 生态缺失未运行；S7/S5 交通仿真/可控多车轨迹生成 watchlist）

更新：2026-12-17  
来源：arXiv **2612.12293v1**（2026-12-08；cs.RO；无 comments/journal ref；HTML **14 图/16 表**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；repo README 称 AAAI 2027）；作者 Wenxing Lan、Qingquan Zhang、Jialin Liu、Bo Yuan（通讯）、Huanhuan Chen、Xin Yao；单位 Department of Computer Science and Engineering, Southern University of Science and Technology, Shenzhen, China；School of Data Science, Lingnan University, Hong Kong SAR, China；School of Computer Science, University of Science and Technology of China, Hefei, China；项目页无（论文 HTML 代码链接 `https://github.com/Joe12138/RAPID-Codebase`，extended version 链接 `https://aaai.org/example/extended-version` 像是占位符）；GitHub **`Joe12138/RAPID-Codebase`** main commit **`21c057c86ae87ca580dbe60c6db40c1ff7488440`**（2026-12-07T05:14:43Z "Update README"；created 2026-12-07T05:11:29Z；pushed 2026-12-07T05:14:50Z；API size 90KB；1 star/0 forks；**Apache-2.0** LICENSE 11,358B + `LICENSES/Apache-2.0.txt` 11,358B + `NOTICE.md` 906B；2 commits `d20a65ec` initial→`21c057c8` README；tree **60 entries/48 blobs/330,769B raw**）。Curated snapshot 6 根文件 + `code/` **48 文件/330,769B**（42 Python/6,777 行；2 MD=README+NOTICE；1 TXT=LICENSES/Apache-2.0.txt；1 TOML=pyproject.toml；2 no-ext=LICENSE+.gitignore）；全部 48 blob 保留，无权重/数据/checkpoint/PDF/图片/tests。

结论先行：仿真测试 ADS 需要真实、拓扑一致、可控的多车运动生成；现有扩散生成器多在 Cartesian/控制空间操作，路拓扑隐式、常产生 map-infeasible 轨迹，控制机制需昂贵推理时优化/设计 guidance 或受训练时预定义语义模式限制。**RAPID** 用**增量 Frenét 潜表示**把扩散空间对齐路拓扑（route-relative 归一化，README 默认 basis D=10、历史 50 步/未来 60 步、dt 0.1s），以**路线感知高斯先验**从轻量运动原型初始化有限步采样（默认 **7 纵向 profile×9 横向偏移=63 candidates/agent**、60 steps、`(delta_s,d)` 米、正 d 表示路线左侧、validity mask 按剩余路线长度），再用 **scene encoder + route encoder attention fusion** 以场景上下文/运动历史/车辆专属 reference routes 条件联合去噪所有车辆；车辆专属 reference route 实现 lane-sequence 级控制，无需推理时优化/预定义语义模式；训练时选与 logged future 最匹配候选 route 作为条件（future 仅用于 route assignment）。代码：`src/rapid/prototypes.py`、`frenet.py`、`route_encoder.py`、`route_batch.py`、`sampling.py`（无引导 OPD DDPM/DDIM）、`train.py`（`rapid-train`，要求 route prior+OPD、--qcnet-checkpoint、Frenet arrays、baked AV2 graphs）、`inference.py`（`load_baked_scene` history50/future60、`load_checkpoint` `weights_only=False`、`sample_futures`）、`backend.py`/`assets.py`/`_prototype_prior.py` 及 bundled `_runtime/`（OptTrajDiff/QCNet 衍生、保留 Zikang Zhou 2023 Apache-2.0 头、NOTICE 致谢）。本地仅 numpy/pandas（2.4.6/3.0.3），缺 torch/torch_geometric/pytorch_lightning/av2/torch_cluster/torch_scatter/tensorboard，未运行 import/训练/推理；CPU-only 检查：42 Python AST（6,777 行）、pyproject.toml tomllib、静态 README/NOTICE/license/source 检查通过。结果（论文 HTML v1，**未实测**）：Table 1 Realism/minADE/minFDE/ORR%/RCR%：AV2 上 SMART .408/4.224/7.229/1.434/97.569；OptTrajDiff .442/2.283/5.907/1.507/97.533；VBD .404/3.720/8.903/5.230/94.014；CMG-DMC .367/5.269/14.486/17.856/80.345；**RAPID .507/2.492/6.452/.169/99.775**；WOMD 上 SMART .428/6.629/8.278/14.948/83.491；OptTrajDiff .468/1.378/3.577/13.377/85.738；VBD .326/8.351/18.158/32.988/61.423；CMG-DMC .376/2.895/7.996/35.776/53.015；**RAPID .477/1.714/3.362/.815/99.144**；摘要称 off-road 降 88%/94%、RCR>99%。Table 2 route 控制（CSR/ORR%/GLs）：OptTrajDiff Goal .895/1.681/1.833、Route .868/4.995/2.582；VBD Goal .869/2.381/31.966、Route .891/6.641/32.007；CMG-DMC Semantic .812/8.594/.439；**RAPID Route .998/.523/1.407**（摘要 0.998、1.4s）。Table 3 10-step 表示/先验消融（Kinematic/minADE/minFDE/ORR/RCR）：AC SG .423/1.358/3.496/16.684/81.185；AC RI .407/2.086/5.360/23.629/74.280；AF RI .417/2.194/5.428/.764/99.083；IF SG .427/1.357/3.411/14.565/83.682；IF PI .426/1.469/3.641/14.191/83.887；**IF RI（full RAPID）.507/2.492/6.452/.169/99.775**。Table 4 closed-loop AV2（Meta Realism/Kinematic/Interactive/Map）：SMART .626/.382/.709/.864；OptTrajDiff .647/.426/.726/.859；VBD .634/.369/.747/.860；CMG-DMC .601/.382/.690/.796；**RAPID .673/.449/.766/.874**（+4.0%/+5.4%/+2.5%/+1.2%）。Table 7 diversity PD/ED：AV2 1.866/5.055 vs OptTrajDiff 1.073/2.864；WOMD 2.620/6.241 vs 1.596/4.118。Table 8 kinematic feasibility open/closed：GT 86.4/86.4、SMART 27.2/43.4、OptTrajDiff 24.8/75.4、RAPID 67.6/74.0。Table 13 route selection：matched OptTrajDiff 2.382/RAPID 2.064（Δ−.318）、mismatched 2.201/2.780（+.579）、history 2.283/2.492（+.209）、oracle 2.283/2.026（−.257）；history-only exact route-ID agreement 40.23%。Table 15 rounD .535/2.224/2.865/0/98.72、LC .446/4.426/9.834/0/100。Table 16 3 seeds RAPID AV2 .502±.000/2.720±.039/7.063±.282/.056±.010/99.922±.016、WOMD .480±.003/1.613±.088/3.234±.114/.460±.307/99.550±.352。局限：依赖可靠 lane-level map/reference route，非结构化/退化 map 不适用；history route-selection 不确定导致 displacement 误差（matched 2.064 vs mismatched 2.780；route-ID agreement 40.23%）；固定 prior variance 是 diversity/displacement/topology 的折中；仅车辆不建模行人/骑行者；无显式硬运动学/动力学约束（open-loop feasibility 67.6% vs GT 86.4%，仍可能违反加速度/曲率/yaw-rate/steering 约束）；predictor-targeted hard-case 仅定性/QCNet 退化，广泛安全/鲁棒性声明需更多评估；无公开权重/数据/QCNet checkpoint/Frenet arrays/baked graphs/tests；本地 torch 生态缺失未运行；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD。**S7/S5 交通仿真/拓扑一致可控多车轨迹生成与场景测试 watchlist**，不是策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **RAPID: Route-Conditioned Diffusion for Controllable Motion Generation** |
| arXiv/状态 | **2612.12293v1**（2026-12-08；cs.RO；无 comments/journal ref；HTML 14 图/16 表；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**；repo README 称 AAAI 2027） |
| 作者/单位 | Wenxing Lan、Qingquan Zhang、Jialin Liu、Bo Yuan（通讯）、Huanhuan Chen、Xin Yao；Southern University of Science and Technology Dept CSE / Lingnan University School of Data Science / University of Science and Technology of China School of Computer Science |
| 代码/许可 | GitHub **`Joe12138/RAPID-Codebase`** main commit `21c057c86ae87ca580dbe60c6db40c1ff7488440`（2026-12-07；2 commits；API 90KB；1 star/0 forks；**Apache-2.0** LICENSE 11,358B + LICENSES/Apache-2.0.txt 11,358B + NOTICE.md 906B；tree 60 entries/48 blobs/330,769B raw）；snapshot 6 根文件+`code/` **48 文件/330,769B**（42 Python/6,777 行；2 MD/1 TXT/1 TOML/2 no-ext）；无权重/数据/checkpoint/PDF/图片/tests；bundled `_runtime` 源自 OptTrajDiff/QCNet 保留 Zikang Zhou Apache-2.0 头 |
| 方法/评测 | route-conditioned diffusion：增量 Frenét 潜空间（默认 D=10、50 history/60 future、dt .1）；route-informed Gaussian prior 63 原型/agent（7 纵向×9 横向、60 steps、正 d 左）；scene+route encoder attention fusion + 车辆专属 reference route 条件联合去噪；无引导 OPD DDPM/DDIM；无推理时优化/预定义语义模式；AV2/WOMD 验证；WOSAC-style meta/kinematic/interaction/map、minADE/minFDE、ORR/RCR、CSR/GL、闭环仿真 |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **方法/代码**：`PrototypeConfig` 默认 steps=60/dt=.1/min_speed=.5/accel_cap=2.5/accel_floor=0/accel_samples=3/lateral_amplitude=2.0/lateral_step=.5；`FrenetPrototypePrior` 输出 `[B,K,60,2]` 与 `[B,K]` validity mask；`RouteEncoder` 由 BasicConv1d+masked LSTM 构成；`sampling.py` `sample_opd` 用 mean/std 先验执行 DDPM/DDIM；`frenet.py` 投影/位移/解码；`route_batch.py` 读取 baked PyG route 张量；`inference.py` history50/future60、`torch.load(weights_only=False)`；`train.py` 强制 prior_type=route/diff_type=opd/route_prior_multi_prototype 并需 `--qcnet-checkpoint`，默认 `max_future_progress_m=170.0`、`test_batch_size=96`。pyproject：Python>=3.9、torch>=2.0、numpy>=1.21；training extra pytorch-lightning>=2.3,<2.6/torch-geometric>=2.3,<2.7/torch-cluster>=1.6/torch-scatter>=2.1/av2>=0.3,<0.4/tensorboard/pandas/pyarrow/tqdm/torchmetrics。
- **数据/协议**：Argoverse 2 验证集 + WOMD 验证集（跨数据集）；baselines SMART、OptTrajDiff、VBD、CMG-DMC；WOSAC-style realism、minADE/minFDE、ORR/RCR、CSR/ORR/GL、闭环仿真、3 seeds、10-step 采样表示/先验消融；训练时由 history+map 构造候选 route，选与 logged future 最匹配者作条件 route（future 只用于 route assignment）。
- **结果表**：见上（Table 1/2/3/4/7/8/13/15/16 全部数值已核）；核心数字：AV2 RAPID Realism .507、ORR .169%、RCR 99.775%；WOMD ORR .815%、RCR 99.144%；route control CSR .998、ORR .523%、GL 1.407s；闭环 Meta Realism .673；open-loop feasibility 67.6% vs GT 86.4%；history route-ID agreement 40.23%。
- **局限**：参考 route/地图可靠性、route-selection 不确定；固定 prior variance；仅车辆；无硬运动学/动力学约束；predictor-targeted hard-case 仅定性；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5/LEAD；无权重/数据/checkpoint/tests。

---

## 3. 代码/许可/边界

1. **Repo/许可**：Apache-2.0；`NOTICE.md` 致谢 OptTrajDiff（optimal-prior diffusion foundation）和 QCNet（scene encoding/forecasting；Apache-2.0），adapted files 保留 `Copyright (c) 2023, Zikang Zhou. All rights reserved.` 与 Apache-2.0 头；paper arXiv nonexclusive-distrib 1.0；外部 AV2/WOMD/QCNet/OptTrajDiff 条款独立。README 称 AAAI 2027；paper HTML extended-version 链接是 `aaai.org/example/extended-version` 占位符，arXiv metadata 无 journal ref。
2. **CPU-only 审计（2026-12-17）**：42 Python AST（6,777 行）、pyproject.toml tomllib、静态 README/NOTICE/license header/source 检查通过；本地 numpy2.4.6/pandas3.0.3，缺 torch/torch_geometric/pytorch_lightning/av2/torch_cluster/torch_scatter/tensorboard，未运行 import/training/inference；无 GPU/CUDA/CARLA；无 `__pycache__`/`.pyc`；`test_rapid_contract.py` 通过且 `cpu_check_output.txt` 与 stdout 完全一致；仓库无 tests。
3. **边界**：代码/benchmark 仅多车轨迹生成，不是自动驾驶策略/教师/CARLA 环境；无 QCNet checkpoint/Frenet arrays/baked AV2 graphs/数据集；`.gitignore` 排除 data/assets/runs/checkpoints/pkl/npz；无 CARLA/B2D 接口、fixed-rig 6V+5 radar/LiDAR 或 S5 work-zone/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：路线条件多车扩散运动生成/拓扑一致可控交通仿真测试 watchlist，不是部署候选/教师。**
- 可借鉴：增量 Frenét 潜空间对齐路拓扑；轻量运动原型→route-informed Gaussian 先验初始化有限步采样（63 candidates/agent）；scene+route encoder attention fusion 联合去噪；车辆专属 reference route 细粒度 lane-sequence 控制、无需推理时优化/语义模式；ORR/RCR 拓扑指标、route-selection 诊断、可控 generation/闭环仿真测试。
- 不可直接用于 S7/S5：无权重/数据/checkpoint/tests；本地 torch 生态缺失；依赖可靠 lane map/reference route（degraded map/unstructured 不适用、history route selection 误差）；仅车辆无 VRU；无硬运动学/动力学约束；AV2/WOMD 轨迹非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD；不是策略/教师；**不改变 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_rapid_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- 快照 6 根文件 + `code/` 48 文件/330,769B；无 `__pycache__`/`.pyc`/权重/图片/PDF；`cpu_check_output.txt` 与测试 stdout 完全一致。
- 事实文件：`repos/ad_models/rapid/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.12293v1（2026-12-08，cs.RO，无 comments/journal ref，HTML 14 图/16 表，paper arXiv nonexclusive-distrib 1.0，6 作者/3 单位）；GitHub Joe12138/RAPID-Codebase commit 21c057c...（Apache-2.0，2 commits，48 blobs/330,769B，42 Python/6,777 行，无权重/数据/checkpoint）；42 AST/TOML/静态检查通过。
- 方法（增量 Frenét/route-informed prior 63 prototypes/joint diffusion/reference route 控制）、Tables 1–16、局限与保守 watchlist 边界；未实测。

### 没证明

- 模型 import/训练/推理/闭环仿真、Tables 1–16/Figures 复现、Argoverse 2/WOMD/QCNet checkpoint/Frenet arrays/baked graphs、torch 环境安装、CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移、硬件/真实安全认证；**未实测**。
