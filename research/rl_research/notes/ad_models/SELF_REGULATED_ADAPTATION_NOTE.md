# Self-Regulated Online Adaptation：端到端驾驶的自调节在线自适应（同济/NTU；自监督历史重放更新提议 + 反馈校准 Scale + 证据引导 Gate；nuScenes 8 模型 / NAVSIM 5 planner / Bench2Drive DEV10；paper arXiv nonexclusive；paper-only 无代码/权重；online robustness/test-time adaptation watchlist）

更新：2026-12-16  
来源：arXiv **2612.09568v1**（2026-12-06 09:47:35 UTC；cs.RO；无 comments/journal reference；HTML 全文 **7 编号表/4 图**；PDF 11,395KB 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；无代码/权重/数据 repo）；作者 Shiyu Fang、Yiming Cui、Qihang Huang、Zhan Chen、Zirui Li、Chengkai Xu、Yuhang Zhang、Yicheng Guo、Peng Hang、Chen Lv、Jian Sun（Tongji University；Nanyang Technological University）；GitHub 精确标题检索 **0**（2026-12-16）；snapshot 仅 4 元数据文件；无本地 GPU/nuScenes/NAVSIM/Bench2Drive/CARLA 运行（**未实测**）。  
结论先行：论文提出**面向预训练端到端驾驶模型的自调节在线自适应（self-regulated online adaptation）**框架（非新 planner/CARLA 环境）：在分布偏移下，仅利用部署时可获得的历史观测、已完成 ego 运动和优化器提案来调节测试时参数更新，不访问未来轨迹标注或评测分数。形式化：可训练参数 θ_t + 冻结权重 w，未标注自适应目标给出优化器一步提案 d_t=θ̃_t−θ_t；自调节控制幅度 α_t 与提交决策 b_t：θ_t^+ = θ_t + b_t α_t d_t，随后策略用 θ_t^+ 规划。机制①**自监督更新提议**： replay 历史规划上下文 origin s，将预测轨迹前缀 P(z_s;θ)_k 与已观测的 ego 系位移 y_obs_{s,k}=Π_xy(G_s^-1 G_{s+k})（s+k≤t）比较，对已完成 offsets 用 SmoothL1 求梯度，Adam 一步（基础 lr）得到 d_t；若无已完成样本则保留更新前参数。机制②**反馈校准更新缩放（Scale）**：候选幅度 α∈A（含 1），θ_t(α)=θ_t+α d_t；在历史 probe 上下文与已观测运动上计算 scoring loss ℓ_i(α)，支持 direct replay（用当前提案在已完成历史上下文上评估）或 archived train-next replay（用过去的提议在后续转移上评估，分离构造更新与评估更新所用的运动）；用历史证据选择相对普通优化器步的幅度偏好，当前方向仍由 live gradient 决定。机制③**证据引导提交（Gate）**：比较缩放后候选与更新前模型；历史规划 origins 上的几何轨迹误差 E_j(θ)=1/|J_j| Σ||P(z_sj,θ)_k−y_obs||_2，容差 τ_j=max(τ_abs,τ_rel E_j(θ_t))，若候选使误差恶化超过容差则视为实质退化；Gate 同时衡量候选对当前计划造成的改变，据此决定是否提交 b_t；若证据不足/退化则保留 θ_t。结果（论文 HTML，未实测）：**Table1 nuScenes 高斯相机噪声 8 个 backbone** 平均恢复率 **RR 46.1% L2 / 17.9% BoxCol**；例：UniAD clean/noisy/ours L2 0.94/1.38/1.26（26.1%）、BoxCol .29/.95/.81（19.8%）；ST-P3 3.27/5.28/3.94（66.5%）/1.52/5.25/4.10（30.9%）；SparseDrive .60/.78/.71（41.8%）/.10/.42/.32（31.5%）；DistillDrive .58/.80/.72（32.2%）/.07/.31/.28（10.9%）；DiffusionDrive .57/.77/.74（17.4%）/.08/.33/.33（0.9%）；Impromptu-VLA .31/.31/.31（56.9%）/.08/.11/.11（17.1%）；CoIRL-AD .62/.65/.62（90.7%）/.17/.24/.24（3.0%）；UniDriveVLA .70/.79/.76（37.6%）/.22/.24/.24（28.8%）。**Table2 NAVSIM 高斯噪声 5 planners** 平均 **RR 6.4% PDMS**，全部正恢复：DiffusionDrive clean/noisy/ours 88.08/77.86/78.65（7.7%），Δ vs noisy NC+0.18/DAC+0.68/TTC+0.64；WoTE 88.32/79.78/80.16（4.5%），+0.21/+0.36/+0.11；GoalFlow 91.40/88.10/88.42（9.9%），+0.10/−0.06/+0.25；MeanFuser 89.02/75.53/76.24（5.3%），+0.52/+0.30/+0.68；TransFuser 83.39/71.55/72.12（4.8%），+0.60/+0.15/+0.43。**Table3 Bench2Drive DEV10 闭环**（clean→noisy→ours DS/SR%/Col%）：DriveTransformer 55.34/30/50 → 34.75/20/80 → 43.22（41.2%）/20（0.0%）/70（33.3%）；UniAD 52.29/30/30 → 44.43/20/80 → 51.81（93.9%）/20（0.0%）/70（20.0%）；TCP-traj 54.56/20/60 → 48.76/10/80 → 55.76（120.6%）/30（200.0%）/50（150.0%）；平均 **RR 85.2% DS / 66.7% SR / 67.8% Col**。**Table4 视觉/定位扰动**平均 RR：Fog L2 83.9%/BoxCol 29.6%、Snow 47.2%/8.9%、Brightness 130.2%/26.8%、GPS(σ0.25m/轴) 7.8%/20.1%；如 Impromptu-VLA brightness L2 0.31（259.6%）/BoxCol 0.09（11.8%）、GPS 0.32（16.9%）/0.10（46.8%）；UniAD fog 0.99（48.5%）/0.27（100.0%）、GPS 0.97（4.7%）/0.27（50.0%）。**Table5 Scale/Gate 消融（Impromptu-VLA，avg L2/BoxCol RR）**：Fixed 0.31（2.0%）/0.12（−11.8%）；+Gate 0.31（27.9%）/0.11（11.8%）；+Scale 0.31（14.3%）/0.11（15.8%）；Scale+Gate 0.31（56.9%）/0.11（17.1%）；Gate 单独 L2 恢复更大、Scale 单独 BoxCol 更高，组合最佳。**Table6 SparseDrive dynamic vs fixed scaling**：Noisy1.49/1.29、fixed α1 1.48/1.21、α4 1.44/1.11、α16 1.37/0.93、α32 1.35/0.88、α64 1.36/0.83、**dynamic1.34/0.82** 两项最佳。**Table7 在线自适应基线（UniAD）**：Noisy1.38/0.95；Tent1.38（−2.0%）/0.80（22.3%）；SAR1.29（19.8%）/0.83（17.2%）；PALM1.36（2.5%）/0.84（16.4%）；CONGA1.37（2.0%）/0.80（21.4%）；DeYO1.29（19.3%）/0.82（18.9%）；**Ours1.26（26.1%）/0.81（19.8%）**（L2 恢复最大且保留 BoxCol 降低）。**审计/边界/局限**：**paper-only** 无 repo/project/代码/权重/数据；GitHub 精确标题检索 0；snapshot 4 元数据文件；`test_self_regulated_adaptation_contract.py` 通过；paper **arXiv nonexclusive-distrib 1.0**；外部 nuScenes/NAVSIM/Bench2Drive/UniAD/ST-P3/SparseDrive/DistillDrive/DiffusionDrive/Impromptu-VLA/CoIRL-AD/UniDriveVLA/Tent/SAR/PALM/CONGA/DeYO 条款独立；HTML **无独立 Limitations 章节**；caveats：纯仿真（nuScenes/NAVSIM 高斯噪声+fog/snow/brightness/GPS 合成扰动；Bench2Drive 仅 **DEV10 10 路线 pilot**，非完整 220/0.0.4），DriveTransformer/UniAD 在 DEV10 的 SR 恢复 0.0% 且碰撞路线仍 70；模型特定 adaptation config/参数 scope 在 Appendix B（HTML 无）；HTML 未报告运行时/计算开销；需要历史上下文 replay、Adam 提议、多候选 scale/gate 评估及测试时参数更新；恢复率相对 Noisy 归一化可 >100% 或负；无实车；无代码/权重；非 S7 fixed-rig 6V+LiDAR/radar/CARLA0.9.16/B2D0.0.4/S5 work-zone/LEAD；**S7/S5 在线鲁棒性/测试时自适应 watchlist**（可借鉴仅用已完成 ego 运动自监督+历史 replay 校准更新幅度+历史轨迹误差/当前计划变化 gate；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Self-Regulated Online Adaptation for End-to-End Driving** |
| arXiv/状态 | **2612.09568v1**（2026-12-06；cs.RO；无 comments/journal ref；HTML 7 编号表/4 图；PDF 11,395KB 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Shiyu Fang、Yiming Cui、Qihang Huang、Zhan Chen、Zirui Li、Chengkai Xu、Yuhang Zhang、Yicheng Guo、Peng Hang、Chen Lv、Jian Sun（Tongji University；Nanyang Technological University） |
| 代码/数据 | **paper-only** 无 repo/project/代码/权重/数据；GitHub 精确标题检索 0；snapshot 4 元数据文件；无本地 GPU/数据/CARLA |
| 方法/评价 | 自监督历史 replay 更新提议+Scale（direct/archived replay 选 α）+Gate（历史几何轨迹误差容差+当前计划变化决定 commit）；nuScenes 8 backbones Gaussian noise（L2/BoxCol）；NAVSIM 5 planners（PDMS/安全）；Bench2Drive DEV10（DS/SR/Col）；fog/snow/brightness/GPS；A800 GPUs；无本地运行 |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法**：见上（θ_t^+=θ_t+b_t α_t d_t；SmoothL1 完成 ego 位移残差；Scale 历史 probe；Gate 历史误差容差+当前计划变化；only observed history/ego motion）。
- **关键结果**：

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table1 nuScenes 噪声 | 平均 RR **46.1% L2 / 17.9% BoxCol**；UniAD .94/1.38/1.26(26.1%) & Box .29/.95/.81(19.8%)；ST-P3 3.27/5.28/3.94(66.5%) & 1.52/5.25/4.10(30.9%)；SparseDrive .60/.78/.71(41.8%) & .10/.42/.32(31.5%) | 8 backbone；clean/noisy/ours |
| Table2 NAVSIM 噪声 | 平均 RR **6.4% PDMS**；DiffusionDrive 88.08/77.86/78.65(7.7%)、WoTE(4.5%)、GoalFlow(9.9%)、MeanFuser(5.3%)、TransFuser(4.8%) | 5 planner 全部正恢复 |
| Table3 B2D DEV10 | DriveTransformer 55.34/30/50→34.75/20/80→43.22(41.2%)/20(0%)/70(33.3%)；UniAD 52.29/30/30→44.43/20/80→51.81(93.9%)/20(0%)/70(20%)；TCP-traj 54.56/20/60→48.76/10/80→55.76(120.6%)/30(200%)/50(150%) | Mean RR85.2/66.7/67.8%；10 路线小 pilot |
| Table4/5/6/7 | Fog83.9/29.6、Snow47.2/8.9、Brightness130.2/26.8、GPS7.8/20.1；Scale+Gate56.9/17.1% vs Fixed2.0/−11.8；dynamic1.34/.82 最佳；UniAD Ours1.26(26.1%)/.81(19.8%) vs Tent/SAR/PALM/CONGA/DeYO | 扰动/消融/在线基线 |
| 局限/许可 | 无独立 Limitations；仿真-only；DEV10 小 pilot、SR 恢复 0% 两个 backbone、碰撞路线仍 70；Appendix B 配置不在 HTML；未报告运行时/开销；无代码/权重；arXiv nonexclusive | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：**paper-only**；arXiv abs/HTML 无 code/project/dataset/checkpoint URL；GitHub 精确标题检索 **0**；无根 LICENSE 可核；paper **arXiv nonexclusive-distrib 1.0**；外部 nuScenes/NAVSIM/Bench2Drive/各 backbone/在线自适应基线条款独立；snapshot 4 元数据文件；`test_self_regulated_adaptation_contract.py` 通过；无本地 GPU/数据/CARLA。
2. **代码级边界**：无源码/权重/配置，无法 AST/执行/复现；θ_t 选择参数 scope/model-specific configs 在未取得 Appendix B；所有结果论文 HTML 报告。
3. **边界**：测试时在线自适应，非 planner；仿真扰动+DEV10；非 S7 fixed-rig 6V+LiDAR/radar/CARLA0.9.16/B2D0.0.4/S5 work-zone/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：在线鲁棒性/测试时自适应 watchlist，不是部署候选/教师。**
- 可借鉴：① 仅用已完成 ego 运动与历史规划上下文构造自监督更新提议（不依赖未来标注/评测分数）；② Scale 用历史 replay（direct/archived train-next）校准更新幅度，不改变 live gradient 方向；③ Gate 用历史几何轨迹误差容差+当前计划变化决定是否提交，避免盲目测试时更新；④ Scale/Gate 互补、dynamic 优于 fixed；⑤ 与 Tent/SAR/PALM/CONGA/DeYO 对照并报告多扰动/多 backbone recovery。
- 不可直接用于 S7/S5：无代码/权重/数据；仿真-only、DEV10 小 pilot、SR 恢复有限（0% 两 backbone）、碰撞路线仍 70；模型特定 adaptation scopes 未公开；需要历史 replay/多候选评估/测试时参数更新且无运行时/开销报告；非 CARLA0.9.16/fixed-rig6V/S5/LEAD；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_self_regulated_adaptation_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/元数据，无代码/GPU/数据集/CARLA）：

```text
OK: Self-Regulated Online Adaptation paper/HTML metadata/license contract check (CPU only).
  arXiv 2612.09568v1 (2026-12-06, cs.RO, no comments/journal ref; HTML 7 numbered tables/4 figures; PDF 11,395KB not downloaded; paper arXiv nonexclusive-distrib 1.0; Tongji University/Nanyang Technological University; 11 authors)
  paper-only: no code/weights/checkpoint/data/repo found; GitHub exact-title search 0; snapshot 4 metadata files; no GPU/nuScenes/NAVSIM/Bench2Drive/CARLA
  method: test-time online adaptation for pretrained E2E driving models; self-supervised update proposal from replayed historical planning contexts vs observed completed ego displacement (SmoothL1 + Adam proposal d_t); Scale selects alpha relative to ordinary optimizer step via direct replay/archived train-next replay historical probes; Gate commits b_t based on historical geometric trajectory-error deterioration tolerance + current-plan change; only observed history/ego motion, no future labels/eval scores
  results (paper HTML, 未实测): nuScenes Gaussian noise mean RR 46.1% L2/17.9% BoxCol (UniAD 1.38->1.26/26.1%, BoxCol .95->.81/19.8%; ST-P3 5.28->3.94/66.5%; SparseDrive .78->.71/41.8%); NAVSIM Gaussian noise mean RR 6.4% (DiffusionDrive 88.08/77.86/78.65/7.7%; WoTE 4.5%; GoalFlow 9.9%; MeanFuser 5.3%; TransFuser 4.8%); Bench2Drive DEV10 DriveTransformer43.22(41.2%)/20(0%)/70(33.3%), UniAD51.81(93.9%)/20(0%)/70(20%), TCP-traj55.76(120.6%)/30(200%)/50(150%), mean RR85.2%/66.7%/67.8%; disturbances Fog83.9%/29.6%, Snow47.2%/8.9%, Brightness130.2%/26.8%, GPS7.8%/20.1%; Scale+Gate 56.9%/17.1%; dynamic1.34/.82 vs fixed; UniAD ours1.26(26.1%)/.81(19.8%) vs Tent/SAR/PALM/CONGA/DeYO
  caveats no dedicated Limitations section; simulation-only nuScenes/NAVSIM synthetic perturbations and DEV10 10-route pilot; SR recovery 0% for DriveTransformer/UniAD; requires historical replay/Adam proposal/candidate evaluation; no runtime/compute overhead; no code/weights; not S7 6V/CARLA0.9.16/B2D0.0.4/S5/LEAD; online robustness watchlist; 未实测
```

事实文件：`repos/ad_models/self_regulated_adaptation/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.09568v1、cs.RO、2026-12-06、无 comments/journal ref、HTML 7 表/4 图、paper arXiv nonexclusive-distrib 1.0、Tongji/NTU、11 作者；
- 方法（自监督提议/Scale/Gate）、nuScenes/NAVSIM/Bench2Drive DEV10/扰动/消融/在线基线结果与 caveat；
- 无 repo/代码/权重/数据、GitHub 精确标题检索 0、snapshot 4 文件、非 S7 6V/S5/LEAD；未实测。

### 没证明

- 代码/适配配置/权重复现；nuScenes/NAVSIM/DEV10 数据与 Table1–7/扰动结果复现；Appendix B 参数 scope/运行时开销；真实世界/完整 B2D 220/0.0.4/S7 6V/S5 迁移。**未实测**。

---

## 7. 参考

- <https://arxiv.org/abs/2612.09568>
- <https://arxiv.org/html/2612.09568>
- `repos/ad_models/self_regulated_adaptation/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_self_regulated_adaptation_contract.py`
