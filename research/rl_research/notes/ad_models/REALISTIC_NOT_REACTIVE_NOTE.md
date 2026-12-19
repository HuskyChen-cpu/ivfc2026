# Realistic but Not Reactive? 解构学习世界模型如何预测自车动作对其他 actor 的影响（Gensyn John Donaghy；三共享噪声分支 factual/null/frozen，T=F−N 总效应、D=Z−N 直接效应、R=T−D 反应效应；Arena/限价订单簿 Market/三车道 Traffic 三域 7 族 1107 模型；复现性排名与反应 NMSE 仅弱/中度相关 τ .07/.42/.30；code MIT、结果/运行 JSON 未入快照；world-model evaluation/safety watchlist）

更新：2026-12-17  
来源：arXiv **2612.11367v1**（2026-12-07；cs.LG；无 comments/journal reference；HTML 全文 **7 编号表/6 图**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**；无 venue/journal ref）；作者 John Donaghy（Gensyn）；代码 GitHub **`gensyn-ai/realistic-not-reactive`** main 单 commit **`edfa27b66a21c98151a6111bb183285751719d5c`**（2026-12-07T15:54:15Z；**MIT License** Copyright (c) 2026 Gensyn；repo API size 6,376KB；tree **1,763 entries/1,750 blobs/21,657,218B raw**；snapshot 6 根文件 + `code/` **39 选中文件/344,774B**（33 Python/6,622 行；README/DESIGN/PREREG/LICENSE/pyproject/mactor/rfid/scripts/tests）；排除 `results/` **1,711 blobs（~21.3MB 运行 JSON/PNG/CSV/logs）**）；无权重/checkpoint/数据集下载；无本地 GPU/模型训练/CARLA 运行（**未实测**）。  
结论先行：论文研究**学习世界模型是否准确预测“自车动作对其他 actor 的影响”**，并提出三共享噪声分支的反事实分解：同一初始状态和噪声序列下，**factual F(a)** 自车执行计划 `a`、其他 actor 正常决策；**null N** 自车执行空动作并记录其他 actor 决策 `o^N_t`；**frozen Z(a)** 自车执行 `a` 但把其他 actor 决策固定为 `o^N_t`（机械作用仍生效）。定义 **总效应 T=F−N**、**直接（机械）效应 D=Z−N**、**反应效应 R=T−D**；世界模型预测效应 `e=xbar_M(a)−xbar_M(null)`。指标（others 特征组）：**reaction NMSE** `E_R=||e−T||²/||R||²`（预注册主指标）、total-effect NMSE、直接/反应捕获系数 `(α,β)=argmin||e−αD−βR||²`、realism `fact_nmse/ADE8/dist_w1`、regret/plan-ranking Spearman。三个域：**Arena**（包装 mactor Arena，16 actors，ego 径向脉冲推挤）、**Market**（向量化限价订单簿，每侧 10 档，market maker/noise/fundamental/momentum 交易者；价格冲击指数 0.93、收益峰度 2.7）、**Traffic**（3 车道环形路 24 车，IDM+MOBIL，异质期望速度/噪声/随机减速）。7 个模型族共享 entity-token transformer backbone：**Det、AR、Diffusion(DDPM)、RSSM、JEPA（stop-grad+SIGReg）、JEPA+IDM、EBM（denoising score matching+annealed Langevin）**；s/m/l 宽度 64/128/256、2/3/4 层、0.1M–7M 参数。共训练 **1107 个模型**（主网格 567：7 族×3 尺寸×3 reactivity 0.25/0.5/1×3 seeds×3 域，context C=4、delay k=2；mechanism/effect-size 网格见附录）；每模型 256 test states、8 候选计划 P=4、horizon H=16、随机族 16 采样；每域 512 worlds×200 steps，20k AdamW steps batch256 cosine；单 GPU 网格约 37 GPU 小时（+seeds3-5 22 小时）。结果（论文 HTML，未实测）：**Table 1 能量份额**：traffic react .25/.5/1 时 `||R||²/||T||²` **0.75/0.83/0.90**（直接 .42/.37/.33，cross −.17/−.21/−.23）、market R .73/.75/.76、arena R .30/.39/.61；反应部分抵消直接效应。**Table 2/4 复现性 vs 反应误差** Kendall τ：pooled 6 seeds (378/域) **arena 0.05 [0.01,0.10]、market 0.40 [0.37,0.46]、traffic 0.29 [0.27,0.32]**；主网格 seeds0–2 (189/域) **0.07 [−0.03,0.16]、0.42 [0.34,0.49]、0.30 [0.19,0.39]**；residual error τ arena **−0.17 [−0.26,−0.06]**、traffic **−0.49 [−0.55,−0.41]**（更真实模型在 arena/traffic 残差更大），market residual τ .30；direct capture τ .64/.04/.65、reaction capture .62/.28/.64、regret .47/.47/.61、Spearman .52/.47/.58。**Table 5 家族捕获**：Arena Det α/β .54/.36、AR .42/.27、Diffusion .47/.28、RSSM .00/.00、JEPA .41/.25、JEPA+IDM .43/.25、EBM .11/.06；Market Det .22/.12、Diffusion .21/.14、RSSM .14/.11；Traffic Det .57/.33、AR .20/.12；RSSM/EBM 在 arena/traffic 捕获极少（α,β≤.11）；Det 在所有域最真实。**Table 6 预注册检验**：α>β 模型数 **168/189 arena、185/189 market、128/189 traffic**；α−β 种子均值 .128 [.121,.134]/.076 [.066,.087]/.093 [.089,.098]；reaction-dominated steps 误差更高 157/189、189/189、104/189。叙事：arena 无家族在 16 步内击败 zero-effect baseline；traffic Det/Diffusion/AR total-effect NMSE .84–.88；计划内（h≤4）直接效应主导，计划结束后反应主导且误差增长（arena Det/Diffusion 计划内 .06–.25，h≈7 时误差>1；随机 Diffusion/AR 稳定在 ~1）。审计/边界/局限：代码 **MIT** 可用；通过 AST/静态/pytest 检查；`test_realistic_not_reactive_contract.py` 通过；工程级：33 Python/6,622 行 AST、pyproject 解析、纯分析 `tests/test_rfid_analyze.py` **8 passed**（PYTHONDONTWRITEBYTECODE/no cacheprovider）；其余 5 个测试需 torch（host torch 缺未跑）；`results/` 运行 JSON/CSV/PNG/logs 未复制进快照；paper CC BY 4.0；外部 torch/numpy/scipy/pandas/matplotlib 条款独立。局限：合成手写决策规则/仿真器，非真实驾驶/CARLA；随机 ego 动作只识别平均总效应，unit-level 分解需仿真器决策规则/中介/shared noise；每 test state 仅一条噪声序列，残差含随机未来噪声；仅 3 个固定仿真器/3 个 realism 指标；更大模型/数据可能改善捕获；无真实多车数据集、无 CARLA0.9.16/B2D0.0.4/fixed-rig6V+S5/LEAD；无代码训练/GPU 运行。**S7/S5：world-model evaluation/safety watchlist**（可借鉴直接/反应效应分解与 reaction NMSE 评估世界模型/仿真器反应性，补充 realism；不是 S7 6V 部署候选或 S5 教师；不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback 或 S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Realistic but Not Reactive? Decomposing How Learned World Models Predict the Effects of an Agent's Actions on Other Actors** |
| arXiv/状态 | **2612.11367v1**（2026-12-07；cs.LG；无 comments/journal ref；HTML 7 编号表/6 图；PDF 未下载；paper CC BY 4.0） |
| 作者/单位 | John Donaghy（Gensyn） |
| 代码/许可 | GitHub `gensyn-ai/realistic-not-reactive` main commit `edfa27b66a21c98151a6111bb183285751719d5c`（2026-12-07T15:54:15Z；MIT License Copyright 2026 Gensyn）；tree 1,763 entries/1,750 blobs/21,657,218B raw；snapshot code/ 39 文件/344,774B（33 Python/6,622 行）+6 根文件；排除 results/ 1,711 blobs ~21.3MB；无权重/数据下载 |
| 方法/评测 | 三共享噪声分支 F/N/Z；T=F−N、D=Z−N、R=T−D；E_R/total NMSE/α/β/realism/regret/Spearman；Arena/Market/Traffic；7 家族 1107 模型；主网格 567（189/域）；256 states×8 plans P=4 H=16×16 samples |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法**：见上（三共享噪声分支反事实分解、7 族 entity-token transformer、3 域向量化仿真器、预注册 H1–H5）。
- **关键结果**：

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 1 能量 | Traffic R share **.75/.83/.90**，D .42/.37/.33；Market R .73/.75/.76；Arena R .30/.39/.61 | 反应部分抵消直接效应；R 占 30%–90% |
| Table 2/4 τ | E_R vs realism main grid **.07 [−.03,.16] / .42 [.34,.49] / .30 [.19,.39]**；pooled 6 seeds .05/.40/.29 | residual τ arena −.17、traffic −.49 |
| Table 5/6 | Arena Det α/β .54/.36、RSSM .00/.00、EBM .11/.06；Traffic Det .57/.33、AR .20/.12；α>β 168/189、185/189、128/189 | 多数家族直接捕获优于反应；RSSM/EBM 在 arena/traffic 捕获少 |
| 代码/边界 | 33 Python/6,622 行 AST；pytest test_rfid_analyze 8 passed；5 torch tests 未跑；MIT；results 未入快照；合成仿真/无 CARLA/B2D/S7/S5/LEAD | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：GitHub `gensyn-ai/realistic-not-reactive` main commit `edfa27b66a21c98151a6111bb183285751719d5c`（2026-12-07T15:54:15Z；单 commit；**MIT License** Copyright (c) 2026 Gensyn；repo API size 6,376KB；tree 1,763 entries/1,750 blobs/21,657,218B raw）；snapshot `code/` 39 选中文件/344,774B（33 Python/6,622 行；README/DESIGN/PREREG/LICENSE/pyproject/mactor/rfid/scripts/tests）排除 `results/` 1,711 blobs（~21.3MB 运行 JSON/PNG/CSV/logs）；无权重/checkpoint/数据集下载；`test_realistic_not_reactive_contract.py` 通过；paper CC BY 4.0；外部 torch/numpy/scipy/pandas/matplotlib 条款独立；无本地 GPU/训练/CARLA。
2. **代码级检查**：33 Python/6,622 行 AST 通过；pyproject 解析（requires-python>=3.10；torch>=2.8/numpy/scipy/pandas/matplotlib；pytest optional）；纯分析 `tests/test_rfid_analyze.py` **8 passed in 8.48s**（`PYTHONDONTWRITEBYTECODE=1`、`-p no:cacheprovider`、禁用插件自动加载）；静态检查 `rfid/branches.py`（`T = traj_f - traj_n[:, None]`、make_branch_set/effect_shares）、`rfid/eval.py`（effect_metrics/fact_nmse/ade/dist_w1）、`rfid/analyze.py`（FAMILIES/DOMAINS/REALISM 常量）、7 个 model 文件、`mactor/env.py` Arena；其余 5 个测试文件 import torch（host torch 缺）未运行；无 GPU/模型训练/仿真运行。
3. **边界**：世界模型评估方法（Arena/Market/Traffic 合成多 actor 仿真；非 AD planner/CARLA0.9.16 环境）；训练 1107 模型需 GPU（~37 GPU h +22 h）；无真实驾驶数据、无 CARLA/B2D/fixed-rig6V/S5/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：world-model evaluation/safety watchlist，不是部署候选/教师。**
- 可借鉴：① 用三共享噪声分支把“自车动作对场景/其他 actor 的总效应”分解为直接机械效应 D 与反应效应 R，避免仅用 realism/one-step/ADE 评判世界模型；② reaction NMSE/capture α,β 可检验世界模型/仿真器是否真实预测其他车辆/行人反应，识别“真实但不反应”的模型；③ 预注册/多域（arena/market/traffic）/7 模型族 1107 模型和代码+结果复现链（MIT）可作为 S7/S5 world-model/场景仿真评测参考；④ 提示闭环仿真/评估中若其他 actor 不反应，可能高估 planner 的安全/交互能力。
- 不可直接用于 S7/S5：评估方法学而非 planner/模型；合成手写决策规则与三固定仿真器；无真实驾驶数据、无 CARLA/B2D0.0.4/fixed-rig6V+LiDAR/5radar/S5/LEAD；模型训练需 GPU 且 host torch 缺；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_realistic_not_reactive_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML/GitHub 代码元数据与静态检查，无 GPU/模型训练/CARLA）：

```text
OK: Realistic but Not Reactive? paper/HTML/GitHub code contract check (CPU only).
  arXiv 2612.11367v1 (2026-12-07, cs.LG, no comments/journal ref; HTML 7 numbered tables/6 figures; PDF not downloaded; paper CC BY 4.0; John Donaghy/Gensyn)
  repo gensyn-ai/realistic-not-reactive main commit edfa27b66a21c98151a6111bb183285751719d5c (2026-12-07T15:54:15Z; MIT License Copyright (c) 2026 Gensyn); tree 1763 entries/1750 blobs/21,657,218B raw; snapshot code/ 39 selected files/344,774B (33 Python/6,622 lines) + 6 root files; results/ 1,711 blobs excluded; no weights/data
  method: three shared-noise branches F(a)/N/Z(a); T=F-N total, D=Z-N direct, R=T-D reaction; domains Arena(16 actors)/Market(10-level book)/Traffic(24 vehicles 3 lanes IDM+MOBIL); 7 families Det/AR/Diffusion/RSSM/JEPA/JEPA+IDM/EBM on entity-token transformer; 1107 models total, main grid 567 (189/domain), 256 test states, 8 plans P=4 H=16 16 samples
  results (paper HTML, 未实测): reaction share 30%-90%; Kendall tau realism vs reaction NMSE arena 0.07 [-0.03,0.16] main/0.05 pooled, market 0.42 [0.34,0.49]/0.40, traffic 0.30 [0.19,0.39]/0.29; residual tau arena -0.17/traffic -0.49; alpha>beta 168/189 arena,185/189 market,128/189 traffic; mean alpha-beta .128/.076/.093; Table 5 Arena Det .54/.36, RSSM .00/.00, EBM .11/.06, Traffic Det .57/.33; no family beats zero baseline over 16 steps in arena
  CPU checks: 33 Python/6,622 lines AST-pass; pyproject parsed; pure tests/test_rfid_analyze.py 8 passed; 5 torch-dependent test files not run (torch missing); static branch/eval/analyze/model checks pass; no GPU/model training/CARLA/data
  caveats: synthetic hand-written rules/sims; average total-effect identification only; single noise draw/state; 3 fixed domains/realism metrics; no real-world driving/CARLA/B2D/S7/S5/LEAD; world-model evaluation/safety watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/realistic_not_reactive/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,cpu_check_output.txt}` + `code/`（39 文件/344,774B）。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.11367v1、cs.LG、2026-12-07、HTML 7 表/6 图、PDF 未下载、paper CC BY 4.0、John Donaghy/Gensyn；
- GitHub `gensyn-ai/realistic-not-reactive` commit `edfa27b...`、MIT、tree 1,763/1,750/21,657,218B、snapshot 39 文件/344,774B（33 Python/6,622 行）、results/ 排除；
- 方法/Table 1–7 关键结果；AST/静态/pytest 8 passed；未实测。

### 没证明

- GPU 1107 模型训练/主网格/机制/effect-size 结果与 Table 1–7 复现、5 个 torch 测试、真实驾驶数据/多车仿真、CARLA/B2D/S7/S5 迁移。**未实测**。
