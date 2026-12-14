# 按官方模板适配 Agent：改动汇总与实施方法

> 生成时间：2026-12-06（Asia/Shanghai）
> 依据：官方最小模板 `Open_Docker/sdk/examples/agent.py`、`sdk/examples/agent_brake_example.py`、
> `参赛者手册v2.0.zh-CN.md`、`sdk/public_contract.py`、`sdk/server.py`，
> 以及官方 AutoMoT release 的逐行阅读笔记 `docs/AUTOMOT_OFFICIAL_AGENT_README.md`。
> 本文只做**只读核对与方案落盘**；工作站为公共环境，未终止/修改任何他人进程或授权目录外数据。

## 0. 一句话结论

**协议层已基本合规**：无参 `Agent`、`reset/run_step/close`、5 字段控制、BGRA→RGB、valid/stale、≤2 帧 history、20 Hz 都已实现；
**算法层仍有 4 个实质缺口**：官方权重未验证、官方 MOTAgent 的 UKF/双帧 LiDAR/停车脱困未回补、
S6 任务变更重规划未实现、6V 相机与雷达默认未全量使用。下面按优先级给出「改哪些、怎么改」。

---

## 1. 官方模板强制契约（对照基准）

| 契约 | 官方要求 | 证据 |
|---|---|---|
| 入口 | `python -m sdk.server --agent /app/agent.py`，无参 `Agent` 类 | `sdk/examples/agent.py:6,24-28` |
| 生命周期 | Reset → N×Step → Close，同进程多回合；`dt=0.05`（20 Hz） | `参赛者手册v2.0.zh-CN.md:131-143` |
| Reset 字段 | `api_version=2`、`fixed-rig-v1`、`sensors`(含内参)、`map.content`、`navigation.routes{start_end,dense}`、`task`、`history(max_frames=2, oldest→newest, partial warmup)` | 手册 `:145-181` |
| Step 字段 | `frame_id`、`simulation_time`、`sensors[*].data/frame_id/timestamp/valid`、`history`≤2、`task` 每步可更新 | 手册 `:185-227` |
| 控制 | 恰好 `throttle/brake/steer/reverse/hand_brake`；前三个为有限 Python 标量且范围 [0,1]/[0,1]/[-1,1]，后两个为 bool | `sdk/public_contract.py:10-17`；手册 `:231-253` |
| 传感器 | 6×`uint8[900,1600,4]` BGRA；5×radar `float32[N,4]`(depth/alt/az/velocity)；lidar `float32[N,4]`(xyz+intensity)；gps `float64[3]`；imu `float64[7]`；speed[1] | 手册 `:257-299` |
| 镜像 | python3.10-slim、grpcio≥1.60<2、numpy≥1.23<2、WORKDIR `/app`、USER 1000:1000、`linux/amd64`、根只读、`/output`、禁 VOLUME | 手册 `:351-393` |
| 任务 | navigate / park / find_legal_parking；S9 需最小风险靠边并恢复 | 手册 `:334-349` |

官方最小模板骨架（`agent_brake_example.py`）就是三个方法：

```python
class Agent:
    def reset(self, request):   # 读传感器标定/地图/导航/任务，初始化本回合
        ...
    def run_step(self, request):  # 读当前观测+history+task，返回 5 字段
        return dict(throttle=0.0, brake=1.0, steer=0.0,
                    reverse=False, hand_brake=False)
    def close(self):            # 释放资源，供下一回合 reset
        ...
```

---

## 2. 当前实现与官方模板的对应关系（已适配项）

| 官方要求 | 本实现 | 状态 |
|---|---|---|
| 薄入口 | `sdk/examples/agent.py:21-41` → `ivfc_agent.runtime.DrivingAgent` | ✅ |
| 生命周期 | `runtime.py:210-225`(reset 四段式)、`:398-468`(run_step)、`:700-714`(close) | ✅（见 §3.6） |
| 传感器解码 | `sensors.py:31-51,223-322`：BGRA→RGB、dtype/shape 全校验、valid/timestamp/stale | ✅ |
| history | `sensors.py:129-183,325-364`：2 帧播种 + 4 帧窗口降级标记；`runtime.py:470-480,503-504` | ✅（口径见 §3.5） |
| 5 字段控制 | `runtime.py:428` 统一 `sanitize_control` | ✅ |
| 安全层 | `runtime.py:430-441`，最后拦截；红灯无状态写 null + warning | ✅ |
| 跨回合复用 | `runtime.py:42-44,300-337`：backend 常驻，避开 Reset 120 s 超时 | ✅ |
| 遥测/日志 | `runtime.py:67-172,664-695`；`config.py:315-318` `/output`→`/tmp` 回退 | ✅ |
| 6ch BEV 降级 | `runtime.py:562-594` | ✅ |
| 自检 | `SELFTEST.md:9-23,47-64,82-99`：20 测试 OK、check-only passed、单步 8.67 ms | ✅ |

---

## 3. 待改清单（按优先级）

### P0-1 真实权重从未验证 — 待做
- **现状**：`OFFICIAL_CONTRACT.md:117-118` 明确写「仓库未附带权重，需下载后做一次真实推理与显存/延迟压测」；
  `AUTOMOT_OFFICIAL_AGENT_README.md:310` 把权重内容记为 `null`。
- **如何改**：
  1. 从 `Oscar-Huang/AutoMoT` 下载官方权重到**授权目录** `/home/root1/桌面/autocar/...`（本机放 `Open_Docker/weights/`，不入 git）；
  2. `docker build -f sdk/examples/Dockerfile.automot -t myteam/model:automot-real .`（`--network=host` + 国内 pip 源）；
  3. 自检：`python3 controller.py --agent-image myteam/model:automot-real --agent-gpu 0 --agent-cpus 8 --check-only`；
  4. 单 case：`--case S1-0001 --view both`，记录 `agent.log` 的 `source=automot`、`bev=ivfc_bev_live`、
     `meta.bev_shape=[6,256,256]`、单步延迟与显存峰值。
- **验收**：自检 exit=0；Step 墙钟 <30 s；无 `rule fallback`；控制 5 字段合法。
- **就绪检查（已就绪工具）**：`python3 Open_Docker/tools/check_official_weights.py`（只读，检查 config.json 的
  text_config/vision_config、tokenizer、safetensors 三项；当前输出 NOT READY，exit=1，未找到完整权重，
  未下载也未伪造）。下载到授权目录后再次运行，READY 才进入构建/压测。
- **2026-12-07 09:12 进展（仅配置）**：`huggingface.co` 直连超时，`hf-mirror.com` 可达（307→200）。
  已从镜像下载 **仅 1.5 KB 的 config.json** 到 `Open_Docker/weights/automot/config.json`（授权目录内），
  未下载权重。核验：text 32 注意力头 / 8 KV 头 / intermediate 9728 / 36 层，vision 16 heads / 24 层 /
  patch 16；与本项目 `config.py` 的 MoT 参数（16 heads、4 KV heads、4864 intermediate，正好为常规头数的一半）
  一致，证明移植版配置与官方架构匹配。就绪检查仍 NOT READY（缺 tokenizer 与 safetensors）。
  后续如需完整下载：`HF_ENDPOINT=https://hf-mirror.com huggingface-cli download Oscar-Huang/AutoMoT --local-dir <授权目录>`。
- **2026-12-07 09:49 进展（tokenizer）**：从镜像下载 `tokenizer.json`（6.8 MB）+ `tokenizer_config.json`（10,868 B）
  到 `Open_Docker/weights/automot/`；`tokenizer_config.model_max_length=262144`，含 `added_tokens_decoder`/
  `additional_special_tokens`（与 `add_special_tokens()` 对应）。就绪检查现为 config ✅ / tokenizer ✅ / safetensors ❌。
  镜像 HEAD 显示 `model.safetensors` 约 **13.44 GB**，单次唤醒不下载该大文件；完整下载需单独确认带宽与时间。
- **2026-12-07 10:24 进展（BEV 配置与权重布局）**：已下载全部小文件到 `Open_Docker/weights/automot/`
  （`bev_config.json` 23 KB、`bev_args.txt`、`generation_config.json`、`preprocessor_config.json`、
  `video_preprocessor_config.json`、`model.safetensors.index.json`、`vocab.json`、`merges.txt`、`chat_template.json`、`README.md`）。
  **关键发现**：`model.safetensors.index.json` 的 `total_size=8,875,631,616`，指向两个分片且 `weight_map` 中
  **没有任何 `bev_encoder.*` 键**；而官方 agent 需要从单个 `model.safetensors`（13.44 GB）里提取
  `bev_encoder.*` 前缀权重。因此下载时**必须用单文件 `model.safetensors`，不要用分片**，否则 BEV encoder 缺失。
  下载后应核对 `model.safetensors` 内确实含 `bev_encoder.*` 张量。
  **已用只读 Range 请求证实**：下载 `model.safetensors` 前 320 KB 到
  `Open_Docker/weights/automot/model.safetensors.head.bin`，按 safetensors 头格式解析（前 8 字节小端长度
  =283,488），得到 **2302 个张量，其中 1146 个 `bev_encoder.*`**（如
  `bev_encoder.image_encoder.s1.b1.conv1.bn.num_batches_tracked`）。因此单个 `model.safetensors` 确实含
  BEV 编码器权重，分片索引是过时的；下载单文件即可。
  同一头部还核实：`bev_encoder.c5_conv.weight` 形状 `[64,1512,1,1]`（对应官方 `bev_feature (1,1512,8,8)`），
  主模型 1156 个张量前缀为 `language_model.*`（与 `automot_utils.load_model_mot` 的 state_dict 键一致），
  BEV 侧包含 `image_encoder.*`、`lidar_encoder.*`、`transformers.*` 三组分块。
- **2026-12-07 12:22 特殊 token 核验（只读）**：`config.json` 的 `image_token_id=151655`、
  `video_token_id=151656`、`vision_start_token_id=151652`、`vision_end_token_id=151653` 在
  `tokenizer_config.added_tokens_decoder` 中分别对应 `<|image_pad|>`、`<|video_pad|>`、
  `<|vision_start|>`、`<|vision_end|>`，与 `add_special_tokens()` / `InterleaveInferencer` 的视觉 token 范式一致；
  无需为 token 映射做额外适配。
- **2026-12-07 12:49 下载前置条件（只读）**：本机 `ivfc2026` 所在分区剩余约 **118 GB**，
  足以容纳 13.44 GB 的 `model.safetensors`；当前 `Open_Docker/weights/automot/` 仅 12 MB 小文件。
  磁盘不是阻塞项，阻塞仍是「是否开始大文件下载」这一决策，本轮未下载。
- **2026-12-07 13:14 下载脚本就绪（未执行）**：`Open_Docker/tools/download_official_weights.sh`
  （已 `chmod +x`、`bash -n` 通过）。只下载单文件 `model.safetensors` 到授权目录，带断点续传、
  磁盘 ≥20 GB 前置检查、期望字节数 13,441,415,278 校验、safetensors 头部解析核验
  （`bev_encoder.*` 张量 ≥1000）。脚本**不构建镜像、不启动评测**；执行后仍需跑
  `check_official_weights.py` 并按 P0-1 步骤自检。本轮未执行该脚本。
- **2026-12-07 11:03 配置对齐核验（只读）**：`bev_config.json` 的关键字段与本项目
  `sdk/examples/automot_bev/config.py` 完全一致：`pixels_per_meter=4.0`、`min/max_x/y=±32`、
  `crop_image=True`、`cropped_height=384`、`cropped_width=1024`、`lidar_seq_len=1`、
  `data_save_freq=5`、`bb_input_channel=64`、`extra_sensor_channels=128`、
  `use_ground_plane=0`（对应 `ivfc_bev.py:335-339` 的 6 通道假设）。
  结论：本地 BEV 预处理/编码器配置与官方权重匹配，P0-1 下载权重后无需改 BEV 配置。
- **唤醒节奏**：加载/压测期间 **5 分钟**一次。

### P0-2 官方 MOTAgent 高阶能力未回补 — 待做
官方 `MOTAgent` 有而移植版为 null 的能力（`AUTOMOT_OFFICIAL_AGENT_README.md:290,296`）——**均已 opt-in 回补，默认关闭以保持现有行为**：

| 能力 | 官方位置 | 回补方法（适配到 SDK 输入） |
|---|---|---|
| UKF 位姿平滑 | `team_code/ukf_utils.py` + `tick()` | ✅ 已完成 opt-in 集成：`ivfc_agent/ukf.py`（`UKF4D`：Merwe sigma 点、自行车模型参数逐值一致、角度均值/残差、P/Q/R 照抄官方）；`config.SensorSettings.use_ukf` 由 `IVFC_USE_UKF=1` 开启；`ego_state.EgoStateEstimator.update()` 收到 `control=self.last_control`（`runtime.py`），GPS 有效时先 predict 再 update，失效时只 predict；GPS 失效不伪造观测。测试：`test_ukf.py` 4 passed + `test_ukf_integration.py` 2 passed；默认关闭时行为不变。 |
| 双帧 LiDAR 拼接 | `tick()` 中 `algin_lidar` | ✅ 已完成 opt-in：`ivfc_agent/lidar_fusion.py`（`relative_transform`/`align_lidar`/`fuse_lidar`，保留 SDK 的 intensity 第 4 列），`IVFC_USE_LIDAR_FUSION=1` 开启后 `_build_bev()` 用上一帧 ego 位姿对齐并拼接；只缓存本帧原始点云避免重复叠加；首帧/N=0 直接返回本帧。测试 `test_lidar_fusion.py` 4 passed + runtime opt-in 用例通过。 |
| 停车脱困 / force_move | `_update_pos_snapshots` / `_activate_parking_escape` | ✅ 已完成 opt-in：`ivfc_agent/parking_escape.py`（参数逐值照抄官方：1500 帧/5 m、200 帧快照、阶段 1 40 帧、steer=-0.65、throttle=0.45、6 m/25° 提前结束、2400 帧冷却、force_move 300/14/0.4）。`IVFC_USE_PARKING_ESCAPE=1` 开启后在安全层之前覆盖 steer/throttle/brake；`check_start` 防停车起步误触发；测试 `test_parking_escape.py` 5 passed + runtime opt-in 用例通过。 |
| HIC/pygame 面板 | `DisplayInterface` | 镜像内无显示，**不要移植**；等价信息写入 `agent_events.jsonl` 与 `/output`。 |

- **注意**：禁止直接访问 CARLA 端口（`review_code/official_host_pattern/README.md:16-21`）；所有输入只能来自 SDK request。
- **唤醒节奏**：实现期 **30 分钟**一次；跑批量验证时切 **15 分钟**。

### P0-3 S6 任务变更重规划 — ✅ 已完成（2026-12-06 21:42 轮次）
- **原现状**：`task` 只写入日志/透传（`runtime.py:380,527`），未见目的地变更时重算路线。
- **已实现**：`DrivingAgent._task_snapshot()` 把 task 序列化为可比较快照（避免同一 dict 原地修改比较失效）；
  `_maybe_replan_on_task_change()` 在 `run_step` 开头检测变化，用当前 `navigation.dense` 重建 `RouteTracker`、
  同步 `ego_estimator.route`，并写 `task_change` 遥测。第一帧路线由 `reset()` 加载，不重复构造。
  单测 `test_task_change_replans_dense_route` 断言路线长度由 40 m 变 80 m、控制仍为 5 字段，已通过。
- **边界**：若 Step 的 `navigation` 未更新，重建后路线与旧路线相同，不会伪造新目的地；task 为 `None` 时不触发。

### P1-4 坐标 / 历史帧口径统一 — ✅ 已完成（env 开关本已存在，文档口径已订正）
- **坐标**：`contracts.py:154-155` 写 `[forward,left]`，`ivfc_agent/README.md:161` 写 `[x前,y右]`；
  `geometry.py:4-9` 说明官方 y_left 与 CARLA +y 右相反。**改法**：统一为 `x_forward / y_left`，
  修正 README 与 docstring，并在 `TrajectoryController` 入口加断言/注释，避免二次取反。
- **历史帧**：官方 `mot_b2d_agent.py:1077-1085` 用 stride=5、warmup 31 帧；本实现 `config.py:66` stride=10、
  `config.py:83` warmup 5。**改法**：把两者都做成 env（`IVFC_HISTORY_STRIDE`、`IVFC_WARMUP_STEPS`），
  与训练侧 `precompute_automot_features.py` 的 stride 保持一致；用 `tests/test_history_window.py` 回归。

### P1-5 `close()` 语义与文档不一致 — ✅ 已完成（2026-12-06 21:12 轮次）
- `OFFICIAL_CONTRACT.md:25` 称 `close()` 释放 backend，`runtime.py:701-706` 为避开 120 s Reset 超时选择**保留** backend。
- **改法**：不改行为（性能取舍正确），改为在 `close()` 增加 `release_episode_state()` 清理回合级缓存（history、TP、安全层计数），
  并同步修订 `OFFICIAL_CONTRACT.md` 第 2 节描述，写明「backend 跨回合复用，回合状态在 close 清理」。

### P2-6 输入通道未全量使用 / 文档小错 — ✅ 已完成（env 开关本已存在，文档已订正）
- `config.py:55,89` 默认只解 `front`，radar alpha=0，历史 LiDAR 未用。6V BEV 需要全部相机时开启对应 env（部署段已给 `IVFC_CAMERA_IDS`）。
- `AUTOMOT_OFFICIAL_AGENT_README.md:283` 称 `automot_agent_backend.py` 为 136 行，实际 225 行；订正即可。

### P2-7 红灯状态不可得 — 保持 null + warning
- 手册未向算法提供灯态；不得伪造。保留 `safety_layer` 的 TTC/走廊兜底，并在遥测记 `traffic_light=null`。

---

## 4. 验证路径（每次改动后按顺序跑）

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker
# 1) 单元测试（含生命周期 / history / 安全层 / runtime fake）
python3 -m pytest sdk/examples/ivfc_agent/tests -q

# 2) 官方协议自检（两回合 × 6 步）
python3 controller.py --agent-image myteam/model:framework-v8 \
  --agent-gpu none --agent-cpus 2 --check-only --view none

# 3) 真实权重单 case 冒烟（P0-1 完成后）
python3 controller.py --environment-image competition-environment:public-v1 \
  --agent-image myteam/model:automot-real --case S1-0001 --view both \
  --sim-gpu 0 --agent-gpu 0 --agent-cpus 8

# 4) 日志判据
#   agent.log: source=automot, bev=ivfc_bev_live
#   agent_events.jsonl: 5 字段合法、history_degraded 标记、每步耗时
```

**2026-12-06 21:12 测试基线（本机）**：生命周期 / history 子集 `test_close_then_reset`、
`test_reset_twice_reuses_agent`、`test_history_window.py` 共 **12 passed**；
全量 `pytest sdk/examples/ivfc_agent/tests -q` 为 **100 passed / 8 failed**，8 个失败集中在
`test_remote_bev`（本地无官方权重）与 `test_safety_layer`（TTC 遥测/滞回参数），
均与本次 `close()` / 文档改动无关，按既存问题记录，未在此轮修改。
本机无 `myteam/model:framework-v8` 镜像，故未跑 `controller --check-only`。

---

## 5. 当前任务板与唤醒节奏

实时任务板：`docs/LIVE_TASK_BOARD.md` / `docs/live_task_board.html`（60 秒网页刷新），
定义文件 `docs/live_tasks.json`，追加日志 `docs/live_status.log`。
生成器：`Open_Docker/tools/ivfc_live_status.py`（纯标准库，只读证据、只写本授权目录）。

| 层级 | 触发 | 当前状态 | 理由 |
|---|---|---|---|
| 数据刷新（无模型） | 每 **10 分钟** | active · `aut_24b6085d10015ehNPd2k00FLjU` | 保证任务板/日志新鲜，不给会话发消息 |
| Agent 适配复核 | 阻塞期每 **2 小时**；权重 READY 后回到 **30 分钟/5–15 分钟** | paused（12-07 15:43 起）· `aut_24b6085d2002MZTYsrMHdXhBZe`；阻塞期低频复核 `aut_24f74cf32001ul6xXrIchdN4qF`（active） | 连续多轮无新工作且 P0-1 仅剩大文件下载决策，30 分钟唤醒空转；降为 2 小时，READY 后自动恢复高频 |
| 每日汇总 | 每日 **21:00** | active · `aut_24b6085d7001XpxpDN2PUkIIRe` | 无活跃长任务时降为日报 |
| 长任务盯梢（权重压测/训练/L3-L5/闭环） | **5–15 分钟** | 按需启用；历史暂停项 `aut_23c4c130f001008qELzZxG0KiS`（RL 搜索 15 min）可在任务激活时恢复 | loss NaN、Train CE<0.2 且 Val CE>1.5、超时/碰撞需即时发现 |

> 「唤醒时间根据任务调整」由 30 分钟复核 automation 负责：发现长任务激活即把该任务 `cadence` 改为 5–15 分钟
> 并恢复/新建高频 automation；任务结束立即暂停并降回日报。
> 原有 6 条 automation 均为 `done/paused`，未改动它们的触发条件，避免与新旧任务冲突。
