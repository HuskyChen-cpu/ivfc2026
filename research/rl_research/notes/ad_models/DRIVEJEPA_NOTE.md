# Drive-JEPA：V-JEPA 驾驶视频预训练 + proposal-centric 多模态轨迹蒸馏；NAVSIM v1 93.7（README/checklist 93.3）v2 87.8；B2D 代码/权重未发布

更新：2026-12-15  
来源：arXiv **2601.22032v2**（v1 2026-01-29，v2 2026-07-02；21 页含 NeurIPS checklist；paper license **CC BY 4.0**；PDF footer Preprint；arXiv metadata/README 未声明 venue/录用）、论文 PDF、GitHub `linhanwang/Drive-JEPA` commit `548bb821` NAVSIM v1/v2 代码/配置/脚本/许可 snapshot（root Apache-2.0，但 `setup.py` classifier 写 Free for non-commercial）。只读/CPU；**HF dataset 权重/cache 未访问/未核验/未下载，未跑 GPU/CARLA/模型**。  
结论先行：Drive-JEPA 把自监督 **V-JEPA** 视频预训练迁移到端到端驾驶：先在 330h 驾驶视频（CoVLA + DrivingDojo + OpenScene trainval，8 帧 512×256 @2Hz 前视）上以 V-JEPA 目标训练 ViT/L encoder；perception-free 用简单 transformer decoder 在单前视 2 帧上达 NAVSIM v1 **PDMS 89.0**。完整 perception-based planner 用 proposal-centric 框架（32 proposals、4 轮 waypoint-anchored deformable attention、6 维 scorer）从 **NAVSIM v2 rule-based simulator** 伪教师蒸馏多模态轨迹（阈值 0.95，Npseudo 默认 config 4 / v1 ResNet yaml 1 / v2 ResNet yaml 2），并以 **momentum-aware comfort 项**做跨帧轨迹选择；输入仅相机（ViT/L 单前视 2 帧；ResNet34 变体实际 4 路环视单帧）+ ego status，无 LiDAR。论文报告 NAVSIM v1 ViT/L **93.7** PDMS（README abstract 与论文 checklist 写 **93.3** 内部不一致）、v2 **87.8** EPDMS；Bench2Drive 论文 Table 4 **SR 36.82% / DS 64.52**，但 **B2D agent/checkpoint 均未发布**（README TODO 未勾选，repo 的 `b2d_agent.yaml` 实际指向 PAD baseline）。代码未发现未来帧泄漏；ResNet34 变体与论文“单前视”声明不一致；v1/v2 config/epoch 多处不一致；依赖 torch2.1.0+cu121/mmcv1.7.2 CUDA deformable attn/timm pretrained ResNet34，HF cache/pretrained 权重与 metric cache 未核验；仅 NAVSIM 开环，无 6V/fixed-rig/CARLA/work-zone；方法 watchlist，非 S7 可部署候选。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Drive-JEPA: Video JEPA Meets Multimodal Trajectory Distillation for End-to-End Driving** |
| arXiv/状态 | **2601.22032v2**（v1 2026-01-29，v2 2026-07-02；21 页含 checklist；cs.CV）；PDF footer **Preprint**；arXiv metadata/README **未声明 venue/录用**（PDF 含 NeurIPS checklist）；paper license **CC BY 4.0** |
| 作者/单位 | Linhan Wang*, Zichong Yang, Chen Bai†, Guoxiang Zhang, Xiaotong Liu, Xiaoyin Zheng, Xiao-Xiao Long, Chang-Tien Lu, Cheng Lu；Virginia Tech、Purdue University、XPENG Motors、Nanjing University |
| 代码/许可 | repo `linhanwang/Drive-JEPA` root **Apache-2.0**（`LICENSE`），commit `548bb8215e3aae18e162a0f12f1ba83b4d3eb57e`（2026-09-29 “Add ResNet training scripts, fix v1 training paths and output dir”），7,258 KB / 212 stars / 12 forks / 4 open issues / 693 blobs / branch `master` |
| 许可冲突 | `navsim_v1/setup.py`、`navsim_v2/setup.py` 均写 `classifier: License :: Free for non-commercial use` 同时 `license="apache-2.0"`；vendored `vjepa2` 为 **MIT（Meta Platforms）+ APACHE-LICENSE**；HF cache/weights 与 CoVLA/DrivingDojo/OpenScene 数据集各自许可未核 |
| 发布范围 | NAVSIM v1/v2 perception-free + perception-based agent/config/feature/model、bevformer encoders、score_module、scripts、vendored NAVSIM v1/v2 与 vjepa2；v1 另有 `b2d_config.py`、`score_module/compute_b2d_score.py`；**无 B2D agent YAML/checkpoint**（`b2d_agent.yaml` target 为 `navsim.agents.pad.pad_agent.PadAgent`）；**无 Drive-JEPA 驾驶视频预训练数据整理/训练脚本**（仅 vendored upstream vjepa2） |
| 权重点 | README 指向 HF dataset `LinhanWang/Drive-JEPA`（`vitl_merge_3dataset_e50.pt`、NAVSIM v1/v2 ckpt、metric cache、anchors_scores_index）；本环境 HF API 超时，**未访问/未核验/未下载**；B2D checkpoint 未提供 |

---

## 2. 方法

- **Driving Video Pretraining**：自建 330h 驾驶视频集（CoVLA ~20h、DrivingDojo ~20h、OpenScene trainval 128h；front-view 8-frame clips，512×256，2Hz）；用 V-JEPA 自监督目标（masked latent prediction + EMA target encoder）训练 ViT；ViT/L（307M）初始化自 **V-JEPA 2**；**8×H800，50 epochs ≈3 天**。对比：20h/21M 83.8、20h/307M 85.1、128h/1.1B 86.1、330h/307M **89.0** PDMS。对比 encoder：ImageNet ResNet34 76.0、DINOv2 76.1、SigLIP 83.4、V-JEPA2 86.1、Ours 89.0。
- **Perception-free**：ViT/L encoder（perception-free 脚本 `freeze_encoder=false`, `front_only=true`, `double_image=true`）+ 3 层 Transformer decoder（8 learnable trajectory queries）从 `status_feature`（command 4 + velocity 2 + acceleration 2 = 8 维）与 2 帧前视特征预测 8 个 `(x,y,heading)` waypoint（0.5s，4s）；评测 **89.0** PDMS。
- **Perception-based proposal-centric planner**：
  - backbone（ViT/L 或 ResNet34）+ ego status 11 维（pose3+velocity2+acceleration2+command4）→ `hist_encoding` → 32 proposal queries（paper Np=32；config default 32；v1 ResNet yaml override 64、v2 ResNet yaml 32）→ 4 轮 `Traj_refiner`（waypoint-anchored deformable attention，WADA）→ decoder 输出 proposal 轨迹；
  - **Multimodal Trajectory Distillation (MTD)**：在 NAVSIM v2 rule-based simulator 上用 EPDMS θ=0.95 筛选高质轨迹，与 human trajectory 共同作为 pseudo-teacher；从 `data/8192.npy`（形如 LQR anchors）每 5 个 pose 采样 `anchors = poses[:,4::5]`；Npseudo 消融 0/1/2/4/8 → v2 EPDMS 87.2/87.8/87.7/87.8/87.5；默认 config `num_pseudo_targets=4`，v1 ResNet yaml 1，v2 ResNet yaml 2；
  - **Momentum-aware Trajectory Selection**：scorer 每个 proposal 输出 6 个 logit；选择时加入与前一帧轨迹的 comfort distortion score 重校准（`Sc`），最终 argmax 校准分数；辅助 loss 还有 proposal-centric mapping（on-road/on-route BCE）与 collision prediction（BCE+L1）；
  - v2 `DriveJEPAModel` 额外有 guarded `calibrate_score`，使用 `past_ego_simulated_states`/`observation_interval`/`metric_cache` 做 `PDMSimulator` 与 `ego_is_two_frame_extended_comfort` 重加权（内含 TODO），但快照 feature builder 不产出这些 key，路径未验证/疑似外部数据层未闭环。
- **训练设置**：论文 planner **2×A30，20 epochs，total batch 64**，Adam lr1e-4（backbone lr1e-5）；脚本 `torchrun --nproc_per_node=gpu`，`batch_size=32`；v1/v2 ResNet34 脚本 `max_epochs=25`（vs 论文 20）；README 称 tested on **two L40S/A30/V100 GPUs**。
- **输入/输出**：ViT/L 路径只取 `cam_f0` 当前+前一帧（`cameras[-1]`/`cameras[-2]`，crop `[28:-28]` 后 resize 512×256），`lidar_pc=[]`；ResNet34 路径按 config 注释 `4 surround cameras (1 frame)`，`bev_feature_build.LoadMultiViewImageFromFiles` 读取 `cam_b0/cam_f0/cam_l0/cam_r0`，ImageNet normalize + scale 0.4 → 448×768 padded；输出 8 poses @0.5s = 4s，无 LiDAR/radar。

---

## 3. 结果（论文/发布文档报告，未本地复现）

| 项 | 结果 |
|---|---|
| NAVSIM v1 perception-free ViT/L | **89.0 PDMS**（NC98.7/DAC96.2/EP82.9/C100/TTC95.5） |
| NAVSIM v1 perception-based ResNet34 | **91.5 PDMS**（98.2/98.0/88.8/99.9/94.2） |
| NAVSIM v1 perception-based ViT/L | **93.7 PDMS**（99.1/98.2/91.4/99.9/96.2；README abstract 与 checklist 写 **93.3** 冲突） |
| NAVSIM v2 ResNet34 / ViT/L EPDMS | **85.4**（NC98.8/DAC97.4/DDC99.0/TL99.8/EP83.5/TTC98.0/LK96.2/HC98.1/EC85.6）/ **87.8**（98.4/98.6/99.1/99.8/88.4/97.8/97.6/97.9/84.8） |
| NAVSIM v2 模块消融（Table 6） | V-JEPA2 init 84.1 → +driving pretraining 85.8 → +MTD 86.1 → 无 momentum 84.5 → full **87.8** |
| NAVSIM v2 Npseudo 消融 | 0/1/2/4/8 = 87.2/87.8/87.7/87.8/87.5 EPDMS |
| Bench2Drive 论文 Table 4 | Efficiency 157.85 / Comfort 30.24 / **SR 36.82% / DS 64.52**；**code/checkpoint 未发布** |
| 延迟/VRAM | **未报告/未实测** |

---

## 4. 代码级契约/发现

1. **输入因果、未发现未来帧泄漏**：`DriveJEPAFeatureBuilder.compute_features`（v1/v2）只对 `agent_input.cameras[-1]` 与 `[-2]` 取当前/前一帧 `cam_f0`（ViT/L）；`DriveJEPAFeatureBuilder`（free）取 `cameras[-1]`/`[-2]`；目标 `DriveJEPATargetBuilder` 只用 `scene.get_future_trajectory(...)` 作监督；`SensorConfig` 中 `lidar_pc=[]`，LiDAR 直方图 helper 被注释/未在 compute_features 调用；未读取未来相机帧。ego_statuses 用当前或历史序列，未发现未来状态进入输入特征。
2. **论文“单前视相机”与代码 ResNet34 4 相机不一致**：ViT/L 默认 `image_architecture="vit_large"` 只使用 `cam_f0`（`num_cams` 返回 1）；但 config 注释与 `bev_feature_build.py` 明确 `"resnet34": timm ResNet34 on 4 surround cameras (1 frame)`，循环读取 `cam_b0, cam_f0, cam_l0, cam_r0`，`DriveJEPAAgent.get_sensor_config` 对 ResNet34 请求 `cam_f0=[3]`、`cam_l0/cam_r0/cam_b0=[3]`；对 ViT/L 也请求 l0/r0/b0 但 feature builder 忽略（额外 I/O，不进入模型）。论文 Table 2 报告 ResNet34 91.5 与 ViT/L 93.7，但正文称只使用 front-view camera，对 ResNet34 变体不准确。
3. **配置/脚本多处不一致**：
   - v1 `drive_jepa_perception_based_resnet_agent.yaml`：`proposal_num: 64`、`num_pseudo_targets: 1`；v2 对应 yaml：32、2；论文 Np=32；`drive_jepa_config.py` 默认 32/4；
   - v1/v2 ResNet 训练脚本 `max_epochs=25`，ViT/L 脚本与论文 `max_epochs=20`；
   - v1 perception_based eval 脚本 CHECKPOINT 硬编码作者环境 `/home/linhan/navsim_workspace/exp/Drive-JEPA-cache/drive_jepa_perception_based_agent_vitl.ckpt`（其余脚本用 `${NAVSIM_EXP_ROOT}`）；
   - v1 scripts 全部 `export PYTHONPATH=$NAVSIM_DEVKIT_ROOT:$PYTHONPATH`；v2 scripts 只设 `NAVSIM_DEVKIT_ROOT` 无 PYTHONPATH guard（两套 devkit distribution 同名 `navsim`，需 cd/安装对应版本）；
   - v2 feature unique names 仍是 `"pad_feature"`/`"pad_target"`（从 PAD 继承的遗留）；v2 `_get_bev_feature(agent_input)` 改为始终返回 `camera_feature`（修复 v1 需 `return_images=self._config.use_resnet` 的差异），v2 `drive_jepa_model.forward` 调用 `refine(bev_feature, image_feature)` 与原 v1 签名不同。
4. **CWD 相对路径/依赖**：`DriveJEPAAgent.__init__` 无条件 `poses = np.load("./data/8192.npy")`；ViT 路径 `simple_image_encoder.py` / free model 读 `./vjepa2/configs/eval/vitl/in1k.yaml` 与 `$NAVSIM_EXP_ROOT/Drive-JEPA-cache/vitl_merge_3dataset_e50.pt`（`open(fname)` 相对 CWD），脚本假设 CWD 为 `navsim_v1`/`navsim_v2`；`requirements.txt` 固定 `numpy==1.24.0`、`mmcv_full==1.7.2` + `mmdet==2.28.2`（`-f .../mmcv/dist/cu121/torch2.1/index.html`），`bevformer/multi_scale_deformable_attn_function.py` 用 `mmcv.utils.ext_loader` 加载 `ms_deform_attn_backward/forward` CUDA ext；ResNet34 用 `timm.create_model(..., pretrained=True)` 会下载 ImageNet 权重；README 要 Python3.9 + torch2.1.0+cu121；无 CPU/3090 smoke。
5. **训练 simulator/缓存依赖**：训练时 `DriveJEPAAgent`（checkpoint_path==""）创建 Ray 或 `ProcessPoolExecutor` scorer，读取 `NAVSIM_EXP_ROOT/Drive-JEPA-cache/train_metric_cache`（v2 为 `train_metric_cache_v2_pruned`）；`pad_loss` 通过 `score_module/compute_navsim_score.get_scores` 用 `PDMSimulator`/`PDMScorer` 计算 proposals 及 anchors 的 EPDMS/伪目标（阈值 0.95 + anchors_scores_index_v2）；这些是训练期特权 simulator 监督，不在 agent eval forward 中；但训练/复现必须有 HF cache 的 metric cache 与 anchors scores。检查点 `initialize` 用 `torch.load(checkpoint)["state_dict"]` + `self.load_state_dict(...)`（strict 默认 True）；Python3.9/torch2.1 无 weights_only 问题。
6. **B2D 未发布/代码不接线**：README TODO `- [ ] Release code and checkpoints for Bench2Drive` 未勾选；repo 没有 Drive-JEPA B2D agent；`navsim_v1/navsim/planning/script/config/common/agent/b2d_agent.yaml` target 为 `navsim.agents.pad.pad_agent.PadAgent` + `PadConfig`（PAD/iPad baseline），`drive_jepa_perception_based/b2d_config.py` 与 `score_module/compute_b2d_score.py` 存在但未接入任何 agent YAML；论文 Table 4 SR36.82/DS64.52 无法用发布代码复现；无 B2D checkpoint。
7. **v2 calibrate_score 未闭环**：v2 `drive_jepa_model.py` 在 `features` 含 `past_ego_simulated_states` 时调用 `calibrate_score`，使用 `MetricCache`/`observation_interval`/`PDMSimulator`/`ego_is_two_frame_extended_comfort` 重加权 PDM score，代码中有 `# TODO: 1. simulate states; 2. calculate EC; 3. Calibrate pdm_score`；但 v2 `DriveJEPAFeatureBuilder` 不产出 `past_ego_simulated_states`/`observation_interval`/`metric_cache`，标准缓存/eval 路径下该分支不触发，契约未验证；v1 model 无此分支。
8. **发布缺口/许可**：无 Drive-JEPA 视频预训练数据整理（CoVLA/DrivingDojo/OpenScene 330h）与 V-JEPA 预训练脚本，只有 vendored upstream `vjepa2` 通用代码/config；`vitl_merge_3dataset_e50.pt` 与所有 NAVSIM v1/v2 ckpt、metric caches 依赖 HF `LinhanWang/Drive-JEPA`（**未核验/未下载**）；HF API 超时；`setup.py` 非商用 classifier 与 root Apache-2.0 冲突；vjepa2 为 MIT（Meta）+Apache。
9. **无 CARLA/B2D/6V/work-zone**：只有 NAVSIM v1/v2 开环 PDM/EPDMS 代码；无 CARLA/Leaderboard/B2D agent，无 6 相机 fixed-rig 标定/FOV/10Hz 接口，无 LiDAR/radar，无 work-zone/S5。

---

## 5. 对 S7/S5 的判断

**S7：方法 watchlist，不是可部署候选。**

- ViT/L 路径单前视 2 帧 512×256；ResNet34 路径 4 路环视单帧仍是 NAVSIM 开环，且无 fixed-rig 6V/标定/10Hz/CARLA；
- 仅 NAVSIM v1/v2；B2D 论文数字无代码/权重；无 CARLA/B2D agent；
- 老环境 torch2.1.0+cu121/Python3.9/mmcv1.7.2 CUDA ext/timm ImageNet download，和现有 S7 三套环境不同；无延迟/VRAM/3090 数据；
- HF cache/pretrained checkpoint、metric cache、anchors_scores_index 未核验；setup 非商用/ Apache 冲突；
- 可借鉴方法：**V-JEPA 驾驶视频预训练 encoder**、**proposal-centric WADA + simulator MTD 伪教师**、**momentum/complement comfort 重校准选轨迹**；不替代 AlignDrive/SparseDriveV2/HiP-AD。

**S5：无关系。**

- 无 work-zone/S5 评测或 CARLA 控制/教师接口；不改变 LEAD/CaRL 教师路线。

---

## 6. CPU-only 校验

`test_drivejepa_contract.py` 已运行通过（读 snapshot + 论文/代码，CPU only，无 torch 模型 import/权重/GPU）：

```text
OK: Drive-JEPA paper/code/license/contract check (CPU only).
  arXiv 2601.22032v2 CC BY 4.0 (no venue stated); repo Apache-2.0 commit 548bb821 (setup noncommercial classifier conflict)
  V-JEPA 330h pretrain + proposal-centric planner + MTD + momentum selection; NAVSIM v1 89.0/91.5/93.7 (README 93.3); v2 87.8
  B2D paper DS 64.52/SR 36.82% but unreleased (b2d yaml points to PAD); ViT/L front 2-frame 512x256, ResNet34 4 cameras; no future leak/LiDAR
  Requires HF cache, mmcv CUDA ext, torch2.1 cu121; hf weights/caches unverified; method watchlist
```

事实文件：`repos/ad_models/drivejepa/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,LICENSE,requirements.txt,navsim_v1/,navsim_v2/}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2601.22032v2（v1 2026-01-29/v2 2026-07-02，21 页含 NeurIPS checklist，CC BY 4.0，未声明 venue/录用）；作者/单位；repo `linhanwang/Drive-JEPA` commit `548bb821`、Apache-2.0（setup 非商用 classifier 冲突）、7,258KB/212 stars/693 blobs、发布范围；
- 方法：330h V-JEPA 驾驶视频预训练（8×H800 50ep）、perception-free decoder 89.0、proposal-centric WADA 32 proposals、simulator MTD（阈值 0.95/Npseudo 消融）、momentum-aware selection、辅助 map/collision loss；NAVSIM v1 89.0/91.5/93.7（README/checklist 93.3 矛盾）、v2 87.8/85.4、B2D 论文 DS64.52/SR36.82；
- 代码契约：ViT/L/free 输入 current+prev 两帧且无未来帧/LiDAR；ResNet34 实际 4 相机；v1 yaml Np=64/Npseudo=1 vs v2 32/2 vs 论文 32；ResNet 25 epochs；v1 hardcoded 作者路径；v2 无 PYTHONPATH；CWD `./data/8192.npy` + `./vjepa2`；mmcv CUDA ext/timm pretrained；B2D yaml 指向 PAD；v2 calibrate_score keys 未产出；HF cache 未核验；
- 未下载权重/cache、未跑模型/GPU/CARLA。

### 没证明

- HF `LinhanWang/Drive-JEPA` 缓存/权重可访问性、size/hash/license 与 metric cache/anchor scores 完整性；
- 本地 NAVSIM v1/v2 数值复现、真实延迟/VRAM、3090 可运行性；
- B2D 闭环表现/代码、6V/fixed-rig/CARLA/work-zone 适配能力。

---

## 8. 参考

- <https://arxiv.org/abs/2601.22032>
- <https://github.com/linhanwang/Drive-JEPA>（commit `548bb821`）
- `repos/ad_models/drivejepa/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_drivejepa_contract.py`
