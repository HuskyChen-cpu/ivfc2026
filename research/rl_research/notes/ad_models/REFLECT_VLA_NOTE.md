# Reflect-VLA：arXiv 2610.13453v1，Reflective Guidance + Dual-Path OPSD，Qwen3.5-0.8/2/4B，NAVSIM v1 91.5 / B2D 80.15/59.09%；无代码/权重/License

更新：2026-12-15  
来源：arXiv **2610.13453v1**（2026-10-09，14 页，cs.RO；paper license arXiv nonexclusive-distrib 1.0）、论文 PDF、GitHub `luo-yc17/Reflect-VLA` README/repo metadata snapshot（commit `693a45eb`）。只读/CPU；**无代码/权重、未跑 CARLA/GPU/模型**。  
结论先行：Reflect-VLA 把“反思式纠错指导（Reflective Guidance）”当作**训练期特权信息**，用 **Dual-Path On-Policy Self-Distillation (Dual-OPSD)** 把 guidance-conditioned teacher 的纠错能力蒸进单次前向学生。教师由三阶段构建（Driving-Knowledge Pretraining → Planning-and-Refinement SFT → Self-Refinement Rejection Sampling）：先用评测器输出（PDMS/NC/DAC/TTC/EP/CF）+ 参考轨迹 + 导航命令生成含 **Trajectory Verdict / Planning Diagnosis / Expert Alignment / Refinement Directive** 的文本指导，再让同一模型在带指导输入上预测更优轨迹。Dual-OPSD 时学生自己 greedy rollout；PDMS `r` 只用于**路由**（阈值 `s=0.85`）：可靠轨迹（`r≥s`）自模仿保留，风险轨迹（`r<s`）在教师 top-64 支持上做 token 级 **reverse KL** 蒸馏；教师冻结。推理时只跑学生单次前向，不用 guidance/迭代精修。基座为 Qwen3.5-0.8B/2B/4B，输入单前视图像 + ego 速度/加速度 + 导航命令 + 历史轨迹；未来轨迹离散成 0.01 m / 0.01 rad 的 special tokens（0.5 s 间隔）。论文报告 4B NAVSIM v1 PDMS **91.5**、v2 EPDMS **91.2**、Bench2Drive **DS 80.15 / SR 59.09%**；8×H20 上 OPSD 训练时间比 GRPO 少 >90%（4B 33.4h→2.4h/10k samples）。但仓库只有 README+2 张图，**无代码、无权重、无 LICENSE**，Release Checklist 四项全未勾选；论文未报告推理延迟/显存，也没有 CARLA/B2D 传感器与路线细节；只进“特权指导 + 风险路由 OPSD”方法 watchlist，不是 S7 可部署候选。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Reflect-VLA: Internalizing Reflective Guidance via Dual-Path On-Policy Self-Distillation for Autonomous Driving** |
| arXiv / 状态 | **2610.13453v1**（2026-10-09 提交；14 页；cs.RO）；**arXiv/PDF 均未声明会议或录用**；paper license **arXiv nonexclusive-distrib 1.0** |
| 作者/单位 | Yuechen Luo, He Chong, Fang Li, Shaoqing Xu, Hexin Zhang, Ruiqi Zhang, Ziying Song, Lei Yang, Zhi-Xin Yang, Fuxi Wen；清华、澳门大学、中科大、北京交通大学、南洋理工 |
| 代码/权重 | repo `luo-yc17/Reflect-VLA` commit `693a45ebd91295c5eacb7c78a8908b78d914858c`（2026-10-08T16:25:15Z，“Fix duplicate author entries in README”），1,284 KB / 4 stars；**无 LICENSE（GitHub API license null）**；tree 仅 `README.md`、`main_fig.jpg`、`visual.jpg`；**无代码、无权重**；README Release Checklist（Inference Code / Checkpoint / Training Code / Training Dataset）**四项均未勾选**；README 的 “arXiv link forthcoming” 徽章相对 arXiv 已滞后 |
| 论文数据/输入 | 单前视相机图像 + ego 速度/加速度 + 高层导航命令 + 历史 ego 轨迹；历史/未来轨迹 0.5 s 间隔；无 LiDAR |

---

## 2. 方法

- **Reflective Guidance（仅训练期特权信息）**：
  - 由确定性模板根据轨迹评测结果、导航命令和参考轨迹构造，不需要额外 VLM；
  - 四个组件：**Trajectory Verdict**（问题判断 + PDMS/NC/DAC/TTC/EP/CF 数值摘要）、**Planning Diagnosis**（碰撞风险/可行驶区越界/TTC 不足/进度不足/轨迹偏离，安全优先）、**Expert Alignment**（初始轨迹 vs 参考轨迹在横向/纵向/heading 的调整方向）、**Refinement Directive**（有序纠错指令）。
  - 消融（4B 教师 PDMS）：完整 93.2；去掉 Expert Alignment 92.4、去掉 Planning Diagnosis 92.1、去掉 Refinement Directive 92.9、只留 Verdict 93.1。
- **轨迹 token 化**：
  - 相对位移 `(x,y,heading)` 量化分辨率 **0.01 m / 0.01 rad**；范围 x∈[-1.5,15.0] m、y∈[-5,5] m、h∈[-0.5,0.5] rad → 1,651×1,001×101 个离散值；映射为 special tokens（负索引用 `m` 前缀），每步拼接 `τx τy τθ`；推理时从当前 ego pose 累加还原轨迹。
  - 历史与未来轨迹均按 **0.5 s** 间隔采样；教师/学生以自回归 token 生成或直接预测相同格式。
- **三阶段教师**（Qwen3.5-0.8B/2B/4B）：
  1. **Driving-Knowledge Pretraining**：2 epochs，batch 1，lr 1e-5，梯度累积 2；数据 LingoQA / DriveGPT4 / Senna / DriveLM / NuScenes-QA / NuInstruct / DriveLMM；
  2. **Planning-and-Refinement SFT**：base planning 数据 + guidance-conditioned refinement 数据（planner 生成/规则扰动失败轨迹 + guidance + 参考轨迹），2 epochs，batch 4，lr 4e-5；
  3. **Self-Refinement Rejection Sampling**：模型自身 rollout 生成初始轨迹，有问题则构造 guidance 再精修，仅保留满足约束且分数提升的样本；同 SFT 配置 2 epochs/batch4/lr4e-5。
- **Dual-Path On-Policy Self-Distillation (Dual-OPSD)**：
  - 学生 greedy rollout，评测得 PDMS `r`；分数只做路由，不做 scalar reward 优化；
  - `r ≥ s`（s=0.85）：**self-preservation/self-imitation** 保留可靠行为；
  - `r < s`：冻结的 guidance-conditioned teacher 对同一（带 guidance 的）输入给出 token 分布，学生在 **teacher top-k=64** 支持上最小化 **reverse KL**（消融 reverse KL 91.5 vs forward KL 91.0）；
  - 2 epochs，batch 2，epoch1 lr 8e-6、epoch2 lr 2e-6；梯度累积 2；teacher 冻结。
  - 路由阈值消融：0.65→91.1、0.75→91.3、0.85→91.5、0.95→91.2；top-k 16→90.2、64→91.5、256→91.4、full vocab→91.5。
- **推理**：仅学生一次前向，无显式 Reflective Guidance、无迭代精修；输入单前视图像 + ego status + 命令 + 历史轨迹。

---

## 3. 结果

| 指标 | 0.8B | 2B | 4B |
|---|---:|---:|---:|
| NAVSIM v1 PDMS | 89.3 | 90.0 | **91.5** |
| NAVSIM v2 EPDMS | 88.8 | 89.5 | **91.2** |
| Bench2Drive DS | 76.03 | 77.39 | **80.15** |
| Bench2Drive SR | 54.54% | 55.90% | **59.09%** |
| Bench2Drive Efficiency | 183.47 | 174.15 | 212.20 |
| Bench2Drive Comfort | 28.06 | 27.89 | 21.92 |

- **NAVSIM v1 学生 / 教师 / Dual-OPSD**：0.8B 86.3/92.4/89.3；2B 87.4/92.7/90.0；4B 88.4/93.2/91.5（比学生 +3.0/+2.6/+3.1）；4B 子指标 NC 98.9 / DAC 98.0 / TTC 96.7 / CF 100 / EP 86.0。
- **训练阶段消融（4B PDMS）**：SFT 88.1；Pre+SFT 88.5；Pre+SFT+RS 88.4；Pre+SFT+OPSD 90.2；Pre+SFT+RS+OPSD **91.5**（RS 单独略降，但配合 OPSD 再 +1.3）。
- **训练成本（小时 / 10k samples，8×H20）**：SFT 0.11/0.26/0.43；GRPO 5.3/22.3/33.4；OPSD 1.3/1.7/2.4；相对 GRPO 加速 4.1×/13.1×/13.9×；4B 33.4→2.4h（>90%）。总训练三阶段配置不同，论文未给完整 wall-clock 总时长。
- **nuScenes 开环（4B）**：L2 0.41 m avg，collision 0.14% avg。
- **B2D 对比**：4B DS80.15/SR59.09 低于 ORION 77.74/54.62 以上的 S7 头部候选（SparseDriveV2 89.15/70.00、HiP-AD 86.77/69.09、SafeDriveVLA 87.29/68.18 等）；但训练成本是其主要卖点。
- **未报告**：推理延迟、FPS、显存；B2D 传感器 rig/route XML/部署代码；无公开代码/权重。

---

## 4. 对 S7/S5 的判断

**S7：方法 watchlist（Dual-OPSD / 特权反思指导），不是可部署候选。**

- **三无**：无代码、无权重、无 LICENSE；无法评估真实推理/闭环复现；Release Checklist 四项全空；
- 输入为**单前视相机图像** + ego 状态/命令/历史轨迹，无 6V/FOV/K/外参契约；论文 B2D 结果仅表 3，未公开 B2D rig/route XML/agent 代码，无法判断与 S7 fixed-rig 6V 的兼容性；
- 4B VLA 规模，无延迟/显存数据；8×H20 训练成本高；B2D 80.15/59.09 低于现有 S7 头部候选；
- 可借鉴：**训练期特权指导模板化** + **按 PDMS 路由的 dual-path OPSD**（可靠样本自保留、风险样本 top-k reverse-KL 纠正），可用于 S7/S5 后训练或蒸馏，但需要自有代码、权重和真实闭环监督；
- 不替代 AlignDrive/SparseDriveV2/HiP-AD。

**S5：方法参考。**

- 特权指导/反思标注可用于施工区 S5 教师纠错或学生蒸馏；但论文无 work-zone/S5 评测，无 CARLA 代码/权重；不改变 S5 LEAD/PDM-Lite 路线。

---

## 5. CPU-only 校验

`test_reflect_vla_contract.py` 已运行通过（读 paper/repo metadata snapshot，CPU only）：

```text
OK: Reflect-VLA paper/repo/license/contract check (CPU only).
  arXiv 2610.13453v1 (2026-10-09, arXiv nonexclusive, no venue stated); repo 693a45eb has README+2 images only
  no LICENSE, no code/weights; release checklist all unchecked
  Qwen3.5-0.8B/2B/4B Dual-OPSD single front image; NAVSIM v1 89.3/90.0/91.5, v2 88.8/89.5/91.2, B2D DS 76.03/77.39/80.15
  method watchlist; not S7 6V deployable; no local GPU/CARLA
```

事实文件：`repos/ad_models/reflect_vla/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,repo_README.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2610.13453v1、2026-10-09、14 页、作者/单位、paper license、arXiv/PDF 未声明 venue；repo commit `693a45eb`、无 LICENSE、仅 README+2 图、无 code/weights、Release Checklist 全未勾选；
- 方法/模型规模/三阶段教师/Reflective Guidance 四组件/token 化/双路 OPSD 路由/top-k/reverse KL/结果/消融/训练时间；
- 无本地代码/权重/GPU/CARLA。

### 没证明

- 代码/权重发布状态变化、真实 CARLA/B2D 复现、B2D sensor rig/route XML；
- 推理延迟/显存/FPS；6V/fixed-rig 适配；S5 work-zone。

---

## 7. 参考

- <https://arxiv.org/abs/2610.13453>
- <https://github.com/luo-yc17/Reflect-VLA>（commit `693a45eb`，仅 README+2 images）
- <https://luo-yc17.github.io/reflect-vla-web/>
- `repos/ad_models/reflect_vla/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,repo_README.md}`
- `experiments/ad_models/test_reflect_vla_contract.py`
