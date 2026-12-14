# Orion-Lite：把 ORION 7B 蒸馏成 0.1B 视觉-only 规划器

更新：2026-12-12  
来源：arXiv **2604.08266**、CVPRW 2026、`tue-mps/Orion-Lite` README/代码快照、HF checkpoint 说明。只读；未下载权重、未跑 CARLA/GPU。  
结论先行：Orion-Lite 是目前最值得加进 S7 候选的**轻量视觉-only**模型：6 相机、6×2 轨迹、**8GB 推理显存**、**267ms** 延迟、B2D **DS 80.6 / SR 55.5**，比 ORION 7B 更快且分数更高。它仍是 ORION 的 6 相机/标定/JPEG20/PID 骨架，fixed-rig 适配问题与 ORION 相同；另外 **license 未确认**（root 无 LICENSE，setup.py 写 Apache classifier，代码头是 Xiaomi copyright），在澄清前不能作为提交资产。

---

## 1. 基本信息

- 论文：Orion-Lite: Distilling LLM Reasoning into Efficient Vision-Only Driving Models，arXiv **2604.08266**，CVPRW 2026。
- 作者：Jing Gu、Niccolò Cavagnero、Gijs Dubbelman（TU Eindhoven, MPS Lab）。
- 代码：<https://github.com/tue-mps/Orion-Lite>。
- 权重：<https://huggingface.co/JG-GJ/Orion-Lite/tree/main/fused_ckpts>。
- 基座：ORION / Bench2Drive 栈，预计 CARLA **0.9.15**；未在 0.9.16 验证。
- 本地快照：`Open_Docker/rl_research/repos/ad_models/orion_lite/`。

---

## 2. 架构

- 输入：**raw camera frames**，6 相机；不再有 7B LLM 前向。
- 保留 ORION 的 vision encoder、QT-Former、VAE planner；
- 用一个 **6 层 decoder（0.1B reasoning）** 替代 7B LLM，直接预测 ego planning feature；
- 训练：latent feature distillation（mimic teacher planning tokens）+ 真值轨迹/边界/碰撞损失；
- 推理：fused checkpoint，只走视觉 + 轻量 decoder。

---

## 3. 结果（B2D220）

README 主表：

| 模型 | DS | SR | Efficiency | Comfort | Open-loop L2 | Latency | 推理显存 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ORION 7B teacher | 77.7 | 54.6 | 151.5 | 17.4 | 0.68 | 806 ms | 31 GB |
| **Orion-Lite 0.1B** | **80.6** | **55.5** | **157.7** | 10.3 | 0.79 | **267 ms** | **8 GB** |
| MindDrive 3B（对比） | 80.59 | 58.26 | — | — | 0.66 | 未实测 | 6–8GB 估算 |

- 本地 eval JSON：`driving score 80.57`、`success rate 0.5545`、`eval num 220`；ability mean 0.60（A6000）/0.61（A100）。
- 相对 7B teacher：**+2.9 DS / +0.9 SR**，reasoning 模块约 150× 快，整体约 3× 快。
- Comfort 10.3 低于 ORION 17.4；如果 S7 评分重视舒适性，需要实测。

---

## 4. 训练/部署成本

- 训练：20 epochs，640×640，单 **RTX A6000 48GB** 约 20 小时（论文）。
- 推理：**8GB** 显存，3090 24GB 足够；267ms 仍可能触发 AutoMoT `max_prediction_age=1.0s` 吗？267ms < 1s，理论上不会 stale；但要加预处理/传输/控制开销。
- 远程 6 相机传输仍需 JPEG20/`cameras` 字段（见 `S7_CAMERA_PAYLOAD.md`）；Orion-Lite 本身不需要 LLM，remote 侧显存压力小。

---

## 5. 传感器/输出（与 ORION 同源）

`team_code/orion_b2d_agent.py`：

- 6 相机：CAM_FRONT / FRONT_LEFT / FRONT_RIGHT / BACK / BACK_LEFT / BACK_RIGHT；
- 1600×900，前/侧 FOV70，后 FOV110；
- JPEG quality 20；
- IMU/GPS/SPEED；
- B2D 下额外 `bev` 512×512 伪相机；
- 输出 `ego_fut_preds` **6×2**，PID 转控制；
- `command2hot` / `command2nohot` 与 ORION 相同（`command-1`，`LANEFOLLOW=4`）；
- `if speed > 5: throttle=0` 仍保留。

---

## 6. fixed-rig 适配问题（与 ORION 相同）

1. **6 相机布局接近但不等价**：front/back FOV 和 x 差异大；必须换 `lidar2img/lidar2cam` 为 fixed-rig 标定。第 55 轮已核对：Orion-Lite 源码的 `lidar2img`/`lidar2cam` 都是 **4×4**，6 个 key 与 `orion_fixed_rig_calibration.json` 完全对应，`cam_intrinsic = lidar2img @ inv(lidar2cam)` 仍是 4×4；形状可直接替换。
2. **RGB→BGR**：SDK 输出 RGB；agent 按 CARLA BGR 处理。
3. **JPEG20**：保留训练分布。
4. **`bev` 伪相机**：`tick()` 无条件读 `input_data['bev']`；fixed-rig 没有，需复用 PCLA ORION 端口的 optional-bev patch，否则 KeyError。
5. **PID 左转 quirk**：`team_code/pid_controller.py` 仍有 `if aim[1] <= 0.02: angle=0`；不要复用其 PID，统一 AutoMoT `TrajectoryController`。
6. **command 映射**：同 `LEFT=1, RIGHT=2, STRAIGHT=3, LANEFOLLOW=4`；不要用旧的 `LANEFOLLOW=1`。
7. **GNSS 0.9.16**：ORION/PCLA 的 `_gnss_guard` 可能需要；Orion-Lite 代码未包含 PCLA port，先做坐标 smoke。

---

## 7. License / 合规

- 仓库根目录**没有 LICENSE 文件**。
- `setup.py` 有 `License :: OSI Approved :: Apache Software License` classifier。
- `team_code/orion_b2d_agent.py` 头部：
  ```text
  Modified from Bench2Drive
  Copyright (c) Xiaomi, Inc. All rights reserved.
  ```
- 第 55 轮 GitHub API 核对：
  - `GET /repos/tue-mps/Orion-Lite` → `"license": null`；
  - `GET /repos/tue-mps/Orion-Lite/license` → **404**。
- 权重在 HF，模型卡/许可证未核实（本机网络无法访问 HF）。

结论：**license 未声明**（不是“Apache-2.0 已确认”）。在 upstream 明确 LICENSE 之前，不要把 Orion-Lite 代码/权重放进提交镜像或再分发；研究/本地评测可以，但要记录风险。

---

## 8. 对 S7 路线的影响

更新排序：

1. **Orion-Lite**：新首选 smoke 候选；8GB/267ms/DS80.6，视觉-only，远程部署最轻。先确认 license + fixed-rig 标定/`bev` patch。
2. **MindDrive 3B**：SR 58.26 更高，DS 80.59 与 Orion-Lite 持平；仍需实测延迟/显存。
3. **ORION 7B**：teacher baseline；17GB/806ms，较重。
4. **SimLingo**：单前视低成本对照；输出/输入契约已单独修正。
5. **TFv6/LEAD**：强基线但改造最重。

Orion-Lite **不是 S5 教师**：它是 B2D 视觉-only 规划器，没有 S5 锥桶/护栏场景语义，也不输出特权绕障。

---

## 9. CPU-only 校验

`experiments/ad_models/test_orion_lite_contract.py` 对本地快照做静态检查；`test_orion_lite_calibration_license.py` 进一步检查 4×4 标定形状和 license：

```text
OK: Orion-Lite contract (CPU only).
  cameras: ['CAM_FRONT', 'CAM_FRONT_LEFT', 'CAM_FRONT_RIGHT',
            'CAM_BACK', 'CAM_BACK_LEFT', 'CAM_BACK_RIGHT']
  JPEG20: present; bev unconditional: present; ego_fut_preds: present
  PID aim[1] <= 0.02: present (same ORION left-turn quirk)
  config num_layers=6
  license: no root LICENSE; setup.py Apache classifier; Xiaomi header
```

不是模型推理结果，是代码/契约检查。

```text
OK: Orion-Lite calibration shape + license status (CPU only).
  lidar2img/lidar2cam: 6 cameras, all 4x4
  fixed-rig calibration keys: match ['CAM_FRONT', ..., 'CAM_BACK_RIGHT']
  cam_intrinsic (lidar2img @ inv(lidar2cam)): 4x4
  license: no root LICENSE; setup.py Apache classifier only
  GitHub API: license=null; /license=404
```

---

## 10. 参考

- 论文：<https://arxiv.org/abs/2604.08266>
- 代码：<https://github.com/tue-mps/Orion-Lite>
- 权重：<https://huggingface.co/JG-GJ/Orion-Lite>
- 本地快照：`Open_Docker/rl_research/repos/ad_models/orion_lite/`
- `experiments/ad_models/test_orion_lite_contract.py`
- `experiments/ad_models/test_orion_lite_calibration_license.py`
- `ORION_SIMLINGO_COMPAT.md`、`FIXED_RIG_CAMERA_CONTRACT.md`、`S7_OUTPUT_ADAPTER.md`
- `S7_CAMERA_PAYLOAD.md`、`S7_MULTICAM_INTERFACE_GAP.md`
