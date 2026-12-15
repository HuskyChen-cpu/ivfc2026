# RL 统计评估 / rliable survey（2026-12-15 补充）

## 1. 为什么看这个

IVFC/rl_research 已累积大量对比实验：3–10 seeds、不同 eval episodes、不同预算（20k/50k/100k）、大量相对提升 1–2 分的比较；如果只报 `mean ± std`（甚至单 seed/best-of-k），容易把噪声/离群/灾难性 failure 当成结论，或在 100% 成功率附近只看 success 忽略 failure 分布。**Deep RL at the Statistical Precipice**（Agarwal et al., NeurIPS 2021 Outstanding Paper, arXiv:2108.13264）和 `rliable` 库给出一套稳健评估规范：IQM/median、stratified bootstrap 置信区间、probability of improvement、performance profiles、score distributions，并建议报告所有 runs/足够 seeds。

相关前作：Henderson et al. 2018 *Deep RL that Matters*（arXiv:1709.06560）指出 seed/超参/实现差异巨大；Colas et al. 2019 *How Many Random Seeds? Statistical Power Analysis in Deep RL*（arXiv:1806.08295? 注意核实；可只列标题/年份）讨论 seeds/统计功效；本 survey 聚焦 rliable。

## 2. 核心指标/方法

设每个算法在 `T` 个任务、`S` 个 seeds 上的分数矩阵 `X ∈ R^{T×S}`（跨任务需先做合理归一化/任务内比较；不要用不同预算/不同 eval episode 的旧数字直接混比）。

### 2.1 点估计

- **mean**：所有 run 平均；对离群/长尾敏感（少量 catastrophic failure 可把 mean 拉低，或高方差）。
- **median**：50 分位；对 outliers 稳健但丢弃信息/效率稍低。
- **IQM（Interquartile Mean）**：去掉最低 25% 和最高 25%，对中间 50% 求均值；比 median 更有效（用更多样本）、比 mean 更稳健；rliable 推荐主聚合指标之一。
- 注意：**IQM 会丢掉最低 25% 尾部**！对于安全/成功率（failure/off-road/collision），必须同时报告 **catastrophic rate / score distribution / performance profile**，否则会隐藏“高 IQM 但 15% 崩”的算法（本地 smoke 正是如此）。

### 2.2 不确定性：stratified bootstrap CI

- 在每个 task 内对 seeds **有放回重采样**（stratified bootstrap），保留 task 难度结构；重复 B 次（如 2000），计算统计量（mean/IQM）的 95% percentile CI。
- 不要跨 task 打乱重采样（会破坏难度分布）；如果任务数量少/seed 少，CI 会宽；`3 seeds` 的 CI 往往很宽，不足以下强结论。
- 配对比较时用相同 bootstrap indices（paired），减少方差；也可用 **probability of improvement**：bootstrap 中 `metric(A) > metric(B)` 的比例（或 rank/effect size）。
- 报告建议：均值/IQM + 95% CI + `P(A>B)`；不要用“p<0.05 的显著性”替代效应量。

### 2.3 Performance profiles / score distributions / sample efficiency

- **Performance profile**：`F(τ) = P(score ≥ τ)`；画不同阈值下的生存曲线，看高分段/尾部（如 IVFC 的 max decel 阈值、arrival/off-road、success）。
- **Score distribution**：按任务/算法画小提琴/箱线/散点，展示全部 runs；不要只报 best seed。
- **Sample efficiency curve**：横轴训练步数，纵轴聚合分数+CI；需要对齐预算/eval 协议。
- **Rliable 库**：https://github.com/google-research/rliable （Apache-2.0；官方 NeurIPS'21 Outstanding Paper 库，含 `aggregate_metrics`、`stratified_continuous_filter`、Colab 绘图；本线未安装，只用 numpy 复现核心指标）。

## 3. 关键坑 / 注意事项

1. **Mean 与 IQM 排序可以相反**：少量灾难性 failure 拉低 mean，但 median/IQM 可能更高；反过来 IQM 隐藏尾部失败。应同时看 mean、median/IQM、catastrophic rate、performance profile，而不是选一个有利指标。
2. **种子数不足**：3 seeds 的 CI 很宽；rliable 仍能在少量 seeds 下缓解但不创造信息。重要结论建议 5–10+ seeds（IVFC 已有 5–10 seeds 的配置应保留）。
3. **Best-of-k / checkpoint 选择**：如果每个 seed 取 best evaluation checkpoint，会 optimistic bias；需固定 checkpoint 规则（如最后/验证集选）或 report best-of 与 final 分开（IVFC 已有 best-of-5 与单次评测两套数字）。
4. **评估预算/eval episodes 不对齐**：20k/10episode vs 50k/20episode 的旧数字不能直接比较（IVFC 已有 77.3 vs 90.38 教训）；按协议分组报。
5. **任务归一化/权重**：D4RL 等归一化方式影响聚合；不同 task scale 不应直接平均；任务采样/权重需报告。
6. **相关 seeds/配对**：不同算法最好用相同 seeds/相同 case/eval episodes 做 paired comparison；bootstrap CI 不是因果/安全证明。
7. **统计显著 ≠ 实际重要**：1% reward 提升可能无安全/舒适意义；还需 Pareto/成本/尾部指标（见 `risk_sensitive_rl_survey.md`、`multi_objective_rl_survey.md`）。

## 4. 对 IVFC 的适用性

**已有实验中的问题/机会**

- Brake/comfort/PPO/SAC 结果大多是 3–10 seeds × 10–20 episodes；有些差异很小（如 max decel 4.68 vs 4.16、reward -16.4 vs -17.8、success 100% vs 99% 的 7/500），单看 mean±std 难判断；建议对这些结果补 **IQM/median + stratified bootstrap 95% CI + probability of improvement**，但不要改写历史数据；未来实验直接按此协议。
- 成功率达到 100% 时 mean/success 区分度饱和，应报告 **catastrophic/failure rate**（overshoot、off-road、timeout、stop-window 失败、shield intervention）、max decel/p95/jerk 分布和 Pareto 前沿；这与 CVaR/MORL survey 的建议一致。
- 旧 20k/10episode 与 50k/20episode 数字必须分组/标注预算，不能混比；best-of-5 与单次 50k 数字也要分开。
- 本地 smokes（随机 tensor/单 seed toy）只能说明链路，不应进入性能排名；评估器也应从这些 toys 学习：报告 CI 与失败分布，而非单 seed 最优。

**推荐协议（P2 方法学，不是算法）**

- 每个配置：≥5 seeds（重要配置 10）；固定 eval episodes（如 20）和脚本版本；所有 runs 保留。
- 主表：mean、median、IQM + stratified bootstrap 95% CI（B≥2000）、`P(A>B)`（关键对比）。
- 安全/舒适：catastrophic/failure rate、off-road/collision/overshoot、max decel/p95/jerk、Pareto/hypervolume（多目标）；同时报告 success/arrival/reward。
- 消融/多配置：明确多重比较/探索性结论，不把一次性小差异（<CI）当定论。
- 对 CARLA/真实：paired seeds/cases，报告 per-case 与 CI；不占 GPU；当前仍不接 CARLA。

## 5. 本地 CPU smoke

`experiments/rl_algorithms/rliable_eval_smoke/`：合成 3 methods × 20 tasks × 10 seeds × 3 worlds；`spiky_high` 85% N(.84,.06²)+15% 崩(.08,.04²)；`consistent` N(.78,.05²)；`low` N(.55,.08²)；numpy 实现 mean/median/IQM、stratified bootstrap 2000 次 95% CI、catastrophic(<.2) 比例、survive≥.8、paired bootstrap `P(IQM_A>IQM_B)`。**合成分数，不是官方 rliable 代码/IVFC。**

3 worlds mean：

| method | mean | median | IQM | catastrophic <.2 | survive ≥.8 |
|---|---:|---:|---:|---:|---:|
| spiky_high | 0.7262 | **0.8170** | **0.8174** | **0.142** | **0.598** |
| consistent | **0.7768** | 0.7745 | 0.7763 | 0.000 | 0.332 |
| low | 0.5483 | 0.5480 | 0.5482 | 0.000 | 0.002 |

- `P(IQM_spiky_high > IQM_consistent) = 1.000`（3 worlds 均 1.0）；world0 示例：spiky_high mean .7194 [.6826,.7535]、IQM .8145 [.8039,.8250]；consistent mean .7780 [.7716,.7847]、IQM .7780 [.7710,.7856]。
- 0.12 s CPU；全部 finite。mean 最高的是 consistent（.777），但 median/IQM 更高的是 spiky_high（.817）且其 14.2% catastrophic；说明 **metric 选择会改变结论，且 IQM 也会掩盖尾部灾难** → 必须同时报告 catastrophic/profile/mean/IQM/CI。
- 详见 `experiments/rl_algorithms/rliable_eval_smoke/README.md`。

## 6. 参考

- Agarwal, Schwarzer, Castro, Courville, Bellemare, *Deep Reinforcement Learning at the Statistical Precipice*, **NeurIPS 2021 Outstanding Paper**, arXiv:2108.13264；库 https://github.com/google-research/rliable （Apache-2.0）
- Henderson et al., *Deep Reinforcement Learning that Matters*, AAAI 2018, arXiv:1709.06560
- Colas, Sigaud, Oudeyer, *How Many Random Seeds? Statistical Power Analysis in Deep Reinforcement Learning Experiments*, 2018/2019（arXiv:1806.08295）
- 本线相关：`risk_sensitive_rl_survey.md`（CVaR/尾部）、`multi_objective_rl_survey.md`（Pareto/hypervolume）、`STATE.md` 历史 seeds/budget 协议
