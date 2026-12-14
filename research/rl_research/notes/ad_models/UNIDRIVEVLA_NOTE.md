# UniDriveVLA：Qwen3-VL-2B + MoT 三专家

更新：2026-12-12  
来源：arXiv **2604.02190**、`xiaomi-research/unidrivevla` README/agent 快照、HF 权重说明。只读；未下载权重、未跑 CARLA/GPU。  
结论先行：UniDriveVLA 是 **Qwen3-VL-2B + Mixture-of-Transformers 三专家**（understanding/perception/planning），Apache-2.0，CARLA 0.9.15，B2D **DS 78.37 / SR 51.82**。它提供 6V B2D agent，但 **DS/SR 低于 SafeDriveVLA/Orion-Lite/MindDrive**，且同样有 6V 接口缺口/硬编码标定/`bev`；不是 S7 首选，可作为 MoT/稀疏感知参考。

---

## 1. 基本信息

- 论文：UniDriveVLA: Unifying Understanding, Perception, and Action Planning for Autonomous Driving，arXiv **2604.02190**（2026-04）。
- 机构：华中科技大学（HUST）、小米 EV、University of Macau。
- 代码：<https://github.com/xiaomi-research/unidrivevla>。
- 权重：HF `owl10/UniDriveVLA_B2D_Base_Stage3`（nuScenes 也有 2B/8B）。
- License：**Apache-2.0**。
- CARLA：**0.9.15**；Bench2Drive 评测框架随仓库提供。
- 本地快照：`Open_Docker/rl_research/repos/ad_models/unidrivevla/`（README/LICENSE + B2D agent/PID）。

---

## 2. 架构

- VLM：**Qwen3-VL-2B**（nuScenes 还有 8B Large）。
- **Mixture-of-Transformers（MoT）三专家**：
  - Understanding Expert：2D VLM 语义/驾驶 QA；
  - Perception Expert：稀疏感知，输出 detection/mapping/occupancy/motion 先验；
  - Planning Expert：融合语义 + 空间特征，输出轨迹。
- masked joint attention 让三专家定向交互，避免共享参数互相干扰。
- 三阶段渐进训练：VLM 预训练 → 稀疏感知 → 闭环规划。

---

## 3. B2D 结果

| 指标 | 值 |
|---|---:|
| DS | **78.37** |
| SR | **51.82%** |
| Efficiency | **198.86** |
| Comfort | 11.78 |
| Multi-ability mean | 51.53% |

对比：

| 方法 | DS | SR (%) |
|---|---:|---:|
| SafeDriveVLA CMD | 87.29 | 68.18 |
| Orion-Lite | 80.6 | 55.5 |
| MindDrive 3B | 80.59 | 58.26 |
| **UniDriveVLA** | 78.37 | 51.82 |
| ORION 7B | 77.74 | 54.62 |

UniDriveVLA 是“不使用 PDM-Lite 训练”的方法里较高分，但整体仍低于带 PDM-Lite 的 SafeDriveVLA/Orion-Lite/MindDrive。

---

## 4. 传感器/接口

`team_code/unidrivevla_b2d_agent.py`：

- 6 相机：CAM_FRONT / FRONT_LEFT / FRONT_RIGHT / BACK / BACK_LEFT / BACK_RIGHT；
- 1600×900，前/侧 FOV70，后 FOV110；
- B2D 下额外 `bev` 512×512 伪相机；
- 硬编码 `lidar2img`/`lidar2cam`/`lidar2ego`（实际是相机投影标定，不是 LiDAR 传感器）；
- 没有 LiDAR/radar 传感器；
- 输出 `pred_temp_traj` / `pred_spat_traj`，再用 PID；
- **target_point removed**：
  ```python
  # target_point removed; use trajectory endpoint direction as dummy target
  dummy_target = pred_temp_traj[-1]
  ```
  PID 用轨迹端点作为 dummy target，而不是 route planner target point。

---

## 5. 对 S7 的影响

- **不是 S7 首选**：DS/SR 低于 SafeDriveVLA/Orion-Lite/MindDrive；仍需 6V 接口 + `bev` + 标定替换。
- **6V 接口缺口同样存在**：`ModelInput`/remote_backend 只带前视，需要 `cameras` 字段或隔离 workaround。
- **target_point removed** 是一个有趣差异：它避免了 target point 分布不一致，但 PID 用轨迹端点做 dummy target，可能与训练/其他控制器不同。
- **可借鉴**：
  - MoT 三专家 + masked joint attention；
  - 稀疏感知作为 planning 的中间层；
  - 三阶段训练。
- **不是 S5 教师**：没有 S5 锥桶/护栏场景语义。

---

## 6. CPU-only 校验

`experiments/ad_models/test_unidrivevla_contract.py`：

```text
OK: UniDriveVLA B2D contract (CPU only).
  Qwen3-VL-2B MoT 3 experts; Apache-2.0
  B2D DS 78.37 / SR 51.82 / Efficiency 198.86 / Comfort 11.78
  6 cameras 1600x900 FOV70/110 + bev + lidar2img/lidar2cam
  target_point removed; dummy_target = pred_temp_traj[-1]
  lower DS/SR than SafeDriveVLA/Orion-Lite/MindDrive; 6V interface gap
```

---

## 7. 参考

- 论文：<https://arxiv.org/abs/2604.02190>
- 代码：<https://github.com/xiaomi-research/unidrivevla>
- 权重：<https://huggingface.co/owl10/UniDriveVLA_B2D_Base_Stage3>
- 本地快照：`Open_Docker/rl_research/repos/ad_models/unidrivevla/`
- `experiments/ad_models/test_unidrivevla_contract.py`
- `SAFEDRIVEVLA_NOTE.md`、`S7_MULTICAM_INTERFACE_GAP.md`
