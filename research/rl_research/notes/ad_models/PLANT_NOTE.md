# PlanT 代码级检查（补充模型）

更新：2026-12-11  
范围：`autonomousvision/plant`（PlanT，CoRL 2022；PlanT 2.0 另有 `plant2`）。只读 README/agent 源码；未加载权重、未跑 CARLA。  
结论先行：**PlanT 是对象级 IL planner，不是 S5 施工区教师**——它的输入只包含 `class == 'Car'` 的车辆和 route segment，不包含锥桶/静态施工物；要用于 S5 必须修改 tokenization 并重训。

---

## 1. 基本信息

- 论文：<https://arxiv.org/abs/2210.14222>（CoRL 2022）
- 代码：<https://github.com/autonomousvision/plant>，MIT
- CARLA：**0.9.10**（`setup_carla.sh` 下载 `carla-0-9-10-linux`）
- 数据/权重：`download.sh` 提供 PlanT 预训练模型；`download_data.sh` 提供 3x 数据集；另有 perception checkpoint
- 变体：
  - MAP track：特权 object-level 输入（车辆框 + route）；
  - SENSORS track：`PlanTPerception_submissionagent.py`，用 perception 模块输出 object-level 输入；
  - Explainability agent：输出 attention/相关对象可视化。
- 性能（论文 Longest6）：PlanT DS 81.36，规则 expert 76.91；CaRL 复现到 LB2 longest6v2 DS 62（CaRL README 表）。

## 2. 实际输入/输出

`carla_agent_files/PlanT_agent.py`：

- `sensors()` 继承 `autopilot.py`；MAP track 的规划输入不是原始相机/LiDAR，而是 `data_agent_boxes.py`/`label_raw` 的 object-level 特征：
  - `data_car`：只保留 `x['class'] == 'Car'`；
  - 每个 token：`[type=1, dx, dy, yaw_deg, speed_kmh, extent_z, extent_y]`；
  - `data_route`：`[type=2, dx, dy, yaw, id, extent_z, extent_y]`，长 route segment 会切分；
  - 输入序列 = `data_car + data_route`。
- 输出：waypoint（`pred_wp`）→ `control_pid` → `carla.VehicleControl`（steer/throttle/brake）。
- 频率/控制：与 leaderboard 20Hz 对齐；PID 控制；不是 6×2 轨迹输出。
- 关键限制：
  - **没有 cone/construction/static obstacle token**；`class == 'Car'` 过滤掉施工锥桶；
  - 不是 BEV/像素模型，不能直接吃 fixed-rig 前视 RGB/1ch LiDAR BEV；
  - 需要 object-level 检测（或特权 label_raw）。

## 3. 与 IVFC 的适配

| 项 | PlanT | IVFC fixed-rig | 影响 |
|---|---|---|---|
| 输入 | 车辆 object tokens + route | 前视 RGB + 1ch LiDAR BEV + route | 需额外检测/跟踪 + tokenization；不能直接接 |
| 施工物 | 无 token | S5 锥桶/施工区 | **不能处理 S5** |
| 输出 | waypoint → PID | 6×2 traj + route | 需重采样/控制适配 |
| CARLA | 0.9.10 | 0.9.16 | 旧 API/依赖 |
| 权重 | 有（PlanT/perception） | — | 可作非 S5 对照 |

## 4. 结论

- **不作为 S5 教师**；它的 object-level 输入不包含施工静态物，且需要特权检测/感知链。
- 可作为：
  - 非 S5 场景的轻量 object-level planner 对照；
  - “可解释 attention/相关对象”参考；
  - 如果未来要做 object-centric teacher，可借鉴 tokenization，但必须加入 static obstacle 类别并重训。
- 优先级低于 LEAD expert / CaRL；不建议现在投入 adapter。

## 4b. PlanT 2.0（PCLA 本地代码补充）

PCLA 本地还带 `pcla_agents/plant2`（PlanT 2.0 代码）：

- `carla_garage/data.py` 的 `parse_bounding_boxes()` 明确只保留：
  - `traffic_light`、`stop_sign`、`car`、`walker`；
  - **显式 `continue` 忽略 ego/static 等额外 bbox**（注释：“Might make sense to add static, haven't tested it”）。
- `plant2/model.py` 有可选的 `input_bev`（resnet18 编码 BEV 图），但默认是否启用取决于配置；即使启用，也只是给 transformer 一个 BEV token，不等价于施工锥桶检测。
- 输出：`pred_wp`（waypoints）、`pred_path`、`pred_target_speed`；控制用 `control_pid`/`control_pid_direct`。
- 结论：**PlanT 2.0 仍然不是 S5 教师**；静态施工物不在 object tokens 里。若要用于 S5，需要：
  1. 在 `parse_bounding_boxes` 增加 static/construction 类；
  2. 用包含施工物的数据重训；
  3. 或确认 `input_bev` 的 BEV 语义包含 cone/barrier 且权重训练时见过。
- 参考：`PCLA/pcla_agents/plant2/carla_garage/data.py`、`model.py`、`plant_agent.py`。

---

## 5. 参考

- PlanT：<https://github.com/autonomousvision/plant> · <https://arxiv.org/abs/2210.14222>
- PlanT 2.0：<https://github.com/autonomousvision/plant2> · <https://arxiv.org/abs/2511.07292>
- Agent：`carla_agent_files/PlanT_agent.py`
- 数据：`carla_agent_files/data_agent_boxes.py`
