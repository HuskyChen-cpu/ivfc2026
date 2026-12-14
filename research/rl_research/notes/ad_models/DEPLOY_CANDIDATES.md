# 部署 / 微调候选

更新：2026-12-11  
目标：从“能否在 IVFC fixed-rig + 单卡 3090 24GB 上跑”角度评估。所有显存/延迟未实测，只给公开资料与结构估算；不要当 benchmark。

---

## 0. 结论排序

> 第 4 轮加入 MindDrive 3B 后调整：MindDrive 3B 与 ORION 同源但更小、B2D 分数更高，升为第一；ORION 7B 为备选；SimLingo 因硬编码 FOV110/外参 + 预处理，排第三。下面章节仍按原顺序展开，排名以本表为准。

| 排名 | 候选 | 角色 | 改造量 | 3090 可行性 | 主要风险 |
|---|---|---|---|---|---|
| 1 | **MindDrive 3B** | 部署/微调 | 中 | 高（3B，FP16 估算 6–8GB，未实测） | 新模型；标定/`bev`/依赖；权重/延迟需实测 |
| 2 | **ORION 7B** | 部署/微调 | 中 | 中（FP16 ~17GB 推理；训练 32GB+） | 标定矩阵/`bev`/依赖；7B 延迟 |
| 3 | **SimLingo-Base / SimLingo** | 部署/微调 | 中 | 高（1B，LoRA） | 硬编码 FOV110/外参；底部裁剪/dynamic preprocess；20 route+speed→6×2 |
| 4 | **LEAD / TFv6** | 部署/微调 | 高 | 低-中（推理易，训练 4×H100） | 6V+2L+4R；0.9.16；数据 1TB |
| 5 | InterFuser | 旧基线 | 中-高 | 中 | 0.9.10.1/Python3.7；3 相机 |
| 6 | TransFuser++ | 旧基线 | 中-高 | 中 | 0.9.10.1；3 相机 |

---

## 1. SimLingo / SimLingo-Base

### 1.1 公开事实

- 论文：<https://arxiv.org/abs/2503.09594>（CVPR 2025 Spotlight）
- 代码：<https://github.com/RenzKa/simlingo>，Apache-2.0，commit `743b243a`
- 权重：<https://huggingface.co/RenzKa/simlingo>；数据：<https://huggingface.co/datasets/RenzKa/simlingo>
- CARLA 0.9.15；基于 carla_garage；使用 PDM-Lite 采数据。
- 三任务：闭环驾驶、VQA、语言-动作对齐；论文强调 camera-only。
- Bench2Drive（B2D 0.0.4 表）：DS 86.55 / SR 70.45 / Efficiency 251.72 / Comfort 35.47（引自 Bench2Drive README 对比表）。
- 模型：InternVL2-1B；LoRA r=32、alpha=64、dropout 0.1；训练 8 GPU、batch 6、15 epochs（`simlingo_seed1.yaml`）。
- 输入（`team_code/config_simlingo.py`）：
  - `num_cameras=[0]` → **仅前视**；
  - 1024×512，FOV 110°，安装 x=-1.5m / z=2.0m；
  - target point / command、speed；无 LiDAR（配置里仍有 LiDAR 参数，但模型 camera-only）。
- 实际预处理（`agent_simlingo.py`）：JPEG 重编码 → **裁掉底部约 30%**（`4.8/16`）→ InternVL2 `dynamic_preprocess(448, max_num=2)`；**不是**简单 1024×512 resize。
- 输出（源码）：`pred_route` **20×2** 等间距路线 + `pred_speed_wps` **10×2**（2D waypoints，`future_speed_waypoints=10`）+ language；`control_pid` 用 route 算 steer、用 speed wps 算 desired speed。不是直接输出 6×2。

### 1.2 与 IVFC 的差异

| 项 | SimLingo | IVFC fixed-rig | 影响 |
|---|---|---|---|
| 相机 | 1× 1024×512 FOV110 | 1× 1600×900 FOV64.5 | 直接 resize 会丢两侧；且硬编码 FOV110/外参 |
| 安装 | x=-1.5, z=2.0 | 前视 x≈0.307, z≈1.477 | **必须覆盖 `get_camera_extrinsics`** |
| 内参 | 硬编码 `get_camera_intrinsics(W,H,110)` | 标定 K（FOV64.56） | **必须覆盖/重投影** |
| 预处理 | 底部 30% 裁剪 + dynamic 448 | 无 | 需复现裁剪/tiling |
| LiDAR | 不用 | 1ch BEV 可用 | 可忽略；或作为额外分支（需改模型） |
| 输出 | 20 route + 10 speed wps (2D) + language | 6×2 traj + 20 route | 由 route+desired speed 构造 6×2；不能直接截 10 |
| 频率 | 训练/评测配置需确认 | 20Hz | 控制周期需对齐 |

### 1.3 3090 可行性

- 1B 模型，LoRA 只训 adapter；单卡 3090 24GB 理论上可 batch 1-2（需 gradient checkpointing / 混合精度）。
- 推理显存远低于 24GB；延迟需实测（论文未给单 3090 数字）。
- 数据：r16 1ch 数据 + 目标场景数据；不需要 1TB SimLingo 全量。

### 1.4 Adapter 设计（不改主框架）

1. 新 backend：`SimLingoBackend.load/infer/close`，输入 `ModelInput`（前视 RGB、route/target point、speed）。
2. 前视处理：复现 JPEG 重编码、底部 30% 裁剪、InternVL2 dynamic preprocess；**覆盖** `get_camera_intrinsics(W,H,110)` 与 `get_camera_extrinsics()`，改用 fixed-rig 标定/安装（或先重投影到 SimLingo 虚拟相机）。
3. target point：用 IVFC `route_ego` 的 lookahead 点（与训练 target point 语义对齐）；command 用 route 的转向/直行。
4. 输出：`pred_route`（20×2）→ 20×2 route；`pred_speed_wps`（11）+ route → 构造 6×2 temporal traj（按时间/弧长）；speed → `TrajectoryController` 的 desired speed。
5. 安全层不变；异常回退 rule backend。
6. 微调：冻结 vision encoder，LoRA LLM；只训 driving head + adapter；先用 r16，后用 S5 教师数据。FOV/安装差异靠微调吸收。

### 1.5 结论

**低成本候选**：算力最低、开源权重/代码/数据齐全；但代码检查表明它不是“只 resize”——硬编码 FOV110/外参、底部裁剪、dynamic preprocess 都要处理。主要风险是几何/预处理差异，不是模型能力。

---

## 2. MindDrive（本轮新增）

### 2.1 公开事实

- 论文：<https://arxiv.org/abs/2512.13636>（ECCV 2026）
- 代码：<https://github.com/xiaomi-mlab/MindDrive>，Apache-2.0，commit `1a4085da`
- 权重：<https://huggingface.co/poleyzdk/Minddrive>（0.5B / 3B）
- CARLA 0.9.15 + Bench2Drive；数据 CC-BY-NC-ND。
- 类型：VLA + online RL（PPO）；LLM 双 LoRA（Decision Expert / Action Expert）；在离散语言决策上做 RL，再由 Action Expert 生成轨迹。
- 模型：Qwen2-0.5B / Qwen2.5-3B。
- B2D（README 表格）：0.5B DS 78.04 / SR 55.09%；3B DS 80.59 / SR 58.26%；对照 ORION-7B 77.74 / 54.62%。README news 行 3B SR 写作 55.09，与表格不一致，以表格为准。
- 输入：6 相机 1600×900（前 70°，侧/后 70/110°）+ IMU/GNSS/speed；`final_dim=(320,640)`；无 LiDAR/radar。
- 输出：`ego_fut_preds` 6×2 + `pw_ego_fut_pred` path；PID（aim_dist=3.5m，throttle≤0.75，`speed>5` throttle=0）。
- 依赖：mmcv/Bench2DriveZoo/leaderboard；`self.model.cuda()`。

### 2.2 与 IVFC 的差异

- 与 ORION 一样：6 相机布局接近 fixed-rig，但 FOV/安装有差异；硬编码 `lidar2img/lidar2cam`；`bev` 伪相机不在 fixed-rig。
- 3B 模型比 ORION 7B 更小，3090 更友好；但 2026 新模型，权重/推理稳定性需实测。
- 输出 6×2 直接对齐；path 可映射到 20×2 route。
- 不能零样本：需替换标定 + `bev` + 微调；B2D 数据不能混入训练。

### 2.3 3090 可行性

- 3B FP16 估算约 6–8GB（**未实测**），3090 24GB 余量充足；0.5B 更小。
- 训练：3-stage IL + PPO rollout；示例 8 GPU；单 3090 只做推理/小规模 LoRA，不做全量 RL。
- 延迟：3B 比 7B 低，但仍需实测；可降频 + 轨迹缓存。

### 2.4 结论

**S7 新首选候选（与 ORION 同源、更小、更高分）**；先做 3B FP16 单帧 smoke（权重加载、标定替换、`bev`、显存/延迟）。若 OK，优先 MindDrive 3B；否则回 ORION 7B。

### 2.5 参考

- `notes/ad_models/MINDDRIVE_COMPAT.md`
- `team_code/minddrive_b2d_agent.py`
- `adzoo/minddrive/configs/minddrive_qwen25_3B_infer.py`

---

## 3. ORION

### 3.1 公开事实

- 论文：<https://arxiv.org/abs/2503.19755>（ICCV 2025）
- 代码：<https://github.com/xiaomi-mlab/Orion>，Apache-2.0，commit `657f3cf0`
- 权重：<https://huggingface.co/poleyzdk/Orion>；数据：<https://huggingface.co/datasets/poleyzdk/Chat-B2D>
- Bench2Drive DS 77.74 / SR 54.62（ORION README）。
- 结构：QT-Former 聚合长历史 + LLM 推理 + 生成式 planner；VQA + planning 联合优化。
- 输入（`team_code/orion_b2d_agent.py`）：6 相机 RGB **1600×900**（前 70°，侧/后 70/110°）+ IMU/GNSS/speed；模型 `final_dim=(320,640)` 内部 resize；`command` + ego history；无 LiDAR/radar。
- 相机布局与 fixed-rig **高度接近**（侧/后视 yaw/位置几乎一致；前/后 FOV 略大）；见 `ORION_SIMLINGO_COMPAT.md`。
- 输出：`ego_fut_preds` → 6 个未来轨迹点（6×2）→ PID。
- 显存：README 明确 FP32 >32GB，FP16 >17GB；单 3090 24GB 可 FP16 推理。
- 训练：`orion_stage3.py` 中 32 GPUs、batch 4；单卡不可全量。

### 3.2 与 IVFC 的差异

| 项 | ORION | IVFC fixed-rig | 影响 |
|---|---|---|---|
| 相机 | 6× 1600×900（前 70°，侧后 70/110°） | 6× 1600×900 FOV64.5/89.3 | **布局接近**；需替换 `lidar2img/lidar2cam`，前/后 FOV 略差 |
| 额外 sensor | `bev` 伪相机（B2D） | 无 | 需加 top-down 伪相机或 patch `tick()` |
| LiDAR | 不用 | 1ch 可用 | 可忽略/加分支 |
| 输出 | 6×2 | 6×2 | **天然对齐** |
| 频率 | 6 future frames（间隔需确认） | 0.5s ×6 | 需确认/重采样 |
| 显存 | FP16 ~17GB | 3090 24GB | 可推理；训练需优化 |

### 3.3 3090 可行性

- **推理**：17GB FP16，3090 24GB 可跑；但 7B 级 + 6 相机 + 闭环 20Hz，延迟是主要风险。
- **微调**：stage3 全量 32GB+；单卡需冻结视觉/LLM、只训 planner/adapter，或 QLoRA；未实测。
- **建议**：先做 FP16 推理 shape/延迟 smoke，再决定是否微调。

### 3.4 Adapter 设计

1. 6 相机映射：fixed-rig 的 `front/front_left/front_right/rear/rear_left/rear_right` → ORION 的 6 路（命名/位置已接近）；**重算 `lidar2img`/`lidar2cam`**（用 fixed-rig 标定），不要沿用 ORION 硬编码矩阵。
2. 模型内部 `final_dim=(320,640)` 会 resize；保持 BGR/RGB 顺序与训练一致；注意 ORION `tick()` 的 JPEG quality 20 重编码。
3. `bev`：加一个 top-down 伪相机（512×512，FOV50，z=50，pitch -90）或 patch `tick()`；否则 `IS_BENCH2DRIVE=False` 时会 KeyError。
4. ego history / command：用 IVFC ego/route 构造；command 可用 route 的转向类别。
5. 输出 6×2 → 直接填 `TrajectoryPrediction.traj`；PID/控制器复用；注意 `speed>5` 时 ORION 会把 throttle 置 0。
6. 微调数据：r16 的 6 相机数据（需要从 fixed-rig 重新导出 6 路）或 S5 教师数据。

### 3.5 结论

**输出最对齐的部署候选之一**；相机布局接近 fixed-rig，主要改标定矩阵/`bev`/依赖；7B 延迟与训练成本仍是主要障碍。MindDrive 3B 更小、分数更高，优先做 3B；ORION 作为备选。

---

## 4. LEAD / TFv6

### 4.1 公开事实

- 论文：<https://arxiv.org/abs/2512.20563>（CVPR 2026）
- 代码：<https://github.com/kesai-labs/lead>，MIT，commit `ec2e2533`
- 权重：<https://huggingface.co/ln2697/transfuser-carla-123d>；数据：<https://huggingface.co/datasets/ln2697/lead-123d>
- Bench2Drive DS 95.59 / SR 87.28（B2D 0.0.4 表）。
- 学生输入：6× RGB 384² FOV60° + 2× LiDAR + 4× radar + ego/route；输出轨迹。
- 训练：<24h on 4×H100；数据 ~1TB；单 3090 不适合全量。
- 专家：0.9.16、MIT、ConstructionObstacle；见 `EXPERT_ROUTES.md`。

### 4.2 与 IVFC 的差异

| 项 | LEAD/TFv6 | IVFC fixed-rig | 影响 |
|---|---|---|---|
| 相机 | 6× 384² FOV60° | 6× 1600×900 FOV64.5° | 数量对上，位置/FOV 不同；需重映射/重训 |
| LiDAR | 2× | 1× 70m | 需复制/补一路或改 stem |
| Radar | 4× | 5× | 选 4 路或改输入 |
| 频率 | 4Hz RGB / 20Hz LiDAR/radar | 20Hz all | 需降采样/对齐 |
| 输出 | 轨迹 | 6×2 | 可重采样 |
| 算力 | 4×H100 | 1×3090 | 只能推理/小规模微调 |

### 4.3 3090 可行性

- 学生 60M 级（ResNet34 版；HF `ln2697/tfv6` 标注 60M），推理很轻。
- 训练：全量 1TB/4×H100；单卡只能小数据集 + 冻结 backbone + 小 batch；不要期待复现论文。
- 若长期走 6V+2L+4R，值得投入；否则 SimLingo/ORION 更划算。

### 4.4 结论

**传感器最匹配、性能上限最高**，但改造/训练成本最高；适合作为“强基线”，不是最快落地。

---

## 5. InterFuser / TransFuser++（旧基线）

- InterFuser：0.9.10.1，3 相机 + LiDAR，10 waypoints → PID；Apache-2.0；权重临时链接。
- TransFuser++：0.9.10.1，3 相机 + LiDAR，waypoints → PID；MIT；AWS 权重。
- 与 fixed-rig 差异：只有前视；需补左右或重训；旧 Python/timm/mmcv。
- 结论：只做对照/消融，不建议作为 S7 主路线。

---

## 6. 统一 Adapter 接口建议

```text
ModelInput (IVFC)
  ├─ rgb_sequence: 4× front RGB (or 6 cameras for ORION/TFv6)
  ├─ lidar_bev: (1,256,256) or (C,256,256)
  ├─ ego_features: (17,)
  ├─ route_ego: (N,2) / target_point
  └─ speed

Backend.load() / infer(ModelInput) -> TrajectoryPrediction
  ├─ traj: (6,2)  # 统一重采样
  ├─ route: (20,2)  # 可复用 IVFC route
  └─ decision token  # 若模型没有，用 rule/占位
```

要求：
- 不修改 `policy.py`/`controller.py` 的契约；新 backend 走工厂；
- 输出必须经过既有 `TrajectoryController` + `SafetyMonitor`；
- 失败回退 rule backend；
- 记录 `bev_source`/`model_latency`/`history_degraded` 等遥测。

---

## 7. 参考链接

- SimLingo：<https://github.com/RenzKa/simlingo> · <https://arxiv.org/abs/2503.09594> · <https://huggingface.co/RenzKa/simlingo>
- MindDrive：<https://github.com/xiaomi-mlab/MindDrive> · <https://arxiv.org/abs/2512.13636> · <https://huggingface.co/poleyzdk/Minddrive>
- ORION：<https://github.com/xiaomi-mlab/Orion> · <https://arxiv.org/abs/2503.19755> · <https://huggingface.co/poleyzdk/Orion>
- LEAD：<https://github.com/kesai-labs/lead> · <https://arxiv.org/abs/2512.20563>
- InterFuser：<https://github.com/opendilab/InterFuser> · <https://arxiv.org/abs/2207.14024>
- TransFuser：<https://github.com/autonomousvision/transfuser> · <https://arxiv.org/abs/2205.15997>
