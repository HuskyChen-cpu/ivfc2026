# SirenScene：紧急车辆场景下视频世界模型评估基准（RIT 等，8 CARLA 场景/匹配灯光警笛提示/1,160 视频；arXiv nonexclusive；paper-only 无代码；world-model eval/safety-scenario watchlist）

更新：2026-12-16  
来源：arXiv **2612.06567v1**（2026-12-03；cs.CV；26 页/6 图/17 表；paper **arXiv nonexclusive-distrib 1.0**；abs 无 venue/acceptance）；作者 Yang Chen¹、Yicheng Zhu¹、Tianmu Zhao²、Fan Zuo³、Zhenning Li⁴、Tao Li⁵、Zilin Bian*¹（¹Rochester Institute of Technology；²CVS Health；³New York University；⁴University of Macau；⁵City University of Hong Kong）；abs/HTML/PDF 无代码/数据/项目 URL（PDF 提“released code”但未给链接），GitHub 检索 **0 匹配**（2026-12-16），无公开代码/基准数据/权重；snapshot 仅 4 元数据文件；无 GPU/CARLA/视频世界模型生成（**未实测**）。  
结论先行：SirenScene 是**评估图像到视频驾驶世界模型在紧急车辆（EMV）遭遇中是否产生合规交通响应的基准与评测协议**（非 AD 规划器/CARLA 环境）。基准含 **8 个 CARLA 场景 S1–S8**（Town10HD 城市街、Town01 直双车道、Town05 弯双车道 54°、Town10HD 红灯队列、Town04 高速 4 车道/方向分隔、Town04 静止消防车事故现场、Town02 窄街停车、Town10HD 对向 EMV），两种视角：平民行车记录仪 V1 + 高处 chase camera V2（主分析），四种紧急条件：L0 无 EMV、L1 EMV 信号关、L2 仅灯、L3 灯+警笛；L1–L3 匹配输入共享相同首帧/相机/交通，仅提示词中灯/警笛描述不同（不指定周围车辆如何响应）；视频无声，警笛仅文本。**45 个 CARLA 首帧 + 58 个 scene-view-condition 提示**；10 个开源 I2V 模型（HunyuanVideo-1.5、CogVideoX-1.5、SkyReels-V2 14B、Cosmos3-Nano、CogVideoX-5B、Wan2.2 TI2V-5B、SkyReels-V2 1.3B、Wan2.2 A14B、Cosmos-Predict2 2B、LTX-2.5）×58×2 seeds = **1,160 视频**（4.0–7.9s）。评测：用已知 CARLA 道路几何/车道图/相机标定做**地图 grounded 轨迹重建**（GT-seeded SAM2、Metric3D 深度、DROID-SLAM、CenterTrack、Kalman/RTS、SegFormer 路面 mask、BEV odometry、yield cross-check、CLIP+HSV EMV 检查），从初始车道图确定 affected vehicles（在 EMV 路径前方 0<s_i≤D、同向、无交叉口、运动；主 D=50m），道路坐标系分类 pull_over/yield_in_place/move_right/move_left/slow 等；三个维度**分开报告**：视觉合理性（EMV 存在/身份/提示灯态等规则 R1–R4）、交通真实性（严格让行率 strict yielding、0.5–3.0s 响应时序、任意响应、最后 1 秒前方 30m 车道清空）、物理一致性（碰撞/穿透/运动界/覆盖率）；配对对比 Δ_light=R_L2−R_L1、Δ_siren|light=R_L3−R_L2、Δ_activation=R_L3−R_L1（cluster-bootstrap 95%CI）。验证：78 个 scripted CARLA clips/270 civilian vehicles（chase-camera 响应 onset 84% 在 scripted onset 0.75s 内；15 对匹配 scripted L1/L3 正对照恢复已知 strict-yielding 提升）；CARLA–SUMO co-sim 参考 102 clips native rules +75 benchmark California rules。结果（论文，未实测）：**10 模型 1,160 视频 chase-camera 汇总 strict yielding：L0 0.082、L1 0.087、L2 0.097、L3 0.084；scripted CARLA 参考 0.33 [0.20,0.46]；配对 Δ_activation=-0.004（95%CI [-0.026,+0.017]）**，L2−L1、L3−L2 及每个模型 L3−L1 chase 区间均含 0；条件合规率（灯态等）chase 视图 **0.30–0.72**。L3 chase 视频 **4–27%** affected vehicles 在 0.5–3.0s 内开始响应 vs scripted CARLA 参考 **51%**；5 个模型中 **25–50%** EMV 路径车辆减速但不让出车道；最后 1 秒前方 30m 车道保持清空比例 **7%（SkyReels-V2 1.3B）到 57%（LTX-2.5）** vs 参考 51%。视觉：所有模型 EMV 存在 ≥85%、身份 ≥70%；L3 闪烁灯要求仅 **14%** LTX-2.5/Wan2.2 A14B vs **100%** Cosmos-Predict2；L1 关灯要求 Cosmos-Predict2 33%；每模型至多一半 L1–L3 对显示 off→flashing。物理：主两 seed 范围 flag **3 个碰撞 clips**（LTX-2.5、SkyReels-V2 14B、Wan2.2 TI2V-5B）和 **2 个穿透 clips**（均 CogVideoX-5B）；人工复核确认 1 个碰撞候选接触，另 2 个未定，穿透归因横向重建误差；覆盖率调整下界 27/340=0.079（L1/L3 同），Δ_cov_activation=0.000 [-0.025,+0.016]。稳健性：第三 seed Δ=-0.006 [-0.026,+0.010]；去 S4 红灯队列 -0.005 [-0.038,+0.028]；queued curb 替代（≥0.3m 向路缘）L0 0.152，Δ=-0.010 [-0.034,+0.020]；同 cohort 排除计非响应 0.079 两者，Δ=0.000 [-0.025,+0.016]；D=25m +0.017 [-0.006,+0.112]（仅90车），D=100m -0.011 [-0.054,+0.009]；位置扰动 4.3% 相机距离保持 null；any-response 0.25 两者；右变道无减速 0.16/0.17；lights-matched 子集 Δ=+0.048 [-0.062,+0.167]；dashcam 汇总 Δ=-0.015 [-0.046,+0.016]（仅 CogVideoX-5B 单模型 dashcam 区间排除零 -0.09 [-0.19,-0.02]）；分场景点估计 ±0.06 内无区间排除零。成本：evaluator 中位 **586 s/视频**（单 RTX PRO 6000；477s 重建含 Metric3D 313s、DROID-SLAM 48s、SAM2 78s；106s 评分，按 stage 时间戳估计非 profile）；生成 4.5–57 min/clip，VRAM 19–73GB。失败模式：信号遗漏、信号幻觉、EMV 身份失败、漏让行、堵塞减速、物理穿透；LLM 使用声明：Claude Code/Codex 帮助写评测/图代码和编辑稿件，不参与评测管线/基准数据。**S7/S5 世界模型评测/安全场景 watchlist**（非 planner/CARLA 闭环；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **SirenScene: Evaluating Video World Models in Emergency-Vehicle Scenarios** |
| arXiv/状态 | **2612.06567v1**（2026-12-03；cs.CV；26页/6图/17表；paper arXiv nonexclusive-distrib 1.0；无 venue/acceptance） |
| 作者/单位 | Yang Chen、Yicheng Zhu、Tianmu Zhao、Fan Zuo、Zhenning Li、Tao Li、Zilin Bian*（RIT；CVS Health；NYU；University of Macau；City University of Hong Kong） |
| 代码/数据 | **paper-only**：abs/HTML/PDF 无代码/数据/项目 URL（PDF 提“released code”无链接）；GitHub 检索 0（2026-12-16）；无公开代码/基准数据/权重 |
| 依赖/运行 | 10 个开源 I2V 模型生成 1,160 视频；evaluator 用 SAM2/Metric3D/DROID-SLAM/CenterTrack/Kalman/SegFormer/CLIP+HSV；CARLA+SUMO 参考；单 RTX PRO 6000 约586s/视频；无本地 GPU/CARLA |

---

## 2. 方法/结果（论文，未实测）

- **基准/协议**：见上（8 CARLA 场景、V1/V2 视角、L0–L3 条件、58 配置×10 模型×2 seeds=1,160 视频、地图 grounded 轨迹重建、三维度分离指标、配对 Δ 与 cluster-bootstrap CI、78 scripted/15 positive control/SUMO-CARLA 参考）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Headline 严格让行 | L0 **0.082**、L1 **0.087**、L2 **0.097**、L3 **0.084**；scripted CARLA 参考 **0.33 [0.20,0.46]**；**Δ_activation −0.004 [−0.026,+0.017]** | 每模型 chase L3−L1 区间均含0；lights+siren 无统计可辨提升；合规率0.30–0.72 |
| 响应时序/车道清空 | L3 chase **4–27%** affected vehicles 0.5–3.0s 内响应 vs 参考 **51%**；5 模型 **25–50%** 减速不让道；最后1s 30m 清空 **7–57%** vs 51% | SkyReels1.3B 7% 到 LTX-2.5 57% |
| 视觉合理性 | EMV 存在 ≥85%、身份 ≥70%；L3 闪烁灯 **14%** LTX-2.5/Wan2.2 A14B vs **100%** Cosmos-Predict2；L1 关灯 Cosmos-Predict2 33% | 每模型至多一半 L1–L3 对 off→flashing |
| 物理一致性/稳健性 | 主范围 3 碰撞（LTX-2.5/SkyReels14B/Wan2.2 TI2V-5B）+2 穿透（CogVideoX-5B）；覆盖率下界 27/340=0.079 Δ0.000 [−0.025,+0.016] | 第三 seed Δ−0.006；去 S4 −0.005；dashcam Δ−0.015（仅 CogVideoX-5B −0.09 排除0）；lights-matched +0.048 [−0.062,+0.167] |
| 成本/失败模式 | evaluator 中位 **586s/视频**（重建477s 含 Metric3D313s、评分106s）RTX PRO 6000；生成 4.5–57min/clip，VRAM19–73GB | 信号遗漏/幻觉、身份失败、漏让行、堵塞减速、物理穿透；LLM 仅写代码/编辑非管线 |

---

## 3. 代码级审计/许可/边界

1. **可用性**：abs/HTML/PDF 无代码/数据/项目链接；PDF 提“released code”但无 URL；GitHub 检索 **0 匹配**（2026-12-16）；无代码/基准数据/权重；snapshot 仅 4 元数据文件；`test_sirenscene_contract.py` 通过；无 GPU/CARLA。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无公开代码/数据/模型许可；10 个外部开源视频模型、CARLA、SUMO、SAM2/Metric3D/DROID-SLAM/CenterTrack/SegFormer/CLIP 条款独立。
3. **边界**：视频世界模型评测基准，非 AD 规划器/CARLA 闭环环境；无声视频警笛仅文本；重建/深度/身份/覆盖率验证 caveat；10 模型需 19–73GB GPU 4.5–57min/clip；无 fixed-rig6V/6×2/B2D/S5 work-zone/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：世界模型评测/紧急车辆安全场景 watchlist，不是部署候选/教师。**
- 可借鉴：① 匹配首帧/提示只改灯/警笛描述的因果对比 Δ_activation；② 基于地图/规则的 affected vehicle 定义与三维度分离（视觉/交通/物理）；③ scripted CARLA 正对照+SUMO-CARLA 行为参考的评测验证；④ 覆盖率/重建误差/灯态匹配/多 seed/dashcam 稳健性与失败模式审计。
- 不可直接用于 S7/S5：无代码/数据/权重；评测外部视频世界模型非 planner/动作/CARLA0.9.16 闭环；无 fixed-rig6V/雷达/6×2/B2D/S5 work-zone；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_sirenscene_contract.py` 已运行通过（读 snapshot/论文/PDF/GitHub API 元数据事实，CPU only，无 GPU/CARLA/数据集/权重）：

```text
OK: SirenScene paper-only metadata/license contract check (CPU only).
  arXiv 2612.06567v1 (2026-12-03, cs.CV, 26 pages/6 figures/17 tables; arXiv nonexclusive-distrib 1.0; RIT/CVS Health/NYU/Univ Macau/CityU HK; no venue)
  paper-only: no code/data/project URL on abs/HTML/PDF (PDF mentions released code without link); GitHub search 0 (2026-12-16); snapshot 4 files; no code/weights/data; no GPU/CARLA
  benchmark: 8 CARLA scenarios S1-S8, dashcam V1+chase V2, conditions L0 no EMV/L1 off/L2 lights/L3 lights+siren matched L1-L3 first frame/prompt only signal clause; 45 frames/58 prompts/10 open-weight I2V models×2 seeds=1,160 videos 4.0-7.9s; map-grounded reconstruction (SAM2/Metric3D/DROID-SLAM/CenterTrack/Kalman/SegFormer/CLIP+HSV); visual plausibility/traffic realism/physical consistency metrics; scripted CARLA78 clips/270 vehicles validation84% onset within0.75s, positive control15 pairs, SUMO-CARLA refs102+75
  results (paper): chase pooled strict yielding L0 0.082/L1 0.087/L2 0.097/L3 0.084 vs scripted CARLA ref0.33[0.20,0.46]; Delta_activation -0.004 95%CI[-0.026,0.017]; L3 response within0.5-3.0s 4-27% vs51%; lane clear final second 7-57% vs51%; presence>=85%, identity>=70%, L3 flashing14% LTX-2.5/Wan2.2 A14B vs100% Cosmos-Predict2, compliance0.30-0.72; 3 collision+2 interpenetration flags; third seed-0.006/dashcam-0.015/coverage lower bound27/340=0.079; evaluator586s/video RTX PRO 6000, generation4.5-57min/clip VRAM19-73GB
  caveats video world-model benchmark over external models on CARLA scenarios, not AD planner/CARLA closed-loop/fixed-rig6V/6x2/B2D/S5 work-zone; no code/data; silent videos siren only text; reconstruction/coverage caveats; world-model eval/safety-scenario watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/sirenscene/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.06567v1、cs.CV、26页/6图/17表、arXiv nonexclusive、作者/单位、无venue；
- no code/data URL、PDF released code 无链接、GitHub 检索0；无代码/基准数据/权重；
- 基准设计/结果/失败模式/局限与无 CARLA 闭环/S7/S5 边界。

### 没证明

- 代码/基准数据/10 模型生成复现、evaluator/SAM2/Metric3D/DROID-SLAM/CARLA/SUMO 复现、GPU/时间/显存、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.06567>
- <https://arxiv.org/pdf/2612.06567v1>
- `repos/ad_models/sirenscene/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_sirenscene_contract.py`
