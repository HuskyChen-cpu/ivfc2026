# DriveWorld-VLA：ICML 2026，latent BEV world-action 三阶段，NAVSIM v1 91.3/v2 86.8；代码评测使用未来帧（非因果）+ 实际用 LiDAR

更新：2026-12-15  
来源：arXiv **2602.06521v1**（2026-02-06，20 页/7 表/12 图；paper license **CC BY 4.0**；ICML 2026 PMLR 306:51836-51856）、论文 PDF、GitHub `liulin815/DriveWorld-VLA` commit `830b5c04` 代码/config/scripts/custom navsim snapshot。只读/CPU；**Baidu Pan 权重未下载/未核验、未跑 CARLA/GPU/模型**。  
结论先行：DriveWorld-VLA 把 VLA 与 world model 在 latent BEV 空间紧耦合：InternVL3-2B 的 final hidden states `H_t` 同时作为未来 BEV 想象与动作预测的共享表示；三阶段渐进训练：① VLA & WM joint training（`Lseg + Lact`），② action controllability fine-tuning（flow-matching DiT 以当前 BEV + GT 未来 action 为条件去噪未来 BEV latent，`LFM`），③ future-guided evaluation & refinement（先预测 action → 以预测 action 为条件想象未来 BEV → reward/seg 头再修正动作，论文 N=25 采样步）；论文报告 NAVSIM v1 **PDMS 91.3**、v2 **EPDMS 86.8**、nuScenes **L2 0.61m / collision 0.16%**，训练 8×H20 三阶段各 20 epochs、总约 120h。**但代码级审计发现关键问题**：① 仓库自定义 `navsim/common/dataloader.py` 的 `SceneLoader.get_agent_input_from_token` 默认 **`use_fut_frames=True`**；`ImagineWorldFeatureBuilder` 读取当前 frame index 3 与**未来 frame index 11**的 3 相机拼接图和 LiDAR 直方图；`ImagineWorldModel.extract_trajectory_feature` 用未来传感器算出 future BEV 并设 `results["flatten_bev_feature_1"] = future_flatten_bev_feature_1`；`ImagineWorldLatentDiT.forward_test` 与 `ImagineRewardModelSeg.forward_test` 都用 `result['flatten_bev_feature_1']` 作为条件/打分输入；默认 `default_test` 是 `stage5`，因此发布评测路径**消耗未来 4s 帧的相机+LiDAR / future BEV（非因果 future-observation leak）**，不能在真实 S7/S5 上实时运行，也不符合“只用历史/当前观测”的部署评测。② 论文 Table 1 写 DriveWorld-VLA 传感器为 **3×C**，但代码 `SensorConfig.build_tfu_sensors([3,11])` 同时请求 **`lidar_pc`**，feature builder 生成当前与未来 **256×256 LiDAR 直方图**，`TransfuserBackboneLatent` 同时消费 camera+LiDAR；且论文称 BEV 由 BEVFormer 提取，发布代码实际用 TransfuserBackboneLatent（3 前视相机拼接 256×1024 + LiDAR）。③ 仓库 **无根 LICENSE**（GitHub license null，仅第三方 guided_diffusion MIT）；README arXiv 号写错（2506.08052 vs 2602.06521）、脚本/配置路径过期、多处硬编码 `/e2e-data/evad-tech-vla/liulin/...` 与 `pkl_dir` 写文件、NuScenes 未发布、Baidu Pan 权重未核、README EP 81.9 vs 论文 85.9、24h vs 论文 ~120h。input 为 3 前视相机 256×1024 拼接 + LiDAR，非 6V；仅方法 watchlist，**不是 S7/S5 可部署或因果评测候选**。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveWorld-VLA: Unified Latent-Space World Modeling with Vision–Language–Action for Autonomous Driving** |
| arXiv/会议 | **2602.06521v1**（2026-02-06，20 页/7 表/12 图）；**ICML 2026**（PMLR 306:51836-51856）；paper license **CC BY 4.0** |
| 作者/单位 | Feiyang Jia, Lin Liu, Ziying Song, Caiyan Jia, Hangjun Ye, Xiaoshuai Hao, Long Chen；北京交通大学、Xiaomi EV |
| 代码/许可 | repo `liulin815/DriveWorld-VLA` commit `830b5c048f16cc739051c5702b6c018098926894`（2026-07-08 “fixed bug”），3,221 KB / 129 stars / 442 files；**无根 LICENSE（GitHub API null）**；只有 `navsim/agents/ImagineWorld/models/guided_diffusion/LICENSE_MIT` |
| 权重/发布 | README 表格给 **Baidu Pan** 链接 `pan.baidu.com/s/1DuGLsuK6pAfT7loUb8pm3g?pwd=dvla`，未下载/未核验/无 hash/license；仅 **NavSim** code/训练/eval 发布，**NuScenes 未发布**（README checkbox 未勾）；需外部 ReCogDrive InternVL3-2B checkpoint 与 `resnet34.pth` |

---

## 2. 方法（论文）

- **Feature-Level Sharing**：InternVL3-2B 处理多视角图像、文本 prompt、历史动作、BEV 特征后抽出 final hidden states `H_t`，同时作为 world model 未来 BEV 想象与 action decoder 的共享 latent。
- **三阶段渐进训练**：
  1. **Stage 1 VLA & WM Joint Training**：`Bt' = CrossAttn(Bt, Ht, Ht)`，denoiser 预测未来 BEV `Bt+Δt`，轻量 seg head 解码语义 BEV；action decoder 从 `(Ht, Bt, At-1)` 预测未来 action；loss `Lseg + Lact`。
  2. **Stage 2 Action Controllability Fine-Tuning**：用未来多视角图像重算 GT future BEV latent `Bt+Δt'`；flow-matching DiT 以当前 `Bt'` 与 GT future action `At+Δt` 为条件去噪未来 BEV latent，`LFM` 监督；使 world model 具备 action-conditioned “what-if” 想象。
  3. **Stage 3 Future-Guided Evaluation & Refinement**：先预测 action `A'`，再用 `A'` 条件 Euler 采样（论文 N=25）想象未来 BEV `B'_{t+Δt}`；reward/seg head 给候选轨迹打分（`L'act + Lseg + Lrew`）；DEnosier/VLM 冻结，仅训练 reward/action head（代码默认测试用 stage5 变体）。
- **论文输入/配置**：NAVSIM 将左前/前/右前三相机拼成 **256×1024** composite；论文写 BEV 由 BEVFormer 提取；nuScenes 6 视角 resize **640×384**，Swin-T + BEV-Planner，为公平对比不使用 ego-state；输出 8 个未来 waypoint（4s）。
- **论文训练**：NAVSIM AdamW lr1e-4、batch16、三阶段各 20 epochs、**8×H20**、总约 **120h**；nuScenes lr7e-5、batch1、每阶段 24 epochs、8×H20、总约 **93h**。

---

## 3. 结果（论文/README，未本地复现）

| 项 | 结果 |
|---|---|
| NAVSIM v1 PDMS | **91.3**；论文子指标 NC99.1 / DAC98.2 / TTC96.1 / Comfort100 / **EP85.9**；**README 表 EP 写 81.9**（不一致，PDMS 同 91.3） |
| NAVSIM v2 EPDMS | **86.8**（NC98.6 / DAC99.1 / DDC99.6 / TLC99.8 / EP87.4 / TTC97.9 / LK97.0 / HC97.8 / EC78.6） |
| nuScenes | L2 avg **0.61m**（0.28/0.58/0.99）；CR avg **0.16%**（0.00/0.10/0.38） |
| 阶段消融 NAVSIM v1 | 无 stage 87.1 → stage1 87.6 → stage2 89.5 → stage3 **91.3**；non-progressive 83.6 vs progressive 91.3；task-only 87.9 vs task+feature 91.3 |
| 阶段消融 nuScenes CR avg | 0.34 → 0.25 → 0.19 → 0.16% |
| 训练时间口径 | README 表写 **24 hrs / 80 GB**；论文写三阶段总约 **120h**（8×H20），需核对是否单阶段/笔误 |
| 延迟/VRAM/参数量 | 论文无推理延迟/VRAM/总参数报告；README 给 80GB 训练显存 |

---

## 4. 代码级审计发现（关键）

1. **Future-observation leak（非因果评测）**：
   - `navsim/common/dataloader.py`：`def get_agent_input_from_token(self, token: str, use_fut_frames=True)` 默认加载 **10 个未来帧**；`AgentInput.from_scene_dict_list` 在 `use_fut_frames=True` 时构造 `num_history_frames + 10` 帧。
   - `eval` 脚本 `run_pdm_score_gpu.py` 调用 `agent_input = scene_loader.get_agent_input_from_token(token)`，未传 `use_fut_frames=False`，因此使用默认 True。
   - `navsim/agents/ImagineWorld/ImagineWorld_agent.py`：`slice_indices=[3,11]`，`get_sensor_config()` 调 `SensorConfig.build_tfu_sensors(self.slice_indices)`。
   - `navsim/agents/ImagineWorld/ImagineWorld_features.py`：当前 `cameras[3]`/`lidars[3]`，**未来 `cameras[11]`/`lidars[11]`**；`future_camera_feature` 将 index 11 的 `cam_l0/f0/r0` 裁剪拼接 256×1024；`future_lidar_feature` 用 index 11 的 `lidar_pc` 生成 256×256 直方图。
   - `ImagineWorld_model.py` `extract_trajectory_feature` 用 `future_camera_feature/future_lidar_feature` 调 `_process_backbone_features` 得 `future_flatten_bev_feature_1`，并 `results["flatten_bev_feature_1"] = future_flatten_bev_feature_1`（第 436 行）；`ImagineWorldLatentDiT.forward_test`（第 201 行）用 `results['flatten_bev_feature_1']` 作为 latent flow 条件；`ImagineRewardModelSeg.forward_test`（第 280、305、343 行）用 `result['flatten_bev_feature_1']` 作为 `cross_cur_bev` 条件和最终 reward head/轨迹选择输入。
   - 默认 `default_test.py` 为 `train_stage='stage5'`，走 `ImagineRewardModelSeg` + `ImagineWorldLatentDiT.forward_test`；因此**最终轨迹选择受到未来相机/LiDAR/future BEV 影响**。这既不是严格因果部署输入，也无法在 S7/S5 上以历史/当前观测复现；分数不能作为 causal deployment benchmark。
2. **LiDAR 实际使用，论文传感器表 3×C 不完整**：`SensorConfig.build_tfu_sensors` 设置 `cam_f0/cam_l0/cam_r0=include` **且 `lidar_pc=include`**；feature builder 生成当前/未来 256×256 LiDAR 直方图；`ImagineWorldModel._backbone(camera_feature, lidar_feature)` 使用 LiDAR；论文 Table 1 给 DriveWorld-VLA 标 `3×C`，没有标 `+ L`。
3. **论文 BEVFormer vs 代码 TransfuserBackboneLatent**：论文 Method 写 BEV 特征由 BEVFormer 提取；发布代码 `ImagineWorldModel` 用 `TransfuserBackboneLatent(config)`，config `image_architecture/lidar_architecture='resnet34'`，不是 BEVFormer。
4. **README/脚本/配置过期/路径错误**：
   - README news 引用错误 arXiv 号 **2506.08052**（实际 2602.06521）；README 让改 `navsim/agents/WoTE/configs/default_stage1/2/3.py`，实际文件在 `navsim/agents/ImagineWorld/configs/default_stage*.py`；
   - README 要求运行 `scripts/training/run_ImagineWorld_stage1.sh`/`run_ImagineWorld_stage2.sh`，**两文件不存在**（仓库只有 `run_ImagineWorld.sh`、`run_ImagineWorld_stage3.sh`、`run_ImagineWorld_stage3_1.sh`、`run_ImagineWorld_stage3_2.sh` 等）；现有 `run_ImagineWorld.sh` 设 `CONFIG_NAME=default`，目标 `ImagineWorld.configs.default.ImagineWorldConfig` 也不存在（该目录只有 `default_stage1/2/3/5/test.py`）；只有 `run_ImagineWorld_stage3.sh` 的 `default_stage3.ImagineWorldConfigStage3` 对得上；`default_stage2.py` 的类名是 **`ImagineWorldConfigStage4`**（`train_stage='stage2'`），命名混乱；
   - 所有 config/scripts 硬编码内部绝对路径 `/e2e-data/evad-tech-vla/liulin/...`（`resnet34.pth`、`ReCogDrive-VLM-2B`、`stage1.ckpt`、`metric_cache`、`trajectory_anchors_256.npy`、`formatted_pdm_score_256.npy`）；`ImagineWorld_reward_function_seg.py` `forward_test` 还直接写硬编码 `/e2e-data/.../pkl_dir/{token}top.pkl` 和 `best.pkl`，**没有 `os.makedirs`**，在其他机器上会失败或写错位置；必须 patch。
5. **权重/许可/结果口径**：repo **无根 LICENSE**（只第三方 `LICENSE_MIT`）；paper CC BY 4.0 不覆盖代码/权重；Baidu Pan checkpoint 未核验；ReCogDrive InternVL3-2B 与 resnet34 需另取；README EP 81.9 vs 论文 85.9；README 24h/80GB vs 论文约 120h；NuScenes code/models 未发布。
6. **CUDA/旧环境**：`ImagineWorld_model.forward_test/forward_train` 大量 `.cuda()`；`ImagineWorldBackbone` 硬编码 `torch.device('cuda')`；`run_pdm_score_gpu.py` 用 `torch.autocast(device_type="cuda")`；`requirements.txt`/`environment.yml` 是 Python3.8、torch2.0.1、torchvision0.15.2、pytorch-lightning2.2.1、numpy1.23.4；无 CPU 推理路径。
7. **非严格加载**：`ImagineWorldAgent.initialize/initialize_stage_2` 及 reward model 均 `load_state_dict(..., strict=False)`（移除 `trajectory_anchors`、替换 `agent.` 前缀），仅打印成功；需核对 missing/unexpected keys。

---

## 5. 对 S7/S5 的判断

**S7：方法 watchlist，非可部署/非因果评测候选。**

- **Future-observation leak**：发布默认评测读取未来 frame 11 的相机+LiDAR / future BEV 条件化 latent world model 和 reward 选轨迹；不能用历史/当前观测在真实 S7/S5 上复现，也不应作为 causal S7 部署分数；
- 3 前视相机拼接 256×1024 + LiDAR，并非 fixed-rig 6V；无 6V/FOV/K；
- 无根 LICENSE、Baidu Pan 权重未核、NuScenes 未发布、硬编码内部路径/`pkl_dir`、CUDA 硬编码、旧环境；无 CARLA/B2D agent；
- 可借鉴（概念层）：latent BEV 共享表示 + 三阶段 action-conditioned world modeling + reward refinement；但需在自有因果代码/无未来泄漏的数据管线上重写；不替代 AlignDrive/SparseDriveV2/HiP-AD；无 work-zone/S5。

**S5：方法参考。**

- latent world model/action-conditioned flow 可用于 S5 规划器调研；无 work-zone/S5 评测，且不能直接复用其未来帧评测协议；不改变 LEAD/PDM-Lite 路线。

---

## 6. CPU-only 校验

`test_driveworld_vla_contract.py` 已运行通过（读 snapshot + 论文事实，CPU only）：

```text
OK: DriveWorld-VLA paper/code/license/contract check (CPU only).
  arXiv 2602.06521v1 ICML 2026 CC BY 4.0; repo commit 830b5c04 no root LICENSE/NavSim-only/Baidu Pan ckpt
  paper NAVSIM v1 91.3 PDMS / v2 86.8 EPDMS; nuScenes L2 0.61/col 0.16%; README EP 81.9 vs paper 85.9
  audit: eval uses future frame 11 cameras+LiDAR & future BEV (use_fut_frames=True); 3xC label omits LiDAR
  hardcoded /e2e-data paths & pkl_dir writes; stale scripts/config paths; CUDA hardcoded; not S7 causal/6V
```

事实文件：`repos/ad_models/driveworld_vla/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,readme.md,requirements.txt,environment.yml,scripts/,navsim/...}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2602.06521v1、ICML 2026、CC BY 4.0、作者/单位；repo commit `830b5c04`、无根 LICENSE、NavSim-only、NuScenes 未发布、Baidu Pan 权重链接；
- 方法/三阶段/论文结果/消融/训练时间；
- 代码级：`use_fut_frames=True` 默认、frame 3/11 相机与 LiDAR 读取、future BEV 进入 latent/reward/评分路径、`build_tfu_sensors` 含 LiDAR、TransfuserBackboneLatent、过期 README/scripts/config、硬编码 `/e2e-data` 与 `pkl_dir`、CUDA/旧环境、`strict=False`；
- 未下载权重/未跑模型/GPU/CARLA。

### 没证明

- Baidu Pan checkpoint 的可访问性/hash/license/可加载性；
- 实际推理延迟/VRAM/参数量；
- 去掉 future 泄漏后的真实因果分数/NAVSIM/nuScenes 复现；
- CARLA/B2D/fixed-rig 6V/S5 work-zone 适配。

---

## 8. 参考

- <https://arxiv.org/abs/2602.06521>
- <https://github.com/liulin815/DriveWorld-VLA>（commit `830b5c04`）
- `repos/ad_models/driveworld_vla/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_driveworld_vla_contract.py`
