# IVFC2026 实时任务板

> 最近刷新：**2026-12-08 17:22:26 +0800**　🟢 进行中 1  ✅ 完成 6  ⏸️ 暂停 1  ⚪ 待办 1
> 由 `Open_Docker/tools/ivfc_live_status.py` 生成；任务定义在 `docs/live_tasks.json`，
> 每次唤醒自动重建本文件并追加一行 `docs/live_status.log`。

## 任务清单

| 状态 | 任务 | 模块 | 下一步 | 唤醒节奏 | 证据 / 新鲜度 |
|---|---|---|---|---|---|
| ⚪ 待办 | **官方真实权重下载 / 推理 / 显存与延迟压测** | agent+weights | 下载脚本已就绪但未执行：Open_Docker/tools/download_official_weights.sh（断点续传 + 字节数/头部 bev_encoder 校验，不构建不评测）。确认启动后执行 → python3 Open_Docker/tools/check_official_weights.py（当前 NOT READY）→ READY 再构建 Dockerfile.automot → check-only → S1-0001 冒烟 | 每日巡检（激活后 5 分钟） | 🟡 1.8天前 |
| ✅ 完成 | **回补官方 MOTAgent 高阶能力（UKF / 双帧 LiDAR / 停车脱困）** | agent | 三个组件均已 opt-in 回补：UKF（IVFC_USE_UKF）、双帧 LiDAR（IVFC_USE_LIDAR_FUSION）、停车脱困/force_move（IVFC_USE_PARKING_ESCAPE），相关 15 个单测通过、默认关闭行为不变；可选后续：离线回放 step_request_0.json 做数值对照 | 每日巡检 | 🟡 1.8天前 |
| ✅ 完成 | **S6 任务变更重规划（目的地不可用 / 寻找车位）** | agent | 已完成：_maybe_replan_on_task_change() 用 task 快照检测变化并从 navigation.dense 重建 RouteTracker/ego.route，写 task_change 遥测；test_task_change_replans_dense_route 通过 | 每日巡检 | 🟡 1.7天前 |
| ✅ 完成 | **统一坐标 / 历史帧口径（forward-left、stride、warmup）** | agent+docs | 已完成：坐标统一 [x向前,y向左]；IVFC_HISTORY_STRIDE / IVFC_WARMUP_STEPS env 开关已存在（config.py:206-207,222），默认 stride=10 与训练侧一致 | 每日巡检 | 🟡 1.7天前 |
| ✅ 完成 | **close() 回合状态清理与契约文档订正** | agent+docs | 已完成：close() 复用 _reset_runtime_state() 清空回合状态、backend 保留；OFFICIAL_CONTRACT.md 第 2 节订正；生命周期+history 测试 12 passed | 每日巡检 | 🟡 1.7天前 |
| ✅ 完成 | **6V/雷达输入通道开关与文档行数订正** | agent+docs | 已完成：行数订正 136→225；IVFC_CAMERA_IDS / IVFC_RADAR_ALPHA env 开关已存在（config.py:194,203），需 6ch 时设置即可，无需改代码 | 每日巡检 | 🟢 1.7天前 |
| ✅ 完成 | **红灯状态不可得时保持 null + warning（禁止伪造）** | safety | 无需改动；保留 TTC/走廊兜底并在遥测记 traffic_light=null | 每日巡检 | 🟢 1.1天前 |
| ⏸️ 暂停 | **RL 参数搜索 L1→L3→L5 逐级验证** | policy | 激活时每 15 分钟读 state.json / l3_verify_results.jsonl / l5_verify_results.jsonl；发现 timeout_vehicle_braked 集中立即记录 | 15 分钟（激活时） | 🟡 3.0天前 |
| 🟢 进行中 | **每日巡检：服务状态、日志时间戳、任务板新鲜度** | ops | 每天 21:00 汇总 systemd 服务、failed 任务、过期证据并追加日志；无活跃长任务时保持低频 | 每日 21:00 | 🟢 9分钟前 |

## 本机常驻服务

| 服务 | 状态 |
|---|---|
| `ivfc-r12-reporter.service` | active |
| `ivfc-skip-server.service` | active |
| `ivfc-train-view.service` | active |
| `ivfc-ws-resource-tunnel.service` | active |
| `ivfc-ws-window.service` | active |

## 最近日志（尾部 15 条）

- `2026-12-08 11:12:52 +0800` 手动复核：P0-1 仍 todo、无 model.safetensors，就绪检查 exit=1（NOT READY，未下载/未伪造）；daily-audit doing，无长任务激活，无可安全推进的最小改动，未改代码，定时任务保持暂停。
- `2026-12-08 12:02:39 +0800` 阻塞期复核：NOT READY——check_official_weights.py exit=1，权重目录缺 safetensors，P0-1 仍待办且下载脚本未执行（11:42/11:52 两轮手动复核亦无进展）。未下载、未构建、未改代码、未伪造；定时任务保持暂停。
- `2026-12-08 12:12:37 +0800` 手动复核：P0-1 仍 todo、无 model.safetensors，就绪检查 exit=1（NOT READY，未下载/未伪造）；daily-audit doing，无长任务激活，无可安全推进的最小改动，未改代码，定时任务保持暂停。
- `2026-12-08 12:42:53 +0800` 手动复核：P0-1 仍 todo、无 model.safetensors，就绪检查 exit=1（NOT READY，未下载/未伪造）；daily-audit doing，无长任务激活，无可安全推进的最小改动，未改代码，定时任务保持暂停。
- `2026-12-08 13:12:52 +0800` 手动复核：P0-1 仍 todo、无 model.safetensors，就绪检查 exit=1（NOT READY，未下载/未伪造）；daily-audit doing，无长任务激活，无可安全推进的最小改动，未改代码，定时任务保持暂停。
- `2026-12-08 13:53:26 +0800` 手动复核：P0-1 仍 todo、无 model.safetensors，就绪检查 exit=1（NOT READY，未下载/未伪造）；daily-audit doing，无长任务激活，无可安全推进的最小改动，未改代码，定时任务保持暂停。
- `2026-12-08 13:54:05 +0800` 阻塞期复核：NOT READY——check_official_weights.py exit=1，权重目录缺 safetensors，P0-1 仍待办且下载脚本未执行。未下载、未构建、未改代码、未伪造；定时任务保持暂停。
- `2026-12-08 14:12:37 +0800` 手动复核：P0-1 仍 todo、无 model.safetensors，就绪检查 exit=1（NOT READY，未下载/未伪造）；daily-audit doing，无长任务激活，无可安全推进的最小改动，未改代码，定时任务保持暂停。
- `2026-12-08 14:42:51 +0800` 手动复核：P0-1 仍 todo、无 model.safetensors，就绪检查 exit=1（NOT READY，未下载/未伪造）；daily-audit doing，无长任务激活，无可安全推进的最小改动，未改代码，定时任务保持暂停。
- `2026-12-08 15:12:51 +0800` 手动复核：P0-1 仍 todo、无 model.safetensors，就绪检查 exit=1（NOT READY，未下载/未伪造）；daily-audit doing，无长任务激活，无可安全推进的最小改动，未改代码，定时任务保持暂停。
- `2026-12-08 15:42:56 +0800` 手动复核：P0-1 仍 todo、无 model.safetensors，就绪检查 exit=1（NOT READY，未下载/未伪造）；daily-audit doing，无长任务激活，无可安全推进的最小改动，未改代码，定时任务保持暂停。
- `2026-12-08 15:43:28 +0800` 阻塞期复核：NOT READY——check_official_weights.py exit=1，权重目录缺 safetensors，P0-1 仍待办且下载脚本未执行。未下载、未构建、未改代码、未伪造；定时任务保持暂停。
- `2026-12-08 16:13:21 +0800` 手动复核：P0-1 仍 todo、无 model.safetensors，就绪检查 exit=1（NOT READY，未下载/未伪造）；daily-audit doing，无长任务激活，无可安全推进的最小改动，未改代码，定时任务保持暂停。
- `2026-12-08 16:43:21 +0800` 手动复核：P0-1 仍 todo、无 model.safetensors，就绪检查 exit=1（NOT READY，未下载/未伪造）；daily-audit doing，无长任务激活，无可安全推进的最小改动，未改代码，定时任务保持暂停。
- `2026-12-08 17:13:09 +0800` 手动复核：P0-1 仍 todo、无 model.safetensors，就绪检查 exit=1（NOT READY，未下载/未伪造）；daily-audit doing，无长任务激活，无可安全推进的最小改动，未改代码，定时任务保持暂停。

## 说明

- 🟢/🟡 表示证据新鲜度（超过 `stale_minutes` 变黄），不等于任务成功。
- 长任务（训练/评测/闭环）用 5–15 分钟唤醒；集成/适配类 30 分钟；日报 1 次/天。
- 工作站属公共环境：任何唤醒只做**只读**检查，不终止/降速他人进程，不写授权目录外的文件。
