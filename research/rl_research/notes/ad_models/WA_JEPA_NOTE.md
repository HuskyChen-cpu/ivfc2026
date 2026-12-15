# WA-JEPA：CC BY 4.0，V-JEPA 2.1 ViT-L/16 + latent flow 联合世界-动作预测，NAVSIM v2 EPDMS 91.7 / HUGSIM HD 0.4462；4 相机非 6V

更新：2026-12-15  
来源：arXiv **2608.20974v2**（v1 2026-08-21，v2 2026-09-05；paper license **CC BY 4.0**；arXiv metadata 未声明 venue）、论文 PDF、GitHub `AFARI-Research/WA-JEPA` commit `bec29660` 代码/config/docs/tests snapshot（Apache-2.0）。只读/CPU；**HF/Meta 权重未访问/未核验/未下载、未跑 CARLA/GPU/模型**。  
结论先行：WA-JEPA 是 **Afari** 的 V-JEPA-native world-action 模型：把 V-JEPA 2 的随机 mask completion 改为 **hybrid future-masked pre-training**（Full-mask 因果未来预测 + Patch-mask 未来补全，Stage1 在 nuPlan 多视角视频上无动作监督），把未来预测从确定性回归改为 **future latent 条件 flow matching**，并用 **joint future-action predictor**（MMDiT 风格，12 层/hidden512/8 heads）在同一时空 latent 空间联合去噪未来 scene tokens 与 ego trajectory；Stage2 在 NAVSIM navtrain 上动作监督微调，动作监督直接反向影响 world representation。输入为 **4 个相机 `cam_l0/cam_f0/cam_r0/cam_b0`** 的 **4 帧历史 256×512** + 4 历史 ego pose + ego_status 8 维，预测 **8 个 2Hz（4s）waypoint**，无 LiDAR；V-JEPA 2.1 ViT-L/16 + 约 **480.9M 可训练/787.7M 含冻结 EMA encoder**。论文/发布 checkpoint 文档报告 NAVSIM **v2.2 EPDMS 91.7**（NC99.4/DAC98.2/DDC99.7/TLC99.9/EP87.8/TTC98.9/LK98.3/HC98.3/EC88.1；修正前 EPDMS* 88.0）、**v1.1 PDMS 91.8**、**HUGSIM 436 场景 zero-shot 闭环 HD-Score 0.4462**（PDMS0.5717；non-CARLA 3DGS）。Repo 以 **Apache-2.0** 发布训练/NAVSIM 开环 eval/HUGSIM 闭环 adapter/tests，`third_party/vjepa2` 为 MIT+Apache-2.0；但训练要 **64+32 张 A800**，NAVSIM 预设还要求单独下载 Meta **V-JEPA 2.1 ViT-L/16** 预训练 encoder，HF `AFARI-Research/WA-JEPA` 与 Meta 权重本环境均**未核验/未下载**；HUGSIM 是非 CARLA 3DGS 模拟器；4 相机 256×512 不是 S7 fixed-rig 6V；只进 hybrid future-mask + latent flow 联合世界-动作方法 watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **WA-JEPA: Rethinking the Video JEPA Paradigm for World-Action Modeling in Autonomous Driving** |
| arXiv/状态 | **2608.20974v2**（v1 2026-08-21，v2 2026-09-05；cs.CV/cs.AI）；arXiv metadata **未声明会议/录用**；paper license **CC BY 4.0** |
| 作者/单位 | Xinlin Wang, Yujiao Xiang, Yuheng Zhou, Jingqi Wang, Minqing Huang, Jiajie Huang, Dongxu Wei, Tingguang Zhou, Xiyang Wang, Gong Chen, Zhi Xu, Feiyang Tan, Hangning Zhou, Mu Yang；Afari Intelligent Drive、电子科大、东南大学、北邮、天津大学 |
| 代码/许可 | repo `AFARI-Research/WA-JEPA` root **Apache-2.0**，commit `bec29660f5ea46ac73db8e2d0c33c8d1a72c23ad`（2026-09-04 “change denosising steps”），8,881 KB / 92 stars / 131 files；`third_party/vjepa2/LICENSE` 为 MIT（Meta）+ APACHE-LICENSE |
| 权重点 | README/docs 指向 HF `AFARI-Research/WA-JEPA`；NAVSIM 预设另需 Meta **V-JEPA 2.1 ViT-L/16** `vjepa2_1_vitl_dist_vitG_384.pt`；均**未访问/未核验/未下载**；权重 license 未核 |
| 发布范围 | 训练代码 + NAVSIM v1.1/v2.2 开环评测 + HUGSIM 闭环 client/adapter + configs + tests（weights 不在 git） |

---

## 2. 方法

- **视觉 encoder**：**V-JEPA 2.1 ViT-L/16**（Stage1 初始化）；每个相机流作为独立视频处理，历史 tokens 作 context，未来 tokens 被 mask；EMA target encoder 提供 clean target。
- **Stage 1 — hybrid future-masked pre-training**（nuPlan 多视角视频，无动作监督）：
  - **Full-mask**：全部未来 tokens 被 mask，只从历史 context 预测未来 latent（严格因果 past→future）；
  - **Patch-mask**：保留部分未来可见 patches，预测剩余 masked patches，保留 V-JEPA 2 的 partial-mask 能力；
  - 两个分支互补；MSE 监督 clean future latent（x-prediction 参数化）。
- **Stage 2 — joint world-action modeling**（官方 NAVSIM navtrain）：
  - 只用 Full-mask；未来图像仅用于生成 future-latent 监督目标，不作为 student 输入（计划推理时未来图像/GT 动作都不需要）；
  - **MMDiT-style joint future-action predictor**：12 层、hidden 512、8 heads；联合输入历史 context scene tokens、未来 mask/condition tokens、加噪未来 scene tokens、加噪归一化动作 tokens、history actions 与 ego state；未来 scene 输出流对 action tokens 做 stop-gradient；动作流优化归一化动作 MSE + 未来 scene 流 MSE；
  - AdamW、bfloat16、DeepSpeed ZeRO-2、weight decay 0.04、学习率 encoder 1e-5 / scene projector 1e-4 / joint predictor 1.5e-4；
  - **Stage 1 用 64×NVIDIA A800，Stage 2 用 32×A800**，per-GPU batch 4（共 96 GPU 训练资源）。
- **推理**：仅历史多视角图像、历史动作、ego state；未来 scene latents 与动作从高斯噪声初始化，joint predictor 做 **4 步采样**；seed=1 复现发布 EPDMS 口径；论文另用 10 seeds 评估随机性。
- **输入/输出**：4 相机 `cam_l0, cam_f0, cam_r0, cam_b0`；4 历史帧，分辨率 **256×512**；[-1,1] 后 ImageNet mean/std；4 个历史 ego pose @2Hz + ego_status 8 维（4 维 command one-hot + 2 vel + 2 accel）；输出 **8 个未来点 @2Hz（4s）**；无 LiDAR。

---

## 3. 结果（论文/发布文档报告，未本地复现）

| 项 | 结果 |
|---|---|
| NAVSIM **v2.2** navtest EPDMS | **91.7**（NC99.4 / DAC98.2 / DDC99.7 / TLC99.9 / EP87.8 / TTC98.9 / LK98.3 / HC98.3 / EC88.1；EPDMS* 修正前 88.0） |
| NAVSIM **v1.1** navtest PDMS | **91.8**（NC99.5 / DAC98.3 / TTC97.7 / Comfort100 / EP85.0） |
| HUGSIM 436 场景 zero-shot 闭环（non-CARLA 3DGS） | PDMS **0.5717** / NC0.6856 / DAC0.9635 / TTC0.6120 / Comfort0.6620 / RC0.5689；**HD-Score 0.4462**；easy0.7977 / medium0.5563 / hard0.3060 / extreme0.1362；按数据集 nuScenes0.4725 / KITTI-3600.2963 / Waymo0.5542 / PandaSet0.4702 |
| 10 seeds EPDMS 稳定性 | mean 91.7014 / median 91.6960 / range [91.6294, 91.8070] |
| Stage1 mask 消融 EPDMS | 无 Stage1（原 V-JEPA 2）89.5；仅 Patch-mask 91.0；仅 Full-mask 91.3；hybrid **91.7** |
| Stage2 组件消融 EPDMS | action-only 89.9；cascaded future predictor 90.8；joint 无显式 future-latent supervision 91.1；joint+direct regression 90.7；joint+flow **91.7** |
| 参数/延迟/VRAM | 参数 480.9M trainable /787.7M incl EMA encoder；**延迟/VRAM 未报告**；HUGSIM 文档提示约 8.5GB/场景，默认 8 GPU×4 并发 |

---

## 4. 代码级契约/发现

1. **NAVSIM 输入无未来帧泄漏**：`eval/navsim_agent.py` 的 feature builder 只取 `agent_input.cameras[-num_history_image_frames:]`（4 帧历史），`SensorConfig` 只请求 `cam_l0/cam_f0/cam_r0/cam_b0`，`lidar_pc=False`；target builder 只用 future trajectory 8 点作监督；与 DriveWorld-VLA 的 future-index 评测路径不同。
2. **Strict/pretrained 加载**：NAVSIM 预设 `require_pretrained: true`、`allow_partial_load: false`、`min_checkpoint_load_ratio: 1.0`，需先加载 V-JEPA 2.1 ViT-L/16 预训练 encoder 再加载 WA-JEPA stage-2 checkpoint；HUGSIM 预设设 `require_pretrained: false`、`vjepa2_ckpt: null`，直接恢复完整 state dict（避免 436×4 次重复读取数 GB 权重）；`load_checkpoint` 默认 `strict=True`，HUGSIM planner 依赖严格加载。
3. **HUGSIM 闭环转换契约（`close_loop/hugsim_planner.py` + docs）**：
   - 4 相机映射：`cam_l0→CAM_FRONT_LEFT`, `cam_f0→CAM_FRONT`, `cam_r0→CAM_FRONT_RIGHT`, `cam_b0→CAM_BACK`；HUGSIM 的 `CAM_BACK_LEFT/CAM_BACK_RIGHT` 被丢弃；
   - HUGSIM step 0.25s（4Hz）而 model history/waypoint 为 0.5s（2Hz），history 按 **stride 2** 抽取；
   - HUGSIM 命令 `0=right,1=left,2=straight` → NAVSIM `0=left,1=straight,2=right`，映射 `[2,0,1]`（写错会静默反向）；
   - 输出从 ego frame 转 lidar frame：`(-y, x)_ego`（`closed_loop.py` 会做 `plan[:,[1,0]]` 并取负第二列）；
   - **fp32 权重 + bfloat16 autocast**（直接把权重 cast bf16 不能复现报告数值）；HUGSIM 源文件不修改，controller heading fix/兼容 patches 在评测脚本中应用；使用 HUGSIM commit `ead17f2` / PR #57；上游 baseline 需在修正协议下重评，不可直接引用旧值。
4. **环境坑**：docs 要求 NAVSIM **v1.1 与 v2.2 两套独立目录**（两者 distribution name 都叫 `navsim`，后装 shadow 前者；脚本通过 PYTHONPATH 指定对应 devkit）；`requirements.txt` 注释 `torch>=2.1.0`，但 docs 明说 NAVSIM pin `torch==2.0.1`、`numpy==1.23.4` 并警告会被替换，需要验证环境；`timm>=0.9.0,<1.0`；Python3.10/CUDA 推荐。本地 CPU 环境无 torch/NAVSIM/HUGSIM，未运行测试/模型。
5. **权重边界**：HF `AFARI-Research/WA-JEPA` 和 Meta V-JEPA 2.1 encoder 均未下载/核验；V-JEPA pretrained encoder 权重许可未核；repo Apache-2.0 不自动覆盖上游权重/数据（NAVSIM/nuPlan/OpenScene/HUGSIM 各自许可）。
6. **无 CARLA/B2D 交互 agent**：仅 NAVSIM 开环 + HUGSIM 3DGS 闭环；无 6V/LiDAR/work-zone。

---

## 5. 对 S7/S5 的判断

**S7：方法 watchlist，不是可部署候选。**

- 4 相机（前左/前/前右/后）256×512、4 历史帧，无 6V/fixed-rig 标定、无 LiDAR/radar；
- V-JEPA 2.1 ViT-L/16 + 480.9M/787.7M 参数 + 96×A800 两阶段训练；推理延迟/VRAM 未报告；
- 仅 NAVSIM v1.1/v2.2 + HUGSIM（non-CARLA 3DGS）；无 CARLA/B2D 闭环 agent；HF/pretrained 权重未核；
- 可借鉴：**hybrid future-mask**（Full+patch）预训练、**latent flow matching over futures**、**joint future-action predictor**（scene/action 同 latent 去噪 + stop-gradient 防 action stream 污染 scene stream）；不替代 AlignDrive/SparseDriveV2/HiP-AD；无 work-zone/S5。

**S5：方法参考。**

- future-masked 预训练与 latent flow 联合建模可借鉴到 S5 规划器/教师；无 work-zone/S5 评测；不改变 LEAD/PDM-Lite 路线。

---

## 6. CPU-only 校验

`test_wa_jepa_contract.py` 已运行通过（读 snapshot + 论文事实，CPU only）：

```text
OK: WA-JEPA paper/code/license/contract check (CPU only).
  arXiv 2608.20974v2 CC BY 4.0 (no venue stated); repo Apache-2.0 commit bec29660 (training/NAVSIM/HUGSIM)
  V-JEPA 2.1 ViT-L/16 + joint flow predictor 12x512; 4 cams 256x512 x4 history; 8 pts @2Hz; no LiDAR
  NAVSIM v2.2 EPDMS 91.7 / v1.1 PDMS 91.8; HUGSIM 436 zero-shot HD 0.4462 (non-CARLA 3DGS)
  HF WA-JEPA + Meta V-JEPA encoder unverified; 64+32 A800 training; 4 cams not 6V; method watchlist
```

事实文件：`repos/ad_models/wa_jepa/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,LICENSE,docs/,configs/,eval/,close_loop/,models/,datasets/,scripts/,training/,tests/,third_party/}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2608.20974v2、2026-09-05、CC BY 4.0、作者/单位、未声明 venue；repo commit `bec29660`、Apache-2.0、8.8MB/92 stars/131 files、training/NAVSIM/HUGSIM 发布范围；
- 方法/两阶段/输入 4 相机 256×512/输出 8 点@2Hz/params 480.9M/787.7M/64+32 A800；
- NAVSIM v1.1 91.8、v2.2 91.7、HUGSIM 436 HD0.4462 及消融/seed 稳定性；
- 代码契约：NAVSIM 无未来帧；HUGSIM 6 项静默转换/严格加载；两套 NAVSIM 环境与 torch/numpy pin 警告；
- 未下载权重/未跑模型/GPU/NAVSIM/HUGSIM。

### 没证明

- HF WA-JEPA checkpoint 与 Meta V-JEPA encoder 的可访问性/大小/hash/license/严格加载；
- 实际推理延迟/VRAM；NAVSIM/HUGSIM 数值本地复现；
- CARLA/B2D/fixed-rig 6V/S5 work-zone 适配。

---

## 8. 参考

- <https://arxiv.org/abs/2608.20974>
- <https://github.com/AFARI-Research/WA-JEPA>（commit `bec29660`）
- <https://wa-jepa.github.io/>
- `repos/ad_models/wa_jepa/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,...}`
- `experiments/ad_models/test_wa_jepa_contract.py`
