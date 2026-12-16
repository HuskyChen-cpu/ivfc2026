# Multi-Evidence Attention：面向自动驾驶规划器的多证据注意力（北京航空航天大学杭州国际创新研究院/清华车辆与运载学院/香港城大/国科大；Sigmoid-L1 归一化注意力替代 softmax 竞争 + 解码器单层全协方差二阶证据聚合；Drive-JEPA 前视直出 planner 在 NAVSIM PDMS 90.5 / Navhard EPDMS 33.5；arXiv nonexclusive；paper-only 无代码/权重；planner-attention/architecture watchlist）

更新：2026-12-16  
来源：arXiv **2612.07348v2**（v2 2026-12-15 / v1 2026-12-04；cs.RO 主类 + cs.CV；无 comments/journal reference；HTML 全文 **14 编号表/7 图**；PDF v2 1,227KB / v1 8,087KB 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**；无 venue/journal ref）；作者 Lechen Hu、Zhengxian Chen、Maolin Wang、Yuhang Cheng、Zhirong Liang、Chaosheng Huang、Mingxuan Zhang、Jun Li（北京航空航天大学杭州国际创新研究院；清华大学车辆与运载学院；香港城市大学；中国科学院大学）；**paper-only**，abs/HTML 无 repo/project/code/checkpoints/data URL；GitHub 精确标题检索 **0**（2026-12-16）；snapshot 仅 4 元数据文件；无本地 GPU/NAVSIM/Navhard/Drive-JEPA/CARLA 运行（**未实测**）。  
结论先行：论文把自动驾驶规划视为**多证据决策**，指出各交通因素的重要性由状态相关安全约束决定，未必与学习到的注意力显著性一致。通过分析，作者认为 softmax 的指数竞争会导致有限训练下学习动态不均衡，在**次主导但安全关键的证据**上残留较大拟合误差；在安全边界附近，这些误差会不成比例地影响规划。方法 **Multi-Evidence Attention (MEA)** 有两点：① **归一化 sigmoid 注意力** `a_i(L)=σ(z_i)^L / Σ_j σ(z_j)^L`（`L=1.00` 最优），在规划 encoder 与 decoder 中替代 softmax，放松指数竞争并保留排序；② **二阶证据聚合**：把证据值的加权协方差（全协方差投影，零初始化，仅加在一个 decoder attention layer）纳入注意力聚合，捕获一阶统计量之外的结构。训练：基于 **Drive-JEPA** 直出规划架构，输入仅前视视觉观测；Stage1 由预训练 Drive-JEPA planner（epoch12）初始化，冻结视觉 backbone，训练规划 Transformer+预测头（Adam lr1e-4/min1e-6 cosine Tmax15，15 epochs，batch64，wd0，clip1.0，BF16，seed0）；Stage2 冻结原 planner，仅训练零初始化的 covariance projection（AdamW lr5e-3/min5e-5，5% linear warmup+cosine，15 epochs，batch256，wd1e-4，clip1.0，BF16 mixed+FP32 covariance，seeds130363/71839/155921）；单卡 NVIDIA RTX PRO 6000 Blackwell Server Edition。结果（论文 HTML，未实测）：**Table1 NAVSIM navtest** MEA NC99.1/DAC97.7/TTC96.4/Comfort100/EP84.1/**PDMS90.5**（前视视觉输入；三seed 二阶聚合 90.45±0.01）vs Drive-JEPA reproduction 89.2、PerceptDrive 90.4、DriveLaW 89.1、Drive-JEPA direct 89.0、DriveVLA-W0 88.4、Epona 86.2、LAW 84.6、TransFuser 84.0；**Table2 Navhard** EPDMS **33.5** vs Drive-JEPA reproduction 31.7、Epona 31.6、DriveLaW 30.6、LTF+SimScale 30.3、LTF 23.4（+1.8）；**Table3 组件** baseline 89.2/31.7 → +Sigmoid-L1 90.3/32.7 → +covariance **90.5/33.5**；**Table4 幂次 L** softmax 89.2、L=.25 89.5、L=.50 90.2、L=.75 90.1、**L=1.00 90.3**；**Table5 位置** none 89.2、decoder-only 90.2、encoder+decoder **90.3**；**Table6 线性轨迹探针** ranks1–5 0.839→0.816（2.7%）、6–32 0.858→0.829（3.4%）、33–129 0.851→0.808（5.1%）；机制分析：零分/低分场景 +43.0/+9.4 PDMS，7.2% 场景贡献 ~2.1 PDMS 超过其余场景 1.1 损失；挽回 243 个零分场景但新增 117 个失败，零分场景 520→394（−24.2%）；Table8 风险 token 干预：高分 ranks1–5 抑制 ΔPDMS −11.9 vs control −1.6，低分 ranks6–32 风险 +1.8 vs control +1.5（证据超出 top ranks 仍决策相关）。审计/边界/局限：**paper-only** 无公开 repo/project/代码/权重/数据；`test_multi_evidence_attention_contract.py` 通过；paper arXiv nonexclusive-distrib 1.0；外部 Drive-JEPA/NAVSIM/Navhard/DriveVLA-W0/PerceptDrive/Epona/DriveLaW/Softmax/attention 文献条款独立；结论明确将扩展到其他传感配置与 proposal-based planning 作为未来工作；仅在 Drive-JEPA 前视（front-view only）planner 上评测 NAVSIM navtest/Navhard，无 CARLA 闭环/B2D/S7 fixed-rig 6V+LiDAR/5radar/S5 work-zone/LEAD；无真实车辆/延迟/运行时报告；理论为有限训练分析；无本地 GPU/数据运行。**S7/S5：planner-attention/architecture watchlist**（可借鉴：Sigmoid-L1 归一化避免 softmax 指数竞争、降低次主导安全关键证据的拟合误差；单 decoder 层零初始化协方差聚合；风险 token 干预/线性探针诊断；**不是** S7 6V 部署候选或 S5 教师，不改 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA 单前视 fallback 或 S5 LEAD/CaRL 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Multi-Evidence Attention for Autonomous Driving Planners** |
| arXiv/状态 | **2612.07348v2**（v2 2026-12-15 / v1 2026-12-04；cs.RO 主类 + cs.CV；无 comments/journal ref；HTML 14 编号表/7 图；PDF v2 1,227KB / v1 8,087KB 未下载、页数未本地核验；paper arXiv nonexclusive-distrib 1.0） |
| 作者/单位 | Lechen Hu、Zhengxian Chen、Maolin Wang、Yuhang Cheng、Zhirong Liang、Chaosheng Huang、Mingxuan Zhang、Jun Li（北京航空航天大学杭州国际创新研究院；清华大学车辆与运载学院；香港城市大学；中国科学院大学） |
| 代码/数据 | **paper-only** 无 repo/project/code/weights/checkpoints/data；GitHub 精确标题检索 0；snapshot 4 元数据文件；无本地 GPU/NAVSIM/Navhard/Drive-JEPA/CARLA |
| 方法/评测 | Drive-JEPA 直出 planner（仅前视视觉）；Sigmoid-L1 归一化注意力（encoder+decoder）+ 单 decoder 层零初始化全协方差二阶聚合；两阶段训练（Stage1 planner/frozen backbone；Stage2 covariance only）；NAVSIM navtest PDMS + Navhard EPDMS；线性探针/风险 token 干预/场景切片 |

---

## 2. 方法/结果（论文 HTML，未实测）

- **方法**：见上（多证据决策视角；Sigmoid-L1 归一化替代 softmax；加权协方差聚合；Stage1/Stage2 训练配置）。
- **关键结果**：

| 结果（未实测） | 数值/内容 | 说明 |
|---|---|---|
| Table1 NAVSIM navtest | MEA **NC99.1/DAC97.7/TTC96.4/Comfort100/EP84.1/PDMS90.5** vs Drive-JEPA reproduction 89.2/PerceptDrive 90.4/DriveLaW 89.1/Drive-JEPA direct 89.0/DriveVLA-W0 88.4/Epona 86.2 | 前视视觉输入；3 seed 90.45±0.01 |
| Table2 Navhard | MEA **EPDMS33.5** vs Drive-JEPA reproduction 31.7/Epona 31.6/DriveLaW 30.6/LTF+SimScale 30.3/LTF 23.4 | +1.8 over reproduced baseline |
| Table3/4/5 消融 | baseline 89.2/31.7 → +Sigmoid-L1 90.3/32.7 → +covariance 90.5/33.5；L=.25/.50/.75/1.00 89.5/90.2/90.1/90.3 vs softmax 89.2；none 89.2/decoder-only 90.2/encoder+decoder 90.3 | 两组件互补；L=1 最优 |
| Table6/8 机制 | 探针 ranks1–5 .839/.816(2.7%)、6–32 .858/.829(3.4%)、33–129 .851/.808(5.1%)；零/低分场景 +43.0/+9.4 PDMS（7.2% 场景 ~2.1 PDMS）；挽回243/新增117，零分520→394(−24.2%)；低分 risk 干预 +1.8 vs +1.5 | 证据超出 top ranks 决策相关 |
| 局限/许可 | 仅前视 Drive-JEPA、NAVSIM/Navhard；其他传感配置/proposal-based planning 未来工作；无 CARLA/B2D/fixed-rig6V/S5/LEAD；无真实车辆/延迟；no code/weights/data；arXiv nonexclusive | 未实测 |

---

## 3. 代码级审计/许可/边界

1. **可用性/许可**：**paper-only**，abs/HTML 无公开 repo/project/code/checkpoints/data URL；GitHub 精确标题检索 0；无根 LICENSE 可核；paper **arXiv nonexclusive-distrib 1.0**；外部 Drive-JEPA/NAVSIM/Navhard/DriveVLA-W0/PerceptDrive/Epona/DriveLaW 等条款独立；snapshot 4 元数据文件；`test_multi_evidence_attention_contract.py` 通过；无本地 GPU/数据/CARLA。
2. **代码级边界**：无源码/配置/权重，无法 AST/执行/复现；Drive-JEPA 初始化权重、NAVSIM/Navhard 数据与所有 Table1–8 结果均论文 HTML 报告。
3. **边界**：planner-internal attention 改动（非新 planner/环境）；仅前视 NAVSIM/navhard；非 CARLA0.9.16/B2D0.0.4/fixed-rig 6V+LiDAR/5radar/S5 work-zone/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：planner-attention/architecture watchlist，不是部署候选/教师。**
- 可借鉴：① Sigmoid-L1 归一化注意力 `σ(z)^L/Σσ(z)^L`（L=1）放松 softmax 指数竞争、保留排序，并观察到对**次主导安全关键证据**更大的学习收益；② 在单 decoder attention 层零初始化加入加权协方差/全协方差投影，冻结原 planner 单独训练，低侵入地补充二阶统计量；③ 用线性探针/风险 token 干预/零分场景切片解释安全关键失败减少（520→394，−24.2%）；④ 两阶段训练（先 planner 后二阶投影）可作为 S7 部署模型后训练参考。
- 不可直接用于 S7/S5：无代码/权重/数据；仅前视 Drive-JEPA 在 NAVSIM/navhard 上评测，非 CARLA 闭环/B2D/6V+LiDAR/5radar/S5 work-zone；其他传感配置与 proposal-based planning 尚未验证；无运行时/延迟/真车；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线。

---

## 5. CPU-only 校验

`experiments/ad_models/test_multi_evidence_attention_contract.py` 已运行通过（CPU-only 读 snapshot/论文 HTML 元数据，无代码/权重/数据/GPU/CARLA）：

```text
OK: Multi-Evidence Attention paper/HTML metadata/license contract check (CPU only).
  arXiv 2612.07348v2 (v2 2026-12-15/v1 2026-12-04, cs.RO primary + cs.CV, no comments/journal ref; HTML 14 numbered tables/7 figures; PDF v2 1,227KB/v1 8,087KB not downloaded; paper arXiv nonexclusive-distrib 1.0; Beihang Hangzhou International Innovation Institute/Tsinghua/CityU HK/UCAS; 8 authors)
  paper-only: no repo/project/code/weights/checkpoints/data found; GitHub exact-title search 0; snapshot 4 metadata files; no GPU/NAVSIM/Navhard/Drive-JEPA/CARLA
  method: planner-internal Multi-Evidence Attention for Drive-JEPA direct planner (front-view observations only): Sigmoid-L1 normalized attention a_i(L)=sigma(z_i)^L/sum_j sigma(z_j)^L with L=1.00 in planning encoder+decoder (relaxes softmax exponential competition, reduces residual errors in subdominant safety-critical evidence); second-order weighted covariance/full covariance projection in one decoder attention layer (zero-initialized, frozen original planner); Stage1 Drive-JEPA epoch12 init/frozen visual backbone/trainable planning Transformer+head; Stage2 covariance projection only with FP32 covariance/BF16
  results (paper HTML, 未实测): Table1 NAVSIM navtest NC99.1/DAC97.7/TTC96.4/Comfort100/EP84.1/PDMS90.5 vs Drive-JEPA reproduction 89.2/PerceptDrive 90.4/DriveLaW 89.1/Drive-JEPA direct 89.0/DriveVLA-W0 88.4/Epona 86.2; 3-seed 90.45+/-0.01; Table2 Navhard EPDMS33.5 vs Drive-JEPA reproduction 31.7/Epona 31.6/DriveLaW 30.6/LTF+SimScale 30.3/LTF 23.4 (+1.8); Table3 89.2/31.7 -> +Sigmoid-L1 90.3/32.7 -> +covariance 90.5/33.5; Table4 L=.25/.50/.75/1.00 PDMS89.5/90.2/90.1/90.3 vs softmax89.2; Table5 decoder-only90.2/encoder+decoder90.3; Table6 linear probes ranks1-5 .839/.816/2.7%, 6-32 .858/.829/3.4%, 33-129 .851/.808/5.1%; zero/low-score scenes +43.0/+9.4 PDMS, 7.2% scenes ~2.1 PDMS outweigh 1.1 loss, recover243 zero-score but add117, 520->394 (-24.2%); rank6-32 risk intervention +1.8 vs control+1.5
  caveats: other sensing configurations and proposal-based planners are future work; front-view NAVSIM/navhard only, no CARLA0.9.16/B2D/fixed-rig6V+S5; finite-training theory/probes; no code/weights/data; planner-attention/architecture watchlist; not S7/S5; 未实测
```

事实文件：`repos/ad_models/multi_evidence_attention/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.07348v2（v2 2026-12-15/v1 2026-12-04）、cs.RO/cs.CV、无 comments/journal ref、HTML 14 编号表/7 图、PDF 未下载、paper arXiv nonexclusive-distrib 1.0、作者/单位；
- paper-only 无 repo/project/code/weights/checkpoints/data，GitHub 精确标题检索 0；
- 方法（Sigmoid-L1 归一化注意力 + 解码器单层零初始化全协方差二阶聚合、两阶段训练）、Table1–8/机制结果与局限；未实测。

### 没证明

- Drive-JEPA/NAVSIM/navhard 运行、权重/数据复现、Table1–8 数值复现；非前视/多传感配置、CARLA/B2D/fixed-rig6V/S5 迁移；运行时/延迟/真车。**未实测**。
