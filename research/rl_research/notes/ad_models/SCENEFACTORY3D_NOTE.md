# SceneFactory-3D：GPU 批处理物理基础多智能体驾驶模拟器 + 匹配物理反事实施工区安全评测（RIT/CityU HK/NYU；Isaac Lab DirectRLEnv + Newton XPBD，逐轮接触轮胎/悬架力；空间变化摩擦 + 每世界 3D 高度场；21 摩擦/坡度条件 × 1,024 匹配 12 车世界；~259,000 rollouts；paper CC BY 4.0；代码 SmallWorldLab/SceneFactory_3D 404 未发布；静态项目页 repo 无根 LICENSE；S5/S7 安全评测环境/反事实方法 watchlist）

更新：2026-12-17  
来源：arXiv **2610.02874v2**（v1 2026-10-02；v2 2026-10-13；cs.RO + cs.MA；no comments/journal ref；HTML **18 编号表/6 图**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；作者 Yicheng Zhu（Rochester Institute of Technology）、Linfeng Tian（City University of Hong Kong）、Tianmu Zhao（New York University）、Yang Chen（RIT）、Fan Zuo（NYU）、Tao Li（CityU HK）、Zilin Bian（NYU）；代码链接 `https://github.com/SmallWorldLab/SceneFactory_3D` **HTTP 404/未发布**（项目页 README 称计划 `SmallWorldLab/SceneFactory_3D` main MIT，页面/CHECKLIST 明确 code not released yet）；项目页静态 repo **`SmallWorldLab/Scenefactory_3D_site`** main commit **`1104e2f4629e579775b9a69a384742a1ae8bc027`**（2026-10-24T03:30:40Z "State everywhere that the code is not released yet"；created 2026-10-02T15:58:00Z；pushed 2026-10-24T03:30:41Z；API size 24,389KB；0 stars/0 forks；**无根 LICENSE**/API None；tree **50 entries/40 blobs/13,566,928B raw**：静态 HTML/CSS/JS、README/CONTENT_CHECKLIST/ASSET_SOURCES/TEMPLATE_ATTRIBUTION、图片/视频、`tools/vehicle_demos/{render.html,render.py,simulate.py}` 演示工具，无模拟器/训练/评测代码或权重）；snapshot 仅 **4 元数据文件**（FACTS.json、repo_audit.json、ABSTRACT.md、SOURCE.md；paper/project-site 约定无 code/、无 cpu_check_output.txt）；相关早期父 repo **`SmallWorldLab/SceneFactory`**（MIT；commit `c9895ca641ea9851020daf305ab8a3349b497f89` 2026-11-06；created 2026-01-20；size 8,818KB；5 stars；tree 178 entries/162 blobs/6,558,085B；Isaac Sim 5.1.0/Isaac Lab 0.54.3/Python3.11/PyTorch2.7；2×1,868,171B checkpoints；不含 WOMD 场景数据）是独立旧系统，**不是 SceneFactory-3D 发布**，仅记录未快照；未下载代码/权重/数据/PDF，未跑 GPU/Isaac Lab/Newton/CARLA（**未实测**）。

结论先行：现有驾驶模拟器多用行为/运动学规则或简化物理，忽略轮胎-道路接触物理，难以刻画恶劣道路/环境如何改变车辆执行并传播到交通。**SceneFactory-3D** 是 **GPU 批处理、物理基础的多智能体驾驶模拟器**：车辆通过每个车轮接触点的悬架/摩擦受限力执行加减速与转向命令；空间变化摩擦、每世界 3D 高度场、重力与刚体接触共同决定车轮运动与底盘碰撞；每世界地形隔离 + GPU 批处理实现**匹配物理反事实**（交通场景/控制器/初始状态/路线固定，仅道路条件变化）。基准约 **259,000 次 12 车世界 rollout**；**21 个摩擦/坡度条件**（参考 + 8 摩擦 0.70/0.50/0.35/0.25/0.18/0.12/0.08/0.05 + 8 坡度 + 4 坡度-摩擦组合）；Tier 1 经典 IDM-17/PDM-Closed-17 在 32 世界；Tier 2 三类学习策略（Frozen L0、地形训练无 preview 的 L0-T、带摩擦/坡度 preview 的 L1）×4 seeds 在每条件 **1,024 个匹配 12 车世界**。物理/运行：Isaac Lab DirectRLEnv + Newton XPBD（无渲染、CUDA graphs、240Hz 物理/60Hz 执行；自由刚体底盘+4 条 raycast 悬架腿+旋转车轮；Warp kernel 计算悬架/轮胎/驱动/制动/转向/阻力；canonical routes 0.5m 重采样；Python3.12/PyTorch2.10/CUDA12.8/Isaac Lab commit 28a37ce overlay/RTX PRO 6000 Blackwell Max-Q 96GB）。结果（论文 HTML，未实测）：**摘要/口径差异**——HTML 摘要/引言称摩擦 1→0.18 时车辆通行率下降 **18%**、驾驶风险增加 **29%**；arXiv abs 页面摘要则称安全通过施工区的车辆比例在学习策略上下降 **6–90 个百分点**（经典规划器 18–19 个百分点）、近碰撞更频繁（两处表述不一致，均记录）；**Table 1 Tier2 有效通行率 参考/Δμ=.35/Δμ=.18/Δμ≤.08/Δgrade/TTC<1.5s/速度**：Frozen L0 0.81/−0.27/−0.57/−0.69/−0.05/0.06/16.3；L0-T 0.87/−0.12/−0.49/−0.70/−0.03/0.15/14.9；L1 0.86/−0.05/−0.26/−0.65/−0.06/0.07/14.8；Tier1（32 世界）IDM-17 0.68/−0.01/−0.18/−0.46/−0.08/0.46/11.6；PDM-Closed-17 1.00/−0.06/−0.19/−0.47/−0.04/0.01/11.3。**Table 11 扩展性**（3 重复均值）：64 世界 0.15s loop log/0.10s log+safety、27.0M vehicle-steps/s、0.56GB、效率 1.00；128 0.30/0.19、27.0M、1.10GB、1.00；256 0.59/0.39、26.9M、2.18GB、1.00；512 1.15/0.75、27.3M、4.35GB、0.99；**1,024 世界 2.24/1.40s、28.4M vehicle-steps/s、8.67GB、效率 0.95**。审计/边界：`test_scenefactory3d_contract.py` 通过；paper HTML 解析 18 编号表/6 图；项目页静态 repo 元数据/README/CONTENT_CHECKLIST/commits 已核对；代码链接 `SceneFactory_3D` 404；无模拟器代码/权重/场景数据下载；无 GPU/Isaac Lab/Newton 运行。局限：模拟器 verified but not calibrated；单一封道几何/单一策略架构/无噪声特权 preview/4 seeds 无法分辨家族差异；模拟器安全度量不等同真实道路安全；代码/权重尚未发布；静态项目页 repo 无根 LICENSE；需 Isaac Lab/Newton/RTX PRO 6000 96GB；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD。**S7/S5：S5/S7 安全评测环境/反事实方法 watchlist**（匹配物理反事实仅改摩擦/坡度、每世界地形隔离、施工区封道基准对 S5/S7 道路条件安全评测设计有参考价值；不是部署策略/教师，不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback、S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **SceneFactory-3D: Lifting 2D Traffic Scenes into 3D Physical Counterfactuals for Scalable Physically Grounded Safety Evaluation** |
| arXiv/状态 | **2610.02874v2**（v1 2026-10-02/v2 2026-10-13；cs.RO/cs.MA；no comments/journal ref；HTML 18 编号表/6 图；PDF 未下载；paper CC BY 4.0） |
| 作者/单位 | Yicheng Zhu、Yang Chen（RIT）；Linfeng Tian、Tao Li（CityU HK）；Tianmu Zhao、Fan Zuo、Zilin Bian（NYU） |
| 代码/许可 | `SmallWorldLab/SceneFactory_3D` **404/未发布**（计划 MIT）；项目页静态 repo `SmallWorldLab/Scenefactory_3D_site` main commit `1104e2f4629e579775b9a69a384742a1ae8bc027`（2026-10-24；API size 24,389KB；**无根 LICENSE**；50 entries/40 blobs/13,566,928B；静态站点+车辆演示工具）；相关旧父 repo `SmallWorldLab/SceneFactory` MIT（commit `c9895ca6...`；178 entries/162 blobs/6,558,085B；含 2×1.87MB checkpoints；非 3D 发布）；snapshot 4 元数据文件 |
| 方法/评测 | GPU-batched 物理基础多智能体模拟（Isaac Lab DirectRLEnv + Newton XPBD；240Hz/60Hz；轮接触摩擦/悬架；空间摩擦 patch+每世界 3D 高度场；canonical routes；匹配物理反事实）；~259,000 rollouts；21 条件；Tier2 1,024 世界×3 学习家族×4 seeds；Tier1 32 世界 IDM-17/PDM-Closed-17 |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法/评测**：见上（匹配反事实、21 条件、2 tier、结果口径差异、Table 1/11）。

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| 口径差异 | HTML 摘要/引言：摩擦 1→0.18 通行率 −18%、驾驶风险 +29%；arXiv abs 摘要：安全通过比例学习策略下降 6–90pp（经典 18–19pp） | 两处不一致 |
| Table 1 | Tier2 参考/Δμ=.18/Δμ≤.08：Frozen L0 .81/−.57/−.69；L0-T .87/−.49/−.70；L1 .86/−.26/−.65；Tier1 IDM-17 .68/−.18；PDM-Closed 1.00/−.19 | 有效通行率 |
| Table 11 | 64 世界 0.15s/0.10s、27.0M steps/s、0.56GB；1,024 世界 2.24s/1.40s、28.4M steps/s、8.67GB、效率 .95 | RTX PRO 6000 |
| 局限/许可 | verified not calibrated；单一封道/单策略架构/无噪声 preview/4 seeds；模拟器安全≠真实道路；代码/权重未发布；静态站点无根 LICENSE；需 Isaac Lab/Newton/96GB | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：论文代码链接 `SmallWorldLab/SceneFactory_3D` HTTP 404，未发布（项目页 README/CONTENT_CHECKLIST 称计划 MIT、代码链接待发布、planned release `runs/` 12 checkpoints/adapters）；项目页静态 repo `SmallWorldLab/Scenefactory_3D_site` main commit `1104e2f4629e579775b9a69a384742a1ae8bc027`（2026-10-24T03:30:40Z；created 2026-10-02T15:58:00Z；API size 24,389KB；0 stars/0 forks；**无根 LICENSE**；tree 50 entries/40 blobs/13,566,928B：静态 index.html/README/CONTENT_CHECKLIST/ASSET_SOURCES/TEMPLATE_ATTRIBUTION、Bulma/FontAwesome、图片/视频、`tools/vehicle_demos` 渲染/演示脚本；无模拟器/训练/评测代码或权重）；相关旧父 repo `SmallWorldLab/SceneFactory`（MIT；commit `c9895ca641ea9851020daf305ab8a3349b497f89` 2026-11-06；created 2026-01-20；size 8,818KB；5 stars；tree 178 entries/162 blobs/6,558,085B；Isaac Sim 5.1.0/Isaac Lab 0.54.3/Python3.11/PyTorch2.7；含 `checkpoints/dry_trained_iter900.pt`、`weather_exposed_iter900.pt` 各 1,868,171B；WOMD 场景数据需自备）是独立旧系统、不是 SceneFactory-3D 代码，仅记录未快照；无代码/权重/数据下载。
2. **代码级边界**：无 SceneFactory-3D 实现代码/配置/权重，无法 AST/执行/复现；paper HTML + 静态项目页元数据/README/CHECKLIST/commits 审计；`test_scenefactory3d_contract.py` 通过；无 GPU/Isaac Lab/Newton/CARLA。
3. **边界**：模拟器/基准面向 12 车施工区封道物理反事实评测；非 CARLA/非 S7 6V/B2D/S5 runtime/LEAD；无固定 rig 传感器/感知/规划器。

---

## 4. 对 S7/S5 的判断

**S7/S5：S5/S7 安全评测环境/反事实方法 watchlist，不是部署候选/教师。**
- 可借鉴：① 匹配物理反事实设计（同一场景/控制器/路线/初始状态，仅改道路摩擦/坡度，每世界地形隔离并在 GPU 并行）可用于 S5/S7 施工区道路条件安全评测/压力测试方法设计；② 施工区封道任务 + 21 个摩擦/坡度条件 + Tier1/Tier2 统计/冻结 manifest/hash/配对 bootstrap 方法论；③ per-wheel 悬架/摩擦接触、空间摩擦 patch、每世界 3D 高度场比纯运动学规则更细，适合作为道路条件/车辆动力学评测参考；④ 项目页与 CHECKLIST 公开发布计划/代码未发布状态清晰，便于后续跟踪；⑤ 相关旧 SceneFactory MIT repo（Isaac Sim/Lab）提供 GPU 批处理多智能体模拟框架参考。
- 不可直接用于 S7/S5：SceneFactory-3D 代码/权重/checkpoint 未发布（链接 404，计划 MIT）；依赖 Isaac Lab/Newton/CUDA graphs/RTX PRO 6000 96GB；模拟器未标定、单一封道几何/单策略架构/无噪声特权 preview/4 seeds，模拟器安全度量非真实道路安全；非 CARLA0.9.16/B2D0.0.4、无 6V/LiDAR/雷达/fixed-rig、无 S5 runtime ConstructionObstacle/InvadingTurn/active_scenarios/LEAD；静态项目页 repo 无根 LICENSE；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_scenefactory3d_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/静态项目页元数据与许可/口径检查，无代码/权重/数据/GPU/模拟器）：

```text
OK: SceneFactory-3D paper/HTML/project-site metadata/license contract check (CPU only).
  arXiv 2610.02874v2 (v1 2026-10-02/v2 2026-10-13, cs.RO/cs.MA, no comments/journal ref, HTML 18 numbered tables/6 figures, PDF not downloaded, paper CC BY 4.0; Yicheng Zhu/Linfeng Tian/Tianmu Zhao/Yang Chen/Fan Zuo/Tao Li/Zilin Bian; RIT/CityU HK/NYU)
  code: SmallWorldLab/SceneFactory_3D HTTP 404/unreleased (planned MIT per project site); project-site repo SmallWorldLab/Scenefactory_3D_site main commit 1104e2f4629e579775b9a69a384742a1ae8bc027 (2026-10-24T03:30:40Z; created 2026-10-02; API size 24,389KB; NO root LICENSE; tree 50 entries/40 blobs/13,566,928B static site + vehicle demo tools only); related older SmallWorldLab/SceneFactory MIT (commit c9895ca641ea9851020daf305ab8a3349b497f89; 2026-11-06; 178 entries/162 blobs/6,558,085B; 2 checkpoints) is separate parent repo, not SceneFactory-3D; snapshot 4 metadata files; no code/
  method: GPU-batched physics-grounded simulator (Isaac Lab DirectRLEnv + Newton XPBD, 240Hz physics/60Hz actuation, CUDA graphs; raycast suspension + per-wheel friction forces; spatially varying friction patches + per-world 3D heightfields + gravity + rigid contact; per-world terrain isolation; canonical routes 0.5m; matched physical counterfactuals; ~259,000 twelve-vehicle rollouts; 21 friction/grade conditions; Tier2 1,024 matched 12-vehicle worlds per condition x 3 learned families Frozen L0/L0-T/L1 preview x 4 seeds; Tier1 IDM-17/PDM-Closed-17 on 32 worlds)
  results (paper HTML, 未实测): headline discrepancy: HTML abstract/intro friction 1->0.18 passage rate -18% / driving risk +29% vs arXiv abs abstract safe-clearance share falls 6-90pp across learned policies (18-19pp classical planners); Table1 ref/Delta mu=.18/Delta mu<=.08/Delta grade: Frozen L0 .81/-.57/-.69/-.05, L0-T .87/-.49/-.70/-.03, L1 .86/-.26/-.65/-.06; IDM-17 .68/-.18, PDM-Closed 1.00/-.19; Table11 64 worlds 0.15s loop 27.0M vehicle-steps/s 0.56GB; 1,024 worlds 2.24s log/1.40s log+safety 28.4M vehicle-steps/s 8.67GB eff .95
  caveats: simulator verified not calibrated; one lane-closure geometry/one policy architecture/noise-free preview/4 seeds; simulator safety not real-road safety; code/weights unreleased; static site no root LICENSE; requires Isaac Lab/Newton/RTX PRO 6000 96GB (Python3.12/torch2.10/CUDA12.8); no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD; S5/S7 safety-evaluation environment/counterfactual methodology watchlist; not deployable S7/S5 policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测
```

事实文件：`repos/ad_models/scenefactory3d/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`（paper/project-site-only 4 文件，无 code/、无 cpu_check_output）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2610.02874v2、cs.RO/cs.MA、v1 2026-10-02/v2 2026-10-13、no comments/journal ref、HTML 18 编号表/6 图、PDF 未下载、paper CC BY 4.0、7 作者（RIT/CityU HK/NYU）；
- 代码链接 `SmallWorldLab/SceneFactory_3D` 404/未发布（计划 MIT）；静态项目页 repo `SmallWorldLab/Scenefactory_3D_site` commit `1104e2f...`（2026-10-24；无根 LICENSE；50 entries/40 blobs/13,566,928B；静态站点+演示工具）；相关旧父 repo `SmallWorldLab/SceneFactory` MIT（commit `c9895ca6...`；178 entries/162 blobs/6,558,085B；2 checkpoints）非 3D 发布；
- 方法/Table 1/11/口径差异/局限；`test_scenefactory3d_contract.py` 通过；未实测。

### 没证明

- 模拟器代码/权重/场景数据可用性；Isaac Lab/Newton 运行；Tables 1–18/匹配反事实结果复现；口径差异成因；公开代码/权重/接口；CARLA0.9.16/B2D0.0.4/S7/S5/LEAD 迁移。**未实测**。
