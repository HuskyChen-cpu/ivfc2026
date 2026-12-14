#!/usr/bin/env bash
# 远程查看工作站日志，避免把大日志/录像拉回本地。
# 用法：
#   ./tools/ws_logs.sh list
#   ./tools/ws_logs.sh tail /tmp/opencode/xxx.log 200
#   ./tools/ws_logs.sh grep 'error|timeout' /tmp/opencode/xxx.log
#   ./tools/ws_logs.sh summary /path/closed_loop_summary.json
#   ./tools/ws_logs.sh rotate            # 只列出 7 天前日志
#   ./tools/ws_logs.sh rotate --apply    # gzip 14 天前日志（保留文件）
set -euo pipefail

ROOT=/home/husky/IdeaProjects/ivfc2026
WS=/home/root1/桌面/autocar/Open_Docker
SSH=(ssh -F "$ROOT/tools/ssh_config" -o BatchMode=yes ws-remote)
CMD=${1:-list}
shift || true

case "$CMD" in
  list)
    "${SSH[@]}" "find '$WS' '/tmp/opencode' -maxdepth 5 -type f -name '*.log' \
      -printf '%TY-%Tm-%Td %TH:%TM %10s %p\n' 2>/dev/null | sort | tail -50"
    ;;
  tail)
    FILE=${1:?usage: tail <file> [n]}
    N=${2:-120}
    "${SSH[@]}" "tail -n $N '$FILE'"
    ;;
  grep)
    PAT=${1:?usage: grep <pattern> <file>}
    FILE=${2:?usage: grep <pattern> <file>}
    "${SSH[@]}" "grep -n -m 80 -E '$PAT' '$FILE' || true"
    ;;
  summary)
    FILE=${1:?usage: summary <closed_loop_summary.json>}
    "${SSH[@]}" "python3 - '$FILE'" <<'PY'
import json, sys, os
p = sys.argv[1]
try:
    d = json.load(open(p))
except Exception as e:
    print('read_error', p, e); raise SystemExit(0)
keys = ('case_id','driving_status','route_completion','collision',
        'safety_layer_interventions','steps','wall_time_s','failed_criteria','reason')
print(os.path.basename(os.path.dirname(p)), {k: d.get(k) for k in keys})
for r in (d.get('runs') or [])[:20]:
    print(' ', r.get('case_id'), r.get('driving_status'),
          'pass=', r.get('passed'), 'route=', r.get('route_completion'),
          'coll=', r.get('collision'), 'safety=', r.get('safety_interventions'),
          'wall=', r.get('wall_time_s'))
PY
    ;;
  rotate)
    if [ "${1:-}" = "--apply" ]; then
      echo "gzip logs older than 14 days (kept as .gz)"
      "${SSH[@]}" "find '$WS/autopilot_collect/closed_loop_runs' '/tmp/opencode' \
        -type f -name '*.log' -mtime +14 -print -exec gzip -f {} \; 2>/dev/null | tail -20"
    else
      echo "dry-run: logs older than 7 days"
      "${SSH[@]}" "find '$WS/autopilot_collect/closed_loop_runs' '/tmp/opencode' \
        -type f -name '*.log' -mtime +7 \
        -printf '%TY-%Tm-%Td %10s %p\n' 2>/dev/null | sort | tail -50"
    fi
    ;;
  *)
    echo "usage: $0 {list|tail|grep|summary|rotate}" >&2
    exit 2
    ;;
esac
