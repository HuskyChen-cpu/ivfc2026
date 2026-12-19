# FlowGuide（arXiv 2612.27577v1；Leibniz University Hannover/University of Queensland；TCP 单前视骨干 + 冻结 RAFT 观测光流→预测未来 2s 多尺度光流 + flow-guided attention + hazard head/推理期制动仲裁；CARLA 0.9.10.1 LAV 68.17 DS/88.94 RC/0.78 IS vs TCP 53.20/84.86/0.63（+28% DS/+24% IS）、Longest6 57±1 DS vs 46±1（+24% DS）；移动 actor 碰撞 −57%、cyclist −63%；RTX3090 51.9ms 全管线（RAFT 32.8ms）；paper arXiv nonexclusive-distrib 1.0；代码称将公开但尚无 repo/URL，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 未来光流注意力/危险预判制动仲裁 watchlist）

更新：2026-12-18  
来源：arXiv **2612.27577v1**（提交 2026-12-16；cs.CV 主类+cs.LG+cs.RO；无 comments/journal ref；HTML **7 表/3 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；3 作者 Mona Mirzaie、Bodo Rosenhahn（Leibniz University Hannover, Institute for Information Processing, Germany；`mirzaie@tnt.uni-hannover.de`）、Julie Stephany Berrio-Perez（The University of Queensland, Brisbane, Australia）；无项目页/代码 URL；论文称 **Code will be made publicly available**（未发布/无 URL）；2026-12-18 GitHub FlowGuide+driving 搜索 **0**；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：单前视 E2E 驾驶策略缺少对周围 actor 未来运动的显式表示，也难以确认模型注意力是否落在危险区域。**FlowGuide** 在单前视、无 LiDAR/多相机/LLM 的设定下，用**未来光流预测**同时引导空间注意力与危险预判：① 输入最近观测光流 `Φ_{t-3:t}`（冻结 RAFT 6 次迭代，0.5s 间隔前视帧）并监督未来 `T=4` 帧（2s）光流 `Φ_{t+1:t+4}`；ResNet-34+时间注意力得 motion embedding，GRU 自回归 rollout 未来隐藏态，多尺度 decoder 预测相对当前光流的**变化量**（1/4、1/2、全分辨率，抵消自车运动场、聚焦其他 actor）；`ψ_att` softmax 出当前/未来每步 flow-guided attention `α_flow`，对图像特征加权后送入 trajectory/control 分支；② **hazard head** 从最终 motion hidden state 预测 `p_haz`（未来 2s 内专家将为其他交通参与者开始刹车的概率），以专家刹车信号前 4 帧/2s 为正样本做正类加权 BCE（无需 object/collision 标注）；cut-in cue = 预测光流下半幅向图像中心水平运动均值；`c_ant=ψ_cue([p_haz;c_cut])`；③ **Hazard Arbitration（仅推理）**：当 `p_haz>θ_haz=0.5`，覆盖 trajectory/control 融合动作，切油门并施加 control 分支制动 2s，越久越强；不用特权状态/额外感知；④ 两阶段训练：Phase A 冻结 planner 训 flow branch 25 epochs；Phase B 全组件联合 22 epochs；`L=L_base+L_flow^full+λ_haz L_haz`，flow loss 对 3 尺度×4 步 Charbonnier 加权，attention loss 以 flow 变化幅度 `||Φ_{t+τ}−Φ_t||` 池化归一化为目标（无框/掩码）；Phase A/B 使用已发布 TCP 损失（traj/ctrl/aux）。实验 CARLA **0.9.10.1** + 已发布 TCP 数据集（420K 帧/8 城/多天气；189K 训练帧来自 4 城、其余 4 城选 checkpoint；44K 分析帧含 actor 框与专家刹车原因；Roach 专家），因无官方 TCP 预训练权重，作者重训 TCP 并初始化 FlowGuide；在线 Leaderboard 已关闭，本地按 LAV/Longest6 协议评测。结果（论文 HTML v1，**未实测**）：**LAV 16 路线（未见 Towns 02/05，4 天气+对抗场景）：FlowGuide 68.17 DS/88.94 RC/0.78 IS（1 前视相机，无 LiDAR/LLM/aux/规则）vs 复现 TCP 53.20/84.86/0.63（+15.0 DS/+28%、+4.1 RC、+0.15 IS/+24%，p<0.01），Roach 专家 77.96/98.35/0.79；FlowGuide 与专家 DS/IS 偏差最小，DS 差 9.8 恢复 TCP 至专家差距的 60%；** 文献参考 TransFuser 39.00/84.00/0.46、LAV 45.20/91.55/0.49、InterFuser 44.27/59.22/0.67、CaT 66.70/92.14/0.73、TransFuser++ 70.00/99.00/0.70、FeD 81.60/97.60/0.84（不同专家/传感器/数据，仅参考）。LAV 违章/km：FlowGuide Veh .03 vs TCP .09、Stat .02 vs .07、Red .02 vs .02、Stp .07 vs .13、TO .11 vs .07（因刹停等待增加）、Blk .00 vs .09；移动 actor 碰撞 −57%（p<0.05），cyclist 6.3→2.3（−63%）、motorcyclist 0.7→0.0、car 1.7→1.3、total 8.7→3.7。**Longest6 36 长路线**：FlowGuide 57±1/73±1/**0.80±0.00 IS** vs TCP 46±1/62±2/0.76±0.00（+11 DS/+24%、+11 RC，最高 IL IS），Roach 专家 60±2/86±1/0.69±.03、TransFuser++ 参考 69±0/94±2/0.72±.01。**消融（Table V）**：TCP 53.2±3.2/84.9±4.9/0.63；concat 观测光流输入 42.2±1.8/71.1±1.9/0.62（inertia/停滞问题）；flow network（无 hazard/仲裁）57.8±1.7/87.6±0.6/0.68；planner（无仲裁）56.1±1.1/91.2±1.2/0.62；full 68.2±1.7/88.9±1.9/0.78；observed-flow target 53.2±1.5/77.7±1.1/0.72；TCP+image hazard head+仲裁 50.5±4.3/71.3±8.7/0.74（增益来自**预见未来运动**而非光流输入）。**注意力（Table VI）**：flow attention lift **1.16 [1.14,1.19]**、IoU .132/SC .185/GTC .484 vs TCP lift 1.03 [1.02,1.05]/GTC .116，覆盖 ~4× 更多 actor 像素，提前 **2s** attend 到专家将为其刹车的 actor。**推理（Table VII，RTX3090）**：TCP 6.6ms/17.1 GMACs/25.8M；FlowGuide 学习部分 19.1ms/69.0/55.8M（+30M 参数）；冻结 RAFT 6 迭代 32.8ms/118.5/5.3M；完整 51.9ms/187.5/61.1M（RAFT 主导）。局限：仅单前视/单一 TCP 骨干；未测真实世界/多传感器/LLM；未起步静止 actor 的观测光流无 cue，靠图像特征；RAFT 主导延迟；Leaderboard 已关闭/local 评测；无官方 TCP 预训练，复现 TCP 53.2 低于原报告 57.0；route timeout 增加；θ_haz=.5 验证固定；无代码/权重/License；仅 CARLA 0.9.10.1，无 0.9.16/B2D/fixed-rig6V/S5/LEAD。**S7/S5：单前视未来光流注意力/危险预判/推理期制动仲裁 watchlist；不是策略/教师，does not change AlignDrive→SparseDriveV2→HiP-AD order、SafeDriveVLA fallback 或 S5 LEAD/CaRL teacher route。**

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **FlowGuide: Future Motion-Aware Attention with Hazard Anticipation for Monocular End-to-End Driving** |
| arXiv/状态 | **2612.27577v1**（2026-12-16；cs.CV 主类+cs.LG+cs.RO；无 comments/journal ref；HTML **7 表/3 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Mona Mirzaie、Bodo Rosenhahn（Leibniz University Hannover, Institute for Information Processing, Germany）；Julie Stephany Berrio-Perez（The University of Queensland, Brisbane, Australia） |
| 项目/代码/许可 | 无项目页/代码 URL；论文称 Code will be made publicly available（未发布）；2026-12-18 GitHub FlowGuide+driving 搜索 0；无 repo/commit/LICENSE；paper arXiv nonexclusive-distrib 1.0；外部 TCP 代码/配置、Roach 专家+TCP 数据集 420K 帧、RAFT 预训练权重、ResNet-34、CARLA 0.9.10.1、LAV/Longest6 routes、基线实现各自条款；snapshot 4 元数据文件 |
| 方法/评测 | 单前视 TCP 骨干；冻结 RAFT 6 iter 观测光流→预测 T=4 未来 2s 多尺度光流；flow-guided attention、hazard head p_haz、cut-in cue、推理期制动仲裁 θ=.5；Phase A 25 epochs+Phase B 22 epochs；CARLA 0.9.10.1 LAV 16 routes/Longest6 36 routes；3 runs；RTX3090 51.9ms full/61.1M；无实测 |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Flow branch**：观测光流 `Φ_{t-3:t}`（RAFT 6 iter，0.5s 帧间隔）→ResNet-34+时间注意力→`F0_flow`；`α_flow=softmax(ψ_att(F0_flow))`、`F_flow^ctrl=Σ α_flow⊙F_vis`；GRU 从 `[F0_flow;F_flow^ctrl]` rollout `T=4` 步得 `h_τ^flow`、`α_τ^flow`；多尺度 decoder 预测相对 `Φ_t` 的 flow 变化，输出 1/4、1/2、全分辨率未来 flow；最终 `h_T^flow`。
- **Planner**：hazard head 读 `h_T^flow`→`p_haz`（专家未来 2s 因其他 actor 开始刹车的概率；标签前 4 帧/2s 为 1，正类加权 BCE）；cut-in cue 为下半幅预测 flow 向图像中心水平运动均值；`c_ant=ψ_cue([p_haz;c_cut])`；trajectory 分支拼接 `F_vis/F_meas/F0_flow/h_T_flow 投影/c_ant`→MLP→waypoint GRU+PID；control 分支以残差 gate 融合 `F_flow^ctrl` 并追加 `h_T_flow`、`c_ant`→TCP control GRU/trajectory-guided attention/Beta policy head。
- **Hazard arbitration（仅推理）**：situation-based 融合 `a_traj` 与 `a_ctrl`（按转向权重）；`p_haz>θ_haz=.5` 时覆盖融合动作：切油门+施加 control 分支制动 2s 且越久越强；无特权状态/额外感知；θ 在验证路线固定（漏报 vs 过度停车权衡）。
- **训练**：`L=L_base+L_flow^full+λ_haz L_haz`；`L_flow` 为 3 尺度×4 步加权 Charbonnier（预测变化量、运动目标格权重更高）；`L_att` 为当前/未来 attention 图对 `q_τ=池化归一化||Φ_{t+τ}−Φ_t||` 的 CE；Phase A 冻结 planner 训 flow branch 25 epochs；Phase B 全组件联合 22 epochs；3 runs、配对 bootstrap/permutation p<.05。
- **数据/协议**：CARLA **0.9.10.1** + 已发布 TCP 数据集（420K 帧/8 城/多天气；189K 训练帧来自 4 城，其余 4 城 checkpoint 选择；44K 分析帧含 actor 2D 框与专家刹车原因）；LAV 16 routes（未见 Towns 02/05，4 天气+Leaderboard 对抗场景）；Longest6 36 长路线（Towns 01–06，密集交通，6 天气/日照）；在线 CARLA Leaderboard 永久关闭，本地同协议评测；无官方 TCP 权重，作者重训 TCP（LAV 53.2±3.2 vs 报告 57.0±1.9）并初始化 FlowGuide。
- **Table I LAV**：FlowGuide **68.17/88.94/0.78**；TCP 53.20/84.86/0.63；Roach expert 77.96/98.35/0.79；TransFuser 39.00/84.00/0.46；LAV 45.20/91.55/0.49；InterFuser 44.27/59.22/0.67；CaT 66.70/92.14/0.73；TransFuser++ 70.00/99.00/0.70；FeD 81.60/97.60/0.84。
- **Table II 违章/km**：FlowGuide 0.00/0.03/0.02/0.02/0.07/0.00/0.00/0.11/0.00 vs TCP 0.00/0.09/0.07/0.02/0.13/0.00/0.00/0.07/0.09（Ped/Veh/Stat/Red/Stp/Off/Dev/TO/Blk）；车辆/静止物体碰撞约 TCP 三分之一，但 route timeout 0.07→0.11。
- **Table III Longest6**：FlowGuide 57±1/73±1/**0.80±0.00**；TCP 46±1/62±2/0.76±0.00；Roach 60±2/86±1/0.69±0.03；规则专家 81±3/90±1/0.91±0.04；TransFuser++ 69±0/94±2/0.72±0.01。
- **Table IV 碰撞分类**：TCP Cyclist 6.3/Motorcyclist 0.7/Car 1.7/Total 8.7 → FlowGuide 2.3/0.0/1.3/3.7（−57% moving actors、−63% cyclist、0 motorcyclist）。
- **Table V 消融**：reproduced TCP 53.2±3.2/84.9±4.9/0.63±.02；concat observed flow 42.2±1.8/71.1±1.9/0.62±.01；flow network（无 hazard/仲裁）57.8±1.7/87.6±0.6/0.68±.02；planner（无仲裁）56.1±1.1/91.2±1.2/0.62±.01；full 68.2±1.7/88.9±1.9/0.78±.02；observed-flow target 53.2±1.5/77.7±1.1/0.72±.03；TCP+image hazard head+仲裁 50.5±4.3/71.3±8.7/0.74±.05。
- **Table VI 注意力**：FlowGuide flow attention Lift 1.16 [1.14,1.19]/IoU .132/SC .185/GTC .484；no attention loss 1.02 [1.02,1.02]/.027/.154/.040；TCP trajectory-guided attention 1.03 [1.02,1.05]/.051/.127/.116；覆盖 ~4× 更多 actor 像素、提前 2s。
- **Table VII RTX3090**：TCP 6.6ms/17.1 GMACs/25.8M；FlowGuide learned 19.1ms/69.0/55.8M；RAFT 6 iters 32.8ms/118.5/5.3M；full 51.9ms/187.5/61.1M。
- **局限**：单前视/单 TCP 骨干；未测真实世界/多传感器/LLM；静止未动 actor 无观测流 cue；RAFT 主导；Leaderboard 关闭/local 评估；无官方 TCP 预训练（复现 53.2 vs 57.0）；route timeout 上升；θ_haz=.5 验证固定；无代码/权重/License；仅 CARLA 0.9.10.1，无 0.9.16/B2D/fixed-rig6V/S5/LEAD；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 FlowGuide repo/code/weights/project page；abs/HTML 只称 Code will be made publicly available（无 URL）；2026-12-18 GitHub FlowGuide+driving 搜索 0；snapshot 4 metadata files only。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无 FlowGuide repo/权重 LICENSE；外部 TCP 代码/配置、Roach 专家+TCP 数据集、RAFT 预训练权重、ResNet-34、CARLA 0.9.10.1、Leaderboard/LAV/Longest6 路线、基线实现各自条款，未下载；无权重/数据/PDF。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（7 表/3 图）+ GitHub 搜索/代码发布声明审计；snapshot 4 metadata files only；无代码可执行；无 FlowGuide/TCP/RAFT/CARLA/RTX3090/GPU/CUDA 运行；无 caches；`test_flowguide_contract.py` 通过。
4. **边界**：单前视 CARLA0.9.10.1 TCP 骨干研究，不是 S7 fixed-rig 6V+5 radar/LiDAR、非 CARLA0.9.15/0.9.16/B2D0.0.4、非 S5 work-zone/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：单前视未来光流注意力/危险预判/推理期制动仲裁 watchlist；不是部署候选/教师。**
- 可借鉴：未来光流预测同时驱动 attention 与 hazard head；无框/掩码的 flow-change attention 监督；inference-only 确定性 hazard arbitration（切油门+渐强刹车）；将“预见未来运动”与“模仿当前动作”解耦以解决 anticipation 被 imitation 惩罚；LAV/Longest6 attention grounding 与消融（concat observed flow 退化，证明 anticipation 而非额外输入）。
- 不可直接用于 S7/S5：无公开代码/权重/License；仅单前视 1 相机 + CARLA0.9.10.1 LAV/Longest6，非 CARLA0.9.16/B2D0.0.4/fixed-rig6V+5 radar/LiDAR；依赖 RAFT（32.8ms）与 TCP 数据集/Roach 专家；未测真实世界/多传感器/LLM；静止未动 actor 无观测流 cue；无 S5 work-zone/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_flowguide_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- snapshot 仅 4 元数据文件：`repos/ad_models/flowguide/{ABSTRACT.md,FACTS.json,SOURCE.md,repo_audit.json}`；无 `code/`、`cpu_check_output.txt`、`commits.txt`；无权重/数据/PDF；无 `__pycache__`/`.pyc`。
- 断言覆盖 arXiv/许可/作者/单位/无 repo/代码将公开/GitHub 搜索 0、Tables I–VII 关键数值、局限、S7/S5 路线不变。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.27577v1（2026-12-16，cs.CV+cs.LG+cs.RO，7 表/3 图，paper arXiv nonexclusive-distrib 1.0，3 作者 Leibniz University Hannover/University of Queensland）；无项目页/代码 URL，论文称 code will be made publicly available；GitHub FlowGuide+driving 搜索 0；snapshot 4 元数据文件；未实测。
- FlowGuide 单前视未来光流/注意力/危险预判/仲裁方法、CARLA0.9.10.1 LAV/Longest6 结果、attention grounding、RTX3090 推理成本、局限与 S7/S5 watchlist；未实测。

### 没证明

- 任何 FlowGuide/TCP/RAFT/CARLA/RTX3090/GPU 运行、权重加载、训练/推理、Tables I–VII 或 Figures 1–3 复现、LAV/Longest6 重测、任何 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 集成或真实车/安全认证；**未实测**。
