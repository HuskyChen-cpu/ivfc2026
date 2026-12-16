# StealthDrift：面向视觉自动驾驶系统的隐蔽物理位置漂移攻击（密歇根大学/亚利桑那大学；动态车载对抗图案缓慢漂移目标检测位置，规避 VOGUES/PhyScout/VisionGuard 等时空一致性防御；CARLA 0.9.15+Apollo 11 Town04 闭环 89.8% 平均攻击成功率、物理双车/ nuScenes/BEV 评测；arXiv nonexclusive；anonymous 代码链接 HTTP 401 无 GitHub repo；vision-perception security/robustness watchlist）

更新：2026-12-17  
来源：arXiv **2612.00358v1**（submitted 2026-11-30；cs.CV 主类+cs.CR；无 comments/journal reference；HTML 全文 **7 编号表 I–VII/17 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；无 venue/journal ref）；作者 Jiarui Li、Joseph Brewington、Qingzhao Zhang、Z. Morley Mao（University of Michigan；The University of Arizona；Qingzhao Zhang 与 Z. Morley Mao 为通讯作者）；**paper-only**：GitHub 精确标题检索 **0**；论文 HTML 脚注给出匿名仓库 `https://anonymous.4open.science/r/1-drift-atk-4764/`，2026-12-17 HTTP GET 返回 **401 `{"error":"not_connected"}`**，未克隆/下载/验证；no root LICENSE/代码/权重/数据；snapshot 4 元数据文件；无本地 GPU/nuScenes/CARLA 0.9.15/Apollo 11/实车运行（**未实测**）。  
结论先行：现有面向物理对抗攻击的**时空一致性防御**用重建物体部件、三角化场景几何或 ego 运动学检测异常，但均在良性驾驶数据上校准报警阈值，隐含假设攻击会造成场景感知的突变。**StealthDrift** 利用车载显示器/动态对抗图案，使目标检测位置**逐渐、受控地漂移**以规避这些防御：① **良性感知包络**：从公开驾驶语料统计每帧跟踪目标位移的第 95 百分位（α=0.05）作为请求漂移率上限，并测静态几何帧间预测噪声离散度 `σ_ben`；② **最大可交付漂移调度**：按距离分箱逐级尝试 `δ*=Δ_{i-1}+r`，仅在 held-out 帧上平均交付漂移达到请求比例 η 且标准差 ≤`σ_ben` 时接纳图案，否则二分距离箱；用可解释性**受控归因比（CAR）**衡量显示器区域占检测器梯度显著性的比例；③ **面向防御优化**：VOGUES 用重建位姿框与漂移检测框 IoU≥0.5 的 hinge 项；PhyScout 在漂移路径注入同深度纹理关键点（无可微 SLAM 项）；VisionGuard 不访问感知输出、监控 ego 运动学，仅靠速率约束+稳定性准入减少控制抖动（无专门损失）；④ **在线控制**：攻击车用自身估计的纵向距离 `d̂` 选距离箱并显示对应图案，用恒速相对距离运动模型做延迟补偿，超出 `[d_min,d_max]` 显示良性内容；⑤ 真实刚体图案渲染：固定在目标 3D 框表面，按真实相机内参/插值 3D 位姿投影，结合路面估计光源重光照与 3D 轨迹运动模糊，对图案纹理可微。**原型防御**：M=3 个多样化 YOLOX 检测器（BDD100K 10k val 分 attacker/defender 两半，held-out 脆弱性多样化训练 neck/head），对检测差异（横向偏移/归一化中心距/框不重叠/尺寸对数比/置信度）用窗口 w=1 或 w=10 的均值/最大/标准差/斜率特征及 Gaussian log-likelihood-ratio 做时序不一致监控（良性校准阈值，报警）。评测：nuScenes 真实数据（43 move-in/37 move-out clip，人工核验威胁模型）；闭环自建 **CARLA 0.9.15 + Apollo 11** 桥（**Town04** 默认设置，两车：路边停放目标车+后方 45m 相邻车道自车，距离分箱 [8,45]m，每场景 100 trials ×3 次，YOLOX+PDG 相机感知→跟踪→规划，防御 VOGUES/PhyScout/VisionGuard，基线 ControlLoc/AttrackZone/Xie et al）；物理双车实验（白色 Subaru Impreza/灰色 Subaru Forester，约 5mph，34/27 英寸侧后显示器，住宅 carpool/路边/停车场三场景，10 次训练+10 次评测，侧视镜摄像头+笔记本单目深度）；BEV 开环 UniAD；防御对比 VOGUES/PhyScout/Median Blur。结果（论文 HTML，未实测）：摘要声称平均攻击成功率 **73.2% nuScenes / 89.8% CARLA-Apollo 闭环 / 70% 物理实验**，原型防御在评测设定下 **100% TPR @3% FPR**。**Table II CARLA-Apollo 闭环 ASR** [无防御/VOGUES/PhyScout/VisionGuard]：**StealthDrift 93.7±7.57 / 90.7±12.7 / 85.3±13.9 / 93.4±6.1**（三防御平均约 89.8%）；AttrackZone 96.7±2.48 / 12.5±16.2 / 18.3±11.5 / 31±12.7；ControlLoc 95.9±2.57 / 18.3±7.6 / 20±10.0 / 22±11.3；无攻击 0%；成功闭环轨迹中平均漂移 **0.685m** 足以触发紧急制动或碰撞。**Table III nuScenes**：StealthDrift move-in 无防御 BADE1.420m/ASR100%，VOGUES 0.813/DR2.3%/ASR97.7，PhyScout 1.071/DR4.7/ASR90.7，Median Blur 0.810/ASR58.1；move-out 无防御1.030/100%，VOGUES 0.742/DR8.1/ASR83.8，PhyScout 0.807/DR2.7/ASR83.8，Median Blur 0.917/ASR100；文称 VOGUES/PhyScout 四个 StealthDrift 条件平均 ASR~89%、BADE~0.86m、平均检出率~4.5%。**Table IV 物理实验**：VOGUES carpool 0.480m/DR0/10/ASR8/10、roadside 0.255/0/10/2/10、parking 0.451/0/10/8/10（合计 60%）；PhyScout 0.372/0/10/6/10、0.255/0/10/2/10、0.473/0/10/9/10（合计 56.7%）；零防御报警；平均 BADE0.395/0.367m；**审计发现摘要物理 70% 与 Table IV 合并 35/60=58.3% 不一致（未解）**， roadside 因室外照度仅 20% ASR（carpool+parking 平均 77.5%）。**Table V BEV 开环**：StealthDrift 对一致性防御平均 ASR**57.1%**、报警率~17%；move-in VOGUES .630/DR25/ASR71.4、PhyScout .610/34.7/58.1、Median Blur .45/14.3；move-out .370/5.0/13.0、.760/3.8/85.7、.12/0；UniAD 开环 TrackFormer 扰动改变占据栅格约 48/64 格、规划偏差 0.328m（无闭环 UniAD 结论）。**Table VI 原型防御**：w=1 Transfer TPR0.15/FPR0.12；w=10 Transfer **TPR1.00/FPR0.03**；w=10 White-box TPR0.67/FPR0.18；多样化使良性成员分歧中位数 13px→61–71px。**Table VII 迁移**：VOGUES 错配组合 0/10（YOLOX+PDG→YOLOv8+FCOS3D -0.027m；反向 .052m），匹配 8/10、7/10，ensemble 优化 7/10 各；PhyScout ORB 8/10(.740m) vs SIFT 7/10(.720m)；方向漂移迁移性弱于隐藏。审计/边界/局限：**paper-only** 无 GitHub repo/根 LICENSE/代码/权重/数据；匿名仓库链接 HTTP 401 not_connected，未验证；`test_stealthdrift_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；外部 nuScenes/CARLA0.9.15/Apollo11/UniAD/YOLOX/VOGUES/PhyScout/VisionGuard/ControlLoc/AttrackZone/pySLAM/BDD100K 条款独立；局限：视觉-only 威胁模型，对 Apollo LiDAR-相机融合无效；BEV 仅开环（神经重建闭环 UniAD 尝试良性碰撞高/目标模糊，无结论）；物理仅低速（~5mph）网络摄像头/显示器重拍、场景/光照有限、无道路控制风险；连续性/稳定性分析为观察性；距离估计误差敏感（0.1m~90%、0.5m~30%、1m=0）；原型防御需攻击样本、仅报警无响应策略、白盒下 TPR 下降、联合 ensemble 攻击削弱检测；无代码/权重/数据；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V+LiDAR+5radar/S5 work-zone/LEAD。**S7/S5：vision-perception security/robustness watchlist**（可借鉴：时空一致性防御盲区、检测连续性/框稳定性、跨模型迁移与多样化集成监控、红队评测方法；不是 S7 6V 部署候选/S5 教师；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback 或 S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **StealthDrift: Stealthy Physical Mislocation Attack against Vision-based Autonomous Driving Systems** |
| arXiv/状态 | **2612.00358v1**（submitted 2026-11-30；cs.CV 主类+cs.CR；无 comments/journal ref；HTML 7 编号表 I–VII/17 图；PDF 未下载、页数未本地核验；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Jiarui Li、Joseph Brewington、Qingzhao Zhang、Z. Morley Mao（University of Michigan；The University of Arizona；通讯作者 Qingzhao Zhang/Z. Morley Mao） |
| 代码/数据 | **paper-only** 无 GitHub repo（精确标题检索 0）；论文 HTML 匿名仓库链接 `anonymous.4open.science/r/1-drift-atk-4764/` 返回 HTTP 401 not_connected，未克隆/下载/验证；无根 LICENSE/代码/权重/数据；snapshot 4 元数据文件；无本地 GPU/nuScenes/CARLA/Apollo/实车 |
| 方法/评测 | 视觉-only 物理对抗目标漂移；车载动态图案/显示器、良性位移速率/稳定性约束、VOGUES/PhyScout/VisionGuard 防御优化、距离箱在线控制+延迟补偿；nuScenes/CARLA0.9.15+Apollo11 Town04/物理双车/BEV 开环 UniAD；多样化 YOLOX+时序不一致监控原型防御 |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法**：见上（威胁模型、良性包络、距离分箱与 CAR、防御专用优化、在线显示控制/延迟补偿、刚体渲染、多样化 YOLOX 原型防御）。
- **关键结果**：

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| 摘要 | ASR **73.2% nuScenes / 89.8% CARLA-Apollo 闭环 / 70% 物理**；原型防御 **100% TPR@3% FPR** | 物理 70% 与 Table IV 58.3% 不一致（未解） |
| Table II CARLA-Apollo | StealthDrift ASR **93.7/90.7/85.3/93.4**（无防御/VOGUES/PhyScout/VisionGuard，均约 89.8%）；AttrackZone 12.5/18.3/31、ControlLoc 18.3/20/22 受防御后 | CARLA 0.9.15+Apollo 11 Town04 闭环；平均漂移 0.685m 致急刹/碰撞 |
| Table III nuScenes | move-in VOGUES .813m/DR2.3/ASR97.7，PhyScout 1.071/4.7/90.7；move-out VOGUES .742/8.1/83.8，PhyScout .807/2.7/83.8 | 四条件平均 ASR~89%、BADE~0.86m、检测~4.5% |
| Table IV/V/VI/VII | 物理 VOGUES 8/10,2/10,8/10=60%、PhyScout 6/10,2/10,9/10=56.7%（零报警，BADE .395/.367m）；BEV 开环 57.1%/~17% 报警；原型 w10 TPR1.00/FPR.03、白盒 .67/.18；迁移错配 0/10、匹配 8/10 或 7/10，ensemble 7/10 | 摘要物理 70% vs Table IV 58.3% 不一致；UniAD 占据 ~48/64 格、规划 .328m |
| 局限/许可 | 仅视觉（对 Apollo LiDAR-相机融合无效）；BEV 开环；物理低速/有限光照；观察性分析；距离误差敏感；原型仅报警/需攻击样本/白盒下降；匿名 repo 401/无 code/weights/data；arXiv nonexclusive | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：**paper-only**；无公开 GitHub repo/root LICENSE；论文 HTML 脚注匿名仓库 `https://anonymous.4open.science/r/1-drift-atk-4764/` 在 2026-12-17 HTTP GET 返回 401 `{"error":"not_connected"}`（未克隆/下载/验证）；GitHub 精确标题检索 0；paper **arXiv nonexclusive-distrib 1.0**；外部 nuScenes/CARLA0.9.15/Apollo11/UniAD/YOLOX/VOGUES/PhyScout/VisionGuard/ControlLoc/AttrackZone/pySLAM/BDD100K 条款独立；snapshot 4 元数据文件；`test_stealthdrift_contract.py` 通过；无本地 GPU/CARLA/Apollo/nuScenes/实车。
2. **代码级边界**：无源码/配置/权重，无法 AST/执行/复现；所有 Table I–VII、物理/闭环/开环数字均论文 HTML 报告。
3. **边界**：视觉-only 感知对抗/安全研究（非 planner/环境）；CARLA 0.9.15 定制 Apollo 11 Town04 桥；nuScenes 开环/物理低速重拍；无 LiDAR/radar 融合攻击、无 CARLA0.9.16/B2D0.0.4/fixed-rig6V+5radar/S5 work-zone/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：vision-perception security/robustness watchlist，不是部署候选/教师。**
- 可借鉴：① 攻击只做小幅、慢速、持续的位置漂移即可绕过在良性帧上校准阈值的时空一致性防御（VOGUES/PhyScout/VisionGuard），说明 S7/S5 相机感知/跟踪需要时序一致性、检测连续性/框稳定性监控和红队测试；② 跨模型迁移有限，检测/位姿模型多样化可破坏攻击迁移，但会提高良性分歧，需要时序聚合监控并接受误报/白盒风险；③ 闭环 CARLA-Apollo 显示位置漂移可传播为急刹/碰撞等控制风险，评测应同时报告感知误差与下游控制/报警指标。
- 不可直接用于 S7/S5：这是攻击论文/paper-only，无代码/权重/数据（匿名 repo 不可达），视觉-only 且对 LiDAR-相机融合无效；物理实验仅低速 webcam/显示器有限场景，无真实道路控制风险；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V+LiDAR/5radar/S5/LEAD；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_stealthdrift_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML 元数据，无代码/权重/数据/GPU/nuScenes/CARLA/Apollo/实车）：

```text
OK: StealthDrift paper/HTML metadata/license contract check (CPU only).
  arXiv 2612.00358v1 (submitted 2026-11-30, cs.CV/cs.CR, no comments/journal ref; HTML 7 numbered tables I-VII/17 figures; PDF not downloaded; paper arXiv nonexclusive-distrib 1.0; University of Michigan/University of Arizona; 4 authors)
  paper-only: no GitHub repo found (exact-title search 0); paper HTML anonymous.4open.science/r/1-drift-atk-4764/ link HTTP 401 not_connected (unverified); snapshot 4 metadata files; no GPU/nuScenes/CARLA/Apollo/physical experiments
  method: physical adversarial object-drifting attack on vision-only AV perception with vehicle-mounted dynamic displays: benign 95th-percentile displacement rate (alpha=.05)+stability admission, range-bin maximum-deliverable-drift schedule, CAR/display saliency, defense-aware optimization (VOGUES IoU hinge, PhyScout similar-depth keypoints, VisionGuard no loss), range-conditioned online control with latency-compensated relative-range motion model, differentiable rigid patch rendering; prototype defense diversified YOLOX M=3 + temporal inconsistency monitor
  results (paper HTML, 未实测): abstract 73.2% nuScenes / 89.8% closed-loop CARLA-Apollo / 70% physical; closed-loop Table II ASR StealthDrift 93.7 no defense, 90.7 VOGUES, 85.3 PhyScout, 93.4 VisionGuard (~89.8 avg) vs AttrackZone 12.5/18.3/31 and ControlLoc 18.3/20/22 under defenses; nuScenes 43 move-in/37 move-out StealthDrift VOGUES/PhyScout ASR83.8-97.7 (~89% avg, BADE~0.86m, detection~4.5%); physical VOGUES 8/10,2/10,8/10=60% and PhyScout 6/10,2/10,9/10=56.7%, zero alarms, mean BADE .395/.367m (abstract 70% vs Table IV combined 58.3% discrepancy); BEV open-loop 57.1% avg/~17% alarm; UniAD occupancy ~48/64 cells & plan deviation .328m; prototype w=10 TPR1.00/FPR.03 transfer, white-box TPR.67/FPR.18; transfer mismatches 0/10, matched 8/10/7/10, ensemble 7/10
  caveats: vision-only attack fails Apollo LiDAR-camera fusion; BEV open-loop; physical low-speed webcam/monitors limited geometry/lighting, roadside 20% ASR; observational continuity; prototype alarm-only/no response policy, white-box TPR drop; range-error sensitivity (0.1m~90%/.5m~30%/1m=0); anonymous repo 401/no code/weights/data; CARLA0.9.15 custom Apollo bridge Town04 not S7 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; vision-perception security/robustness watchlist; 未实测
```

事实文件：`repos/ad_models/stealthdrift/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.00358v1（submitted 2026-11-30）、cs.CV/cs.CR、无 comments/journal ref、HTML 7 编号表 I–VII/17 图、PDF 未下载、paper arXiv nonexclusive-distrib 1.0、作者/单位；
- 无 GitHub repo/root LICENSE/代码/权重/数据，匿名仓库链接 HTTP 401 not_connected；
- 方法（物理漂移攻击/防御优化/在线控制/原型防御）、Table I–VII、摘要与 Table IV 物理数值不一致；未实测。

### 没证明

- nuScenes/CARLA 0.9.15/Apollo 11/物理车辆实验复现、Table I–VII 数值复现、匿名代码可用性与防御实现；真实道路控制风险、LiDAR-相机融合攻击、S7/S5 迁移。**未实测**。
