# AD 模型逐项笔记

更新：2026-12-11  
说明：以下均为论文/README/源码阅读结论；未在本项目跑过训练/闭环的，标注“未实测”。链接保留原文。

---

## 1. TransFuser++ / TransFuser（2022）

- 论文：<https://arxiv.org/abs/2205.15997>（PAMI 2023 扩展；CVPR 2021 原版 <https://arxiv.org/abs/2104.09224>）
- 代码：<https://github.com/autonomousvision/transfuser>，默认分支 `2022`，MIT。
- 核心：RGB 与 LiDAR BEV 在多个分辨率做 transformer 融合；2022 版是 Longest6 / Leaderboard 1.0 的强 IL 基线。
- 输入：3 路相机（left/front/right）+ LiDAR BEV（1ch）+ speed；输出 waypoints，再由 PID 转控制。
- 训练：作者数据 210GB，8 towns，特权 autopilot 采集；多卡训练脚本；单卡可减小 batch，但复现成本高。
- 与 IVFC 差异：CARLA 0.9.10.1；3 相机 vs fixed-rig 前视；LiDAR BEV 1ch 可复用；API 旧（timm/mmcv 版本）。
- 适配：**不推荐作为 S5 专家**；可作为 S7 的旧基线/对照。若要接，需补两路侧视或重训视觉分支，并把 waypoints 映射到 6×2。

## 2. LEAD / TransFuser v6（TFv6）

- 论文：<https://arxiv.org/abs/2512.20563>（CVPR 2026）
- 代码：<https://github.com/kesai-labs/lead>，MIT；默认 `main`（新管线），`cvpr2026` 分支对应论文。
- 核心：研究“特权专家 vs 传感器学生”的不对称；TFv6 学生在 Bench2Drive DS 95.59、Longest6 v2 / Town13 大幅提升。论文强调：
  - 专家可见性/不确定性远高于学生；
  - 只用单个 target point 表达导航意图不足；
  - 通过缩小 learner-expert 不对称 + 感知监督提升闭环。
- 输入（学生）：6× RGB 384×384 FOV60° + 2× LiDAR + 4× radar + ego states + route；数据 4Hz RGB / 20Hz LiDAR/radar；PCLA 本地 rig z=2.25，2 LiDAR yaw -90/-270，4 radar (±2.6, z0.6)。
- 输出（PCLA 本地代码确认）：`pred_future_waypoints` **8 个 @4Hz（2s）** + `pred_route` 10 个 + `pred_target_speed_scalar`；默认 steer 用 route、throttle/brake 用 target speed。专家输出 20Hz 连续 `carla.VehicleControl`。
- 数据/权重：8,930 routes、43 场景、12 towns，约 1TB；HF `ln2697/transfuser-carla-123d`；HF `ln2697/lead-123d`。
- 训练：<24h on 4×H100（README）；单卡 3090 不适合全量，只适合推理/小规模微调。
- 专家：`src/lead/expert/`，规则/特权；传感器 rig 6 相机 + 2 LiDAR + 4 radar；控制主体使用特权 route/actor/scenario，部分弱势参与者/可见性逻辑会用到 BEV/相机字段（需在 fixed-rig 记录时确认）；显式支持 ConstructionObstacle/ParkedObstacle/two-way overtaking。
- 与 IVFC 差异：0.9.16 采集（与 IVFC 一致）；但 6V+2L+4R 与 fixed-rig 1L+5R 不同；相机 FOV 60° vs fixed 前视 64.5°，数量/位置不同。
- 适配：**S5 教师首选**；学生需重映射/重训，成本高。关键前提：ScenarioRunner 场景元数据（见 `EXPERT_ROUTES.md`）。

## 3. InterFuser

- 论文：<https://arxiv.org/abs/2207.14024>（CoRL 2022）
- 代码：<https://github.com/opendilab/InterFuser>，Apache-2.0；commit `f0be8ea2`。
- 核心：多模态多视角融合 + 可解释中间特征（traffic meta、BEV feature、junction/traffic light/stop sign）约束安全动作。
- 输入（源码）：前视 800×600 FOV100 + 左/右 400×300 FOV100（yaw ±60°）+ LiDAR；speed/route。
- 输出：10 个 waypoints + speed + 安全 logits；PID 转 `steer/throttle/brake`。
- 权重：作者临时下载链接（非 HF）；数据 2Hz，8 towns，规则 autopilot。
- 与 IVFC 差异：CARLA 0.9.10.1、Python 3.7、旧 timm；fixed-rig 只有前视，需补侧视或重训。
- 适配：不优先；可作为“可解释中间量”的参考。

## 3b. PlanT（本轮新增）

- 论文：<https://arxiv.org/abs/2210.14222>（CoRL 2022）；PlanT 2.0 <https://arxiv.org/abs/2511.07292>
- 代码：<https://github.com/autonomousvision/plant>，MIT；CARLA 0.9.10。
- 核心：object-level transformer planner；输入车辆 token + route segment，输出 waypoint → PID；Longest6 DS 81.36（论文），CaRL 复现 LB2 DS 62。
- 输入（源码）：`data_car` 只保留 `class == 'Car'`；`data_route` 为 route segments；无 RGB/BEV，**无 cone/施工物 token**。
- 输出：waypoint；不是 6×2 轨迹。
- 与 IVFC 差异：0.9.10；需要 object-level 检测/特权 label_raw；fixed-rig 不能直接接。
- 适配：**不能做 S5 教师**；非 S5 轻量/可解释对照。详见 `PLANT_NOTE.md`。

## 4. Think2Drive

- 论文：<https://arxiv.org/abs/2402.16720>（ECCV 2024）
- 代码/权重：**官方未公开**；CaRL 提供复现 <https://github.com/autonomousvision/CaRL/tree/main/Think2Drive>。
- 核心：DreamerV3 风格 latent world model（encoder/RSSM/reward/termination/decoder）+ actor-critic planner；在 latent space 想象 rollout，减少 CARLA 交互；用特权信息（周围 agent/障碍 bbox、HD map、信号灯）专注 planning。
- 输入：特权 BEV + route/speed；输出连续控制。
- 数据：Bench2Drive（0.9.15）由 Think2Drive 采集；Bench2Drive 数据 CC-BY-NC-ND。
- 性能：CARLA v1 DS 90.2；CARLA v2 DS 56.8 / weighted DS 91.7；CaRL 复现 longest6v2 DS 7（说明复现难度大）。
- 与 IVFC 差异：0.9.15；特权；无官方权重。
- 适配：**不建议作为主教师**；思想（world model + RL）可借鉴；CaRL 是更可操作的 RL 路线。

## 5. LMDrive

- 论文：<https://arxiv.org/abs/2312.07488>（CVPR 2024）
- 代码：<https://github.com/opendilab/LMDrive>，Apache-2.0；数据 CC BY-NC 4.0；commit `308d8da0`。
- 核心：多视角相机 + LiDAR + 自然语言导航/通知指令；LLM（LLaVA/Vicuna/LLaMA 7B）理解指令，输出 waypoints。
- 输入：多视角 RGB + LiDAR + 语言；输出 waypoints → PID。
- 权重：HF 7B（LLaVA-1.5-7B / Vicuna-7B / LLaMA-7B）。
- 数据：64K clips，8 towns，~10Hz。
- 与 IVFC 差异：0.9.10.1；7B 重；IVFC 没有语言指令；fixed-rig 传感器不同。
- 适配：不优先；如果未来做语言指令/长尾交互，可参考。

## 6. Senna

- 论文：<https://arxiv.org/abs/2410.22313>（IJCV 2026）
- 代码：<https://github.com/hustvl/Senna>，Apache-2.0；commit `31a3a233`。
- 核心：Senna-VLM（7B，Vicuna-7B）输出语言规划/meta-action；Senna-E2E 输出精确轨迹；三阶段训练（mix pretrain → driving fine-tune → planning fine-tune）。
- 输入：6 视角 RGB；输出：高层 meta-action + 低层轨迹。
- 权重：HF `rb93dett/Senna`（7B）。
- 数据：nuScenes + 生成的 QA；不是 CARLA 闭环。
- 与 IVFC 差异：无 CARLA；7B；6 视角。
- 适配：**不作为 CARLA 主模型**；可借鉴“高层语言决策 + 低层轨迹”的解耦，但 IVFC 无语言输入。

## 7. Hydra-MDP

- 论文：<https://arxiv.org/abs/2406.06978>（CVPR 2024 challenge 1st）
- 代码：<https://github.com/NVlabs/Hydra-MDP>，**仅占位 README，无 LICENSE/代码/权重**。
- 核心：多教师蒸馏（人类 + 规则教师）+ 多头 decoder，学习多目标轨迹候选；NAVSIM。
- 与 IVFC 差异：NAVSIM 非 CARLA；无代码/权重。
- 适配：只借鉴“多教师/多目标蒸馏”思想；不落地。

## 8. VAD

- 论文：<https://arxiv.org/abs/2303.12077>（ICCV 2023）
- 代码：<https://github.com/hustvl/VAD>，Apache-2.0；commit `1688c4b1`。
- 核心：向量化场景表示（agent motion + map elements），显式实例级规划约束；nuScenes open-loop；VAD-Tiny/Base。
- CARLA 版：Bench2DriveZoo 的 VAD（0.9.15），DS 42.35 / SR 15.00（旧协议；新协议见 B2D 表）。
- 权重：nuScenes Google Drive；B2D HF `rethinklab/Bench2DriveZoo`。
- 与 IVFC 差异：6 相机；nuScenes 为主；CARLA 版性能低。
- 适配：不优先；可作为 B2D 对照。

## 9. SparseDrive

- 论文：<https://arxiv.org/abs/2405.19620>（ICRA 2025）
- 代码：<https://github.com/swc-17/SparseDrive>，MIT；commit `fbadea69`。
- 核心：对称稀疏感知（检测/跟踪/在线建图）+ 并行运动规划；nuScenes SOTA 效率/安全。
- 权重：GitHub Releases（stage1/stage2）。
- 与 IVFC 差异：无 CARLA 闭环；6 相机；nuScenes。
- 适配：不直接可用；可参考稀疏 query 设计，降低 BEV 计算。

## 10. DriveLM

- 论文：<https://arxiv.org/abs/2312.14150>（ECCV 2024）
- 代码：<https://github.com/OpenDriveLab/DriveLM>，Apache-2.0；commit `1de72a74`。
- 核心：Graph VQA（感知/预测/规划 QA 图）+ DriveLM-Agent（VLM 联合 VQA 与轨迹）；nuScenes + CARLA 数据。
- 权重：baseline 权重（以 repo 为准）。
- 与 IVFC 差异：偏语言/QA；CARLA 分支主要用于数据/评测；不是实时闭环控制模型。
- 适配：不优先；PDM-Lite 的来源仓库；语言标签可借鉴。

## 11. ORION

- 论文：<https://arxiv.org/abs/2503.19755>（ICCV 2025）
- 代码：<https://github.com/xiaomi-mlab/Orion>，Apache-2.0；commit `657f3cf0`。
- 核心：QT-Former 聚合长历史 + LLM 场景推理 + 生成式 planner；统一 VQA 与 planning 优化；Bench2Drive DS 77.74 / SR 54.62。
- 输入（源码）：6 相机 RGB **1600×900**（前 70°，侧/后 70/110°）+ IMU/GNSS/speed；模型内部 `final_dim=(320,640)`；无 LiDAR/radar；`command` + ego history。
- 输出：`ego_fut_preds` → **6 个未来轨迹点（6×2）** → PID。
- 权重：HF `poleyzdk/Orion`；FP32 >32GB，FP16 >17GB（README）；单 3090 24GB 可 FP16 推理。
- 训练：stage1/2/3，32 GPUs、batch 4（config）；单卡不可全量。
- 与 IVFC 差异：6 相机命名/侧后视位置与 fixed-rig **高度接近**；前/后 FOV 略大；无 LiDAR；输出 6×2 天然对齐；7B 级延迟。
- 适配：S7 候选；需替换 `lidar2img/lidar2cam`、补 `bev` 伪相机、改依赖 + 微调。

## 11b. MindDrive（本轮新增）

- 论文：<https://arxiv.org/abs/2512.13636>（ECCV 2026）
- 代码：<https://github.com/xiaomi-mlab/MindDrive>，Apache-2.0，commit `1a4085da`
- 核心：VLA + online RL（PPO）；LLM 双 LoRA：Decision Expert 产生离散语言决策，Action Expert 把语言决策映射成轨迹；轨迹级 reward 回传到语言决策空间，避免连续动作探索。
- 模型：Qwen2-0.5B / Qwen2.5-3B；权重 HF `poleyzdk/Minddrive`。
- 输入（源码）：6 相机 1600×900（前 70°，侧/后 70/110°）+ IMU/GNSS/speed；`final_dim=(320,640)`；无 LiDAR/radar。
- 输出：`ego_fut_preds` 6×2 + `pw_ego_fut_pred` path → PID（aim_dist=3.5m，throttle≤0.75，`speed>5` throttle=0）。
- 数据：Bench2Drive，CC-BY-NC-ND；训练 3-stage IL + PPO，示例 8 GPU；只训 action expert LoRA。
- 性能：B2D 0.5B DS 78.04 / SR 55.09%；3B DS 80.59 / SR 58.26%；ORION-7B 77.74 / 54.62%。
- 与 IVFC 差异：同 ORION（相机布局接近 fixed-rig；硬编码 `lidar2img/lidar2cam`；`bev` 伪相机；0.9.15）。
- 适配：S7 新首选候选；3B 比 7B 更适合 3090（FP16 估算 6–8GB，未实测）；需替换标定/`bev` + 微调。

## 12. SimLingo

- 论文：<https://arxiv.org/abs/2503.09594>（CVPR 2025 Spotlight）
- 代码：<https://github.com/RenzKa/simlingo>，Apache-2.0；commit `743b243a`。
- 核心：InternVL2-1B VLM + LoRA；三任务：闭环驾驶、VQA、语言-动作对齐；camera-only；Bench2Drive DS 86.55 / SR 70.45；CARLA Challenge 2024 冠军。
- 输入（源码）：**仅前视相机** 1024×512 FOV110（`num_cameras=[0]`），安装 x=-1.5/z=2.0；target point/command + speed；无 LiDAR。
- 预处理（源码）：JPEG 重编码 → 裁掉底部约 30% → InternVL2 `dynamic_preprocess(448, max_num=2)`；不是简单 resize。
- 输出（源码）：`pred_route` 20×2 + `pred_speed_wps` **10×2**（2D waypoints，`future_speed_waypoints=10`）+ language；`control_pid` 用 route 算 steer、用 speed wps 算 desired speed。
- 权重：HF `RenzKa/simlingo`；数据 HF `RenzKa/simlingo`；训练 8×GPU、batch 6、15 epochs（config）；1B LoRA 单 3090 可试。
- 与 IVFC 差异：FOV 110 vs fixed 64.5；安装 x=-1.5/z=2.0；`get_camera_intrinsics/extrinsics` 硬编码 110/[-1.5,0,2.0]；无 LiDAR；20 route + 10 speed wps (2D) vs 6×2。
- 适配：**低成本候选**；必须覆盖内参/外参、复现底部裁剪/dynamic preprocess，由 route+speed 构造 6×2；不是只 resize。

## 13. CaRL（第 2 轮新增）

- 论文：<https://arxiv.org/abs/2504.17838>（CoRL 2025）
- 代码：<https://github.com/autonomousvision/CaRL>，Civil-M（MIT + 民用条款）；commit `2677d147`。
- 核心：在 CARLA Leaderboard 2.0 上做 PPO；简化 reward（route completion + infraction/TTC/comfort 等）即可扩展；提供 Roach/PlanT/Think2Drive 在 LB2 的复现；CaRL v1.1 longest6v2 DS 73。
- 输入（源码）：**无传感器**；15ch 192×192 特权 BEV（`bev_semantics`）+ 8 维 measurements（速度、steer、route/target 等）；`Track.MAP`。
- 输出：2 维连续 `[steer, accel]`；`accel>0` → throttle，`accel<0` → brake。
- 权重：`CARLA/results/`，Python 2 seeds + C++ 1 seed；同代码 license。
- 训练：PPO 10M timesteps（config）；10Hz 训练 / 20Hz 评测；CARLA 0.9.15 + 自定义 leaderboard（RL 优化）。
- 与 IVFC 差异：无 raw sensor；0.9.15；特权 BEV。**只能做教师**，不能直接部署 fixed-rig。
- 适配：S5 第二专家路线；需 0.9.16 移植 + 场景语义。

## 14. Roach（历史）

- 论文：<https://arxiv.org/abs/2108.08265>（ICCV 2021）
- 代码：<https://github.com/zhejz/carla-roach>，CC-BY-NC 4.0；commit `00d6f552`。
- 核心：先用特权 BEV PPO 训练 RL coach，再用 DAgger 蒸馏到单目相机 IL agent；NoCrash/LB1。
- 输入：BEV + speed/route（coach）；前视 RGB（IL）；输出连续控制。
- 权重：W&B。
- 与 IVFC 差异：0.9.10.1；非商用；旧。
- 适配：不优先；CaRL 已在 LB2 复现并改进。

## 15. CIRL（历史）

- 论文：<https://arxiv.org/abs/1807.03776>（ECCV 2018）
- 代码：无现代官方仓库；有 TensorFlow 复现（如 `HubFire/Muti-branch-DDPG-CARLA`）。
- 核心：imitation + RL 联合，连续控制；CARLA 0.8.x。
- 适配：仅历史参考，不建议。

## 16. CARLA-Gym / gym-carla

- 代码：<https://github.com/cjy1992/gym-carla>，MIT；commit `c01ae77d`。
- CARLA 0.9.6，Python 3.6；观测：前视 RGB + LiDAR BEV + semantic BEV + state；reward：速度 - 碰撞/越界/大转向等。
- 适配：版本太旧；可借鉴 reward/termination/observation 设计，不直接接 0.9.16。

## 17. Leaderboard / ScenarioRunner

- Leaderboard：<https://github.com/carla-simulator/leaderboard>，MIT；赛事路线/场景/指标/agent 协议。
- ScenarioRunner：<https://github.com/carla-simulator/scenario_runner>，MIT；**v0.9.16 tag** 对齐 CARLA 0.9.16。
- 用途：S5 的 `ConstructionObstacle` 场景语义、路线执行、指标；不是模型。
- 注意：fixed-rig-v1 是 IVFC 自定义传感器契约，不能直接套 Leaderboard 的 sensor suite；需要 adapter/记录层。

## 18. PDM-Lite

- 代码：<https://github.com/OpenDriveLab/DriveLM/tree/DriveLM-CARLA/pdm_lite>（Apache-2.0）；也在 `autonomousvision/carla_garage`（MIT）。
- 核心：规则特权专家（IDM + 运动学自行车 + 场景处理），覆盖 LB2 38 场景；longest6v2 DS 73 / RC 100。
- 与 IVFC：已用过；需要场景元数据；作为 baseline。
- 适配：不作为“新方法”；可用于校验 S5 harness 是否正确（若 PDM-Lite 在注入场景语义后会绕行，说明 harness 对了）。
