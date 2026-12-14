# DriveTransformer 代码级检查

更新：2026-12-11  
来源：`repos/ad_models/drivetransformer/`（GitHub main tarball，只读；未下载权重、未跑 CARLA/GPU）。  
结论先行：DriveTransformer 是 ICLR 2025 的 B2D 统一 Transformer，6 相机 + IMU/GPS/SPEED，输出 30 点 fix-time + 20 点 fix-dist 轨迹；B2D **DS 63.46 / SR 35.01**，低于 MindDrive/ORION/SimLingo，且没有 PCLA 端口/0.9.16 补丁。**不作为 S5 教师，也不作为 S7 首选**；保留为“任务并行 + streaming query”架构对照。

---

## 1. 基本信息

- 论文：DriveTransformer: Unified Transformer for Scalable End-to-End Autonomous Driving，ICLR 2025（<https://arxiv.org/abs/2503.07656>）。
- 仓库：<https://github.com/Thinklab-SJTU/DriveTransformer>（本地为 main tarball，未 pin commit）。
- License：`setup.py` 元数据为 **Apache Software License**；仓库根目录未看到独立 `LICENSE` 文件（待官方补）。
- 闭环环境：CARLA **0.9.15** + Bench2Drive（`docs/INSTALL.md`）。
- 运行栈：Python 3.8、torch cu118、xformers、mmcv/mmdet3d 系；官方要求先装 Bench2Drive/leaderboard。
- 权重：README 提供 Google Drive / Baidu Cloud 的 `drivetransformer_large.pth`；**不在 PCLA HF dataset**，也没有 PCLA agent 端口。
- B2D 指标：DS **63.46** / SR **35.01%** / Efficiency 100.64 / Comfortness 20.78 / Latency **211.7 ms**。

---

## 2. 传感器（`team_code/drivetransformer_b2d_agent.py`）

| id | 类型 | 分辨率/FOV |
|---|---|---|
| CAM_FRONT | RGB | 1600×900, FOV70 |
| CAM_FRONT_LEFT | RGB | 1600×900, FOV70 |
| CAM_FRONT_RIGHT | RGB | 1600×900, FOV70 |
| CAM_BACK | RGB | 1600×900, FOV110 |
| CAM_BACK_LEFT | RGB | 1600×900, FOV70 |
| CAM_BACK_RIGHT | RGB | 1600×900, FOV70 |
| IMU / GPS / SPEED | — | — |
| `bev`（仅 `IS_BENCH2DRIVE=True`） | RGB debug/伪相机 | 512×512, FOV50, top-down z=50 |

- **没有 LiDAR/radar 传感器**；但模型仍需要 `lidar2img` / `lidar2cam` / `lidar2ego` 标定矩阵。
- `IS_BENCH2DRIVE=True` 时 `sensors()` 会追加 `bev` 伪相机，`tick()` **无条件**读 `input_data['bev']`；fixed-rig 没有它，会 KeyError，需要 patch 成可选或额外 spawn 一个 top-down 相机（ORION/MindDrive 的 PCLA 端口已做过可选化，DriveTransformer 没有）。
- `lidar2img` / `lidar2cam` 是硬编码的 B2D 标定（6 相机），接 fixed-rig 必须整体替换。
- 与 fixed-rig-v1 相比：相机数量都是 6，但 FOV（70/110 vs 64.5/89.3）、安装位置/yaw 不同；不能只 resize。

---

## 3. 输出与控制

- 模型输出两套未来轨迹：
  - `ego_fut_preds_fix_time`：**30 个点，0.1s 间隔（3s）**；
  - `ego_fut_preds_fix_dist`：**20 个点，1m 间隔**（模型输出角度，agent 再转 x/y）。
- `selected_mode = 0`：固定取第 0 个 mode；不是按 command 选 mode。
- `DecouplePIDController(speed_k_p=2.0, speed_k_i=0.8, speed_k_d=1.5, steer_k_p=1.5, ...)` → `carla.VehicleControl`。
- 前 20 步固定 `steer=0, throttle=0, brake=1`，等场景初始化。
- 输入预处理：`final_dim=(384,1056)`，`ResizeCropFlipImage`；`ego_fut_cmd` 为 140 维 one-hot 命令。
- 与 fixed-rig / AutoMoT 的 6×2 轨迹输出不同，需要重采样/适配。

---

## 4. 与 IVFC 的适配结论

| 项 | DriveTransformer | fixed-rig-v1 | 改造 |
|---|---|---|---|
| 相机 | 6×1600×900 FOV70/110 | 6×1600×900 FOV64.5/89.3 | 数量相同；位置/FOV/标定需替换 |
| LiDAR | 无传感器，仅用标定矩阵 | 1× LiDAR BEV | 可忽略 LiDAR，但需给模型正确的 `lidar2img` |
| bev 伪相机 | 512×512 top-down（B2D 时） | 无 | `tick()` 无条件读取，需 patch 或额外 spawn |
| 历史 | 多帧 ego 历史 + streaming query | 4 帧 | 需按模型要求补齐 |
| 输出 | 30 fix-time + 20 fix-dist | 6×2 + 20×2 | 重采样 |
| 环境 | CARLA 0.9.15 | 0.9.16 | 无 PCLA 端口/0.9.16 补丁 |
| 性能 | DS 63.46 / SR 35.01 | — | 低于 MindDrive/ORION/SimLingo |

- **S5 教师：不适合**。它只输出轨迹，没有 `ConstructionObstacle` / 锥桶语义，也不会像 LEAD/PDM-Lite 那样消费 `active_scenarios`。
- **S7 部署：不优先**。分数低于 MindDrive 3B（80.59）、ORION-7B（77.74）、SimLingo（86.55），延迟 211.7ms 也偏高；权重不在 PCLA HF，需自己搭 0.9.15→0.9.16 端口。
- **保留价值**：任务并行（agent/map/planning query 互相注意力）、稀疏 query、streaming history 的架构参考；不是当前落地路线。

---

## 5. 参考

- 本地：`repos/ad_models/drivetransformer/team_code/drivetransformer_b2d_agent.py`
- 配置：`adzoo/drivetransformer/configs/drivetransformer/drivetransformer_large.py`（`final_dim=(384,1056)`、`fut_ts_ego_fix_time=30`、`fut_ts_ego_fix_dist=20`）
- 安装：`docs/INSTALL.md`（CARLA 0.9.15）
- 官方：<https://github.com/Thinklab-SJTU/DriveTransformer>
- 论文：<https://arxiv.org/abs/2503.07656>
