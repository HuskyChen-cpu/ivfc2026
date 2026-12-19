# SafeRoute-MoE：实时驾驶 VLA 的安全关键性确定性路由（新威研究院/吉利；SHOT 突发危险语义 MoE 错路由 50–85%；4-query 空间注意力 criticality gate+确定性 E_safe 覆盖+float64 温度校准；9 实时设置 7 个最低 Col@2%FB、AutoVLA T-M −7.55pp、Impromptu T-L −8.82pp；A100 head 1.44/0.66ms；paper CC BY 4.0；无公开 code/weights；S7/S5 sudden-hazard/safety-routing watchlist）

更新：2026-12-17  
来源：arXiv **2612.03080v1**（2026-12-02；cs.CV；comments **23 pages, 7 figures**；no journal ref；HTML **12 编号表/7 图**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；作者 Zikun Guo（通讯）、Chongchong Song、Minglan Chen、Jinyou Zhai、Rongjin Zou（School of Autonomous Driving, Xinwei Institute of Artificial Intelligence, China；Geely Automobile Research Institute (Ningbo) Co., Ltd., China）；**无公开 code/weights/data**（abs/HTML 无 code/project link，GitHub 精确标题搜索 0）；snapshot 4 元数据文件（无 `code/`、无 `cpu_check_output.txt`）。

结论先行：驾驶 VLA 采用 MoE 路由平衡容量/计算，但真实安全取决于物理制动截止线附近的**罕见突发危险**，而训练日志由日常巡航主导。**SHOT 突发危险基准**诊断：语义 MoE 路由器把 **77.6%–85.3%** 的突发危险错路由到非紧急专家（空间注意力语义路由器仍错 50.2%–60.1%）；Tier M 错路由危险碰撞率 **26.00%** vs 正确路由 **11.79%**。**SafeRoute-MoE** 用双通道确定性路由头：① **4-query 空间注意力 criticality gate** + quadratic tail-margin regularizer 抑制停放遮挡物附近 hard-negative 误报；② 当校准 p_crit>θ 时**确定性覆盖**语义 skill router，激活**独立 safety expert E_safe**（不参与 load-balancing），另 3 个 load-balanced skill experts 保持日常轨迹精度；③ 后验 **float64 验证集温度缩放**校准浅层/深层退出概率。在 Qwen-Drive/AutoVLA/Impromptu-VLA × Tiers S–XL 评估：九个实时设置（S–L）中 7 个 Col@2%FB 最低、12 个总设置中 9 个 Haz/Ctrl AUC 最高、72 对比较中 48 对 Holm 显著；AutoVLA T-M −7.55pp、Impromptu-VLA T-L −8.82pp；head 仅 2.87M 总参数，A100 上日常 1.44ms/紧急 0.66ms。但无代码/权重、SHOT 仅开放环静态遮挡帧、XL 延迟 818–7,376ms 饱和、强眩光/真实 nuScenes OOD 有回退；**S7/S5 突发危险/安全路由方法 watchlist**，不是策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **SafeRoute-MoE: Safety-Criticality-Aware Deterministic Routing for Real-Time Driving Vision-Language-Action Models** |
| arXiv/状态 | **2612.03080v1**（2026-12-02；cs.CV；comments 23 pages, 7 figures；no journal ref；HTML 12 编号表/7 图；PDF 未下载；paper **CC BY 4.0**） |
| 作者/单位 | Zikun Guo（通讯）、Chongchong Song、Minglan Chen、Jinyou Zhai、Rongjin Zou（School of Autonomous Driving, Xinwei Institute of Artificial Intelligence, China；Geely Automobile Research Institute (Ningbo) Co., Ltd., China） |
| 代码/许可 | **无公开 code/weights/data 仓库**（abs/HTML 无 code/project link；GitHub 精确标题搜索 0，2026-12-17）；paper CC BY 4.0；外部 Qwen-Drive/AutoVLA/Impromptu-VLA 骨干与 SHOT/HIDE/nuScenes 数据未下载。Snapshot 4 元数据文件（FACTS.json/repo_audit.json/ABSTRACT.md/SOURCE.md），无 code/、无 cpu_check_output.txt |
| 方法/评测 | 冻结 VLA 4 帧相机历史+导航 prompt，前视 token 退出深度 Tiers S d0/M d8/L d16/XL d32-36（Qwen-Drive N60/2560、AutoVLA N120/2048、Impromptu-VLA N144/2048）；head 输出 p_crit+10×2 5s@0.5s 轨迹；SHOT 15,106 帧（8,717/1,683/4,706；test 1,399 hazards+1,399 ctrl+1,908 clean）+ HIDE 400 + real nuScenes 501 + 5-fold CV；Col@2%FB/Haz-Ctrl AUC/Clean-Ctrl ADE/FPR/ECE/Top-1 misroute |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法细节**：4-query 空间注意力 criticality gate + quadratic tail-margin regularizer；p_crit>θ 时 hard switch（非软混合，避免日常轨迹漂移）跳过 skill channel 激活 isolated E_safe；3 个 load-balanced skill experts；后验 scalar T_cal∈[0.1,50] 在 scene-disjoint val split 上用 float64 L-BFGS（≤60 iter，binary NLL）校准，解决深层 float32 logit saturation；Tiers S/M/L/XL 对应 d=0/8/16/32或36；输出 10 步 2D 轨迹（5s@0.5s）。
- **基准**：SHOT 由 nuScenes key frames 构成：15,106 帧 = 8,717 train/1,683 val/4,706 test（68 scenes）；test 1,399 突发危险（behind static occluders；walking pedestrians 366、running children 245、cyclists 336、oncoming cars 452）+ 1,399 matched ctrl + 1,908 clean；val ctrl 占负样本 70.0% vs test 42.3%。HIDE OOD 400 帧（occlusion sev3/glare sev5/fog sev4）；real nuScenes zero-shot 501 帧（29 hazards vs 472 sidewalk controls）；82+ hazard scenes 5-fold scene-disjoint CV。
- **指标/统计**：Col@2%FB=latency-aware collision at 2% false-brake budget（运动学停车模型含推理延迟 τ_bb+τ_head、执行滞后 0.1s、最大减速 6.0 m/s²）；Haz/Ctrl AUC、Clean/Ctrl ADE、FPR@2% Err、ECE、Top-1 misroute；3 seeds；1000-resample scene-clustered 95% bootstrap；Holm-corrected Exact McNemar p<0.05；6 个参数匹配基线（Dense/Std-MoE/MoSE/MoD/Spat-MoE/ReflexVLA；2.32–2.87M total）。

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 1 Qwen-Drive 诊断 | Top-1 Misroute/overall Col@2%FB：Tier S Std 77.6±9.0/61.95±1.28、Spat 57.1±10.9/21.73±1.40、SafeRoute **36.2±4.0/17.54±2.94**；Tier M Std 79.1±1.9/40.77±1.69、Spat 60.1±9.5/20.49±1.03、Safe **31.1±3.8/17.27±0.54**；Tier L Std 79.8±3.7/25.45±0.48、Spat 50.2±3.3/17.08±0.38、Safe **36.5±5.0/14.06±1.03**；Tier XL Std 85.3±3.1/47.94±1.97、Spat 50.4±6.2/29.83±0.67、Safe **55.3±1.9/32.19±0.33** | Tier M 错路由危险碰撞 26.00% vs 正确 11.79% |
| Table 2 主结果 | 9 个实时设置（Tiers S/M/L×3 backbones）SafeRoute **7/9** Col@2%FB 最低、总 12 设置 **9/12** AUC 最高、**48/72** pairwise Col Holm p<0.05；Qwen T-L **14.03** vs MoD 15.94；AutoVLA T-M **68.45** vs ReflexVLA 76.01（−7.55pp, p=3.32e-14）；Impromptu-VLA T-L **43.20** vs MoD 52.01（−8.82pp, p=3.96e-14），AUC .847→.887 | 非全胜：Qwen T-M MoD 15.96 < Safe 17.13；XL 饱和 |
| Table 4 消融 | T-M Full 17.13±.61/AUC .929/Clean ADE 4.85/FPR .66/ECE 3.37；w/o deterministic override 18.27；w/o spatial gate MeanPool **41.82**/.820/ECE7.57；+load-balance on E_safe 18.32；w/o temp 17.20/ECE6.60；E=2 18.68；E=8 18.70。T-L Full 14.03±.98/.940/4.58/ECE4.63；w/o override 14.11；w/o spatial gate 27.90；+load balance 13.46（val-cal 28.81）；w/o temp 14.11/ECE6.48 | spatial gate 最关键 |
| Table 5 温度缩放 | 12 设置平均 uncal ECE **13.10% → 7.13%**（Δ−5.97pp），但平均 validation-calibrated Col **57.87%** vs oracle 52.57%；Val-Cal FB 1.50%、FPR Err 0.89pp；Qwen T-S/M/L/XL T_cal 4.81/5.08/5.30/5.97，ECE 6.72→3.72/6.60→3.37/6.48→4.63/9.19→5.14，val-cal Col 24.16/21.35/25.45/45.87 vs oracle 17.44/17.13/14.03/32.17 | val/test ctrl 比例差使阈值保守；Qwen T-XL FBR 0.34% |
| Table 6 OOD | 5-fold CV Col T-M 24.81/AUC .927、T-L 24.86/.928（差于最佳基线 ReflexVLA 21.88/Spat-MoE 23.69，Δ+2.93/+1.17）；HIDE occlusion T-M 33.54 vs Dense36.04、T-L 32.71 vs Reflex35.62；**glare T-M 29.79 vs Reflex25.83（差）**、**T-L 37.71 vs Spat24.38（差 +13.33）**；fog T-M 16.25 vs Reflex16.46、T-L 15.42 vs Reflex17.08；real nuScenes zero-shot AUC T-M **.734** vs MoD .828、T-L **.698** vs MoSE .796 | 真实/眩光回退是重要 caveat |
| Tables 7/11 效率 | Qwen-Drive SafeRoute total **2.87M**、active **2.19M routine/0.95M emergency**、FLOPs **160.0/79.4M**、p50 **1.44/0.66ms**、p95 1.47/0.67ms、infer VRAM 13.3MB、train 344.1MB；Dense 2.79M/82.9M/0.40ms；Std-MoE 2.85M/5.7M/0.98ms；AutoVLA Safe 2.64M active 1.96/0.83M，p50 1.43/0.66ms；Impromptu Safe 2.65M active 1.97/0.84M，p50 1.44/0.66ms | routine 1.43–1.51ms/emergency 0.66ms（A100 uncontended） |
| Table 8 分类 | Qwen T-L SafeRoute 全 hazard 类型/速度区间最低：ped 17.21 vs Reflex19.03（−1.82pp）；child 25.71 vs MoD28.71（−2.99pp）；cyclist 9.82 vs MoD11.11；oncoming 8.26 vs MoD8.78；[8,16)m/s 33.24 vs MoD36.53（−3.29pp） | T-M 在 [4,6)m/s 领先 6.21 vs 8.23；Dense/MoD 在 T-M running child/oncoming 略优 |
| 局限 | Tier XL 全深度延迟 818.1ms Qwen / 2,187.9ms AutoVLA / 7,375.7ms Impromptu；kinematic always-brake floor 20.30/59.83/93.85% 饱和所有 heads；zero-shot HIDE sev5 眩光过激活 spatial gate（T-L 37.71% 落后 Spat24.38）；real nuScenes AUC .734/.698 落后 MoD .828/MoSE .796；SHOT val ctrl 70.0% vs test 42.3% 造成阈值保守，val-cal Col 与 oracle 有差；无代码/权重/数据；外部骨干/数据未含；SHOT 为开放环静态遮挡突发危险帧，非闭环；A100 head latency only；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD | 未实测 |

---

## 3. 代码/项目页审计/边界

1. **可用性/许可**：**无公开 code/weights/data**（abs/HTML/论文正文无 code/project link；GitHub 精确标题搜索 0，2026-12-17）；paper CC BY 4.0；外部 Qwen-Drive/AutoVLA/Impromptu-VLA、Qwen/AutoVLA/Impromptu 权重，SHOT/HIDE/nuScenes 数据与 HIDE 生成器各自条款未下载。Snapshot 4 元数据文件，无 `code/` 或 `cpu_check_output.txt`。
2. **审核内容**：2026-12-17 CPU-only 解析 abs/HTML：arXiv 2612.03080v1（2026-12-02；cs.CV；comments 23 页/7 图；no journal ref；HTML 12 编号表/7 图；PDF 未下载；CC BY 4.0）；5 作者/2 单位（Xinwei Institute of AI School of Autonomous Driving；Geely Automobile Research Institute Ningbo）；Tables 1–12 与正文/结论边界；无代码执行/GPU/权重/数据/CARLA、无 PDF。
3. **边界**：SafeRoute-MoE 是冻结驾驶 VLA 上的**安全关键性路由头/校准方法**，不是新端到端策略或 CARLA 环境；实验在 SHOT 突发危险基准（nuScenes key frames behind static occluders）开放环 + HIDE 物理退化 + 真实 nuScenes 零样本帧 + 5-fold CV；评估 3 个 VLA 骨干的中间层前视 token，Tier XL 延迟 0.8–7.4s 使全深度饱和；没有 closed-loop/CARLA0.9.16/B2D0.0.4、fixed-rig 6V 1600×900/5 radar、S5 runtime/LEAD；STRONG glare/real nuScenes OOD 有回退；无公开代码/权重；非策略/教师。

---

## 4. 对 S7/S5 的判断

**S7/S5：sudden-hazard / safety-routing / OOD 评测方法 watchlist，不是部署候选/教师。**
- 可借鉴：① **路由崩溃诊断**：语义 Top-1/空间语义路由器对突发危险错路由 50–85%，错路由碰撞率 >2× 正确路由；对 S7/S5 的 MoE/VLA 路由需单独测 rare hazard，而不是只看平均 clean ADE/DS；② **criticality gate 与 skill routing 解耦** + **确定性 safety expert 覆盖**（不参与 load balancing），避免稀有危险被均衡损失稀释；③ **float64 validation temperature scaling** 与 FPR@2% 保守阈值，及 **val/test ctrl 组成偏移**对阈值迁移的警告；④ **latency-aware Col@2%FB**：把 backbone+head 延迟纳入运动学刹车距离，适合 S7/S5 实时安全评估；⑤ head 仅 2.3–2.9M、A100 1.44ms/0.66ms，说明轻量附加头可接入冻结骨干。
- 不可直接用于 S7/S5：无公开 code/weights/data；依赖 Qwen-Drive/AutoVLA/Impromptu-VLA 中间层 token 出口（d=0/8/16/32-36），需改模型/提取 hook；仅 SHOT 静态遮挡开放环突发危险帧（非 CARLA 闭环、非真实道路闭环），Tier XL 延迟 818–7,376ms 饱和；HIDE 眩光 T-L 37.71% 回退、real nuScenes 零样本 AUC .734/.698 落后；无 fixed-rig 6V/5 radar/LiDAR/radar 或 S5 work-zone/active_scenarios/ConstructionObstacle/InvadingTurn/LEAD 集成；非策略/教师。**不改变 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_saferoutemoe_contract.py` 已运行通过（CPU-only 论文/HTML 元数据检查，无 GPU/权重/数据/模型）：
- 快照仅 4 个元数据文件；无 `code/`、无 `cpu_check_output.txt`；无 `__pycache__`/`.pyc`。
- 事实文件：`repos/ad_models/saferoutemoe/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.03080v1、2026-12-02、cs.CV、23 pages/7 figures comments、HTML 12 编号表/7 图、CC BY 4.0、5 作者/2 单位；
- 无公开 code/weights/data（无 link、GitHub 精确标题 0）；snapshot 4 元数据文件；
- 方法/Tables 1–12/关键数值/局限/保守边界；未实测。

### 没证明

- Qwen-Drive/AutoVLA/Impromptu-VLA 权重与 SafeRoute-MoE 头、SHOT/HIDE/nuScenes 数据、Tables 1–12 复现、3-seed/bootstrap/Holm 统计、A100 延迟/显存、真实闭环/CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移。**未实测**。
