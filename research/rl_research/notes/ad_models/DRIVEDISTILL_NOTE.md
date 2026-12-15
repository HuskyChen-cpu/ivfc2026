# DriveDistill：SimLingo/OmniDrive 统一 VLA 蒸馏；B2D 旧 220 DS 87.08（教师 87.75）SR 65.91；A40 vision-only 17.48ms（60.4×）；无 checkpoint/数据；单前视 FOV110

更新：2026-12-15  
来源：arXiv **2612.21380v1**（2026-12-14，20 页/12 图/5 表含附录；cs.CV；paper **CC BY 4.0**；无 venue/录用声明，citation 标 unpublished manuscript；project page `https://drivedistill.github.io/`）、论文 PDF、GitHub `jehrenstonemann/DriveDistill` commit `a26affaa`（2026-12-14，Apache-2.0；项目页只链 GitHub）。只读/CPU；**repo 无权重/checkpoint/数据，HF API 连接失败未核；未跑 GPU/CARLA/模型**。  
结论先行：DriveDistill 是 CMU 的**统一 VLA 蒸馏框架**：把大 VLA 的驾驶与语言能力蒸馏到轻量学生，并把**时敏轨迹预测**与**可选事后语言解释**解耦。SimLingo 学生用 **EVA-02-Base**（`eva02_base_patch14_448`，ImageNet `pretrained=True`）+ **12 层/512 hidden Llama-style tiny** driving transformer（vision-only **137.63M**；加事后语言分支 **535.22M**；教师 **957.20M**），通过离线**视觉特征/query/waypoint 蒸馏** + **on-policy action correction**（在 30 条 B2D 路线、10 个场景族、TM seeds 1/2 收集学生 rollout，教师只重标注不驾驶；≥0.5m 分歧样本，5%/epoch，只更 driving adaptor lr1e-7，3600 steps，λ=0.2）；语言分支独立：冻结驾驶策略，2 GPU × 10 epochs，CE+offline KL0.8+on-policy prefix KL1.0。论文报告 Bench2Drive **旧 220 路线（CARLA 0.9.15，A40 延迟）**：SimLingo 教师 **DS 87.75 / SR 70.91% / commentary 85.35 / 1055.23ms**；DriveDistill V+L **87.08 / 65.91% / 81.42 / 233.05ms（4.5×）**；vision-only 同一驾驶策略 **87.08 / 65.91% / 17.48ms（60.4×）**；即 DS −0.67、SR −5.00pp、commentary 95.4% 教师。消融：GT-only 82.02/58.64/77.45 → offline KD 85.35/64.55/79.36 → on-policy KD 87.08/65.91/81.42。OmniDrive 学生（EVA-02-Base + PETR 3D PE + 256 object + 256 map carriers + 4 层 512 planner；111.74M/162.67M vs 7203.88M 教师）在 nuScenes **开环** L2 0.33→0.34m、collision 0.30→0.31%、ROUGE-L 0.2244→0.2439，A40 延迟 4760.55→590.88ms（8.1×）/vision-only 385.85ms（12.3×）；无 OmniDrive CARLA agent。**代码/可审计发现**：repo 有完整 SimLingo/OmniDrive 训练/评测/agent 代码但 **0 个权重文件**；教师 SimLingo `epoch=013.ckpt`、SimLingo 数据（Wayve 非商用）、EVA-02 预训练和语言标签全部外部提供；SimLingo 学生 agent 继承**单前视 1024×512 FOV110 @[-1.5,0,2.0]**，硬编码 FOV110/外参、底部 30% crop，**无 6V/LiDAR/radar**；默认 220 split XML 与 `bench2drive220.xml` 完全一致（旧 220，非 0.0.4）；论文称严格加载，但 agent `load_state_dict(..., strict=False)` 仅打印 missing/unexpected，训练 `_load_initial_weights` 也 `strict=False`；论文复现的 SimLingo 教师 87.75/70.91 高于此前公开 SimLingo 数字（85.07/67.27 等），且无权重无法核验。**S7 非可部署**：单前视 FOV110 与 fixed-rig 前/侧 64.31–64.96°（覆盖差 2.26×）不匹配，无 6V/雷达，无 checkpoint，A40 延迟非 3090；只进**VLA 蒸馏/on-policy 修正/延迟优化与单前视 fallback 效率参考** watchlist；无 work-zone/S5。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveDistill: A Unified Distillation Framework for Real-Time Autonomous Driving with Vision-Language-Action Models** |
| arXiv/状态 | **2612.21380v1**（Submitted 2026-12-14；20 页/12 图/5 numbered tables 含附录；cs.CV）；无 venue/录用声明；citation 为 `@unpublished`；project page `https://drivedistill.github.io/` |
| 许可 | paper **CC BY 4.0**；repo **Apache-2.0**（GitHub API Apache-2.0）；nested SimLingo Apache-2.0 + **Wayve 非商用 dataset licence**；bundled Bench2Drive **CC BY-NC-ND 4.0**（leaderboard MIT）；nested OmniDrive Apache-2.0；外部 teacher/backbone/dataset 保留原条款 |
| 作者/单位 | Xiangyu Huang, Zhenlin Hua, Qiaoan Shen, Han Zhou, Shounak Sural, Ragunathan Rajkumar（Carnegie Mellon University） |
| 代码/仓库 | `https://github.com/jehrenstonemann/DriveDistill`，commit `a26affaac88b86008284e67c3a8ccef47ea00b5d`（2026-12-14 “Update README”；创建 2026-09-25），GitHub size 99,652 KB，581 blobs，2 stars/0 forks |
| 权重/数据 | **repo 无任何 checkpoint/权重文件**（`*.ckpt/*.pth/*.pt/*.safetensors/*.bin` 计数 0）；README 明确 data、bucket metadata、teacher checkpoint（SimLingo `epoch=013.ckpt`）、backbone assets、commentary labels 亦外部提供；项目页只有 GitHub 链接；HF API connection reset**未核**；未下载 |

---

## 2. 方法

- **统一框架**：多级离线知识蒸馏（视觉特征、driving query/carrier 特征、teacher trajectory、GT 轨迹；语言 CE+teacher KL）+ **on-policy refinement**（action correction 在学生访问的 CARLA 状态上；语言在自回归学生前缀上 KL）；**将时敏 action 预测与可选 post-hoc language 解耦**，语言分支不改变 driving 推理。
- **SimLingo 学生**：
  - 视觉：`CustomTimmEncoderModel` variant `eva02_base_patch14_448`，`embed_dim=512`，`target_h=12`/`target_w=24`（288 tokens），`freeze=False`；`timm.create_model(pretrained=True)` 初始化会拉 ImageNet EVA-02（除非缓存）。
  - 驾驶 transformer：`language_model` variant `tiny` = 12 层、8 heads、hidden 512、intermediate 2048（代码注释 ~50M）；`num_cameras=1`、`num_frames=1`；`predict_route_as_wps=True`、`speed_wps_mode="2d"`、`route_as=target_point`。
  - 语言：独立 14 层 1024-hidden commentary decoder + 2 层 Perceiver 将学生视觉特征压成 64 latent tokens，结合 projected driving features；语言训练冻结驾驶 planner；运行时仅当设置 `SIMLINGO_LANGUAGE_CKPT` 加载 `LanguageRuntime`，不改变 driving 预测。
  - 参数量（论文 Table 1）：SimLingo 教师 **957.20M**；学生 vision-only **137.63M（↓6.95×）**；vision+language **535.22M（↓1.79×）**。
- **离线驾驶蒸馏**（`distill_custom_timm.yaml`）：batch 6、lr 3e-5 / vision_lr 3e-5、Adam、配置 30 epochs、FP16、DeepSpeed ZeRO-2、OneCycle warmup 0.05、seed 42；loss 权重 GT **1.0** / vision **0.5** / query **0.5** / waypoint **1.0**；单帧、裁掉底部 quarter、20 route points，跳过每序列前 10 帧；教师 checkpoint 由 `SIMLINGO_TEACHER_CKPT` 指定。
- **On-policy action correction**：学生在 **30 条 Bench2Drive 路线 / 10 个场景族**上用 Traffic Manager seeds 1/2 收集 rollout；冻结教师仅对记录观测重标注（不控制模拟器）；选择学生-教师 mean displacement disagreement ≥0.5m 的样本（速度 <0.1 m/s 的帧排除），按 route-balanced 采样占每 epoch 5%；只更新 driving adaptor，lr **1e-7**、zero weight decay、**3,600 optimizer steps**（论文附录；脚本默认 12 epochs / 可配）、correction weight **0.2**、每 head 相对漂移上限 0.5%（0.005）；论文另称每场景轨迹只评估一次。
- **语言蒸馏**：冻结驾驶 checkpoint，训练 commentary decoder/Perceiver/projection；CE 1.0 + offline KL 0.8 + on-policy prefix KL 1.0（τ=1.0），10 epochs、2 GPUs、batch 24/GPU、lr 3e-5、wd 0.1、OneCycle warmup 0.05；on-policy 前缀贪心最多 30 tokens；训练期间 planner 冻结，语言推理不进入 driving 路径。
- **OmniDrive 学生**：EVA-02-Base + PETR-style 3D PE/camera-time embeddings；256 object + 256 map carriers（2 层 decoder）、ego-state encoder、4 层 512-dim planner 预测 6 waypoints/3s；离线蒸馏 student vs teacher 的 visual/object-map carrier/ego-state/waypoint + GT；111.74M vision-only / 162.67M vision+language vs teacher 7,203.88M；语言为 6 层 512 decoder + 2 层 resampler 32 queries；open-loop nuScenes 不执行 on-policy action stage。
- **环境**：SimLingo Linux Python 3.10；`torch==2.2.0`/`torchvision==0.17.0`（cu121 index）、numpy 1.23.5、pytorch-lightning 2.4.0、hydra 1.3.2、timm 0.9.16、deepspeed 0.16.2、opencv 4.6.0.66、`flash-attn==2.7.0.post2`（教师）、`carla==0.9.15`（requirements-carla）；OmniDrive 独立环境；均需 NVIDIA GPU。

---

## 3. 结果（论文报告，未复现）

| 项 | 结果 |
|---|---|
| B2D 旧 220 SimLingo 教师（Vision+Language，A40） | **DS 87.75 / SR 70.91% / commentary 85.35 / 1055.23ms** |
| DriveDistill-SimLingo（Vision+Language*，A40） | **DS 87.08 / SR 65.91% / commentary 81.42（教师的 95.4%）/ 233.05ms（4.5×）** |
| DriveDistill-SimLingo（Vision Only*，A40） | **DS 87.08 / SR 65.91% / – / 17.48ms（60.4×）**；两模式共享同一 driving planner，语言分支不改轨迹 |
| B2D 消融（commentary / DS / SR） | GT only 77.45 / 82.02 / 58.64；+Offline KD 79.36 / 85.35 / 64.55；+On-policy KD **81.42 / 87.08 / 65.91** |
| OmniDrive nuScenes 开环（A40） | 教师 L2 0.33m/col 0.30%（1/2/3s 0.14/0.29/0.55m，0.00/0.13/0.78%）；学生 V+L **0.34m/0.31%**（0.15/0.31/0.57m，0.02/0.22/0.68%）；OmniDrive 消融 GT-only 1/2/3s L2 0.19/0.40/0.73、col 0.04/0.27/0.98%；学生 3s collision 0.78→0.68% |
| OmniDrive 语言/延迟 | 教师 ROUGE-L 0.2244 / Token-F1 0.3664 / BLEU-4 0.0601 / 4760.55ms；学生 V+L 0.2439/0.3911/0.0796 / 590.88ms（8.1×）；vision-only 385.85ms（12.3×）；无 OmniDrive CARLA agent |

---

## 4. 代码级/可审计性发现

1. **repo 有训练/评测代码但无权重/数据**：SimLingo 完整 student training/on-policy rollout/language/CARLA agent/eval 脚本 + tests，OmniDrive nuScenes cache/train/eval + tests；但 **0 个 checkpoint/权重/数据集**；项目页仅 Github 链接；HF API 连接失败未核。教师 `epoch=013.13.ckpt`、EVA-02 ImageNet 权重、SimLingo 数据/语言标签、OmniDrive VQA/teacher 都需外部获得且受原许可约束。
2. **严格加载声明与实现不符**：论文附录 A1.1.1 称 student 用 `distill_custom_timm.yaml` 并“load checkpoint weights strictly, requiring no missing or unexpected keys”；但 `team_code/agent_simlingo_student.py::_load_student_state_dict` 先过滤 teacher/vis_proj/query_proj，再 `self.model.load_state_dict(sd, strict=False)`，有 missing/unexpected 只打印计数继续运行；`train_distill.py::_load_initial_weights` 也是 `strict=False`，仅当完全无交集参数才抛错。静默缺键/架构不匹配风险存在，需严格校验补丁后才能作为可靠加载。
3. **代码级架构/输入核对**：`CustomVisionTower` 调用 `timm.create_model(pretrained=True)`；`CustomTimmEncoderModel` `num_cameras=1`；agent `tick()` 对每帧 JPEG 重编码、BGR→RGB、裁掉 `4.8/16=30%` 高度，再送 `CustomTimmEncoderModel`（`SIMLINGO_STUDENT_IMG` 可强制方形 resize）；`get_camera_intrinsics(W,H,110)`、`get_camera_extrinsics()` 硬编码 `[-1.5,0,2.0]`；单前视、无 LiDAR/radar；不满足 S7 6V/fixed-rig 标定（前/侧 FOV64–65°、后视 89°）。
4. **路线集/基线 caveat**：`eval.sh` 默认 `Bench2Drive/leaderboard/data/bench2drive_split/*.xml`，220 个文件共 220 条唯一 route，与本 repo `bench2drive220.xml` 完全一致（旧 220）；**不是 0.0.4 val**，与 0.0.4 不可直接横比。论文“SimLingo teacher 87.75/70.91”高于本调研此前记录的 SimLingo 公开数字（85.07/67.27、85.94/66.82、86.06/68.52）；repo 无权重/配置差异说明，无法判断是 checkpoint/controller/路线/环境改进，只能将 87.08 vs 87.75 当论文内部对比，**不能视为超过公开 SimLingo**。
5. **许可/数据**：repo Apache-2.0 但 SimLingo 数据为 Wayve Non-Commercial，bundled Bench2Drive CC BY-NC-ND 4.0；OmniDrive teacher/data 外部条款；不可将 B2D 数据/模型权重混入主训练/提交资产。
6. **运行成本/可复现性**：CARLA 0.9.15 每个 route 独立启动 server，`--timeout=600` 顺序跑 220；需 NVIDIA GPU；A40 延迟不是 RTX3090 实测；3090 显存/延迟/训练成本均未测；论文自身限制：仅 B2D 模拟 + nuScenes 开环，无真实车安全/延迟、无 work-zone/长尾/恶劣天气评估（作者列为 future work）。

---

## 5. 对 S7/S5 的判断

**S7：方法/效率 watchlist，不是可部署候选。**

- 单前视 1024×512 FOV110 硬编码外参，无 6V/LiDAR/radar；FOV110 vs fixed-rig 前/侧 64.3–65.0°（20m 覆盖 2.26×），与 SimLingo 同一缺口；不能当 6V 模型；
- 无学生/教师 checkpoint、无数据、A40 延迟（17.48ms vision-only）非 3090 实测、需 CARLA 0.9.15 + GPU + old220；
- 可借鉴：**多级离线特征+waypoint+语言蒸馏**、**on-policy action correction（学生访问状态教师重标注）**、**解耦 post-hoc language branch 保驾驶时延**、**957.20M→137.63M/535.22M 参数压缩**；若 S7 单前视 fallback 要提速，可关注此类蒸馏，但先要解决 FOV110 与 checkpoint。
- 不替代 AlignDrive / SparseDriveV2 / HiP-AD；不改变 S7 6V 顺序。

**S5：无直接关系。**

- 无施工区/work-zone/S5 评测或教师；仅提供“闭环 on-policy 修正”方法参考，不改变 LEAD/CaRL S5 教师线。

---

## 6. CPU-only 校验

`test_drivedistill_contract.py` 已运行通过（读 snapshot/论文事实 + 源文件，CPU only，无 torch/权重/GPU）：

```text
OK: DriveDistill paper/repo/license/contract check (CPU only).
  arXiv 2612.21380v1 (2026-12-14, CC BY 4.0, CMU; no venue); repo jehrenstonemann/DriveDistill commit a26affaa Apache-2.0, no weights
  SimLingo student EVA-02-Base + 12-layer512 Llama tiny; 137.63M/535.22M vs 957.20M teacher; single front 1024x512 FOV110
  B2D old220: teacher 87.75/70.91, student V+L 87.08/65.91 @233.05ms, vision-only 17.48ms (60.4x A40)
  OmniDrive nuScenes open-loop L2 0.33->0.34, latency 4760.55->590.88ms; no checkpoints; strict=False vs paper strict claim; watchlist
```

事实文件：`repos/ad_models/drivedistill/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.21380v1（2026-12-14，20 页，cs.CV，CC BY 4.0，无 venue，CMU），project page；repo `jehrenstonemann/DriveDistill` commit `a26affaa`（2026-12-14，Apache-2.0，581 blobs，2 stars）有完整 SimLingo/OmniDrive 代码但 **0 权重**；
- 蒸馏方法/参数量/离线+on-policy 细节/语言分离/训练超参；B2D old220 指标与 A40 延迟/消融；OmniDrive 开环指标与 A40 延迟；
- 代码级：单前视 FOV110 硬编码、无 6V/LiDAR/radar、220 split==bench2drive220 old220、`strict=False` 与论文严格加载声明矛盾、无 checkpoint/数据、许可（Wayve NC + B2D NC-ND）；
- 未跑 GPU/CARLA/模型，未下载权重。

### 没证明

- 学生/教师权重存在性、HF 页面、真实 checkpoint 兼容性/加载成功率、数值复现、训练 GPU 数/显存/时长、3090 延迟/VRAM；
- 对 S7 fixed-rig 6V/10Hz 或 S5 work-zone 的迁移/安全能力；
- 相对公开 SimLingo 基线的提升（教师 87.75 未有可核验来源）。

---

## 8. 参考

- <https://arxiv.org/abs/2612.21380>
- <https://drivedistill.github.io/>
- <https://github.com/jehrenstonemann/DriveDistill>（commit `a26affaa`）
- `repos/ad_models/drivedistill/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_drivedistill_contract.py`
