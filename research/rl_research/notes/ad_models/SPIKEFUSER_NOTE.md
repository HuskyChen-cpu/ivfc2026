# SpikeFuser：脉冲相机-LiDAR 融合端到端驾驶与风险感知自适应 ticks（Drexel，CARLA Longest6 闭环；CC BY 4.0；paper-only，代码 URL 404；energy-aware inference/Longest6 watchlist）

更新：2026-12-16  
来源：arXiv **2612.00943v1**（2026-12-01；cs.CV；PDF 23 页含补充 = 4 主表+16 附表、3 主图+4 补充图；paper **CC BY 4.0**；abs 无 venue/acceptance）；作者 Aref Ghoreishee、Lifeng Zhou、John Walsh、Nagarajan Kandasamy（Electrical and Computer Engineering Department, Drexel University, Philadelphia, PA 19104）；论文称代码在 GitHub `Aref7792/Spikefuser`，但 GitHub API `/repos/Aref7792/Spikefuser` 返回 **HTTP 404 Not Found**、仓库检索 `SpikeFuser spike camera lidar fusion` **0 匹配**（2026-12-16），无可访问公开代码/权重/LICENSE；snapshot 仅 4 元数据文件；无代码/权重/数据本地运行（**未实测**）。  
结论先行：SpikeFuser 是**面向节能 onboard 计算的脉冲相机-LiDAR 融合 transformer 端到端驾驶策略**（CARLA Longest6 闭环研究，非 S7 fixed-rig6V/CARLA0.9.16/B2D 规划器）。基于 TransFuser 多尺度融合与 waypoint-to-PID 框架：输入前视相机 **160×704** + LiDAR BEV **256×256 cell×0.125m**（两高度 bin + rasterized target point）；两个 RegNet backbone；4 阶段平均池化为 **174 tokens**（5×22 image + 8×8 LiDAR），4 个 spiking fusion transformer（4 blocks/4 heads）融合后上采样加回；GRU 解码 **4 个未来 waypoint**（target point 条件）；辅助头 CenterNet 车辆检测、BEV 语义、深度、语义分割；**10Hz PID**，计划速度 `v*=2||w0-w1||`，制动阈值 `b(v)=max(0.4, v/1.1)`，长停车 creep heuristic。脉冲设计：encoder/fusion/perception decoder 用 I-LIF/整数/ternary/binary 神经元；LayerNorm 换为可折叠 BatchNorm；attention 用整数 spike score 的 base-2 权重替代 softmax（主结果 fractional exponents；exact power-of-two bit-shift/Shiftmax 变体单列）；**输入卷积与 waypoint GRU 仍为实值**。**Adaptive ticks**：T=4 ticks 训练；冻结四 tick backbone，**exit head g_K** 读取前 K=2 ticks 平均特征预测 K-tick waypoints；**path-tube 几何规则**用 CenterNet 检测车辆框中心与四个离散计划 waypoint 的速度相关距离（c0=4m、tr=0.5s、κ=6）及 PID 制动阈值判断是否继续跑剩余 ticks；每帧独立决策（无 hold）；2 tick 后检测头在能量估计中计 1.17mJ。训练/评测：**TransFuser 数据集 226k expert frames、CARLA 0.9.10 全部 8 镇**；41 epochs、batch48、2 GPUs bf16、AdamW lr1e-4（epoch30/40 降10×）；exit head 在冻结特征上 60 epochs（每20条 route 留出）；**Longest6 36 条长路线**（town1–6、密集交通/对抗场景/每路线不同天气光照）、**1 个训练模型 × 3 个 CARLA traffic-manager seeds**；released TransFuser checkpoint 同 pipeline 在 **CARLA 0.9.10.1** unmodified leaderboard 对比。能量估计（论文方法，非硬件实测）：48 帧 forward hooks 计 MAC/AC，`E_MAC=4.6pJ`、`E_AC=0.9pJ`（32-bit 45nm），内存模型 32-bit SRAM word 5pJ（8/32kB on-chip、ideal reuse vs no reuse）；dense 参考为同架构 dense MACs（RegNetX），不是 profiling released checkpoint。结果（论文，未实测）：**Table 1 Longest6（36 routes×3 traffic seeds；DS/RC/IS）** TransFuser reported single 42.51±2.49/91.01±0.83/0.46±0.02、ensemble3 47.30±5.72/93.38±1.20/0.50±0.06；released checkpoint 同 pipeline 42.0±4.4/81.2±4.2/0.55±0.07（energy unreported）；**SpikeFuser T=4 44.8±5.1/80.5±5.6/0.56±0.06，ticks4.00，28.4mJ compute /32.7mJ compute+memory**；**+path-tube adaptive ticks 44.1±2.7/83.3±4.9/0.55±0.03，average ticks2.76，20.6mJ compute（−27%）/23.6mJ compute+memory†**（† 不含 2 tick 后检测头内存访问）。配对 108 route runs vs released checkpoint +2.8 DS（95%CI [−5.0,+10.7]）、−0.7 RC、车辆碰撞 1.58 vs 1.97/km，只是可比不是排名。**Table 2 能量**：dense RegNetX 34.28G MAC/0 AC/**157.7mJ compute**（158.5 ideal reuse/159.3 32kB/500.8 no reuse）；SpikeFuser T=4 1.35G MAC/24.7G AC/**28.4mJ compute**（32.7/36.5/150.4）；K=2 exit 0.68G MAC/12.1G AC/14.0mJ；integer-exponent 估计 0.51G MAC/25.6G AC/**25.4mJ**（按 fractional checkpoint 取整 exponent 的 operation count，未在训练后 integer checkpoint 上 profile）；ideal reuse 下内存 +4.2mJ→总量 **0.21× dense**；无 reuse 时内存主导（150.4 vs 500.8mJ），优势从 **5.5× 缩到 3.3×**；fractional attention multiplication 约 **3.9mJ（14%）**；8-bit 估计节省 3.5–5.4×。**Exact bit-shift**：取整 exponent 离线 loss 0.6113 vs 0.6116（384帧）；fixed T=4 integer 变体 **44.5 DS std1.4** vs fractional 44.8 std5.1（差−0.3 DS，95%CI [−6.7,+6.1]），RC 89.2 vs 80.5（+8.7 [2.8,+15.0]）；其余结果均用 fractional exponents。**Adaptive 规则分析**：37.9% 帧继续 4 ticks；replay 在 108 route runs 的 48,797 个 critical four-tick-only brake 帧上捕获 **97.9%**；校准 missed-brake 1.6% 与 four-tick 相同（11,309 held-out 帧，参考 expert waypoint，不等同闭环安全）；213 个重建 impact events 中 **6** 个在前 2s 有 gate 提前退出但仅 4-tick 会刹车的帧；配对 adaptive vs fixed DS −0.7（95%CI [−8.3,+7.1]），不能排除最多 7 DS 损失。原生两 tick 训练网络 **47.3 DS@14.8mJ** vs adaptive44.1@20.6/fixed44.8@28.4，adaptive 优势特定于冻结四 tick backbone；fine-tune 两 exit 在 fixed K=2 达 51.7 DS 但改变 backbone（六条筛选 route T=4 从 75.9 降到 50.6）。局限（论文自述）：能量数字是 operation-count/内存模型估计，不是神经形态硬件实测；dense 参考为同架构 dense MACs 非 profiling released checkpoint；优势依赖 dataflow/spike representation/内存层级；输入卷积与 waypoint GRU 实值；整数 spike 在无 graded spike 硬件上变成最多 D=4 binary events；每变体一个模型、多个 traffic seeds、仅仿真；stop rule catch rate 相对 four-tick 决策非 ground-truth hazard、漏检不能触发、无 stop-sign 表示头、无正式安全保证；代码 URL 404/search0。**S7/S5 energy-aware inference/adaptive-computation 与 CARLA 闭环 watchlist**（无雷达/6V/B2D/fixed-rig/S5；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Spike and Stop Early: Neuromorphic-Friendly End-to-End Driving with Risk-Aware Adaptive Ticks** |
| arXiv/状态 | **2612.00943v1**（2026-12-01；cs.CV；PDF 23页含补充：4主表+16附表、3主图+4补充图；paper **CC BY 4.0**；abs 无 venue/acceptance） |
| 作者/单位 | Aref Ghoreishee、Lifeng Zhou、John Walsh、Nagarajan Kandasamy（Drexel University ECE） |
| 代码/权重 | 论文链接 `https://github.com/Aref7792/Spikefuser`；GitHub API **HTTP 404**、仓库检索 **0**（2026-12-16）；无可访问代码/权重/LICENSE；snapshot 仅4元数据文件；TransFuser released checkpoint 仅论文外部基线未下载 |
| 依赖/数据 | CARLA 0.9.10（训练 TransFuser 226k 帧/8镇）与 CARLA 0.9.10.1（released checkpoint pipeline/Longest6）；论文训练 2 GPUs bf16 batch48 41 epochs+exit head 60 epochs；无本地运行 |

---

## 2. 方法/结果（论文，未实测）

- **模型/评测/能量协议**：见上（前视160×704 + LiDAR BEV256×256 0.125m 两高度bin+target point；RegNet；174 tokens；4 spiking fusion transformers；I-LIF/ternary/binary；base-2/bit-shift attention；4 waypoint GRU+PID10Hz；adaptive T=4/K=2 exit head+path-tube rule；Longest6 36 routes×3 seeds）。
- **结果表**：

| 结果（论文，未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table 1 Longest6（DS/RC/IS） | TransFuser reported single 42.51±2.49/91.01±0.83/0.46±0.02；ensemble3 47.30±5.72/93.38±1.20/0.50±0.06；released checkpoint 同pipeline 42.0±4.4/81.2±4.2/0.55±0.07 | SpikeFuser T=4 **44.8±5.1/80.5±5.6/0.56±0.06**，ticks4.00，28.4mJ compute/32.7mJ compute+memory；adaptive **44.1±2.7/83.3±4.9/0.55±0.03**，avg ticks2.76，**20.6mJ(−27%)/23.6mJ†**；配对108 runs vs released +2.8 DS CI[−5.0,+10.7]、−0.7 RC、碰撞1.58 vs1.97/km |
| Table 2 能量/frame | dense RegNetX 34.28G MAC/0 AC/**157.7mJ compute**（158.5 ideal/500.8 no reuse）；SpikeFuser T=4 1.35G MAC/24.7G AC/**28.4mJ**（32.7/36.5/150.4）；K=2 exit 14.0mJ；integer estimate25.4mJ（未profile训练后checkpoint） | 0.21× dense（ideal reuse）；no-reuse 5.5×→3.3×；fractional attention multiplication3.9mJ（14%）；8-bit 3.5–5.4× |
| Exact bit-shift | 离线loss 0.6113 vs0.6116（384帧）；exact integer T=4 **44.5 DS std1.4** vs fractional44.8 std5.1，差−0.3 DS CI[−6.7,+6.1]，RC89.2 vs80.5（+8.7 [2.8,15.0]） | 其余结果用fractional exponents；integer 25.4mJ estimate 未profile |
| Adaptive 分析 | 继续4ticks帧37.9%；catch 48,797 critical brake帧 **97.9%**（108 runs）；校准missed-brake1.6%（=4-tick）；6/213 impact events early-exit caveat；配对adaptive vs fixed −0.7 DS CI[−8.3,+7.1] | 原生两tick训练 **47.3 DS@14.8mJ** vs adaptive44.1@20.6/fixed44.8@28.4；adaptive优势特定冻结4-tick；fine-tune两exit fixedK2 51.7DS但改backbone（6 routes T=4 75.9→50.6） |
| 局限/代码 | 能量为operation-count/内存模型估计非硬件实测；dense参考非profiled released checkpoint；输入卷积/GRU实值；整数spike硬件最多D=4 binary；1模型/变体、仅仿真；rule相对4-tick决策非真值hazard、漏检不触发、无stop-sign头、无正式安全保证 | CARLA0.9.10/0.9.10.1 Longest6 36 routes camera+LiDAR only，无雷达/6V/B2D/fixed-rig/S5；代码GitHub 404/search0 |

---

## 3. 代码级审计/许可/边界

1. **可用性**：论文链接 GitHub `Aref7792/Spikefuser` 经 GitHub API 返回 **HTTP 404 Not Found**、仓库检索 `SpikeFuser spike camera lidar fusion` **0 匹配**（2026-12-16）；无可访问代码/权重/LICENSE；snapshot 仅 4 元数据文件；`test_spikefuser_contract.py` 静态检查通过；无 GPU/CARLA。
2. **许可**：paper **CC BY 4.0**；代码/权重未取得无代码许可；TransFuser 数据集/released checkpoint 外部条款独立；无数据/权重本地下载。
3. **边界**：CARLA 0.9.10/0.9.10.1 Longest6 36 routes 前视相机+LiDAR 融合 policy，4 waypoints→PID；非 S7 fixed-rig6V（6 RGB+1 LiDAR+5 radar）、无 radar 输入、无 B2D 0.0.4/fixed-rig 评测、无 6×2 waypoint 输出契约；能量估计非硬件实测、无正式安全保证、无 stop-sign 头；无 S5 work-zone/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：energy-aware inference/adaptive-computation 与 CARLA 闭环评测 watchlist，不是部署候选/教师。**
- 可借鉴：① spiking/整数/ternary/binary 神经元 + base-2/bit-shift attention 的节能推理分析框架；② controller-aware temporal exit（冻结 backbone+exit head+path-tube 几何规则）及“相对 4-tick 决策非真值 hazard/漏检不能触发”的安全 caveat；③ 透明报告 operation-count/memory-model 假设、ideal vs no-reuse 内存敏感度、paired route/seed CI 与 failure-case 分析；④ Longest6 36 routes×3 traffic seeds + released TransFuser 同 pipeline 对照的评测写法。
- 不可直接用于 S7/S5：代码 404/无权重；CARLA0.9.10 Longest6 前视相机+LiDAR，无 radar/6V/fixed-rig/B2D/S5 work-zone；能量为估计非硬件实测，且 adaptive 优势依赖冻结4-tick backbone/无正式安全保证；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_spikefuser_contract.py` 已运行通过（读 snapshot/论文/PDF/GitHub API 元数据事实，CPU only，无 GPU/CARLA/数据集/权重）：

```text
OK: SpikeFuser paper-only metadata/license contract check (CPU only).
  arXiv 2612.00943v1 (2026-12-01, cs.CV, PDF 23 pages: 4 main+16 supp tables, 3 main+4 supp figures; CC BY 4.0; Drexel ECE; no venue)
  linked code GitHub Aref7792/Spikefuser returns HTTP 404 / repository search 0 (2026-12-16); paper-only snapshot 4 files; no code/weights/dataset; no GPU/CARLA
  model: spiking camera-LiDAR fusion TransFuser-style (front160x704 + LiDAR BEV256x256 0.125m two height bins + target point; RegNet; 174 tokens; 4 spiking fusion transformers; I-LIF/ternary/binary; base-2/bit-shift attention; 4 waypoints + auxiliary detection/BEV/depth/seg; PID10Hz; adaptive T=4 K=2 exit head + path-tube rule)
  results (paper): Longest6 36 routes x3 traffic seeds SpikeFuser T=4 DS44.8±5.1/RC80.5±5.6/IS0.56±0.06 at 28.4mJ compute (32.7mJ compute+memory); adaptive ticks DS44.1±2.7/RC83.3±4.9/IS0.55±0.03 at 20.6mJ(-27%)/23.6mJ, avg ticks2.76; released TransFuser same pipeline42.0±4.4/81.2±4.2/0.55±0.07; dense RegNetX counterpart157.7mJ compute (~5.5x less), no-reuse advantage3.3x; energy estimates operation-count/memory-model not hardware; integer estimate25.4mJ not profiled on trained checkpoint; adaptive catches97.9% critical brake frames, 6/213 impact events early-exit caveat
  caveats CARLA0.9.10/0.9.10.1 Longest6 camera+LiDAR only, no radar/6V/B2D/fixed-rig/S5; no public code/weights; no formal safety guarantee/stop-sign head; energy-aware inference/Longest6 watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/spikefuser/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.00943v1、cs.CV、23页/4主+16附表/3主+4补充图、CC BY 4.0、作者/单位/无venue；
- 链接 GitHub `Aref7792/Spikefuser` API 404/检索0；无可访问代码/权重；
- 模型/数据/评测/能量估计/结果/adaptive规则/局限与无 CARLA0.9.16/S7/S5 边界。

### 没证明

- 代码/权重可访问性或复现、CARLA/Longest6/TransFuser 数据复现、GPU/神经形态硬件能量/延迟实测、S7/S5 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.00943>
- <https://github.com/Aref7792/Spikefuser>（GitHub API 404 / search 0，2026-12-16）
- `repos/ad_models/spikefuser/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_spikefuser_contract.py`
