# DriveWLA：arXiv 2610.17903v2，World-Language-Action MoT 三专家 + Cross-Expert Attention + Flow-GRPO，NAVSIM 92.3/90.1；无公开代码/权重

更新：2026-12-15  
来源：arXiv **2610.17903v2**（v1 2026-10-13，v2 2026-11-30；18 页，8 图，11 表；paper license arXiv nonexclusive-distrib 1.0）、论文 PDF/HTML、arXiv abs。只读/CPU；**无公开代码/权重、未跑 CARLA/GPU/模型**。  
结论先行：DriveWLA 提出 **Mixture-of-Transformers (MoT)** 三专家统一 World-Language-Action 模型：**World Expert**（LTX-Video-2B / DriveLaW-Video 初始化，稀疏时空 VAE 编码 4 帧前视 768×1344，28-block DiT hidden 2048，未来 latent 从高斯噪声初始化，单次前向输出 layer-wise future representations，不解码未来 RGB）；**Language Expert**（冻结 driving-pretrained InternVL3-2B（ReCogDrive checkpoint）+ 28-block VLM Adapter hidden 512，当前前视图 448×448 动态 tiling，取 final hidden states，不做自回归文本解码）；**Action Expert**（28-block DiT hidden 512，flow matching，输出 8 个未来 `(x,y,θ)` waypoint @0.5s=4s，条件为 4 个历史 ego pose @2Hz + 当前 ego state + 导航命令）。**Cross-Expert Attention** 在每层控制可见性：World↔Language 双向，Action 读取两者，Action 不回流；随后 **Flow-GRPO** 用 factorized advantage + variance-based shrinkage 只更新 Action 分支 LoRA（rank16/scale32），推理用确定性 10 步 Euler。论文报告 NAVSIM v1 **PDMS 92.3**（NC99.1/DAC98.8/TTC97.0/Comf100/EP86.4）、v2 **EPDMS 90.1**（NC98.8/DAC97.8/DDC99.7/TLC99.9/EP87.4/TTC98.8/LK97.8/HC98.4/EC82.5）；zero-shot HUGSIM **HD-Score 41.47**、nuScenes **L2 0.94m/col0.09%**；Bench2Drive 仅**开环 recorded observations** L2 1.61m/col1.06%，**不是**闭环保真 DS/SR。无公开代码/权重/project page；HF/GitHub 未发现官方实现；单前视相机，非 fixed-rig 6V；无 CARLA 闭环 agent/work-zone/S5；只做 MoT 跨专家注意力 + Flow-GRPO 方法 watchlist，不是 S7 部署候选。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveWLA: Unifying Future Dynamics and Scene Semantics through World-Language-Action Modeling for Autonomous Driving** |
| arXiv / 状态 | **2610.17903v2**（v1 2026-10-13，v2 2026-11-30；18 页，8 图，11 表；cs.CV/cs.AI/cs.RO）；**arXiv/HTML 未声明会议或录用**；paper license **arXiv nonexclusive-distrib 1.0** |
| 作者/单位 | Shuzheng Wang, Haoxuan Li, Shengzhen Li, Chenxi Wu, Yajing Sun, Lu Hou, Wenyu Liu, Xinggang Wang；华中科技大学、Yinwang Intelligent Technology Co. Ltd. |
| 代码/权重 | **未发现公开官方代码/权重/project page**；arXiv abs/PDF 无代码链接，GitHub 搜索无匹配 repo；无 code LICENSE；未下载权重 |

---

## 2. 方法

- **三专家 MoT**：
  - **World Expert**：初始化自 DriveLaW-Video（built on **LTX-Video-2B**）；video VAE 编码 **4 帧前视 768×1344** 观测；28-block DiT hidden 2048；未来 latent `Z_fut ~ N(0,I)` 与观测 latent 拼在时间维；World blocks 前向产生 layer-wise future predictive representations，直接给 Action 用，无需迭代采样/解码未来 RGB。
  - **Language Expert**：冻结 driving-pretrained **InternVL3-2B**（来自 ReCogDrive）+ 28-block VLM Adapter hidden 512；当前前视图像做 **448×448 动态 tiling**；只取 final-layer hidden states，不生成文本。
  - **Action Expert**：**28-block DiT hidden 512**，flow matching；输出 **8 个 `(x,y,θ)` 未来 waypoints @0.5s（4s）**；条件为 **4 个历史 ego poses @2Hz** + 当前 ego state + 导航命令；action encoder/decoder 轻量 MLP。
- **Cross-Expert Attention**：每个 transformer block 内三专家分别做 Q/K/V projection 后拼接并做带 mask 的 attention；mask 规定 **W↔L 双向**、**Action 读取 W/L**、**Action 不回流 W/L**。消融：完整 90.8；L→W 关 90.1；W→L 关 89.8；A→W/L 开 90.4；W/L→A 关 88.4。
- **Imitation learning**：World DiT + VLM Adapter + Action DiT 联合用 flow-matching BC 训练；**30 epochs，16×A100，global batch 16，lr 3e-5**，cosine decay；VLM/视频 VAE/text encoder 冻结；训练期无辅助 video/text generation loss（轨迹目标经 Cross-Expert Attention 更新 World DiT 与 VLM Adapter）。
- **Flow-GRPO 后训练**：
  - 仅在 IL PDMS<90 的场景上，每个场景采样 **8 条**随机 flow 轨迹；
  - **factorized advantage**：对 NC/DAC/EP/TTC/C 各指标组内标准化（权重 w_NC=w_DAC=2、w_EP=w_TTC=5、w_C=2），再乘 **variance-based shrinkage**，τ=0.1；
  - **8 epochs**，10 stochastic flow steps，step discount γ=0.8，BC 正则 λ_BC=0.1；只更新 Action 分支 **LoRA rank16/scale32**；World/Language/base Action 冻结；
  - 推理去探索噪声，使用 **10 步确定性 Euler**；固定 World future latents/输入/初始噪声时轨迹确定。
- **输入/输出**：Language Expert 用当前单前视相机；World Expert 用 4 帧前视历史；4 个历史 ego pose @2Hz + 当前 ego state + 导航命令；输出 8 waypoint @0.5s（4s，local ego-centric）；无 LiDAR。

---

## 3. 结果

| 项 | 结果 |
|---|---|
| NAVSIM v1 PDMS（12,146 navtest；103,288 navtrain） | **92.3**（NC99.1 / DAC98.8 / TTC97.0 / Comf100.0 / EP86.4） |
| NAVSIM v2 EPDMS（corrected official evaluator + human-reference filtering） | **90.1**（NC98.8 / DAC97.8 / DDC99.7 / TLC99.9 / EP87.4 / TTC98.8 / LK97.8 / HC98.4 / EC82.5） |
| HUGSIM zero-shot 闭环（436 scenarios；non-CARLA 3DGS） | PDMS 54.92 / NC65.80 / DAC95.06 / TTC59.27 / Comf75.78 / RC54.99；HD-Score Avg **41.47**（Easy73.87/Medium47.91/Hard31.41/Extreme15.87）；DriveWLA 用 1 前视相机 |
| nuScenes zero-shot（150 scenes，UniAD L2/col） | L2 avg **0.94m**（1s0.38/2s0.83/3s1.60）；collision avg **0.09%**（0.03/0.03/0.20） |
| Bench2Drive zero-shot | **open-loop recorded observations**：L2 avg **1.61m**（0.77/1.53/2.53）；collision avg **1.06%**（0.34/0.97/1.88）；**不是交互式闭环保真 DS/SR** |
| 专家消融（PDMS） | 完整 IL 90.8；去 World 86.2；去 Language 89.1；冻结 World 88.0；训练 World 90.8 |
| RL 消融（PDMS） | IL 90.8 → 原版 Flow-GRPO 92.1 → 改进版 Flow-GRPO **92.3** |
| 采样步数（IL 90.8 checkpoint） | 1 step 49.2/540ms；5 steps 90.6/810ms；10 steps 90.8/**970ms**；15 steps 90.8/1160ms；20 steps 90.7/1390ms |

- **注意**：上述延迟是在 **IL 90.8 checkpoint** 上测的，**硬件未注明**；92.3 RL checkpoint 延迟未单独报告；无 VRAM/参数总量报告。
- HUGSIM 是非 CARLA 3DGS 闭环模拟器（已有 `HUGSIM_ENV_NOTE.md`）；Bench2Drive 只是开环 recorded-observation 指标（论文 Appendix B.5 明确说明），不能当 B2D 220 闭环 DS/SR 使用。

---

## 4. 对 S7/S5 的判断

**S7：方法 watchlist，不是可部署候选。**

- **无公开代码/权重/License**；论文无 venue；无 CARLA/B2D 交互式闭环 agent；
- 单前视相机 + 4 前视历史帧 + ego pose/state/command，无 6V/fixed-rig FOV/K/外参；无 LiDAR/radar；
- 模型重：InternVL3-2B + LTX-Video-2B + 28-block Action/VLM adapter；IL 训练 16×A100；10 步延迟 970ms（IL checkpoint，硬件未注明），无 VRAM；不适合作为 3090/S7 6V 直接部署候选；
- Bench2Drive 表只是开环 L2/collision，不是闭环 DS/SR；HUGSIM 非 CARLA；不能与 B2D 220 闭环分数混比；
- 可借鉴：**三专家 MoT + 可控 Cross-Expert Attention mask（W↔L、A 只读）**、factorized advantage + variance-based shrinkage 的 Flow-GRPO、Action LoRA 后训练；不替代 AlignDrive/SparseDriveV2/HiP-AD；无 work-zone/S5。

**S5：方法参考。**

- 世界/语言专家交互和 Flow-GRPO 后训练可借鉴到 S5 规划器/教师蒸馏；无 work-zone/S5 评测，不改变 LEAD/PDM-Lite 路线。

---

## 5. CPU-only 校验

`test_drivewla_contract.py` 已运行通过（读 paper snapshot，CPU only）：

```text
OK: DriveWLA paper/license/contract check (CPU only).
  arXiv 2610.17903v2 (2026-11-30, 18 pages, no venue stated, arXiv nonexclusive); no code/weights repo
  MoT World LTX-Video-2B + Language InternVL3-2B + Action DiT; Cross-Expert Attention + Flow-GRPO
  NAVSIM v1 92.3 PDMS / v2 90.1 EPDMS; HUGSIM zero-shot HD 41.47; B2D open-loop L2 1.61/col 1.06%
  single front camera; not 6V/CARLA closed-loop/work-zone; method watchlist
```

事实文件：`repos/ad_models/drivewla/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2610.17903v2、2026-11-30、18 页、作者/单位、paper license、未声明 venue；无代码/权重/project page；
- 方法/三专家/Cross-Expert Attention/Flow-GRPO 细节/结果/消融/延迟表；
- HUGSIM 是 non-CARLA 3DGS、B2D 是开环 recorded observations、单前视非 6V；
- 无本地代码/权重/GPU/CARLA。

### 没证明

- 代码/权重是否发布、实际加载/推理/闭环复现；
- B2D 220 闭环 DS/SR、CARLA 交互能力、延迟硬件/VRAM；
- 6V/fixed-rig 适配、S5 work-zone。

---

## 7. 参考

- <https://arxiv.org/abs/2610.17903>
- <https://arxiv.org/html/2610.17903v2>
- `repos/ad_models/drivewla/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md}`
- `experiments/ad_models/test_drivewla_contract.py`
