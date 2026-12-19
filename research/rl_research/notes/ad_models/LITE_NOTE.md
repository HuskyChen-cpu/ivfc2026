# LITE（arXiv 2612.10094v1；UT Austin；反事实交通视频编辑分离“决定交通如何响应”与“渲染”：Qwen3.8-27B VLM 控制器工具/执行反馈/GRPO + 显式轨迹求解器约束传播 + metric Gaussian 场景 + Wan2.1 VACE-14B 几何条件扩散；nuScenes 120 held-out：轨迹编辑 alignment 83.27%/success 90.83%/rounds 15.85，端到端 success 72/120 vs 最强基线 26/120（2.77×）；paper CC BY 4.0；无项目/代码/权重/数据 URL，GitHub 搜索 0，snapshot 4 metadata files only；S7/S5 反事实交通视频编辑/执行反馈 VLM 策略 watchlist）

更新：2026-12-18  
来源：arXiv **2612.10094v1**（提交 2026-12-06；cs.CV；comments **28 pages, 10 figures**；无 journal ref；HTML **11 表/10 图**（main Tables 1–3 + supp Tables 1–8；main Figures 1–2 + supp Figures 1–8）；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；5 作者 Yu Jiang、Xiangyu Li、Yunpeng Bai、Zhaomiao Guo、Qixing Huang（The University of Texas at Austin）；无自有项目页/代码/权重/数据 URL、无外部 repo 链接；2026-12-18 GitHub 精确标题/phrase 搜索 **total_count 0**；snapshot 4 metadata files only；无代码/权重/数据/PDF 下载。

结论先行：反事实交通视频编辑不仅改外观，还要让受影响交通**按指令响应**（加过街行人→ego 让行、后车刹车；未受影响车辆保持记录轨迹）。现有编辑器回放未改交通或依赖 prompted agents/motion models。**LITE** 分离**决定交通如何响应**与**渲染**：① **VLM 控制器**从 Qwen3.8-27B 初始化（冻结 vision encoder/projection，语言骨干 rank-64 QLoRA 4-bit NF4，α=128/dropout .05）；工具循环：front+BEV 时间线（初始布局+4×5s 段）/`request_evidence` 查询（目标/时间/地图/追踪）→`propose_intervention`/`repair_intervention`（目标、区间、路线、行为控制、增删对象）→**显式轨迹求解器**传播受影响参与者约束、保持其他记录轨迹、执行物理/道路/source 检查→`assess_result`+独立 GPT-6-Astra reviewer（13 标准=4 指令+9 任务规则）→修复/`finish`；收集 ≤24 turns，RL rollout ≤16 turns/128K tokens/≤2 reviews。SFT：400 accepted tasks/290 scenes（134 add/133 del/133 route；209 proposals+191 repairs+1,657 evidence+402 self-assess+400 finish=2,859 decisions；median context 42,258 tokens；median response 171；8×H100 batch8 paged AdamW 8-bit lr5e-5/FlashAttention-2；step-2000 merge BF16 初始化 RL）。**RL**：100 tasks/91 scenes（34/33/33；300 候选中最低分；与 SFT tasks 不重叠但 56 scenes 共享）；GRPO + VeRL/SGLang；8 tasks×16 rollouts/update=128，50 updates/6,400 rollouts；reward=通过检查比例×时间效率项；rank-64 LoRA lr2e-6 constant/AdamW β(.9,.999)/wd.01/clip1；8×H100（2 replica TP4，SP2/DP4）。② 渲染：metric Gaussian 场景 `G_t=G_bg∪⋃T̃_i(t)G_i^local(t)` + 同步几何条件 + 实例多视角 appearance references；Wan2.1 VACE-14B 微调（条件投影+appearance branch+rank-16 LoRA=116.1M trainable；16×H100，1 clip/GPU，batch16，lr linear→1e-4 over5k then constant，20k steps）。评测：nuScenes only；120 held-out scene-instruction pairs（40 add/40 del/40 route），排除 SFT/RL。结果（论文 HTML v1，**未实测**）：**Table 1 轨迹编辑** SFT+RL @1 alignment **83.27%**/success **90.83%**/CR0%/OR0%/TTC1.77/avg rounds15.85/rel tokens0.50×（@3 align87.76）vs base 71.83/71.67/0/0/1.91/19.06/1.00×（@3 85.62）、SFT 79.08/86.67/1.67/0/1.78/18.07/0.60×（@3 86.51）、Teacher 92.56/97.50、CTG++ 58.89/25.00、ChatSim 67.47/7.50；相对 base 1.16× alignment、1.27× success、0.83× rounds；相对 SFT 0.88× rounds/0.83× tokens；no-trajectory rollouts 2.5%→0%。**Table 2 视频合成** Ours FID31.50/CLIP-IQA+.5455/MUSIQ57.32/FVD480.6/CLIPtemp.9427/MAD.2408/NTA-IoU.1735/BAS.8481/WorldScore-3D38.02/runtime5.4min（CLIP-IQA+/MUSIQ/MAD/NTA-IoU/WorldScore-3D 最高；SPVC FID28.37 更低/BAS.8683 更高；TrajectoryCrafter FVD470.5 更低；SPVC runtime9.3min）。**Table 3 端到端** Ours success **72/120**（add28/40、del17/40、route27/40，60%）vs ChatSim 11/120、JoyAI 17/120、Bernini 26/120（2.77× 最强 26/120）；CIQ+.4853/MIQ54.01/CLIPt.9458/WS-3D37.48。**Supp Tables 6–8**：Table6 Ours DOVER Tech4.29/Aesth87.32/DINO struct dist.06474/NTL-IoU.04087/rot err3.206°/ADE4.17m/FDE7.89m；Table7 消融 w/o Both FID+2.89/FVD+77.2、w/o Multi-view FVD+74.8、w/o Camera Lattice FID+2.14；Table8 端到端质量 Ours4.64/82.55/.08236。局限：Gaussian 重建不完整、语义评审不完美、reviewer API 延迟主导（RL 限2 reviews）、大视角漂移、规划/视觉生成两侧失败（错误目标/响应；nighttime 重建失败/丢上下文/layout）、未来需视频级 review；仅 nuScenes 增删/改路线，无 CARLA/闭环/其他传感器；无代码/权重/数据；**未实测**。**S7/S5 反事实交通视频编辑/执行反馈 VLM 策略/轨迹求解/几何条件扩散 watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Learning to Intervene: Execution-Grounded Policies for Counterfactual Traffic Video Editing**（LITE） |
| arXiv/状态 | **2612.10094v1**（2026-12-06；cs.CV；comments 28 pages/10 figures；无 journal ref；HTML **11 表/10 图**；PDF 未下载；paper **CC BY 4.0**） |
| 作者/单位 | Yu Jiang、Xiangyu Li、Yunpeng Bai、Zhaomiao Guo、Qixing Huang — The University of Texas at Austin |
| 项目/代码/许可 | 无自有项目页/代码/权重/数据 URL、无外部 repo 链接；GitHub 搜索 0；snapshot 4 metadata files only；paper CC BY 4.0；外部 nuScenes/Qwen3.8-27B/Wan2.1 VACE-14B/GPT-6-Astra/VeRL/SGLang/视频编辑基线等各自条款未下载 |
| 方法/评测 | 执行反馈 VLM 控制器（Qwen3.8-27B QLoRA+工具循环+GPT-6-Astra reviewer）+显式轨迹求解器+metric Gaussian 场景+Wan2.1 VACE-14B 几何条件视频扩散；nuScenes 120 held-out（40 add/40 del/40 route）；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **Problem/架构**：反事实交通编辑需同时决定受影响交通响应和渲染；LITE 训练 VLM 控制器做可修订干预计划（工具/证据/反馈），显式轨迹求解器执行并传播约束、保持未受影响轨迹；渲染由几何条件扩散完成。
- **Controller/tools**：Qwen3.8-27B（冻结 vision encoder+projection；rank-64 QLoRA 4-bit NF4，α=128/dropout.05）；front+BEV（初始布局+4×5s 段，full/ego-corridor）；`request_evidence`/`propose_intervention`/`repair_intervention`/`assess_result`/`finish`；独立 GPT-6-Astra reviewer 13 标准（4 指令+9 任务规则）+物理/道路/source 检查；collection ≤24 turns；RL rollout ≤16 turns/128K tokens/≤2 reviews；每次新干预使旧批准失效。
- **SFT/RL**：400 accepted tasks/290 scenes（134/133/133；2,859 decisions）；median context 42,258 tokens（12,978–109,093），median response 171，max 131,072；SFT 8×H100 batch8 paged AdamW 8-bit lr5e-5、gradient checkpointing、CPU offload、FlashAttention-2、step2000 merge BF16；RL 100 tasks/91 scenes（34/33/33；lowest 300 selected；与 SFT 不重叠 tasks、56 scenes 共享）；GRPO + VeRL/SGLang；8 active tasks×16 rollouts（128/update），50 updates/6,400 rollouts；reward=passed applicable checks fraction（physical/evidence/collision recheck/source/semantic）×`(1−λ·T(R)/τ_inference)`；rank-64 LoRA lr2e-6 constant、AdamW β(.9,.999)、wd.01、clip1；8×H100（2 replica TP4、SP2/DP4）。
- **Scene/render**：metric Gaussian `G_t=G_bg∪⋃_{i∈I_t}T̃_i(t)G_i^local(t)`；同步几何条件（camera+edited object poses）+实例多视角 appearance references；Wan2.1 VACE-14B 微调（2 条件投影+appearance branch+rank-16 LoRA α=16 on attention/FFN=116.1M trainable；BF16/AdamW 16×H100、1clip/GPU、batch16、lr linear→1e-4 over5k then constant、wd.01、clip1、20,000 steps）。
- **Eval**：nuScenes only；120 held-out（40 add/40 del/40 route）；trajectory：alignment、human success、CR、OR、TTC、avg rounds、rel tokens；video：FID/CLIP-IQA+/MUSIQ/FVD/CLIPtemp/MAD/NTA-IoU/BAS/WorldScore-3D/runtime；end-to-end：human success/CIQ+/MIQ/CLIPt/WS-3D；消融 multiview/camera lattice。
- **Table 1**：Teacher 92.56/97.50/CR2.50/OR0/TTC1.84/rounds16.92；Qwen Base @1 71.83/71.67/0/0/1.91/19.06/1.00×（@3 align85.62）；Qwen SFT @1 79.08/86.67/1.67/0/1.78/18.07/0.60×（@3 86.51）；**Qwen SFT+RL @1 83.27/90.83/0/0/1.77/15.85/0.50×**（@3 87.76）；CTG++ 58.89/25.00/34.17/30.83/1.64；ChatSim 67.47/7.50/26.67/5.00/1.33；相对 base 1.16× alignment/1.27× success/0.83× rounds；相对 SFT 0.88× rounds/0.83× tokens；no-trajectory 2.5%→0%。
- **Table 2**：ChatSim 43.73/.4557/50.99/486.1/.9358/.2698/.1547/.8520/27.33/1.4；StreetCrafter 63.84/.4421/49.44/811.8/.9481/.2672/.0660/.8112/17.19/2.5；SPVC 28.37/.4872/54.32/543.4/.9527/.2537/.0899/.8683/37.15/9.3；GEN3C+DriveEditor 31.53/.4102/42.68/471.9/.9419/.2536/.0661/.8366/32.38/10.6；TrajectoryCrafter+DriveEditor 32.69/.4035/42.28/470.5/.9447/.2548/.1060/.8257/14.75/4.3；**Ours 31.50/.5455/57.32/480.6/.9427/.2408/.1735/.8481/38.02/5.4**。
- **Table 3**：Source .5538/58.55/.9437/50.04；ChatSim .4875/52.48/.9413/37.10 /2/40,9/40,0/40,11/120；JoyAI .4084/52.76/.9341/24.06 /8/40,9/40,0/40,17/120；Bernini .4812/53.51/.9415/33.97 /12/40,13/40,1/40,26/120；**Ours .4853/54.01/.9458/37.48 /28/40,17/40,27/40,72/120**（2.77× best 26/120）。
- **Supp Tables 6–8**：Table6 Ours DOVER Tech4.29/Aesth87.32/DINO dist.06474/NTL-IoU.04087/rot3.206°/ADE4.17m/FDE7.89m vs ChatSim3.81/78.17/.06682/.03413/7.718/12.48/17.20、SPVC3.74/80.18/.05472/.03527/6.330/5.28/10.24；Table7 Δ w/o Both FID+2.89/FVD+77.2/MAD+.0156/NTA-IoU−.0159/DINO+.01010/BAS−.0094；w/o Multi-view FID−.59/FVD+74.8/MAD+.0133/NTA-IoU−.0166/DINO+.01013/BAS−.0088；w/o Camera Lattice FID+2.14/FVD+2.2/MAD−.0005/NTA-IoU−.0099/DINO−.00038/BAS−.0017；Table8 ChatSim3.52/77.44/.02073、JoyAI4.09/81.67/.02906、Bernini3.63/75.68/.02571、Ours4.64/82.55/.08236。
- **局限**：Gaussian 重建不完整；语义评审不完美；reviewer API 延迟主导（RL≤2 reviews）；大视角漂移；规划/视觉生成两侧失败（错误目标/响应；nighttime 重建/上下文/layout）；未来视频级 review；nuScenes only 增删/改路线；无代码/权重/数据；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无自有项目页/代码/权重/数据 URL、无外部 repo 链接；2026-12-18 GitHub 精确标题/phrase 搜索 0；snapshot 4 metadata files only。
2. **许可**：paper **CC BY 4.0**；无代码/权重 LICENSE；外部 nuScenes、Qwen3.8-27B、Wan2.1 VACE-14B、GPT-6-Astra teacher/reviewer、VeRL/SGLang、ChatSim/CTG++/StreetCrafter/SPVC/GEN3C/DriveEditor/TrajectoryCrafter/JoyAI/Bernini 等各自条款未下载。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（main 3 表+supp 8 表/main 2 图+supp 8 图；comments 28 页/10 图）+ GitHub 搜索 0；snapshot 4 metadata files only；无代码可执行；无 nuScenes/Qwen/Wan/H100/GPU/CARLA 运行；无 caches；`test_lite_contract.py` 通过。
4. **边界**：nuScenes 离线反事实交通视频编辑（add/remove/route change），非 CARLA/闭环/策略/教师、非 S7 fixed-rig 6V+5 radar/S5/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：执行反馈 VLM 干预策略（工具/审查/GRPO）+ 显式轨迹求解器约束传播 + 几何条件扩散反事实交通视频编辑 watchlist；不是部署策略/教师。**
- 可借鉴：分离“决定交通响应”与“渲染”；显式轨迹求解器保持未受影响轨迹并传播受影响约束；多轮证据查询/提议/修复/审查与执行反馈 reward；SFT→GRPO 且视频合成不进策略训练循环；Qwen3.8-27B rank-64 QLoRA + GPT-6-Astra reviewer；BEV 时间线+front 图像证据表示；metric Gaussian 场景+多视角外观参考+Wan2.1 VACE-14B 条件渲染；反事实行为编辑评测（add/remove/route）。
- 不可直接用于 S7/S5：仅 nuScenes 离线视频编辑，无 CARLA/闭环/在线规划/传感器融合；依赖 GPT-6-Astra reviewer API（训练/推理延迟高，RL 限2 reviews）；Gaussian 重建不完整/夜间/大视角漂移；无公开代码/权重/数据（GitHub 搜索 0）；无 S7 fixed-rig 6V/S5 施工区/LEAD；不能直接产出可训练驾驶策略/教师轨迹；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_lite_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/权重/数据/CARLA）：
- snapshot 仅 4 个元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、`cpu_check_output.txt`、`commits.txt`、`__pycache__`、`.pyc`、`.pytest_cache`。
- 关键事实、数值、未实测、S7/S5 路线断言通过。
