# CARLA/SUMO 合成惯性驾驶数据质量评估（LGPL-3.0 代码 + 261 files/381.7MB；TRTS F1 最高 0.54、DS 1.00、PS 真数据 0.79 vs 增强 0.34–0.74；CARLA 0.9.15/SUMO Town01 IMU/GNSS；代码 window=10行/step=5 与论文 10s/5s 不一致；inertial realism watchlist）

更新：2026-12-16  
来源：arXiv **2612.19481v1**（2026-12-11，13 页/3 图/6 表；cs.RO 主类，交叉 eess.SP；paper **CC BY 4.0**；无 venue/录用声明）、论文 PDF/abs、GitHub **`H-IAAC/simulated_driving_behavior`**（**LGPL-3.0**，commit `6a176c8e3f7428388d84f2948eee1526895a8b5f`，2025-09-17T19:04:33Z "Update README.md"，261 files/381,712,888 bytes）静态/代码级审计 + snapshot 内 **CPU-only metrics CSV 表格复现**。未下载 381.7MB 合成数据/UAH-DriveSet/权重，未跑 CARLA/SUMO/模型训练；除 CSV 四舍五入表格复现外结果均为论文报告（**未实测**）。  
结论先行：论文针对“合成惯性驾驶数据质量缺少系统验证”提出可复现 pipeline，并用 **CARLA 0.9.15** 与 **SUMO**（Town01 及其官方 2D 对应地图，10 条路线，normal/aggressive 两类行为，固定参数 vs Groq **Gemma 2 9B IT** 逐路线生成参数两种设置；约 10 辆背景车；CARLA 同步模式、交通灯冻结为绿灯；CARLA Traffic Manager 7 参数；SUMO EIDM+SL2015 29 参数；传感器 10Hz）生成数据，与自然驾驶 **UAH-DriveSet**（6 司机/6 车 >500min，normal/aggressive/drowsy；仅用 normal+aggressive，drowsy 排除；5 司机合并约 250min 训练/60min 验证；acc/gyro 10Hz 三轴、GPS 1Hz 位置/速度/角度最近邻上采样）比较；CARLA 产出 194min（fixed）/201min（LLM），SUMO 216min（fixed）/293min（LLM）；只用两 simulator 与 UAH 共有传感器特征（SUMO 加速度幅值/速度/角度；CARLA 三轴 acc/gyro+加速度幅值+角度；丢弃绝对位置）；RF/SVC/XGBoost 超参搜索（8 次运行方差为 0 略去）；指标 TRTS（real→synthetic）、DS（real vs synthetic 分类）、PS（real+20/60/100% synthetic 训练、real 验证）、t-SNE、频域分析。结果（论文，未复现）：**TRTS F1**：sumo_llm **0.54** > sumo_fixed 0.50 = carla_llm 0.50 > carla_fixed 0.43（真实数据训练的模型迁移到合成数据都很差，XGB 最优）；**DS F1**：四个合成集均 **1.00**（RF 完美区分 real/synthetic，说明极不真实）；**PS F1**：仅真数据 UAH SVC **0.79** 最好，所有合成增强都降低性能——sumo+UAH 最好 0.74（fixed20），其余 sumo+UAH 0.73；carla+UAH 最好 0.66（fixed20/llm20），其后 llm60 0.65、fixed100 0.64、llm100 0.63、fixed60 0.61；纯合成 carla_llm 0.44、sumo_llm 0.42、carla_fixed 0.38、sumo_fixed 0.34；SUMO 退化小于 CARLA；t-SNE 时间/频域 real vs synthetic 明显分离，SUMO 几乎无路口、CARLA 无路口，LLM 参数未显著改善多样性/结果。结论：两 simulator 的惯性信号都不够真实/不足以提升真实司机行为分类；CARLA 控制导致大量高加速/减速尖峰、与真实跟车差异大；SUMO 控制模型更合理但只有 2D；UAH 仅 6 司机模拟激进行为、路线不一致、合成传感器无噪声/振动/手机定位、LLM 参数未用真实数据校准、仅 Town01、无天气/夜间/高速/环岛多样性。**代码级审计**：repo root **LGPL-3.0**，261 files/381.7MB（绝大部分为 `data/` 下合成 CSV，未下载），snapshot 存 39 个代码/配置/notebook/指标文件 + tree/commits；`.envs` pin **carla==0.9.15**、**sumo==2.3.10/traci==1.23.1/sumolib==1.21.0**、scikit-learn 1.3.2/1.6.1、xgboost 2.1.3/3.0.0、tensorflow 2.13.1/2.19.0、mlflow 3.1.1、groq 0.22.0/0.15.0；`carla_utils.py`（IMU/GNSS 回调、sync mode、set_freeze_traffic_lights 置绿、TM spawn、可选 sensor_tick/noise 默认 0）、`sumo_simulation.py`（traci、角度差分推导 gyro_z）、`llm_api.py`（Groq gemma2-9b-it 路线/参数）、`src/data/{loader,preprocessor}.py`（UAH 加载、merge_asof、滑窗、增强）；**代码/论文不一致**：训练 notebook 用 `sliding_windows(window_size=10, step_size=5)` 在 10Hz 数据上等价 **1 秒窗口/0.5 秒重叠**，而论文 §3.4 写的是 “10-second windows with 5-second overlap”；metrics CSV 对应代码设置；`preprocessor.sliding_windows` 取窗口首行 label、padding 分支实际不可达；`carla_llm.json` 含负百分比（如 ignore_signs_percentage -0.39）而 `verify_parameters` 仅 clamp 部分 factor/startupDelay；UAH-DriveSet 未随 repo 分发（需外部下载放 `data/base/UAH-DRIVESET-v1`）；CPU-only 读 `results/metrics/{TRTS,DS,PS}_results.csv` 四舍五入 2 位后 **25/25 行匹配论文 Table 4/5/6**。**边界/风险**：非 AD planner/controller；CARLA 0.9.15 Town01 10 路线小范围，非 S7 fixed-rig 6V 1600×900+LiDAR/radar、非 S7 6V 评估、非 S5 work-zone；LGPL-3.0 与外部 UAH 条款；381.7MB 数据未下载；无 CARLA/SUMO/训练运行；未实测；**S7/S5 合成惯性数据真实性验证 watchlist**（若用 IMU/GNSS 做 comfort/state estimation/数据增强，需 sim-to-real 验证和噪声/振动后处理；不改 S7 6V 顺序/SafeDriveVLA fallback）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Evaluating the Realism, Utility, Diversity and Coherence of Synthetic Inertial Driving Data from CARLA and SUMO** |
| arXiv/状态 | **2612.19481v1**（2026-12-11；13 页/3 图/6 表；cs.RO 主类，交叉 eess.SP）；paper **CC BY 4.0**；无 venue/录用声明 |
| 作者/单位 | Renan Florencio（FEEC, University of Campinas/UNICAMP, Brazil）、Silvio Fernandes（Computer Science Department, UFERSA, Brazil）、Paula D. Paro Costa（FEEC, UNICAMP, Brazil） |
| 代码/数据 | **LGPL-3.0**：GitHub **`H-IAAC/simulated_driving_behavior`** commit `6a176c8e3f7428388d84f2948eee1526895a8b5f`（2025-09-17，261 files/381,712,888 bytes，default branch master）；snapshot 39 文件 + repo_tree/commits/cpu_metrics_check；`data/` 381.7MB 合成 CSV 未下载；UAH-DriveSet 外部未分发 |
| 权重 | 无预训练权重；RF/SVC/XGBoost 从数据训练；未下载/未训练 |

---

## 2. 方法/结果

- **生成**：CARLA 0.9.15 Town01 + SUMO Town01（官方 2D 对应），10 routes，normal/aggressive 各两种参数（手动固定 / LLM per-route Gemma 2 9B IT via Groq，20 组参数）；~10 背景车；CARLA 同步模式、灯冻结绿灯；CARLA TM 7 参数、SUMO EIDM+SL2015 29 参数；10Hz 传感器；CARLA fixed 194min/LLM 201min，SUMO fixed 216min/LLM 293min。
- **UAH-DriveSet**：6 drivers/6 vehicles >500min，normal/aggressive/drowsy；仅 normal+aggressive，5 drivers → ~250min train/~60min validation；acc/gyro 10Hz 三轴、GPS 1Hz（位置/速度/角度）最近邻上采样/merge_asof。
- **分类/指标**：RF/SVC/XGBoost 超参搜索（8 runs，方差略去）；TRTS、DS、PS（20/60/100% synthetic）、t-SNE、频率分析；训练 notebook 用 10-row window/5-row step（10Hz → 1s/0.5s）而论文文字称 10s/5s。
- **结果（论文，未复现）**：

| 指标 | 结果 | 备注 |
|---|---|---|
| TRTS F1（Table4） | sumo_llm **0.54**、sumo_fixed 0.50、carla_llm 0.50、carla_fixed 0.43 | XGB 最优；real→synthetic 迁移差 |
| DS F1（Table5） | 四集合均 **1.00** | RF 完美区分 real/synthetic |
| PS F1（Table6） | 真-only UAH **0.79**；sumo+UAH 最好 0.74，其余 0.73；carla+UAH 最好 0.66，其余 0.61–0.65；纯合成 carla_llm 0.44/sumo_llm 0.42/carla_fixed 0.38/sumo_fixed 0.34 | 合成增强全部降低 F1；SUMO 退化小于 CARLA；纯合成最差 |
| t-SNE/频域 | real/synthetic 明显分离；SUMO 几乎无路口、CARLA 无路口；LLM 参数未改善 | 多样性/真实性不足 |

---

## 3. 代码级审计/许可/局限

1. **repo**：LGPL-3.0；261 files/381.7MB（39-file snapshot，未下载数据）；`.envs` pin carla==0.9.15、sumo==2.3.10/traci==1.23.1/sumolib==1.21.0、sklearn/xgboost/tensorflow/mlflow/groq；`carla_utils.py`/`sumo_simulation.py`/`llm_api.py`/`loader.py`/`preprocessor.py` 已审阅；CARLA IMU/GNSS 默认噪声 0、灯置绿、TM spawn；UAH 外部需自行下载。
2. **代码/论文差异**：训练 notebook `window_size=10, step_size=5`（10Hz 数据 = 1s 窗口/0.5s 重叠）vs 论文 §3.4 “10-second windows with 5-second overlap”；`carla_llm.json` 含负百分比未全部 clamp；`sliding_windows` label 取首行/padding 分支不可达；metrics CSV 四舍五入后与论文 Table4/5/6 25/25 行一致（CPU 复现）。
3. **局限**：UAH 仅 6 司机/模拟行为；路线不同；传感器无噪声/振动/手机定位；LLM 参数未校准；仅 Town01；无天气/夜间/高速/环岛；CARLA 控制尖峰大；SUMO 2D；无 S7 fixed-rig 6V/radar/LiDAR、无 planner/controller、无 S5 work-zone；未实测。

---

## 4. 对 S7/S5 的判断

**S7/S5：合成惯性数据真实性验证 watchlist，不是部署候选。**
- 可借鉴：① 可复现的 synthetic-vs-real 质量评估 pipeline（TRTS/DS/PS/t-SNE/频域）；② 直接警示 CARLA 0.9.15/SUMO 的 IMU/GNSS 惯性数据与真实 UAH-DriveSet 明显可分（DS 1.00）、不能提升真实司机行为分类（PS 0.79→0.34–0.74）；对 S7/S5 若使用 IMU/GNSS/comfort/state estimation 或合成数据增强，需 sim-to-real 验证、加入噪声/振动/手机定位效应与参数校准；③ LGPL-3.0 代码可复用作传感器 post-processing 验证基线（遵守 LGPL）。
- 不可直接用于 S7：CARLA 0.9.15 Town01 小范围惯性数据，无 S7 6V 相机/LiDAR/radar、无 planner/control、无 S7 fixed-rig/10Hz 接口、无 S5 work-zone；数据 381MB 未下载、UAH 外部许可；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序/SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD 场景语义/教师证据。

---

## 5. CPU-only 校验

`experiments/ad_models/test_carlasumo_inertial_contract.py` 已运行通过（读 snapshot/论文/代码/CSV 事实，CPU only，无 GPU/CARLA/SUMO/训练）：

```text
OK: CARLA/SUMO Inertial paper/repo/metrics check (CPU only).
  arXiv 2612.19481v1 (2026-12-11, 13 pages/3 figures/6 tables, cs.RO/eess.SP; CC BY 4.0; no venue; UNICAMP/UFERSA)
  code LGPL-3.0: H-IAAC/simulated_driving_behavior commit 6a176c8... (2025-09-17, 261 files/381,712,888 bytes; snapshot 39 files)
  CARLA 0.9.15 Town01/SUMO 2.3.10 Town01, 10 routes fixed vs LLM (Groq gemma2-9b-it); IMU/GNSS 10 Hz; UAH-DriveSet external
  CARLA 194/201 min, SUMO 216/293 min; TRTS F1 max 0.54; DS 1.00; PS real-only 0.79 vs augmented 0.34-0.74 -> synthetic not realistic/useful
  code window_size=10/step=5 at 10 Hz = 1s/0.5s windows vs paper text 10s/5s; metrics CSV rounded tables 4/5/6 reproduced (CPU)
  no S7 fixed-rig 6V+radar/planner/S5; inertial-data realism validation watchlist; 未实测 (except CPU CSV table check)
```

事实/代码文件：`repos/ad_models/carlasumo_inertial/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,repo_tree.txt,cpu_metrics_check.txt,code/...}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.19481v1、13 页/3 图/6 表、cs.RO/eess.SP、CC BY 4.0、无 venue、UNICAMP/UFERSA；
- GitHub repo commit 6a176c8、LGPL-3.0、261 files/381.7MB、39-file snapshot、env pins（carla 0.9.15/SUMO 2.3.10）；
- CARLA/SUMO Town01 10 routes fixed/LLM 数据生成、UAH 对比、TRTS 0.43–0.54、DS 1.00、PS 0.79 vs 0.34–0.74 及 CSV 复现；
- 代码 window=10行/step=5（1s/0.5s）与论文 10s/5s 不一致、LLM 参数负值、无 S7 6V/radar/S5、未下载数据/未运行的边界。

### 没证明

- CARLA/SUMO/UAH 端到端复现与模型训练；LGPL 合规复用；S7 fixed-rig 6V/radar 或 S5 迁移；未实测（除 CPU CSV 表格复现）。

---

## 7. 参考

- <https://arxiv.org/abs/2612.19481>
- <https://github.com/H-IAAC/simulated_driving_behavior>
- `repos/ad_models/carlasumo_inertial/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/...}`
- `experiments/ad_models/test_carlasumo_inertial_contract.py`
