# DriveSurgeon：LLM Agent 用权重空间编辑修复冻结驾驶策略（CARLA cut-in 25.0%→83.3%，MetaDrive drift 21.0%→42.9%）；项目页有 GitHub/HF 链接但未核、非 S7 部署/无 S5

更新：2026-12-15  
来源：arXiv **2612.16385v1**（2026-12-10，8 页；cs.RO；paper **arXiv nonexclusive-distrib 1.0**；无 venue）、论文 PDF、项目页 `lzrbit.github.io/DriveSurgeon/` 审计。项目页/PDF 链接 GitHub `lzrbit/DriveSurgeon` 与 HF dataset `lzrbit/DriveSurgeon`，但本轮 GitHub clone 超时，**repo commit/tree/LICENSE/权重内容未核**；**无本地 CARLA/GPU/LLM API 运行**。  
结论先行：DriveSurgeon 把 **weight-space programming（WSP）** 用于端到端驾驶策略修复：冻结策略 πθ 在特定 failure class 失败时，**不改代码/不做梯度微调、不需要失败场景专家动作**，让沙箱内的 LLM coding agent 读取可编辑权重 θ_e、记录中间特征 R 和 rollouts 结果，**闭式写出少量权重修改 Δ**，只通过沙箱外 broker 发出 `regress/replay/rollout` 请求（预算 30 requests、每次 ≤20 routes，hash-chained ledger）；候选只有在**隐藏普通帧回归测试**（位置/速度/制动翻转 TV 阈值）和**20 条普通练习路线 retention 门控**（最多 1 条失败）通过后才能替换原权重，否则保留原策略。**CARLA 0.9.15 + Bench2Drive leaderboard**、vision-only **TransFuser v6（69M params）**、cut-in-and-brake 失败类：主 session 编辑 **265/69M 权重**（把一个从未激活的 hidden unit 变成 cut-in detector 并接到刹车），在未驶过的 Town05/Town10HD 的 12 条 held-out cut-in 路线上 strict success **3/12（25.0%）→10/12（83.3%）pass1、9/12（75.0%）pass2**（7 fixed/0 broken，p=0.016；CARLA DS 66.0→93.3，碰撞 9/12→2/12），141 条 held-out 普通路线 **132/141（93.6%）**、DS 96.2、6/141 blocked、median route-time ratio 1.00，无 reproducible regression；仅练失败场景的 WSP baseline 在普通路线上 **27.7%** 停住。**MetaDrive localization drift** 18 sessions/2 policies：带 retention 5 sessions drifted success **21.0%→42.9%**、clean **98.8%**；无 retention drift 56.0% 但 clean 68.9%。**审计/边界**：项目页链接 GitHub/HF 数据集但未验证，外部 LLM editor API（gpt-6-astra 主、gpt-6.1-sol 便宜版）与 sandbox/broker/CARLA rollouts 必需；主 CARLA session **3.1h**（12 requests/86 route runs/20.4M input tokens mostly cached/105k output tokens），其他 CARLA sessions **3.9–6.6h**，MetaDrive 0.5–1h；**仅一个 failure class（CARLA cut-in-and-brake + MetaDrive drift）、两个模拟器、session 数少；非 S7 fixed-rig 6V/LiDAR/radar、无 work-zone/S5、非 S7 部署候选**；仅**策略修复/retention watchlist**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveSurgeon: LLM Agents Repair Autonomous Driving Policies by Weight Space Editing** |
| arXiv/状态 | **2612.16385v1**（2026-12-10；8 页；cs.RO）；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明 |
| 作者/单位 | Zirui Li, Zhiqi Mao, Dongming Wu, Qihang Huang, Zhan Chen, Zhidong Wang, Zitong Shan, Ziwei Liu, Chen Lv†；南洋理工大学机械与宇航工程学院（新加坡）/香港中文大学 MMLab/MMLab@NTU |
| 项目/代码/数据 | project page `https://lzrbit.github.io/DriveSurgeon/` 链接 GitHub `https://github.com/lzrbit/DriveSurgeon` 和 HF dataset `https://huggingface.co/datasets/lzrbit/DriveSurgeon`；**本轮 repo clone/commit/tree/LICENSE 与 HF 数据内容未验证**（网络超时）；无本地运行 |
| 许可 | 论文 arXiv nonexclusive-distrib 1.0；repo LICENSE 未核；外部 LLM API（gpt-6-astra/gpt-6.1-sol）、CARLA/Bench2Drive/Fail2Drive/MetaDrive 等上游条款独立 |

---

## 2. 方法/实验/结果/成本

- **WSP 闭环**：LLM coding agent 在 sandbox 内（无网络）读取 θ_e、features R、rollout 结果 y_1:k，诊断失败并闭式写候选 edit Δ（NumPy/SciPy，无梯度/无 backprop）；通过 broker 请求 `regress/replay/rollout`（预算 **30 requests、每次 ≤20 routes**；ledger hash-chain 审计）；回归测试在隐藏普通帧 X 上约束 route-point TV≤0.3、Q99 position≤1m、speed≤2m/s、brake flips≤2%；submission gate 要求 20 条普通练习路线 retention 最多 1 失败，否则保留 θ。
- **CARLA 设置**：CARLA **0.9.15** + Bench2Drive leaderboard；**vision-only TransFuser v6**（69M params，6 层 transformer decoder，10 route points + 8 speed classes，Bench2Drive 91.6 DS）；failure class **cut-in-and-brake**。练习 14 条 cut-in routes（13 Town04, 1 Town03；原策略过 5）+ 20 条普通 routes（Town01/Town03/Town04，全过）；held-out 12 条 cut-in routes（Town05/Town10HD，原策略过 3）+ 141 条普通 routes（六 towns）。可编辑窄范围 8 tensors **69,130** 参数；宽范围加最后 decoder FFN block 12 tensors **1,120,010** 参数；主 session 只改 **265** 权重（speed head 的 hidden unit 5，原从未激活→cut-in detector）。
- **CARLA 结果（论文，未复现）**：
  - 12 held-out cut-in：原 **3/12（25.0%）** → DriveSurgeon **10/12（83.3%）pass1 / 9/12（75.0%）pass2**；**7 fixed / 0 broken p=0.016**；两 pass 合计 19/24 vs 6/24；DS **66.0→93.3**、collisions **9/12→2/12**；
  - 141 普通 routes：**132/141（93.6%）**、DS **96.2**、blocked 6/141、median route-time ratio 1.00；rerun 5 条原策略可过但 edit 失败再次=0；
  - 对照：random search 2/12；WSP scenario-only 6/12 cut-in、100/141 ordinary（DS 88.4、blocked 39/141，27.7% stalled）；cheaper editor gpt-6.1-sol 改 473,609 权重 → 7/12 cut-in、134/141 ordinary（DS 81.3/98.0）；paper 称某 edit 在 Fail2Drive hard-brake routes 过 7/10 vs targeted edit 4；
- **MetaDrive drift（论文，未复现）**：18 sessions、2 个策略、300 paired test episodes；original drift/clean 21.0%/100；DriveSurgeon with retention（5 sessions）**42.9%/98.8%**；WSP no retention（7 sessions）56.0%/68.9%；random edits 11.3%/63%；fine-tuning 10/50/400 labels drift 54/72/65%、clean 62/84/75%；所有 18 sessions 对 drift 相对被编辑策略显著提升（exact McNemar p≲1e-6）；practice success 预测 test r=0.91/0.92。
- **成本/依赖**：无 network training；主 CARLA session **3.1h**、12 requests、86 route runs、20.4M input tokens（mostly cached）、105k output tokens；其余 CARLA sessions **3.9–6.6h**；MetaDrive **0.5–1h**；editor **gpt-6-astra**（主）/ **gpt-6.1-sol**（cheap）；broker/rollout 在独立 GPU server，LLM sandbox；需要外部 API、CARLA 和多次闭环 rollout。

---

## 3. 代码级/许可/审计

1. **项目页与仓库链接**：`lzrbit.github.io/DriveSurgeon/` 明确链接 GitHub `lzrbit/DriveSurgeon` 与 HF dataset `lzrbit/DriveSurgeon`；PDF 首页图标也嵌入这些链路；项目页仍写 “Paper soon Code Data”（stale）；本轮 GitHub clone/ls-remote 超时，**commit/tree/LICENSE/数据大小/权重内容未核**，无本地代码审计。
2. **外部依赖/权限**：方法本身依赖外部 LLM editor（gpt-6-astra/gpt-6.1-sol）和 broker/rollout 服务；论文未发布模型权重（只修复既有 TFv6 policy 权重）；CARLA 0.9.15 Bench2Drive/Fail2Drive/MetaDrive 数据/代码条款独立；论文许可不覆盖外部 API/模型。
3. **任务范围**：仅一个 failure class cut-in-and-brake（CARLA）+ localization drift（MetaDrive）；CARLA policy 是 vision-only TransFuser v6，不是 S7 fixed-rig 6V/LiDAR/radar；无 S5 work-zone/LEAD `ActiveScenario`/`InvadingTurn`/`ConstructionObstacle`；无 S7 6V 部署或 CARLA 0.9.16/B2D 0.0.4 整合证据。
4. **限制（论文）**：one failure class, two simulators, small number of sessions；LLM output varies；闭环 rollout 需小时级；pretrained/actual commit 未核；未实测。

---

## 4. 对 S7/S5 的判断

**S7：策略修复/retention-gating watchlist，不是部署候选。**
- 可借鉴：失败类 post-hoc 修复而非重训；少量闭式权重修改 + 可解释 intermediate features/weight inspection；闭环 practice + regression + retention gate + hash-chained ledger 的审计式修复协议；
- 不可直接用于 S7：依赖外部 LLM API 和数小时 CARLA rollout；仅在 vision-only TransFuser v6/旧 CARLA路线 + MetaDrive 上验证，非 fixed-rig 6V/20Hz；无权重/S7 接口；不改变 AlignDrive→SparseDriveV2→HiP-AD 顺序和 SafeDriveVLA fallback。
- **S5**：无 S5 work-zone/场景语义/教师证据；cut-in-and-brake 与 Fail2Drive hard-brake 不是 S5 施工区。

---

## 5. CPU-only 校验

`experiments/ad_models/test_drivesurgeon_contract.py` 已运行通过（读 snapshot/论文/项目页事实，CPU only，无 CARLA/GPU/LLM API/权重）：

```text
OK: DriveSurgeon paper/project-page/license/contract check (CPU only).
  arXiv 2612.16385v1 (2026-12-10, 8 pages, arXiv nonexclusive-distrib 1.0, no venue; NTU/CUHK)
  project page links GitHub lzrbit/DriveSurgeon + HF dataset lzrbit/DriveSurgeon; repo/HF unverified (clone timeout)
  WSP: sandbox LLM editor -> closed-form weight edits, budget 30 requests, broker/ledger + regression + retention gate
  CARLA 0.9.15 B2D TFv6 69M params; 265 weights edited; cut-in 3/12 -> 10/12 (83.3%) pass1 / 9/12 pass2; DS 66.0 -> 93.3
  ordinary 132/141 (93.6%) DS 96.2; MetaDrive drift 21.0 -> 42.9 with retention (clean 98.8); main session 3.1h/12 req/20.4M tokens
  single failure class/two simulators/small sessions; no S7 6V/S5; policy-repair watchlist
```

事实文件：`repos/ad_models/drivesurgeon/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.16385v1、8 页、9 作者/单位、无 venue、paper arXiv nonexclusive-distrib 1.0；
- 项目页/PDF 链接 GitHub `lzrbit/DriveSurgeon` 与 HF `lzrbit/DriveSurgeon`，但 repo commit/tree/LICENSE/HF 内容未核；
- WSP 方法/实验/成本数字（265/69M 权重、CARLA cut-in 25%→83.3%、ordinary 132/141、MetaDrive drift 42.9%/clean 98.8%、3.1–6.6h/session、gpt-6 模型）；
- 无 fixed-rig 6V/S5 证据、任务范围限制与未实测边界。

### 没证明

- GitHub repo/ LICENSE/HF 数据集/权重实际内容与可复现性；外部 LLM API 可用性/版本/成本；本地 CARLA/MetaDrive/3090 运行；对 S7 6V 或 S5 施工区的实际修复效果。

---

## 7. 参考

- <https://arxiv.org/abs/2612.16385>
- <https://lzrbit.github.io/DriveSurgeon/>
- <https://github.com/lzrbit/DriveSurgeon>（项目页链接；未核）
- <https://huggingface.co/datasets/lzrbit/DriveSurgeon>（项目页链接；未核）
- `repos/ad_models/drivesurgeon/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_drivesurgeon_contract.py`
