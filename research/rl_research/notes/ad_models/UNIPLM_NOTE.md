# UniPLM（arXiv 2612.28074v1；浙大/Udeer.AI；1B 轻量 VLM 解耦联合做未来帧生成+轨迹规划+场景推理：InternVL3-1B/UniLIP 初始化 + SANA-0.6B DiT 世界模型 + World Prior Query 注入 + Physical Quantity Encoder + DP-SFR；NAVSIM navtest 89.7 PDMS（NC 99.1/DAC 96.9/TTC 95.9/EP 84.1）/ 前视 FID 6.1；8×A100 预训练 PhysicalAI 306,152 clips/1,700h、8×RTX4090 NAVSIM 60 epochs；paper arXiv nonexclusive-distrib 1.0；无公开代码/权重/项目页，snapshot 4 metadata files only；S7/S5 VLM 世界-动作解耦 watchlist）

更新：2026-12-18  
来源：arXiv **2612.28074v1**（提交 2026-12-17；cs.CV；无 comments/journal ref；HTML **7 表/8 图**；PDF 未下载、页数未本地核验；paper **arXiv nonexclusive-distrib 1.0**）；6 作者 **Weixuan Qiao**、**Zichao Dong**、**Xiaolu Liu**、**Xin Zhan**、**Junbo Chen**、**Jianke Zhu**；**Zhejiang University；Udeer.AI**；无项目页/自有代码 URL；仅外部链接 **`https://github.com/OpenDriveLab/OpenScene`** 与 **`https://huggingface.co/datasets/nvidia/PhysicalAI-Autonomous-Vehicles`**；2026-12-18 GitHub 精确标题/UniPLM driving 搜索 **0**；snapshot **4 元数据文件**（无 `code/`、`cpu_check_output.txt`、`commits.txt`）；无代码/权重/数据/PDF 下载。

结论先行：现有 VLM 驾驶模型缺物理 grounding、串行 VLM→世界模型→规划器架构推理延迟高；UniPLM 在**单个轻量 VLM 骨干**内以并行解耦分支联合做未来场景生成、轨迹规划和场景推理/解释：① InternVL3-1B（300M InternViT + Qwen2.5 LLM，UniLIP 初始化）；② **Physical Quantity Encoder** 将 ego status/相机标定/历史轨迹/未来轨迹（未来轨迹仅世界模型训练时 1_WM=1）归一化+位置编码+MLP 投到 VLM 隐空间；③ **World Prior Query** 可学习 `Q_world∈R^{Nq×D}` 在世界模型训练时聚合时空动态，再在动作模型 cross-attention 注入先验，**规划时无需等像素级帧生成**；④ 世界模型 **SANA-0.6B DiT**（6 层 Qwen LLM adapter 产 conditioning）flow matching 条件未来帧生成；**DP-SFR**：训练 Dynamics-Aware Velocity Loss 用相邻 GT latent 运动图加权高运动 token；推理 Adaptive Latent-Frequency Perturbation 用 Laplacian 高频掩码+时间衰减随机扰动注入 latent ODE（不解码像素）；⑤ **Diffusion-based Action Model**：Truncated Diffusion Policy，32 个聚类 anchor、3 层迭代 DiT、推理 3 denoising steps；每层：VLM-Guided Deformable Cross-Attention 把 3D waypoint 按内外参投影到多相机平面采 VLM feature、World Prior Injection 与 `Q_world` cross-attn、Physical Query Alignment 与物理 query cross-attn 做运动学门控；winner-takes-all anchor 分配（最近 GT 轨迹）、Focal Loss 模式分类 + 仅获胜 anchor L1 回归，confidence 选最终轨迹；⑥ LM head 冻结用于 VQA/驾驶解释，adapter 保持通用 VLM 能力。训练：PhysicalAI-Autonomous-Vehicles 306,152 clips×20s≈**1,700h**/25 国、2Hz 图像流（两时间戳 448×896）+ego status+历史到目标轨迹，8×A100、batch512、Adam LR2e-4→1e-5 cosine；NAVSIM navtrain 动作微调 **60 epochs**、8×RTX4090、batch16、LR1e-4→1e-5、32 anchors、3 denoising steps。结果（论文 HTML v1，**未实测**）：**NAVSIM navtest UniPLM-1B 89.7 PDMS**（NC99.1/DAC96.9/TTC95.9/Comf100/EP84.1）— RL-free 最高，超 ReCogDrive-8B-IL 86.5（+3.2）、DriveLaw 89.1（+0.6）、PWM 88.1（+1.6）、WoTE 88.3、DiffusionDrive 88.1（+1.6）、Hydra-MDP 86.5、Epona 86.2；**PhysicalAI 前视未来帧 FID 6.1** vs Vista 6.4、Epona 7.1、DriveDreamer 49.6；通用 VLM：SEED 75.0、MM-Vet 62.2、MMMU 48.7、MMBench 80.7（≈/略超 InternVL3-1B）。Table 4 动作消融：Baseline 83.7 → +Physical Query Align 86.5 → +VLM-Guided DCA 87.8 → +World Prior Injection Base 89.2 → DP-SFR 89.7；Table 5 视觉上下文：Full 7 相机 88.9、Front Only 89.3、**Front+Cross 3 相机 89.7**（规划最优）；Table 6 生成训练视角：7 相机 FID 11.3、3 相机 8.6、**单前视 6.1**；Table 7 保真：MSE-only 7.8→+Dynamics-Aware 6.9→+Adaptive LFP 6.1。**审计 caveat：论文声称高效且避免串行推理延迟，但 HTML 中没有测得 latency/FPS/FLOPs/参数量/显存数据（只有 3 DiT 层/3 denoising steps/解耦架构与定性描述）；NAVSIM 为 non-reactive 评测；无 CARLA/实车；无代码/权重/License。** 局限：小目标文字（路牌）因 latent 分辨率不可读；>4s 自回归生成误差累积/远场几何漂移；无 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD。**S7/S5：VLM 世界模型-动作解耦/世界先验注入/物理编码 watchlist；不是策略/教师，does not change AlignDrive→SparseDriveV2→HiP-AD order、SafeDriveVLA fallback 或 S5 LEAD/CaRL teacher route。**

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **UniPLM: Unified Physical Language Model for Autonomous Driving** |
| arXiv/状态 | **2612.28074v1**（2026-12-17；cs.CV；无 comments/journal ref；HTML **7 表/8 图**；PDF 未下载；paper **arXiv nonexclusive-distrib 1.0**） |
| 作者/单位 | Weixuan Qiao、Zichao Dong、Xiaolu Liu、Xin Zhan、Junbo Chen、Jianke Zhu；Zhejiang University；Udeer.AI |
| 项目/代码/许可 | 无项目页/代码/权重 URL；外部链接仅 `https://github.com/OpenDriveLab/OpenScene`、`https://huggingface.co/datasets/nvidia/PhysicalAI-Autonomous-Vehicles`；2026-12-18 GitHub 精确标题/UniPLM driving 搜索 0；无 repo/commit/LICENSE；paper arXiv nonexclusive-distrib 1.0；外部 InternVL3-1B/UniLIP/SANA-0.6B/Qwen2.5/InternViT、NAVSIM/nuPlan/OpenScene、PhysicalAI-AV、基线 checkpoints 各自条款；snapshot 4 元数据文件 |
| 方法/评测 | InternVL3-1B（300M InternViT+Qwen2.5，UniLIP 初始化）+ SANA-0.6B DiT 世界模型 + 6 层 Qwen adapter + flow matching + 运动感知速度损失 + Adaptive LFP；Physical Quantity Encoder；World Prior Query 注入；Truncated Diffusion action（32 anchors、3 层 DiT、3 denoising steps、VLM-guided DCA、WPP cross-attn、物理 query gate、WTA Focal+L1）；NAVSIM navtest PDMS + PhysicalAI 前视 FID + SEED/MM-Vet/MMMU/MMBench；8×A100 + 8×RTX4090；无实测延迟 |

---

## 2. 方法/结果（论文 HTML v1，**未实测**）

- **架构**：InternVL3-1B（Qwen2.5 LLM + 300M InternViT）经 UniLIP 初始化；世界模型 DiT 取 InternVL3-1B 6 层 LLM 权重作 adapter，DiT 骨干 SANA-0.6B；Physical Quantity Encoder 处理 P={ego status, calibration, historical trajectory, future trajectory}，归一化+MLP→D 维；1_WM 控制 future trajectory 仅 WM 训练启用；World Prior Query 可学习 Nq×D 同时服务世界模型聚合与动作模型 cross-attn；flow matching `z_t=(1−t)z_0+tε`；Dynamics-Aware Velocity Loss 用相邻 GT latent 归一化 motion map 加权；Adaptive LFP 用 Laplacian 阈值 τ 高频 mask+γ_t 随机扰动；动作模型 truncated diffusion 32 anchors、L=3 DiT、3 denoising steps；DCA 按相机内外参投影 3D waypoint 采 VLM feature；WPP 注入 Q_world；物理 query 对齐；WTA Focal+L1；冻结 LM head 做 VQA/解释。
- **训练/数据**：PhysicalAI-Autonomous-Vehicles 306,152 clips×20s≈1,700h/25 国、2Hz 图像流（两时间戳 448×896）+ego status+历史到目标轨迹；8×A100、batch512、Adam cosine LR2e-4→1e-5；NAVSIM navtrain 动作微调 60 epochs、8×RTX4090、batch16、LR1e-4→1e-5、32 anchors、3 denoising steps；**HTML 未报告 inference latency/FPS/FLOPs/参数量/显存**。
- **Table 1 NAVSIM navtest**：Human 94.8；**UniPLM-1B 89.7（NC99.1/DAC96.9/TTC95.9/Comf100/EP84.1）**；DriveLaw 89.1（NC99.0/DAC97.1/TTC96.7/Comf100/EP81.3）；WoTE 88.3；PWM 88.1；DiffusionDrive 88.1（EP82.2）；Resim 86.6；Hydra-MDP-V8192-W-EP 86.5；ReCogDrive-8B-IL 86.5；Epona 86.2；World4Drive 85.1；LAW 84.6；TransFuser 84.0；PARA-Drive 84.0；UniAD 83.4；InternVL3-8B 83.3；QwenVL2.5-8B 83.3；DrivingGPT 82.4；VADv2 80.9；AutoVLA-3B 80.5。论文自述 RL-free SOTA：+3.2 vs ReCogDrive-8B-IL、+1.6 vs PWM/DiffusionDrive、+0.6 vs DriveLaw，NC/EP 最高。
- **Table 2 未来帧 FID（PhysicalAI 前视）**：DriveGAN 69.3；DriveDreamer 49.6；DrivingGPT 11.9；FSDrive 9.7；Epona 7.1；Vista 6.4；**UniPLM-1B 6.1**。
- **Table 3 通用 VLM**（UniPLM-1B vs BLIP3-o-4B/InternVL3-1B）：SEED 75.0 vs 73.8/75.0；MM-Vet 62.2 vs 60.1/62.2；MMMU 48.7 vs 46.6/48.2；MMBench 80.7 vs 78.6/80.6。
- **Table 4 动作消融（NC/DAC/TTC/Comf/EP/PDMS）**：Baseline 97.3/94.7/93.0/99.5/76.2/83.7；+Physical Query Align 98.1/95.6/95.2/99.8/79.2/86.5；+VLM-Guided DCA 98.3/96.8/96.1/100/80.4/87.8；+World Prior Injection Base 98.9/97.4/95.7/100/82.0/89.2；DP-SFR 99.1/96.9/95.9/100/84.1/89.7。
- **Table 5/6/7**：规划视角 Full 7 相机 88.9、Front Only 89.3、**Front+Cross 3 相机 89.7**；生成训练视角 7 相机 FID 11.3、3 相机 8.6、**单前视 6.1**（论文称多视角容量稀释）；FID 消融 MSE 7.8→Dynamics-Aware 6.9→Adaptive LFP 6.1。
- **局限/审计**：小目标文字（路牌）latent 分辨率不足不可读；>4s 自回归生成累计误差/远场几何漂移；论文只报 NAVSIM 非反应式评测、无 CARLA/实车；尽管强调低延迟，**HTML 无实测 latency/吞吐/FLOPs**；1B 骨干外还有 SANA-0.6B DiT/InternViT；8×A100+8×RTX4090 训练；无代码/权重/License；**未实测**。

---

## 3. 代码/许可/审计/边界

1. **代码可用性**：无公开 UniPLM repo/code/weights/project page；abs/HTML 无自有代码 URL；仅外部 OpenScene GitHub 与 PhysicalAI HF 数据集链接；2026-12-18 GitHub 精确标题/UniPLM driving 搜索 0；无 code-release 声明；snapshot 4 metadata files only。
2. **许可**：paper **arXiv nonexclusive-distrib 1.0**；无 repo/权重 LICENSE；外部 InternVL3-1B/UniLIP/SANA-0.6B/Qwen2.5/InternViT、NAVSIM/nuPlan/OpenScene、NVIDIA PhysicalAI-Autonomous-Vehicles、基线 checkpoints 各自条款，未下载；无权重/数据/PDF。
3. **CPU-only 审计（2026-12-18）**：arXiv v1 abs/HTML（7 表/8 图）+ GitHub 精确标题/UniPLM 搜索 + 代码发布声明审计；snapshot 4 metadata files only；无代码可执行；无 UniPLM/InternVL3/UniLIP/SANA/NAVSIM/PhysicalAI/GPU/CUDA/CARLA 运行；无 `__pycache__`/`.pyc`/`.pytest_cache`；`test_uniplm_contract.py` 通过。
4. **边界**：多视角相机+文本+物理状态 VLM 世界-动作模型，不是 CARLA0.9.16/B2D0.0.4 环境/策略；无 LiDAR/radar、非 S7 fixed-rig 6V+5 radar/LiDAR；无 S5 work-zone/LEAD；不改 S7/S5 路线。

---

## 4. 对 S7/S5 的判断

**S7/S5：VLM 世界模型-动作解耦 + World Prior Query 注入 + 物理量编码 + flow-matching/DP-SFR 生成 watchlist；不是部署候选/教师。**
- 可借鉴：并行解耦世界模型与动作模型，用可学习 world query 把世界模型动力学注入 planner 而无需推理期生成像素；Physical Quantity Encoder 把 ego status/标定/历史/未来轨迹投到 VLM 空间；VLM-guided deformable cross-attn 把 3D waypoint 投到多相机平面；DP-SFR 训练运动感知 loss 与推理 latent 高频扰动；冻结 LM head 保留通用 VQA/解释。
- 不可直接用于 S7/S5：无公开代码/权重/License；1B VLM+SANA-0.6B DiT、8×A100/8×RTX4090 训练，权重/PhysicalAI-AV/NAVSIM 未下载；输入 multi-view camera+text+物理状态、无 LiDAR/radar、非 S7 fixed-rig 6V+5 radar/LiDAR、非 CARLA0.9.16/B2D0.0.4；NAVSIM 非反应式评测、无 CARLA 闭环/实车；**未报告 latency/FPS/FLOPs**，低延迟声明未经验证；小文字不可读、>4s 漂移；无 S5 work-zone/LEAD；**未实测**。
- **does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route.**

---

## 5. 校验

`experiments/ad_models/test_uniplm_contract.py` 已运行通过（CPU-only；无 GPU/CUDA/CARLA/权重/数据）：
- snapshot 仅 4 元数据文件：`repos/ad_models/uniplm/{ABSTRACT.md,FACTS.json,SOURCE.md,repo_audit.json}`；无 `code/`、无 `cpu_check_output.txt`、无 `commits.txt`；无权重/数据/PDF；无 `__pycache__`/`.pyc`。
- 断言覆盖 arXiv/许可/作者/单位/无 repo/GitHub 搜索 0/外部链接、Tables 1–7 关键数值、无 latency 报告 caveat、局限、S7/S5 路线不变。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.28074v1（2026-12-17，cs.CV，7 表/8 图，paper arXiv nonexclusive-distrib 1.0，6 作者 Zhejiang University/Udeer.AI）；无项目页/自有代码 URL，仅外部 OpenScene/PhysicalAI 链接；GitHub 精确标题/UniPLM 搜索 0；snapshot 4 元数据文件；未实测。
- UniPLM 解耦架构、世界先验注入、物理编码、DP-SFR、Tables 1–7 关键数值、无 latency 实测 caveat、局限与 S7/S5 watchlist；未实测。

### 没证明

- 任何 UniPLM/InternVL3/UniLIP/SANA/NAVSIM/PhysicalAI 运行、权重加载、训练/推理、Tables 1–7 或 Figures 1–8 复现、latency/FPS/FLOPs 复测、任何 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD 集成或真实车/安全认证；**未实测**。
