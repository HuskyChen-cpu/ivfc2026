# PRE-ACT+：连续风险监督的事故预判（exp_above α5/H2s 连续目标；CAP/DADA/Nexar/DAD；公开 repo 无 LICENSE；序列指标 TOA/σpre/新 Separation Score 未在代码实现；安全监控 watchlist）

更新：2026-12-16  
来源：arXiv **2612.22654v1**（2026-12-14；21 页/6 图/14 表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）；作者 Samet Hicsonmez（Independent Researcher, Paris）、Eray Çakar（Department of Computer Engineering, KUIS AI, Koç University, Istanbul）、Nermin Samet（Valeo.ai, Paris）、Fatma Güney*（KUIS AI, Koç University；与 Nermin Samet 共同资深作者）；公开 repo **`giddyyupp/PRE-ACT-plus`** commit **`ebc225666b6790f3a6aac91f7be8f37c37b0d68a`**（2026-12-15T10:45:13-08:00 "Add Hugging Face Space badge to README"，45 files/3.6MB；**无 LICENSE 文件**，GitHub API license null）；snapshot 完整代码（31 Python AST 解析通过、5 个 annotation JSON 解析）+ **CPU-only 连续风险目标公式与 metrics 原语检查**；HF 权重 `samethi/PRE-ACT-plus`（CAP/DADA/Nexar/DAD VideoMAE-L model.pt）与 MM-AU/Nexar/DAD 视频未下载；本机无 torch/torchvision/transformers/GPU；结果均论文报告（**未实测**）。  
结论先行：PRE-ACT+ 是把事故预判从二分类改为**连续碰撞风险回归**的监控模型（非驾驶规划器/CARLA）：5 帧 0.5s clip（224×224）→视频基础模型（默认 VideoMAE-L，306M 总参数/54M 可训，只微调最后 4 blocks+两层 GELU MLP head）→平均池化→输出 [0,1] 风险分数，默认只用连续 progress 目标（无二分类/偏好排序辅助头；代码保留这些头作消融），smooth-L1 监督；目标 Eq.1：`H=2s`、`th=tacc-H`、`τ=(t-th)/H`，`t<th` 时为 0，`th≤t≤tacc` 时为 `(1-exp(-ατ))/(1-exp(-α))`，`α=5`。论文报告在 MM-AU CAP/DADA（TOP 协议 mAUC0.1 **0.501/0.485**、mTTA0.1 **1.164/1.125**，较 PRE-ACT +2.0/+4.5 点）、Nexar（mAP **0.918**、mAUC0.1 0.620、mTTA1.325，较 PRE-ACT +2.3 mAP/+11.0 mAUC0.1 点）、DAD（mAP **0.773**、mAUC0.819、mAUC0.1 0.481）改进；并提出序列级全局指标：**Separation Score `s=((1-spre)+spost)/2`**、pre-anomaly 分数波动 **σpre**、**Temporal Ordering Accuracy TOAδ**（δ=0.5s，onset→碰撞非降对比例），CAP/DADA 上 PRE-ACT+ 的 s=**0.734/0.747**、TOA=**0.907/0.875**（CAP 最高 TOA，DADA 上 PRE-ACT TOA0.888 更高；常量预测 TOA 平凡=1.0，须与 separation 联合解读）。**重要代码级审计发现**：(1) 公开 repo **没有 TOA/σpre/新 Separation Score 的实现**（全仓 Python 搜索无 `TOA`/`temporal_order`/`sigma_pre`/`spre`/`spost`）；`evaluation/metrics.py` 中的 `separation_score` 是旧式 `(1 - pre_anomaly_auc_mean) + post_anomaly_auc_mean`（未除2、基于区间 AUC 而非平均风险，可超过1，合成检查得1.5333），**不是 Table14 的 s**；README 却仍报告 CAP/DADA/Nexar 的 s 数字，Table14 新指标不能从当前公开 Python 代码直接复现。(2) repo **无 LICENSE**；(3) 训练细节不一致：论文说 10 epochs/batch128/4×A100，README 示例命令 `--epochs 30`/`--batch-size 32`/4 GPU；`train_autoencoder_anticipation_ddp.py` argparse 默认 `custom_risk_mode=mild`、`progress_alpha=1.0`、λbce1/λprog1/λpref0.2，而 README/论文用 exp_above/alpha5 且 λbce0/λprog10/λpref0。(4) `exp_above_linear` 目标公式与 Eq.1 一致（CPU 验证 α5: ttc20→0、ttc10→0.924142、ttc0→1）；partial AUC/mTTA 指标原语可运行。边界：真实行车记录仪视频事故预判，非 CARLA/fixed-rig 6V/规划器/控制；无 S5 work-zone/LEAD；数据集/权重外部条款独立且未下载；**S7/S5 安全监控/连续风险监督与风险曲线评估 watchlist**（不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **PRE-ACT+: Anticipating Accidents with Continuous Risk Supervision** |
| arXiv/状态 | **2612.22654v1**（2026-12-14；21 页/6 图/14 表；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明） |
| 作者/单位 | Samet Hicsonmez（Independent Researcher, Paris）、Eray Çakar（KUIS AI, Koç University, Istanbul）、Nermin Samet（Valeo.ai, Paris）、Fatma Güney*（KUIS AI, Koç University；共同资深作者） |
| 代码/权重 | **公开 repo** `giddyyupp/PRE-ACT-plus` commit `ebc225666b6790f3a6aac91f7be8f37c37b0d68a`（2026-12-15T10:45:13-08:00；45 files/3.6MB；**NO LICENSE**，GitHub API license null）；snapshot 全代码；HF checkpoints `samethi/PRE-ACT-plus`（CAP/DADA/Nexar/DAD VideoMAE-L model.pt）未下载；MM-AU（CAP/DADA）、Nexar、DAD 视频未下载；本机无 torch/torchvision/transformers/GPU |
| 依赖 | requirements: torch2.9.1、torchvision0.24.1、transformers4.56.1、pillow、numpy、opencv-python、requests、tqdm、pyyaml、matplotlib、scikit-learn、accelerate、pandas、loguru、einops；视频骨干 VideoMAE-L/B/S、X3D-M 等；上游条款独立 |

---

## 2. 方法/结果

- **模型/目标**：5 帧 0.5s clip（224×224）→视频骨干（默认 **VideoMAE-L**，306M 总/54M 可训；冻结大部分，只微调最后 4 blocks + 两层 GELU MLP progress head）→平均池化→连续风险分数 [0,1]；PRE-ACT+ 默认只用连续 progress 目标（无二分类/偏好排序辅助头；`losses/preact.py` 仍保留 BCE/progress smooth-L1/preference margin/logsigmoid 分支作消融）。目标 Eq.1：`H=2s`（10 FPS 下 20 帧）、`th=tacc-H`、`τ=(t-th)/H`；`t<th` 时 `r=0`；`th≤t≤tacc` 时 `r=(1-exp(-ατ))/(1-exp(-α))`，`α=5`；`engine/risk_targets.py::exp_above_linear(ttc_frames_10fps, alpha)` 与 Eq.1 一致（ttc=20→0、ttc=10→0.924142、ttc=0→1，单调递增）；另有 exp_under/linear/mild/milder/strong/exp 与 whole-video target 供消融。
- **训练/推理**：论文：306M 总/54M 可训，最后4 VideoMAE blocks+head，**10 epochs**，**batch128 on 4×A100**，lr2e-5 encoder/2e-4 head，5 帧 clip（VideoMAE 默认16帧→padding 适配）；README 示例：4 GPU torchrun，`--batch-size 32`/GPU、**`--epochs 30`**、`--backbone-type videomae --backbone-name MCG-NJU/videomae-large --freeze-backbone --unfreeze-last-n-blocks 4 --backbone-lr 2e-5 --head-lr 2e-4 --lambda-bce 0.0 --lambda-prog 10.0 --lambda-pref 0.0 --custom_risk_mode exp_above --progress-alpha 5.0 --anticipation-horizon-sec 2.0 --snippet-len 5 --train-stride 5 --image-size 224 --seed 42 --eval-mode sliding_window --eval-score-key risk_score`；推理用 `test_encoder_anticipation_ddp.py` 滑窗，需 checkpoint；`train_autoencoder_anticipation_ddp.py` argparse 默认是 `custom_risk_mode=mild`、`progress_alpha=1.0`、λbce=λprog=1.0/λpref=0.2（与论文/README 运行参数不同，必须显式传参）。
- **新序列级指标**：论文 Section4/Table14 定义 `spre`/`spost`（onset 前后平均风险）、**Separation Score s=((1-spre)+spost)/2**、**σpre**（onset 前风险标准差）、**TOAδ**（onset 到事故间间隔≥δ=0.5s 的样本对中预测非降的比例，另有并列对比例 qδ），按视频计算后对 eligible 视频取平均；positive 区间为事故前最后 2.0s，negative 为 anomaly onset 前 0.5s（或无事故视频最大值）；论文同时报告 TOP 与 RiskProp 评估协议。
- **数据集**：MM-AU CAP（8,959 train/800 test，变 FPS）、DADA（1,771/198，30 FPS）、Nexar（正片在事故前 0.5/1.0/1.5s 截断、无 onset 标签）、DAD（1,284/466，5s clip@20 FPS，非 ego 事故）。repo 仅含 5 个 annotation JSON（dad_anno 466、dad_anno_real 466、mm_au_cap_anno 9768、mm_au_dada_anno 1962、nexar_anno 1344 条），视频未下载。

| 结果（论文，未实测） | PRE-ACT+ | 对照/说明 |
|---|---|---|
| MM-AU CAP（Table3 TOP） | AUC0.1 **0.899/0.803/0.500/0.198**（0.0/0.5/1.0/1.5s）；**mAUC0.1 0.501**；**mTTA0.1 1.164** | PRE-ACT0.481/1.125、RiskProp0.483/1.207、TOP0.429/0.864、CAP0.036/0.637、GSC0.305/0.817、DSTA0.286/0.804；RiskProp 协议下 PRE-ACT+ 0.912/0.842/0.613/0.295、0.584/1.254；较 PRE-ACT +2.0 mAUC0.1 |
| MM-AU DADA（Table3 TOP） | AUC0.1 **0.902/0.786/0.444/0.224**；**mAUC0.1 0.485**；**mTTA0.1 1.125** | PRE-ACT0.440/1.069、TOP0.332/0.885、CAP0.056/0.496、GSC0.242/0.703、DSTA0.228/0.695、RiskProp†0.279/0.712；RiskProp 协议0.921/0.827/0.506/0.260、0.531/1.152；较 PRE-ACT +4.5 mAUC0.1、mTTA +56ms |
| Nexar（Table4） | **mAP 0.918、mAUC 0.908、mAUC0.1 0.620、mTTA 1.325**；README s0.656 | PRE-ACT0.895/0.895/0.510/1.285（README s0.665）、RiskProp0.870/0.869/0.472/0.958、CRASH0.846/0.832/0.393/0.857、CAP0.793/0.817/0.315/0.801；较 PRE-ACT +2.3 mAP/+11.0 mAUC0.1 |
| DAD（Table5） | **mAP 0.773、mTTA 4.10、mAUC 0.819、mAUC0.1 0.481**；README mTTA0.1 1.809 | PRE-ACT0.741/4.12/0.812/0.423、TAP0.727/3.98、MASTTA0.702/3.96、CCAF-Net0.718/4.15、AdaLEA0.532/3.43；最佳 mAP |
| 序列级（Table14） | CAP：spre0.285/σpre0.130/spost0.753/**s0.734**/**TOA0.907**；DADA：0.204/0.114/0.698/**s0.747**/**TOA0.875** | CAP：PRE-ACT0.313/0.131/0.775/0.731/0.898、BCE0.348/0.137/0.782/0.717/0.885、RiskProp0.493/0.128/0.792/0.649/0.816；DADA：PRE-ACT0.302/0.153/0.770/0.734/0.888、BCE0.212/0.102/0.635/0.711/0.880、RiskProp0.566/0.146/0.835/0.635/0.863；常量0/1 的 TOA=1.0/s=0.5 |
| 骨干/效率（Table13 CAP） | VideoMAE-L306M14.44FPS mAUC0.1 0.501/mTTA1.164；B90M47.5FPS0.462/1.153；S22M94.8FPS0.401/1.099；X3D-M6.1M108.8FPS0.311/0.903 | RiskProp32M0.483/1.207；匹配 RiskProp 协议下 VideoMAE-S 0.496 vs RiskProp0.483（22M vs32M，参数约少31%）；零样本 CAP→DADA mAUC0.1 0.500/mTTA1.140/s0.770；CAP→Nexar 0.453/1.156/0.647（域差下降） |

---

## 3. 代码级审计/CPU 检查/许可/边界

1. **Repo/snapshot**：clone `giddyyupp/PRE-ACT-plus` commit `ebc225666b6790f3a6aac91f7be8f37c37b0d68a`（2026-12-15T10:45:13-08:00 "Add Hugging Face Space badge to README"）；45 files/3.6MB；snapshot 全代码 `code/`（annotations 5 JSON、dataloaders、engine/risk_targets+collate+optim、evaluation、losses/preact、models、visualization、slurm_scripts、train/test DDP、prepare_data、README、requirements、docs/teaser.png）；31 Python 文件 AST 解析通过；5 annotation JSON 可解析；`repo_tree.txt` 45 行；无 weight/video 文件；**无 LICENSE 文件**（GitHub API license null；LICENSE* 404）。
2. **CPU 检查**：AST 提取 `engine/risk_targets.py::exp_above_linear`（纯数学函数，避免 import torch），验证 α5 下 ttc20→0、ttc10→**0.924142**、ttc0→1，与 Eq.1 数值一致且随 ttc 减小单调不降；`evaluation/metrics.py`（仅 numpy/sklearn，可在无 torch 下 import）运行 `auc_lambda`（完美=1.0、中间=0.5）、`compute_far_for_threshold`（0.0）、`compute_mtta_top_style`（mTTA@0.10=0.2）、`compute_interval_metrics`（旧 separation_score=1.5333）；输出见 `cpu_check_output.txt`；`test_preact_plus_contract.py` 重跑这些检查；无 torch/GPU/权重/数据。
3. **关键审计发现（指标实现缺口）**：公开 repo Python 文件中搜索无 `TOA`/`temporal_order`/`sigma_pre`/`spre`/`spost` 实现；README 虽有 `s` 数字（如 Nexar 0.656/0.665、CAP/DADA 预训练与连续目标表），但 `evaluation/metrics.py` 的 `separation_score` 是旧式 `(1.0 - np.mean(pre_vals)) + np.mean(post_vals)`（基于 pre/post **区间 AUC** 均值而非平均风险，未除以2，合成序列可得到 1.5333 >1，与 Table14 s∈[0,1] 的 `((1-spre)+spost)/2` 不是同一公式）。因此 Table14 的 TOA/σpre/新 s 不能从当前公开代码直接复现；只能复现目标公式、旧 AUC/mTTA/旧 separation 原语与模型代码。
4. **许可/训练差异/局限**：paper arXiv nonexclusive-distrib 1.0；**repo 无 LICENSE**（不可假定可复用/再分发）；HF checkpoints `samethi/PRE-ACT-plus` 与 MM-AU/Nexar/DAD 视频未下载、条款独立；本机无 torch/transformers/GPU，论文训练 4×A100/306M VideoMAE-L；README 示例 epochs30 vs 论文10，train 脚本 argparse 默认 mild/alpha1.0/λbce1/λprog1/λpref0.2 vs README/论文 exp_above/alpha5/λbce0/λprog10/λpref0；非 CARLA/fixed-rig6V/规划器/控制，无 S5 work-zone/LEAD，无闭环安全验证/认证；真实事故数据集有域差与 FPR 严格时性能下降。

---

## 4. 对 S7/S5 的判断

**S7/S5：安全监控/连续风险监督与风险曲线评估 watchlist，不是部署候选/教师。**
- 可借鉴：① 连续递增的碰撞接近风险目标（Eq.1，horizon 2s、α=5）替代二值异常标签，可用于 S7/S5 失败预判/风险监控器训练监督；② 序列级评价思想：pre-onset 风险均值/波动、onset→事故非降比例 TOA、separation score，可用于评估风险曲线是否提前误报或滞后；③ 消融显示连续监督优于 binary、VideoMAE-S/X3D-M 的精度-速度权衡、CAP 预训练跨数据集迁移；④ 代码 CPU 可验证的目标公式与旧 AUC/mTTA 原语。
- 不可直接用于 S7/S5：非驾驶规划器/动作/CARLA agent；无 S5 work-zone/LEAD；无 fixed-rig 6V/LiDAR/radar；repo 无 LICENSE；权重/数据集未下载；论文 Table14 新指标未在 repo 实现（存在复现缺口）；无闭环/实车安全验证；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_preact_plus_contract.py` 已运行通过（读 snapshot/论文/代码事实 + 31 Python AST + 5 annotation JSON + 目标公式/metrics 原语 CPU 检查，无 GPU/CARLA/torch/权重/数据）：

```text
OK: PRE-ACT+ paper/repo/risk-target/metrics contract check (CPU only).
  arXiv 2612.22654v1 (2026-12-14, 21 pages/6 figures/14 tables, cs.CV; arXiv nonexclusive-distrib 1.0; no venue; KUIS/Koç/Valeo.ai)
  repo giddyyupp/PRE-ACT-plus commit ebc2256 (2026-12-15, 45 files, NO LICENSE/GitHub API null); snapshot full code/31 Python AST-parsed, 5 annotation JSON parsed
  method 5-frame clip VideoMAE-L(306M/54M trainable) -> 2-layer MLP continuous risk; Eq1 exp_above α5 H2s target verified via AST extraction (ttc20->0,ttc10->0.924142,ttc0->1)
  results: CAP mAUC0.1 0.501/mTTA1.164; DADA0.485/1.125; Nexar mAP0.918/mAUC0.1 0.620; DAD mAP0.773; Table14 s0.734/0.747,TOA0.907/0.875
  caveat: repo has NO TOA/sigma_pre/new Separation Score implementation; existing separation_score is old (1-pre_auc)+post_auc formula; README epochs30 vs paper10; default mild/alpha1 vs exp_above/alpha5
  not CARLA/planner/fixed-rig6V/S5; checkpoints HF/datasets not downloaded; no torch/GPU run; safety-monitor/risk-curve watchlist; 未实测
```

事实/代码文件：`repos/ad_models/preact_plus/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,repo_tree.txt,cpu_check_output.txt,code/...}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.22654v1、21页/6图/14表、arXiv nonexclusive-distrib 1.0、作者/单位；repo commit ebc2256/45 files/无 LICENSE/31 Python AST/5 annotation JSON；
- 连续风险目标 Eq.1 与 released `exp_above_linear` 一致（CPU 验证）；旧 AUC/mTTA/separation_score 原语可运行；repo 缺少 Table14 新指标实现（TOA/σpre/新 s），旧 `separation_score` 公式不同；
- 论文/README 指标、训练配置差异、权重/数据未下载、无 CARLA/planner/S5 边界。

### 没证明

- HF 权重/视频数据可用性与复现；训练/推理（需 torch/GPU）；Table14 新序列指标复现（repo 无实现）；S7 fixed-rig 或 S5 work-zone 迁移；实车闭环安全认证；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.22654>
- <https://github.com/giddyyupp/PRE-ACT-plus>
- <https://huggingface.co/samethi/PRE-ACT-plus>（checkpoints 未下载）
- `repos/ad_models/preact_plus/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/...}`
- `experiments/ad_models/test_preact_plus_contract.py`
