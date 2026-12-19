# UniCORN / Unified Vision-Centric 4D Occupancy Forecasting and ReasoNing for Autonomous Driving（arXiv 2612.05416v1；The Hong Kong Polytechnic University；Yuxiang Yang/Jiaru Zhong/Huaiyuan Xu/Junliang Chen/Yi Wang/Lap-Pui Chau；unified VLM：ResNet-34+FPN 2D-to-3D lifting + semantic-guided BEV-token interaction（M=625）+ Qwen2.5-VL-7B 同时做未来 4D occupancy/flow forecasting 与 CoT scene reasoning；DriveReason-4D 102,864 QA/17,292 frames/854 scenes；DriveReason-4D All 67.16%、inflated GMO avg future IoU 29.21；project page 显示 AAAI2027；paper-only 无公开 code/data/weights；snapshot root 4 metadata files only；S7/S5 4D occupancy/VLM reasoning benchmark watchlist；未实测）

更新：2026-12-19  
来源：arXiv **2612.05416v1**（提交 2026-12-03T10:20:47Z；cs.CV；comments **25 pages, 12 figures.Project Page: https://metarobo.github.io/UniCORN/**；无 journal ref；HTML **12 编号表/12 编号图**（Tables 1–8 + S1–S4；Figures 1–5 + S1–S7）；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**（HTML 页脚 arXiv.org perpetual non-exclusive license））；6 作者 Yuxiang Yang、Jiaru Zhong、Huaiyuan Xu、Junliang Chen、Yi Wang、Lap-Pui Chau（Department of Electrical and Electronic Engineering, The Hong Kong Polytechnic University；Huaiyuan Xu/Junliang Chen/Lap-Pui Chau 通讯；HTML 打印 @polyu.edu.hk 邮箱）；项目页 **`https://metarobo.github.io/UniCORN/`**（HTTP 200；显示 **AAAI2027**、102,864 CoT-annotated QA pairs、67.16% 4D perception accuracy、29.21 Inflated GMO average future IoU；Paper/arXiv 链接有效；**Code/Data pills 为 aria-disabled 无 URL**；网站模板 adapted from Nerfies under CC BY-SA 4.0；**无公开 repo/LICENSE/code/data/weights**，2026-12-19 GitHub 搜索 `UniCORN occupancy` total_count 0；**snapshot root 4 metadata files only**）。

结论先行：UniCORN 把 **4D occupancy forecasting** 与 **temporal scene reasoning** 统一进一个 VLM：输入 6×448×800 环视历史图像；perception module=ImageNet-pretrained **ResNet-34 + FPN**、2D-to-3D lifting/view transformer、用 6-DOF pose estimates 投影多帧体素形成 4D motion-aware features（occupancy/flow predictor 遵循 Cam4DOcc 设计与损失）；interaction module 将 BEV 压到 coarse 32×32 tokens，以文本指令 cosine 相似度选 top-M relevant tokens（**M=625**），经 **2 层 cross-attention** 汇聚完整 coarse context 得到 T_bev，与 T_text 一起送入 **Qwen2.5-VL-7B** LLM；LLM 自回归 scene reasoning，同时在 BEV-token 位置的 hidden states 经 MLP+positional embedding+transposed-conv latent grid 投影为 dense future voxel features，对几何预测做 residual top-down semantic correction，再由 occupancy predictor 解码 future occupancy/flow；causal masking 禁止 BEV states 在训练时访问 GT answer/CoT；推理同样提取但无 GT。三阶段训练：Stage1 occupancy perception（backbone/neck、view transformer、occupancy predictor、heads）；Stage2 冻结 perception，训练 semantic interaction/projection adapters（text/BEV projection、interactor、BEV-to-voxel reconstruction MLPs）；Stage3 统一 finetune 5 epochs，LLM 用 LoRA（r=16, α=32）；AdamW lr 1e-4 cosine，global batch 4，**4×NVIDIA H20**；perception decoding temp 0.2/top-p 0.2，open reasoning temp 1.0/top-p 0.9。**DriveReason-4D**：由 nuScenes-QA 与 DriveLM 时序适配为 future-oriented multi-frame VQA（CoT 遵循 Scene Understanding→Temporal Reasoning→Future Prediction，经验证与人工检查：1,500 stratified CoTs/5 annotators，**96.73% high-quality/95.33% unanimous**）；**102,864 QA pairs / 17,292 annotated multi-view frames / 854 driving scenes**；6 类任务 TE/SE/TC（perception）+ Prediction/Behavior/Planning（reasoning）；近 85% perception queries 指向 0.5–2.0 s 未来。Occupancy forecasting 用 nuScenes+nuScenes-Occupancy annotations（700 train scenes/23,930 sequences；150 eval scenes/5,119 sequences；每序列 3 observed frames t∈[-2,0] + 4 future frames t∈[1,4]），Cam4DOcc camera-only protocol（IoU_c/IoU_f(2s)/IoU~f）。结果（HTML v1，**未实测**）：**Table2 inflated GMO** UniCORN IoUc/IoUf/IoU~f **34.33/26.94/29.21** vs OCFNet 31.30/26.82/27.98、BEVDet4D 31.60/27.87/26.87、Drive-OccWorld* 29.40/28.60/28.70、OpenOccupancy-C 12.17/11.45/11.74；fine-grained GMO **15.40/10.80/12.05** vs OCFNet 11.45/9.68/10.10。**Table3 fine-grained GMO+GSO** UniCORN IoUc GMO/GSO/Mean 13.92/24.42/**19.17**、IoUf(2s) 9.56/24.61/**17.09**、IoU~f GMO 10.59 vs Drive-OccWorld* 12.30/16.80/14.50、10.20/16.70/13.50、10.40（current/future mean +4.67/+3.59 over Drive-OccWorld）。**Table4 DriveReason-4D test** UniCORN(7B)：TE 71.06/SE 64.39/TC 64.86/**All 67.16**；BL-1 37.73/RO-L 28.05/ME-R 20.48；Beh. 64.25；Qwen2.5-VL-32B All 58.40、InternVL3-14B 43.72、Qwen3-VL-8B 49.75、DriveLM(7B) 41.49、Dolphins(7B) 30.73；+25.67 over DriveLM、+8.76 over Qwen2.5-VL-32B；BL-1 +2.96 over InternVL3-14B、Beh. +10.71 over Qwen2.5-VL-32B。**Table5 消融**（IoU~f/Acc/BL-1/RO-L/ME-R/Beh）：Occ.-only 28.90/–/–/–/–/–；QA-only –/58.74/36.90/24.11/18.19/60.87；w/o Inter. 28.72/57.56/34.45/21.25/17.33/53.21；w/o CoT 29.05/58.34/18.26/7.73/10.90/25.22；Full 29.21/67.16/37.73/28.05/20.48/64.25（Acc +8.42 over QA-only；IoU~f +0.31 over Occ-only）。**Table6** joint GMO+GSO Occ.-only 13.70/9.32/10.31 vs Full 13.92/9.56/10.59。**Table7 BEV tokens** 225/400/500/625/900：IoU~f 29.05/29.09/29.14/29.21/29.12，Acc 59.19/58.44/63.63/67.16/61.15，Beh. 60.00/58.26/62.61/64.25/56.52（625 最佳）。**Table8 efficiency** UniCORN Unified **105.0M/2,086G/3.8 FPS/0.67 s** vs Drive-OccWorld Cascaded 102.7M/2,653G/1.6 FPS/~4.6 s、OCFNet 370.0M/6,434G/1.7 FPS/~4.7 s；训练 768 vs 1214/5667 H20 GPU-hours（occ.-only）。**Table S1** horizons 0.5/1/1.5/2.0 s：nuScenes UniCORN 32.05/29.50/27.86/26.84 vs OCFNet 29.36/28.30/27.44/26.82；nuScenes-Occupancy 13.65/12.17/11.38/10.80 vs OCFNet 10.64/10.20/9.89/9.68。**Table S2** 0.5/1/1.5/2.0/Mean：UniCORN 67.94/67.24/66.94/66.41/**67.16** vs Qwen2.5-VL-32B 58.40。**Table S3** IMG tokens 0/50/100/300：Acc 67.16/61.77/57.66/59.22。**Table S4** VLM finetune：Qwen2.5-VL 33.68→36.40→38.36；Dolphins 30.73→46.98→54.79；UniCORN unified 67.16。**无公开代码/数据/权重**；project page Code/Data pills disabled；网站模板 Nerfies CC BY-SA 4.0（非论文/模型许可）；paper 许可 **arXiv nonexclusive-distrib 1.0**。局限：open-loop only；CARLA closed-loop 集成列为 future work；forecasting horizon 仅 2 s；RLHF/GRPO 与 long-tail/adverse weather/sensor degradation 数据扩展 future work；无 code/data/weights；未跑 GPU/H20/CUDA/CARLA；**S7/S5 4D occupancy/VLM temporal reasoning 表征与 benchmark watchlist；非策略/教师；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线；未实测**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **UniCORN: Unified Vision-Centric 4D Occupancy Forecasting and ReasoNing for Autonomous Driving** |
| arXiv/状态 | **2612.05416v1**（2026-12-03T10:20:47Z；cs.CV；comments 25 pages, 12 figures.Project Page: https://metarobo.github.io/UniCORN/；无 journal ref；HTML 12 编号表/12 编号图；paper arXiv nonexclusive-distrib 1.0；project page 显示 AAAI2027） |
| 作者/单位 | Yuxiang Yang、Jiaru Zhong、Huaiyuan Xu、Junliang Chen、Yi Wang、Lap-Pui Chau；The Hong Kong Polytechnic University；Huaiyuan Xu/Junliang Chen/Lap-Pui Chau 通讯；@polyu.edu.hk 邮箱 |
| 项目/代码/许可 | 项目页 `https://metarobo.github.io/UniCORN/`（Code/Data pills disabled）；**无公开 repo/code/data/weights**；GitHub 搜索 0；snapshot 4 metadata files only；网站模板 Nerfies CC BY-SA 4.0；paper arXiv nonexclusive-distrib 1.0 |
| 方法/评测 | ResNet-34+FPN + semantic-guided BEV tokens（M=625）+ Qwen2.5-VL-7B 统一 4D occupancy/flow + CoT reasoning；DriveReason-4D 102,864 QA/854 scenes；DriveReason-4D All 67.16%；GMO avg future IoU 29.21；3.8 FPS/0.67 s；**未实测** |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **Method**：6×448×800 环视输入；ResNet-34+FPN 2D-to-3D lifting + 6-DOF pose 4D motion features；coarse 32×32 BEV → 文本 cosine top-M=625 selection → 2-layer cross-attn 得 T_bev → Qwen2.5-VL-7B；LLM BEV-token hidden states 经 MLP+transposed-conv 投影回体素，对几何预测做 residual semantic correction；三阶段训练（Stage1 perception；Stage2 adapters；Stage3 unified 5 epochs，LoRA r16/α32，4×H20，AdamW 1e-4 cosine，batch4）；causal masking 禁止访问 GT answer/CoT；DriveReason-4D 由 nuScenes-QA+DriveLM 时序适配，CoT+人工验证（96.73% high-quality/95.33% unanimous）。
- **Results**：GMO inflated 34.33/26.94/29.21；fine-grained GMO 15.40/10.80/12.05；fine-grained GMO+GSO mean 19.17/17.09；DriveReason-4D All 67.16%（TE 71.06/SE 64.39/TC 64.86；BL-1 37.73/RO-L 28.05/ME-R 20.48；Beh 64.25）；efficiency 105.0M/2,086G/3.8 FPS/0.67s；768 H20 GPU-hours。
- **局限**：open-loop only；CARLA closed-loop future work；2s horizon；RLHF/GRPO/long-tail future work；无 code/data/weights；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：**无公开 repo/code/data/weights**；项目页 Code/Data pills 为 aria-disabled（无 URL）；GitHub `UniCORN occupancy` 搜索 total_count 0；paper-only snapshot root **4 metadata files only**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）。
2. **CPU-only 审计（2026-12-19）**：HTML 元数据/12 编号表/12 编号图解析；项目页 HTTP 200 检查；无可执行代码；未跑 GPU/H20/CUDA/CARLA/权重/数据/DriveReason-4D 下载；无 caches；`test_unicorn_4d_reasoning_contract.py` 通过。
3. **许可**：paper **arXiv nonexclusive-distrib 1.0**；项目页网站模板 adapted from Nerfies under CC BY-SA 4.0（仅网站模板）；无 repo/code/data/weights；Qwen2.5-VL-7B/DriveLM/nuScenes-QA/nuScenes-Occupancy/OpenOccupancy 上游条款独立。
4. **边界**：open-loop 4D occupancy+VLM reasoning；非 AD/CARLA 策略/planner；无 CARLA0.9.15/0.9.16 B2D/fixed-rig6V/S5/LEAD。

---

## 4. 对 S7/S5 的判断

**S7/S5：4D occupancy forecasting + temporal VLM reasoning benchmark/耦合设计 watchlist；不是策略/教师。**
- 可借鉴：semantic-guided BEV token 选择/2 层 cross-attention；LLM BEV-token hidden states→voxel residual correction；Qwen2.5-VL-7B 统一 reasoning/forecasting；DriveReason-4D CoT benchmark（854 scenes/102,864 QA、5 annotators 验证）；BEV token 数消融、efficiency 3.8 FPS/0.67s、H20 GPU-hours。
- 不可直接用于 S7/S5：open-loop only，CARLA closed-loop 仅未来工作；2s horizon；无 code/data/weights；Qwen2.5-VL-7B/4×H20 训练；无道路 driving policy/6V+5 radar/fixed-rig/S5/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_unicorn_4d_reasoning_contract.py` 已运行通过（CPU-only；无 GPU/权重/数据/CARLA）：
- snapshot **root 4 metadata files only**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`；无 `code/`、`commits.txt`、`cpu_check_output.txt`）。
- 关键事实、12 编号表/12 编号图、Tables 2–8/S1–S4、无公开代码/项目页 disabled pills、paper license、未实测、路线断言通过。
