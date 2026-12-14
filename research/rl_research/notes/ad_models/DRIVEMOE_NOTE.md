# DriveMoE / Drive-π0 代码级检查

更新：2026-12-11  
来源：本地 tarball `repos/ad_models/drivemoe/`（GitHub main，只读；未下载权重、未跑模型/CARLA）。  
结论先行：DriveMoE 是 CVPR 2026 的 PaliGemma-3B + MoE VLA，6 相机 B2D rig，B2D **DS 74.22 / SR 48.64**，低于 MindDrive 3B / ORION 7B / SimLingo；**不是 S5 教师，也不是 S7 首选**。只作为 MoE/VLA 架构参考。

---

## 1. 基本信息

- 论文：DriveMoE: Mixture-of-Experts for Vision-Language-Action Model in End-to-End Autonomous Driving，CVPR 2026。
- 仓库：`Thinklab-SJTU/DriveMoE`（本地 tarball，未 pin commit）。
- 基础：PaliGemma-3B（`google/paligemma-3b-pt-224`）+ camera router + action router（MoE）。
- 环境：CARLA **0.9.15** + Bench2Drive；Python 3.10，CUDA ≥12.1，torch 2.5。
- 权重：HF `rethinklab/DriveMoE`（DrivePi0/DriveMoE checkpoint）；B2D 数据 CC-BY-NC-ND。
- **License 未确认**：仓库没有根 `LICENSE`，`pyproject.toml` 也没写 license；使用前必须核实代码/权重条款。

---

## 2. 传感器（`src/agent/team_code/drivemoe_carla_agent.py`）

| id | 类型 | 位置/朝向 | 分辨率/FOV |
|---|---|---|---|
| CAM_FRONT | RGB | (0.80, 0, 1.60), yaw 0 | 1600×900, FOV70 |
| CAM_FRONT_LEFT | RGB | (0.27, -0.55, 1.60), yaw -55 | 1600×900, FOV70 |
| CAM_FRONT_RIGHT | RGB | (0.27, +0.55, 1.60), yaw +55 | 1600×900, FOV70 |
| CAM_BACK | RGB | (-2.0, 0, 1.60), yaw 180 | 1600×900, FOV110 |
| CAM_BACK_LEFT | RGB | (-0.32, -0.55, 1.60), yaw -110 | 1600×900, FOV70 |
| CAM_BACK_RIGHT | RGB | (-0.32, +0.55, 1.60), yaw +110 | 1600×900, FOV70 |
| GPS / IMU / SPEED | — | (-1.4,0,0) | — |
| bev | RGB debug | (0,0,50), pitch -90 | 512×512, FOV50 |

与 ORION/MindDrive **完全相同的 B2D 6V rig**；所以 fixed-rig 的 front/back FOV/x 差异、RGB/BGR、GPS/route 问题同样适用。

---

## 3. 输入/输出

- `data_queue_len = 11`，`cond_steps=5`；`tick` 使用当前 6 图 + `data_queue[-3]` 的 front history 作为第 7 张图。
- `tick` 先 `cv2.cvtColor(..., COLOR_BGR2RGB)`，再 JPEG quality 20 encode/decode；**fixed-rig SDK 输出 RGB，直接喂会 R/B 互换**，适配层需先转 BGR。
- `bev` 被无条件读取；fixed-rig 没有 top-down 相机时必须 patch 或额外 spawn。
- 模型输出 trajectory：
  - closed-loop `horizon_steps=10`；
  - `pred` 是 **(10,2)** 未来轨迹（不是 6×2）；
  - `control_pid` 用 `waypoints[7] - waypoints[0]` 估速度，选择 `>=5.5m` 的 aim point；`VehicleControl` 限 throttle ≤0.75。
- 适配 AutoMoT 6×2 需要重采样 10→6 点；不能直接截断前 6 个（间隔/速度语义要核对）。

---

## 4. B2D 结果（`docs/evaluation.md`）

| 模型 | DS | SR |
|---|---:|---:|
| DrivePi0-Base-bf16 | 55.85 | 30.00 |
| DrivePi0-Base-fp32 | 65.85 | 42.27 |
| DrivePi0-Full-fp32 | 67.41 | 44.09 |
| **DriveMoE-Base-bf16** | **74.22** | **48.64** |

对比：

- MindDrive 3B：80.59 / 58.26
- ORION 7B：77.74 / 54.62
- SimLingo：86.55 / 70.45

结论：DriveMoE 分数低于当前 S7 三个候选；且 PaliGemma-3B + MoE 的显存/延迟不占优。

---

## 5. 与 IVFC 的适配结论

| 项 | DriveMoE | fixed-rig | 改造 |
|---|---|---|---|
| 相机 | 6×1600×900 FOV70/110 | 6×1600×900 FOV64.5/89.3 | 同 ORION：标定 + front/back FOV 差异 |
| 历史 | 11 帧 queue / 5 cond steps | 4 帧 | 需改 buffer |
| bev | 512×512 top-down | 无 | 需 patch 或额外相机 |
| 颜色 | BGR→RGB + JPEG20 | SDK RGB | 先 RGB→BGR |
| 输出 | 10×2 trajectory | 6×2 + 20×2 | 重采样 |
| 环境 | 0.9.15 / py3.10 / torch2.5 | 0.9.16 | 无 PCLA 端口；需自行移植 |
| License | 未确认 | — | 使用前核实 |

- **S5 教师：不适合**；没有施工区场景语义。
- **S7 部署：低优先级**；分数低于 MindDrive/ORION/SimLingo，3B+MoE 延迟/显存风险高，且 fixed-rig 适配工作不少于 ORION。
- **保留价值**：camera router / action router 的 MoE 思路，可作为“按场景选相机/专家”的架构参考。

---

## 6. 参考

- 本地：`repos/ad_models/drivemoe/`
- Agent：`src/agent/team_code/drivemoe_carla_agent.py`
- 配置：`config/eval/DriveMoE/closed_loop.yaml`（`horizon_steps=10`、`num_camera_views_selected=5`）
- 评估：`docs/evaluation.md`
- 权重：<https://huggingface.co/rethinklab/DriveMoE>
- 论文：<https://arxiv.org/abs/2505.16278>
