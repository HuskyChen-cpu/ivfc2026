# 与 1ch AutoMoT 输入/输出的对齐设计

更新：2026-12-11  
目标：把候选模型/教师输出映射到当前 IVFC 的 `ModelInput` / `TrajectoryPrediction`，尽量不改官方 SDK、不改主训练。  
说明：以下为设计，不含代码改动；未跑训练/推理。

---

## 0. 当前基线

来自 `sdk/examples/ivfc_agent/README.md`、`config.py`、`contracts.py`、`bev.py`：

| 项 | 值 |
|---|---|
| 前视 RGB | 1600×900（raw 1660×1004 裁切）；Qwen 视觉 resize 512×256；BEV encoder 顶部 384 行 + 水平居中 1024 列 |
| 历史 | 4 帧，`history_stride=10`（20Hz 下 0.5s；与训练 `precompute_automot_features.py --stride 10` 对齐） |
| LiDAR BEV | 1ch 256×256；±32m；4px/m；`z>0.2`；`hist_max_per_pixel=5` |
| ego | 17 维（速度、加速度、route 投影、target point 等） |
| 输出 | decision token + 6×2 temporal traj（0.5s 间隔）+ 20×2 spatial route（~1m） |
| 控制 | 轨迹 → 前视点横向 PID + 纵向速度；安全层 |

> 关键：**6×2 是 temporal waypoints，20×2 是 spatial route**；两者不能混用。候选模型的输出必须标明时间/空间语义。

---

## 1. 统一接口

建议新增 backend（不改现有 `policy.py`/`controller.py` 契约）：

```python
class CandidateBackend:
    def load(self): ...
    def infer(self, model_input: ModelInput) -> TrajectoryPrediction: ...
    def close(self): ...
```

`TrajectoryPrediction` 至少包含：
- `traj: (6,2)`：ego 系，0.5s 间隔；
- `route: (20,2)`：ego 系，~1m；
- `decision: str/int`：若模型没有，用 route/规则占位；
- `meta`：latency、model name、input source。

失败时回退 rule backend；不要绕过 `SafetyMonitor`。

---

## 2. SimLingo → AutoMoT

### 2.1 输入映射

| AutoMoT | SimLingo | 处理 |
|---|---|---|
| `rgb_sequence[-1]` 前视 | 1× 前视 1024×512 FOV110，安装 x=-1.5/z=2.0 | **不能只 resize**：需覆盖 `get_camera_intrinsics(W,H,110)` / `get_camera_extrinsics()`；复现 JPEG→底部 30% 裁剪→InternVL2 dynamic 448 |
| `route_ego` / target point | target point / command | 取 lookahead 点（按速度 2–6s）；command 用直行/左/右 |
| `speed` | speed | 直接用 |
| `lidar_bev` | 不使用 | 忽略；不要伪造 |
| 4 帧历史 | SimLingo 只用当前帧（`image_history_length=1`） | 只送当前帧；历史不影响 |

### 2.2 输出映射

SimLingo 实际输出（源码）：`pred_route` **20×2** 等间距 route + `pred_speed_wps` **10×2**（2D waypoints，`future_speed_waypoints=10`）+ language；`control_pid` 用 route 算 steer、用 speed wps 算 desired speed。转换：

1. `pred_route` → IVFC 20×2 spatial route（可重采样/等间距）。
2. `pred_speed_wps` + `pred_route` → 6×2 temporal traj：按速度/时间参数化 route，取 0.5s、1.0s、…、3.0s 对应点。
3. 不能直接把 10 点当 6×2；10 点是 speed/waypoint 分支（2D），不是完整 temporal traj。
4. speed → 纵向 desired speed；`TrajectoryController` 生成 throttle/brake。
5. 需读训练 config/模型头确认 `pred_speed_wps` 的时间语义；未确认前按 route+speed 构造。

### 2.3 微调

- 冻结 vision encoder；LoRA LLM；训练 driving head/adapter。
- 数据：r16 1ch 数据（前视 + route + speed + 6×2 标签）。SimLingo 原训练用 20 route + 10 speed wps (2D)；需把 r16 的 6×2 转成对应标签，或改 head。
- 单卡 3090：batch 1-2、gradient checkpointing、bf16；未实测。

### 2.4 风险

- FOV 110→64.5：两侧缺失；先中心裁剪，不要直接拉伸。
- 相机安装/内参硬编码（x=-1.5/z=2.0，FOV110）；**必须覆盖 `simlingo_utils` 的两个函数**，否则模型几何输入错误。
- 底部 30% 裁剪 + dynamic preprocess 必须复现；否则训练/推理分布不一致。
- SimLingo 无 LiDAR；如果 S5 需要锥桶/障碍深度，前视可能不足；可考虑把 1ch BEV 作为额外 token（需改模型）。

---

## 3. ORION → AutoMoT

### 3.1 输入映射

| AutoMoT | ORION | 处理 |
|---|---|---|
| 6 相机 | 6 相机 1600×900（前 70°，侧后 70/110°） | fixed-rig 6 路布局接近；**替换 `lidar2img`/`lidar2cam` 为 fixed-rig 标定**；模型内部 resize 320×640 |
| `bev` 伪相机 | B2D 下 512×512 FOV50 top-down | 加伪相机或 patch `tick()`；否则 KeyError |
| `route_ego` / command | `command` + ego history | 用 route 生成 command；ego history 用 IVFC 状态 |
| `speed` / ego | IMU/GNSS/speed | 直接用 |
| LiDAR BEV | 不使用 | 忽略 |

### 3.2 输出映射

- ORION `ego_fut_preds` 是 6 个未来点（6×2），**直接填 `traj`**；时间间隔已确认：`frame_rate=10` + `sample_interval=5` → **0.5s**（与 AutoMoT `TrajectoryController` 的 `*2` 一致）。
- `route` 继续用 IVFC 20×2。
- PID 控制复用。

### 3.3 微调/推理

- FP16 推理约 17GB；3090 24GB 可跑，但 6 相机 + 7B 的延迟需实测。
- 训练：stage3 32 GPUs、batch 4；单卡需冻结视觉/LLM、只训 planner/adapter 或 QLoRA。
- 数据：r16 需要导出 6 路相机 + 标定；或 S5 教师数据。

### 3.4 风险

- 6 相机命名/侧后视布局接近 fixed-rig，但前/后 FOV 与 x/z 有差异；必须替换 `lidar2img`/`lidar2cam`，不能沿用 ORION 硬编码矩阵。
- `bev` 伪相机不在 fixed-rig；需加 top-down 相机或 patch `tick()`。
- 7B 延迟可能不满足 20Hz；可降频（如 5–10Hz）+ 轨迹缓存，与 AutoMoT 异步策略类似。
- ORION `tick()` 做 JPEG quality 20 重编码，且 `speed>5` 时 throttle 置 0；部署时需确认是否保留。
- 微调前先做零样本 shape/标定 smoke；不要直接闭环下结论。

---

## 3b. MindDrive → AutoMoT

- 与 ORION 同源：6 相机 1600×900、硬编码 `lidar2img/lidar2cam`、`bev` 伪相机、0.9.15。
- 输出：`ego_fut_preds` 6×2 + `pw_ego_fut_pred` path；PID 用 path 算 steer、traj 算速度。
- 适配：
  1. 替换 `lidar2img/lidar2cam` 为 fixed-rig 标定；
  2. 补 `bev` 伪相机或 patch `tick()`；
  3. 6×2 直接填 `traj`；`pw_ego_fut_pred` 重采样到 20×2 route；
  4. 3B FP16 估算 6–8GB（未实测），比 ORION 7B 更适合 3090；先做单帧 smoke；
  5. 微调数据用 r16/S5，不要混入 Bench2Drive 数据（CC-BY-NC-ND）。

---

## 4. LEAD / TFv6 → AutoMoT

### 4.1 输入映射

| AutoMoT | TFv6 | 处理 |
|---|---|---|
| 6 相机 | 6× 384² FOV60 | fixed-rig 6 路 resize/crop 384²；重映射安装位置 |
| LiDAR | 2× LiDAR | fixed-rig 1× 70m；复制/补零或改 stem 输入通道 |
| Radar | 4× | fixed-rig 5 路选 4 路；或改输入 |
| route/ego | route/ego | 对齐 |
| 频率 | 4Hz RGB / 20Hz LiDAR/radar | 需降采样/历史缓冲 |

### 4.2 输出映射

- TFv6 输出轨迹；按时间/弧长重采样到 6×2；route 用 IVFC。
- 控制复用。

### 4.3 微调

- 学生 60M 级；单卡可小规模微调，但全量 1TB/4×H100 不现实。
- 建议：冻结 backbone，替换 sensor stem（1 LiDAR/5 radar/6 camera），只训 fusion/head；用 r16 + S5 教师数据。
- 需要改模型输入层；不是纯 adapter。

### 4.4 风险

- 传感器数量/位置/FOV 差异最大；zero-shot 不可期待。
- 0.9.16 与 LEAD 采集一致，但 leaderboard/scenario_runner 依赖需对齐。

---

## 5. 教师输出 → AutoMoT 监督

### 5.1 LEAD expert

- 输出 20Hz `VehicleControl`（steer/throttle/brake）。
- 需要积分成 future ego trajectory：
  - 用 CARLA 的 ego pose/velocity，按 0.5s 间隔采样 6 个未来点；
  - 或用运动学自行车模型前向模拟（steer/throttle/brake → 轨迹），但会有模型误差；优先用仿真真值 ego pose。
- 同时记录 fixed-rig 的 4 帧 RGB、1ch LiDAR BEV、route、speed，形成 `(obs, 6×2, 20×2)` 样本。
- 场景标签：记录 `ConstructionObstacle` / work_start/end / 是否绕行，便于分层采样。

### 5.2 CaRL

- 输出 2D `[steer, accel]`；同样用 CARLA ego pose 积分/采样 6×2。
- 无传感器输入，但可用 fixed-rig 记录；教师动作与 fixed-rig 观测对齐。
- 记录 reward/场景类型/是否碰撞。

### 5.3 数据格式建议

```text
case_id/frame_000123/
  front.jpg (or 4 frames)
  lidar_bev.npy (1,256,256)
  ego.npy (17,)
  route_ego.npy (20,2)
  traj_gt.npy (6,2)
  control_gt.npy (3,)
  meta.json {scenario, work_zone, teacher, carla_version, rig}
```

不要覆盖现有 r16 数据；新目录/新前缀。

---

## 6. 训练/评估建议

- **先 CPU/numpy shape 测试**：不加载大权重，只验证 adapter 输出形状/范围。
- **再单条 CARLA smoke**：确认模型输出不 NaN、控制不抖、能走完直线。
- **再闭环**：S1/S2 简单场景，最后 S5。
- **不要**直接在全量 r16 上微调 7B；先 LoRA/冻结，记录显存/时间。
- **不要**把 Bench2Drive 数据混入训练（CC-BY-NC-ND）。

---

## 7. 结论

| 模型 | Adapter 工作量 | 是否需要重训 | 推荐顺序 |
|---|---|---|---|
| MindDrive 3B | 中（替换 `lidar2img/lidar2cam`、补 `bev`、6×2+path） | 需要微调/冻结训练 | 1 |
| ORION 7B | 中（同 MindDrive） | 需要微调/冻结训练 | 2 |
| SimLingo | 中（覆盖内参/外参、底部裁剪、dynamic preprocess、20 route+speed→6×2） | 需要轻量微调 | 3 |
| TFv6 | 高（6V/2L/4R/stem） | 需要重训 | 4 |
| InterFuser/TF++ | 中-高（3 相机/旧栈） | 需要重训 | 5 |
| CaRL/LEAD expert | 低（教师，只记录） | 不需要（专家） | S5 教师 |

**最省算力/最适合 3090：MindDrive 3B（先单帧 smoke）；ORION 7B 备选。**  
**最低成本 baseline：SimLingo-Base + 覆盖内参/外参 + 20 route/speed→6×2；但 adapter 不是只 resize。**  
**最合理的 S5 数据路线：LEAD expert（或 CaRL）采集 + fixed-rig 记录 + 现有 AutoMoT/TFv6 学生微调。**
