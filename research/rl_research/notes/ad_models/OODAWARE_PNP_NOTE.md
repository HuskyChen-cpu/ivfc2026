# OOD-Aware PnP / LAPnP：对比学习 + 重建误差过滤的 OOD 联合预测规划（AV2→HighD/RounD/NGSIM/nuScenes 闭环聚合 AC 85.3%，NN MD 77.0/LSTM OP 73.0；paper-only 无代码/权重、非 CARLA/6V/S5，OOD 安全 watchlist）

更新：2026-12-16  
来源：arXiv **2612.15629v1**（2026-12-09，19 页/13 图/4 表；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）、论文 PDF/abs 审计。**paper-only：arXiv abs/PDF 未发现 repo/代码/权重/项目链接；GitHub 标题检索 0 匹配（2026-12-16）**；未下载数据集/权重；无本地 GPU/CARLA/AV2 运行；全部结果为论文报告（**未实测**）。  
结论先行：论文针对 clean 驾驶日志中碰撞/不可行组合稀少、OOD 场景下 neural PnP 过自信的问题，提出 **dataset-limitation-aware 联合预测与规划（PnP）**：交互模型（EV vs SV reward 轴，anchor/ID 区域 vs conflict/不可行边界）下，每个 anchor 生成 **8 个反事实负样本**——4 个来自 Stackelberg-inspired 序贯 leader–follower 优化（G21/G22/G11/G12，一次序贯更新）与 4 个来自扩散模型（仅用各 agent 自身历史，K=100 candidates/agent；10-step 12-D 历史→15-step 12-D 未来；100 步线性 β 0.001→0.3；Adam lr1e-4/batch256/5000 epochs；离线生成）；LSTM encoder 输入 history+future PnP（ct={xt,yt,dt}，Frenet 横向偏差 dt 隐式编码地图），用对比损失 Eq5（positive embedding + 8 negative embeddings，cosine/temperature τ，log-sum-exp，positive 不进分母）训练；decoder Φ(z) 只在 anchor 上用 MSE 重建 Eq6 训练；另训练分类器 Eq7 从 AV2 K-means 静态字典（每 agent 100 classes）预测最可能未来，推理取 top **M=3** EV plans、**O=2** SV 轨迹（L=5 closest SVs），动态字典再生成 **N=9** 在线多项式 EV plans（d_ref∈{−4,0,4}m，三个 v_ref 选择），组成 (M+N)O^L = **384** 个 joint PnP 候选单 batch 处理；每个候选算对比分离 l_c,i=max sim(k_i,k+) − max sim(k_i,k−) 与重建误差 l_r,i=mean_t||Φ(k_i)_t−f_i,t||²；推理按 Algorithm1 先筛 l_r,i<**1.5**，再筛 l_c,i>**0.1**；若为空触发 **contingency plan**（v_ref=0 停车、d_ref=0 保车道）；否则取 argmax(l_c,i+p_i)（p_i 保车道偏好）；阈值在 AV2 训练响应上固定，未在跨数据集上调。评测：AV2 官方 split 训练；AV2 test 200 / RounD 164 / HighD 177 / nuScenes 183 / NGSIM 197 实例，全部线性插值到 10Hz，6 秒闭式仿真，最多 8 SVs；离散运动学 [v,ψ,x,y]，加速度 ±2m/s²、yaw rate ±6°/s，碰撞 footprint ~4.4×1.8m，6s 时偏离参考路线 >5m 即 OT；指标 OT/RC/FC/AC（成功=6 秒内无 OT/RC/FC，不含 progress/comfort）；四种 SV 行为：LOG（重放日志不响应 EV）、COOP（LSTM 预测 EV+MPC 跟踪车道/速度，fmincon SQP）、COOPH（LSTM 预测 EV+跟随日志历史）、ADV（非对称风险场主动撞入 EV 未来轨迹）；四环境复用同一初始场景（非独立样本）。结果（论文，未复现）：聚合 macro AC（LOG/ADV/COOP/COOPH/ALL %）：LSTM SP 62.6/64.4/70.8/67.0/**66.2**；LSTM OP 66.8/74.6/78.2/72.2/**73.0**；NN Entropy 45.2/50.0/56.0/48.4/**49.9**；NN MD 69.6/76.8/86.0/75.6/**77.0**；NN Null 36.8/40.4/47.0/40.8/**41.3**；LAPnP0 77.5/86.2/93.6/83.8/**85.2**；**LAPnP1 77.4/86.0/93.8/84.0/85.3**（最好，+8.3 over NN MD、+12.3 over LSTM OP、+41.3 over NN Null）；LAPnP1 分数据集 AC（LOG/ADV/COOP/COOPH）：AV2 83.0/89.0/95.0/90.0；RD 57.3/92.7/96.3/67.1；HD 86.4/72.3/100.0/91.5；NU 69.9/83.1/84.2/76.0；NG 90.9/93.4/93.9/94.9；RD-LOG 最低 57.3%（环岛在 AV2 中代表性不足），HD-ADV 72.3% AC 但 FC 20.9%。**审计/边界**：**无代码/权重/项目链接**（GitHub 检索 0）；额外 GPU 显存存正/负参考表示，cosine 相似度计算随候选数增长（384 组合按 (M+N)O^L 扩展）；字典方案降低多样性/灵活性（closed-world 偏置）；负样本主要按 EV-SV 相对距离生成，未覆盖精细伦理/交规标准；contingency plan 主要是 safeguard 演示，OOD 但远离 EV 时也可能不必要停车；SV-SV 碰撞不计入 EV 指标；四环境复用初始场景；总体 AC 隐藏 failure mode（部分 LOG/ADV FC 更高，LOG 中因为重放 SV 不响应 EV 刹车 RC 可升高）；仅 AV2 训练；无 CARLA 0.9.x/S7 fixed-rig 6V+radar/LiDAR、非 planner/controller、无 progress/comfort/latency、无 S5 work-zone/教师；未实测；**OOD 安全 PnP 研究 watchlist**（contrastive/reconstruction 过滤+contingency fallback+ADV 最坏情况压力测试，对 S5/S7 OOD 安全与 fallback 触发设计有参考），不改 S7 6V 顺序/SafeDriveVLA fallback。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **OOD-Aware Joint Prediction and Planning for Autonomous Driving with Contrastive Learning and Reconstruction-Based Filtering** |
| arXiv/状态 | **2612.15629v1**（2026-12-09；19 页/13 图/4 表；cs.RO）；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明 |
| 作者/单位 | Yiran Zhang、Hui Shi、Shanhe Lou、Chen Lv*（Nanyang Technological University, School of Mechanical and Aerospace Engineering, Singapore）；* 通讯 |
| 代码/权重 | **paper-only，无公开 repo/代码/权重/项目链接**（arXiv abs/PDF 未发现；GitHub 标题检索 0 匹配，2026-12-16）；无 commit/LICENSE/checkpoint；无本地运行/下载 |
| 许可 | 论文 arXiv nonexclusive-distrib 1.0；无代码/权重许可可审计；Argoverse 2/HighD/RounD/NGSIM/nuScenes、fmincon 等上游条款独立 |

---

## 2. 方法/评测/结果

- **反事实负样本（8/anchor）**：交互模型 EV vs SV reward 轴；4 个 Stackelberg-inspired 序贯 leader–follower 负样本（G21 EV anchor+SV response、G22 SV response+第二 EV response、G11 SV anchor+EV response、G12 EV response+第二 SV response；一次更新步，Eq1-4）+ 4 个扩散负样本（D21/D22/D11/D12，仅用各 agent 自身历史；100 candidates/agent；10-step 12-D 历史→15-step 12-D 未来；100 步线性 β 0.001→0.3；Adam lr1e-4/batch256/5000 epochs）；正样本=anchor+noise；生成离线、推理不需要。
- **Encoder/decoder/filter**：LSTM encoder 输入 history+future PnP（Frenet 横向偏差 dt）；对比损失 Eq5（正样本/8 负样本 cosine/τ/log-sum-exp，positive 不进分母）；decoder Φ(z) anchor 重建 MSE Eq6；分类器 Eq7 静态 K-means 字典 100 classes/agent；推理 top M=3 EV plans、O=2 SV 轨迹（L=5 SVs）+ 动态 N=9 EV plans（d_ref∈{−4,0,4}m，3 个 v_ref）→ **384** joint PnP 候选；l_c,i、l_r,i 定义；filter l_r,i<**1.5** 再 l_c,i>**0.1**；空则 contingency（v_ref=0/d_ref=0）；否则 argmax(l_c,i+p_i)；阈值固定于 AV2。
- **评测**：AV2 test 200 / RounD 164 / HighD 177 / nuScenes 183 / NGSIM 197；线性插值 10Hz；6s 闭式；最多 8 SVs；离散运动学、a±2m/s²、yaw rate±6°/s、footprint~4.4×1.8m、OT >5m 偏离参考路线；指标 OT/RC/FC/AC；SV 行为 LOG/COOP/COOPH/ADV；四环境复用初始场景；阈值 NN MD=3000、NN Entropy=3。
- **Table II 聚合 macro AC（% LOG/ADV/COOP/COOPH/ALL）**：LSTM SP 62.6/64.4/70.8/67.0/66.2；LSTM OP 66.8/74.6/78.2/72.2/73.0；NN Entropy 45.2/50.0/56.0/48.4/49.9；NN MD 69.6/76.8/86.0/75.6/77.0；NN Null 36.8/40.4/47.0/40.8/41.3；LAPnP0 77.5/86.2/93.6/83.8/85.2；**LAPnP1 77.4/86.0/93.8/84.0/85.3**。
- **LAPnP1 分数据集 AC（LOG/ADV/COOP/COOPH）**：AV2 83.0/89.0/95.0/90.0；RD 57.3/92.7/96.3/67.1；HD 86.4/72.3/100.0/91.5；NU 69.9/83.1/84.2/76.0；NG 90.9/93.4/93.9/94.9；RD-LOG 最低 57.3%，HD-ADV 72.3% AC 但 FC 20.9%。

---

## 3. 代码/许可/审计

1. **paper-only**：无代码/权重/项目链接；GitHub 0 匹配；无本地运行/下载。
2. **许可/依赖**：论文 arXiv nonexclusive-distrib 1.0；无代码/权重许可；AV2/HighD/RounD/NGSIM/nuScenes、fmincon 等条款独立；未下载。
3. **局限**：额外 GPU 显存与 cosine 相似度开销（候选 (M+N)O^L=384）；字典多样性/灵活性受限；负样本以 EV-SV 距离为主、缺精细伦理/交规；contingency 过保守（OOD 但远离 EV 也可能停车）；SV-SV 碰撞不计；四环境共享初始场景；总体 AC 隐藏 failure mode（FC/RC 可升，LOG 重放 SV 不响应 EV 刹车）；仅 AV2 训练；无 CARLA/6V/radar、无 progress/comfort/latency、无 S5；未实测。

---

## 4. 对 S7/S5 的判断

**S7/S5：OOD 安全联合预测规划研究 watchlist，不是部署候选。**
- 可借鉴：① 对比学习+重建误差双过滤（l_r,th=1.5、l_c,th=0.1），无候选时 contingency stop/stay-lane；② 跨数据集/跨环境闭式压力测试（LOG/COOP/COOPH/ADV，AV2→HighD/RounD/NGSIM/nuScenes）与失败模式分解（OT/RC/FC/AC）；③ 对 S5/S7 OOD 场景下“何时触发保守 fallback”的参考，以及 ADV 最坏情况评测思路。
- 不可直接用于 S7：paper-only 无代码/权重；非 CARLA 0.9.x、无 S7 fixed-rig 6V+radar/LiDAR；无 progress/comfort/latency/10Hz 控制指标；contingency 过保守、AC 隐藏 failure mode；**不改 AlignDrive→SparseDriveV2→HiP-AD 顺序或 SafeDriveVLA fallback**。
- **S5**：无 S5 work-zone/LEAD 场景语义/教师证据。

---

## 5. CPU-only 校验

`experiments/ad_models/test_oodaware_pnp_contract.py` 已运行通过（读 snapshot/论文事实，CPU only，无 GPU/CARLA/数据集/权重）：

```text
OK: OOD-Aware PnP (LAPnP) paper/license/contract check (CPU only).
  arXiv 2612.15629v1 (2026-12-09, 19 pages/13 figures/4 tables, cs.RO; arXiv nonexclusive-distrib 1.0; no venue; NTU Singapore)
  paper-only: no repo/code/weights/URL (GitHub search 0); AV2/HighD/RounD/NGSIM/nuScenes datasets + fmincon not downloaded/run
  8 counterfactual negatives/anchor (Stackelberg sequential + diffusion), LSTM contrastive encoder + anchor reconstruction decoder
  static K-means 100 classes/agent + dynamic 9 EV plans -> 384 joint PnP candidates; lr_th=1.5/lc_th=0.1 + contingency stop
  AV2 train; 6s closed-loop across AV2/RD/HD/NU/NG and LOG/COOP/COOPH/ADV; LAPnP1 macro AC 85.3% (85.2 LAPnP0)
  baselines NN MD 77.0, LSTM OP 73.0, LSTM SP 66.2, NN Entropy 49.9, NN Null 41.3; RD-LOG 57.3% lowest; HD-ADV 72.3%
  no CARLA/0.9.x, no S7 6V+radar/LiDAR, no progress/comfort metric, conservative OOD stops, no S5; OOD PnP watchlist; 未实测
```

事实文件：`repos/ad_models/oodaware_pnp/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.15629v1、19 页/13 图/4 表、cs.RO、无 venue、4 作者/NTU Singapore、paper arXiv nonexclusive-distrib 1.0；
- paper-only 无代码/权重/项目链接（GitHub 检索 0）；
- 8 反事实负样本（Stackelberg+diffusion）、LSTM 对比 encoder+重建 decoder、静态/动态字典 384 候选、filter 阈值 1.5/0.1+contingency、AV2→5 数据集/4 环境指标与 Table I/II 结果、局限；
- 无 CARLA/6V/radar/S5、无代码权重/无本地运行的边界。

### 没证明

- 代码/权重/训练与闭式评测复现；CARLA 0.9.x/S7 fixed-rig 6V+radar/LiDAR 或 S5 迁移；progress/comfort/latency 表现；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.15629>
- <https://arxiv.org/pdf/2612.15629>
- `repos/ad_models/oodaware_pnp/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_oodaware_pnp_contract.py`
