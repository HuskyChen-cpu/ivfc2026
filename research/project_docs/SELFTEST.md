# 框架自测记录

## 本地（无需 CARLA）

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker
PYTHON=/home/husky/anaconda3/envs/ivfc2026/bin/python

$PYTHON -m unittest discover -s sdk/examples/ivfc_agent/tests -v
# 结果：Ran 20 tests ... OK

$PYTHON controller.py --agent-image myteam/model:framework-v9 \
  --agent-gpu none --agent-cpus 2 --check-only --view none
# 结果：exit=0，sdk_check passed

$PYTHON sdk/examples/ivfc_agent/tools/check_env.py --require rule
# 结果：PASS

$PYTHON sdk/examples/ivfc_agent/tools/check_env.py --require automot
# 结果：FAIL（本机无 torch / 权重，符合预期）

$PYTHON sdk/examples/ivfc_agent/tools/dataflow_report.py --selftest
# 结果：PASS

bash -n deploy-3090.sh && bash deploy-3090.sh help
# 结果：语法正确，11 个子命令可用
```

降级路径已验证：设置 `IVFC_BACKEND=automot` 但缺失权重时，工厂打印
`AutoMoT unavailable ... falling back to rule`，`reset/run_step/close` 正常。

## 真实闭环（CARLA）

全部通过 systemd 用户服务启动，关闭 OpenCode 不受影响。

### S1-0001 / framework-v3

```bash
systemctl --user start ivfc-framework-smoke.service
```

- report.status：`completed`
- 稳态速度约 6.75 m/s，最高 7.61 m/s
- 单步耗时 16–18ms，推理后端 `rule`
- `dataflow_report.py`：PASS（帧连续、10 路传感器 shape 正确、BEV 非零、控制合法、0 error）

### S9-0003 / framework-v3（发现问题）

- report.status：`completed`，但 `driving.status = task_failed`
- 场景中途 GPS 时间戳冻结，`safety` 识别 `gps_invalid` 并刹车
- 数据流报告仍为 PASS，最高速度 7.69 m/s
- 结论：需要允许有限时间的航位推算，否则传感器故障场景会永久停车

### S9-0003 / framework-v4/v5/v6（修复验证）

- v4：`IVFC_SAFETY_MAX_GPS_AGE=15`，GPS 冻结后仍以约 6.7 m/s 继续行驶，
  数据流 PASS；但到终点未停车，`driving.status = task_failed`。
- v5：增加终点减速，`report.status = failed` 仅因 240s 墙钟超时；车辆在
  距终点 1.46m 处停稳（speed=0）。
- v6：停车阈值收紧到 0.6m，车辆在距终点 0.91m 处低速稳定，未触发环境
  的成功判据（S9 为 shoulder 场景，可能还有额外判据）。数据流仍 PASS，
  无 runtime error，传感器/控制/BEV 全部合法。
- 结论：框架在传感器故障下不再硬刹，闭环数据流动稳定；S9 的任务级
  成功判据仍需针对该场景细化。

### S2-0001 / framework-v8

```bash
systemctl --user start ivfc-framework-s2.service
```

- `report.status = completed`，`driving.status = passed`
- 数据流报告：PASS（584 步、帧连续、10 路传感器合法、控制合法、0 error）
- 稳态约 6.8 m/s，终点前正常减速停车

## 总结

- 框架在 S1-0001、S2-0001 上任务级通过；S9-0003 数据流稳定且能穿越
  GPS 中断，但 shoulder 场景的任务判据尚未满足。
- 全部长测通过 systemd 用户服务运行，关闭 OpenCode 不受影响。

## 性能优化（framework-v8）

S2-0001 单步耗时对比（同一台机器、`--view none`）：

| 版本 | total mean | decode mean | bev mean | policy mean |
| --- | --- | --- | --- | --- |
| v7 | 15.56 ms | 13.51 ms | 1.23 ms | 0.47 ms |
| v8 | 8.67 ms | 6.65 ms | 1.19 ms | 0.49 ms |

主要改动：BGRA→RGB 改用 PIL 的 `BGRX` raw 解码（C 层完成通道重排），
替代 `np.ascontiguousarray(bgra[..., 2::-1])`；默认 radar alpha=0 时完全
跳过雷达 BEV 计算。

## 镜像

```
myteam/model:framework-v9   # 最新：官方范式合规 + GPS 容差 + 终点停车 + 解码优化
```
