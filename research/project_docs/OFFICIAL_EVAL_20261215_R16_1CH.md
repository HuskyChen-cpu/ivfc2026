# 官方测评日志分析（r16-1ch-v1，2026-12-15）

> 日志来源：`/home/husky/下载/summary_fbe38038-0db0-4bbf-9dfa-2bc267d39698.zip`
> 本地解压：`/home/husky/IdeaProjects/ivfc2026_data/official_eval/r16_1ch_20261215/`

## 1. 总分（网站）

- 提交镜像：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc-m1n2b3v4c5x6:r16-1ch-v1`
- 总分：**69.24**
- 能力边界得分 Q：**21.51**
- 场景分：S1 86.01、S2 0.00、S3 35.41、S4 0.00、S5 0.00、
  S6 0.00、S7 21.53、S8 86.00、S9 8.95、S10 0.00
- 更新时间：2026-12-15 12:44:20，状态：评测完成

## 2. 33 个 case 汇总

- passed：**16**
- infrastructure_error：**15**
  - `wall_clock_budget_exceeded`：**11**
  - `simulator_crash`（CARLA exit 139）：**4**
- task_failed：**2**
  - `agent_blocked`（低速持续 >40s）：entry 15、entry 32（S5 work zone）

典型 partial completion（wall budget 3600s 耗尽时）：

```text
29.23% ×2（碰撞 1、占打印帧 84-85% 为 brake=1）
56.0% ×2
91.83% ×2
50.0% ×2（泊车/故障特殊任务，终止在进库前）
12.5%（S4 road closure：detected_closure=true，但没有 right turn / goal）
0%（S5 work zone：entered_work_zone=false，collision=1，blocked 40s）
```

## 3. 关键根因与证据

### 3.1 模拟器实际速度慢 + 每 case wall clock 预算 3600s

日志中 1 case 经常跑 5600–6800 帧（sim 280–350s）耗尽 3600s wall budget；
`step=5860 t=300.65` 对应 1 小时 wall，约 0.61s wall / step。

因此可完成的路线长度受平均速度限制：

- 长路线 179m / 374m / 248m 容易在 300s sim 内只完成 12.5–91.83%；
- 108.3m 路线在 299s 完成（entry 21 passed），平均仅 ~0.36 m/s；
- 67.2m 路线在 141–142s 完成（entry 0/1 passed），平均 ~0.47 m/s；
- 同样的 67.2m 路线在 entry 2/3 用 300s 只完成 29.23%，且 brake=1 占打印帧 84–85%。

### 3.2 通过帧刹车占比低，超时/阻塞帧刹车占比高

对日志中每 20 帧打印的最终控制统计：

- passed case：`brake >= 0.9` 占打印帧约 **7%–19%**
- wall timeout / blocked 密集出现：`brake >= 0.9` 占 **40%–85%**
- timer/阻塞路径：`parking_escape force_move` 旧逻辑在本地 10-case 日志中
  S4/S5/S6/S9 共触发 7936 帧，100% 顶在 5m 内静态障碍上，且 throttle 取
  `max(0.4, 模型油门)=0.75`；已在本地 agent 修复（默认抑制静态障碍蠕动、
  蠕动油门固定 0.4、结束后重置计数）。

### 3.3 特殊任务失败细节

- **S4 road closure**（entry 9）：`detected_closure=true`，
  `A_response=12.5`，`right_turn_entered=false`，`goal_reached=false`，
  需要真正绕行并回到路线。
- **S5 work zone**（entry 32）：`agent_blocked`，40s 低速，collision=1，
  `entered_work_zone/returned_to_nominal_lane/clearance` 全 0。
- **泊车/故障任务**（entry 4/5/24/25）：特殊规则分 0 / 50，
  `vehicle_footprint_not_inside_slot`、`qualified_stop_too_short`、
  `no_available_bay_selected`、`stable_stop_short` 等。
- **simulator_crash**（4 个）：CARLA startup/early 阶段 exit 139，
  日志只有几行，属环境侧崩溃；需重跑确认，不应当作 agent 逻辑失败。

## 4. 后续优化方向

1. 先完成 exact-L2 6ch 数据训练（r21），并继续测试 10-case；
2. 优先降低**无效刹车占比**、提高平均速度，缩短长路线完成时间：
   - 用 decision 日志区分 `safety_layer`/`controller stop_target`/`force_move`；
   - 对真实静态障碍不盲目蠕动，对红灯/让行不误触发；
   - 比较 1ch / 6ch 在相同 case 的平均速度与 wall time；
3. 针对 S4 绕行、S5 施工区、S6/S9 泊车补采成功专家数据
   （BasicAgent/pure_pursuit 在 S3/S4/S5/S6/S9 均有失败/stalled）；
4. 官方通道是 1ch，后续可把 exact-L2 6ch `.pt` 的 lidar_occupancy 通道
   抽成 1ch 版本，训练 r17-1ch 作为官方提交候选 A/B。
