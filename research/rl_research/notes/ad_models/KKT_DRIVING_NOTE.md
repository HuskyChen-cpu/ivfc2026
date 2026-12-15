# KKT-Driving：训练期显式安全监督（DAC/NC/TTC 可微物理代价）+ near-optimal 专家选择；NAVSIM v1 单前视直出 92.26 PDMS（1×3090 缓存特征）；repo 无 LICENSE、无 weights、仅 planner 代码

更新：2026-12-15  
来源：arXiv **2612.22782v1**（2026-12-14，40 页；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue；北航杭州国际创新研究院/清华车辆学院/港城大）、论文 PDF、GitHub `lechenh/KKT-Driving` commit `47369611`（2026-12-15，GitHub license null）README/CACHE/kkt/*.py/train/smoke/results/SHA256SUMS 代码级审计。只读/CPU；**无权重/无数据/未跑 GPU/未下载**。  
结论先行：KKT-Driving（README 标题 KKT-Drive）是训练期**非对称学习**方法：安全约束用**显式可微物理代价**监督（DAC/NC/TTC，KKT 一阶结构启发的边界敏感、远场梯度衰减、有界约束激活；ego 系 41 插值点上的道路 SDF softplus、SAT 碰撞 gap×责任权重、制动/投影 TTC、worst-risk softmax τ=0.1 聚合），进展用**离线预评分专家库的 near-optimal target 选择**（PDMS≥99/100、距最高≤0.25pp 内选 raw mean L1 最小、平局保留 nominal best、无合格则回退 human）；无额外网络参数/推理开销、无 KKT solver 或独立 progress loss。主模型是 **NAVSIM v1 的 Drive-JEPA planner**：2 帧前视 256×512 → 冻结 ViT-L 128 visual tokens + 8 维 ego status → 3 层 encoder/3 层 decoder（hidden256/8 heads/8 queries，8 poses×3@0.5s=4s，sigmoid-L1 attention，末层二阶协方差聚合）；总 **310.12M** 参数，仅 **5.83M planner/head 可训（1.88%）**，冻结视觉/投影/协方差；训练单卡 RTX3090 24GB、batch32 FP32、seed20261202、AdamW 1e-5→1e-6；Stage I human+safety epoch2 **91.3940**；Stage II near-opt+safety epoch3 **92.2628 PDMS**（NC98.4275/DAC98.6168/TTC94.7225/EP89.1174/Comfort99.9259/DDC96.9908，zeros347）。消融：human no/full safety 89.95→91.26（+1.31pp）；near-opt no/full safety 88.48→92.26（+3.78pp），正交互 **+2.47pp CI[1.76,3.24]**，98.75% 净增益来自 zero-score 转换；near-opt δ0.25 92.2628 vs strict δ0 92.0517/random 90.7335/highest-score 92.1650（对 highest-score 差 0.0978 CI[-0.0844,0.2915] 不显著）；softplus penalty 92.26 高于 hinge 91.94/squared 91.40；softmax worst 聚合 92.2628 vs LogSumExp 91.4066；跨架构 Latent TransFuser 3-camera 84.15→88.21（2 epochs/stage）。**代码/仓库审计硬伤**：repo **只有 planner/缓存训练/smoke**（24 blobs/834KB，无 visual encoder/raw images/DriveSTA banks/NAVSIM evaluator）；README 与 SHA256SUMS 列 `weights/{anchor,stage1,full,covariance}.pt` 但 **repo tree 无 weights/**、无 release tag/HF 链接，`smoke.py`/`load_planner` strict=True 开箱即失败；**无 LICENSE 文件（GitHub null）**；`train.py` 硬断言 100,928 scenes/98,795 replacements 无子集模式；需要外部 Drive-JEPA visual cache + physical NPZ cache（map SDF/tracks[41,N]/polygons）+ experts.npz；results JSON 显示缓存 planner 训练 peak VRAM **~3.33GB**、epoch ~507–623s（不等于含视觉预训练）；README 明确 archived NavTest 分数含 exploratory comparisons，不是新 held-out；单前视 NAVSIM v1、无 CARLA/B2D/HUGSIM、无 6V/LiDAR/radar/work-zone/S5。**S7 非可部署模型**：无权重/许可/视觉分支/CARLA agent，且需新物理缓存；只进**训练期安全代价 + near-optimal target 选择（无推理开销、3090 可行）**方法 watchlist；不影响 AlignDrive/SparseDriveV2/HiP-AD 顺序或 S5 教师路线。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **KKT-Inspired Learning for Balancing Safety and Progress in Driving Planners**（repo 名 KKT-Driving/KKT-Drive） |
| arXiv/状态 | **2612.22782v1**（Submitted 2026-12-14T17:47:32Z；40 页；cs.RO）；无 venue/录用声明；无 comments |
| 许可 | paper **arXiv nonexclusive-distrib 1.0**；repo GitHub API license **null**，tree **无 LICENSE**；无 weights license（权重也未发布） |
| 作者/单位 | Lechen Hu, Zhengxian Chen, Maolin Wang, Zhirong Liang, Mingxuan Zhang, Jun Li；Hangzhou International Innovation Institute (Beihang University)、School of Vehicle and Mobility (Tsinghua University)、City University of Hong Kong |
| 代码/仓库 | `https://github.com/lechenh/KKT-Driving`，commit `47369611b6b5e06019e5c92743d011c813117cf9`（2026-12-15 “Update README.md”；创建 2026-12-14），GitHub size 834KB，**24 blobs / 911KB tree bytes**，2 stars/0 forks；代码 `kkt/*.py`（attention/cache/costs/covariance/fused_ttc/planner/projected_ttc/supervision）+ train.py + smoke.py；assets 4 张图/PDF、results 4 JSON、CACHE.md、SHA256SUMS |
| 权重/数据 | **repo 无 weights/ 目录、无 .pt、无数据**；README 要求把 `anchor.pt/stage1.pt/full.pt/covariance.pt` 放 `weights/`，SHA256SUMS 列 4 个 sha256，但无下载链接/Release/HF；未下载/未核；需外部 NAVSIM v1 nuPlan-devkit/Shapely2、Drive-JEPA visual features、DriveSTA expert bank、physical cache |

---

## 2. 方法

- **问题设定**：模仿学习把安全/进展/舒适混在专家轨迹里；安全是约束（只允许可行轨迹空间），进展是在可行域内优化；KKT 一阶结构→安全约束应给显式梯度/状态相关激活，进展可从离线高分轨迹中选兼容的近优目标。
- **安全监督（训练期）**：
  - 三个可微物理代价：**DAC**（道路 SDF 越界 softplus）、**NC**（SAT 有向分离 proxy gap + 车体/目标尺寸 + 前后责任权重 sigmoid((ahead+0.75)/0.5) + initially_collided 屏蔽）、**TTC**（前向闭合速度、`stopping=0.5*closing+closing^2/8`、gap<stopping 风险）；在 8 poses@0.5s 上线性插值成 41 步，含车体 9 个 lattice 点/边中点；
  - KKT 启发梯度原则：boundary sensitivity / far-field gradient decay / bounded constraint activation；调用 `worst(value,dim,temperature=0.1)` 做 softmax 最坏风险聚合（非单调 LogSumExp）；
  - Stage 系数：I=(DAC 0.2752087806, NC 0.1626131668, TTC 0.00093330525)，II=(DAC 0.82562634, NC 0.60, TTC 0.0025)；总损失 `L_IL + λ_DAC E_DAC + λ_NC E_NC + λ_TTC E_TTC`；IL 为按轨迹长度 `1/(5+len)` 加权的 batch 归一化 L1 pose loss（含 heading）。
- **进展/专家选择（Stage II）**：
  - 用预评分候选库（DriveSTA 等）和 fractional PDMS 分数；`select(reference,candidates,scores,original,human)`：分数×100，必须 max≥99，nominal best 必须最高；合格分数≥max(99, best−0.25)；在合格集合选对 reference 预测 raw mean L1 最小的候选；距离平局保留 nominal best；无合格则回退 human；
  - 论文 100,928 NavTrain scenes 中 98,795 有替换目标，2,133 保留 human；不加入独立 progress loss/KKT solver。
- **模型/推理由**：NAVSIM v1 Drive-JEPA 单前视直接规划器；2 帧 256×512 → 预训练 ViT-L（冻结）→128 tokens；+1 ego status token（8 维，linear 到256）；3 层 Transformer encoder+3 层 decoder，hidden 256/8 heads/FFN1024，8 planning queries；每个 pose 输出 (x,y,heading)，heading=tanh*π；0.5s 间隔×8=4s；encoder self-attn/decoder cross-attn 使用 sigmoid-L1 归一化注意力；decoder layer3 cross-attn 加入冻结二阶协方差残差（32 维 value 的 528 上三角统计映射回 32 维）；总参数 **310.12M**（visual encoder 303.885M + visual projection 262k + covariance 135k 冻结；planner+head **5.834M/1.88% 可训**）；推理仅读 frozen visual tokens+ego status，无 safety cache/expert bank/额外参数或开销。
- **训练**：100,928 NavTrain / 2,308 internal val；FP32、batch32、AdamW lr1e-5 cosine→1e-6、wd1e-4、clip1.0、seed20261202、**单张 NVIDIA RTX 3090 24GB**；Stage I 3 epochs（报 epoch2，91.3940）；Stage II cosine horizon 5，主跑 3 epochs（报 epoch3，92.2628）；结果 JSON train_1/2/3：IL 0.3387→0.3157→0.3049，total 0.6111→0.5708→0.5506，peak VRAM 3.327/3.329/3.329GB，epoch 时间 507/623/577s（仅缓存 planner 训练）。
- **代码输入接口**：`Planner.forward(img_feat[B,128,256],status_feature[B,8])→[B,8,3]`；`load_planner(weights="weights",checkpoint="full.pt",device="cpu")` 加载 planner+covariance.pt `strict=True`；`CACHE.md` 要求 visual shards（每512行 tokens/img_feat/status_feature/trajectory）、physical index.jsonl+NPZ（ego_vehicle,sdf_cm,sdf_grid,tracks[41,N,5+],track_valid,track_dims,initially_collided,poly_bytes/offsets/layer/ids）、experts.npz（tokens+trajectory[98795,8,3]）；`train.py` 硬断言 len(ds)==100928，stage2 targets==98795；无 raw image 管线/NAVSIM evaluator。

---

## 3. 结果（论文报告，未复现）

| 项 | 结果 |
|---|---|
| NAVSIM v1 NavTest 主结果（12,146 scenes，1C 无 scorer） | **PDMS 92.2628**；NC 98.4275、DAC 98.6168、TTC 94.7225、EP 89.1174、Comfort 99.9259、DDC 96.9908；zeros 347、below50 370、below80 844、recovered 109、new_zero 62；Stage I ckpt 91.3940、anchor 90.4278 |
| Table 1 对比 | Ours 92.3（1C/direct/no scorer）vs Drive-JEPA Direct 89.0；Ours safety-only 91.4；SparseDriveV2 92.0（3C+scorer）、DiffusionDriveV2 91.2（3C+L+scorer）、DiffusionDrive 88.1 |
| Table 2 专家×安全消融（NC/DAC/TTC/EP/PDMS/zeros） | human no safety 99.06/97.22/96.30/83.64/89.95/437 → human full 99.04/98.86/96.14/84.71/**91.26**/244；near-opt no safety 97.85/94.76/92.85/87.28/88.48/873 → full **98.43/98.62/94.72/89.12/92.26/347**；安全增益 1.31→3.78pp，正交互 2.47pp CI[1.76,3.24]，98.75% 来自 zero-score transitions |
| 专家选择（Table4） | near-opt δ=0.25 **92.2628**（347 zeros）；strict δ=0 92.0517（382）；random near-opt 90.7335（623）；highest-score 92.1650（364）；δ=0.25 比 strict +0.2111；对 highest-score 差 0.0978 CI[-0.0844,0.2915] 不显著；98,795 scenes 上初始模仿差异降 20.16%，平均 quality gap 0.0802 PDMS |
| 惩罚/聚合消融 | penalty：hinge 91.94、squared hinge 91.40、exponential 92.12、gradient desaturation 92.06、localized boost 91.23、ours softplus **92.26**；聚合 softmax worst 92.2628/347 vs LogSumExp 91.4066/468（+0.8561 CI[0.5674,1.1934]） |
| 跨架构（Table10，3-camera LTF，2 epochs/stage） | official 84.15（1110 zeros）→ IL 84.78（1047）→ Stage I 87.31（708）→ full **88.21**（766）；注意主表是单前视 Drive-JEPA 1C，配置/训练不同 |
| 成本/数据 | 单 RTX3090 24GB；缓存 planner peak VRAM ~3.33GB，epoch ~507–623s（results JSON，100,928 scenes）；无推理额外参数/开销 |

---

## 4. 代码级/仓库/许可/审计

1. **权重缺失与文档矛盾**：README 有 Checkpoints 表（anchor.pt 90.4278 / stage1.pt 91.3940 / full.pt 92.2628 / covariance.pt frozen）与 "Place all four in weights/"、SHA256SUMS 给出 4 个 sha256，但 git tree **无 weights/ 目录、无任何 .pt**，也没有 release tags/HF 链接；`smoke.py` 和 `load_planner` 直接 `torch.load(Path(weights)/name)` strict=True → 当前仓库**开箱无法运行/复现**。`SHA256SUMS` 覆盖的 "released files" 未实际发布或需要外部获取，未核。
2. **无 LICENSE**：GitHub API license null、tree 无 LICENSE；代码/权重不可再分发/复用（论文仅 arXiv nonexclusive）；与 S7/S5 提交资产不兼容。
3. **代码范围有限**：只发 planner（attention/covariance）、safety cost、缓存 reader、supervision/selection、train/smoke；不含 Drive-JEPA 视觉编码器/preprocess、DriveSTA 专家 bank/评分、raw scenes、NAVSIM/nuPlan evaluator。`CACHE.md` 字段繁多且 `train.py` 硬断言完整 split（100,928/98,795）无子集模式；`physical` NPZ 需要未来 41 帧 tracks/map SDF/polygon WKB 等训练期特权几何缓存。
4. **代码行为核对**：`planner.py` 仅读取 weights（strict）+ covariance，输出 8×3 heading tanhπ；`costs.py` 的 DAC/NC/TTC 仅在训练目标调用，推理 forward 只吃 img_feat+status；`supervision.select` 使用 fractional PDMS*100（≥99、0.25pp、raw mean L1 全3维含heading、平局保留、fallback human）；`train.py` 保存时去掉 covariance keys（冻结），加载 anchor/stage1 时带 covariance；`objective` IL 长度权重 batch 归一化。无 inference-time 未来泄漏。
5. **评估/数据 caveat**：README 明说 "Historical model development included exploratory NavTest comparisons. These are archived scores, not a new held-out evaluation."；paper 主结果 12,146 scenes 是历史模型选择后的归档；跨架构 LTF 表用官方 3-camera checkpoint、每 stage 2 epochs（与主表单前视 Drive-JEPA 1C、Stage I 3/Stage II 3 不同）；结果 JSON `train_*` 是缓存 planner 训练（非端到端视觉训练），不能外推 3090 全栈训练成本。
6. **依赖/许可/范围**：requirements 仅 `torch==2.7.0`, `numpy>=1.24`（planner 代码轻量），但复现需外部 NAVSIM v1/nuPlan/Shapely2/Drive-JEPA/DriveSTA 缓存与数据原许可；无 CARLA/B2D/Fail2Drive/HUGSIM，无 6V/fixed-rig/LiDAR/radar/work-zone；本地无 GPU/权重/数据运行（未实测）。

---

## 5. 对 S7/S5 的判断

**S7：训练方法 watchlist，不是可部署模型。**

- 模型是 NAVSIM v1 单前视 2 帧 256×512 + ego status8，冻结 ViT-L 特征 + 5.83M planner；无 6V fixed-rig 适配、无 LiDAR/radar、无 CARLA/B2D agent/权重；无 LICENSE；
- 代码缺失权重/视觉分支/专家库/数据/评测，不能本地复现 92.26；
- **可借鉴**：① 训练期显式可微安全代价 DAC/NC/TTC（用缓存地图 SDF/目标框/未来 track，不增加推理参数/时延）；② near-optimal 专家目标选择（PDMS≥99 窗口 0.25pp 内最小化初始模仿偏差，避免最高分专家难学），与安全监督有正交互；③ softplus/状态相关聚合等 penalty 梯度设计；④ 结果 JSON 显示缓存 planner 训练 ~3.3GB 显存/单 3090，说明若已将 S7/S5 特征缓存化，训练成本可能可控——但需新写 S7/S5 physical cache 与验证，不能直接部署，也不替代 AlignDrive/SparseDriveV2/HiP-AD。
- 不改变 S7 6V 顺序；S5 教师路线不变。

**S5：无 S5/work-zone 证据。**

- 未在 CARLA 施工区/LEAD/CaRL 上评测，无 `ConstructionObstacle`/work-zone 语义；其安全损失（DAC/NC/TTC）可作为 S5 轨迹微调/教师学生训练的潜在正则参考，但不是 S5 教师/控制模型，不进入 S5 主线。

---

## 6. CPU-only 校验

`test_kkt_driving_contract.py` 已运行通过（读 snapshot/论文事实 + 源码/结果 JSON，CPU only，无 torch/权重/GPU/CARLA）：

```text
OK: KKT-Driving paper/repo/license/contract check (CPU only).
  arXiv 2612.22782v1 (2026-12-14, 40 pages, arXiv nonexclusive, no venue; Beihang/Tsinghua/CityU HK)
  Training-time DAC/NC/TTC safety costs + near-optimal expert selection; Drive-JEPA 1C planner 310.12M total/5.83M trainable
  NAVSIM v1 NavTest PDMS 92.2628 (NC98.43/DAC98.62/TTC94.72/EP89.12), Stage I 91.3940; 1x RTX3090 cached peak~3.33GB
  Repo 24 blobs/834KB, no LICENSE, no weights/ files (README+SHA list absent weights), planner-only cache code; watchlist
```

事实文件：`repos/ad_models/kkt_driving/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.22782v1（2026-12-14，40 页，cs.RO，arXiv nonexclusive，无 venue，北航杭州国际创新研究院/清华车辆学院/港城大）；
- repo `lechenh/KKT-Driving` commit `47369611`（2026-12-15，834KB，24 blobs，2 stars/0 forks，GitHub license null，无 LICENSE）；
- 方法：DAC/NC/TTC 可微安全损失 + near-optimal 专家选择 + 长度加权 IL；Drive-JEPA NAVSIM v1 单前视 2 帧 256×512/128 tokens + status8，310.12M 总/5.83M 可训；无额外推理参数/开销；
- 结果/消融：92.2628 PDMS、Stage I 91.3940、success/zero 分析、专家×安全正交互、near-opt δ0.25、penalty/聚合/LTF 跨架构、results JSON 训练/显存；
- 代码审计：无 weights 文件（README/SHA 列出）、无 LICENSE、只发 planner/缓存训练/smoke、CACHE 字段与硬断言、select/load 行为、archived NavTest caveat；未下载/未跑 GPU/CARLA；标记未实测。

### 没证明

- 权重存在性/许可/可访问性；92.2628 数值/完整 visual pipeline/缓存数据本地复现；全栈 GPU 训练成本/时延；
- 对 S7 6V/固定 rig、CARLA/B2D 闭环、S5 work-zone 的可迁移性/安全性（无实验）。

---

## 8. 参考

- <https://arxiv.org/abs/2612.22782>
- <https://github.com/lechenh/KKT-Driving>（commit `47369611`）
- `repos/ad_models/kkt_driving/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_kkt_driving_contract.py`
