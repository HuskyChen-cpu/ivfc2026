# 6ch BEV 训练与新策略（2026-12-14）

## 1. 冒烟结论（先做）

用 **官方 base 1ch 权重 + r11 6ch `bev_adapter.safetensors`** 起独立模型服务
（50053），base 加载 101.9s，但 adapter 加载失败：

```text
size mismatch for lidar_encoder.stem.conv.weight:
  checkpoint [32, 6, 3, 3]  vs  current model [32, 1, 3, 3]
FATAL: 增量权重加载失败（拒绝静默降级到 base）
```

结论（修正）：

- **训练路径**不需要 6ch full base：r11 日志显示它从官方 1ch base +
  `sft_out_r10/final` 的 **6ch BEV adapter + LoRA** 继续，训练脚本用
  `IVFCBEVEncoderAdapter` 单独构造 6ch encoder；
- 冒烟失败的真正位置是 **service loader**：`_load_bev_adapter` 把
  adapter 权重装进官方 `BEVEncoderBackbone` 时，`lidar_encoder.stem.conv`
  仍是 1ch；它的 `_patch_lidar_stem` 没有覆盖到这个嵌套 stem；
- 因此要跑 6ch，需要二选一：
  1. **修 service loader**：按训练侧方式构造/替换 6ch adapter，并 patch
     `lidar_encoder.stem.conv`（推荐，r11/r18 adapter 可直接用）；
  2. 使用 6ch merged base checkpoint（把 stem 真正改成 6ch）。
- 只开 `IVFC_BEV_MODE=6ch`/加载 adapter 而不修 loader，会重复该 mismatch。

## 2. 通道定义

`ivfc_agent/ivfc_bev.py` 的 6ch 顺序：

```text
camera_occupancy, camera_depth, camera_valid,
lidar_occupancy, radar_occupancy, radar_velocity
```

- 256×256，float32；
- 3 路相机（front/front_left/front_right；具体由 6ch 训练数据决定）
  + LiDAR occupancy + 2 路雷达；
- `bev_channel_names` 必须与训练侧完全一致，不能只按位置拼。

## 3. 数据

- 当前 r16 数据是 **1ch `lidar_occupancy`**，不能直接拿来训 6ch；
- 需要从同一批 CARLA 帧生成 6ch：
  ```bash
  python tools/precompute_automot_features.py \
    --bev-mode ivfc6ch ...
  ```
  或用 `ivfc_bev.py` 的实时 builder 离线导出；
- 覆盖 37 case / 1791 行，按 **case 级 train/val 切分**，不能按帧泄漏；
- 检查每个通道的归一化/高度过滤/雷达速度尺度，尤其是
  `camera_valid` 与 `radar_velocity` 的 0/1 语义。

## 4. 模型初始化（关键）

### A. 从上一轮 6ch adapter 继续（r11 实际路径，推荐）

- 官方 1ch base + `init_lora` 指向 `sft_out_r10/final`（含 6ch
  `bev_adapter.safetensors` + LoRA）；
- 训练脚本 `ivfc_sft.py` 用 `IVFCBEVEncoderAdapter` 单独挂载 6ch encoder，
  冻结 base 的 UE/AE/BEV 原始权重，只训练 adapter/LoRA；
- 本次 r18 pilot 就是这条路径：
  ```text
  data: sft_data/r10_mixed.jsonl
  checkpoint: 官方 AutoMoT 1ch base
  init_lora: sft_out_r11/final
  output: sft_out_r18_6ch
  bev_channels: 6, export_bev_adapter: true
  ```

### B. 用 6ch merged base

- 如果已有 6ch full checkpoint，先确认 `model.safetensors` 首层是 6ch，
  再加载 adapter；
- `best_r11` 只有 adapter + LoRA，不是 6ch full base；
  配 1ch base 时 service loader 会重现 mismatch。

### 训练启动注意事项（r18 pilot 实测）

```bash
export PYTHONPATH="$ROOT/carla_stub:$ROOT/third_party/AutoMoT-release/Automot:$ROOT/sdk/examples"
export HF_HOME=/media/.../ws_offload/hf_cache   # timm regnety_032 已缓存
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
```

- `ivfc_bev_adapter` 顶层 import `carla`，没有 `carla_stub` 会直接失败；
- `timm.create_model(regnety_032, pretrained=True)` 需要缓存，否则离线报
  `LocalEntryNotFoundError`；
- `ivfc_sft.py` 的 `load_official_bev_state` 只能用于首轮（`init_lora` 为空）；
  增量轮的 6ch adapter 必须先跳过官方 1ch BEV，否则 stem 1ch/6ch mismatch。
  该修复已落在工作站训练脚本（本地 `third_party` 被 gitignore，未入库）。

## 5. 训练配置

- r11 配方：`bev_channels=6`、`export_bev_adapter=true`、
  `bev_real_forward=true`；`train_bev_only` 或冻 base + LoRA；
- 数据：6ch 预计算 grid，batch/epoch 按 3090 24GB 调；
- 监控：val CE、L1、route；r12 的 CE 1.2077 是反例，不能只看 train loss；
- 早停/分层验证：S1/S5/S6/S7/S9 至少各留一例；
- 预算：r16 1 epoch 峰值 12.6GB；6ch 首层多 5 通道，增量很小，
  但仍要实测激活/显存。

## 6. 导出与加载

- 导出 `bev_adapter.safetensors` + `sft_args.json`（`bev_channels=6`、
  `bev_exported=true`）；
- 服务端加载必须按训练侧方式：**构造/替换 6ch adapter，并把
  `lidar_encoder.stem.conv` patch 到 6ch，再 load adapter 权重**；
  不能把 adapter state 直接 load 进 1ch `BEVEncoderBackbone`；
- 期望日志：
  ```text
  [service] bev_adapter = .../bev_adapter.safetensors
  [service] weights_source = bev_adapter   # 或 lora+bev_adapter
  ```
- 若再次出现 `stem.conv.weight [32,6,...] vs [32,1,...]`，说明 base 仍是 1ch，
  不是 adapter 的问题。

## 7. 闭环验证

- `IVFC_BEV_MODE=6ch`、`IVFC_BEV_ADAPTER_PATH=...`；
- `IVFC_CAMERA_IDS` 至少包含 6ch 训练用的 3 路相机；
- 日志确认 `bev_source=ivfc_bev_grid`，不是 `lidar_bev` fallback；
- 先跑 S1-0031 / S5-0004 / S7-0057，比较 1ch 的 route/collision/速度；
- 通过后再跑 10-case；6ch 不改变官方评分口径。

## 8. 风险

- **stem mismatch**（本次已实测）；
- 6ch 数据覆盖不足，施工/停车场景可能更差；
- channel 顺序/归一化错误会静默退化；
- 3090 显存/延迟；官方镜像 20GB 上限/上传时间；
- 当前提交镜像仍是 **1ch r16**，6ch 是独立分支，不能混入现有提交。

## 9. r18_6ch pilot 结果（2026-12-14）

```text
init_lora: sft_out_r11/final（6ch BEV adapter + LoRA）
output: sft_out_r18_6ch
epochs: 1, lr: 1e-5, train_bev_only: false, freeze_base: true
train_rows: 1166, val_rows: 206
val: ce=0.5838 l1=0.1541 loss=1.7911 route_l1=1.0532
峰值显存: 12.78 GiB
导出: LoRA 288 tensors + bev_adapter.safetensors 408M
```

注意：本轮 BEV encoder 是**冻结的 r11 6ch adapter**，实际训练的是 AE LoRA
（可训练 7.74M），不是重新训练 BEV encoder。若要训练 BEV 本身，需要
`train_bev_only`/unfreeze BEV 的第二轮配置。

## 10. r18_6ch service 冒烟（2026-12-14）

服务加载修复后通过：

```text
weights_source = lora+bev_adapter
bev_in_channels = 6
bev_dtype = bfloat16
probe --bev-grid: HTTP 200
meta.bev_shape = [6,256,256]
meta.bev_source = ivfc_bev_grid
latency = 0.196s（第二次调用，roundtrip 0.278s）
traj/route 均正常返回
```

service loader 的三个关键修正：

1. 先构造 1ch `BEVEncoderBackbone`，再 `_patch_lidar_stem` 扩到 6ch，
   最后 load 6ch `bev_adapter.safetensors`；
2. patch 后新建的 stem conv 在 CPU，必须 `.to(device=runtime.device,
   dtype=target_dtype)`；dtype 取 `runtime.bev_encoder` 现有参数（bf16）；
3. `remote_model_probe.py --bev-grid` 会校验响应的 `meta.bev_shape` 和
   `meta.weights_source`，避免只看 HTTP 200。

agent 侧重建镜像（当前 6ch 代码）：

```bash
docker build --network=host \
  -f Open_Docker/sdk/examples/Dockerfile.remote \
  -t myteam/model:remote-v4-6ch-r18 .
```

注意：6ch 实时构造需要 6V + 5R + 1L；任一缺失时 agent 会回退
`lidar_bev`，而 6ch 服务不能消费 1ch 输入，闭环会报错——正式跑 case 前
必须先确认 agent 日志 `bev_source=ivfc_bev_live`。

## 11. 闭环网络（工作站 IP 变化时）

工作站 LAN IP 可能是 `192.168.110.144`，而本机旧配置仍指向
`192.168.50.2`；此时 agent 会 fallback 到 rule，模型服务 `calls=0`。
用 SSH 本地转发把工作站的 50053 映射到本机：

```bash
setsid -f ssh -F tools/ssh_config \
  -o BatchMode=yes -o ExitOnForwardFailure=yes \
  -N -L 0.0.0.0:50053:127.0.0.1:50053 ws-remote

curl -s http://192.168.69.189:50053/health
```

agent 端用本机 LAN IP（不是 127.0.0.1，容器里访问不到宿主 loopback）：

```bash
IVFC_MODEL_ENDPOINT=http://192.168.69.189:50053/infer
```

自检：`agent_events.jsonl` 最后一个 step 的 telemetry 应出现
`source=automot`、`bev_source=ivfc_bev_live`、`fallback_calls=0`；
服务日志应出现 `infer frame=... bev_shape=[6, 256, 256]`。

## 12. 6ch 闭环实测结论（2026-12-14）

链路已打通，但策略不可用：

| 配置 | case | 时长 | 里程 | 速度 | 结果 |
|---|---|---|---:|---:|---:|
| r18 6ch | S1-0031 | 10 min | 10.1 m | ~0.4 m/s | 远未完成 |
| r11 6ch | S1-0031 | 8 min | 6.4 m | ~0.3 m/s | 远未完成 |
| r11 6ch | S7-0057 | 5 min | 4.2 m | ~0.2 m/s | 远未完成 |

共同点：

- `source=automot`、`bev_source=ivfc_bev_live`、`fallback_calls=0`；
- `infer` 正常返回，latency 0.2–0.4s；
- 6ch grid 在线构造成功（`ivfc_bev` 非零率 ~0.5，与训练样本
  `bev_grid` 的通道统计一致）；
- 速度长期 0.2–0.9 m/s，模型决策常为 `slow/accelerate`，控制器目标速度
  被轨迹首点拉低；不是安全层 `applied=true` 导致的急刹。

结论：

1. **service/agent 6ch 集成完成**，可复现 `lora+bev_adapter` + live grid；
2. **r11/r18 6ch 策略在当前 L2 起点（施工/障碍附近）过于保守**，不能直接
   替代 1ch r16 提交；
3. 下一步要么补高速/施工数据重新训练，要么在 6ch 策略稳定前继续使用
   1ch r16；不要为了“6ch”牺牲已提交的通过率；
4. 远程链路（Cloudflare SSH）每次 6ch 请求约 2.5 MB，必须把
   `IVFC_MODEL_PERIOD_STEPS` 放宽到 10–20，否则仿真只有 0.02× 实时。

## 13. 数据路径事故与 r19 修复（2026-12-14）

r18 训练日志里的关键警告：

```text
WARN 样本 0 的 bev_ref 为空或文件不存在:
  .../tmp/datasets/precomputed/high_quality/...pt
WARN BEV 真实前向无有效样本，使用全零 bev_encoder_feature 占位
```

核查 `sft_data/r10_mixed.jsonl`：

```text
rows = 1372
missing bev_feature = 1372（原路径全部失效）
symlink 到 .../ws_collect/ws_offload/data/precomputed 后仍缺 1286
≈ 94% 行是零 BEV，r18 实际没有学到 6ch 前端
```

可用的 6ch 特征在：

```text
.../datasets/ws_collect/runs/ws-expand/features/<NNN_case>/*.pt
```

每帧 `bev_grid` 为 `(6,256,256)`，帧号与 `source_frame` 对齐。
从 `sft_data/r13_mixed.jsonl` 过滤存在文件的行，得到：

```text
r19_6ch_valid.jsonl: 3259 行 / 36 case
train_rows=2995, val_rows=264
```

r19 配置：LoRA 从 r16 1ch（强策略）、BEV adapter 从 r11 6ch、
heads 从 r16 `head_params.safetensors`；训练 LoRA + heads，冻结 BEV。
新增 `--init-heads` 支持（16 个 head 张量，独立 head_lr）。

结论：**以后 6ch 训练必须先跑 `bev_ref` 存在性检查**；
`r10_mixed.jsonl` 不能再直接用于 6ch。

## 14. r19 混合训练结果（2026-12-14）

```text
data: r19_6ch_valid.jsonl（3259 行 / 36 case）
init: r16 LoRA + r16 heads + r11 6ch BEV adapter
train: 1 epoch, lr 5e-6, head_lr 5e-6
train_rows=2995, val_rows=264
val: ce=3.3820 l1=0.4184 route_l1=2.8073
test_train: ce=1.67, l1=0.34, route_l1=3.2
导出: LoRA 288 + BEV adapter 1146 + heads 16
```

合成 `/infer`（speed=5 m/s）输出 `traj[0]=1.94m`（约 3.9 m/s），
decision=`accelerate`，说明模型不是不会快，而是**闭环低速吸引子**：

- 从 0 起步，模型看到 speed≈0.3，轨迹首点 <0.4 m/s；
- 控制器按轨迹目标速度制动，车一直起不来；
- S7 5 分钟仅 6.7m，速度 0.3–0.95 m/s；r18/r11 同样现象。

试点修正：新增 `IVFC_MIN_TARGET_SPEED`（默认 0，关闭）。当模型轨迹
速度在 0.10–0.40 m/s（低速但非停车）时，把目标速度抬到下限（试 2.5）；
真停车 traj≈0 不覆盖，停止线仍能刹停。已加单测，agent 163→164 passed。

## 15. r19 闭环诊断：不是 BEV，是跟车/避障（2026-12-14）

r19 + r16 heads + r11 6ch adapter，S7-0057：

```text
bev_source=ivfc_bev_live, source=automot, fallback_calls=0
模型 traj 首点约 2.3m / 0.5s → traj_speed_est ≈ 4.6 m/s
controller throttle=0.75，但实际 speed 0.3↔0.7 循环
```

逐帧安全层：

```text
obstacle_distance 2.4–3.9m, obstacle_lateral_m ≈ 0.0–0.65
reasons=['emergency_brake'] 每约 5 帧触发一次
speed: 0.33 → 0.70 → 0.46（急刹）→ 0.35 → 0.52 → 0.63 → 急刹
```

同时核对训练/在线 6ch BEV：

```text
训练 .pt 通道 nonzero: 0.979,0.979,0.979,0.019,0.004,0.004
在线 ivfc_bev: 总体 nonzero ≈ 0.497
通道名/顺序完全一致
```

结论：

1. **6ch 输入和 adapter 没问题**；模型也不是不会加速；
2. 失败点是 **6ch 策略不保持跟车间距/不绕行**：模型预测 4.6 m/s，
   但前方 2.5m 有 lateral≈0 的动态障碍，安全层周期性急刹；
3. `IVFC_MIN_TARGET_SPEED=2.5` 和 `IVFC_STEER_ROUTE_MODE=global`
   都不能解决，因为横向偏移仍≈0.01，且安全层在 2.5m 直接刹停；
4. 下一步若继续 6ch，需要 **前向 gap 自适应巡航（ACC）** +
   更早的横向绕行/跟车数据；不是再加一轮普通 SFT 能解决；
5. 当前不建议用 6ch 替换 1ch r16 提交。

## 16. r19 6ch S7-0057 完整通过（2026-12-14 20:00）

配置（r19 服务 + 6ch agent 镜像 `remote-v4-6ch-r19`）：

```text
IVFC_BEV_MODE=6ch
IVFC_MIN_TARGET_SPEED=3.0
IVFC_STEER_ROUTE_MODE=global
IVFC_SAFETY_LAYER=1
IVFC_EMERGENCY_BRAKE_DISTANCE=1.0
IVFC_FRONT_OBSTACLE_DISTANCE=1.0
IVFC_FRONT_CORRIDOR_HALF_WIDTH=0.4
IVFC_MODEL_PERIOD_STEPS=20
```

结果：

```text
driving.status = passed
steps = 896
sim time = 51.0s
route = 62.4m
speed = 1.47 m/s
model_calls = 45
fallback_calls = 0
bev_source = ivfc_bev_live
weights_source = heads+lora+bev_adapter
safety interventions = 198
agent/environment OOMKilled = false
controller rc = 0
```

说明：

- 之前 2.5m emergency 阈值会让车在动态障碍前每 5 帧急刹一次；
  收到 1.0m + 3.0 m/s 下限后，S7 能连续走完；
- 安全层仍有 198 次介入，但不再是 2.5m 死锁；
- 这是 6ch 分支首次完整 L2 passed，但**还不能直接替换 1ch r16 提交**，
  需要继续 S1/S5 和完整 10-case。

## 17. r19 6ch S1-0031 完整通过（2026-12-14 20:20）

```text
driving.status = passed
report level = L1   # 注意：S1-0031 是 L1，不是 L2
steps = 1529
sim time = 81.3s
route = 107.5m
speed = 2.11 m/s
model_calls = 77
fallback_calls = 0
bev_source = ivfc_bev_live
weights_source = heads+lora+bev_adapter
safety interventions = 346
OOMKilled = false
controller rc = 0
```

配置同 S7：

```text
IVFC_MIN_TARGET_SPEED=3.0
IVFC_STEER_ROUTE_MODE=global
IVFC_EMERGENCY_BRAKE_DISTANCE=1.0
IVFC_FRONT_OBSTACLE_DISTANCE=1.0
IVFC_FRONT_CORRIDOR_HALF_WIDTH=0.4
IVFC_MODEL_PERIOD_STEPS=20
```

结论：6ch r19 在 L1 S1 和 L2 S7 都能完整通过；下一步需要跑
**L2 S1-0032** 和 S5/10-case，不能拿 S1-0031（L1）代替 L2 验收。

## 18. r20 6ch L2 S1-0032 完整结果（2026-12-14 21:50）

```text
driving.status = task_failed
level = L2
steps = 1555
sim time = 82.5s
route = 107.4m (RouteCompletion=100)
speed = 1.45 m/s
model_calls = 78
fallback_calls = 0
safety = 337
OOMKilled = false
controller rc = 0
```

Criteria：

```text
RouteCompletionTest = 100  success
OutsideRouteLanesTest = 0  success
RunningRedLightTest = 0    success
RunningStopTest = 0        success
MinSpeedTest = 100         success
InRouteTest = 0            success
AgentBlockedTest = 0       success
CollisionTest = 1          FAIL
S1BatchInteractionOutcome = 2.37 FAIL
Duration = 77.75 vs 43     FAIL
```

S1 interaction：

```text
minimum_center_distance_m = 2.3697
ego_reached_conflict = true
ego_cleared_conflict = true
opponent_full_stop = true
actual_opponent_minus_ego_arrival_s = 4.5
level_contract_passed = false
```

结论：1.0m margin + 3.0 m/s 下限解决了 42m 死锁并走完全程，但代价是
S1 左转对手场景 1 次碰撞 + Duration 超时。6ch r20 仍不能作为 L2
S1 的通过方案；下一步应做路口让行/交互，而不是继续压安全 margin。

## 19. r20 6ch L2 S5-0004 与 3-case 总结（2026-12-14 22:20）

S5-0004 完整跑完，但为 infrastructure_error：

```text
level = L2
steps = 2899
sim time = 155.7s
route_s = 34.7m
speed = 0.01 m/s
safety = 1920
model_calls = 145
fallback_calls = 0
evaluator: Current-frame sensors missing: 3078
watchdog: Timeout of 181.0s
CARLA: TimeoutException 180000ms
agent/environment OOMKilled = false
```

最后 5 帧障碍距离 **0.00–0.03m**，lateral≈-0.28m：车已顶到施工桶阵，
随后传感器帧缺失，evaluator -6。说明 6ch 仍然没有临时车道/绕障能力，
1.0m margin 只让它更靠近桶阵，不能通过。

### 6ch r20 3-case 结果

| case | level | 结果 | 关键指标 |
|---|---|---|---|
| S1-0031 | L1 | passed | 107.5m, 2.11 m/s, safety 346 |
| S7-0057 | L2 | **passed** | 62.4m, 1.47 m/s, safety 198 |
| S1-0032 | L2 | task_failed | route 100%, collision 1, batch 2.37, duration 77.75>43 |
| S5-0004 | L2 | infrastructure_error | 34.7m 桶阵卡死，sensors missing 3078 |

结论：

1. **6ch r20 已能完整跑完 S7 L2 和 S1 L1**，不再是“永远 0.3 m/s”；
2. **S1 L2 仍失败**：左转对手侧向碰撞 + 速度太慢 Duration 超时；
3. **S5 L2 仍失败**：施工桶阵/临时车道能力缺失，最后顶到 0m；
4. **不能替换已提交的 1ch r16**；6ch 继续作为研究分支；
5. 完整 6V 数据只到 38 case / 3665 行；194 case 场景列表需要重新采集，
   不能从现有目录恢复原始 6 路相机。

## 20. 动态 AEB 调参后 S1 + S7 L2 均通过（2026-12-15）

配置（r20 服务 + 旧 agent 镜像 `remote-v4-6ch-r19`）：

```text
IVFC_DYNAMIC_CLOSING_MIN=4.5
IVFC_DYNAMIC_AEB_DISTANCE=10.0
IVFC_MIN_TARGET_SPEED=3.5
IVFC_STEER_ROUTE_MODE=global
IVFC_EMERGENCY_BRAKE_DISTANCE=1.0
IVFC_FRONT_OBSTACLE_DISTANCE=1.0
IVFC_FRONT_CORRIDOR_HALF_WIDTH=0.4
IVFC_MODEL_PERIOD_STEPS=20
```

S1-0032（L2）：

```text
status = passed
steps = 527, sim = 31.5s, route = 107.7m (100%)
speed = 4.48 m/s
CollisionTest = 0
S1BatchInteractionOutcome = 3.834
minimum_center_distance = 3.833m
ego_stopped = false
opponent_full_stop = false
arrival_gap = 3.65s
Duration = 26.35s / 43s
safety = 95
OOMKilled = false
```

S7-0057（L2）：

```text
status = passed
steps = 349, sim = 24.1s, route = 62.3m
speed = 3.46 m/s
safety = 78
OOMKilled = false
```

原因确认：旧 agent 的雷达动静分类把静止回波误判 dynamic，导致 337 次
`aeb_brake` 锁速在 ~2 m/s；调高 threshold 只是临时缓解。

根因修复（新镜像 `myteam/model:remote-v4-6ch-auditfix`）：

- 雷达径向速度扣自车静止分量后再判 dynamic；
- LiDAR 更近时保留同一目标雷达 closing；
- dynamic TTC 使用 closing，而不是 `max(speed, closing)`；
- controller 刹车时 throttle 立即归零、deadband 超速不再给油；
- policy 单次异常不再永久切 rule；emergency 零轨迹刹停；
- tests: 165 passed，ruff 通过。

下一步：用新镜像在默认 `dynamic_closing_min=2.0` 下回归 S1-0032/S7，
确认不依赖临时环境变量。
