# S2 采集监控记录（2026-12-01 下午）

## 当前状态（13:12）
- `ivfc-s2-collect.service`：运行中，`[005/135] S2-0012`，RESUME_FROM=4
- `ivfc-s2-supervisor.service`：active（崩溃自动断点续跑）
- `ivfc-keepawake.service`：active
- 镜像 `autocar-environment:autopilot-pp-v1` = `sha256:5be9daf1...`（含红灯/终点修复，workers=16 已写进镜像 ENV）
- 磁盘可用约 354G

## 已通过（保留，不重跑）
- 001 S2-0002 passed（742 帧）
- 002 S2-0003 passed（742 帧）
- 003 S2-0004 passed（764 帧）
- 合计 passed 帧 2248，features 3 个

## site_03（idx 4–8，S2-0011..0015）问题结论
反复复现并已定位到两层：
1. **8s 红灯误杀（已修复并验证）**：终点前 0.77m 等红灯，灯变绿那一帧 hazard.light 消失导致阈值回落 8s → 误杀。
   修复：arrival 期间出现过 light 就沿用 `_stall_light_s`(90s)（sticky），并在镜像里设 `IVFC_COLLECT_END_STALL_S=15` 防止无灯到达拖到 300s 墙钟。
2. **更深层：light 78 是常红**（95s Red→100s 丢灯偷跑 0.48m→110s 又 Red），且**位于路线终点之外**（终点 remaining≈0.3–0.8m，灯在 4.7m 外）。
   修复：`_hazard_speed_cap` 忽略 `dist > route_remaining+1.0` 的红灯（目的地在灯之前，不闯灯）。
   但 ego 到达自身路线终点后停住（距环境路线终点约 1.8m），官方 `S2BatchMergeInteraction` 场景仍未结束
   （它要等 NPC 行为跑完/route_goal_s；ego 停在终点/常红灯附近导致场景不 terminate）。
   因此 site_03 仍会 `arrived_not_terminated` 失败（不是 8s 误杀）。

## 关键教训
- 宿主 `Environment=` 里的 `IVFC_*` **不会进环境容器**（`sdk/host.py` docker create 只透传固定 -e）。
  必须改 `remote_agent.py` 或写进派生镜像 `Dockerfile.pp` 的 ENV。
- 已在 `Dockerfile.pp` 写 `IVFC_RAW_COMPRESS_WORKERS=16`、`IVFC_COLLECT_END_STALL_S=15`。

## 续跑
- 脚本支持 RESUME_FROM>1：保留 results/日志，未完成目录改名 `*.partial-*` 后重跑。
- 统计需按 idx 去重（同一 idx 可能有多条重跑记录），supervisor 已按此统计。
- 最终统计用：`awk` 按 idx 保留最后一行。
