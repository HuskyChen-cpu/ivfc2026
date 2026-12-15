# GaLaDrive：语义高斯隐空间的紧凑 World-Action Model；NAVSIM v2 90.0 / Navhard 36.7 EPDMS、421M/140ms A100/1.95GB；无根 LICENSE、checkpoint 未发布、8 相机非 S7 可部署

更新：2026-12-15  
来源：arXiv **2612.22137v1**（2026-12-14，16 页含补充材料；cs.CV；paper **arXiv nonexclusive-distrib 1.0**；无 venue/录用声明）、论文 PDF、GitHub `SYangKay/GaLaDrive` commit `fade8450`（2026-12-12，**无 root LICENSE**；README “Anonymous review implementation”）关键代码/配置/文档/测试审计。只读/CPU；**无权重下载、无 CARLA/GPU 调用**。  
结论先行：GaLaDrive 是**语义高斯隐空间的高效 World-Action Model（WAM）**。Gaussian Perception（ResNet-50–FPN，OPUS 初始化）把**当前帧 8 路环视相机**（320×608）+ 标定融合为统一 3D 语义高斯场景（800 seed queries → 28,800 Gaussians × 21 属性）；GaussianAE 压成确定性 **512×32** latent；WorldDiT 与 ActionDiT（各 12 层、hidden 768、12 heads）通过**单向 MoT attention** 交互：未来 world token 可读 current/future，action token 读全部；独立 flow-matching 时间/噪声；默认推理 **W1/A2**（一次 world 速度评估缓存 K/V + 两次 action Euler 更新）。条件含当前帧 8 相机 + 标定、**42 维 causal ego state**（21 物理值 + 21 validity bits，含历史 ego 运动；**无视觉历史**，config `history_frames: 0`）与 navigation command；**无 LiDAR/radar**；输出 8 个 ego-frame `(x, y, heading)` @0.5s（4s）。结果（论文，未复现）：NAVSIM v2 **Navtest 90.0 EPDMS**、**Navhard 36.7 EPDMS**（两阶段 pseudo-closed-loop reactive）；**421M online 参数、140 ms、1.95 GB peak on 1×A100 batch1**；未来语义 occupancy mIoU 12.55/11.58/10.59/9.37%（1/2/3/4s）。**审计/硬伤**：repo **无根 LICENSE**，README 仍写 anonymous review，**checkpoints “coming soon” 无任何权重**；`THIRD_PARTY_NOTICES.md` 记载 Gaussian aggregation 源自 GUSD，保留 Inria/GRAPHDECO **non-commercial research/evaluation** notice；环境需 Python3.10/torch2.8+cu129、**MMCV 2.1.0 编译算子**、C++/CUDA + GLM headers 的 native aggregation，训练 8×B200。**NAVSIM v2 only、无 CARLA/B2D agent、8 相机非 fixed-rig 6V、无 work-zone/S5**；只作 world-action/表征 **watchlist**，不改 S7 6V 顺序与 S5 教师路线。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **GaLaDrive: An Efficient World-Action Model in Semantic Gaussian Latent Space** |
| arXiv/状态 | **2612.22137v1**（2026-12-14；16 页，6 图含补充材料；cs.CV）；paper license **arXiv nonexclusive-distrib 1.0**；**无 venue/录用声明** |
| 作者/单位 | Sibing Yang*（通讯）, Haoang Lu, Zhenye Wang, Junnan Qi, Jianbo Zhao, Jie Cheng；The University of Tokyo / Xi'an Jiaotong University / Yinwang Intelligent Technologies Co., Ltd. / Peking University |
| 代码/仓库 | `https://github.com/SYangKay/GaLaDrive`，commit `fade845082055d7b3b595e40aa06db82a3367caf`（2026-12-12 “GaLaDrive implementation”），**无 root LICENSE 文件**（GitHub license 未声明）；157 blobs / 75,700 tree bytes；README “Anonymous review implementation” |
| 权重 | **无权重**：README 与 `checkpoints/README.md` 写 **“Checkpoints are coming soon.”**；期望 `perception.pt`、`gaussian_ae.pt`、`world_action.pt`、`gaussian_stats.pt`、`wam_stats.pt`，但 repo/snapshot 无 `.pt/.pth/.ckpt`；无 HF 链接；未下载/未核 |
| 许可/第三方 | `THIRD_PARTY_NOTICES.md`：Gaussian perception 设计参考 GaussianSeed/GUSD，native aggregation 源自 GUSD commit `0a5ab9e59208a09fbd986c28a86b84b138c85f21`，保留 Inria/GRAPHDECO notices 并引用 upstream `LICENSE.md` **non-commercial research and evaluation use**（该 license 文件上游快照未包含，repo 未主张更宽许可）；NAVSIM 集成 pin commit `0a380a9063d7162ec93d0f51e9990ebac585f720`（Apache-2.0）；nuPlan/OpenScene/NuPlan-Occ/OPUS 外部条款 |

---

## 2. 方法/架构/训练/输入输出

- **语义高斯场景**：Gaussian Perception（ResNet-50–FPN，OPUS 初始化，800 seed queries，progressive expansion）输出 **28,800 semantic Gaussians**；每个 21 属性：position 3 + scale 3 + unit quaternion 4 + opacity 1 + **10 个 occupied semantic classes** 概率（empty 不是第十一通道）。感知前端用语义 occupancy 监督（Gaussian-to-voxel aggregation），感知与 AE 在 WAM 两阶段均冻结。
- **GaussianAE**：确定性 autoencoder，输入标准化后的 21 维高斯属性（log scale、unit quaternion、logit opacity、log semantic probs），learned latent queries + 共享 slot embeddings；压缩到 **512×32 latent**；解码重建几何/opacity/语义。
- **WorldDiT / ActionDiT**：各 **12 层、width 768、12 attention heads**；WorldDiT 从零预训练（预测未来 8 帧场景 latent，0.5s 间隔，4s horizon），ActionDiT 从 WorldDiT 兼容 backbone 初始化、输入/输出层新初始化；独立 flow times + 噪声；**单向 MoT**：current world 只读 current；future world 读 current+future；action 读 current+future+action（world 不读 action）。联合训练同时优化 world/action flow-matching loss。
- **推理 W1/A2**：从高斯噪声起，WorldDiT 在 initial noise time 前向一次，缓存每层 current/future K/V；ActionDiT 做两次 Euler 更新复用同一 cache；解码 Gaussian/occupancy 仅在显式场景输出时需要。无 PDMS RL、无 learned trajectory scorer。
- **条件/输入**：**当前帧** 8 相机 `cam_f0/cam_l0/cam_l1/cam_l2/cam_r0/cam_r1/cam_r2/cam_b0`，320×608 + calibration；**无视觉历史**。`causal ego state` 42 维 = 21 physical values（backward-difference velocity/acceleration/yaw rate + 4 requested past pose/time slots） + 21 validity bits；raw reader 用 4 个可用 ego status，−2s slot 不可用并被 mask；navigation command（train-derived vocabulary + unknown）。**无 LiDAR/radar**。
- **输出**：8 个未来 ego-frame `(x, y, heading)` @0.5s（4s）；`GaLaDriveAgent` 校验 finite 8×3 后封装 NAVSIM `Trajectory`。
- **训练**：4 阶段，**8× NVIDIA B200**：
  1. Gaussian Perception：12 epochs，global batch 64，576,025 train frames，108,012 optimizer updates（9,001/epoch），FP32，lr 5e-4→1e-4，grad clip 35；
  2. GaussianAE：20 epochs，batch 32，BF16，lr 1e-4→5e-6，1000 warmup；
  3. WorldDiT pretraining：100 epochs，batch 64，WorldDiT from scratch，lr 1e-4→1e-6，EMA 0.999，perception/AE frozen；
  4. Joint fine-tuning：85,109 official navtrain anchors，100 epochs，batch 192，lr 1e-4→1e-6，world/action losses active，perception/AE frozen。
- **数据**：OpenScene trainval 2 Hz 与 NuPlan-Occ r400 对齐；训练 576,025 frames（1,046 logs）/验证 27,115 frames（61 logs）；用 nuPlan HD map 精修 background 为 road/road-line 类别，共 10 occupied classes（other ground/static, vehicle, bicycle, pedestrian, traffic cone, barrier, construction zone/sign, generic object, road, road line）+ empty + ignore；grid `[200,200,16]`，0.5m voxel，`[-50,-50,-3,50,50,5]`；window = 当前 + 8 future @0.5s，不跨 log。
- **计算/延迟**：论文 Table 3/4 报告 **421M online parameters**、**140 ms**、**1.95 GB peak** on single A100 batch 1（image-to-trajectory；含 preprocessing 的 benchmark scope 另算，排除 disk I/O/评分）。

---

## 3. 结果（论文报告，未复现）

| Benchmark | 结果 |
|---|---|
| **NAVSIM v2 Navtest**（12,146 real scenes，single-stage non-reactive） | **EPDMS 90.0**；NC 98.3 / DAC 98.1 / DDC 99.8 / TLC 99.9 / EP 87.7 / TTC 97.9 / LK 98.5 / HC 98.2 / EC 81.4；421M；A100 140ms/1.95GB |
| **NAVSIM v2 Navhard**（450 real + 5,462 synthetic，two-stage pseudo-closed-loop，reactive both stages） | **combined EPDMS 36.7**（Table 1 显示在 Stage 1 行）；Stage 1：NC 97.6 / DAC 92.4 / DDC 99.6 / TLC 99.6 / EP 84.1 / TTC 96.0 / LK 97.6 / HC 97.8 / EC 74.7；Stage 2：NC 81.4 / DAC 76.4 / DDC 89.2 / TLC 98.2 / EP 84.9 / TTC 79.1 / LK 52.1 / HC 96.4 / EC 59.9 |
| 未来语义 occupancy（validation） | mIoU **12.55 / 11.58 / 10.59 / 9.37%**（1/2/3/4s）；occupancy baseline 10.26 / 8.23 / 6.56 / 5.29% |
| 消融（Table 4） | 无 world loss Stage 2：Navhard/Navtest 33.2 / 88.3；无 scene repr（只用 ego+nav）：17.8 / 68.3；occupancy repr：24.8 / 83.2；full Gaussian：36.7 / 90.0 |
| 采样预算（Table 7） | W1/A2 36.7/90.0 @140ms；W2/A2 36.8/90.2 @189ms full；W5/A2 35.7/90.0 @308ms；更多 world 步骤不稳定且更慢 |
| 基线对比 | Navhard：GaLaDrive 36.7 vs DriveLaW 2.1B 30.6、EponaV2 6.7B 36.1（+0.6）、Metis 6.1B 32.2、DriveVLA-W0 7.5B 24.4；Navtest：90.0 vs Drive-JEPA 311M 87.8、Metis 6.1B 89.5、DriveLaW 88.6、human 90.3 |

> 注：Navhard 的 combined EPDMS 36.7 在论文 Table 1 的 Stage 1 行末列给出；Stage 2 行只列子指标，不单独给 Stage 2 EPDMS。

---

## 4. 代码级/仓库/许可/审计

1. **评估 agent 契约**：`src/galadrive/evaluation/navsim_agent.py` 的 `GaLaDriveAgent`：
   - `get_sensor_config()` 请求全部 8 相机 `[3]`（`cam_f0/l0/l1/l2/r0/r1/r2/b0`），`lidar_pc=False`；`TrajectorySampling(num_poses=8, interval_length=0.5)`，`requires_scene=False`；
   - `TokenAwareSceneLoader` 给 `AgentInput` 附加 `(log_name, token)` 的 `galadrive_sample_key`，仅用于确定性噪声；synthetic scene 使用自己的 sensor blobs/ego；
   - `predict_scene` 把 `lidar2img` 改名 `projection_matrices`、`command` 改名 `navigation_command`，`planning_only=not load_decoder`。
2. **相机预处理**：`src/galadrive/data/cameras.py` 的 `preprocess_cameras` 强制显式 `coordinate_frame`（`ego`/`lidar`）、`undistort`、`native_hw`，且 `output_hw` 必须 `(320, 608)`；支持 `cv2.undistort`、按训练 recipe resize/crop（文档为 864×1600、bottom crop 0.02）、RGB 归一化、bilinear antialias resize 到 320×608、同步缩放投影矩阵行；不替缺失标定。`agent_input_to_model_inputs` 取 `agent_input.cameras[-1]` 当前帧 8 相机和全部 ego_status 历史，经 `encode_conditioning` 生成 `ego_state`/`command`。
3. **checkpoint 严格契约**：`src/galadrive/models/wam_contract.py` 的 `validate_wam_checkpoint` 要求 payload 显式 `stage`（`world_pretrain` 或 `joint_finetune`）+ `model_config.wam` metadata，校验 `history_frames=0`、`latent_dim=32`、`num_latents=512`、`world_horizon=8`、hidden 768、12 层、12 heads、`ego_input_dim=42`、`driving_command_classes=5`、`action_horizon=8`、`action_dim=3` 等；`world_pretrain` 还校验完成 100 epochs/学习率 schedule/cursor/global_step/EMA 一致。仓库 `tests/test_wam_contract.py` 覆盖 metadata/shape mismatch 拒绝等；**checkpoint 缺失时加载失败是设计行为**（checkpoints README 明说 “No empty .pt files are distributed. Model-loading failures for missing weights are intentional”）。
4. **OPUS 初始化**：`src/galadrive/models/perception/pretrained.py` 的 `load_opus_r50_fpn` 用 `torch.load(..., weights_only=True)`，只允许 `img_backbone.`/`img_neck.` namespace 的严格 identity mapping，先完整校验两模块再一次性写入，记录 SHA256；decoder/optimizer 不加载。外部 OPUS R50-FPN checkpoint 需自备。
5. **环境重**：`environment.yaml` Python 3.10、torch 2.8.0、torchvision 0.23.0、numpy 1.26.4、mmengine 0.10.7、mmsegmentation 1.2.2（cu129 wheel index）；`docs/installation.md` 要求 **MMCV 2.1.0 with compiled operators**（不能用 mmcv-lite，需匹配 torch/CUDA 编译）和 C++/CUDA compiler + GLM headers 编译 native Gaussian aggregation；训练脚本 `torchrun --nproc_per_node=8`，global batch 等由配置声明并拒绝意外改动。非 S7 现有 3090 环境可直接复用。
6. **无 root LICENSE + GUSD 非商用 notice**：repo tree 只有 `THIRD_PARTY_NOTICES.md` 与 `occ_baseline/licenses/` 三个第三方 license（Apache-2.0 / MIT-LovaszSoftmax / MIT-taming-transformers），**无根代码 LICENSE**；THIRD_PARTY_NOTICES 明确 GUSD aggregation 上游 notices 引用 non-commercial research/evaluation use，且未包含 upstream LICENSE.md、未主张替代许可。代码/权重再分发/商用前需作者/法务澄清。
7. **无权重/无 HF 链接**：README “Checkpoints are coming soon”；`checkpoints/README.md` 列期望的 5 个文件与用途；本地 snapshot/仓库无 `.pt/.pth/.ckpt`。HF/权重未核、未下载。
8. **NAVSIM v2 only，无 CARLA/B2D**：repo 只提供 raw-image NAVSIM v2 agent / official runner integration / visualization / occupancy 评估，无 CARLA/Bench2Drive/Fail2Drive agent；无 work-zone/S5 场景或教师接口。8 相机 320×608、当前帧、FOV/rig 由 calibration+preprocess 决定，不是 S7 fixed-rig 6V 1600×900 FOV70/110，也无 LiDAR/radar。

---

## 5. 对 S7/S5 的判断

**S7：world-action/表征方法 watchlist，不是部署候选。**

- 可借鉴：紧凑语义高斯 latent 作为 world 预测目标（不预测外观视频）、GaussianAE 压缩、单向 MoT world→action feature reuse（W1/A2 节省推理）、42 维 causal ego state 的 validity mask 设计；
- 不可直接用于 S7：无权重、无根 license、GUSD 非商用 notice；NAVSIM v2 only 无 CARLA agent；8 相机 320×608（非 fixed-rig 6V + LiDAR/radar）；torch2.8/cu129 + MMCV 编译算子/CUDA 源码 + 8×B200 训练；140ms A100 不是 3090/20Hz 证据；
- **不改变 S7 6V 顺序**：AlignDrive primary → SparseDriveV2 conditional（权重 license）→ HiP-AD hold（FA fallback smoke）；SafeDriveVLA 仍为单前视 fallback；Orion-Lite 为轻量备选（license 未声明）。

**S5：无施工区/教师证据。**

- 无 work-zone 场景、无 LEAD/PDM-Lite scenario 语义接口、无 CARLA；不改变 S5 教师/bridge 路线。

---

## 6. CPU-only 校验

`experiments/ad_models/test_galadrive_contract.py` 已运行通过（读 snapshot/论文事实 + 关键源码/配置/文档/测试，CPU only，无 CARLA/GPU/权重）：

```text
OK: GaLaDrive paper/repo/license/contract check (CPU only).
  arXiv 2612.22137v1 (2026-12-14, 16 pages, arXiv nonexclusive-distrib 1.0; no venue)
  repo SYangKay/GaLaDrive fade8450; no root LICENSE; checkpoint coming soon; GUSD non-commercial notice
  8 cameras 320x608 current frame + calibration + 42-d causal ego + nav command; no LiDAR/radar; output 8x3 @0.5s
  semantic Gaussians 28,800 x 21 attrs, GaussianAE 512x32, WorldDiT/ActionDiT 12L/768/12 heads, W1/A2
  NAVSIM v2 Navtest 90.0 / Navhard 36.7 EPDMS; 421M; A100 140ms / 1.95GB; 8xB200 training
  strict WAM checkpoint metadata contract + missing weights; NAVSIM v2 only, not S7/S5; method watchlist
```

事实文件：`repos/ad_models/galadrive/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2612.22137v1、16 页、6 作者/单位、无 venue、paper arXiv nonexclusive；
- repo `SYangKay/GaLaDrive` commit `fade8450`、157 blobs/75.7KB、无根 LICENSE、checkpoint 未发布、THIRD_PARTY_NOTICES GUSD non-commercial notice；
- 输入 8 相机 320×608 当前帧 + calibration + 42 维 causal ego + command；无 LiDAR/radar、无视觉历史、`history_frames: 0`；输出 8×3@0.5s；
- 架构/训练配置（28,800 Gaussians × 21 attrs、GaussianAE 512×32、WorldDiT/ActionDiT 12L/768/12h、W1/A2、4 阶段、8×B200、数据规模）；
- 论文结果口径（Navtest 90.0 / Navhard 36.7 / 421M / A100 140ms / 1.95GB / occ mIoU）与评估 agent/相机/checkpoint 契约；
- 无 CARLA/B2D、8 相机非 S7 fixed-rig、无 S5。

### 没证明

- 权重是否存在/何时发布/许可；本地环境安装、MMCV/CUDA 编译、8 卡训练或单卡推理；
- 任何 EPDMS/mIoU/latency/VRAM 复现；3090 显存/延迟；S7/S5 可迁移性；
- `occ_baseline/` 或完整训练代码的端到端可运行性（本次仅审计 mainline 关键文件）。

---

## 8. 参考

- <https://arxiv.org/abs/2612.22137>
- <https://github.com/SYangKay/GaLaDrive>（commit `fade8450`）
- `repos/ad_models/galadrive/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_galadrive_contract.py`
