# HROD：通过语义变量选择检测危险相关分布外状态（Georgia Tech/Komatsu；离线 VLM 选变量 + 每危险 kNN + conformal 阈值；模拟推土机/挖掘机/装载机；arXiv nonexclusive；Code coming soon；safety-monitor/OOD watchlist）

更新：2026-12-16  
来源：arXiv **2612.24829v1**（2026-12-15；cs.RO 主类 + cs.AI + cs.LG；abs comments **15 页/8 图/6 表**；HTML TABLE I–VI 已解析；paper **arXiv nonexclusive-distrib 1.0**；Preprint，无 journal reference）；作者 Ryota Ozaki（Georgia Institute of Technology；Komatsu Ltd.）、Shreyas Kousik（Georgia Institute of Technology；Robot Danger Lab）；项目页 `https://hazard-relevant-ood-detection.github.io/` 标明 **Preprint / Code (coming soon)**；无代码 repo URL；GitHub 精确标题检索 HROD **0 匹配**（2026-12-16）；项目页页脚/模板链接 CC BY-SA 4.0；snapshot 仅 4 元数据文件；无代码/权重/数据/模拟器/GPT API/GPU/CARLA 本地运行（**未实测**）。  
结论先行：HROD 是**面向安全机器人运行时监控的危险相关分布外（hazard-relevant OOD）检测框架**（非 planner/CARLA 环境）：只用安全专家数据时，传统 OOD 检测器会对任何偏离专家分布的观测报警，包括与物理安全无关的偏离（如发动机转速噪声），导致不必要急停；HROD 的目标是**优先检测危险相关 OOD、减少危险无关 OOD 误报**。离线阶段：① **VLM（实验中 GPT-6.1 Sol）**读取 system/user prompt、自然语言任务描述与安全专家演示视频帧，识别任务特定危险 `j=1..m`，并为每个危险通过二值选择矩阵 `1_j∈{0,1}^{d_j×d}` 选择需监控的小观测变量子集；② 对每个危险仅在该子空间内从安全专家轨迹构造 **kNN OOD 检测器**：归一化特征 `φ_j(o)=diag(σ_j)^-1(1_j o−μ_j)`，分数 `r_j(o)=(1/(k d_j))Σ_{z∈N_j(o)}||φ_j(o)−z||²`；③ 用 **conformal prediction** 校准阈值 `q_j`（`α_step=0.05`、`α_traj=0.01`、`k=1`），在轨迹级可交换性下给出有限样本边际覆盖保证，限制机器人按专家数据运行时的误报。在线阶段：每个观测由各危险专用检测器打分，输出用**逻辑 OR** 合并；**VLM 只离线使用**，避免在线推理延迟。基线/消融：**All-kNN** 监控全部观测变量；**VLM-Constraint**（受 Code-as-Monitor 启发）让 VLM 生成数值约束与 Python 检查器（同 prompt/演示视频）；**Merged detector** 消融。三个模拟重机械任务：**bulldozer bulk-pushing**、**excavator loading**、**wheel-loader load-carrying**。结果（论文，未实测）：**Table IV VLM 识别的危险与选择变量**——推土机 cliff_departure→position_x,z、longitudinal_overturn→orientation_pitch；挖掘机 bucket_dump_bed_collision→bucket_to_bed_vector_x,y,z、attachment_cabin_collision→boom/arm/bucket cylinders；装载机 loader_body_obstacle_collision→front_axle_position_x,y/front_body_yaw/steering_angle、bucket_obstacle_collision→bucket_position_x,y,z、bucket_roof_collision→bucket_position_x,z、bucket_ground_strike→bucket_position_z/bucket_tilt_cylinder、loader_body_bed_collision→front_axle_to_goal_vector_x,y/front_body_yaw、bucket_bed_wall_collision→bucket_to_bed_vector_x,y,z/front_body_yaw/bucket_tilt_cylinder（VLM 还识别了额外/可能不可能的 hazard，例如 longitudinal_overturn vs 51.45° 牵引损失、attachment_cabin_collision 被仿真几何认为不可能）。**检测**：HROD 在全部三个实验检测到**所有 hazard onsets**；All-kNN 在两个推土机场景都漏掉 hazard onsets，且在挖掘机/装载机的危险无关 OOD 上**几乎所有/全部时间步**报警；HROD 在每个实验的危险无关 OOD 上比 All-kNN 误报更少，但**减少而非消除**（间接耦合：挖掘机挖斗/床运动改变 bucket_to_bed_vector；装载机行驶速度改变 pose/steering 组合下的被选变量分布）。**bucket_roof_collision**：VLM 联合选择 bucket_position_x 与 bucket_position_z，Bxz-kNN 对全部 pre-hazard OOD 和全部 hazard onsets 报警；仅看 z 的 Bz-Tilt-kNN 只对 **69.16%** pre-hazard OOD 报警，并漏掉 **16.50%** hazard onsets；All-kNN 在该场景与 HROD 相当，但在危险无关 OOD 上几乎全步报警。**VLM-Constraint 失败**：在三个实验都漏掉所有 onsets；推土机生成 `|orientation_pitch|≤60°`，而履带在 **51.45°** 失牵引，且未生成 cliff-edge 约束→零检出；挖掘机生成 `||bucket_to_bed_vector||≥0.75m`，但斗与床在范数仍 **2.960m**（约 4×阈值）时已接触，测试中从未低于阈值→零检出；装载机生成 7 条约束，仅 roof-overlap 约束 `d_r(p_b)>0.75m ∨ g_r(z_b)>0.35m` 触发了所有报警，但实际斗上点距屋顶 footprint 为 **0.20–0.90m**（VLM 假设的斗几何过小）→漏检；HROD 数据校准阈值检出 VLM 阈值漏掉的危险。**Table V 每步计算时间（ms，bulldozer/excavator/wheel loader）**：VLM-Constraint 0.002/0.003/0.038；All-kNN 35.899/71.412/28.891；Merged detector（abl.）22.697/22.597/21.600；**HROD 33.397/33.988/75.088**；**Table VI 校准阈值**示例：Bulldozer All-kNN d=17 q=0.208、xz-kNN d=2 q=9.60e-4、θ-kNN d=2 q=3.79e-6；Excavator All-kNN d=35 q=0.299、BtB-kNN d=3 q=1.30e-2 等。局限：**强依赖 VLM 的危险识别/变量选择**；VLM 未预见危险除非体现在其他危险所选变量中；简单 prompt 限制覆盖和精度（未来可加 LLM FMEA/STPA）；当前 kNN 仅在所选变量上计算，不适合图像或地形高度图等高维输入；仅 3 个模拟任务（bulldozer/excavator/wheel loader），实机未来；危险无关 OOD 误报减少但不为零；HROD 装载机 75.088ms/步；VLM-Constraint 阈值不可靠；VLM 识别不必要/不可能危险；GPT-6.1 Sol 为离线专有 API；**Code coming soon 无公开 repo/权重/数据**；paper arXiv nonexclusive vs 项目页 CC BY-SA 4.0 链接；非汽车/AD planner/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 road work-zone/VRU/LEAD；无本地运行。**S7/S5 安全监控/危险相关 OOD watchlist**（离线 VLM 语义危险识别与变量选择、每危险 kNN+conformal 覆盖率阈值、在线逻辑 OR、区分危险相关与无关 OOD、检出 VLM 数值约束漏检；可借鉴 S5 施工/重机械/工作区安全过滤与 S7 运行时 hazard/干预监控；非 S7 fixed-rig 可部署/S5 教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **HROD: Hazard-Relevant Out-of-Distribution Detection via Semantic Variable Selection** |
| arXiv/状态 | **2612.24829v1**（2026-12-15；cs.RO/cs.AI/cs.LG；abs comments **15 页/8 图/6 表**；paper **arXiv nonexclusive-distrib 1.0**；Preprint；无 journal reference） |
| 作者/单位 | Ryota Ozaki（Georgia Institute of Technology；Komatsu Ltd.）、Shreyas Kousik（Georgia Institute of Technology；Robot Danger Lab） |
| 项目页/代码 | `https://hazard-relevant-ood-detection.github.io/` 显示 **Preprint / Code (coming soon)**；无代码 repo URL；GitHub 精确标题检索 **0**（2026-12-16）；项目页页脚/模板链接 CC BY-SA 4.0；snapshot 4 元数据文件；外部 GPT-6.1 Sol/simulator/robotics 条款独立 |
| 运行/数据 | 离线 GPT-6.1 Sol VLM 读任务描述+安全演示视频→ hazards/变量子集；每危险 kNN（归一化所选子空间）+ conformal 阈值（α_step.05/α_traj.01/k=1）+ 在线逻辑 OR；模拟推土机 bulk-pushing/挖掘机 loading/装载机 load-carrying；无本地模拟器/API/GPU/CARLA |

---

## 2. 方法/结果（论文，未实测）

- **方法/协议**：见上（离线 VLM 选 hazard/变量；kNN 分数与 conformal 阈值；在线 OR；All-kNN/VLM-Constraint/Merged detector 基线；H1/H2/H3）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| 检测（Tables I–III） | HROD 在 3 实验检出全部 hazard onsets；All-kNN 漏推土机两场景 onsets、且挖掘机/装载机危险无关 OOD 上最多/全部时间步报警；HROD 减少但未消除危险无关误报 | 变量选择+数据校准阈值有效；间接耦合仍误报 |
| bucket_roof_collision | Bxz-kNN 全部 pre-hazard OOD/全部 hazard onsets 报警；Bz-Tilt-kNN 仅 69.16% pre-hazard、漏 16.50% onsets | 联合监控 x+z 必要 |
| VLM-Constraint 失败 | pitch≤60° vs 失牵引 51.45°（无 cliff 约束，零检出）；vector≥0.75m 但接触时 2.960m（零检出）；装载机 roof 约束实际斗点 0.20–0.90m | VLM 阈值不可靠；HROD 数据校准检出 |
| Table IV hazards/变量 | 推土机 2、挖掘机 2、装载机 6；cliff_departure→position_x,z、longitudinal_overturn→orientation_pitch、bucket_to_bed_vector、boom/arm/bucket cylinder、front_axle_position/front_body_yaw/steering_angle、bucket_position x/y/z、x/z、z/tilt cylinder、front_axle_to_goal_vector、bucket_to_bed_vector/front_body_yaw/bucket_tilt_cylinder | VLM 额外/不可能 hazard 存在 |
| Table V/VI 计算/阈值 | 每步 ms P/E/W：VLM-Constraint .002/.003/.038；All-kNN 35.899/71.412/28.891；merged 22.697/22.597/21.600；**HROD 33.397/33.988/75.088**；conformal 阈值示例 All-kNN q .208/.299、BtB-kNN q1.30e-2 | VLM 离线；在线 HROD 33–75ms |
| 局限 | VLM hazard 覆盖/prompting；kNN 不适合高维图像/地形；仅 3 个模拟重机械任务；间接耦合误报仍存；装载机 75ms/step；Code coming soon 无代码/权重/数据；非 automotive/AD planner/CARLA0.9.16/B2D/fixed-rig6V/S5/VRU | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：arXiv abs/HTML 有项目页 `https://hazard-relevant-ood-detection.github.io/` 但无代码 repo URL；项目页显示 **Preprint / Code (coming soon)**、prompts/computation table；GitHub 精确标题检索 HROD **0 匹配**（2026-12-16）；snapshot 仅 4 元数据文件；`test_hrod_contract.py` 通过；paper **arXiv nonexclusive-distrib 1.0**；项目页页脚/模板链接 CC BY-SA 4.0；外部 GPT-6.1 Sol/模拟器/Code-as-Monitor/robotics 数据条款独立；无代码/权重/数据/本地运行。
2. **代码级边界**：无代码可 AST/执行/复现；Table I–VI/预测与阈值/计算时间仅论文报告；无法复现模拟器、专家数据、VLM prompt 或 conformal kNN。
3. **边界**：三个模拟重机械（推土机/挖掘机/装载机）安全监控方法，非汽车/AD planner/控制/6×2/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 道路 work-zone/VRU/LEAD；依赖离线 GPT-6.1 Sol；kNN 不适合高维图像/地形；无 S7/S5 部署。

---

## 4. 对 S7/S5 的判断

**S7/S5：安全监控/危险相关 OOD watchlist，不是部署候选/教师。**
- 可借鉴：① 区分 hazard-relevant 与 hazard-irrelevant OOD，避免对所有分布偏移急停；② 离线 VLM 识别任务特定 hazard 并选小变量子集，在线不调用 VLM（避免推理延迟）；③ 每个 hazard 专用 kNN + conformal 数据校准阈值（有限样本覆盖），最后逻辑 OR；④ 变量联合选择（bucket x+z）体现多变量组合 hazard，单独变量漏检 16.50%；⑤ 对照 VLM-Constraint 暴露 VLM 数值阈值幻觉（60° vs 51.45°、0.75m vs 2.960m、斗几何假设过小），支持“VLM 决定监控什么、数据决定阈值”；⑥ 计算时间/消融/局限透明。
- 不可直接用于 S7/S5：仅模拟重机械 3 任务，非道路自动驾驶/CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone/VRU/LEAD；依赖 VLM hazard 覆盖与高维输入限制；无代码/权重/数据（Code coming soon）；非 S7 planner/S5 教师；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_hrod_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/项目页/元数据，无代码/模拟器/GPT API/GPU/CARLA）：

```text
OK: HROD paper/project-page metadata/license contract check (CPU only).
  arXiv 2612.24829v1 (2026-12-15, cs.RO/cs.AI/cs.LG; 15 pages/8 figures/6 tables per abs comments; arXiv nonexclusive-distrib 1.0; Preprint; Georgia Tech/Komatsu Ltd.; project page)
  paper/project-page only: https://hazard-relevant-ood-detection.github.io/ says Preprint / Code (coming soon); no code repo URL; GitHub exact-title search 0; snapshot 4 metadata files; no code/weights/data/simulator/GPT API/GPU/CARLA
  method: offline VLM (GPT-6.1 Sol) reads task description + safe expert demo video, identifies hazards and selects small observation-variable subsets; per-hazard kNN detector in normalized selected subspace + conformal thresholds (alpha_step .05/alpha_traj .01/k=1); online logical OR; VLM offline only; tasks simulated bulldozer bulk-pushing/excavator loading/wheel-loader load-carrying
  results (paper): HROD detects every hazard onset all 3 tasks; All-kNN misses onsets in both bulldozer scenarios and alarms most/all steps on hazard-irrelevant OOD in excavator/wheel loader; HROD reduces but does not eliminate hazard-irrelevant false alarms; bucket_roof_collision Bxz-kNN all pre-hazard OOD/onsets vs Bz-Tilt-kNN 69.16% pre-hazard/missed16.50% onsets; VLM-Constraint missed all onsets (pitch<=60deg vs traction loss51.45deg; vector>=0.75m while contact at2.960m; wheel-loader bucket 0.20-0.90m from roof footprint vs assumed); TableV time ms per step VLM-Constraint .002/.003/.038, All-kNN35.899/71.412/28.891, merged22.697/22.597/21.600, HROD33.397/33.988/75.088; TableIV hazards/selected variable subsets; TableVI conformal thresholds
  caveats VLM hazard coverage/prompting; kNN not for high-dim images/terrain; only 3 simulated construction-machine tasks; indirect coupling false alarms remain; HROD wheel-loader 75.088ms/step; GPT-6.1 Sol proprietary offline; Code coming soon no code/weights/data repo; not automotive/AD planner/CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone/VRU; safety-monitor/hazard-relevant OOD watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/hrod/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.24829v1、cs.RO/cs.AI/cs.LG、15 页/8 图/6 表、arXiv nonexclusive-distrib 1.0、Preprint、Georgia Tech/Komatsu Ltd.、项目页；
- 项目页 Code coming soon、无代码 repo、GitHub 检索 0、snapshot 4 元数据文件、无代码/权重/数据/模拟器/GPT API；
- 方法/Table I–VI/VLM-Constraint 失败/hazard 变量/局限与无 automotive/CARLA0.9.16/B2D/fixed-rig6V/S5/VRU 边界。

### 没证明

- 代码/模拟器/专家数据/GPT-6.1 Sol 复现、Table I–VI/监测性能/计算时间复现、实机/道路/施工区迁移、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.24829>
- <https://hazard-relevant-ood-detection.github.io/>
- `repos/ad_models/hrod/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_hrod_contract.py`
