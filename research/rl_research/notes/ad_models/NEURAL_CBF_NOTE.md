# Distributional Safety for Autonomous Driving via Neural Control Barrier Functions：分布化神经 CBF 安全过滤器（GM/Caltech；WOSAC + 合成环道；CC 非独家许可；paper-only；safety-filter watchlist）

更新：2026-12-16  
来源：arXiv **2612.23407v1**（2026-12-14；cs.RO 主类 + cs.LG；PDF **31 页/5 表/6 图**；paper **arXiv nonexclusive-distrib 1.0**（abs 链 `http://arxiv.org/licenses/nonexclusive-distrib/1.0/`；HTML 页脚 arXiv.org perpetual non-exclusive license）；无 venue/comments；ACM classes I.2.9/I.2.6/I.2.8）；作者 Gilbert Bahati（邮箱 gbahati@caltech.edu）、Paul Vernaza、John Lathrop、Eric M. Wolff（@gm.com；脚注：作者贡献在受雇于 GM 期间完成；General Motors）；**paper-only**：arXiv abs/HTML/PDF 无代码/数据/项目 URL；GitHub 标题检索 **0 匹配**（2026-12-16）；snapshot 仅 4 元数据文件；无 WOSAC/SMART/CAT-K/权重/数据/GPU/CARLA 本地运行（**未实测**）。  
结论先行：该文提出面向**随机动力学/不确定性下模仿学习（IL）驾驶策略的分布化神经控制障碍函数（Neural CBF）安全过滤器**（非 planner/CARLA 环境）：既有 Neural CBF（So et al.）假设确定性系统并用 L2 拟合未来最小安全裕度，但在随机系统中 L2 最优预测是条件均值，无法约束稀有碰撞尾部；作者改用**分布分位数回归（pinball loss）**拟合未来最小安全裕度 `B_hat` 的 **q 分位数**（q 越小越保守/干预越多）。他们还指出**bootstrap 偏差**：若直接用悲观 bootstrap `B_θ(x_T)` 做 pinball 目标，目标有偏且随 rollout 越变越保守；解决方案是让网络同时估计**整个分位数网格/类别式 barrier 分布**，再从未来最小裕度分布抽样公平 bootstrap 值。过滤 rollout 从基础策略采样满足 `B(F(x_t,u),q) ≥ ρ B(x_t,q)` 的动作；可行性检查用确定性运动学自行车模型近似 ego 动力学、其他车用恒速/MAP 预测，策略本身在随机动力学中 rollout。WOSAC barrier 细节：类别分布头输出 120 bins 覆盖 `[-5,10]m`（0m 处有 bin 边界），`q=0.01`，32 个 continuation 分位中点，`λ=0.1/s`（γ≈0.951），决策步 `Δ=0.5s`（2Hz）、8s rollout T=16 ticks；`h(x)` 为 ego 与 50m 内最近 16 辆车的**最小带符号多边形距离**（上限 10m）；重要限制：**h 只计车辆-车辆对，也只过滤车辆；行人/骑行者仍在观测中但跟随未过滤的基础策略采样**。实验：合成环道多智能体（self-play RL generalist 基础策略代理 IL；随机注入急刹司机，其未出现在基础策略训练但出现在 CBF 训练/评测；所有 actor 都过滤）与 **Waymo Open Sim Agents Challenge (WOSAC) validation**（~487k 训练/44k val/test，仅报告 val；冻结 SMART 基础策略，CBF 仅训练 barrier；对比未过滤 SMART、L2、SPACeR、Spiced Self-play，并将 SMART 训练 CBF **零样本迁移到 CAT-K**；另做 alpha sweep、策略迁移与 R1–R4 消融）。结果（论文，未实测）：**Table1 合成环道**（collisions/off-road/hard-brakes/interventions per km-event、总里程 1000km、延迟）：未过滤 **56.8/132.2/7.654/–/157.6/–**；**Ours q=0.001 1372.7/35.1/3.413/0.73/155.7/565ms**（碰撞间隔约 24× 提升）；q=0.01 1147.1/29.0/3.632/0.99；q=0.1 817.2/24.9/3.677/1.14；q=0.5 644.3/23.6/3.651/1.18；L2 667.6/24.4/3.747/1.09；MAP+L2 721.5/25.4/3.760/1.02；Naive q=0.01 0.4/0.2/0.017/0.00/1.2（持续干预且不防碰撞）；MC nominal 454.2/18.6/4.926/0.39/2732ms，MC pessimistic 1793.4/27.0/4.778/0.41/3533ms。**Table2 WOSAC val**：未过滤 SMART 全碰撞 **4.56%**/car-car 3.15%/car 3.60%/ped 19.86%/bike 11.18%，realism .768、minADE 1.307；**Ours SMART 全 1.67%（−63.3%）/car-car 0.047%（−98.5%）/car 0.524%（−85.4%）/ped 19.78%/−0.41%/bike 11.11%/−0.70%，realism .771（+0.41）、minADE 1.328（+1.61）、干预 0.78%**；L2 SMART 全1.76%/car-car0.103%/干预0.67%。零样本 SMART CBF→CAT-K：未过滤 CAT-K 全3.17%/car-car1.50%/car2.03%/ped21.20%/bike12.38% → Ours 全1.90%/car-car0.114%/car0.661%/ped21.29%/bike12.55%，干预0.77%；L2 全1.93%/0.137%。**Table3 alpha sweep** L2 α0.05 459.2 vs Ours q=0.001 α0.05 1426.6 km/collision；α0.01 3133.2；α0.2 232.1。**Table4 策略迁移** generalist 未过滤 56.7→L2 668/q=0.001 1530；fine-tune control 428→L2 1425/q=0.001 3213；no-comfort-cost 412→1222/2235；aggressive 450→1259/3883。**Table5 消融**：未过滤 SMART all4.57%/car-car3.11%；R1 L2 1.79/0.088；R2 quantile grid 1.77/0.081；R3 categorical 1.71/0.046；R4 R3+map (Ours) 1.72/0.052，干预0.77%。局限：策略迁移只对同一基础策略的相关微调变体，不证明任意控制器/交通分布；避碰与越野/急刹/舒适性有权衡（合成中相对部分基线增加 off-road/hard braking）；WOSAC 总体 realism 变化小但分项/minADE 回退；需要联合处理碰撞/道路边界/舒适性；self-play 过滤所有受控 actor 与真实“仅 ego 过滤、周围未过滤”部署有差距；**WOSAC barrier 只计/只过滤车-车碰撞，行人与骑行者未过滤（碰撞率 ~19.8%/11.1% 几乎不变）**，因此**不是 VRU/施工区安全过滤器**；仅 WOSAC validation；无公开代码/权重/数据；非 CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone/LEAD。**S7/S5 safety-filter / safe-control watchlist**（分位数回归分布化神经 CBF 可调风险-干预权衡；合成碰撞降 24×；WOSAC car-car 3.15→0.047% 且 realism 近似不变；零样本策略迁移；可借鉴 S7 运行时安全过滤/风险评估；但非 S7 fixed-rig 可部署/S5 教师，且车辆专用 barrier 不覆盖 VRU；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Distributional Safety for Autonomous Driving via Neural Control Barrier Functions** |
| arXiv/状态 | **2612.23407v1**（2026-12-14；cs.RO/cs.LG；PDF 31 页/5 表/6 图；**arXiv nonexclusive-distrib 1.0**；无 venue/comments；ACM I.2.9/I.2.6/I.2.8） |
| 作者/单位 | Gilbert Bahati（gbahati@caltech.edu）、Paul Vernaza、John Lathrop、Eric M. Wolff（@gm.com）；脚注贡献在受雇 GM 期间完成；General Motors |
| 代码/数据 | **paper-only**：abs/HTML/PDF 无代码/数据/项目 URL；GitHub 标题检索 0（2026-12-16）；snapshot 4 元数据文件；外部 WOSAC/SMART/CAT-K/SPACeR/Spiced Self-play/Waymo 条款独立；无 WOSAC/权重/数据 |
| 运行/数据 | WOSAC validation（~487k train/44k val/test）；SMART/CAT-K；合成环道 self-play + erratic drivers；无本地运行 |

---

## 2. 方法/结果（论文，未实测）

- **方法/协议**：见上（pinball loss 分位数 Neural CBF；全分位数/类别 barrier 解决 bootstrap 偏差；过滤 rollout；WOSAC 车-车 barrier 120 bins/q0.01/0.5s T16；alpha sweep/策略迁移/消融）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table1 合成环道 | 未过滤 56.8/132.2/7.654/–/157.6/–；**Ours q=0.001 1372.7/35.1/3.413/0.73/155.7/565ms**；q=0.5 644.3；q=0.01 1147.1；L2 667.6；MAP+L2 721.5；Naive q=0.01 0.4/0.00/1.2；MC nominal 454.2/2732ms/pessimistic 1793.4/3533ms | collisions/off-road/hard-brakes/interventions per km-event、里程 1000km、延迟；q=0.001 比未过滤碰撞事件间隔约 24× |
| Table2 WOSAC | 未过滤 SMART 全4.56%/car-car3.15%/car3.60%/ped19.86%/bike11.18%，realism.768/minADE1.307 → **Ours 全1.67%（−63.3%）/car-car0.047%（−98.5%）/car0.524%（−85.4%）/ped19.78%/bike11.11%，realism.771/minADE1.328/干预0.78%**；L2 全1.76%/0.103%；CAT-K 零样本 全3.17→1.90/car-car1.50→0.114 | 车-车碰撞大幅下降；行人/骑行者未过滤几乎不变；总体 realism 近持平但分项/minADE 小回退 |
| Table3/4/5 | alpha sweep L2 α0.05 459.2 vs Ours q=.001 1426.6 km/collision；迁移 generalist 56.7→L2 668/q=.001 1530，fine-tune control428→3213，no-comfort412→2235；消融 R4 1.72/car-car.052/干预.77% | 相关微调策略变体可迁移；非任意控制器/交通分布 |
| 局限/边界 | 仅车-车 barrier/行人骑行者未过滤（ped~19.8%/bike~11.1% 不变）；权衡 off-road/hard-brake/舒适性；部署仅 ego 过滤 vs self-play 所有 actor 差距；仅 WOSAC validation；无代码/权重/数据；非 planner/CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：arXiv abs/HTML/PDF 无代码/数据/项目 URL；GitHub 标题检索 **0 匹配**（2026-12-16）；snapshot 仅 4 元数据文件；`test_neural_cbf_contract.py` 通过；paper **arXiv nonexclusive-distrib 1.0**（HTML 页脚 arXiv.org perpetual non-exclusive license）；外部 WOSAC/SMART/CAT-K/SPACeR/Spiced Self-play/Waymo 条款独立；无权重/数据/本地运行。
2. **代码级边界**：无代码可 AST/执行/复现；Table1–5/合成/WOSAC/迁移/消融仅论文报告；无公开 CBF/policy checkpoints；无法接入 S7/S5 安全过滤器。
3. **边界**：WOSAC + 合成环道上的 safety-filter 方法，非 planner/控制/6×2/CARLA0.9.16 闭环/B2D/fixed-rig6V/S5 work-zone；WOSAC barrier 只处理车-车碰撞，行人与骑行者未过滤（不适用于 S5 VRU/施工区）；策略迁移仅相关微调变体。

---

## 4. 对 S7/S5 的判断

**S7/S5：safety-filter / safe-control watchlist，不是部署候选/教师。**
- 可借鉴：① 用分位数回归（pinball loss）学习未来最小安全裕度的 q 分位数，显式调节“稀有碰撞 vs 干预率”；② bootstrap 偏差分析与全分位数网格/类别分布公平 bootstrap；③ 冻结基础策略只训练/部署轻量 barrier（策略迁移实验显示对相关微调策略变体仍有效）；④ 用 WOSAC realism/minADE/collision/intervention 多指标联合报告，暴露碰撞下降与舒适性/越野权衡；⑤ 重大 caveat：只计/只过滤车辆-车辆碰撞，行人与骑行者碰撞率未变，不能当 VRU/施工区安全层。
- 不可直接用于 S7/S5：无代码/权重/数据；WOSAC-only 车辆 barrier；非 CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone；非 S7 planner/S5 教师；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_neural_cbf_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/PDF/元数据，无代码/WOSAC/SMART/CAT-K/GPU/CARLA/数据）：

```text
OK: Distributional Neural CBF paper-only metadata/license contract check (CPU only).
  arXiv 2612.23407v1 (2026-12-14, cs.RO/cs.LG; PDF 31 pages/5 tables/6 figures; arXiv nonexclusive-distrib 1.0; General Motors/Caltech; no venue/comments)
  paper-only: no code/data/project URL; GitHub search 0 on 2026-12-16; snapshot 4 metadata files; no weights/data; no WOSAC/SMART/CAT-K/GPU/CARLA
  method: distributional neural CBF safety filter for stochastic IL driving policies via quantile regression (pinball loss) on q-quantile of future min safety margin; full quantile grid/categorical barrier + fair bootstrap; filtered rollout actions satisfying B(F(x,u),q)>=rho B(x,q); synthetic circular tracks + WOSAC validation (SMART/CAT-K); WOSAC barrier q=0.01 120 bins [-5,10]m, 0.5s/2Hz T=16, h min signed polygon distance to 16 nearest vehicles within 50m cap 10m, vehicle-vehicle pairs only/peds-cyclists unfiltered
  results (paper): Table1 synthetic unfiltered collisions56.8 km/event -> Ours q=0.001 1372.7 (24x), L2 667.6, MAP+L2 721.5, naive q=0.01 0.4 constant intervention, MC nominal454.2/2732ms/pessimistic1793.4/3533ms; Table2 WOSAC SMART all collisions4.56%->1.67% (-63.3%), car-car3.15%->0.047% (-98.5%), ped19.86->19.78%, bike11.18->11.11%, realism.768->.771, minADE1.307->1.328, interventions0.78%; zero-shot CAT-K all3.17->1.90/car-car1.50->0.114; Table4 transfer q0.001 1530 vs L2 668/fine-tune control428->3213; Table5 R4 Ours all1.72/car-car0.052/interventions0.77%
  caveats only related fine-tuned policy transfer; off-road/hard-brake tradeoffs; WOSAC component/minADE regressions; self-play all actors vs ego-only deployment gap; vehicle-only barrier (ped/bike unfiltered ~19.8%/11.1%), WOSAC validation only; paper-only no code/weights/data; not planner/CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD; safety-filter/safe-control watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/neural_cbf/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.23407v1、cs.RO/cs.LG、PDF 31 页/5 表/6 图、arXiv nonexclusive-distrib 1.0、GM/Caltech、无 venue/comments；
- 无代码/数据/项目 URL，GitHub 检索 0，snapshot 4 元数据文件，无权重/数据；
- 方法/结果/消融/迁移/车辆专用 barrier/无 CARLA0.9.16/B2D/fixed-rig6V/S5 边界。

### 没证明

- 代码/权重/CBF 过滤器实现、WOSAC/SMART/CAT-K/合成环境复现、Table1–5/策略迁移复现、VRU/施工区安全、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.23407>
- `repos/ad_models/neural_cbf/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_neural_cbf_contract.py`
