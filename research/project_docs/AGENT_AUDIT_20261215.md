# IVFC Agent 代码审计（2026-12-15）

范围：`sdk/examples/ivfc_agent/` + `sdk/examples/remote_model_service.py`。
只读审计，CPU-only；`ruff` 通过，`pytest` 164 passed。

## 与 r20 S1-0032 低速直接相关

r20 S1-0032（旧配置）：

```text
1555 steps, mean speed 1.398 m/s, max 2.55 m/s
337 次 safety 介入全部是 aeb_brake（2.41–19.49m）
介入帧 closing/ego_speed 中位数 1.07，obstacle_points 多为 1–5
```

根因是两个 bug 叠加，不只是阈值保守：

1. 雷达把 `|radial_velocity| >= 0.3` 的点判为 dynamic；静止地面/护栏/路侧目标
   在自车前进时径向速度天然为 `-ego_speed`，被误判 dynamic，closing≈ego_speed。
2. `aeb_brake` 只要求 `closing > dynamic_closing_min && distance <= 20 && ttc >= 0`，
   没有 TTC/制动距离/横向碰撞约束；车速一超过阈值就周期性全刹。

临时验证：`IVFC_DYNAMIC_CLOSING_MIN=4.5`、`IVFC_DYNAMIC_AEB_DISTANCE=10`、
`IVFC_MIN_TARGET_SPEED=3.5` 后，S1-0032 L2 完整通过（527 steps，
route 100%，collision 0，batch 3.834，duration 26.35s，safety 95）。

## 确定 Bugs（按影响排序）

| # | 位置 | 问题 | 影响 |
|---:|---|---|---|
| 1 | `safety_layer.py:708-761,459-468` | 雷达静态目标误判 dynamic；AEB 无 TTC 约束 | 速度被锁在 ~2 m/s（r20 S1 337 次 AEB） |
| 2 | `safety_layer.py:745-766` | LiDAR 更近时清零雷达 closing；LiDAR 动态目标 closing=0 时 TTC/AEB 全失效 | 真实动态车辆可能漏刹 |
| 3 | `safety_layer.py:763-766` | TTC 用 `max(speed, closing)` | dynamic 相对速度 TTC 物理错误 |
| 4 | `safety_layer.py:873-881,510-526` | hard override 强制 `steer=0`；already_braking 跳过全部 override（含 gps/prediction_stale） | 转弯 AEB 回正；刹车时可能仍带 throttle |
| 5 | `controller.py:275-295,370-385,418-463` | 目标速度 0.4 m/s 处从低速跳到 6.0；`brake_speed` 字段不存在；`brake_target>0` 时油门未归零；deadband 超速仍给油 | 减速意图丢失、低速蠕行、油门+刹车同时非零 |
| 6 | `policy.py:222-255` | 单次异常就 `close()` 并永久替换为 RuleBackend | 网络抖动一次后整局静默降级 rule |
| 7 | `policy.py:257-270` + `controller.py:279-293` | emergency 轨迹 `0.5..3.0m` 隐含 1 m/s，控制器目标跳 6.0 | emergency fallback 实际给油 |
| 8 | `remote_model_service.py:68,541` / `policy.py:150-152` | 服务用 AutomotBackend，meta 无 target_speed/traj_speed/direct_control | 遥测 target_speed/traj_speed 恒 0；控制链与 README 不一致 |
| 9 | `runtime.py:853-885` / `config.py:244-249` | 6ch 失败回退到 1ch lidar_bev 但服务端是 6ch adapter；6ch 模式不自动补 6 相机 | 构建失败一次即 HTTP 500 / 全零 |
| 10 | `lidar_fusion.py:40-53` | 旋转+平移对齐公式写成 `R^T(p - t)` | 开启两帧融合时点云错位 |
| 11 | `ivfc_camera_bev.py:102-124` | Mapping 内参先 `np.asarray` 抛 TypeError；缺 cx/cy 默认 0 | dict 标定直接失败 |
| 12 | `runtime.py:585-598` | 前雷达用 `'front' in id` 子串匹配，可能选中侧前雷达 | 安全层用错雷达/偏移 |
| 13 | `safety_layer.py:288` | 环境变量拼写 `IVFC_CORRIDER_MIN_SPEED` | 独立 SafetyLayer 配置无效 |
| 14 | `config.py:181,199` vs `safety_layer.py:143-144` | SafetySettings 默认 2.5/5.0，SafetyLayer 默认 2.0/2.5 | 两套默认不一致 |
| 15 | `safety_layer.py:886-916` | `fixed_corridor_distance` 未减 2.465m 保险杠偏移 | 仅 trace 诊断偏早 |
| 16 | `host.py:180-217` | 还有 `MAX_SPEED/TARGET_SPEED/MAX_THROTTLE/TTC_*` 等 env 未透传 | 通过 host 启动时调参无效 |
| 17 | `policy.py:141-146` | NaN age 改写 1e9 后仍标 `prediction_valid=True`；fallback_calls 滞后 | 遥测错误 |
| 18 | `remote_model_service.py:291-323` | video backbone 的 lidar_seq_len 未按 6ch 调整（当前 regnety_032 不受影响） | 换 video 权重可能 mismatch |

## 修复顺序建议

1. 安全层：雷达动静分类扣自车径向分量；AEB 加 TTC/横向碰撞约束；保留 LiDAR 更近时的
   radar closing；修复 dynamic TTC 相对速度；hard brake 保留 steer 或仅低速回正。
2. controller：统一连续目标速度、修 stop_speed/油门刹车互斥/deadband、接入
   remaining_distance 终点停车。
3. policy：单次异常只用临时 rule 结果，连续失败才永久切换；emergency 输出全 0。
4. 6ch：通道硬校验、6ch 模式自动 6 相机、失败不要伪装 1ch。
5. 其余几何/配置/透传修复并补回归测试。

## 已确认的临时缓解

```text
IVFC_DYNAMIC_CLOSING_MIN=4.5
IVFC_DYNAMIC_AEB_DISTANCE=10.0
IVFC_MIN_TARGET_SPEED=3.5
```

S1-0032 L2 通过，但根因仍在，需修完代码后再回归 S1/S7。
