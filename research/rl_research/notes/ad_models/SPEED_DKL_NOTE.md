# Speed DKL：混合交通前车速度的概率估计（arXiv 2612.28453v1；University of Sheffield/Universitas Negeri Semarang；GP + Deep Kernel Learning 估计 SUMO 单环道前车速度；n=525 RMSE 0.17 vs GP 0.48 m/s（−64.58%），n=3000 0.07 vs 0.14（−50%）；DKL 训练更慢 70.86/3992.02s；ICCMA 2024 作者接受稿，2 表/2 图，arXiv nonexclusive-distrib 1.0 + IEEE notice；HTML Section III Proposed Work 为空；无代码/权重/数据 URL，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 不确定度感知前车速度估计 watchlist）

更新：2026-12-19  
来源：arXiv **2612.28453v1**（提交 2026-12-17；cs.LG 主类 + eess.SY；comments **Author-accepted manuscript of a paper published in the 2024 12th International Conference on Control, Mechatronics and Automation (ICCMA)**；arXiv 无 journal ref；HTML **2 表/2 图**（Table I–II；Figures 1–2）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；HTML 含 IEEE 2024 copyright notice 与 DOI `10.1109/ICCMA63715.2024.10843894`）；4 作者 Esa Apriaskar（University of Sheffield EEE；Universitas Negeri Semarang）、Xingyu Liu、Amornyos Horprasert、Lyudmila Mihaylova（Sheffield EEE）；emails eapriaskar1/xliu231/ahorprasert1/l.s.mihaylova@sheffield.ac.uk；无自有代码/权重/数据/项目 URL；2026-12-19 GitHub 搜索 **total_count 0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：混合自动驾驶（AV+HDVs）控制需要感知前车速度，但距离传感器无法直接测速、视觉测速在自车运动时也困难。本文用 **Gaussian Process + Deep Kernel Learning (DKL)** 对前车速度做**概率估计**（预测均值 + 95% confidence / 2σ 不确定度），并与传统 GP 基线比较；实验在 SUMO 单环道 mixed traffic 仿真中进行（**C=200m、N=19 车、δ=0.2s、噪声 σ=0.5**），训练数据两种规模：**105s（n=525）**与 **600s（n=3000）**，评估 **35s** 前车速度预测。基线 GP 用 spectral mixture kernel（**Q=4**）+ Lanczos/mBCG（rank k=100、trace vectors t=10、max iterations k_c=100）；DKL 用 Adam lr=0.001、β1=.9/β2=.999、1000 epochs。**重要审计发现：arXiv HTML 的 `Section III Proposed Work` 标题下正文为空（LaTeXML 遗漏，S3–S4 间仅 217 字节）**，因此确切 DKL 输入特征/网络结构/训练细节无法从 HTML 核验；PDF 未下载。结果（论文 HTML v1，**未实测**）：**Table I** 参数见上；**Table II**：n=525 DKL RMSE **0.17 m/s** vs GP **0.48 m/s**（−64.58%），训练耗时 DKL 70.86s vs GP 66.20s；n=3000 DKL RMSE **0.07 m/s** vs GP **0.14 m/s**（−50%），训练耗时 DKL **3992.02s** vs GP 3071.87s；Fig 1 case 1 DKL 更好跟踪速度波动，GP 均值抖动且置信界宽；case 2 DKL 置信界显著收窄、GP 置信界仍高；最大偏差出现在约 570s 加速→减速转换处；Fig 2 噪声速度 σ=.5、DKL negative log marginal likelihood 更低、收敛更可靠，两方法均随数据增大改善。局限：仅单环道 SUMO/19 车/前车速度；无真实世界/CARLA/闭环控制；DKL 训练时间大幅增加（n=3000 近 4000s）；HTML Section III 方法细节缺失；无代码/数据/权重；无 SUMO/GP/DKL/GPU/CARLA 运行；**未实测**。**S7/S5 不确定度感知前车速度估计/GP-DKL/混合交通仿真 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Probabilistic Estimation of Vehicle Speed for Autonomous Vehicles using Deep Kernel Learning** |
| arXiv/状态 | **2612.28453v1**（2026-12-17；cs.LG 主类+eess.SY；comments ICCMA 2024 author-accepted manuscript；arXiv 无 journal ref；HTML **2 表/2 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0** + IEEE 2024 copyright notice；DOI 10.1109/ICCMA63715.2024.10843894） |
| 作者/单位 | Esa Apriaskar（Sheffield EEE；Universitas Negeri Semarang）、Xingyu Liu、Amornyos Horprasert、Lyudmila Mihaylova（Sheffield EEE）；emails eapriaskar1/xliu231/ahorprasert1/l.s.mihaylova@sheffield.ac.uk |
| 项目/代码/许可 | 无自有项目/代码/权重/数据 URL；GitHub 搜索 0；snapshot 4 metadata files only；paper arXiv nonexclusive-distrib 1.0 + IEEE copyright notice；外部 SUMO/GP/spectral mixture/Lanczos/mBCG 各自条款未下载 |
| 方法/评测 | GP + DKL 概率估计 SUMO 单环道（C=200m、N=19、δ=.2s、σ=.5）前车速度；n=525/3000；35s 测试；对比 standard GP（SM kernel Q=4 + Lanczos/mBCG）；**HTML Section III 方法正文缺失**；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **GP背景**：GP prior/posterior（RBF kernel `a²exp(-||xi-xj||²/(2l²))`），超参 log marginal likelihood + Adam；DKL 通过深度网络学习 kernel/feature（具体层/输入特征在 HTML Section III 为空，未核验）。
- **环境/参数**：SUMO 单环道 C=200m、N=19 车、δ=.2s、噪声 σ=.5；两种训练数据 105s（n=525）/600s（n=3000）；评估 35s；SM kernel Q=4、Lanczos/mBCG k=100/t=10/kc=100、Adam lr.001 β.9/.999、1000 epochs。
- **Table I**：上述参数。
- **Table II**：n=525 DKL RMSE **0.17** vs GP **0.48** m/s；DKL train 70.86s vs GP 66.20s；n=3000 DKL **0.07** vs GP **0.14** m/s；DKL train **3992.02s** vs GP 3071.87s；abstract 64.58%/50% RMSE improvement。
- **Fig 1/2**：case1 DKL 跟踪更好/GP 均值波动；case2 DKL 置信界收窄、GP 仍宽；max deviation 约 570s 加减速转换；loss 曲线 DKL 更低更稳定；数据增大两者改善。
- **局限**：单环道 SUMO 仿真；仅前车速度；无真实世界/CARLA/闭环；DKL 训练成本高；HTML 方法节缺失；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无自有项目/代码/权重/数据 URL；2026-12-19 GitHub 搜索 total_count 0；snapshot 4 metadata files only。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；HTML IEEE 2024 copyright notice（个人使用允许，其他用途需 IEEE 许可）；无代码/数据 LICENSE；外部 SUMO/GP/spectral mixture/Lanczos/mBCG 各自条款未下载。
3. **CPU-only 审计（2026-12-19）**：arXiv v1 abs/HTML（2 表/2 图；comments ICCMA 作者接受稿；HTML Section III 为空）+ GitHub 搜索 0；snapshot 4 metadata files only；无代码可执行；无 SUMO/GP/DKL/GPU/CUDA/CARLA 运行；无 caches；`test_speed_dkl_contract.py` 通过。
4. **边界**：SUMO 混合交通单环道前车速度估计研究；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：混合交通前车速度概率估计、GP/Deep Kernel Learning、spectral mixture kernel、95% 置信区间、SUMO 环道仿真 watchlist；不是部署策略/教师。**
- 可借鉴：把距离/易测信号映射到前车速度并输出 uncertainty（95% CI），对 RL/控制设计有价值；DKL vs GP baseline 的 RMSE/训练时间/置信界对比；小数据（n=525）与大数据（n=3000）对照；negative log marginal likelihood 与置信界收窄分析。
- 不可直接用于 S7/S5：仅 SUMO 单环道 19 车仿真、前车速度单一量，无真实/城市/CARLA/多传感器；HTML Section III 方法细节缺失，输入特征/DKL 结构不可核验；DKL 训练耗时高（n=3000 近 4000s）；无代码/数据/权重；无固定 rig 6V+5 radar/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_speed_dkl_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- snapshot 仅 4 个元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、`__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、未实测、S7/S5 路线断言通过。
