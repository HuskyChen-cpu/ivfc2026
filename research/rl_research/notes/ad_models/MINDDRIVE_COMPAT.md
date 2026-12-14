# MindDrive 代码级兼容性检查（本轮新增）

更新：2026-12-11  
范围：`xiaomi-mlab/MindDrive`，`team_code/minddrive_b2d_agent.py` 及 3B infer config；只读源码，未加载权重、未跑 CARLA/GPU。  
结论先行：**MindDrive 3B 是 ORION 7B 的“更小、更强”替代候选**；相机/输出骨架与 ORION 高度同源，适配工作量相近，但 3B 对 3090 更友好。仍需 fixed-rig 标定替换 + `bev` 处理 + 微调。

---

## 1. 基本信息

- 仓库：<https://github.com/xiaomi-mlab/MindDrive>，commit `1a4085da`（main），**Apache-2.0**。
- 论文：<https://arxiv.org/abs/2512.13636>（ECCV 2026）。
- CARLA：**0.9.15** + Bench2Drive。
- 类型：VLA + **online RL**（PPO）；LLM 带两套 LoRA：
  - Decision Expert：场景推理/离散语言决策；
  - Action Expert：把语言决策映射为轨迹；
  - 轨迹级 reward 回传到离散语言决策空间，避免连续动作空间探索。
- 模型：Qwen2-0.5B / Qwen2.5-3B；权重 HF `poleyzdk/Minddrive`。
- Bench2Drive（README 表格）：
  - MindDrive 0.5B：DS **78.04** / SR **55.09%**
  - MindDrive 3B：DS **80.59** / SR **58.26%**
  - 对照 ORION-7B：DS 77.74 / SR 54.62%
  - 注：README news 行把 3B 的 SR 写成 55.09，与表格 58.26 不一致；本文以表格为准，引用时需注明。
- 数据：Bench2Drive，**CC BY-NC-ND 4.0**；代码 Apache-2.0；不要把 B2D 数据混入 IVFC 训练/再分发。

---

## 2. 实际 agent 代码（`team_code/minddrive_b2d_agent.py`）

### 2.1 传感器

与 ORION 几乎相同：

| ID | 位置/角度 | 分辨率 | FOV |
|---|---|---|---|
| CAM_FRONT | 0.80/0/1.60, yaw 0 | 1600×900 | 70° |
| CAM_FRONT_LEFT | 0.27/-0.55/1.60, yaw -55° | 1600×900 | 70° |
| CAM_FRONT_RIGHT | 0.27/+0.55/1.60, yaw +55° | 1600×900 | 70° |
| CAM_BACK | -2.0/0/1.60, yaw 180° | 1600×900 | 110° |
| CAM_BACK_LEFT | -0.32/-0.55/1.60, yaw -110° | 1600×900 | 70° |
| CAM_BACK_RIGHT | -0.32/+0.55/1.60, yaw +110° | 1600×900 | 70° |
| IMU/GPS/SPEED | — | — | — |
| `bev`（`IS_BENCH2DRIVE`） | 0/0/50, pitch -90° | 512×512 | 50° |

- 与 fixed-rig 的对比同 ORION：侧/后视位置和 yaw 很接近；前/后 FOV 略大；固定 rig 没有 `bev` 伪相机。
- 硬编码 `lidar2img` / `lidar2cam` / `lidar2ego`：接 fixed-rig 必须替换为 fixed-rig 标定。
- `tick()` 对 6 路相机做 **JPEG quality 20** 重编码/解码（与 ORION 相同）；fixed-rig 若跳过会影响分布。
- `tick()` 无条件访问 `input_data['bev']`；fixed-rig 需补 top-down 伪相机或 patch。

### 2.2 输入/模型

- `final_dim=(320,640)`；`future_frames=6`；`use_camera=True`、`use_lidar=False`、`use_radar=False`。
- `llm_path='./Bench2DriveZoo/ckpts/llava-qwen2.5-3b'`（3B config）；0.5B 用 Qwen2-0.5B。
- 依赖：`mmcv`、`Bench2DriveZoo`、`leaderboard`、`carla`；`Config.fromfile` + `build_model` + `load_checkpoint`；`self.model.cuda()`。
- 推理：`custom_wrap_fp16_model(self.model)`；输出 `pts_bbox.ego_fut_preds` 与 `pts_bbox.pw_ego_fut_pred`。

### 2.3 输出/控制

- `out_truck = ego_fut_preds` → **6×2 trajectory**。
- `out_truck_path = pw_ego_fut_pred` → path waypoints（`n_control=11`）。
- `PIDController.control_pid(path_waypoint, speed_waypoint, speed, target)`：
  - steering：在 path 上选距 `aim_dist=3.5m` 最近点，PID；
  - desired speed：`0.75*norm(speed_wp[0])*2 + 0.25*norm(speed_wp[1]-speed_wp[0])*2`；
  - throttle cap 0.75；`brake` 阈值 0.05/1.1；
  - agent 还有 `if speed > 5: throttle=0`（与 ORION 相同）。
- 输出可直接映射到 IVFC 6×2 traj；path 可映射到 20×2 route，但需重采样。

---

## 3. 与 ORION / fixed-rig 的对比

| 项 | MindDrive 3B | ORION 7B | fixed-rig |
|---|---|---|---|
| 模型 | Qwen2.5-3B + 双 LoRA | 7B 级 VLM | — |
| 传感器 | 6×1600×900 FOV70/110 + ego | 同左 | 6×1600×900 FOV64.5/89.3 |
| 输出 | 6×2 + path | 6×2 | 6×2 + 20×2 |
| CARLA | 0.9.15 | 0.9.15 | 0.9.16 |
| 权重 | HF `poleyzdk/Minddrive` | HF `poleyzdk/Orion` | — |
| 显存 | 3B，FP16 估算约 6–8GB（**未实测**） | FP16 ~17GB | 3090 24GB |
| 训练 | 3-stage IL + PPO（8 GPU 示例）；只训 action expert LoRA | stage1/2/3，32 GPU | — |
| 适配 | 替换标定 + `bev` + 微调 | 同左 | — |

**结论：** MindDrive 3B 在 B2D 上比 ORION 7B 更高分、更小，理论上更适合 3090；但它是新模型（2026），权重/推理/延迟需实测。适配骨架与 ORION 同源，工作量相近。

---

## 4. 对 IVFC 的建议

- **S7 部署/微调候选**：MindDrive 3B 可与 ORION 并列，优先验证 3B 的 FP16 显存/延迟；若通过，3B 比 7B 更适合 24GB。
- **不能直接零样本**：fixed-rig FOV/安装、`bev`、标定矩阵都不同；需替换 `lidar2img/lidar2cam`、补 `bev`、微调。
- **数据**：Bench2Drive 数据 CC-BY-NC-ND，不要混入 IVFC 训练；用 r16/自采 S5 数据微调。
- **训练**：online RL（PPO）需要 rollout + 8 GPU 示例；单 3090 只做推理/小规模 LoRA，不做全量 RL。
- **与 ORION 的选择**：
  - 先做 MindDrive 3B FP16 单帧 smoke（显存/延迟/权重加载）；
  - 若 3B 可用，优先 3B；若权重/代码问题多，回 ORION 7B。

---

## 4b. PCLA 0.9.16 端口（推荐优先）

PCLA 本地 `pcla_agents/minddrive/minddrive_agent.py` 已修两个 upstream 问题：

- **RGB/BGR 坑**：fixed-rig SDK 输出 RGB，MindDrive `tick()` 按 CARLA 的 BGR 处理，`NormalizeMultiviewImage(to_rgb=True)` 会再翻一次；适配层必须先 `img_bgr = img_rgb[..., ::-1]`。详见 `S7_RGB_BGR_CONTRACT.md`。
- **route/GPS 坑**：fixed-rig SDK 没有 GPS 经纬度/IMU compass；MindDrive `tick()` 需要 `input_data['GPS']`/`IMU`/`SPEED`，`_init()` 用 GPS 计划求 `lat_ref/lon_ref`。PCLA bridge `set_route()` 也要 WGS84。详见 `S7_ROUTE_GPS_CONTRACT.md`；S7 正式路径优先走 AutoMoT 的 `route_ego`。
- **输出**：`ego_fut_preds` 6×2 cumulative + `pw_ego_fut_pred` ~21×2 path；AutoMoT 适配时 `traj=ego_fut_preds`，`route=resample(pw_ego_fut_pred,20)`；不要重复 cumsum。详见 `S7_OUTPUT_ADAPTER.md`。
- `bev` 伪相机可选：`bev = input_data['bev'][1] if 'bev' in input_data else None`，fixed-rig 不会 KeyError；且 `bev` 只用于 save 调试，不进模型。
- **CARLA 0.9.16 GNSS latitude 符号翻转**：新增 `_gnss_guard` 一次性校准 + 修正，避免 ego 镜像、target point 错误。
- PCLA config：`minddrive_qwen25_3B_infer_pcla.py`，`llm_path='./pcla_agents/minddrive_pretrained/llava-qwen2.5-3b'`。
- 仍必须替换 fixed-rig `lidar2img/lidar2cam`、6 相机尺寸对齐；详见 `PCLA_0916_PORTS.md`。

## 5. 参考

- MindDrive：<https://github.com/xiaomi-mlab/MindDrive> · <https://arxiv.org/abs/2512.13636>
- Agent：`team_code/minddrive_b2d_agent.py`
- Config：`adzoo/minddrive/configs/minddrive_qwen25_3B_infer.py`
- PID：`team_code/pid_controller_de.py`
- 权重：<https://huggingface.co/poleyzdk/Minddrive>
- 数据：Bench2Drive，CC BY-NC-ND 4.0
