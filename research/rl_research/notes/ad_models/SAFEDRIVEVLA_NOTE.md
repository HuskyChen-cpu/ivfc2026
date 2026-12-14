# SafeDriveVLA：单前视 + 世界模型 dreaming 的 B2D 87.3/68.2

更新：2026-12-12  
来源：arXiv **2610.20609**、CoRL 2026、`ASGuard-UCI/safedrive-vla` README/代码快照、`docs/install.md`、B2D 结果表。只读；未下载权重、未跑 CARLA/GPU。  
结论先行：SafeDriveVLA 是目前 **S7 最强的新候选**：**单前视** 1024×512 FOV110、Apache-2.0、B2D **DS 87.29 / SR 68.18（CMD）**、**88.16 / 68.64（WP）**，明显高于 ORION/MindDrive/Orion-Lite/SimLingo。它基于 SimLingo 单前视输入，**绕过了 S7 6 相机接口缺口**；但 InternVL3-1B + V-JEPA2 world model + 128-token 生成，延迟/显存必须实测。

---

## 1. 基本信息

- 论文：SafeDriveVLA: Navigation-Conditioned World Model Dreaming for Conflict-Aware End-to-End Autonomous Driving，arXiv **2610.20609**，CoRL 2026。
- 作者/机构：Shaoyuan Xie 等（UC Irvine、UC San Diego、U. Cincinnati、NUS）。
- 代码：<https://github.com/ASGuard-UCI/safedrive-vla>。
- 权重：HF `Danielxsy/safedrive-vla`（`safedrive_vla` / `baseline_mode` / `baseline` / `world_model`）。
- License：**Apache-2.0**；V-JEPA2 MIT；Bench2Drive code MIT、data CC BY-NC-ND；SimLingo Apache-2.0。
- CARLA：**0.9.15**；0.9.16 未验证。
- 本地快照：`Open_Docker/rl_research/repos/ad_models/safedrive_vla/`。

---

## 2. 架构

- VLM：**InternVL3-1B**（HF 端口，LoRA r=32）。
- World model：**V-JEPA2 ViT-L** encoder + action-conditioned predictor；rollout 5 steps。
- 输入：
  - 单前视 `rgb_0`；
  - 两个 target points（默认）或 route-planner command；
  - current speed。
- 输出：
  - `<MODE>`（`<STRICT>` / `<CAUTIOUS>` / `<FALLBACK>`）；
  - `<ACTIONS>` + 10 个 action tokens（4 Hz，0.25–2.5s）；
  - path head 20 个 ego-frame path points。
- 控制：
  - 横向：path head → `LateralPIDController`；
  - 纵向：action-token trajectory 的 0.25s/0.75s 差分 → speed PID。

---

## 3. B2D220 结果

| Method | Nav. | Expert | DS | SR (%) | Efficiency | Comfortness |
|---|---|---|---:|---:|---:|---:|
| ORION | CMD | Think2Drive | 77.74 | 54.62 | 151.48 | 17.38 |
| MindDrive | CMD | Think2Drive | 78.04 | 55.09 | — | — |
| SimLingo | CMD | PDM-Lite | 86.08 | 65.78 | — | — |
| **SafeDriveVLA** | CMD | PDM-Lite | **87.29** | **68.18** | 263.51 | 31.34 |
| **SafeDriveVLA** | WP | PDM-Lite | **88.16** | **68.64** | 264.51 | 30.14 |

注意：这些是论文/README 报告值，**未在本机复现**；B2D 数据 CC BY-NC-ND，只做评测/研究，不混训练/再分发。

---

## 4. 传感器/输入

`team_code/config.py`：

```python
camera_pos = [-1.5, 0.0, 2.0]
camera_rot = [0.0, 0.0, 0.0]
camera_width = 1024
camera_height = 512
camera_fov = 110
```

`team_code/agent_safedrive.py::sensors()`：

- 1× `sensor.camera.rgb` id=`rgb_0`；
- IMU、GNSS、SPEED；
- **无 LiDAR/radar**；
- 无 `bev` 伪相机。

这比 ORION/MindDrive 的 6 相机简单得多：S7 只需像 SimLingo 一样覆盖前视 K/extrinsics、RGB→BGR、JPEG20、底部裁剪、dynamic preprocess。

---

## 5. 输出契约（不是 6×2）

- `path_head`: 20 个 ego-frame path points；
- `action_token`: horizon=10、hz=4.0 → 10 个动作 token，rollout 成 **10×2** 轨迹，覆盖 0.25–2.5s；
- `control_pid`：用 trajectory 的 index 1/3（0.25s/0.75s）估 desired speed；
- AutoMoT `TrajectoryPrediction` 需要 **6×2 @0.5s（0.5–3.0s）**，必须：
  - 用 path + desired speed 按弧长/时间重采样，或
  - 对 10×2 action trajectory 做时间重采样 + 2.5–3.0s 外推；
- path 20 点可映射到 AutoMoT `route`（重采样到 20 点或直接用）。

CPU-only 适配测试：`test_safedrivevla_output_adapter.py`：

```text
path: (20, 2) action trajectory: (10, 2)
desired speed: 8.0 m/s
6x2 from path+speed: [[4.0,0.16],[7.97,0.64],[11.89,1.41],[15.74,2.48],[19.0,3.61],[19.0,3.61]]
action trajectory half-second samples: indices [1,3,5,7,9] (5 points)
3.0 s needs index 12 / extrapolation; use path+speed or extrapolate.
```

注意：如果 path 只有 20m、speed>6.7m/s，3.0s 点会超过 path 末端并被 clamp；需要沿最后方向外推，或用 action trajectory + 外推。不要把 clamp 后的重复点当作真实轨迹。

**重要 padding bug**：action codebook 的 zero action 是 **index 1089**，但 `run_step()` 在 token 不足时用 `indices += [0] * ...` 补齐；`codebook[0]` 是每步约 2m 的前进动作，10 个缺失 token 会生成约 **20.04m** 前向轨迹、速度目标约 **8.02m/s**，不是停车。`rollout_xy()` 的非法 index 也映射到 0。若没有 `<ACTIONS>`，转向回退到这条轨迹；若只生成 1–9 个 token，path 可用于转向但纵向目标仍被污染。S7 adapter 必须用 1089 补齐，或在缺失/异常时返回停止/后备。详见 `SAFEDRIVEVLA_PADDING_BUG.md`。

---

## 6. fixed-rig 适配

与 SimLingo 同类，比 6V 模型简单：

1. **模型输入不需要替换 K/extrinsics**：`tick()` 只把图像 + prompt 喂给 InternVL3 processor；`get_camera_intrinsics()` 只在 `_save_image()` 可视化里出现。`sensors()` 里的 FOV110/[-1.5,0,2.0] 只影响 CARLA 渲染，fixed-rig SDK 已经给图，不需要再算相机矩阵。
2. RGB→BGR、JPEG20；fixed-rig SDK 输出 RGB，agent 按 CARLA BGR 处理。
3. 底部约 30% 裁剪 + InternVL3 processor（`processor(text, images)`）dynamic preprocess。
4. target points / command：**不要直接拿 AutoMoT 的 10/20m 点**。SafeDriveVLA `RoutePlanner(7.5, 50)` 先弹掉已过点，再取 `route[1]`/`route[2]` 两个**相邻剩余路线点**；合成 1m/2m 路线时得到约 8/9m、8/10m，而 AutoMoT `RouteTracker` 默认 near=10m/far=20m。必须复现它的 pop/相邻点逻辑，或显式对齐到同一分布；`SAFEDRIVE_NAV_SIGNAL=target_point` 默认。
5. GNSS 0.9.16：代码是 0.9.15；需要 PCLA/ORION 的 `_gnss_guard` 或坐标 smoke。
6. 无 `bev`、无 6V，因此**不受 `S7_MULTICAM_INTERFACE_GAP` 影响**；但 FOV110 vs fixed-rig 64.56 是明显的视觉分布差异，仍需微调/验证。

---

## 7. 推理成本风险

- InternVL3-1B + V-JEPA2 ViT-L + world model rollout 5 steps；
- `max_new_tokens=128` 的自回归生成，可能比 Orion-Lite 的 267ms 慢很多；
- 需要实测：
  - FP16/BF16 峰值显存；
  - 单帧延迟（含 world model + 128-token 生成）；
  - 是否触发 AutoMoT `max_prediction_age=1.0s`；
- 如果延迟 >1s，可以：
  - 降低 `max_new_tokens`/world rollout steps；
  - 只保留 path head（若 checkpoint 支持）；
  - 用 `AsyncPolicy` 缓存 + 降频，但正式评测不要随意放宽 age。

**Checkpoint preflight**：全量 `safedrive_vla` 不是单文件，需要 InternVL3-1B-HF（固定 revision）+ `ckpts/vjepa2/vitl.pt` + `world_model/latest.pt`。`baseline_mode` 去掉 world model，`baseline` 再去掉 mode token。训练配置的 predictor 路径是 `work_dirs/world_model/latest.pt`，发布文档是 `ckpts/safedrive-vla/world_model/latest.pt`，smoke 前必须核对发布目录的 `config.yaml`；`predictor_ckpt=None` 不会报错，会静默使用随机 predictor。world model 始终强制 FP32，不能按 bf16 估显存。详见 `SAFEDRIVEVLA_CHECKPOINT_DEPS.md`。

---

## 8. 对 S7 路线的影响

更新排序：

1. **SafeDriveVLA**：新首选；单前视、Apache-2.0、B2D 87.29/68.18；但需要实测 3090 显存/延迟，且 fixed-rig FOV/预处理要适配。
2. **Orion-Lite**：轻量备选；0.1B/267ms/8GB、B2D 80.6/55.5；license 未声明是 blocker。
3. **MindDrive 3B / ORION 7B**：6V 对照；DS 80.59/77.74；6V 接口缺口 + 标定替换。
4. **SimLingo**：SafeDriveVLA 的单前视 baseline；B2D 86.08/65.78。
5. **TFv6/LEAD**：强基线，改造最重。

SafeDriveVLA **不是 S5 教师**：它是 B2D/PDM-Lite 训练的 VLA，没有 S5 锥桶/护栏场景语义，也不输出特权绕障。

---

## 9. CPU-only 校验

`experiments/ad_models/test_safedrivevla_contract.py`：

```text
OK: SafeDriveVLA contract (CPU only).
  camera: 1x 1024x512 FOV110 at [-1.5,0,2.0] (SimLingo-like)
  VLM: InternVL3-1B; path head: 20 points; action tokens: 10 @ 4Hz
  action-token span: 2.25s (AutoMoT 6x2@0.5s needs 3.0s)
  nav: target points (default) or command; no LiDAR/radar
  license: Apache-2.0; B2D data CC BY-NC-ND
```

不是模型推理结果，是源码/契约检查。

`experiments/ad_models/test_safedrivevla_input_contract.py` 进一步确认：

```text
OK: SafeDriveVLA input contract (CPU only).
  model input: 1 image + prompt (speed/target points/command)
  no lidar2img/lidar2cam/camera_intrinsics/camera_extrinsics in model input
  get_camera_intrinsics only in _save_image visualization
  image: JPEG20, BGR->RGB, bottom 4.8/16 crop, InternVL3 processor
  FOV: model 110 vs fixed-rig 64.56; distribution shift is the main risk
```

`experiments/ad_models/test_safedrivevla_target_point.py` 进一步确认 target point 来源不同：

```text
OK: SafeDriveVLA target-point source (CPU only).
  1 m route: target=8.0 m, next=9.0 m
  2 m route: target=8.0 m, next=10.0 m
  AutoMoT RouteTracker default: near=10 m, far=20 m
  => do not blindly feed AutoMoT 10/20 m points to SafeDriveVLA
```

这正是 `Comfortably Stuck` 提到的 target point 训练/评测分布不一致问题；S7 adapter 必须复现 SafeDriveVLA 的 RoutePlanner 逻辑，不能只按字段名映射。

---

## 10. 参考

- 论文：<https://arxiv.org/abs/2610.20609>
- 代码：<https://github.com/ASGuard-UCI/safedrive-vla>
- 权重：<https://huggingface.co/Danielxsy/safedrive-vla>
- 本地快照：`Open_Docker/rl_research/repos/ad_models/safedrive_vla/`
- `experiments/ad_models/test_safedrivevla_contract.py`
- `experiments/ad_models/test_safedrivevla_output_adapter.py`
- `experiments/ad_models/test_safedrivevla_input_contract.py`
- `experiments/ad_models/test_safedrivevla_target_point.py`
- `SIMLINGO_INPUT_CONTRACT.md`、`SIMLINGO_SPEED_WPS_CONTRACT.md`
- `S7_ASYNC_POLICY_CONTRACT.md`、`S7_MULTICAM_INTERFACE_GAP.md`
