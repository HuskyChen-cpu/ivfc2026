# Latent-WAM：ACM MM 2026；DINOv2-Base + WorldMirror 几何蒸馏（训练期）+ DLWM 丢推理；3 相机 224×448 单帧，104M/107ms A100；NAVSIM v2 EPDMS 89.3

更新：2026-12-15  
来源：arXiv **2603.24581v2**（v1 2026-03-25，v2 2026-10-18，19 页；cs.CV/cs.RO；**ACM MM 2026 Poster**，DOI 10.1145/3767308.3835210；ACM PDF 写 **CC BY 4.0**，arXiv abs 页列 arXiv nonexclusive-distrib 1.0）、论文 PDF、GitHub `yukki555/Latent-WAM` commit `504508a7` 代码/config/docs/evals/tests snapshot（root Apache-2.0；WorldMirror submodule 单独 Tencent 许可）。只读/CPU；**ModelScope 权重与 DINOv2/WorldMirror 权重未访问/未核验/未下载，未跑 GPU/CARLA/模型**。  
结论先行：Latent-WAM 是面向 NAVSIM v2 的**perception-free 端到端规划器**，核心是把**几何蒸馏 + 压缩场景 token + 训练期多帧 latent world model** 作为表征学习手段，推理时丢掉 world model：  
- **SCWE（Spatial-Aware Compressive World Encoder）**：DINOv2-Base（86.6M）+ 每视角 16 个 learnable scene queries 把 3 路相机图像压成 compact scene tokens；训练期从冻结 **WorldMirror** 几何 foundation model（VGGT 系，2048-d patch features）做 cosine 几何蒸馏，几何特征离线缓存，**推理不用 WorldMirror**；  
- **DLWM（Dynamic Latent World Model）**：因果 Transformer decoder + 3D-RoPE，训练期以 **[-1.5, 0, 2, 4] s 四帧**做 teacher-forcing 未来 world-status 预测（scene tokens + ego command/velocity/acceleration，EMA target encoder 总 191M，仅 104M 可训练），**推理完全丢弃**；  
- **Trajectory decoder**：4 层 transformer（hidden256/8heads/FFN1024），4 个 command-conditioned modes，输出 8 poses @0.5s（4s）；代码按 command argmax 直接选 mode（`mode_logits` 返回但未用于选轨迹）。  
输入仅**当前帧 3 路相机** `cam_l0/cam_f0/cam_r0`，resize 455×256 → center crop **224×448**，ImageNet normalize + ego_status 8 维（command4+vel2+accel2），无 LiDAR；**推理单次 forward，104M / A100 107ms**。论文/README 报告 **NAVSIM v2 EPDMS 89.3**（NC98.1/DAC97.3/DDC99.6/TLC99.8/EP87.7/TTC97.3/LK97.6/HC98.1/EC87.3）与 **HUGSIM 436 场景 zero-shot 45.9 RC / 28.9 HD-Score**（非 CARLA 3DGS；repo 无 HUGSIM 代码）；训练 32×A100 100 epochs global batch 512（release launcher 默认 8 nodes×8 GPUs=64 卡，batch8/卡，global batch 仍 512）。代码审计：推理输入因果（仅当前帧 3 相机 + ego status，无未来帧/LiDAR/DLWM/WorldMirror）；eval `latent_wam_epdms.py` 强制 CUDA、单阶段 navtest、`human_penalty_filter=True` 默认、all rows valid=True、平均原始 score（README/docs 要 ×100 才是 89.3；CLI JSON 字段 `epdms` 直接打印未乘 100 的 score）；checkpoint 严格 tensor-only 加载且 ModelScope 权重有预期 SHA256 但未核；**WorldMirror 子模块 Tencent 许可 + NOTICE 明确警告发布权重用 WorldMirror 特征监督训练，权重是否构成衍生作品是法律问题，公开分发前需法务批准**；default 训练配置合并 train+val logs 且 5 batch 验证来自训练子集非 held-out；无 6V/fixed-rig/CARLA/B2D/work-zone；仅方法 watchlist，非 S7 可部署。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **Latent-WAM: Latent World Action Modeling for End-to-End Autonomous Driving** |
| arXiv/状态 | **2603.24581v2**（v1 2026-03-25，v2 2026-10-18；19 页；cs.CV/cs.RO）；**ACM MM 2026 (Poster)**，DOI `10.1145/3767308.3835210` |
| 许可 | ACM PDF 写 **CC BY 4.0**；arXiv abs 页列 arXiv nonexclusive-distrib 1.0（两者不一致）；repo root **Apache-2.0**；**WorldMirror submodule** Tencent HunyuanWorld-Mirror Community License（地域/用途/输出/再分发限制）；NOTICE 声明发布权重经 WorldMirror 特征监督训练，权重是否派生/公开分发需法务批准 |
| 作者/单位 | Linbo Wang, Yupeng Zheng, Qiang Chen, Shiwei Li, Yichen Zhang, Zebin Xing, Qichao Zhang, Xiang Li, Deheng Qian, Pengxuan Yang, Yihang Dong, Ce Hao, Xiaoqing Ye, Junyu Han, Yifeng Pan, Dongbin Zhao；MAIS-SKL CASIA、重庆长安汽车、中关村学院、清华、国科大、武汉大学 |
| 代码/许可 | repo `yukki555/Latent-WAM` root **Apache-2.0**，commit `504508a73e92f846a099fae11bcfd97d41278d55`（2026-10-22 “Update default training recipe”），42,493KB / 15 stars / 1 fork / 242 blobs；README clone URL 写 `Jinhsi555/Latent-WAM`（与 GitHub `yukki555` 不同） |
| 发布范围 | NAVSIM v2 agent/model/training/cache/eval/tests/docs；**无 HUGSIM 代码**（README 明说仅 NAVSIM implementation/evaluation workflow）；无 CARLA/B2D agent |
| 权重点 | docs 指向 **ModelScope `Jinhsi555/Latent-WAM`** 的 `model.safetensors`（预期 SHA256 `b25a52e3d96b7d92faf99e6d9a61eccabb07137ca93c10d83bc1422ef0c17bb1`）、config.json、conversion_report.json；DINOv2-Base 默认 `facebook/dinov2-base` 自动从 HF 下载（可 `DINOV2_PATH`/`--vision-model` 本地覆盖）；WorldMirror 仅训练 cache 生成用；**本环境全部未访问/未核验/未下载** |

---

## 2. 方法

- **SCWE（Spatial-Aware Compressive World Encoder）**：
  - **DINOv2-Base（86.6M）**；每个视角预置 **16 个 learnable scene queries** 与图像 patch tokens 拼接送入 DINO encoder，经 MLP 投影到 hidden 256 得到每视角 scene tokens；  
  - **几何蒸馏**：冻结 **WorldMirror**（VGGT 系）对多视图图像抽 patch-level 2048-d 几何特征 `f_g(I)`；SCWE 的图像 patch tokens 经 `geometry_projector` 投影到 2048-d，LayerNorm 后对 `f_g(I)` 做 cosine alignment loss；几何特征只在训练 cache 离线预计算一次（`[N,3,519,2048]`，patch_start_index=7，其余 512 tokens 对齐 DINO patches），训练/推理不重复跑 WorldMirror；  
  - 相机外参/内参预处理：resize 到 455×256 → center crop 224×448，调整 intrinsics，`invert sensor2lidar` extrinsics，WorldMirror condition flags `[1,0,1]`（camera pose + intrinsics，不含 depth）。
- **DLWM（Dynamic Latent World Model，仅训练）**：
  - 输入时间帧 `[-1.5, 0, 2, 4] s`（NAVSIM frame indices `(0,3,7,11)`，current index 3）；将多视角 scene tokens 聚合成每帧 world status，再拼 ego status embedding（command/velocity/acceleration）；  
  - 因果 Transformer decoder + **3D-RoPE**（时间/视角/learned scene-token slot 坐标）；teacher forcing mask：同帧块内双向，跨帧只能 attend 当前及更早块；`block_diagonal`（released model/July run）或 `block_causal`（public agent YAML 选的新默认；推理不用 DLWM）；  
  - 预测 multi-frame future world status 与未来 ego status（command CE + velocity/acceleration MSE）；EMA target encoder momentum 0.999，与 online encoder 对称；训练总参数 **191M**，其中可训练 **104M**；  
  - 推理时 **DLWM 完全丢弃**（不做未来 rollout），只保留 SCWE + trajectory decoder 单次前向。
- **Trajectory Decoder**：4 层 Transformer decoder（model_dim 256, 8 heads, FFN 1024），**4 个 command-conditioned modes**；每 mode 输出 8 poses `(x,y,heading)` @0.5s（4s，local ego frame）；`TrajectoryHead` 用 `command` argmax 直接索引 mode（`mode_logits` 仍计算但未用于选择）。
- **训练**：论文 **32×A100，100 epochs，global batch 512，AdamW lr 2e-4 / wd 0.05，10% linear warmup + cosine 到 1e-6，BF16，约 2 天**；loss 权重论文 α=0.1 geometry, β=0.2 world model, γ=0.1 ego；released config `trajectory=1.0, world_model=0.2, geometry=0.1, ego_status=0.2`；默认 launcher **8 nodes×8 GPUs=64 卡**、per-GPU batch 8、accumulation 1 → global batch 512（与论文 32×A100 不一致）；默认 `all_navtrain_training` **合并 train+val logs** 训练，且 5 个 monitored validation batches 来自同一训练子集（非 held-out；`TRAINING_CONFIG=default_training` 才分 train/val）；cache 格式 images uint8 `[N,3,224,448,3]`（left/front/right）、geometry float32 `[N,3,519,2048]`、ego_status `[N,8]`、samples 四帧 tokens + future trajectory `[8,3]`；旧 sample-level cache 不兼容需重建。
- **输入/输出**：eval/inference 当前帧 3 相机 `cam_l0/cam_f0/cam_r0` 224×448 + ego_status 8 维；输出 4 modes × 8 poses @0.5s = 4s；无 LiDAR/radar。

---

## 3. 结果（论文/README 报告，未本地复现）

| 项 | 结果 |
|---|---|
| NAVSIM v2 EPDMS | **89.3**（NC 98.1 / DAC 97.3 / DDC 99.6 / TLC 99.8 / EP 87.7 / TTC 97.3 / LK 97.6 / HC 98.1 / EC 87.3） |
| HUGSIM 436 场景 zero-shot（非 CARLA 3DGS） | **RC 45.9 / HD-Score 28.9**（RC E84.2/M42.5/H30.6/X35.5；HD E72.5/M24.0/H12.2/X18.1；论文/README 报告，repo 无 HUGSIM eval 代码） |
| 参数/延迟 | 推理 **104M**（World Encoder 86.6M + Trajectory Decoder 8.4M + all modules 104M；训练总 191M 含 EMA）；**A100 batch1：100ms encoder + 6ms decoder = 107ms**；论文 PDF 未给显存数值（1.1GB 仅外部摘要提及，未从 PDF 核实） |
| 组件消融 EPDMS | 直接 patch tokens 87.9 → 压缩 87.7 → +world model 88.0 → +ego status 88.3 → +geometry 88.6 → +geometry+world model 89.0 → full **89.3** |
| 几何注入消融 | w/o geometry 88.3；concatenation 88.0；**distillation 89.3** |
| vision backbone | DINO-Small 86.3 / **DINO-Base 89.3**；Small-LoRA 84.7 / Base-LoRA 68.5（LoRA 明显崩） |
| 时间监督 stride | 0→8 88.4；**−3→0→4→8 89.3**；−3→−2→−1→0→2→4→6→8 89.1 |

---

## 4. 代码级契约/发现

1. **推理输入因果、无未来帧/无 LiDAR**：`LatentWAMAgent.get_sensor_config` 调用 `build_camera_sensor_config([CURRENT_FRAME_INDEX])`，`CURRENT_FRAME_INDEX=3`；`SensorConfig` 只开 `cam_l0/cam_f0/cam_r0` 当前帧，`lidar_pc=False`，其余相机 False。`LatentWAMFeatureBuilder.compute_features` 只取 `agent_input.cameras[3]` 的 3 路图像和 `ego_statuses[3]`；`LatentWAMTargetBuilder` 只取 future trajectory 监督；`LatentWAMModel.predict(images [B,3,224,448,3], ego_status [B,8])` 单次编码 + trajectory decoder，不调用 DLWM/temporal_world_model/WorldMirror/future 状态。训练才用 `(0,3,7,11)` 四帧及未来帧 teacher-forcing 监督（不是推理输入）。
2. **三相机 224×448 单帧**：`CAMERA_NAMES=("cam_l0","cam_f0","cam_r0")`（左/前/右），`preprocess_camera_images` 明确 resize `(256,455)` → center crop `(224,448)`，bicubic antialias，ImageNet mean/std，通道为 HWC uint8；模型 `predict` 校验恰好 3 views RGB；与 S7 6V/fixed-rig、LiDAR 完全不同。
3. **单阶段 ePDMS eval**：`navsim/evaluate/latent_wam_epdms.py`：
   - 只支持单阶段 NAVSIM v2 navtest（默认 split=navtest）；**强制 CUDA** `if not torch.cuda.is_available(): raise RuntimeError`；PDM 模拟/评分在 CPU；
   - `PDMScorerConfig(human_penalty_filter=config.human_penalty_filter)`，默认 **`human_penalty_filter=True`**，CLI `--no-human-penalty-filter` 可关；docs 说开启以匹配报告协议；
   - 所有行无条件 `score_row["valid"]=True`；无 per-sample try/except（失败即中止）；`average_all_frames` 对 score 列 `mean(skipna=True)`；
   - `_find_previous_tokens` 额外加载相邻前帧 token 只用于 two-frame extended comfort，最后过滤回 `target_tokens`，不计入平均；
   - **输出/CLI 口径**：脚本打印 JSON 字段 `epdms = float(average_row["score"])`，**没有乘 100**；README/docs 写明输出 CSV `average_all_frames` 的 `score × 100` 才是 89.3，需检查不要误报 0.893；无 navhard 两阶段 eval 脚本。
4. **检查点严格加载**：`load_model_weights` 支持 `.safetensors`（safetensors load_file）或 `.ckpt`（`torch.load(..., weights_only=True)` 要求 `state_dict` mapping）；`_normalize_model_weights` 只接受裸 key 或统一 `agent.model.` 前缀，混合命名空间报错；`LatentWAMAgent.initialize` 校验可选 `target_dino_encoder.*` 完整性/shape，若推理模型无 target encoder 则剔除；随后 `load_state_dict(strict=False)`，在默认 `runtime.strict_checkpoint=True` 下 missing/unexpected 仍 `RuntimeError`；最后 `to(device or cuda if available else cpu)`。公开 safetensors 不含 optimizer/target-encoder state（不能精确 resume epoch 84）；docs 给出预期 SHA256 `b25a52e3...`，本环境未下载/核验。
5. **DINOv2/WorldMirror 依赖与 cache**：`VisionConfig.model_id="facebook/dinov2-base"` 经 `AutoModel.from_pretrained` 加载；不设 `DINOV2_PATH`/`--vision-model` 时会联网下载 HF 权重；`run_latent_wam_caching.py` 需 WorldMirror submodule/权重导出几何 cache（images uint8 `[N,3,224,448,3]`、geometry `[N,3,519,2048]`、ego_status `[N,8]`）；cache 生成完以后训练/推理不实例化 WorldMirror；旧 sample-level cache 无兼容 reader。
6. **训练/配置不一致**：
   - 论文 **32×A100** vs 默认 launcher **8 nodes×8 GPUs=64 卡**（per-GPU batch 8、global batch 512；论文 global batch 512 100 epochs ~2 天）；
   - 默认 `all_navtrain_training` YAML `limit_val_batches: 5` 注释明说 validation subset 也用于训练（non-held-out），docs 再次确认；`TRAINING_CONFIG=default_training` 才用独立 train/val logs；
   - 默认 agent YAML `temporal_attention_mask: block_causal`，训练 docs 说 released model/July run 用 `block_diagonal`（新 run 默认 block_causal）；推理不使用 DLWM，所以 eval 不受该差异影响，但训练-from-scratch 与 released model 配方不完全一致。
7. **权重/许可核心风险**：
   - 根 Apache-2.0 只覆盖 NAVSIM-derived Python 包；WorldMirror submodule `.gitmodules` 指向 Tencent `HunyuanWorld-Mirror`，单独 **Tencent HunyuanWorld-Mirror Community License**，含地域/用途/模型输出/再分发限制；
   - `NOTICE`/`THIRD_PARTY_LICENSES.md` 明说 released Latent-WAM weights 训练使用了 WorldMirror feature supervision，**这些权重是否构成 WorldMirror 许可下的衍生作品是法律问题，公开权重分发前应取得法务批准**；ModelScope/DINOv2/NAVSIM 数据许可未核；ModelScope 权重未下载；
   - README clone URL `Jinhsi555/Latent-WAM` 与 GitHub repo `yukki555/Latent-WAM` 不一致（可能有重命名/镜像，未核）。
8. **无 CARLA/B2D/6V/work-zone**：repo 仅 NAVSIM 实现/评测；HUGSIM 45.9/28.9 为论文报告，无代码；无 CARLA/B2D agent、无 fixed-rig 6V 标定/10Hz、无 work-zone/S5。

---

## 5. 对 S7/S5 的判断

**S7：方法 watchlist，不是可部署候选。**

- 输入 3 相机 224×448 单帧 + ego status，无 6V/fixed-rig/LiDAR/radar；
- 仅 NAVSIM v2 开环 ePDMS + 论文 HUGSIM 非 CARLA 3DGS；无 CARLA/B2D 闭环 agent；eval 强制 CUDA；
- 104M / A100 107ms 是轻量亮点，但需 DINOv2-Base（HF 下载或本地）+ ModelScope 权重（未核）+ WorldMirror 许可/权重衍生风险；环境 Python3.10/torch2.4.1/CUDA12.4 与现有 S7 三套 env 不同；
- 可借鉴方法：**几何 foundation 特征蒸馏到紧凑 DINOv2 scene queries**、**训练期 latent world model 提升表征但推理丢弃**、**小参数量/单次 forward 的 command-conditioned modes**；不替代 AlignDrive/SparseDriveV2/HiP-AD。

**S5：无关系。**

- 无 work-zone/S5 评测、无 CARLA 控制/教师接口；不改变 LEAD/CaRL 教师路线。

---

## 6. CPU-only 校验

`test_latent_wam_contract.py` 已运行通过（读 snapshot/论文/代码，CPU only，无 torch 模型 import/权重/GPU）：

```text
OK: Latent-WAM paper/code/license/contract check (CPU only).
  arXiv 2603.24581v2 (ACM MM 2026 Poster, ACM PDF CC BY 4.0 vs arXiv nonexclusive); repo Apache-2.0 commit 504508a7
  DINOv2-Base SCWE + WorldMirror geometry distillation (training cache) + training-only DLWM; 3 cams 224x448 current frame + ego status; no LiDAR
  NAVSIM v2 EPDMS 89.3; HUGSIM 436 zero-shot RC/HD 45.9/28.9 paper-only; 104M/191M; A100 107ms; no GPU/CARLA
  Eval requires CUDA, single-stage navtest, human_penalty_filter=True default, prints raw score (x100 doc); strict tensor-only ckpt; WorldMirror license/weight-derivative warning; weights unverified
```

事实文件：`repos/ad_models/latent_wam/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,LICENSE,NOTICE,THIRD_PARTY_LICENSES.md,docs/,navsim/,scripts/,tests/}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2603.24581v2（v1 2026-03-25/v2 2026-10-18，19 页）ACM MM 2026 Poster/DOI、paper CC BY 4.0 vs arXiv nonexclusive 双口径；作者/单位；repo commit `504508a7`、Apache-2.0、42,493KB/15 stars/242 blobs、WorldMirror submodule 单独许可及 NOTICE 权重衍生法律警告；
- 方法：DINOv2-Base SCWE + 16 queries/view + WorldMirror 2048-d 几何蒸馏 + DLWM 4-frame teacher forcing/3D-RoPE/EMA + 104M 推理/191M 训练 + 4 command modes/8 poses@0.5s；3 相机 224×448 当前帧 + ego_status8，无 LiDAR；
- 结果：NAVSIM v2 EPDMS 89.3 及子指标；HUGSIM 436 zero-shot 45.9 RC/28.9 HD（paper-only）；A100 107ms；消融/backbone/stride；训练 32×A100 100 epochs vs released 64 GPU launcher；
- 代码契约：eval 仅当前帧/无未来帧/无 LiDAR；强制 CUDA；human penalty filter 默认开；all valid=True；score×100 口径与 CLI 未乘 100；checkpoint tensor-only 严格加载/预期 SHA256；DINOv2 下载/WorldMirror cache；默认训练合并 train+val logs 非 held-out；无 HUGSIM/CARLA/B2D/6V/work-zone；
- 未下载权重/数据、未跑模型/GPU/CARLA。

### 没证明

- ModelScope `Jinhsi555/Latent-WAM` 权重可访问性/size/hash/license、DINOv2-Base/WorldMirror 权重与 terms、NAVSIM/OpenScene 数据；
- 本地推理延迟/显存/3090 可运行性、NAVSIM/HUGSIM 数值复现、训练配方复现；
- WorldMirror 权重衍生法律结论；6V/fixed-rig/CARLA/B2D/work-zone 适配。

---

## 8. 参考

- <https://arxiv.org/abs/2603.24581>
- <https://github.com/yukki555/Latent-WAM>（commit `504508a7`）
- <https://modelscope.cn/models/Jinhsi555/Latent-WAM>（未核验）
- `repos/ad_models/latent_wam/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_latent_wam_contract.py`
