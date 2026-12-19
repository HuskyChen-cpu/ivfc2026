# PhotoDAgger（arXiv 2612.28250v1；Toyota InfoTech；特权自对弈教师→相机学生 on-policy 蒸馏 + 渲染→照片特征翻译器 Φ + teacher/human source token；HUGSIM-345 HD 0.408/RC 0.498 vs BC 0.322/0.431、Gigapixel-style 0.320/0.434、RAP-style 0.310/0.415；NAVSIM navhard EPDMS 44.8 vs BC 42.9；paper arXiv nonexclusive-distrib 1.0；无自有代码/权重/项目页，仅外部 PufferDrive 链接，snapshot 4 metadata files only；S7/S5 自对弈蒸馏/渲染→照片特征迁移 watchlist）

更新：2026-12-18  
来源：arXiv **2612.28250v1**（提交 2026-12-17；cs.RO 主类+cs.CV；无 comments/journal ref；HTML **17 表/7 图**（Tables 1–5 + S1–S12；Figures 1–4 + S1–S3）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；2 作者 **Chihiro Noguchi**、**Takaki Yamamoto**，**InfoTech, Toyota Motor Corporation**（邮箱 `{chihiro_noguchi_aa, takaki_yamamoto}@mail.toyota.co.jp`）；无项目页/自有代码 URL；唯一外部 GitHub 参考 **`https://github.com/Emerge-Lab/PufferDrive`**；2026-12-18 GitHub 精确标题/PhotoDAgger 搜索 **0 相关匹配**（仅无关 photodagger-com）；snapshot **4 元数据文件**（无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：自对弈 RL 在向量化状态上可跑 ~10^12 agent steps 得到闭环鲁棒策略，但相机 E2E 无法承受逐步渲染成本；DAgger 将特权教师蒸馏到渲染图像学生可继承渲染域技能，然而学生自己驶入的状态只存在渲染、没有真实照片，现有 encoder 对齐（Gigapixel/RAP 类）把映射留在部署模型、由固定 planner 外推。**PhotoDAgger** 把映射移进训练：① **特征翻译器 Φ**（token 间 attention）在成对 render/photo 日志状态上学习 render→photo 特征映射与逆 Φ⁻¹（`L_reg + λ_cyc L_cyc + λ_fun L_fun`，λ_cyc=0.1、λ_fun=1；L_fun 通过冻结 planner 输出/分数）；② 三阶段：stage0 特权自对弈教师 π_T（GPUDrive/PufferDrive PPO，~10^12 agent steps，8 CARLA towns+12 nuPlan tiles，512 并行世界、1–150 车）；stage1 在四格 (a) 学生自己 DAgger rollouts 渲染+教师标签、(b) 日志状态渲染+人类标签、(c) 日志照片+教师标签、(d) 日志照片+人类标签上联合训练 encoder+planner（无域对齐损失；50M steps@210×126 + 25M steps@434×252，8 GPU/8 worlds、每世界 6 相机 agent）；stage2 冻结 E/f 拟合 Φ、Φ⁻¹（40 epochs、128 对/批、AdamW 1e-3 cosine）；stage3 冻结 encoder、固定 Φ 仅作用于学生自己 rollout 的渲染特征，继续训练 planner/scorer 5M steps（β=0，LR 2e-5）；部署丢弃 Φ，直接读真实照片并用人类 token；③ **source token**（teacher/human 嵌入加到 planner ego query，不进 encoder）让教师恢复/避撞能力与人类驾驶风格共存。学生为 DrivoR scoring：4 相机 434×252、冻结 DINOv2 ViT-S/14+LoRA rank32→4×16 scene tokens×256、64 proposals×8 poses/4s、PDM 子分数 scorer（NC·DAC 乘 5/5/2 加权项）、WTA L1（左右转权重 5）。结果（论文 HTML v1，**未实测**）：**HUGSIM-345 HD/RC = 0.408±0.005/0.498±0.006** vs BC 0.322±0.007/0.431±0.006、Gigapixel-style 0.320±0.018/0.434±0.016、RAP-style 0.310±0.004/0.415±0.003；NAVSIM navhard **EPDMS 44.8±0.3** vs BC 42.9±1.0、RAP-style 45.1±0.5；sim-only 0.184/0.361/1.9/12.2；去 Φ co-train 0.335/0.441/44.8；加 Φ 无 token 0.382/0.513/41.9（navhard −2.9）；PhotoDAgger 人类 token navhard NC .979/DAC .945/TTC .979/EP .755/2FC .545，教师 token EPDMS 32.7（NC .956/DAC .829/TTC .941/EP .822/2FC .424）；差距主要是 pace（teacher path at human pace 42.0 恢复 77%，human path at teacher pace 33.2 失去 96%）；Table 3 消融：无 Φ 0.334、L_fun-only 0.334、L_reg-only 0.384、去 L_cyc 0.374、去 L_fun 0.366、ours 0.408、unfrozen Φ 0.337、Φ 用于 logged 0.276；Table 4 scoring planner human token Φ 增益 +0.074 HUGSIM/−0.2 navhard，regression planner human token 仅 +0.020；Table 5 photo vs render 0.67m、teacher token on photo 0.43→1.07m；Table S12 模拟器闭环 575 车：PhotoDAgger human score 49.4/teacher token 55.1 vs 自对弈教师 89.2（completion 80.0/82.8 vs 97.2）。基线均在自研学生架构内重实现（434×252 vs 原始 1148×672/1024×576；教师/场景/预算不同），作者明确只能作受控设置比较、不能当作原始方法评测。**审计：无公开 PhotoDAgger 代码/权重/项目页，唯一外部 PufferDrive 链接；无 code-release 声明；GitHub 精确标题/PhotoDAgger 搜索 0；snapshot 4 metadata files only。** 局限：Φ 绑定固定 encoder、encoder 改动需重拟合；仅在日志状态监督并外推；哪些学生状态携带增益未分离；token 对比每模型仅一次 stage-1 run；教师风格非人类、pace 需人类标签；teacher 若人类化可能无需 token；无实车/on-road；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD。**S7/S5：自对弈→相机学生蒸馏/渲染→照片特征翻译/source token watchlist；不是策略/教师，does not change AlignDrive→SparseDriveV2→HiP-AD order、SafeDriveVLA fallback 或 S5 LEAD/CaRL teacher route。**

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **PhotoDAgger: On-Policy Distillation of Self-Play Driving Policies into End-to-End Planners via Render-to-Photo Feature Translation** |
| arXiv/状态 | **2612.28250v1**（2026-12-17；cs.RO 主类+cs.CV；无 comments/journal ref；HTML **17 表/7 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Chihiro Noguchi、Takaki Yamamoto；InfoTech, Toyota Motor Corporation；邮箱 `{chihiro_noguchi_aa, takaki_yamamoto}@mail.toyota.co.jp` |
| 项目/代码/许可 | 无项目页/自有代码/权重 URL；唯一外部 `https://github.com/Emerge-Lab/PufferDrive`；2026-12-18 GitHub 精确标题/PhotoDAgger 搜索 0 相关；无 repo/commit/LICENSE；paper arXiv nonexclusive-distrib 1.0；外部 GPUDrive/PufferDrive、DrivoR、DINOv2 ViT-S/14+LoRA、NAVSIM/nuPlan、HUGSIM 3DGS、CARLA 地图/nuPlan tiles、基线实现各自条款；snapshot 4 元数据文件 |
| 方法/评测 | 特权自对弈教师 PPO GPUDrive/PufferDrive ~10^12 steps → 相机学生 DrivoR scoring（4 相机 434×252、DINOv2 ViT-S/14+LoRA r32、4×16 tokens、64 proposals×8 poses/4s、PDM scorer）；四格 (a)-(d)+source token；co-train 50M+25M、Φ 40 epochs/128 对、stage3 5M；HUGSIM 345 场景闭环 HD/RC、NAVSIM navhard EPDMS/S2、模拟器闭环 575 车；无实测 latency |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **四格与阶段**：行=图像域 render/photo、列=谁驶入状态 student/human、标签来源 teacher/human；cell(a) 学生 DAgger 渲染+教师标签；cell(b) 日志渲染+人类标签；cell(c) 日志照片+教师标签；cell(d) 日志照片+人类标签。Φ 仅 render/photo pair (b/d) 拟合，部署丢弃；stage3 只把 Φ 用于 (a) 渲染特征；source token 标记标签来源而非图像域（教师标签也在 photo(c)、人类标签也在 render(b)），避免 photo 域标签冲突。
- **训练**：教师 GPUDrive/PufferDrive PPO，8 CARLA towns（Town01–07/Town10HD）+12 nuPlan tiles（Boston/Las Vegas/Pittsburgh/Singapore），512 并行世界、1–150 车、dt0.3s、12 discrete actions、速度上限 20m/s、episode 1200 steps/360s、5% blind/10% hard brake；先 5.8e11 steps CARLA towns、再至 10^12 混合，8 GPUs、batch/updates 36.8M agent steps。学生先 BC 8 epochs on teacher simulator trajectories（batch8 LR2e-4），stage1 co-train 50M@210×126+25M@434×252，8 GPUs×8 worlds×6 camera agents，每 20 sim steps fork 4s teacher labels，fork collision 或 >2m 出路面丢弃，replay 25k/GPU、batch8，每 sim step 1 gradient+每 10 步 offline cells，β teacher-mix 4M steps 线性 1→0，AdamW 2e-4→2e-5，GridMask p0.7 ratio0.5；stage2 Φ/Φ⁻¹ 40 epochs batch128 pairs LR1e-3 wd.01 cosine，λ_cyc=.1/λ_fun=1；stage3 5M steps β=0 LR2e-5 after 2k warmup；部署丢弃 Φ，直接照片+人类 token。
- **Table 1 主结果**：HUGSIM 345 HD/RC：BC 0.322±.007/0.431±.006；Sim-only 0.184/0.361；Gigapixel-style 0.320±.018/0.434±.016；RAP-style 0.310±.004/0.415±.003；Co-train teacher-only 0.337±.008/0.416±.009；+Φ 0.372±.020/0.472±.017；Co-train no token 0.335±.008/0.441±.007；+Φ 0.382±.005/0.513±.007；Co-train source token 0.334±.014/0.426±.013；**PhotoDAgger 0.408±.005/0.498±.006**。NAVSIM navhard EPDMS/S2：BC 42.9±1.0/52.3±.9；Gigapixel-style 41.7±.6/54.4±.4；RAP-style 45.1±.5/54.7±.4；Co-train teacher-only+Φ 37.7±1.1/52.4±.8；PhotoDAgger 44.8±.3/56.9±.8；sim-only 1.9/12.2。
- **Table 2 navhard 子分**：PhotoDAgger human NC .979/DAC .945/TTC .979/EP .755/2FC .545/EPDMS 44.8；teacher .956/.829/.941/.822/.424/32.7；BC .983/.941/.976/.808/.689/42.9；co-train none .978/.936/.977/.756/.581/44.8；co-train+Φ none .979/.923/.974/.757/.424/41.9；co-train human .976/.947/.967/.773/.591/45.0；teacher .969/.941/.965/.764/.541/44.9。
- **Table 3 消融**（HD/RC/EPDMS）：无 Φ 0.334±.014/0.426/45.0±.6；L_fun-only 0.334±.005/0.424/45.3±.5；L_reg-only 0.384±.004/0.477/44.4±.9；w/o L_cyc 0.374±.009/0.462/44.6±.3；w/o L_fun 0.366±.018/0.441/44.5±.8；ours 0.408±.005/0.498/44.8±.3；unfrozen Φ 0.337±.015/0.408/44.9±.4；Φ on logged 0.276±.010/0.332/43.8±.3；L_reg 拿大部分增益，L_fun 仅与 L_cyc 同用有效，固定 Φ+应用学生自己状态是关键；navhard 全臂 44.4–45.3。
- **Table 4/5**：Φ 增益 ΔHUGSIM/Δnavhard：regression none +.056±.010/−3.9±.4、human +.020±.008/+1.2±.8、teacher +.073±.005/+.7±.7；scoring none +.047±.013/−2.9±1.0、human +.074±.020/−.2±.7、teacher +.076±.002/−12.2±1.7。photo vs render：中位 ADE .69/.80/.67/.67m（no token w/o Φ、no token w/Φ、token w/o Φ、token w/Φ）；human-vs-teacher-token on photo .43→1.07m；scorer rank Spearman .83/.81/.82/.82；to human photo 1.09/1.34/1.10/1.12m、render 1.17/1.22/1.12/1.05m；encoder probe 始终 1.00 分域。
- **补充**：Table S2/S3 重实现基线差异（DrivoR 0.357/48.3；Gigapixel-DrivoR 0.385/50.1；DrivoR-Reg 0.207/25.5；BC 0.322/42.9；输入 434×252 vs BC 1148×672/RAP 1024×576；teacher/scenarios/budget 不同；原报告 Gigapixel +.028 over BC 在这里为 −.002；作者警告不能与原论文数字直接比较）；S4 共享 encoder gap 4.9/4.2 vs 分离 encoder 159/291；S8 teacher path at human pace 42.0（恢复 77% 44.8-vs-32.7 差距）/human path at teacher pace 33.2（失去 96%）；S12 模拟器闭环 575 车：PhotoDAgger human completion80.0/collision11.3/offroad19.3/score49.4、teacher token 82.8/8.9/18.8/55.1 vs 自对弈教师 97.2/3.5/4.5/89.2；S1 reward weights。
- **局限**：Φ 固定 encoder 需重拟合；仅日志状态监督、外推到学生状态；未区分哪些学生状态有增益；token 对比仅一次 stage-1 run/模型；教师风格非人类，pace 来自人类标签；teacher 若人类化可能无需 token；基线在自研架构内重实现，仅受控设置比较；无实车/on-road；无代码/权重/License；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 PhotoDAgger repo/code/weights/checkpoint/项目页；abs/HTML 无自有代码 URL；唯一外部 `https://github.com/Emerge-Lab/PufferDrive`（PufferDrive simulator ref [15]）；2026-12-18 GitHub 精确标题/PhotoDAgger 搜索 0 相关（仅无关 photodagger-com）；无 code-release 声明；snapshot 4 metadata files only。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无自有 repo/权重 LICENSE；外部 PufferDrive/GPUDrive、DrivoR、DINOv2 ViT-S/14+LoRA、NAVSIM/nuPlan navtrain/navhard、HUGSIM 3DGS 场景、CARLA town maps/nuPlan tiles、nuscenes/基线实现各自条款，未下载；无权重/数据/PDF。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（17 表/7 图）+ GitHub 精确标题/PhotoDAgger 搜索 + 代码发布声明审计；snapshot 4 metadata files only；无代码可执行；无 PhotoDAgger/GPUDrive/PufferDrive/DrivoR/HUGSIM/NAVSIM/GPU/CUDA/CARLA 运行；无 `__pycache__`/`.pyc`/`.pytest_cache`；`test_photodagger_contract.py` 通过。
4. **边界**：特权自对弈→相机学生蒸馏/渲染→照片特征翻译方法，不是 CARLA0.9.16/B2D0.0.4 策略/环境；不是 S7 fixed-rig 6V+5 radar/LiDAR（仅 4 相机 434×252）；非 S5 work-zone/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：自对弈特权教师蒸馏 + 渲染→照片特征翻译 + 标签来源 token watchlist；不是部署候选/教师。**
- 可借鉴：把 render→photo 适应放训练期（部署丢弃翻译器），而非冻结 planner 仅对齐 encoder；只在学生自己 DAgger 状态上应用 Φ，避免只拟合日志状态外推；多源标签（教师/人类）用 source token 分离“技能”和“风格”；四格训练矩阵隔离域与标签来源；HUGSIM 闭环 3DGS + NAVSIM navhard 双评测；严格披露基线重实现差异。
- 不可直接用于 S7/S5：无公开代码/权重/License；学生仅 4 相机 434×252 无 LiDAR/radar，非 S7 fixed-rig 6V+5 radar/LiDAR、非 CARLA0.9.16/B2D0.0.4；需特权自对弈教师（GPUDrive/PufferDrive，PPO ~10^12 agent steps、8 GPUs）、CARLA town maps+nuPlan tiles、HUGSIM/NAVSIM 数据与 8-GPU 渲染训练；无实车/on-road；无 S5 work-zone/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_photodagger_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- snapshot 仅 4 元数据文件：`repos/ad_models/photodagger/{ABSTRACT.md,FACTS.json,SOURCE.md,repo_audit.json}`；无 `code/`、无 `cpu_check_output.txt`、无 `commits.txt`；无权重/数据/PDF；无 `__pycache__`/`.pyc`。
- 断言覆盖 arXiv/许可/作者/单位/无 repo/GitHub 搜索 0/PufferDrive 外部链接、Tables 1–5/S1–S12 关键数值、局限、S7/S5 路线不变。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.28250v1（2026-12-17，cs.RO+cs.CV，17 表/7 图，paper arXiv nonexclusive-distrib 1.0，2 作者 Toyota InfoTech）；无项目页/自有代码 URL，仅外部 PufferDrive 链接；GitHub 精确标题/PhotoDAgger 搜索 0；snapshot 4 元数据文件；未实测。
- 特权自对弈教师、四格 DAgger、render→photo 翻译器 Φ/Φ⁻¹、source token、三阶段训练、HUGSIM 345/NAVSIM navhard/模拟器闭环结果、基线重实现 caveat、局限与 S7/S5 watchlist；未实测。

### 没证明

- 任何 PhotoDAgger/GPUDrive/PufferDrive/DrivoR/HUGSIM/NAVSIM 运行、权重加载、训练/推理/闭环复测、Tables 1–5/S1–S12 或 Figures 1–4/S1–S3 复现、模拟器 launcher/CARLA runtime、任何 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 集成或真实车/安全认证；**未实测**。
