# WSP-AD：LLM agent 无梯度权重空间编辑（UniAD nuScenes L2 −9% 但 HUGSIM 闭环 −2.3；闭环编辑 +1.5 且跨交通类型有限；Qwen-Drive 1:6 实车 replay 起步 16.6→92.0%）；paper-only、非 CARLA/S7 6V/S5，闭环评测与权重编辑 watchlist

更新：2026-12-15  
来源：arXiv **2612.19363v1**（2026-12-11，8 页；cs.RO；paper **CC BY 4.0**；无 venue/录用声明）、论文 PDF/abs 审计。**paper-only，无公开 repo/代码/权重/项目链接**（arXiv abs/PDF 未发现代码链接，仅参考文献 [1] WSP blog `https://rikiyat.github.io/blog/weight-space-programming/`；GitHub 标题检索 0 匹配，2026-12-15）；未下载权重/数据；无本地 GPU/HUGSIM/nuScenes/实车运行，结果均为论文报告（**未实测**）。  
结论先行：WSP-AD 将 **Weight-Space Programming（WSP）** 用到驾驶网络：LLM agent（**Claude Opus 5.5 in Claude Code 2.1.318**）在容器+单张 A40 GPU 中读取训练好的网络权重 θ、代码与 tuning set（记录驾驶或模拟场景），通过前向探针理解隐藏单元，直接修改极少数权重得到 θ'（规则：只改权重不改架构/代码；**不使用梯度下降/反向传播/优化器/大规模自动搜索**；允许前向、最小二乘拟合约等小闭式计算和少量候选实测）；按 1/2/4/8 小时 session 组成 24 小时 chain，每次 session 从上次文件/权重继续并获知验证表现；最大编辑约 **76,000 个值 = UniAD 权重 0.06%**；全部 UniAD 实验累计 **374 小时**编辑（每次一个 GPU）。结果（论文，未复现）：① **UniAD nuScenes 开环**：8h chain 将 L2 误差 **0.942→0.858 m（−9%）**，碰撞率 0.29%→0.22%，四条 chain 都降误差且更长 session 收益更大；但把四条 chain 最终网络放入 **HUGSIM 闭环 436 场景**，**全部比原始更差**（开环最低的 8h chain **−2.3 分**，其余 −1.0 至 −2.4 分）；原因是开环首帧仅 ~3% 帧却贡献 8h chain 79% 改进，而闭环一次驾驶只有一个首帧。② **HUGSIM 闭环直接编辑**（88 个 nuScenes 街道场景调参，348 个 KITTI-360/Waymo/PandaSet 场景测试；原 UniAD 30.0）：1h chain −1.2、2h −3.5、4h +1.3、**8h +1.5 分**；但未改原始两次评测在 348 场景上差 1.3 分，收益小且 16/20h 后才出现；两条成功 chain 独立发现 **anti-stall edit**：读计划速度 v̂，u=ReLU(1.2−v̂)，低速时把计划轨迹往前推（改写 1 个隐藏单元），使 436 drives 超时 4.6%（20/436）→0%、到终点 26.4%→31.0%，副作用是原本正确等待静态车让对向车通过处变差；其他编辑：oncoming-car（扩大占据预测中的对向车）、speed cap、swerve（在 planner 塞入车辆检测器；extreme +5.8 但 easy −16.6，42.0% drives 撞静态物）。③ **交通类型迁移**（16 chains，每类 4 条，只允许模拟自己交通类型；easy/medium/hard/extreme 场景数 80/157/96/103）：同类测试中位 +4.1（13/16 提升，medium 最大 +5.8）；相似组（easy/medium、hard/extreme）四格全正迁移；不相似组 8 格 6 负 1 零 1 正（+0.6），extreme→easy 四 chain 中位 −3.1、medium→extreme 四 chain 中位 −3.2；easy/medium/hard/extreme 调→测表为 easy (+0.2/+0.9/−1.1/0.0)、medium (+1.6/+5.8/+0.6/−3.2)、hard (−0.3/−0.2/+4.1/+3.2)、extreme (−3.1/−1.0/+0.7/+4.2)，原始两次评测列间波动 1.5/0.6/3.8/0.1 分。④ **Qwen-Drive 真实 1:6 模型车**（仅前视，模型城市；Qwen-Drive 先生成一句场景描述再由 planner 转成 5 秒路径）：三个编辑（强化 1 个 attention head 使静止车在句子说 go 时起步；强化 5 个 attention heads 读 stop 句使行驶车停车；3 个隐藏单元抵消运动输入加速度尖峰）；在 agent 未见过的 **1,402 held-out 帧** replay 上，清晰道路静止起步 **16.6%→92.0%**，红灯停在停止线后 **78.7%→81.3%**；实车闭环仅手评定性初检（非测量），编辑网络坏计划更少。**审计/边界**：**无代码/权重/编辑结果**；仅一个 LLM/一个模拟器；每条件一条 chain；每个编辑网络仅评测一次；未对比梯度微调/随机编辑；374h GPU 编辑时间不小；HUGSIM 评测原网络波动；实车闭环仅定性；**HUGSIM 是 3DGS 闭环模拟器，非 CARLA 0.9.x/Bench2Drive**；UniAD 是 nuScenes 六相机环视，**非 S7 fixed-rig 6V 1600×900+LiDAR/radar**；Qwen-Drive 仅单前视 1:6 模型车；无 CARLA 评测/radar/LiDAR/10Hz；无 S5 work-zone/教师；**闭环评测方法与权重编辑研究 watchlist**（对 S7/SafeDriveVLA 的闭环评测纪律、开环→闭环不一致、交通类型 OOD 有警示价值；不改变 S7 6V 顺序或 SafeDriveVLA fallback）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Weight-Space Programming for Autonomous Driving: From Benchmarks to a Real Car** |
| arXiv/状态 | **2612.19363v1**（2026-12-11；8 页；cs.RO）；paper **CC BY 4.0**；无 venue/录用声明 |
| 作者/单位 | Bhanuteja Vadlamudi（Coburg University, Germany）、Aron Distelzweig（Robert Bosch GmbH, Germany）、Faris Janjoš（Bosch）、Andreas Look（Coburg University, Germany） |
| 代码/权重 | **paper-only，无公开 repo/代码/权重/项目链接**（arXiv abs/PDF 未发现；仅 ref [1] WSP blog；GitHub 标题检索 0 匹配）；无 commit/tree/LICENSE/checkpoint；无本地运行/下载 |
| 许可 | 论文 **CC BY 4.0**；无代码/权重许可可审计；UniAD/Qwen-Drive-1.0/HUGSIM/nuScenes/Claude Opus 5.5/Claude Code 等上游条款独立 |

---

## 2. 方法/实验/结果

- **WSP 协议**：Claude Opus 5.5 in Claude Code 2.1.318，容器+1×A40 GPU；输入 θ、代码、tuning set（记录驾驶/模拟场景）与目标；前向探针理解权重/单元；只改权重不改架构/代码；禁止梯度（反向传播/优化器/大规模自动搜索），允许前向、小闭式计算（如 least-squares fit）、少量候选实测；1/2/4/8h sessions 组成 24h chains，session 间延续文件/权重并获知验证表现；最大编辑 76,000 值=0.06% UniAD 权重；UniAD 实验总 374h 编辑（每 GPU）。
- **评测**：nuScenes 验证集开环 L2（1/2/3s 平均；UniAD 6 相机→3 秒路径）；HUGSIM 闭环 436 场景/81 街道（nuScenes/KITTI-360/Waymo/PandaSet），4 交通类型 easy/medium/hard/extreme（80/157/96/103 场景；easy 无移动车、medium 慢车、hard 对向车、extreme 他车主动转向 ego），结束条件 goal/collision/偏离路线>10m/100s 超时，HD=RC×帧均分（NC/DAC/TTC/C），原 UniAD 30.0；88 个 nuScenes 街道场景调参，348 个其他来源场景测试；Qwen-Drive 1:6 模型车仅前视、模型城市、5 秒路径，1,402 held-out 帧 replay，实车闭环手评定性。
- **结果（论文，未复现）**：

| 设置 | 结果 | 备注 |
|---|---:|---|
| UniAD nuScenes 开环（8h chain） | L2 0.942→0.858 m（−9%）；碰撞 0.29%→0.22% | 四 chain 均降误差，更长 session 更大；首帧 ~3% 帧贡献 8h 改进 79% |
| HUGSIM 闭环（开环编辑后） | 四网络全更差；最佳（8h）**−2.3 分**；其余 −1.0 至 −2.4 | 开环改进未迁移闭环；首帧修正仅影响数百计划中的 1 个 |
| HUGSIM 闭环直接调参（88 nuScenes 街→348 held-out） | 1h −1.2、2h −3.5、4h +1.3、8h **+1.5 分** | 未改原网络两次评测差 1.3 分；16/20h 后才出现；anti-stall 使超时 4.6%（20/436）→0%、到终点 26.4%→31.0% |
| 交通类型迁移（16 chains） | 同类中位 **+4.1**（13/16 提升，medium +5.8 最大）；跨类 48 格中位 −0.1；相似组全正、不相似 6 负 1 零 1 正 | extreme→easy −3.1、medium→extreme −3.2；swerve edit extreme +5.8 但 easy −16.6，42.0% 撞静态物 |
| Qwen-Drive 1:6 实车 replay（1,402 held-out 帧） | 清晰道路静止起步 **16.6%→92.0%**；红灯停线后 **78.7%→81.3%** | 3 个编辑；实车闭环仅手评定性（非测量） |

- HUGSIM 436 drives 结局（%）：original 到终点 26.4/撞车 42.0/撞静态 23.9/偏离 3.2/超时 4.6；anti-stall 31.0/41.7/22.9/4.4/0.0；oncoming-car 29.4/38.5/22.9/5.0/4.1；speed cap 27.5/42.9/22.5/1.8/5.3；swerve 20.9/25.2/42.0/5.3/6.7。

---

## 3. 代码/许可/审计

1. **paper-only**：无代码/权重/编辑结果/项目链接；仅 ref [1] 博客；GitHub 标题检索 0 匹配；无 repo/commit/LICENSE/checkpoint；无数据集/GPU/模拟器运行。
2. **许可/依赖**：论文 CC BY 4.0；无 WSP 代码/编辑权重许可；UniAD、Qwen-Drive-1.0、HUGSIM、nuScenes、Claude Opus 5.5/Claude Code 条款独立；未下载。
3. **实验限制**：单 LLM、单模拟器、每条件单 chain、每网络单次评测；无梯度微调/随机编辑对比；374h GPU 编辑时间；HUGSIM 原网络评测波动可达 3.8 分；实车闭环手评定性；HUGSIM 非 CARLA 0.9.x/Bench2Drive；UniAD 六相机环视非 S7 fixed-rig 6V；Qwen-Drive 单前视；无 S5 work-zone/教师；未实测。

---

## 4. 对 S7/S5 的判断

**S7：闭环评测方法与权重编辑研究 watchlist，不是部署候选。**
- 可借鉴/警示：① **开环提升不保证闭环**（nuScenes L2 −9% → HUGSIM −2.3），对 S7 以闭环 CARLA/安全指标而非开环误差评估模型是直接警示；② 闭环内编辑仅在相似交通类型/同类型未见街道迁移（+1.5/8h chain），跨不相似类型出现负迁移；③ 小型 LLM-agent 权重编辑可改变 Qwen-Drive 在 1:6 实车的行为（起步 16.6→92.0%），但实车闭环仅定性；④ 编辑成本 374h GPU、单次评测、单模拟器，结果需谨慎。
- 不可直接用于 S7：无代码/权重；UniAD 环视六相机≠S7 fixed-rig 6V+radar/LiDAR；HUGSIM≠CARLA 0.9.x/Bench2Drive；Qwen-Drive 单前视；无 S7 10Hz/输出控制契约；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD 场景语义/教师证据。

---

## 5. CPU-only 校验

`experiments/ad_models/test_wsp_ad_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/HUGSIM/nuScenes/实车）：

```text
OK: WSP-AD paper/license/contract check (CPU only).
  arXiv 2612.19363v1 (2026-12-11, 8 pages, cs.RO; CC BY 4.0; no venue; Coburg Univ/Robert Bosch)
  paper-only: no public code/weights/project URL (only ref [1] WSP blog); GitHub title search 0 matches; Claude Opus 5.5/Claude Code + A40
  WSP: LLM agent probes units/forward passes, edits weights directly without gradients; 1/2/4/8h sessions, 24h chains; max edit 0.06% UniAD weights; 374h UniAD editing
  nuScenes UniAD open-loop L2 0.942->0.858m (-9%), collision 0.29%->0.22%; HUGSIM 436-scenario closed-loop all four edited nets worse (-2.3 best)
  HUGSIM closed-loop tune on 88 nuScenes streets -> 348 held-out: 4h +1.3, 8h +1.5 (original variation 1.3); anti-stall edit time-limit 4.6%->0%, goal 26.4%->31.0%
  traffic transfer same-type +4.1 median; similar pairs gains, dissimilar mostly losses (extreme->easy -3.1, medium->extreme -3.2); swerve easy -16.6
  Qwen-Drive real 1:6 car replay 1,402 frames: standstill start 16.6->92.0%, red-light stop line 78.7->81.3%; live check qualitative only
  HUGSIM != CARLA; UniAD surround 6-cam != S7 fixed-rig 6V+radar; Qwen-Drive single front; no S5; closed-loop/watchlist; 未实测
```

事实文件：`repos/ad_models/wsp_ad/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.19363v1、8 页、cs.RO、无 venue、4 作者/Coburg University+Robert Bosch、paper CC BY 4.0；
- paper-only 无代码/权重/项目链接（GitHub 标题检索 0 匹配；仅 ref [1] blog）；
- WSP 协议、Claude Opus 5.5/Claude Code + A40、session/chain 与 0.06%/374h 细节；UniAD 开环 −9% 与 HUGSIM 闭环 −2.3；HUGSIM 闭环编辑 +1.5/anti-stall；交通类型迁移表；Qwen-Drive 1:6 实车 replay 与定性闭环；
- 无 CARLA/S7 6V/S5、无代码权重/单模拟器/单 chain/单评测/374h 成本等边界。

### 没证明

- WSP 可复现性/许可/训练成本可控；多 LLM/多次重复/梯度微调对照；CARLA 0.9.x/Bench2Drive/S7 fixed-rig 6V+radar 或 S5 迁移；实车闭环定量效果；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.19363>
- <https://arxiv.org/pdf/2612.19363>
- `repos/ad_models/wsp_ad/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_wsp_ad_contract.py`
