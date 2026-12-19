# ClearDrive（arXiv 2612.28093v1；单作者 Mengxu Ma；NAVSIM/nuPlan camera-LiDAR 解耦世界建模：刹车灯 0.24% 像素压暗使 camera-LiDAR PDMS 跌 13.6–36.8 分；训练期 occupancy head + 推理期无相机 4 帧 LiDAR 静态分支 + 单向乘性评分；navtest 89.68 PDMS/120 crashes（WoTE 190，−36.8%）、unfiltered 136-log 85.54 第一、Queue-BL 82.43 vs WoTE 33.95，55.9M/16.95 ms/262.7 MiB RTX4090；paper arXiv nonexclusive-distrib 1.0；无公开代码/权重/118-log benchmark（称 upon publication 发布），snapshot 4 metadata files only；S7/S5 camera-LiDAR 解耦/无相机静态 LiDAR 安全分支 watchlist）

更新：2026-12-18  
来源：arXiv **2612.28093v1**（提交 2026-12-17；cs.CV；comments **24 pages, 6 figures, 24 tables**；无 journal ref；HTML **24 表/6 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；单作者 **Mengxu Ma**（arXiv abs/HTML 未印机构；HTML 脚注 Preprint. December 17, 2026.）；无项目页/代码 URL；论文 Section 6 明言 **“Code, weights, and our 118-log benchmark will be released upon publication.”**；2026-12-18 GitHub 精确标题搜索 **total_count 0**（泛化 ClearDrive 仓库均无关）；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、无 `cpu_check_output.txt`、无 `commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：端到端多传感器驾驶常把相机与 LiDAR 早期融合进共享 BEV，默认 3D 几何能约束 2D 视觉线索，但论文在 NAVSIM 118 个未见测试日志、2,571 个真实排队帧中发现：**只把前车刹车灯压暗（前视图像 0.24% 像素，LiDAR 完全不动）**，TransFuser/DiffusionDrive/DiffusionDriveV2/WoTE 的 PDMS 暴跌 **13.58–36.75** 分、crashes 激增（WoTE 70.70→33.95、255→1,484；DDv2 39.33→25.75、1,338→1,811），等面积车身压暗仅 ≤1.3 分；当前帧检测仍完整（WoTE 共享 BEV t=0 召回 83.0% vs 83.0%），未来 4s 障碍召回从 54.3% 掉到 45.5%（−8.8），说明单帧 LiDAR 缺速度线索、紧耦合让 2D 刹车灯主导未来预测。根因还包括 filtered NAVSIM 隐藏静止队列：unfiltered 136 日志 69,405 帧中 34.05% 静止、30.31% 持续停（navtest 仅 0.025%），使 RL 激进策略 DDv2 在真实队列崩到 75.64 PDMS/1,002 crashes。**ClearDrive** 将显式世界建模拆开：① 共享 BEV 4 帧 LiDAR+多视角相机 planner（ImageNet ResNet-34、256×256/0.25m BEV、64 BEV tokens、K=256 K-means anchors×8 waypoints 0.5–4.0s、2 层 cross-attn、imitation+NC/DAC/EP/TTC/Comfort、log-PDM）；② **仅训练期** 0.78M 多步 occupancy head（0.5–4.0s 动态占用+越野+t=0 静止/全障碍，推理剪掉省 3.51ms）；③ **推理期始终启用** 独立无相机 4 帧 LiDAR 静态分支（0.70M FPN CNN，128×128 静止障碍概率图，严格因果 past speed <0.5m/s；对相机输入精确零导数；navtest 静止障碍 72.1% IoU/79.2% recall）；④ 单向乘性风险评分：阈值 `p_stat=0.40`，9 点 3×3 足迹（5.176×2.297m）取 Top2Mean，步权 1.0/0.5，前向 TTC 投影 0.9s，`v_stop=0.2m/s`，`p_NC_final=p_NC(1−0.90 R_stat)`、`p_TTC_final=p_TTC(1−0.60 R_ttc)`，只降不升（全阻挡候选屏障 `0.5 ln10≈1.15`）；训练加 camera dropout（50% clean/20% feature U(0,0.2)/30% color-patch）与 hard-negative 排序损（top-16 safe vs top-32 unsafe，ep6 起合并）。结果（论文 HTML v1，**未实测**）：无驾驶预训练、30 epochs/103,288 navtrain scenes、55.86M active params（56.63M training）；**navtest 12,146 帧 89.68 PDMS/120 crashes**（3 seed 89.66±0.02、119±5.4 crashes；统一重评 WoTE 87.80/190、DDv2 90.47/205、GTRS-Dense 90.25/140；比 WoTE 少 36.8% collisions）；**unfiltered 136 日志 85.54 PDMS（3-seed 85.55±0.16）第一**（GTRS 82.73、WoTE 82.07、DDv2 75.64/1,002 crashes）；**Queue-BL 82.43±0.77**（WoTE 33.95、DDv2 25.75、GTRS 61.76、TransFuser 29.75）；2,000 帧压力测试 Clean/Blackout/LiDAR-50/Rain-Snow：ClearDrive 89.7/85.7(44.3)/87.8(27.3)/82.7(60.3)，WoTE 87.7/77.8(50)/87.2(30)/75.5(79)，DDv2 90.7/78.6(115)/89.6(31)/74.8(126)，GTRS 90.8/51.4(376)/N/A/66.9(251)；RTX 4090 FP32 batch1 **16.95ms/262.7MiB**（WoTE 20.90ms/994.4MiB、DDv2 27.40ms/433.6MiB、GTRS 107.76ms/884.6MiB）；512k 轨迹校准 AUROC 0.952/Brier 0.079/False-Safe 10.5%（WoTE .929/.101/11.7%）。消融（Table 5）：A0 plain 1f 88.93/214 crashes/BL-Dim 32.81；A1 单帧 LiDAR 88.45/182/55.74；A2 去 camera dropout 90.07/123/83.32；A3 去 aux occupancy 89.44/146/81.14；A4 去 hard-negative 89.55/127/80.75；Base Only（去静态惩罚）89.61/130/71.00；Full 89.68/120/82.43；plug-in WoTE+Static 88.14/156/65.78、DDv2+Static 90.77/173/68.07（只后挂分支不够，须训练期视觉脱敏）。**NAVSIM 评测代码审计**：单轨迹 K=1 与官方 `pdm_score` 0.000 最大误差；发现 NAVSIM v1.1 默认批量 `pdm_scorer.py` 两处跨 proposal 耦合（lines 422–428 DDC 沿 proposal 轴求和；line 178 EP 用 batch 最大归一），token `0000548db87959c2` K=256 时 167/256 DDC、136/256 EP 错、最大总分误差 .6135；修复后 256 候选 0.000 误差。**仅记录，不改本地评测代码。** 局限：动态穿行交互（静态分支有意忽略运动目标；剩 120 collisions 中 119 帧自车运动、107 hard，含转弯 school bus 失败例）、±32m BEV 外目标（18 例）、静止分支 79.2% recall 上限、严重 LiDAR 退化、离线非反应式评测（需 future pseudo-simulation/closed-loop）；固定 nuPlan Chrysler Pacifica 足迹；无代码/权重/118 日志 benchmark/LICENSE；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD。**S7/S5：camera-LiDAR 解耦/无相机静态 LiDAR 安全分支/单向风险评分 watchlist；不是策略/教师，does not change AlignDrive→SparseDriveV2→HiP-AD order、SafeDriveVLA fallback 或 S5 LEAD/CaRL teacher route。**

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **End-to-End Driving via Decoupled Camera-LiDAR World Modeling** |
| arXiv/状态 | **2612.28093v1**（2026-12-17；cs.CV；comments 24 pages, 6 figures, 24 tables；无 journal ref；HTML **24 表/6 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Mengxu Ma（单作者；abs/HTML v1 未印机构；脚注 Preprint. December 17, 2026.） |
| 项目/代码/许可 | 无项目页/代码/权重/benchmark URL；论文 Section 6 称 **Code, weights, and our 118-log benchmark will be released upon publication**；2026-12-18 GitHub 精确标题搜索 0；无 repo/commit/LICENSE；paper arXiv nonexclusive-distrib 1.0；外部 NAVSIM/nuPlan/pdm_scorer、各 baseline checkpoints、ResNet-34 ImageNet、nuPlan maps/记录数据各自条款；snapshot 4 元数据文件（无 `code/`、`cpu_check_output.txt`、`commits.txt`） |
| 方法/评测 | 4 帧 LiDAR+多视角相机共享 BEV planner；训练期 0.78M 多步 occupancy head（推理剪掉）+ 推理期 0.70M 无相机 4 帧 LiDAR 静态分支；p_stat=.40/α_stat=.90/α_ttc=.60/9 点足迹/单向乘性评分；NAVSIM navtrain 103,288 / navtest 12,146 / unfiltered 136 日志 7,010 帧 / 118 日志队列 2,571 帧 / 422 自然未亮灯队列 / 2,000 帧传感器压力 / 512k 轨迹校准；RTX 4090 FP32 16.95ms/262.7MiB |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **诊断（Tables 1–2）**：118 日志/2,571 帧原始→压暗（Δ）/crashes：TransFuser 58.26→29.75（−28.51）/722→1,650；DiffusionDrive 58.99→33.65（−25.34）/605→1,474；DDv2 39.33→25.75（−13.58）/1,338→1,811；GTRS-Dense 67.74→61.76（−5.98）/27→335；WoTE 70.70→33.95（−36.75）/255→1,484；ClearDrive 82.02→82.43（+0.41）/91→106；Body Δ ≤1.3；Dusk/Grayscale 也测（GTRS grayscale 30.71）。WoTE BEV 召回 t=0 83.0 vs 83.0、4s 54.3→45.5（−8.8）；4s 静止 persistence 诊断令压暗碰撞 250→12。
- **共享 BEV planner（§4.1）**：4 帧 ego-aligned LiDAR `t=-1.5,-1.0,-0.5,0.0s` 堆成 4×256×256（64m×64m，0.25m cell，去 z>0.2m 地面，cell 点数上限 5，归一到[0,1]）+ 当前多视角图像 256×1024 + 8-d ego status（command/velocity/acceleration）→ ImageNet ResNet-34 + 4 通道 LiDAR backbone 融合到 32×32 BEV 金字塔/64 BEV tokens（8×8，2D 位置编码+ego 条件）；K=256 K-means anchors，每 anchor 8 个 0.5–4.0s waypoints；沿 waypoint 采局部特征+时间卷积+几何/ego→256-d query；2 层 Transformer cross-attn 更新 query，offset MLP 修正 anchor，再以共享 query/cross-attn 预测 imitation 与 NC/DAC/EP/TTC/Comfort 五分数，log-PDM 权重 (.1,.5,.5,1.0) 选 top-1。
- **无相机静态分支与评分（§4.2–4.3）**：独立 0.70M FPN CNN 只吃 4 帧 LiDAR，输出 128×128 静止障碍概率图 `M_stat`（训练另伴随 aux all-obstacle map）；静止 GT 严格因果（t≤0 过去帧，车辆/行人/骑行者 past speed <0.5m/s 或 t=0 新出现）；与多模态编码器不共享权重、无相机通路 → 对任意 2D 扰动精确零敏感；navtest 静止障碍 72.1% IoU/79.2% recall（118 队列 79.1%/85.5%）。`p_stat=0.40`；`ρ(p,θ)=Top2Mean(M̃_stat(F(p,θ)))` 9 点足迹；`R_stat=max_t w_t ρ(p_t,θ_t)`，`R_ttc=max_t w_t I[||v_t||≥v_stop] ρ(p_fwd_t,θ_t)`，`w_t=1.0(t≤5)/0.5(t≥6)`，`v_stop=0.2m/s`，`Δt_ttc=0.9s`；`p_NC^final=p_NC(1−α_stat R_stat)`、`p_TTC^final=p_TTC(1−α_ttc R_ttc)`，默认 `α_stat=.90, α_ttc=.60`；Remark 4.1：∂M_stat/∂I≡0、`S_i≤S_i^base`（R=0 取等）、全阻挡候选屏障 `w2 log((1−α_stat R_stat)^-1)` 最大 0.5ln10≈1.15；静止/全障碍/8 步动态 occupancy 用 Focal-Tversky+BCE+Dice；L_total=L_traj+L_occ+L_hn。
- **训练（§4.4/§5.1/Table 7）**：camera dropout 50% clean/20% feature U(0,0.2)/30% color-patch；辅助 0.78M 多步 occupancy head 预测 8 步 0.5–4.0s 动态占用+越野+t=0 静止/全障碍，纯 LiDAR 输出 detach 后再入 aux head，推理剪枝（save 3.51ms）；trajectory WTA L1+imitation CE+5 分数 BCE；hard-negative 成对 margin+reweighted BCE（top-16 safe vs top-32 unsafe，权重 β_NC/DAC/TTC=1.0/.6/.5，margin .30/.30/.25/.35，λ=5.0/4.5/4.0，epoch6 起用组合分）；**无驾驶预训练**，30 epochs，103,288 navtrain scenes，batch96，AdamW decay1e-4，img LR1.5e-4/rest3e-4，cosine→1e-6，1.5-epoch warmup，clip5。总参数 training 56.63M/active 55.86M（ResNet34 21.28M、LiDAR+BEV 30.68M、planner 3.20M、static 0.70M、occ 0.78M）。
- **结果（Tables 3–6/8/11–24）**：navtest 12,146 帧：ClearDrive 89.68 PDMS（3-seed 89.66±0.02）/120 crashes（119±5.4）/55.9M/17.0ms；TransFuser 82.77/297、DD 87.45/227、WoTE 87.80/190、DDv2 90.47/205、GTRS 90.25/140；unfiltered 136 日志 85.54（3-seed 85.55±0.16，164 crashes/2.34%）第一，GTRS 82.73/106、WoTE 82.07/288、DDv2 75.64/1,002；Queue-BL 82.43；3 seeds Queue-BL 82.32±0.77、黑屏 85.68±2.52、雨雪 82.68±1.24。Table 4 压力：ClearDrive Clean 89.7/Blackout 85.7(44.3)/LiDAR-50 87.8(27.3)/Rain-Snow 82.7(60.3)，均领先；Table 18 未见腐蚀 fog 89.58±.11/blur 88.75±.49/glare 89.27±.18 vs WoTE 86.50/87.08/84.21。Table 6 时延/显存：ClearDrive 55.9M/16.95ms/262.7MiB/AUROC .952/Brier .079/FS 10.5%；+Occ 56.6M/20.46ms/265.7MiB/.949/.081/9.3%；WoTE 63.9M/20.90ms/994.4MiB/.929/.101/11.7%。Table 5 消融见上；Table 11 双向测试 BL dim −13.22 至 −33.53、Dusk+BL 恢复 +17.14 至 +41.22；Table 12 log-macro ClearDrive 82.83→83.17（+.34）/grayscale 82.81（−.02）vs WoTE 72.76→48.57；Table 14 422 自然未亮灯前车 ClearDrive 68.55/16 crashes（3.79%）vs WoTE 56.97/82（19.43%）；Table 15 最暗 10% 日志 ClearDrive 88.15/13 crashes vs GTRS 87.40/21；Table 16 对 WoTE 消除 153/引入 83（净 −70，−36.8%），静态惩罚修正 11/引入 1（11:1）；Table 20 unfiltered ClearDrive 85.54/164；Table 21 plug-in WoTE 88.14、DDv2 90.77 但压暗仍 −15.89/−7.31；Table 22 出发/停住分离：navtest lead dep 95.38/0/8.17m、ego dep 94.26/0/8.43m、persistent stop 86.11/0/0.87m（human 8.22/8.30/0.05）；118-log 相应 88.44/7/4.55、88.59/3/5.28、80.02/72/1.83；Table 23 运动车误报 pixel 1.62%、top-1 switch 241/12,146（1.984%，+3.49 PDMS/−10 crashes），严阈值 26 帧（0.214%，−0.011 PDMS，0 crash）；Table 24 WoTE+Static median ΔS_base +0.33/breach 61.62%/27.78%，ClearDrive −0.22/18.78%/5.28%。
- **NAVSIM 评测代码审计**：单轨迹 K=1 与官方 `pdm_score` 0.000 最大误差；发现 NAVSIM v1.1 默认批量 `pdm_scorer.py` 两处跨 proposal 耦合（lines 422–428 DDC 沿 proposal 轴求和；line 178 EP 用 batch 最大归一），token `0000548db87959c2` K=256 时 167/256 DDC、136/256 EP 错、最大总分误差 .6135；修复后 256 候选 0.000 误差。**仅记录，不改本地评测代码。**
- **局限**：动态穿行交互（静态分支有意忽略运动目标；剩 120 collisions 中 119 帧自车运动、107 hard，含转弯 school bus 失败例）、±32m BEV 外目标（18 例）、静止分支 79.2% recall 上限、严重 LiDAR 退化、离线非反应式评测（需 future pseudo-simulation/closed-loop）；固定 nuPlan Chrysler Pacifica 足迹；无代码/权重/118 日志 benchmark；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 ClearDrive repo/code/weights/118-log benchmark；arXiv abs/HTML 无代码/项目 URL；论文 Section 6 明确 release upon publication；2026-12-18 GitHub 精确标题搜索 total_count 0，泛化 ClearDrive 仓库均无关；snapshot 仅 4 元数据文件。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无 repo/权重/benchmark LICENSE；外部 NAVSIM/nuPlan/pdm_scorer、TransFuser/DiffusionDrive/DDv2/WoTE/GTRS-Dense/Hydra-MDP/WorldDrive 权重、ImageNet ResNet-34、nuPlan 地图与数据各自条款，未下载；无权重/数据/PDF。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（24 表/6 图）+ GitHub 精确标题/泛化搜索 + 代码发布声明审计；snapshot 4 元数据文件；无代码可执行；无 ClearDrive/NAVSIM/RTX4090/GPU/CUDA/CARLA 运行；无 `__pycache__`/`.pyc`/`.pytest_cache`；`test_cleardrive_contract.py` 通过。
4. **边界**：camera+4-frame LiDAR 解耦方法/NAVSIM 研究，不是 CARLA0.9.16/B2D0.0.4 环境/策略；不是 S7 fixed-rig 6V+5 radar/LiDAR；非 S5 work-zone/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：camera-LiDAR 解耦/无相机静态 LiDAR 安全分支/单向风险评分 watchlist；不是部署候选/教师。**
- 可借鉴：用独立 LiDAR 分支 + 单调乘性惩罚为安全关键静止障碍提供“视觉退化不影响 3D 安全”的架构模式；诊断 2D 视觉捷径（刹车灯）与未来 horizon 召回衰减；camera dropout/特征退化+hard-negative 排序；输入端不走相机/不共享权重保证零视觉敏感；4 帧 LiDAR 静态/运动分离；NAVSIM 多候选评测耦合 bug 的审计与单轨迹精确评分（供 S7/自研评测参考，不能改受保护 eval）。
- 不可直接用于 S7/S5：无论文代码/权重/118-log benchmark/License；仅 NAVSIM/nuPlan ResNet-34 camera+4 帧 LiDAR，非 CARLA0.9.16/B2D0.0.4、非 S7 fixed-rig 6V+5 radar/LiDAR、非 S5 work-zone/LEAD；静态分支只处理静止障碍（<0.5m/s）且 ±32m 内，动态穿行/转弯车/严重 LiDAR 退化仍失败；离线非反应式评测；需要 NAVSIM/nuPlan/PyTorch 栈与 RTX4090 级测试；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_cleardrive_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- snapshot 仅 4 元数据文件：`repos/ad_models/cleardrive/{ABSTRACT.md,FACTS.json,SOURCE.md,repo_audit.json}`；无 `code/`、无 `cpu_check_output.txt`、无 `commits.txt`；无权重/数据/PDF；无 `__pycache__`/`.pyc`。
- 断言覆盖 arXiv/许可/单作者/无机构/无 repo/GitHub 0 匹配/代码发布声明、Tables 1–8/11–24 关键数值、局限、NAVSIM 批量 scorer bug、S7/S5 路线不变。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.28093v1（2026-12-17，cs.CV，24 pages/6 figures/24 tables，HTML 24 表/6 图，paper arXiv nonexclusive-distrib 1.0，单作者 Mengxu Ma，未印机构）；无项目页/代码 URL；论文称 Code, weights, and 118-log benchmark will be released upon publication；GitHub 精确标题搜索 0；snapshot 4 元数据文件；未实测。
- 刹车灯诊断、ClearDrive 解耦架构/评分/训练、Tables 1–8/11–24 关键数值、NAVSIM 批量 scorer 耦合 bug、局限与 S7/S5 watchlist；未实测。

### 没证明

- 任何 ClearDrive/NAVSIM/nuPlan 训练/推理、官方或自修 `pdm_scorer` 运行、RTX 4090 时延/显存复测、Tables 1–24 或图 1–6 复现、118-log benchmark/权重获取、任何 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 集成或真实车/安全认证；**未实测**。
