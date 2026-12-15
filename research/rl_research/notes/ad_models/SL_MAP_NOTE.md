# SL-MAP：主观逻辑分层 HD 地图评估（lanelet 拓扑/几何/上下文故障 + bootstrap 不确定性；ITSC 2026；无 SL-MAP 代码，仅外部 SUBJ MIT 库；地图可靠性 watchlist）

更新：2026-12-16  
来源：arXiv **2612.16599v1**（2026-12-10；8 页/8 图/无表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**，PDF 带 IEEE ©2026 personal-use 声明；comments **accepted and presented at 2026 IEEE 29th ITSC**，Naples, Italy, Sep 15–18 2026）；作者 Stefan Orf、Oliver Conder、Sven Ochs、Marc René Zofka（FZI Research Center for Information Technology, Karlsruhe）、J. Marius Zöllner（FZI；Applied Technical-Cognitive Systems, Karlsruhe Institute of Technology）；**无官方 SL-MAP repo/代码/数据**（GitHub 标题检索 0）；论文仅引用外部通用库 **SUBJ — Subjective Logic Library** `fzi-forschungszentrum-informatik/SUBJ` commit **`6e36923cdf77f4a071ccbe81ac3a779e467b4c5c`**（2025-06-01T16:28:47+02:00 "Add SUBJ icon."；29 files/184KB；**MIT License** ©2025 FZI）；snapshot 存 SUBJ 库于 `code_subj/`，2 Python 文件 AST 通过，静态检查；本机无 Eigen3/pybind11/scikit-build，未构建/未运行 pySUBJ；无 Lanelet2/nuScenes 地图或本地数据集下载；无 GPU/CARLA/权重；论文结果（**未实测**）。  
结论先行：SL-MAP 不是驾驶规划器/CARLA 模型，而是**基于主观逻辑（Subjective Logic, SL）的分层 HD 地图（lanelet/llet）功能/故障评估方法**：对每个 lanelet 计算三类故障 opinion `(b,d,u,a)`：① **拓扑故障**（4 项规则检查：边界数量必须为 2、左右边界不相交、后继方向/左右边界一致（misconnected）、无/单边界未连接（unconnected；用 dmax=2m、αmax=30° 搜索预期后继））；② **几何故障**（iForest 100 树/ψ512 + LOF k=30 标准化特征，输入边界长度/比值/最小最大角度/累计角度/宽度/宽度比；归一化组合异常分 s，logistic 回归映射 belief `b=σ(s)`、disbelief `d=1-σ(s)`；**bootstrap 50 次重采样**拟合 Beta PDF → 虚拟证据 h=α-aW、j=β+(a-1)W（W=2）→ 显式不确定性 u）；③ **上下文故障**（可信占据栅格地图+围绕 llet 的 buffer hbuf；占据概率分箱 B={-1},{0},[1,10],[11,49],[50,89],[90,99],{100}，llet 内与 buffer 相对占比特征；Random Forest 输出 free/occupied/incorrect/unknown 概率；功能分 `s_b=s_f+0.85s_o+0.5s_u` + bootstrap Beta → opinion）；④ **分层 SL 聚合**：拓扑 opinion 正态乘（normal multiplication）后 deduction 成二项 opinion；再加几何/上下文 opinion 乘+deduction；仅当所有类别 functional 才判 functional，并在全部通过时保留基础不确定性（ω_b=(0.7,0,0.3,a)）。数据：公开 **Lanelet2 for nuScenes** 地图 **15,981 llets**（4 个测试区：Boston Seaport、Singapore Holland Village/One-North/Queenstown）+ 本地故意故障多发的 **~1,000 llets** 数据集；上下文标签 80/20 划分。论文报告：本地检测 **27 个 unconnected llets、10 个 misconnections、24 个无效边界数 llets**；nuScenes 自动生成 llets 中检测 **6 misconnections +4 semiconnected**（无 crossing-boundary 样本，用人工构造 llets 验证）；几何故障 llet 平均异常分更高但分布重叠、不能仅靠平均分清晰分离、阈值降低精度快速下降；上下文 Random Forest 总体 test **accuracy0.9207 / precision0.9164 / recall0.9207 / F1 0.9183**，但 incorrect 类 recall 仅 **0.6707**（错误放置 vs 被占用混淆）；分层融合在 ternary heatmap 中呈现分离的两簇。**关键边界**：SL-MAP 方法代码/数据未公开（仅外部 SUBJ MIT 库）；SUBJ 是通用 C++11/CMake/Eigen3.3/pybind11 库，绑定暴露 normalMultiplication/deduction，但本机缺依赖未编译；lanelet 专用、本地数据集小（~1,000）、几何精度有限、上下文误分类、需可信占据栅格；**非 CARLA/fixed-rig 6V/规划器/S5 教师**；**S7/S5 HD 地图可靠性/不确定性评估 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **SL-MAP: Leveraging Subjective Logic for Hierarchical HD Map Assessment in Autonomous Driving** |
| arXiv/状态 | **2612.16599v1**（2026-12-10；8 页/8 图/无表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；PDF 带 IEEE ©2026 personal-use 声明；comments **accepted and presented at 2026 IEEE 29th ITSC**, Naples, Italy, Sep 15–18 2026） |
| 作者/单位 | Stefan Orf、Oliver Conder、Sven Ochs、Marc René Zofka（FZI Research Center for Information Technology, Karlsruhe）、J. Marius Zöllner（FZI；Applied Technical-Cognitive Systems, Karlsruhe Institute of Technology） |
| 代码/数据 | **无 SL-MAP 官方 repo/code/data**（GitHub 标题检索 0；论文无 SL-MAP 代码 URL）；仅引用外部通用库 **SUBJ** `fzi-forschungszentrum-informatik/SUBJ` commit `6e36923cdf77f4a071ccbe81ac3a779e467b4c5c`（2025-06-01；29 files/184KB；**MIT** ©2025 FZI）；snapshot `code_subj/` 静态存 SUBJ；公开 Lanelet2 for nuScenes 地图与本地 ~1,000 llet 数据集未下载；无权重/无 GPU 运行 |
| 依赖 | SUBJ C++11 + CMake + Eigen3.3 + pybind11-dev + scikit-build-core（本地仅 cmake/g++，缺 Eigen3/pybind11/scikit-build → 未构建）；scikit-learn iForest/LOF/RandomForest/logistic regression；Lanelet2 地图格式；上游条款独立 |

---

## 2. 方法/结果

- **拓扑故障**：llet 边界数必须恰为 2；左右边界不得相交；后继需保持方向/左右边界身份（misconnected）；无连接或仅单边界连接为 unconnected（若在 dmax=2m、角度差≤αmax=30° 内存在预期后继则报错）。每项生成 max/0 功能 belief。
- **几何故障**：对全部 llet 提取边界长度/长度比 χg、左右边界最小/最大顶点角、中心线累计角与绝对角、最小/最大宽度/宽度比 χh；分别用 iForest（100 树、ψ=512）和 LOF（k=30、特征标准化）计算异常分（LOF 用长度/宽度/角度，iForest 另含比值/曲率）；归一化后组合成 s_L；logistic 回归拟合正确/故障 llet 得 `b=σ(s)`、`d=1-σ(s)`；bootstrap 重采样 50 次得 σ(s_L^[i])，拟合 Beta PDF 得 α/β → 虚拟证据 `h=α-aW`、`j=β+(a-1)W`（W=2，a 为基率）→ opinion `(b,d,u,a)`。
- **上下文故障**：可信占据栅格（带概率与 unknown 状态）；llet 多边形内与周围 buffer 各分箱统计占比特征；Random Forest 输出 free(s_f)/occupied(s_o)/incorrect(s_i)/unknown(s_u) 概率；功能分 `s_b=s_f+0.85s_o+0.5s_u`；bootstrap 拟合 Beta PDF → opinion。
- **分层聚合**：拓扑四 opinion 正态乘成 16 维 opinion 后 deduction 成二项 opinion（16 个条件 opinion 仅全功能态为 belief `(1,0,0,a)`，其余 disbelief，确保仅全通过才 functional）；几何与上下文 opinion 与其合并为 8 维后再次 deduction；全通过时基础 opinion 用 `ω_b=(0.7,0.0,0.3,a)` 保留不确定性。

| 结果（论文，未实测） | 数值 | 说明 |
|---|---|---|
| 数据 | 公开 Lanelet2 for nuScenes **15,981 llets**（Boston Seaport、Singapore Holland Village/One-North/Queenstown）；本地故障多发数据集 **~1,000 llets**；上下文标签 80% train/20% test；50 bootstrap subsamples | 地图/数据未下载；公开 nuScenes llet 为自动生成，故障分布与本地不同 |
| 拓扑故障 | 本地：**27 unconnected llets**（均应连接）、**10 misconnections**（边界错标/双向路建成单 llet）、**24 invalid boundary count**；nuScenes：**6 misconnections +4 semiconnected llets**；无 crossing-boundary 样本（用人工构造 llet 验证检测） | dmax=2m/αmax=30°；拓扑规则检查 |
| 几何故障 | 故障 llet 平均组合异常分更高，但与正确 llet 分布重叠，**不能仅靠平均分清晰分离**；阈值降低时因正确 llet 占绝大多数，precision 快速下降；bootstrap 不确定性示例 u_L=0.020、u_M=0.002 | Fig5 分数直方图/阈值曲线；Fig6 nuScenes top 几何失败；Fig3 Beta PDF ± bootstrap |
| 上下文故障 | 总体 test **accuracy 0.9207、precision 0.9164、recall 0.9207、F1 0.9183**；incorrect 类 **recall 0.6707**；错误放置 vs occupied 难分（两数据集均如此） | Fig7 混淆矩阵；unknown/free/occupied 识别较好；外部 occupancy grid 必需 |
| 分层框架 | 每 llet 融合三类 opinion 得到总体功能 opinion；Fig8 ternary heatmap 呈两簇：故障 llet 左下低不确定性，功能 llet 右侧更分散（由 deduction 保留的不确定性） | 总体功能 iff 三类别均 functional；无闭环驾驶验证 |

---

## 3. 代码级审计/CPU 检查/许可/边界

1. **SL-MAP 可用性**：无官方 SL-MAP repo/代码/数据（GitHub 标题检索 0；论文无 SL-MAP 代码链接）；唯一相关公开代码是论文引用的通用 **SUBJ** 库（commit `6e36923...`, 2025-06-01, 29 files/184KB, MIT ©2025 FZI）；snapshot 存 `code_subj/`（CMakeLists、pyproject、README/LICENSE、include/subj/*.h、src/*.cpp、pysubj 绑定、examples、etc/subj_icon.svg、subjConfig.cmake）。**SUBJ 不是 SL-MAP 实现**，不包含 lanelet/HD map 评估代码或数据集。
2. **CPU 静态检查**：29 files；2 Python 文件 AST 解析通过；`LICENSE` MIT 文本验证；`pyproject.toml` 声明 license MIT、build 依赖 scikit-build-core/pybind11；`include/subj/Operators.h` 声明 `normalMultiplication`/`deduction`，`src/SubjPythonBindings.cpp` 绑定二者（及 BinomialOpinion/MultinomialOpinion）；README 要求 C++11/CMake/Eigen3.3/pybind11；本机有 cmake/g++ 但**缺 Eigen3 头文件、pybind11、scikit-build**，未构建/未运行 pySUBJ；输出见 `cpu_check_output.txt`；`test_sl_map_contract.py` 静态检查无 pycache；无 GPU/CARLA/权重/数据。
3. **许可/边界**：SL-MAP paper arXiv nonexclusive-distrib 1.0 + IEEE ©2026 personal-use notice；SL-MAP 代码/数据未发布（无许可可复用）；外部 SUBJ MIT（保留版权/许可）；Lanelet2/nuScenes 地图、scikit-learn 等上游条款独立；只有 lanelet 地图、本地 ~1,000 llets 小数据、公开自动生成 llet 故障少、几何分数重叠/精度下降、上下文 incorrect recall 0.6707、需可信 occupancy grid、无闭环驾驶/安全认证；**非 CARLA/planner/fixed-rig6V/S5**。

---

## 4. 对 S7/S5 的判断

**S7/S5：HD 地图可靠性/不确定性评估 watchlist，不是部署候选/教师。**
- 可借鉴：① 地图故障分类框架（拓扑 4 检查、几何离群、上下文栅格对比）适合用于 S7/S5 地图质量/健康监控设计；② 主观逻辑 opinion `(b,d,u,a)` 显式建模“无知识”的不确定性，bootstrap 估计不确定性、分层 normal multiplication/deduction 输出逐 llet 及整体功能声明，可作为 planner 地图可信度/降级策略输入；③ 地图局部故障时仍保持大部分区域可用的细粒度评估思想。
- 不可直接用于 S7/S5：非规划器/控制器/CARLA 模型；无 S5 work-zone/LEAD；无 fixed-rig6V/传感器；**SL-MAP 代码/数据未公开**（仅 SUBJ 通用库）；需 lanelet 地图+可信 occupancy grid；本地数据集小、上下文错误放置 recall 低、几何分数重叠；无闭环安全验证；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_sl_map_contract.py` 已运行通过（读 snapshot/论文/SUBJ 库静态事实；无 SL-MAP 代码/数据可运行，无 GPU/CARLA/权重/数据）：

```text
OK: SL-MAP paper + external SUBJ library static contract check (CPU only).
  arXiv 2612.16599v1 (2026-12-10, 8 pages/8 figures/no tables, cs.RO; arXiv nonexclusive-distrib 1.0 + IEEE © notice; ITSC 2026 accepted/presented; FZI/KIT)
  no official SL-MAP repo/code/data (GitHub search title 0); external SUBJ library subj commit 6e36923 (2025-06-01, 29 files/184KB, MIT) snapshot under code_subj/; 2 Python files AST-parsed
  method lanelet HD-map faults: 4 topological checks (dmax2m/αmax30°), geometric iForest100+LOFk30+logistic+bootstrap50 Beta/W2, contextual occupancy-grid RF (sb=sf+0.85so+0.5su)+bootstrap, normal multiplication+deduction hierarchy
  results local 27 unconnected/10 misconnections/24 invalid boundary counts; nuScenes 15,981 llets 6 misconnections/4 semiconnected; contextual accuracy0.9207/precision0.9164/recall0.9207/F1 0.9183/incorrect recall0.6707
  SUBJ Operators.h declares normalMultiplication/deduction & Python bindings bind both, but local Eigen3/pybind11/scikit-build absent -> not built; no SL-MAP code/data; not CARLA/planner/6V/S5; HD-map reliability watchlist; 未实测
```

事实/外部库文件：`repos/ad_models/sl_map/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,repo_tree.txt,cpu_check_output.txt,code_subj/...}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.16599v1、8页/8图、arXiv nonexclusive + IEEE ©、ITSC 2026 accepted/presented、作者/单位；
- SL-MAP 方法/公式/数据/论文结果（拓扑/几何/上下文/分层）；
- 无 SL-MAP repo/代码/数据；仅外部 SUBJ MIT 库（commit 6e36923、29 files、MIT、normalMultiplication/deduction 声明与 Python 绑定）；本机缺 Eigen3/pybind11/scikit-build 未构建；无 CARLA/S7/S5 边界。

### 没证明

- SL-MAP 方法复现（代码/数据未发布）；SUBJ 构建与 pySUBJ 运行；Lanelet2/nuScenes/本地数据集；S7 fixed-rig 或 S5 work-zone 迁移；闭环驾驶验证/安全认证；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.16599>
- <https://github.com/fzi-forschungszentrum-informatik/SUBJ>（外部通用库，MIT，已静态 snapshot）
- `repos/ad_models/sl_map/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code_subj/...}`
- `experiments/ad_models/test_sl_map_contract.py`
