# NegWAM：统一 World-Action Model 的负样本安全后训练（离线近专家失败轨迹作 repulsive anchors + scene-conditioned rider tokens；NAVSIM v2.2 修正后 navhard 36.3/navtest 90.3，HUGSIM zero-shot RC45.1/HD30.6；单前视 256×448、非 CARLA；Apache-2.0 repo+CPU 静态检查；safety post-training watchlist）

更新：2026-12-16  
来源：arXiv **2611.08111v2**（v2 2026-12-12，v1 2026-11-05；15 页/11 图/8 表；cs.RO 主类/cs.CV；paper **CC BY 4.0**；无 venue/录用声明）；公开 repo **`Zizizi-hao/NegWAM`** commit **`7ef835ed078588a95326530b438a62522b695fb6`**（2026-11-23，205 files，root **Apache-2.0**）；repo 全量 snapshot（205 files）+ **CPU-only AST/环境/config/脚本静态检查**；HF 权重/修正结果文件、Wan2.2-TI2V-5B、NAVSIM/OpenScene/nuPlan 数据未下载；无 torch/GPU/NAVSIM/HUGSIM 运行；结果均论文报告（**未实测**）。  
结论先行：World-Action Models（WAMs）联合建模未来场景和驾驶动作，但动作学习主要由专家轨迹 flow-matching 模仿主导，对“几何上接近专家但实际不安全”的替代轨迹约束不足；更强世界建模本身不等于明确安全边界。NegWAM 是统一 WAM 的 **safety post-training** 框架：Stage1 从 Wan2.2-TI2V-5B 视频骨干在 navtrain（103K samples）flow-matching 预训练 100K steps（4×H100，22h/88GPU-h）；Stage2 **离线挖掘近专家失败轨迹**（用 cached offline EPDMS evaluator 标注 zero-EPDMS 失败，仅训练挖掘、推理无 scorer），同时做 (1) **repulsive anchors**：在动作轨迹空间以 hinge/repulsion 推开预测（默认 λ_rep=100、α=0.9），(2) **scene-conditioned rider tokens**：把专家轨迹与负轨迹作为 rider tokens 经共享 attention 送入 compatibility head 学习场景–轨迹兼容性（λ_compat=0.1、temperature0.1、hidden256）；总损失=flow-matching latent+action+repulsion+compatibility；**推理时移除 rider 分支和 compatibility head**，无额外推理模块/显存。训练 Stage2 10K steps（4×H100，2h/8GPU-h；lr1e-6，5K 处 ×0.5；AdamW β0.9/0.95、wd0.1、per-GPU batch1/global4）。配置：**单前视相机 256×448 + 4 帧历史 ego poses→4s 未来轨迹=8 waypoints@0.5s（2Hz）**；action_dim30、future_action_steps8、history4、future_image_indices[1,3,5,7]、used_action_channel_ids[0,1,2]；模型大小6241.81MB/峰值显存14029.08MB；延迟877.86ms/1.14FPS vs DriveWAM871.35ms/1.15FPS（+6.51ms/0.75%）。**结果（论文，未复现）**：**NAVSIM v2 navhard 修正官方v2.2 Table I** NegWAM **EPDMS36.3** 为 scorer-free WAM 最高（vs pretrained DriveWAM33.8=+2.5/+7.4%相对，摘要印7.3%；vs BeyondDrive35.1=+1.2/+3.4%；vs EponaV2 36.1=+0.2/+0.6%；VLA-based SpanVLA40.1更高但类别不同）；**navtest Table II/VIII** NegWAM **EPDMS90.3**（NC98.2/DAC98.4，SV；vs DriveWAM89.2/BeyondDrive89.7/Latent-WAM89.3/DriveFuture89.9/Discrete-WAM90.4，与最强学习法竞争）；**HUGSIM zero-shot Table III**（无 benchmark fine-tune）NegWAM **RC45.1/HD-Score30.6** vs DriveWAM43.6/27.2（RC+3.4%/HD+12.5%相对）；分难度 RC E/M/H/X 90.3/32.8/31.2/26.1、HD 81.7/15.8/14.2/10.8，收益集中在 Easy，其余三档更低；总RC/HD为表内最高（UniAD41.6/30.0；VAD28.6/13.2）。**消融 Table IV navhard**：pretrained33.8→standard post-training control34.3→+repulsive anchors35.2→+rider only34.8→both **36.3**；超参 lr5e-7 35.8/2e-6 31.1；λrep50 35.0/150 34.1；λcompat0.05 34.9/0.2 35.3。**重要评估修正**：README 2026-11-23 与论文 v2 将先前报告 **navhard40.4→36.3、navtest93.3→90.3**，原因是生成 metric cache 时 **NumPy 版本差异**影响 NAVSIM 分数（修正缓存用 NumPy1.26.4，原 navtest cache 用1.23.4；ViRA issue#5/NAVSIM issue#136；原结果归档 commit600a6697...、修正结果 commit0492441c...）；README 称修正结果的 exact NAVSIM revision 与评估依赖版本仍 pending；v1（2026-11-05）为40.4/93.3，v2（2026-12-12）为36.3/90.3。**代码级审计/CPU检查**：repo 205 files（135 Python AST解析通过）、Apache-2.0、完整 snapshot；`NegwamAgent(AbstractAgent)` trajectory_sampling time_horizon4/interval_length0.5、`get_sensor_config()` 用 `SensorConfig.build_no_sensors()`（读预缓存 NAVSIM features）；`NegwamConfig` height256/width448、future_action_steps8、history4、enable_compat_head=False、checkpoint/预训练路径为 `xxx/...`；`environment.yml` pin Python3.10、torch2.9.0+cu129、torchvision0.24.0+cu129、torchaudio2.11.0+cu129、nuplan-devkit2.0.0、pytorch-lightning2.6.5、ray2.55.1、transformers4.55.2、diffusers0.36.0、numpy2.2.6；README 需 CUDA12.9 + 单独 `flash-attn==2.8.3 --no-build-isolation`，`modules/model.py` 直接 import flash_attn_interface/flash_attn；eval 脚本 navhard/navtest 用 torchrun **3 nodes×8 GPUs（24 ranks）** 且 `xxx/` 占位路径/checkpoint；README roadmap 标 inference/eval、data prep、pretrained checkpoints 已发布 [x]，training code 与 HUGSIM closed-loop [ ] 未发布，但 repo 实际含 `negwam_loss.py`、`run_training_negwam*.py`、`default_training_negwam.yaml`、`run_negative_traj_create.py`（完整性未验证、无GPU运行）；**negwam agent 无 CARLA import**；HF 权重/修正结果、Wan2.2-TI2V-5B、NAVSIM/OpenScene/nuPlan 数据未下载。**边界/局限**：单前视256×448+ego poses 的 NAVSIM/HUGSIM 模型，非 CARLA/fixed-rig6V 1600×900+LiDAR/radar；需 CUDA12.9/torch2.9/flash-attn2.8.3、4×H100训练、模型6.24GB/峰值14.03GB，本机8GB不可跑；eval 脚本占位路径+3×8 GPU；README training roadmap 与 repo 部分训练脚本不一致；v1→v2 分数因 NumPy cache 修正；无 S5 work-zone/LEAD 语义；未实测；**S7/S5 安全后训练/负样本挖掘 WAM watchlist**（对 S7/S5 近专家失败轨迹利用、repulsive anchor+rider token 安全后训练有方法参考；不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线）。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Reinforcing End-to-End Autonomous Driving Safety via Negative-Aware Planning in a Unified World-Action Model** |
| arXiv/状态 | **2611.08111v2**（v2 2026-12-12/v1 2026-11-05；15 页/11 图/8 表；cs.RO/cs.CV）；paper **CC BY 4.0**；无 venue/录用声明 |
| 作者/单位 | Zihao Zhang（东南大学/深圳零一研究院）、Xinyu Zhang、Bing Zeng（东南大学）、Xingyu Chen（广西大学）、Zhenning Li（澳门大学）、Bin Yu（北京航空航天大学）、Ziyuan Pu*（东南大学） |
| 代码/权重 | **公开 repo** `Zizizi-hao/NegWAM` commit `7ef835ed078588a95326530b438a62522b695fb6`（2026-11-23；205 files；Apache-2.0）；snapshot 全代码；HF 权重/结果文件 `Zizizi-hao/NegWAM`（修正 commit0492441c...；原归档600a6697...）未下载；NAVSIM/OpenScene/nuPlan、Wan2.2-TI2V-5B 未下载 |
| 环境 | Python3.10、torch2.9.0+cu129、torchvision0.24.0+cu129、nuplan-devkit2.0.0、pytorch-lightning2.6.5、ray2.55.1、transformers4.55.2、diffusers0.36.0、numpy2.2.6；CUDA12.9；flash-attn2.8.3 单独装 |

---

## 2. 方法/结果

- **Stage1**：Wan2.2-TI2V-5B WAM 预训练（navtrain 103K；100K steps；4×H100 22h/88GPU-h）。
- **Stage2**：离线近专家失败挖掘（offline EPDMS zero-EPDMS 失败，仅训练）→ repulsive anchors（λrep100/α0.9）+ scene-conditioned rider tokens/compat head（λcompat0.1/τ0.1/hidden256）；10K steps 4×H100 2h/8GPU-h；推理丢弃 rider 分支/compat head。
- **结果（论文，未复现）**：

| 基准 | NegWAM | 对照 |
|---|---|---|
| NAVSIM v2 navhard 修正v2.2 | **EPDMS 36.3** | DriveWAM33.8/BeyondDrive35.1/EponaV236.1；SpanVLA40.1（VLA类） |
| NAVSIM v2 navtest 修正 | **EPDMS 90.3**（NC98.2/DAC98.4） | DriveWAM89.2/BeyondDrive89.7/Discrete-WAM90.4/Human94.4 |
| HUGSIM zero-shot | **RC45.1/HD30.6**（Easy收益大） | DriveWAM43.6/27.2；UniAD41.6/30.0 |
| 消融 navhard | **36.3**（both） | baseline33.8/control34.3/repulsion35.2/rider34.8 |

- **修正**：v1 navhard40.4/navtest93.3 → v2 36.3/90.3；原因 NumPy cache 版本（1.26.4 vs1.23.4）；README 2026-11-23 更新；评估依赖/NAVSIM revision 对修正结果仍 pending。
- **效率**：6241.81MB模型/14029.08MB峰值显存；877.86ms/1.14FPS vs DriveWAM871.35ms/1.15FPS（+0.75%延迟）。

---

## 3. 代码级审计/CPU检查/许可/边界

1. **Repo**：205 files，135 Python AST解析通过，Apache-2.0；snapshot全代码；`NegwamAgent`/config/环境/脚本断言通过；CPU输出 `cpu_check_output.txt`。
2. **评估脚本/训练代码**：eval navhard/navtest `torchrun` 3 nodes×8 GPUs + `xxx/` 占位；README roadmap 标 training/HUGSIM scripts 未发布但 repo 含部分 negwam_loss/training/negative trajectory 脚本（完整性未验证）。
3. **许可**：paper CC BY4.0；repo Apache-2.0；NAVSIM/OpenScene/nuPlan/Wan2.2 等上游条款独立；未下载。
4. **局限**：单前视256×448 NAVSIM/HUGSIM 非 CARLA/fixed-rig6V+LiDAR/radar；4×H100/CUDA12.9/flash-attn；权重/数据未下载；v1→v2分数修正；无 S5 work-zone；未实测。

---

## 4. 对 S7/S5 的判断

**S7/S5：安全后训练/负样本挖掘 WAM watchlist，不是部署候选。**
- 可借鉴：① 从近专家失败轨迹挖掘负样本，用 repulsive anchors 在轨迹空间推离危险动作；② scene-conditioned rider tokens 学习场景–轨迹兼容性且推理零额外分支；③ 消融显示 standard post-training control 34.3→both36.3，repulsion/rider两者互补；④ 对 evaluator/NumPy cache 版本敏感性问题保持警惕（v1→v2分数修正）。
- 不可直接用于 S7：单前视256×448 NAVSIM、非 CARLA0.9.16/S7 fixed-rig6V+radar/LiDAR；需4×H100/CUDA12.9；无代码权重本地运行；无 S5 work-zone；**不改 S7 顺序/SafeDriveVLA fallback/S5 教师路线**。

---

## 5. CPU-only 校验

`experiments/ad_models/test_negwam_contract.py` 已运行通过（读 snapshot/论文/代码事实 + AST检查，CPU only，无 GPU/CARLA/权重）：

```text
OK: NegWAM paper/repo/safety-post-training contract check (CPU only).
  arXiv 2611.08111v2 (v2 2026-12-12/v1 2026-11-05, 15 pages/11 figures/8 tables, cs.RO/cs.CV; CC BY 4.0; no venue; Southeast University et al.)
  repo Zizizi-hao/NegWAM commit 7ef835e (2026-11-23, 205 files, 135 Python AST-parsed, Apache-2.0); full code snapshot
  method near-expert failure negatives: repulsive anchors + scene-conditioned rider tokens; discarded at inference; 4xH100 22h+2h; model6241.81MB/peak14029.08MB; 877.86ms/1.14FPS
  I/O single front camera 256x448 +4 ego poses -> 8 waypoints@0.5s (4s); config/env python3.10/torch2.9.0+cu129/nuplan-devkit2.0.0/flash-attn2.8.3/CUDA12.9
  corrected NAVSIM v2.2 navhard EPDMS36.3 (DriveWAM33.8/BeyondDrive35.1/EponaV236.1; SpanVLA40.1 VLA) / navtest90.3; HUGSIM zero-shot RC45.1/HD30.6 vs DriveWAM43.6/27.2
  v1->v2 score correction navhard40.4->36.3/navtest93.3->90.3 due NumPy metric cache; README training/HUGSIM roadmap unchecked but partial scripts present
  single front camera 256x448 not CARLA/S7 fixed-rig6V+radar/LiDAR; HF weights/nuPlan/NAVSIM data not downloaded; no S5 work-zone; safety post-training watchlist; 未实测
```

事实/代码文件：`repos/ad_models/negwam/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,commits.txt,repo_tree.txt,cpu_check_output.txt,code/...}`。

---

## 6. 证明了什么 / 没证明什么

### 证明

- arXiv 2611.08111v2、15页/11图/8表、CC BY4.0、作者/单位；repo commit7ef835e/205 files/Apache-2.0/135 Python AST通过；
- 方法/训练配置/结果/消融/v1→v2修正/延时显存/局限；
- 无 CARLA/fixed-rig6V+radar/LiDAR/S5、无权重数据/本地运行边界。

### 没证明

- NAVSIM/HUGSIM/训练推理复现；HF权重/数据可用性/完整性；S7 fixed-rig 或 S5 work-zone 迁移；未实测。

---

## 7. 参考

- <https://arxiv.org/abs/2611.08111>
- <https://github.com/Zizizi-hao/NegWAM>
- `repos/ad_models/negwam/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,code/...}`
- `experiments/ad_models/test_negwam_contract.py`
