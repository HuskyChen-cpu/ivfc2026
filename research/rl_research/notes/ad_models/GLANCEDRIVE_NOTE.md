# GlanceDrive：冻结 VLA 的实时加速框架（Alpamayo 1.5 open-loop 9.3×、AlpaSim 离线 4.5×、实时 RTX PRO 6000 碰撞 0.081 vs 0.188）；无代码/权重、非 CARLA/6V/S5，VLA 延迟 watchlist

更新：2026-12-15  
来源：arXiv **2612.12009v1**（2026-12-07，20 页；cs.RO 主类，交叉 cs.AI/cs.CV/cs.LG；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）、论文 PDF、项目页 `glancedrive.github.io` 审计。项目页写 **Code coming soon**，Code 链接为占位 `https://github.com/GlanceDrive/...`；**无公开 repo/代码/权重**；无本地 CARLA/AlpaSim/GPU 运行，结果均为论文/项目页报告（**未实测**）。  
结论先行：GlanceDrive 是**驾驶 VLA 推理加速框架**（不是新规划器/策略），针对两个延迟源：多相机历史视觉 token（Alpamayo 1.5 四相机×四帧占 **2,880/3,086** 输入 token，RTX PRO 6000 单次推理 701ms vs 100ms 帧间隔）和逐 token 生成推理。三部件：① **Glance**：小 **77M** encoder 把自上次 Look 以来的变化压成 **每相机 16 个 delta token（共 64）**，冻结的 VLA backbone/action expert 通过 **gated attention + LoRA（rank16/scale32）** 读取 Look 缓存的 KV，self-distill 匹配 fresh Look 的决策分布与 flow-matching 动作速度；② **Gaze Policy**：两个小 MLP（38→128→128→1，含 drift 网络/预算 B 与 hold 网络/阈值 τ，margin μ=15cm）在每个 timestep 选择 **Look**（读全部相机帧）、**Glance**（读紧凑更新）或 **Hold**（不跑 VLA，沿上次计划）；静态版固定 Look/Glance 节奏；③ **One-Pass Decide**：前缀树 attention mask 一次前向给所有候选决策短语打分（Alpamayo 1.5 82 短语，nuReasoning 56），从选中短语的缓存表示直接规划，替代逐 token 推理。另提出 **real-time AlpaSim 评测协议**：推理延迟期间车辆沿旧计划继续前进（不暂停模拟器），暴露离线评测“等预测再推进”掩盖的延迟后果。结果（论文，未复现）：open-loop PhysicalAI-AV（H100，Alpamayo 1.5）延迟 **1,284→137ms（9.34×）**、minADE1 1.784→1.458m、minADE6 0.808→0.848m；nuReasoning NPS **68.55→70.68**、延迟 **1,615→160ms（10.10×）**；AlpaSim 离线 913 场景 **1,320→294ms（4.49×）**、at-fault score 1.31→1.52；实时 AlpaSim（RTX PRO 6000）Alpamayo 1.5 碰撞 0.188（+0.080）/off-road 0.350（+0.265）/at-fault score 0.18（−1.22），GlanceDrive-dynamic 0.081（−0.013）/0.088（0.000）/1.55（−0.04），1.55–1.68 km/at-fault incident vs 基线 0.18–0.63km；边缘端 RTX 4090 155ms/RTX PRO 6000 91ms/Jetson Thor 399ms（7.8×）。**审计/边界**：**无代码/权重发布**（项目页占位链接），依赖已发布大 VLA（Alpamayo 1.5-10B/Qwen-Drive-1.0）与自定义 engine/CUDA graphs/静态 KV cache；仅 PhysicalAI-AV、nuReasoning、AlpaSim 模拟器（**非 CARLA**）；无 fixed-rig 6V 1600×900/LiDAR/radar、无 work-zone/S5；实时 AlpaSim 需 RTX PRO 6000 工作站，Jetson Thor 仍 399ms/step（~2.5Hz，非 10Hz）；有轻微质量取舍（minADE6 略差、Qwen 实时碰撞 0.430 vs 0.400）；**VLA 推理加速/延迟评测 watchlist，对 SafeDriveVLA 单前视 fallback 的延迟预算评估有参考，但不改 S7 6V 顺序，非 S7 部署候选**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Glance to Update, One Pass to Decide: Real-Time Vision-Language-Action Models for Autonomous Driving** |
| arXiv/状态 | **2612.12009v1**（2026-12-07；20 页；cs.RO 主类，cs.AI/cs.CV/cs.LG）；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明 |
| 作者/单位 | Arash Akbari, Nirav Savaliya, Vikrant Nagpure, Haruya Ishikawa, Yuki Kizumi, Yanzhi Wang, Nakul Agarwal；Honda Research Institute USA / Northeastern University / Honda Motor Co., Ltd. |
| 项目/代码/权重 | 项目页 `https://glancedrive.github.io` 写 **Code coming soon**，Code 链接是占位 `https://github.com/GlanceDrive/...`；**无公开 repo/代码/checkpoint**；PDF 仅嵌项目页/PhysicalAI-AV/Alpamayo 链接 |
| 许可 | 论文 arXiv nonexclusive-distrib 1.0；无 GlanceDrive 代码/权重许可可审计；冻结 VLA（Alpamayo 1.5-10B/Qwen-Drive-1.0）、FlashDrive、PhysicalAI-AV、nuReasoning、AlpaSim 各自许可独立；未下载 |

---

## 2. 方法/设置/结果

- **Glance**：77M transformer encoder（4 blocks，宽 1024，16 heads），输入每相机 4 当前帧 + 上次 Look 最新帧的 180 vision tokens/帧、egomotion 8 维、64 queries（每相机 16）；输出 64 delta token（每相机 16，对比 2,880）；逐层 gated attention（36 backbone + 36 expert gates，`g=tanh(α)`，α0=0.5），LoRA rank16/scale32 所有 attention/MLP 投影；self-distill loss 匹配 fresh Look 的决策分布 KL 与 flow-matching action velocity，λ=10。
- **Gaze Policy**：Look 网络（drift 预测 log(dk+ε)，预算 B）+ Hold 网络（判断 Hold 是否比 Glance 差超过 μ=15cm，阈值 τ）；两网络均 38→128→128→1 MLP；训练数据 1,886 clips、每 clip 2 windows、W=16、452,640 样本；AdamW lr 1e-3、12 epochs、batch 2,048；5-fold out-of-fold hold AUC 0.71、drift rank corr 0.52（nuReasoning 0.65/0.54）；静态版 Look 每 n 步 + 中间 Glance，无 Hold；动态版选 Look/Glance/Hold。
- **One-Pass Decide**：前缀树 attention mask 一次给决策短语所有 token 打分，选 `v*` 后其 end-of-reasoning token 已在 KV cache，action expert 直接规划；决策集 82 短语（released Alpamayo 1.5）/56（nuReasoning fine-tuned Alpamayo）；不需要 draft model 训练。
- **Engine**：冻结 VLA 权重不变；CUDA graphs + static KV cache、每相机帧只编码一次、FlashDrive step caching、action expert 从零开始（noise-free planner）；16-bit 权重适配 24GB RTX 4090（unquantized FlashDrive OOM）。
- **Real-time AlpaSim 协议**：标准/离线 AlpaSim 每步等模型 predict 完再推进；实时协议按实测推理时间推进车辆，期间车沿旧计划，用于暴露延迟造成的 off-road/collision 后果；RTX PRO 6000 上跑全部 913 public scenes。
- **模型/训练**：Alpamayo 1.5-10B（released）与 Qwen-Drive-1.0，nuReasoning 版本用训练 split 微调；baseline 原模型与 FlashDrive（released/16-bit）；FlashDrive streaming 不适用于 Qwen-Drive-1.0（其帧间隔 0.5s，相邻 timestep 无共享帧）。Glance 模型训练 1,000 steps（1 epoch）、4 GPUs、1 window/GPU、W=16、Look 在前 12 timestep（nuReasoning 15）、每 window 最多 6 Glances、ages 0–15；AdamW encoder 2e-4/LoRA 1e-4/gates 5e-3，50 warmup，cosine 到 10%。

**结果（论文/项目页，未复现）**：

| 设置（H100 除非注明） | 原 Alpamayo 1.5 | GlanceDrive-dynamic | 备注 |
|---|---:|---:|---|
| PhysicalAI-AV open-loop 延迟/minADE1/minADE6 | 1,284±113 ms / 1.784 / 0.808 m | **137±27 ms（9.34×）/ 1.458±0.217 / 0.848±0.111 m** | 100 val clips × 3 disjoint draws @10Hz 12s；static 166±4 ms/1.452/0.836 |
| nuReasoning open-loop NPS/ADE/FDE/延迟 | 68.55 / 1.50 m / 4.15 m / 1,615 ms | **70.68 / 1.33 m / 3.71 m / 160 ms（10.10×）** | 1,000 long-tail val clips；static 70.72/1.32/3.68/193 ms（8.36×） |
| AlpaSim 离线闭环 collision all/at-fault/off-road/score@fault/延迟 | 0.096 / 0.024 / 0.095 / 1.31 / 1,320±95 ms | **0.095 / 0.019 / 0.091 / 1.52 / 294±30 ms（4.49×）** | 913 scenes；static 0.101/0.020/0.092/1.49/320 ms（4.12×）；FlashDrive 463 ms（2.85×） |
| AlpaSim 实时（RTX PRO 6000）collision all/off-road/score@fault | 0.188（+0.080）/ 0.350（+0.265）/ 0.18（−1.22） | **0.081（−0.013）/ 0.088（0.000）/ 1.55（−0.04）** | static 0.082/0.078/1.68（+0.23）；1.55–1.68 km/at-fault incident vs 0.18–0.63 |
| 边缘/工作站延迟（100 clips first draw） | — | **RTX PRO 6000 91 ms（7.7×）/ RTX 4090 155 ms（6.8×）/ Jetson Thor 399 ms（7.8×）** | Jetson Thor peak memory 21.9 GiB；16-bit 可进 24GB RTX 4090 |

- **Qwen-Drive-1.0**：PhysicalAI-AV open-loop 1,414→233ms（6.06×）、minADE1 1.145→1.160、minADE6 1.054→1.080；nuReasoning NPS 63.68→64.47、1,885→218ms（8.63×）；AlpaSim 离线 1,326→340ms（3.90×）。
- **Qwen 实时注意点（论文正文）**：GlanceDrive-dynamic 碰撞更多（0.430 vs 原 0.400，多为追尾）；off-road 0.152/0.156 vs 0.175；at-fault 0.100/0.107 vs 0.116；每 step 时间少 3.6×/3.9×。
- **消融**：推理优化保持精度并把延迟 1,284→590ms；+One-Pass Decide 343ms；+Glance static 166ms；+Gaze Policy dynamic 137ms。相对原模型 minADE1 更好但 minADE6 略差（0.848 vs 0.808）。

---

## 3. 代码级/许可/审计

1. **无代码/权重可审计**：项目页 HTTP 200，明确 “Code coming soon”，Code 链接 `https://github.com/GlanceDrive/...` 是占位；无 GitHub/HF checkpoint 链接；PDF 内嵌链接为项目页、NVIDIA PhysicalAI-AV、Alpamayo-1.5；**无 repo commit/tree/LICENSE/权重**。
2. **非规划器/非 CARLA**：加速的是已有 frozen VLA（Alpamayo 1.5-10B、Qwen-Drive-1.0），需其权重、代码与自定义 engine；评测仅 PhysicalAI-AV（4 相机 10Hz 历史）、nuReasoning 长尾开环、AlpaSim 闭环模拟器；**无 CARLA 0.9.x/Bench2Drive、无 fixed-rig 6V 1600×900/LiDAR/radar、无 S7 输出接口**。
3. **延迟/部署边界**：实时 AlpaSim 用 RTX PRO 6000 工作站 GPU；Jetson Thor 399ms/step（约 2.5Hz，非 10Hz）；16-bit VLA ~22GiB；依赖 GPU 共享环境；无实车测试；方法仅在两个 VLA 家族/一个模拟器上验证；LLM 使用声明仅辅助写作/代码编辑（不影响方法）。
4. **许可**：论文 arXiv nonexclusive-distrib 1.0，不覆盖代码/权重（未发布）；基础 VLA/FlashDrive/数据集/模拟器条款独立。

---

## 4. 对 S7/S5 的判断

**S7：VLA 推理加速 / 延迟评测 watchlist，不是部署候选/不是新规划器。**
- 可借鉴：① 实时评测协议（推理延迟期间车沿旧计划推进），可用于审视 S7/SafeDriveVLA 延迟预算与离线/实时差异；② Look/Glance/Hold 分层更新与缓存 KV 思路；③ 在给定 frozen VLA 上以小模块/LoRA 自蒸馏加速，无需重训大模型。
- 不可直接用于 S7：无代码/权重、需大 VLA（Alpamayo 1.5-10B/Qwen-Drive-1.0）与工作站 GPU、仅 AlpaSim（非 CARLA）和 4 相机 10Hz 历史、非 fixed-rig 6V、未证明 10Hz 实时或 3090 可行性；**不改变 AlignDrive→SparseDriveV2→HiP-AD 顺序，也不改变 SafeDriveVLA 单前视 fallback 的地位**（仅延迟/加速参考）。
- **S5**：无 work-zone 场景语义、教师或施工区评测证据。

---

## 5. CPU-only 校验

`experiments/ad_models/test_glancedrive_contract.py` 已运行通过（读 snapshot/论文/项目页事实，CPU only，无 CARLA/AlpaSim/GPU/权重）：

```text
OK: GlanceDrive paper/project-page/license/contract check (CPU only).
  arXiv 2612.12009v1 (2026-12-07, 20 pages, cs.RO; arXiv nonexclusive-distrib 1.0; no venue; Honda HRI/Northeastern/Honda)
  project page glancedrive.github.io says Code coming soon; Code link placeholder github.com/GlanceDrive/...; no repo/weights
  Glance encoder 77M + 64 delta tokens, Gaze Policy Look/Glance/Hold, One-Pass Decide 82/56 phrases; frozen Alpamayo1.5-10B/Qwen-Drive-1.0
  open-loop H100 PhysicalAI-AV 1,284->137 ms (9.34x), minADE1 1.784->1.458; nuReasoning NPS 68.55->70.68, 1,615->160 ms (10.10x)
  AlpaSim offline 913 scenes 1,320->294 ms (4.49x) score@fault 1.31->1.52; real-time RTX PRO 6000 dynamic collision 0.081 vs original 0.188
  Jetson Thor 399 ms/timestep (7.8x); 16-bit fits 24GB RTX4090; AlpaSim-only/no CARLA/6V/S5; VLA-latency watchlist
```

事实文件：`repos/ad_models/glancedrive/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.12009v1、20 页、7 作者/三单位、无 venue、paper arXiv nonexclusive-distrib 1.0；
- 项目页 Code coming soon + 占位 GitHub 链接，无公开 repo/代码/权重；
- 方法组件（77M Glance encoder、64 delta tokens、gated attention+LoRA、Gaze Policy、One-Pass Decide、engine）与 PhysicalAI-AV/nuReasoning/AlpaSim 结果、延迟、内存数字；
- 评测范围限制（非 CARLA、4 相机、AlpaSim-only、无 6V/S5）与未实测边界。

### 没证明

- 代码/权重可复现性或集成可行性；Alpamayo 1.5/Qwen-Drive-1.0 权重与 AlpaSim/PhysicalAI-AV 数据可访问性/许可；3090/本机/SafeDriveVLA 适配或延迟；对 S7/S5 的实际收益；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2612.12009>
- <https://glancedrive.github.io>
- <https://arxiv.org/pdf/2612.12009>
- `repos/ad_models/glancedrive/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_glancedrive_contract.py`
