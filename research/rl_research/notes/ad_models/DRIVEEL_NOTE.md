# DriveEL：从自身经验学习驾驶（HUST/Anyverse Dynamics/Horizon Robotics；Qwen3.5-2B driving VLA；VLM 失败经验抽取 + EgSFT + on-policy context distillation EI；NAVSIM v2 90.6 EPDMS / HUGSIM zero-shot 60.6 PDMS / Senna-2 FDE0.552；paper CC BY 4.0；project-page repo 无代码/无 LICENSE；experience-learning/post-training watchlist）

更新：2026-12-16  
来源：arXiv **2612.01252v1**（2026-12-01 08:22:48 UTC；cs.CV；comments **17 页/9 图/15 表**；HTML 全文 **15 编号表（Tables 1–8 + A1–A7）/9 图**；PDF 5,691KB 未下载、页数未本地核验；paper **CC BY 4.0**；无 venue/journal reference）；作者 Yuehao Song、Yueting Zhu、Kaicheng Zhang、Shaoyu Chen、Hao Gao、Hui Sun、Qian Zhang、Xinggang Wang（Huazhong University of Science & Technology；Anyverse Dynamics；Horizon Robotics）；项目页 repo GitHub **`Ambitious-idiot/driveel-project`** commit **`d365b2af469d20aa8d4646a13d9273f86016171c`**（2026-12-04；main；**无根 LICENSE**/GitHub API null；静态项目页 16 entries/15 blobs：README/index/script/styles/.gitignore + 10 PDF/PNG 资产 7,177,055B；**无训练/推理/模型代码、无权重/checkpoint/数据**；README 明示 source repository “It is private for now”/“add a public code link when it exists”）；snapshot 仅 4 元数据文件；无本地 GPU/NAVSIM v2/HUGSIM/Senna-2/Qwen3.5 运行（**未实测**）。  
结论先行：DriveEL 是面向**自动驾驶 driving VLA 的经验学习（experience learning）框架**（非 planner/CARLA0.9.16/B2D/fixed-rig6V/S5 环境）：动机是行为克隆依赖专家示范、RL 依赖人工奖励，而经验学习让代理从自身行为与结果中提取可复用驾驶原则。方法分三块：① **经验抽取流水线**：从当前策略 on-policy rollout 中按规划结果选**失败帧**（碰撞/严重轨迹偏差；排除成功帧），将视觉观测与结构化动作/结果信息拼接（每步轨迹坐标、相邻坐标差、相对参考轨迹偏差、碰撞风险、最终位置），由 **VLM/LLM（引用 Qwen3.5；coach 规模在 Appendix A4.3 消融）**输出四段分析（场景描述、识别的问题、偏好行为、经验总结）；**clip 级整合**比较场景/问题/偏好行为以去除时间冗余，每 clip 最多保留 3 条可复用经验；随后用**经验条件化 re-rollout 验证**，比较带/不带经验上下文的平均驾驶分数（如 PDMS）并仅保留超过阈值的经验（NAVSIM v2 配置 failure-filtering threshold 90、最小 reroll 提升 0.5）；② **Stage 1 EgSFT**：将验证过的经验 prepend 到 prompt 上下文，**混合上下文训练**（以概率 ρ=0.5 注入经验），对 expert demonstration 计算 CE 损失；周期性收集更新策略的 on-policy rollout 刷新经验；③ **Stage 2 EI（experience internalization）**：基于 **on-policy context distillation**，experience-free student 自回归采样运动 token 序列，同参数 teacher 额外看到经验上下文，teacher 分支 stop-gradient，student 用 **JSD** 对齐 teacher-forced 分布，把经验指导能力内化到无经验输入策略；交替 refresh/EgSFT/EI（默认 2 rounds），最终推理**无需经验上下文**。基础策略 **Qwen3.5-2B**；训练配置：Senna-2 EgSFT lr1e-6/bs1024/steps1000/ρ0.5/refresh500，EI lr5e-7/bs512/steps500/temp1/refresh500/2 rounds；NAVSIM v2 EgSFT lr1e-6/bs64/steps200/refresh50，EI lr5e-7/bs64/steps50/refresh50/2 rounds；先 navtrain 20 epochs SFT。结果（论文 HTML，未实测）：**Table1 NAVSIM v2 navtest** DriveEL **NC99.3/DAC97.5/DDC99.6/TL99.9/EP87.5/TTC98.7/LK98.1/HC98.3/EC85.4/EPDMS90.6**（NC/TL/LK/EPDMS 最优）vs DriveWLA 90.1、Coworld-VLA 90.0、Senna-2 86.6、ELF-VLA 87.1、DriveWorld-VLA 86.8、DriveVLA-W0 86.1、RecogDrive 83.6、ResAD 85.5、DiffusionDrive 84.5；**Table2 HUGSIM zero-shot 闭环** DriveEL **NC66.9/DAC97.0/TTC61.4/COM96.4/PDMS60.6/RC53.9/HD-Score Easy83.9/Med54.5/Hard29.1/Extreme11.3/Avg44.1** vs DriveWLA 54.9/55.0 PDMS/HD avg（+5.7 PDMS、+2.6 HD-Score）、UniAD 49.4/31.2、DrivoR 44.8/32.5、LTF 36.5/23.1、VAD 28.3/13.9；**Table3 Senna-2 开环** DriveEL **FDE0.552/ADE0.205/CR0.279%** vs Senna-2 0.597/0.225/0.288、Senna0.633/0.236/0.294、ResAD0.634/0.234/0.378、VAD0.722/0.262/0.621、GenAD0.806/0.290/0.520、TransFuser0.844/0.297/0.981（相对降低 7.5%/8.9%/3.1%）；**Table4 奖励基线** DriveEL0.552/0.205/0.279 vs RS+DS0.610/0.228/0.332、RS+LLM0.584/0.217/0.308、GRPO+DS0.610/0.225/0.318、GRPO+LLM0.592/0.218/0.307（相对最优奖励基线降低 5.5%/5.5%/9.1%）。**Table5 抽取流水线消融**：full FS+CC+RV 0.585/0.218/0.310 vs 去 FS0.594/0.220/0.334、去 CC0.590/0.219/0.317、去 RV0.591/0.220/0.320；**Table6 训练阶段（无经验推理）** Stage1 0.566/0.209/0.314、Stage2 0.587/0.218/0.320、Stage1+Stage2 0.559/0.208/0.285、+Repeat 0.552/0.205/0.279；**Table7 NAVSIM v2 EPDMS** SFT87.0→Stage1 90.2→Stage1+Stage2 90.6；**Table8 学习上下文** experience 在两轮 Stage2 无上下文推理达 0.571 FDE，优于 reasoning 0.584/reflection 0.582；**Scaling**：EgSFT 8K steps 相对 FDE 降低 12.8%（有经验引导），无经验引导仍降 8.6% 且比标准 SFT 好 5.4%；交替 EgSFT/EI 可持续改进，单独延长某阶段收益有限/EI 退化。**审计/边界/局限**：**paper/project-page only**，项目页 repo 无根 LICENSE、无源码/权重/数据；`test_driveel_contract.py` 通过；paper CC BY 4.0；外部 Qwen3.5/NAVSIM v2/HUGSIM/Senna-2/DriveWLA/Coworld-VLA 等条款独立；局限明确：**训练仍是开环**（虽在闭环 benchmark 评测）；经验抽取依赖参考轨迹比较，限制直接迁移闭环训练；周期性刷新但不保留跨迭代累计知识（未来持久经验记忆）；依赖 VLM coach 质量/成本；无代码/权重/数据；非 CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD；无本地 GPU/数据运行；**S7/S5 driving-VLA 经验学习/后训练 watchlist**（失败经验抽取+EgSFT+on-policy context distillation 内化+迭代训练方法可借鉴；非 S7 6V 部署候选/S5 教师，不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveEL: Learning to Drive from Experience** |
| arXiv/状态 | **2612.01252v1**（2026-12-01；cs.CV；comments 17 页/9 图/15 表；HTML 15 编号表/9 图；PDF 5,691KB 未下载、页数未本地核验；paper CC BY 4.0；无 venue/journal ref） |
| 作者/单位 | Yuehao Song、Yueting Zhu、Kaicheng Zhang、Shaoyu Chen、Hao Gao、Hui Sun、Qian Zhang、Xinggang Wang（HUST；Anyverse Dynamics；Horizon Robotics） |
| 项目页/许可 | GitHub `Ambitious-idiot/driveel-project` commit `d365b2af469d20aa8d4646a13d9273f86016171c`（2026-12-04；静态项目页，16 entries/15 blobs，10 PDF/PNG 资产 7,177,055B；**无根 LICENSE**；无 ML 代码/权重/数据；README 称 source repository 目前 private/待有公开 code link 时添加）；snapshot 4 文件 |
| 方法/数据 | Qwen3.5-2B；失败帧选择+结构化动作信息+VLM 四段经验+clip 整合≤3条/clip+reroll 验证；EgSFT（ρ0.5、周期刷新）；EI（on-policy context distillation/JSD）；交替迭代；Senna-2/NAVSIM v2/HUGSIM |
| 本地校验 | `test_driveel_contract.py` 通过（仅元数据/HTML；无代码/权重/数据/GPU/CARLA） |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法**：见上（经验抽取流水线、EgSFT、EI、迭代训练）。
- **关键结果**：

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table1 NAVSIM v2 navtest | DriveEL EPDMS90.6（NC99.3/DAC97.5/DDC99.6/TL99.9/EP87.5/TTC98.7/LK98.1/HC98.3/EC85.4） vs DriveWLA90.1/Coworld-VLA90.0/Senna-2 86.6/ELF-VLA87.1/DriveWorld-VLA86.8 | 4项最优；+0.5 over prev best |
| Table2 HUGSIM zero-shot | PDMS60.6/RC53.9/HD avg44.1（Easy83.9/Med54.5/Hard29.1/Extreme11.3） vs DriveWLA54.9/55.0/41.5、UniAD49.4/31.2、DrivoR44.8/32.5 | +5.7 PDMS/+2.6 HD |
| Table3/4 Senna-2 | FDE0.552/ADE0.205/CR0.279% vs Senna-2 .597/.225/.288、RS+LLM .584/.217/.308、GRPO+LLM .592/.218/.307 | 相对降低7.5/8.9/3.1%（vs 现有）；5.5/5.5/9.1%（vs 奖励） |
| Table5/6/7/8 | 抽取 full .585/.218/.310 vs 去 FS/CC/RV 更差；Stage1 .566/Stage2 .587/both .559/+repeat .552；NAVSIM v2 SFT87.0→Stage1 90.2→both90.6；experience 0.571 vs reasoning .584/reflection .582 | 各阶段互补；迭代必要 |
| 局限/许可 | 训练仍开环；抽取依赖参考轨迹；刷新不保留跨迭代知识；依赖 VLM coach；无代码/权重/数据；项目页无 LICENSE；paper CC BY 4.0 | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：官方项目页 repo `Ambitious-idiot/driveel-project` commit `d365b2af469d20aa8d4646a13d9273f86016171c`（2026-12-04）仅静态项目页（README/index/script/styles/.gitignore + 10 assets），**无根 LICENSE**（GitHub API null），**无 ML 源码/权重/checkpoint/数据**；README 说明 source repository 目前 private、待有公开 code link 时添加；paper **CC BY 4.0**；外部 Qwen3.5/NAVSIM v2/HUGSIM/Senna-2/DriveWLA/Coworld-VLA/DriveWorld-VLA/ELF-VLA/RecogDrive/ResAD/DiffusionDrive 条款独立；snapshot 4 元数据文件；`test_driveel_contract.py` 通过；无本地 GPU/数据/CARLA。
2. **代码级边界**：无训练/推理代码/权重，无法 AST/执行/复现；VLM 经验抽取/EgSFT/EI/Table1–8 结果均论文 HTML 报告；项目页无代码可供契约检查。
3. **边界**：Qwen3.5-2B driving VLA 的经验学习/后训练；Senna-2/NAVSIM v2/HUGSIM；非 CARLA0.9.16 闭环/B2D 0.0.4/fixed-rig 6V/S5 work-zone/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：driving-VLA 经验学习/后训练 watchlist，不是部署候选/教师。**
- 可借鉴：① 从自身失败 rollout 抽取结构化驾驶经验（动作/结果信息+四段分析+clip 去冗余+reroll 验证）；② EgSFT 混合上下文（ρ0.5）防止忘记无经验规划；③ EI 用同参数 teacher/student on-policy context distillation+JSD 将经验收益内化到无经验推理；④ 迭代抽取→EgSFT→EI 的思路；⑤ 与奖励方法（RS/GRPO+DS/LLM）对照，显示结构化经验优于标量奖励。
- 不可直接用于 S7/S5：无代码/权重/数据；项目页只有静态页面且无 LICENSE；训练仍开环、经验抽取依赖参考轨迹、刷新不保留跨迭代知识、需 VLM coach；Senna-2/NAVSIM v2/HUGSIM 非 CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_driveel_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/项目页 repo 元数据，无代码/权重/数据/GPU/CARLA）：

```text
OK: DriveEL paper/HTML + project-page repo metadata/license contract check (CPU only).
  arXiv 2612.01252v1 (2026-12-01, cs.CV, comments 17 pages/9 figures/15 tables; HTML 15 numbered tables (1-8,A1-A7)/9 figures; PDF 5,691KB not downloaded; paper CC BY 4.0; no venue/journal ref; HUST/Anyverse Dynamics/Horizon Robotics)
  project-page repo Ambitious-idiot/driveel-project commit d365b2af469d20aa8d4646a13d9273f86016171c (2026-12-04; 16 entries/15 blobs; NO root LICENSE; static page only, no ML code/weights/data; source private per README); snapshot 4 metadata files; no GPU/Qwen3.5/NAVSIM/HUGSIM/Senna-2/data/CARLA
  method: experience-learning for Qwen3.5-2B driving VLA; on-policy rollouts -> failure-frame selection -> structured motion/outcome augmentation -> VLM four-part analysis -> clip consolidation (max 3/clip) -> experience-conditioned re-rollout validation; Stage1 EgSFT (mixed context rho=0.5, periodic refresh); Stage2 EI on-policy context distillation (same params student/teacher, stop-grad teacher, JSD) + iterative EgSFT/EI; final experience-free policy
  results (paper HTML, 未实测): NAVSIM-v2 navtest EPDMS90.6 (NC99.3/DAC97.5/DDC99.6/TL99.9/EP87.5/TTC98.7/LK98.1/HC98.3/EC85.4) vs DriveWLA90.1/Coworld-VLA90.0; HUGSIM zero-shot PDMS60.6/RC53.9/HD avg44.1 vs DriveWLA54.9/55.0/41.5; Senna-2 FDE0.552/ADE0.205/CR0.279% vs Senna-2 .597/.225/.288 and reward-based RS+LLM .584/.217/.308; Table5 pipeline full .585/.218/.310; Table6 Stage1 .566/Stage2 .587/both .559/+repeat .552; Table7 SFT87.0->Stage1 90.2->both90.6; Table8 experience 0.571 vs reasoning .584/reflection .582; EgSFT 12.8% FDE reduction after 8K
  caveats training open-loop even with closed-loop eval; extraction relies on reference trajectories; refresh doesn't retain knowledge across iterations; no public code/weights (project page only/no LICENSE); Qwen3.5-2B/NAVSIM v2/HUGSIM/Senna-2 not CARLA0.9.16/B2D/fixed-rig6V/S5; experience-learning/post-training watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/driveel/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.01252v1、cs.CV、2026-12-01、comments 17 页/9 图/15 表、HTML 15 表/9 图、paper CC BY 4.0、HUST/Anyverse Dynamics/Horizon Robotics；
- 项目页 repo `Ambitious-idiot/driveel-project` commit d365b2af…、无根 LICENSE、仅静态页面/无 ML 代码权重数据、README source private；
- 方法（经验抽取、EgSFT、EI、迭代）、Table1–8/Scaling 结果与局限；未实测。

### 没证明

- 训练/推理代码/权重/checkpoint/数据复现；Qwen3.5-2B/VLM coach 调用与 Senna-2/NAVSIM v2/HUGSIM 数据结果复现；项目页无 ML 代码；非 CARLA/B2D/fixed-rig/S5 迁移。**未实测**。

---

## 7. 参考

- <https://arxiv.org/abs/2612.01252>
- <https://arxiv.org/html/2612.01252>
- <https://github.com/Ambitious-idiot/driveel-project>
- `repos/ad_models/driveel/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_driveel_contract.py`
