# S2 扩展采集暂停状态（给 r11 让 GPU）

- 暂停时间：2026-12-01T12:39:32+08:00
- 采集服务：`ivfc-s2-collect.service` = stopped (oneshot Result=failed)
- supervisor：已停止（不会自动重启采集）
- `ivfc-keepawake.service` = active
- 本地 GPU：已释放（约 0.9 GiB / 21%）
- 已有数据未删除：run/expert/features 全部保留

## 进度
- 最后完成 idx：**5**（对应 `005_S2-0012`）
- 已记录 case：5 / 135
- passed：**3**（001 S2-0002, 002 S2-0003, 003 S2-0004）
- failed：**2**（004 S2-0011 stalled, 005 S2-0012 stalled）
- passed 帧数：2248；features 目录：3 个，约 1.3G
- 磁盘可用：约 387G

## 失败原因
两个失败都是同一系统性现象：Town03 `site_03_town03_road67_egop3...` 路线终点前
0.77m 处遇到红灯（light id 78, state=Red），车辆停在原地，
`remote_agent._check_stall` 在到达判定后 `IVFC_COLLECT_END_STALL_S=8s` 触发
`arrived_not_terminated`。该 site 的 L1–L5（idx 4–8）可能都受影响。

## 恢复方法（父会话发 resume 指令后）
```bash
# RESUME_FROM 已写入 drop-in = 6
systemctl --user start --no-block ivfc-s2-collect.service
# 如需重新启用自动续跑 supervisor：
systemd-run --user --unit=ivfc-s2-supervisor --collect \
  /bin/bash /home/husky/IdeaProjects/ivfc2026/Open_Docker/autopilot_collect/s2_supervisor.sh
```
恢复时脚本会自动把 `006_S2-0013` 等未完成目录改名为 `*.partial-<ts>` 后重跑该 case。

## 本次已做的低风险改动
- `collect_high_quality.sh`：支持 RESUME_FROM>1 复用 OUT_ROOT、追加日志/结果、移走未完成目录。
- `ivfc-s2-collect.service`：`IVFC_RAW_COMPRESS_WORKERS` 8 -> 16（已 daemon-reload）。
- 新增 `autopilot_collect/s2_supervisor.sh`（自动续跑，当前已停）。
- 未改官方镜像/场景/SDK；未删除任何已完成数据。

## 待评估（恢复前可决定）
- 若 site_03 一类红灯等待是真实可通行（灯会变绿），可把
  `IVFC_COLLECT_END_STALL_S` 从 8 提到 ~90，让到达点的合法红灯等待不被误判，
  无需重建镜像（纯环境变量）。恢复后先跑 1–2 个 site_03 case 验证。
