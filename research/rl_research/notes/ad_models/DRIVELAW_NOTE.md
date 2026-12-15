# DriveLaW：CVPR 2026 2B LTX-Video + 133M DiT 统一视频生成/规划，NAVSIM PDMS 89.1，FID 4.6/FVD 81.3，单前视

更新：2026-12-15  
来源：arXiv **2512.23421v3**（2026-04-17，CVPR 2026）、论文 PDF、GitHub `xiaomi-research/drivelaw` commit `243e0e41` sparse snapshot。只读/CPU；未下载权重、未跑 CARLA/GPU。  
结论先行：DriveLaW 把 **2B LTX-Video 视频 DiT** 生成的 latent 直接注入 **133M diffusion planner**，用三阶段训练统一视频生成与轨迹规划；NAVSIM v1 **PDMS 89.1**（无 RL/post-processing），nuScenes 视频 **FID 4.6 / FVD 81.3**，nuScenes open-loop **L2 1.15m / collision 0.24%**。但它是**单前视**（eval config `front`，768×1344）、**2B 视频扩散 + 133M planner**，即使 `return_video=False` 仍跑 10 步视频 latent 去噪；代码与论文/配置存在推理步数/帧数不一致（代码硬编码 `num_inference_steps=10`/`num_frames=18`，config `num_inference_step: 5`，论文 30 视频步 + 5 规划步），`setup.py` 还有 **“Free for non-commercial use” classifier vs Apache-2.0** 冲突，HF 权重未核；非 fixed-rig 6V/无 CARLA/B2D。只进单前视视频-潜空间规划 watchlist。

---

## 1. 基本信息

| 项 | 事实 |
|---|---|
| 论文 | **DriveLaW: Unifying Planning and Video Generation in a Latent Driving World** |
| arXiv / 会议 | **2512.23421v3**（v1 2025-12-29，v3 2026-04-17）/ **CVPR 2026** |
| 作者/单位 | Tianze Xia, Yongkang Li, Lijun Zhou, Jingfeng Yao, Kaixin Xiong, Haiyang Sun, Bing Wang, Kun Ma, Guang Chen, Hangjun Ye, Wenyu Liu, Xinggang Wang；华中科技大学/小米 EV |
| 论文 license | arXiv nonexclusive-distrib 1.0 |
| 代码 | `xiaomi-research/drivelaw`，根 **Apache-2.0**，commit `243e0e41`（2026-08-25），约 32 MB（含 vendored diffusers 大树）；**`DriveLaW-Act/setup.py` classifier 写 "License :: Free for non-commercial use" 但 `license="apache-2.0"`**（继承 NAVSIM setup 元数据）→ 需澄清 |
| 权重 | README 链接 <https://huggingface.co/tz2026/DriveLaW>，news 2026-03-25 声称 DriveLaW-Video/DriveLaW-Act 权重已发布；**未下载/未核 license/size/hash**；base LTX-Video-0.9.5 |

---

## 2. 方法

- **DriveLaW-Video**：**2B LTX-Video DiT**（28 self/cross blocks，hidden 2048，spatiotemporal VAE），生成未来视频 latent；noise reinjection 提升高频细节；video pretrain 在 nuScenes+NuPlan 8Hz 视频上两阶段课程：740×352×121 → 1280×704×25（各 30k iterations，batch4，lr1e-5）。
- **DriveLaW-Act**：**133M diffusion planner**，输入视频 latent + ego status/command + noised action tokens，flow matching 预测归一化轨迹；第 3 阶段与 Video DiT 一起用 44k steps、batch 192、lr3e-5 微调。
- **推理（论文）**：30 video sampling steps + 5 trajectory planning steps；past **4 camera frames**；2Hz 轨迹点 over **4s**。
- **代码 eval 配置**：`view_mode: "front"`，`pretrained_model_name_or_path: /path/to/DriveLaW-Video`，`diffusion_model.model_path: .../transformer/diffusion_pytorch_model.safetensors`；`return_video: false`、`return_action: true`、`output_type="latent"`、`use_color_jitter: true`、`use_deepspeed: true`。

---

## 3. 输入/输出契约与代码级发现

| 项 | 事实 |
|---|---|
| 相机 | 论文/eval config **单前视**；front feature 图像 resize **768×1344（H×W）**；代码另有 `surround6` 模式把 6 路各 512×256 横拼成 **256×3072** mosaic，但 paper eval 用 front |
| 帧数 | `forward_test` **assert T_cond == 4**（4 个条件帧）；`VideoDriveFeatureBuilder` 默认 `prompt_frames=9`、`ltx_min_prompt_frames=8`，但 AgentInput 历史帧实际给 4 |
| Ego/命令 | `history_trajectory = ego_statuses[:4]`（x,y,heading）+ `vel` + `acc` + `driving_command` 进 context_dict；prompt 固定 "past 2 seconds ... next 4 seconds" |
| 输出 | `action_chunk=8`、`action_dim=3`；输出 `(8,3)` 归一化 `x,y,heading`，clamp[-1,1] 后 `denorm_odo`（x/y/heading 常量 66.74/42/3.53）；`TrajectorySampling(time_horizon=4, interval_length=0.5)` = 8 poses |
| **实例化差异** | `videodrive_agent.py` 调 `pipe.infer(...)` 硬编码 **`num_inference_steps=10`**、**`num_frames=18`**、`return_video=False`、`output_type="latent"`；计算出的 `num_steps` 变量未使用；config `num_inference_step: 5`；论文 30 视频步 + 5 规划步 → 三处不一致 |
| 训练入口 | `VideoDriveAgent.forward_train` **直接 `raise NotImplementedError`**；训练脚本走 `run_training_videodrive.py`/GEnie trainer，标准 NAVSIM `forward` 训练不可用 |
| 缓存/脚本 | eval 脚本 `torchrun --nproc_per_node=$RESOURCE_GPU ... run_pdm_score_videodrive.py agent=videodrive_agent config_file=...`，占位 `/path/to/dataset`、`/path/to/DriveLaW-Act`；另有 `run_caching_videodrive_hidden_state.sh`（`videodrive_agent_cache_dir_final_front`）隐藏态缓存 |
| License 冲突 | root `LICENSE` Apache 2.0，`DriveLaW-Act/setup.py` classifier `Free for non-commercial use` 与 `license="apache-2.0"` 矛盾（NAVSIM 副本遗留）；HF 权重 license 未核 |
| 依赖 | Python 3.9 conda 环境 + nuplan-devkit v1.2、torch、transformers、diffusers、deepspeed、timm 等；DriveLaW-Video 训练需 LTX-Video-0.9.5 权重；推理需 DriveLaW-Video 与 DriveLaW-Act 两套 checkpoint |

---

## 4. 结果

| Benchmark | 结果 |
|---|---|
| NAVSIM v1 navtest | **PDMS 89.1**；NC 99.0 / DAC 97.1 / TTC 96.7 / Comf 100 / EP 81.3（无 RL/post-processing） |
| 对比 | Epona 86.2；DriveVLA-W0 87.2；PWM 88.1；WoTE 88.3；LiDAR DiffusionDrive 88.1 |
| 视频生成（nuScenes val） | **FID 4.6 / FVD 81.3**（Epona 7.5/82.8） |
| nuScenes 开环规划 | avg L2 **1.15m** / collision **0.24%**（Epona 1.25m/0.36%） |
| 视频预训练 scaling | 0 → 76k → 3.8M → 7.6M 样本：PDMS 85.9 → 87.0 → 87.8 → **89.1** |
| 延迟（H20，1024×512，~2.0B） | Traj **0.71s**，video Frame **0.21s**（Epona 0.42s/1.06s） |
| 延迟（4090，1280×704，30 DiT steps） | 0.39 s/frame |

- 论文/Demo 评测分辨率为 **1344×768**（README 注释），更高分辨率更好但更重；
- 即使 `return_video=False`，pipeline 仍做视频 latent 去噪（10 步代码/30 步论文），不是轻量纯 action 网络；
- 未本地验证权重/推理/延迟。

---

## 5. 对 S7/S5 的判断

**S7：单前视视频-潜空间规划架构参考，不是可部署候选。**

- 论文/eval config 为单前视（768×1344），虽代码有 surround6 mosaic 选项但不是 paper 主设置，且非 fixed-rig 标定；不能替代 6V 主候选；
- 2B LTX-Video + 133M planner：H20 1024×512 traj 0.71s/frame 0.21s、4090 0.39s/frame，远超 S7 100ms 预算，且 3090/8GB 未测；
- 输出 8×3@0.5s（4s）与 S7 6×2@0.5s 时间轴可截取前 6 点，但需 adapter/坐标符号验证；
- 代码/配置/论文推理步数不一致、`forward_train` NotImplemented、setup license 冲突、HF 权重未核；
- 可借鉴：video latent 直接注入 planner（强一致性）、video-pretrain scaling、noise reinjection；
- 不替代 AlignDrive/SparseDriveV2/HiP-AD。

**S5：训练/架构参考。**

- 视频预训练 scale 提升规划 + latent 注入可借鉴；
- 无 construction/work-zone 评测；不改变 S5 教师/采集路线。

---

## 6. CPU-only 校验

`test_drivelaw_contract.py` 已运行通过（读 snapshot + 论文 PDF/abs，CPU only）：

```text
OK: DriveLaW paper/code/license/contract check (CPU only).
  CVPR 2026; arXiv 2512.23421v3; repo Apache-2.0 commit 243e0e41; HF weights unverified
  2B LTX-Video + 133M diffusion planner; single-front 768x1344; 4 cond frames; 8x3 traj
  NAVSIM PDMS 89.1; FID 4.6/FVD 81.3; nuScenes open-loop L2 1.15/0.24%
  code hardcodes 10 video steps/num_frames=18 vs config 5/paper 30+5
  setup.py 'Free for non-commercial' classifier vs Apache-2.0; forward_train NotImplemented
  not 6V/CARLA/B2D; HF weights unverified; no weights/GPU/CARLA
```

事实文件：`repos/ad_models/drivelaw/FACTS.json`、`repo_audit.json`。

---

## 7. 证明了什么 / 没证明什么

### 证明

- CVPR 2026、arXiv 2512.23421v3、作者/单位、paper arXiv nonexclusive；
- repo commit `243e0e41`、根 Apache-2.0、setup classifier 冲突、HF 权重链接存在但未核；
- 2B LTX-Video + 133M diffusion planner、三阶段训练、NAVSIM PDMS 89.1、FID 4.6/FVD 81.3、nuScenes L2 1.15/0.24%、H20/4090 延迟；
- 代码输入 front 768×1344/4 条件帧/ego-command context；输出 8×3@0.5s；`forward_test` 硬编码 10 steps/18 frames；`forward_train` NotImplemented；
- 无 CARLA/B2D/本地权重/GPU。

### 没证明

- 本地权重加载/推理/显存/延迟；
- HF 权重 license/size/hash；
- 代码与论文 10 vs 30 steps 差异对 PDMS 的影响；
- S7 fixed-rig 6V/坐标符号适配；
- S5 work-zone。

---

## 8. 参考

- <https://arxiv.org/abs/2512.23421>
- <https://github.com/xiaomi-research/drivelaw>（commit `243e0e41`）
- <https://huggingface.co/tz2026/DriveLaW>（README 链接；未下载）
- `repos/ad_models/drivelaw/{FACTS.json,repo_audit.json,ABSTRACT.md,SOURCE.md,README.md,DriveLaW-Act/,DriveLaW-Video/}`
- `experiments/ad_models/test_drivelaw_contract.py`
