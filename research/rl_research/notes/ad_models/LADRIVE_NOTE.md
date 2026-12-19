# LaDrive（Archimedes/Athena RC+valeo.ai/NTUA/Sorbonne ISIR/Crete；冻结 VFM+D 紧凑场景-动作潜空间 world-action model：DINOv2/DINOv3 2Hz 或 V-JEPA 2.1 1Hz 4 层冻结特征→tokenizer C=256→单个 12 blocks/~0.4B 时空 DiT 联合 flow matching 预测未来场景潜变量+自车相对位姿动作；仅单前视相机+导航命令+模仿学习、无感知标注/规划分数监督；NAVSIM v1 PDMS 91.1±0.1、v2 navtest EPDMS 91.3±0.1、navhard 37.4±0.3；HUGSIM zero-shot HD 48.5–48.6、AlpaSim nuPlan 92.7–94.4、Odyssey 36.2–40.7；LaDrive+ 增 25% PhysicalAI-AV 后 HUGSIM 54.3/AlpaSim PAI 61.8；消融联合 tokenizer 91.0/45.7/93.4 优于 raw/recon-only/scene-only；冻结 VFM 优于全微调；论文称代码权重在 GitHub Sta8is/LaDrive，但 2026-12-18 HTTP 404、无公开许可，snapshot 4 元数据文件；paper CC BY 4.0；S7/S5 冻结 VFM 场景-动作潜空间 WAM watchlist）

更新：2026-12-18  
来源：arXiv **2612.25437v1**（提交 2026-12-15；cs.CV；无 comments/journal ref；HTML **18 表/9 图**；PDF 未下载、页数未本地核验；paper **CC BY 4.0**）；7 作者 Efstathios Karypidis、Éloi Zablocki、Alexandre Boulch、Andrei Bursuc、Nikos Komodakis、Matthieu Cord、Spyros Gidaris（Archimedes, Athena Research Center；valeo.ai；National Technical University of Athens；Sorbonne Université, CNRS, ISIR, Paris, France；University of Crete / IACM-FORTH；实习期间完成于 valeo.ai；通讯作者 e.karypidis@athenarc.gr）；论文称实现代码与模型权重在 **`https://github.com/Sta8is/LaDrive`**，但 2026-12-18 访问 **HTTP 404**；GitHub 用户 `Sta8is` 存在并有 15 个公开仓库，无 LaDrive；GitHub 搜索 `LaDrive world-action` total_count **0**；无可用 repo/commit/权重/代码许可；snapshot **4 元数据文件**（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`），无 `code/`、无 `cpu_check_output.txt`；无权重/数据/PDF 下载。

结论先行：多数 WAM 在视频生成器的像素重建潜空间里预测未来，或依赖感知标注/规划分数；LaDrive 反过来**冻结通用 VFM，学习预测空间本身**。输入单前视相机帧（224×448），冻结 DINOv2/DINOv3（2Hz）或 V-JEPA 2.1（1Hz）取 4 层特征（3072/4096 维）；轻量 tokenizer 编码器 `E_phi` 压成 `z_i∈R^{H×W×C}`（默认 C=256，无仿射 BN），解码器 `D_psi` 重建 VFM 特征；**单个 12 blocks 时空 DiT（约 0.4B 可训练参数）**与 tokenizer 端到端联合训练，在统一的场景-动作 token 序列上**联合 flow matching** 预测未来场景潜变量与自车动作（每步动作为相邻帧相对位姿 `Δx,Δy,Δθ`，V-JEPA 1Hz 每 token 拼两动作）；默认 2s 上下文+4s 未来（图像编码器 Nc=4/Np=8，V-JEPA Nc=2/Np=4），输入上下文潜变量+过去动作+自车状态（导航命令/速度/加速度）；时空注意力中空间注意力覆盖帧内视觉+动作 token、时间注意力连接各帧视觉位置与动作；**非对称 readout mask**：动作 token 可看同帧全部视觉 token，视觉 token 不看动作 token；AdaLN 条件于自车状态与噪声级；单一噪声级 t 同时作用于两模态，x-prediction 参数化；损失 `L=L_rec+L_fm^z+L_fm^a`（重建对编码与预测潜变量用 MSE+cosine），对未来视觉潜变量/噪声目标做 stop-gradient，使预测梯度只经上下文潜变量与动作路径进入 tokenizer；推理从高斯噪声单次前向得到未来潜变量与动作，累积位姿差得轨迹。训练：LaDrive 在 NAVSIM navtrain 20 epochs（26,600 steps、batch64、16 GPU）；LaDrive+ 用 V-JEPA 2.1-L 在 navtrain+25% PhysicalAI-AV 片段上 60k steps、32 GPU（25/75 混合，排除 AlpaSim PAI 验证场景）。评测（论文报告，**未实测**）：NAVSIM v1 navtest PDMS / v2 navtest EPDMS / navhard 两阶段 EPDMS；Table 1：LaDrive DINOv2-B **91.1±0.1 / 91.3±0.1 / 37.4±0.3**（NC 99.2±0.1/DAC 98.0±0.1/EP 84.4±0.2/TTC 97.2±0.1/C 100），V-JEPA 2.1-L **91.1±0.1 / 91.3±0.1 / 37.0±1.5**，LaDrive+ **91.3 / 91.4 / 36.0±0.2**；对比 WA-JEPA(4 cam) 91.8/91.7/36.2±2.6、DrivoR 93.1/48.3、Drive-JEPA 93.7/87.8、SimWAM+RL 91.9、RAP 93.8/36.9、UNIVERSE 91.0、SimWAM 90.3/90.2/37.6、SUV 90.8/91.0/36.9；navhard 顶部无标注单相机方法差距≤1.6 EPDMS，但若干更强分数使用感知标签或规划分数监督。闭环 Table 2：DINOv2-B HUGSIM HD/RC **48.5±0.9/58.3±1.1**、Odyssey nr/r **36.2±2.7/40.0±1.8**、AlpaSim nuPlan **92.7±0.3/0.56±0.02**、PAI **47.8±1.8/0.67±0.04**；V-JEPA 2.1-L **48.6±1.2/58.0±1.0、38.9±1.4/40.7±2.8、94.4±0.2/0.85±0.11、52.4±1.0/0.62±0.05**；LaDrive+ **54.3/63.1、39.8/50.1（带 SD route 50.1）、94.5/0.71、61.8/0.71**；对比 WA-JEPA 44.6/56.9、30.9/35.6、89.7/0.50、34.4/0.31；DrivoR 32.5/47.2、91.0/0.63、50.4/0.68；DiffusionDrive 25.6/35.9、87.8/0.43、40.3/0.49；Alpamayo 1 56.0/0.96、1.5 55.3/0.94；Text 称 LaDrive 在 HUGSIM、AlpaSim nuPlan、Odyssey（有无 route 输入）为对比方法最佳。消融 Table 3（NAVSIM PDMS/HUGSIM HD/AlpaSim）：DINOv2-B raw 1-layer 89.4/37.1/92.7、raw 4-layer 89.8/41.6/92.1、recon-only 90.0/40.1/92.9、scene-only 89.5/36.6/92.1、no-scene-loss 87.8/29.2/87.7、**joint 91.0/45.7/93.4**；V-JEPA-L raw 89.8/39.7/90.9、recon 90.6/42.7/94.5、scene-only 90.1/39.1/92.4、**joint 91.0/47.4/94.6**；去 scene loss −3.2 PDMS/−16.5 HD/−5.7 AlpaSim，scene-only 比 joint 低约 9.1 HD。Table 4 backbone：DINOv2-L 90.9/47.0/92.1、DINOv3-B 90.7/45.9/92.2、DINOv3-L 91.0/47.8/92.2、V-JEPA 2.1-B 90.9/48.8/94.1、V-JEPA 2.1-L 91.0/47.4/94.6；经 WA-JEPA 适配的 V-JEPA 加联合 tokenizer 90.6/41.5/94.4（低于原始冻结）。Table 5 冻结 91.0/45.7/93.4 vs 全微调 90.5/42.6/92.2。Table 6 注意力：DINOv2-B readout 91.0/45.7/93.4、no-mask 91.0/46.4/93.4、severed 89.4/38.0/93.2；V-JEPA-L readout 91.0/47.4/94.6、no-mask 91.1/46.3/94.9、severed 89.9/41.6/94.2；latent 维 64 与 256 相当；best-of-10 oracle 93.72 vs 单样本 91.26 PDMS。局限（Sec.9）：刻意极简单前视相机+驾驶命令+无标注模仿，FOV 有限；navhard 仍落后规划分数监督方法；main 结果单样本（best-of-10 需学习 scorer）；多相机/route conditioning/闭环微调留未来；无代码/权重可访问（404）；无 LiDAR/radar/6V；非 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD；无安全认证。**S7/S5 冻结 VFM+联合场景-动作潜空间 WAM watchlist**，不是策略/教师。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **LaDrive: End-to-End Driving Can Be Simpler Than You Think with World-Action Models** |
| arXiv/状态 | **2612.25437v1**（2026-12-15；cs.CV；无 comments/journal ref；HTML **18 表/9 图**；PDF 未下载；paper **CC BY 4.0**） |
| 作者/单位 | Efstathios Karypidis、Éloi Zablocki、Alexandre Boulch、Andrei Bursuc、Nikos Komodakis、Matthieu Cord、Spyros Gidaris；Archimedes, Athena Research Center / valeo.ai / NTUA / Sorbonne Université, CNRS, ISIR / University of Crete, IACM-FORTH |
| 代码/许可 | 论文称代码+权重 `https://github.com/Sta8is/LaDrive`，2026-12-18 **HTTP 404**；GitHub 用户 Sta8is 15 个公开 repo 无 LaDrive；GitHub 搜索 `LaDrive world-action` total 0；无可用 repo/commit/权重/代码许可；snapshot 4 元数据文件（`FACTS.json`、`repo_audit.json`、`ABSTRACT.md`、`SOURCE.md`），无 `code/`、无 `cpu_check_output.txt` |
| 方法/评测 | 冻结 VFM（DINOv2/DINOv3 2Hz 或 V-JEPA 2.1 1Hz，4 层）+ tokenizer C=256 + 12-block/~0.4B 时空 DiT；场景+动作联合 flow matching（x-pred、stop-grad、readout mask）；NAVSIM v1/v2、navhard、HUGSIM、AlpaSim nuPlan/PAI、Odyssey |

---

## 2. 方法/结果（论文 HTML v1，未实测）

- **冻结 VFM/Token 化**：图像编码器 DINOv2/DINOv3（2Hz）或视频编码器 V-JEPA 2.1（1Hz，two-frame tubelets）；4 层特征拼接（DINOv2-B 3072-d；V-JEPA 2.1-L 4096-d）；tokenizer `E_phi` 压到 C=256（BN 无仿射），`D_psi` 重建 VFM 特征，与 predictor 端到端联合训练。
- **联合世界-动作建模**：单个 12 blocks 时空 DiT（~0.4B 可训练参数）；每个 feature step 含视觉潜变量 `z_i` + 自车动作 token（相邻帧相对位姿 `Δx,Δy,Δθ`，最后上下文帧系；V-JEPA 1Hz 每 token 拼两动作）；2s 上下文+4s 未来（Nc=4/Np=8 图像，Nc=2/Np=4 V-JEPA）；空间注意力（帧内视觉+动作）、时间注意力（跨帧视觉位置与动作）、AdaLN（自车状态+噪声）、非对称 readout mask（动作看视觉、视觉不看动作）；共享噪声级 t 的联合 flow matching（x-prediction），`L=L_rec+L_fm^z+L_fm^a`；重建用 MSE+cosine（编码与未来潜变量）；未来视觉潜变量/噪声目标 stop-gradient；推理从噪声单次前向，轨迹为位姿差累积。
- **训练/评测**：LaDrive 20 epochs NAVSIM navtrain（26,600 steps/batch64/16 GPU）；LaDrive+ V-JEPA 2.1-L 在 navtrain+25% PhysicalAI-AV（60k steps/32 GPU，25/75 混合，排除 AlpaSim PAI val）；评测 NAVSIM v1 navtest PDMS、v2 navtest EPDMS、navhard 两阶段 EPDMS（3 seeds mean±std；LaDrive+ 单次）；闭环 HUGSIM 436 场景（80/157/96/103 难度）、AlpaSim nuPlan 1,485 场景（非线性 MPC）/PAI 441 场景（线性 MPC）、Odyssey 100 场景 200s 非反应/反应；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD。
- **结果表**：Table 1/2/3/4/5/6 数值见上（全部已核）；核心：NAVSIM DINOv2-B 91.1/91.3/37.4、V-JEPA-L 91.1/91.3/37.0、LaDrive+ 91.3/91.4/36.0；HUGSIM zero-shot 48.5–48.6 HD、LaDrive+ 54.3；AlpaSim nuPlan 92.7–94.5、PAI 47.8–61.8；Odyssey nr/r 36.2–39.8/40.0–50.1；联合 tokenizer 优于 raw/recon-only/scene-only/no-scene；冻结优于全微调；severed mask 显著下降；latent 64 与 256 相当；best-of-10 oracle 93.72 vs 91.26。
- **局限**：Sec. 9 及评测范围（单前视相机 224×448、无 LiDAR/radar/6V；无标注模仿；navhard 落后规划分数监督；单样本主结果；route conditioning 初步；无真实车/安全认证；无代码/权重 404）；外部 VFM/基准/数据未下载。

---

## 3. 代码/许可/审计/边界

1. **许可**：paper **CC BY 4.0**；无可用 code/weights repo/license（GitHub `Sta8is/LaDrive` 2026-12-18 HTTP 404）；外部 VFM（DINOv2/DINOv3/V-JEPA 2.1）、NAVSIM/NAVSIM-v2/HUGSIM_garage/Alpasim_garage/Odyssey/PhysicalAI-AV 数据与各基线代码/权重各自条款；无代码可再分发。
2. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（Sections 1–9、Tables 1–18、figures 1–9）与 GitHub URL/用户/搜索元数据；snapshot 4 元数据文件；无 `code/`、无 `cpu_check_output.txt`；无代码/权重/数据/PDF 下载；无 GPU/CUDA/CARLA；无 `__pycache__`/`.pyc`；`test_ladrive_contract.py` 通过。
3. **边界**：论文声称代码/权重公开但当前 URL 404；依赖冻结外部 VFM 与多基准环境；无固定 rig 6V+5 radar/LiDAR、无 CARLA0.9.16/B2D0.0.4/S5 runtime/LEAD；非策略/教师。

---

## 4. 对 S7/S5 的判断

**S7/S5：冻结 VFM+联合学习场景-动作潜空间 WAM watchlist，不是部署候选/教师。**
- 可借鉴：保持通用 VFM 冻结、在冻结特征上学习预测潜空间（而非微调/像素重建）；tokenizer 与单一时空 DiT 联合 flow matching 同时监督未来场景与自车动作（stop-gradient 防 tokenizer 泄漏 target）；非对称 action→scene readout mask；重建损失保信息；多基准（NAVSIM/HUGSIM/AlpaSim/Odyssey）与 zero-shot 泛化/消融设计（raw vs recon vs scene-only vs joint、冻结 vs 微调、backbone 对比、latent 维）；单相机 annotation-free imitation 设定。
- 不可直接用于 S7/S5：代码/权重 URL 404，无可用实现/许可；外部 VFM/数据/benchmark 未下载；仅单前视 224×448、无 LiDAR/radar/6V；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 work-zone/LEAD；navhard 仍落后规划分数监督、主结果单样本、无真实车/安全认证；**不改 S7 AlignDrive→SparseDriveV2→HiP-AD 顺序、SafeDriveVLA fallback 或 S5 LEAD/CaRL 教师路线。**

---

## 5. 校验

`experiments/ad_models/test_ladrive_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- 快照仅 4 元数据文件（`ABSTRACT.md`、`FACTS.json`、`SOURCE.md`、`repo_audit.json`）；无 `code/`、无 `cpu_check_output.txt`；无 `__pycache__`/`.pyc`。
- 事实文件：`repos/ad_models/ladrive/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.25437v1（2026-12-15，cs.CV，HTML 18 表/9 图，paper CC BY 4.0，7 作者 valeo.ai/Archimedes/Athena RC/NTUA/Sorbonne/University of Crete）；论文声称代码/权重 GitHub `Sta8is/LaDrive` 2026-12-18 HTTP 404、用户 15 个公开 repo 无 LaDrive、GitHub 搜索 0；snapshot 4 元数据文件。
- 方法（冻结 VFM、tokenizer C=256、12-block/~0.4B 时空 DiT、统一场景-动作 token、联合 flow matching、readout mask、stop-grad、重建损失）、Tables 1–18/Figures 1–9 关键数值、局限与保守 watchlist 边界；未实测。

### 没证明

- 代码/权重/checkpoint 复现、Frozen VFM/NAVSIM/HUGSIM/AlpaSim/Odyssey 运行、Tables 1–18/图1–9 复现、16/32 GPU 训练与推理延迟、LaDrive/LaDrive+ 真实权重、CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 迁移或安全认证；**未实测**。
