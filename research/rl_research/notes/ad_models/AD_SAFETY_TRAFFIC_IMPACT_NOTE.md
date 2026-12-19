# AD Safety Assessment Vehicle-to-Traffic Impact / An approach to use safety assessment results at vehicle level to determine the safety impact at traffic level（arXiv 2612.28951v1；eess.SY；2026 ITS World Congress Oct. 19-23 2026 Gangneung South Korea；Olaf Op den Camp/Kingsley Adjenughwure；paper CC BY 4.0；无 HTML/PDF 下载、无代码/数据/权重/项目页；GitHub 精确标题/approach 搜索 0；snapshot 4 metadata files only；AD 车辆级 type-approval→交通级安全影响政策方法 watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.28951v1**（提交 2026-12-17T15:40:46Z；eess.SY；无 comments；journal ref **2026 ITS World Congress, Oct. 19-23, 2026, Gangneung, South Korea**；无 DOI；**无 arXiv HTML（HTTP 404）**；PDF 未下载，页数/图/表未本地核验；paper **CC BY 4.0**）；2 作者 **Olaf Op den Camp**、**Kingsley Adjenughwure**（abs 未打印单位；仅 masked view email）；无项目/代码/数据/权重/HTML URL；2026-12-19 GitHub 精确标题/approach 搜索 **total_count 0**；**snapshot 4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）；无数据/权重下载；**未实测**。

结论先行：这是一篇 **AD 安全评估政策/方法论论文**（非模型/非代码）：当前 ADS（Automated Driving Systems）开发覆盖不同功能与自动化等级，法规/标准正在起草，车辆主管机构的认证/type approval 安全评估方法主要关注**车辆或车辆系统级**安全性能，并据此在法规约束内批准上路；但**未考虑交通级（traffic level）安全影响**，使部级政策制定者难以充分支持大规模公开道路部署。论文提出一种**利用车辆级安全评估结果（如 type approval 产出）确定交通级安全及其他相关影响**的方法，以在可能很大的市场渗透率下，为政策制定者提供关于自动驾驶车辆大规模部署的**定量证据**；描述方法步骤，并讨论 type-approval 主管机构、安全专家与政策制定者在实施过程中的未来协作路径。局限/边界：abs-only 审计（无 HTML/HTTP 404、未下载 PDF，全文/图/表/单位未核验）；摘要未给出数值结果/案例/验证指标/不确定性分析；无代码/数据/权重/软件；概念/政策方法而非可部署模型、planner 或 CARLA/fixed-rig6V/S5/LEAD 教师；所有内容仅来自 abs abstract，**未实测**。**S7/S5 AD 安全评估/车辆级 type-approval→交通级影响政策方法 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **An approach to use safety assessment results at vehicle level to determine the safety impact at traffic level** |
| arXiv/状态 | **2612.28951v1**（2026-12-17T15:40:46Z；eess.SY；无 comments；journal ref 2026 ITS World Congress, Oct. 19-23 2026, Gangneung, South Korea；无 DOI；无 HTML；paper CC BY 4.0） |
| 作者/单位 | Olaf Op den Camp、Kingsley Adjenughwure；abs 未打印单位；仅 masked view email |
| 项目/代码/许可 | 无项目/代码/数据/权重/HTML URL；GitHub 搜索 0；snapshot 4 metadata files only；paper CC BY 4.0；无 repo/LICENSE |
| 方法/评测 | 方法论/approach：vehicle-level safety assessment/type approval→traffic-level safety & related impacts（大市场渗透率）；方法步骤+未来协作；**无数值结果/无代码/未实测** |

---

## 2. 方法/范围（arXiv abs abstract，**未实测**）

- **Problem**：ADS 安全评估/type approval 聚焦车辆/车辆系统级安全，批准在法规约束内上路；交通级安全影响未纳入，部级政策制定者难支持大规模部署。
- **Proposal**：用车辆级安全评估结果（如 type approval）确定交通级安全及其他相关影响，在潜在高市场渗透率下提供定量证据。
- **Scope**：描述方法步骤；讨论 type-approval 主管机构、安全专家、政策制定者未来协作实施路径。
- **局限**：abs-only 无 HTML/PDF；摘要无数值结果/案例/验证/不确定性；无代码/数据；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 repo/项目页/代码/数据/权重；arXiv abs 无软件 URL；2026-12-19 GitHub 精确标题/approach 搜索 **total_count 0**；**snapshot 4 元数据文件仅**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）。
2. **CPU-only 审计（2026-12-19）**：abs metadata/abstract only；无 arXiv HTML（HTTP 404）；无 PDF 下载；无代码可执行；无 AD/车辆/交通仿真或政策分析/GPU/CUDA/CARLA 运行；无 caches；`test_ad_safety_traffic_impact_contract.py` 通过。
3. **许可**：paper **CC BY 4.0**；无 repo/LICENSE；外部 ADS/type-approval 文献与法规条款未下载。
4. **边界**：仅 AD 安全评估/交通级政策方法论；非 AD 策略/planner/CARLA 环境；无 CARLA0.9.15/0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：AD 安全评估/车辆级 type-approval→交通级安全影响政策方法 watchlist；不是策略/教师。**
- 可借鉴：车辆级安全评估结果向交通级影响的映射问题框架；高市场渗透率下的定量政策证据需求；type-approval 主管机构/安全专家/政策制定者协作路径；提醒 S7/S5 闭环指标与交通级安全/政策评估的层级差异。
- 不可直接用于 S7/S5：无模型/算法/代码/数据；无 `traffic-level` 指标/实验/验证；abs-only 无全文；无 AD 驾驶/规划/CARLA/fixed-rig6V/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_ad_safety_traffic_impact_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`commits.txt`、`cpu_check_output.txt`；无 caches。
- 关键事实、abs-only/无 HTML/CC BY 4.0、GitHub 搜索 0、未实测、路线断言通过。
