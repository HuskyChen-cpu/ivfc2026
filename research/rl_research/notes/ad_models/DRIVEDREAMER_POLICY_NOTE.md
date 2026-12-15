# DriveDreamer-Policy：NeurIPS 2026，几何 grounded world-action（Qwen3-VL-2B + PPD depth + Wan2.1 video + flow DiT），NAVSIM v1 89.2/v2 88.7；paper CC BY-NC-ND vs repo Apache-2.0

更新：2026-12-15  
来源：arXiv **2604.01765v1**（2026-04-02，11 页，4 图；paper license **CC BY-NC-ND 4.0**）、论文 PDF、GitHub `youngzhou1999/DriveDreamer-Policy` commit `f35fe783` 源码/脚本/config/README 快照（Apache-2.0）。只读/CPU；**HF 权重不可达未核验、未下载权重、未跑 CARLA/GPU/模型**。  
结论先行：DriveDreamer-Policy 在 Qwen3-VL-2B 之上用固定 query 接口连接三个生成专家：**PPD 深度生成器**（像素空间 diffusion，DA3 伪深度监督，depth query 64）、**Wan2.1 视频生成器**（latent future video，video query 64，9 帧/144×256）、**flow-matching DiT 动作生成器**（action query 8，8 个未来 waypoint @0.5s=4s）。三类 query 按 **depth→video→action 因果 attention mask** 传递，论文报告 NAVSIM v1 **PDMS 89.2**（NC98.4/DAC97.1/TTC95.1/Comf100/EP83.5）、v2 **EPDMS 88.7**（NC98.4/DAC97.1/DDC99.5/TLC99.9/EP87.9/TTC97.7/LK97.6/HC98.3/EC79.4），视频 LPIPS0.20/PSNR21.05/FVD53.59，深度 AbsRel8.1/δ1 92.8。Repo 为 **Apache-2.0**（根 LICENSE + bundled NAVSIM v2/v1.1 + Depth-Anything-3 均 Apache-2.0），README 称 2026-05 已发布代码与权重，但**论文是 CC BY-NC-ND 4.0，与 repo Apache-2.0 冲突**；HF 权重 `yangzhou99/DriveDreamer-Policy` 本环境超时**未核验/未下载**。代码级发现：① `8-train.sh` 传 `--w_depth 1`，`infer.py` 的 `VLAAgent` **不覆盖 saved config 的 `w_depth`**；`infer_not_load_wan=1` 只跳过 Wan，若 saved config 仍 `w_depth=1`，初始化仍会加载 PPD 深度模型（硬编码 `depth_model_ckpts/ppd.pth` + `depth_anything_v2_vitl.pth`）→ action-only inference 仍可能需要 depth 权重或 patch；② `predict_action_infer_1d` 硬编码 `.cuda()`/`torch.autocast("cuda")`，`--device cpu` 无效；③ `flash_attn==2.7.4.post1` + `attn_implementation=flash_attention_2` 固定；④ `ver_1225` 有 4 维/3 维两套动作格式与硬编码 navtrain 归一化常数；⑤ 权重加载 `strict=False` 只打印 missing/unexpected。输入为 3 个前视相机（cam_f0/cam_l0/cam_r0）576×1024、当前帧 index3、无 LiDAR；仅 NAVSIM，无 CARLA/B2D 闭环、无 work-zone/S5；只进几何世界表示/结构化 query 方法 watchlist，非 S7 6V 可部署候选。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveDreamer-Policy: A Geometry-Grounded World–Action Model for Unified Generation and Planning** |
| arXiv / 会议 | **2604.01765v1**（2026-04-02，11 页，4 图）；**NeurIPS 2026 accepted**（repo README 10/2026、GitHub description；arXiv metadata 未列 venue）；paper license **CC BY-NC-ND 4.0** |
| 作者/单位 | Yang Zhou, Xiaofeng Wang, Hao Shao, Letian Wang, Guosheng Zhao, Jiangnan Shao, Jiagang Zhu, Tingdong Yu, Zheng Zhu, Guan Huang, Steven L. Waslander；GigaAI、多伦多大学、CUHK MMLab |
| 代码/许可 | repo `youngzhou1999/DriveDreamer-Policy` root **Apache-2.0**，commit `f35fe7836625434dc4f67176a3967bf42b0d446d`（2026-10-06T02:35:25Z “Add NeurIPS 2026 acceptance update to README”），83,327 KB / 63 stars / 1,448 files；bundled `navsim/LICENSE`、`navsim_v1.1/navsim/LICENSE`、`depth_process/Depth-Anything-3/LICENSE` 均 Apache-2.0 |
| 权重 | README 称 HF `yangzhou99/DriveDreamer-Policy` 已发布（05/2026）；本环境 HF API 超时，**size/hash/license/可加载性未核验，未下载** |

---

## 2. 方法

- **总体**：Qwen3-VL-2B 处理语言 instruction + 3 个前视相机图像 + 当前 action/state，输出三类固定 query embedding；三个模块化专家分别生成 depth / future video / action；query 之间按 **depth → video → action** 因果顺序注入 attention mask（video 可用 depth，action 可用 depth+video）。
- **输入**：
  - 数据集取 **cam_f0 / cam_l0 / cam_r0** 当前帧（13 帧序列中的 index 3）；图像中心裁剪到 16:9 后 resize 到 **576×1024**（PIL LANCZOS），再交由 Qwen3-VL 动态 tiling；
  - prompt 含导航命令（`turn left / keep straight / turn right / unknown`）和驾驶任务描述；当前 action/state 经 action encoder 注入；无 LiDAR/radar。
- **三个生成专家**：
  - **Depth Generator**：从 **Pixel-Perfect Depth (PPD)** 初始化，像素空间 diffusion Transformer；训练深度伪标签来自由 **Depth Anything 3 (DA3)**；depth 先 log 再按图 percentile 归一化到 [-0.5, 0.5]；64 depth query tokens。
  - **Video Generator**：从 Wan-2.1 初始化（论文写 **Wan-2.1-T2V-1.3B**；README/训练脚本用 **Wan2.1-Fun-V1.1-1.3B-InP**，需核对实际权重/配置）；latent future video，9 帧、微调分辨率 **144×256**；64 video query tokens。
  - **Action Generator**：flow-matching DiT（DiT-B），输出 **8 个未来 waypoint @0.5s = 4s**；轨迹参数为 `(x, y, cos θ, sin θ)`；action 2-layer MLP + LayerNorm；8 action query tokens。
- **训练**：单阶段联合损失 `L = λ_d L_d + λ_v L_v + λ_a L_a`，默认 λ_d=0.1、其余 1.0；**100k steps，batch size 32，8×NVIDIA H20，AdamW lr 1e-5**；query 默认 64 depth +64 video +8 action；仅 NAVSIM `navtrain`，数据 2Hz；无额外数据集/除初始化 backbone 外的预训练。
- **推理/模式**：论文称可 action-only / depth+action / video+action / depth+video+action 模块化运行；planning 不需要迭代解码未来 RGB 帧（World query hidden states 通过 query interface 条件 action）。

---

## 3. 代码级审计发现（关键）

1. **Action-only 推理的 depth 加载陷阱**：`scripts/8-train.sh` 传 `--w_depth 1`、`--datasets.video_data.load_2d_data 1`，checkpoint 保存的 `config.yaml` 会保留这些值；`infer.py` 的 `VLAAgent` 覆盖了 `datasets.reward_data`、`datasets.vla_data`、`BASE_VLM`，但**没有覆盖 `w_depth`**。`infer.py` 中 `data_cfg.w_depth = 0` 是在 `agent = VLAAgent(...)` 之后对 deepcopy 的 dataset 配置做的，仅影响 `NavSimDataset`，不影响已构建模型。`QwenOFT.__init__` 中 `self.w_depth = OmegaConf.select(self.config, "w_depth", default=0)`；当 `w_depth` 为真时，会加载硬编码相对路径 `starVLA/model/modules/depth_model/configs/train_finetune.yaml`，并从 `depth_model_ckpts/ppd.pth` 与 `depth_model_ckpts/depth_anything_v2_vitl.pth` 载入 `PixelPerfectDepth`。`infer_not_load_wan=1` **只跳过 `WanWorldHead`**，不跳过 PPD。因此 action-only 推理仍可能需要 PPD/DA2 权重；若没有这些文件会初始化失败，除非 patch `w_depth=0` 或核对 released `config.yaml` 的 `w_depth` 已为 0。
2. **CUDA 硬编码**：`QwenOFT.predict_action_infer_1d` 对 state `.cuda()`、使用 `torch.autocast("cuda", ...)`；`infer.py --device cpu` 无法使模型在 CPU 上推理。`add_special_tokens_to_qwen.py` 也硬编码 `attn_implementation="flash_attention_2"`、`device_map="cuda"`。
3. **FlashAttention/版本固定**：`requirements_vla.txt` 固定 `flash_attn==2.7.4.post1`、`torch==2.5.1`、`transformers==4.57.0`；config `framework.qwenvl.attn_implementation: flash_attention_2`；QWen3 wrapper 硬编码 flash_attention_2。README 环境 Python3.10/PyTorch2.5.1/CUDA12.4；本机 CPU Python3.14 无 torch/transformers/flash_attn，未 import/前向。
4. **两套动作格式与归一化常数**：`cfg_yaw_1225.yaml`：`ver_1225: 1`、`action_dim=4/state_dim=4`（`dx,dy,sinθ,cosθ`），`infer.py` 用 `deal_action_1225`；`cfg_yaw_1226.yaml`：`ver_1225: 2`、`action_dim=3/state_dim=3`（归一化 delta `dx,dy,dθ`），`infer.py` 用 `deal_action_1226` 累加。`infer.py` 分支由 saved config 的 `ver_1225` 决定，并硬编码 navtrain 统计量 `_X_MEAN/_X_STD=10.172484/8.805105`、`_Y_MEAN/_Y_STD=0.360762/2.277741` 与 `_Q01/_Q99`；换训练 split 需重算。
5. **训练脚本覆盖 config**：`8-train.sh` 使用 `cfg_yaw_1225.yaml` 但覆盖 action DiT hidden **1536**、层数 **24**、`repeated_diffusion_steps=8`、lr1e-5、`w_depth=1`、`load_2d_data=1`、100k steps（config 文件默认是 1024/16）；README 超参数表与脚本一致。HF checkpoint 的 saved config 需以此为准。
6. **权重加载非严格**：`infer.py` `torch.load(..., map_location="cpu", weights_only=True)` 后 `load_state_dict(state, strict=False)`，只打印 missing/unexpected keys；需检查日志避免不完整加载。
7. **Backbone 命名不一致**：论文写视频生成器从 `Wan-2.1-T2V-1.3B` 初始化；README/训练脚本列 `Wan2.1-Fun-V1.1-1.3B-InP`；需核对 HF 权重实际配置。
8. **两套 NAVSIM 环境**：repo bundle `navsim/`（v2，训练+v2 eval）与 `navsim_v1.1/navsim/`（仅 v1.1 leaderboard eval），README 要求分别建不同 conda env；eval 依赖 precomputed metric cache 和每 token `.npy` 预测。
9. **许可冲突**：论文 **CC BY-NC-ND 4.0** vs repo **Apache-2.0**；bundled NAVSIM/Depth-Anything-3 各自 Apache-2.0，HF 权重 license 未核；再分发/衍生前需澄清。

---

## 4. 论文结果（未本地复现）

| 项 | 结果 |
|---|---|
| NAVSIM v1 PDMS | **89.2**（NC98.4 / DAC97.1 / TTC95.1 / Comfort100.0 / EP83.5） |
| NAVSIM v2 EPDMS | **88.7**（NC98.4 / DAC97.1 / DDC99.5 / TLC99.9 / EP87.9 / TTC97.7 / LK97.6 / HC98.3 / EC79.4） |
| Video | LPIPS **0.20**、PSNR **21.05**、FVD **53.59** |
| Depth | AbsRel **8.1**、δ1 **92.8**、δ2 98.6、δ3 99.5 |
| World-learning 消融 PDMS | 无 world 88.0；depth-only 88.5；video-only 88.9；depth+video **89.2** |
| Depth→video 消融 | 无 depth：LPIPS0.22/PSNR19.89/FVD65.82；有 depth：0.20/21.05/53.59 |
| Query budget | 32+32+4：PDMS88.9/AbsRel9.7/δ1 90.2/FVD57.97；64+64+8：89.2/8.1/92.8/53.59 |
| 延迟/显存 | **未报告数值**（仅称 modular/controllable latency）；无 CARLA/B2D |

---

## 5. 对 S7/S5 的判断

**S7：方法 watchlist，不是可部署候选。**

- 3 前视相机 NAVSIM 576×1024（cam_f0/cam_l0/cam_r0），无 6V、无 LiDAR/radar、无 fixed-rig FOV/K/外参；不是 6V drop-in；
- Qwen3-VL-2B + Wan2.1-1.3B + PPD depth + flow DiT 很重；CUDA12.4/torch2.5.1/flash_attn2.7.4.post1；无延迟/VRAM；8GB 本机不跑；
- action-only 推理还有 `w_depth=1` 加载 PPD 的坑；`--device cpu` 无效；
- 仅 NAVSIM，无 CARLA/B2D 闭环 agent；HF 权重未核；paper CC BY-NC-ND vs repo Apache 冲突；
- 可借鉴：**depth→video→action 因果 query 接口**、显式几何 scaffold、world-learning 消融设计；不替代 AlignDrive/SparseDriveV2/HiP-AD；无 work-zone/S5。

**S5：方法参考。**

- 深度几何 + 未来视频 + 动作联合的世界-动作建模可借鉴到 S5 场景推理/教师分析；无 work-zone/S5 评测，不改变 LEAD/PDM-Lite 路线。

---

## 6. CPU-only 校验

`test_drivedreamer_policy_contract.py` 已运行通过（读 snapshot + 论文/脚本/config/code，CPU only）：

```text
OK: DriveDreamer-Policy paper/code/license/contract check (CPU only).
  arXiv 2604.01765v1, NeurIPS 2026 accepted; repo Apache-2.0 commit f35fe783; paper CC BY-NC-ND 4.0 conflict
  Qwen3-VL-2B + PPD depth + Wan2.1 video + flow DiT; 3 front cams 576x1024; 8xH20 100k steps
  NAVSIM v1 89.2 PDMS, v2 88.7 EPDMS, FVD 53.59, depth AbsRel 8.1; HF weights unverified
  action-only infer may still load PPD depth (w_depth=1), CUDA hardcoded, flash-attn 2.7.4.post1; no 6V/CARLA
```

事实文件：`repos/ad_models/drivedreamer_policy/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,LICENSE,infer.py,scripts/,configs/,starVLA/,navsim_data_process/,third_party_licenses/}`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- arXiv 2604.01765v1、2026-04-02、11 页、作者单位、NeurIPS 2026 accepted（repo 更新）、paper CC BY-NC-ND 4.0；
- repo commit `f35fe783`、Apache-2.0、83MB/63 stars/1448 files、bundled NAVSIM v2/v1.1 + Depth-Anything-3 Apache 许可；HF 权重不可达未核；
- 方法/三专家/输入 3 相机 576×1024/输出 8 waypoint/query 预算/训练 8×H20 100k；
- 结果/消融；脚本与 config、infer 动作分支、w_depth 加载路径、CUDA/FlashAttention 硬编码、strict=False、两套 navsim env；
- 无本地权重/GPU/NAVSIM 运行。

### 没证明

- HF 权重大小/hash/license/可加载性；
- 实际推理延迟/显存、action-only 模式在 released config 下是否需要 PPD 权重；
- NAVSIM 结果本地复现；CARLA/B2D/fixed-rig 6V/S5 work-zone 适配。

---

## 8. 参考

- <https://arxiv.org/abs/2604.01765>
- <https://github.com/youngzhou1999/DriveDreamer-Policy>（commit `f35fe783`）
- <https://drivedreamer-policy.github.io/>
- <https://huggingface.co/yangzhou99/DriveDreamer-Policy>（本环境不可达，未核验）
- `repos/ad_models/drivedreamer_policy/`
- `experiments/ad_models/test_drivedreamer_policy_contract.py`
