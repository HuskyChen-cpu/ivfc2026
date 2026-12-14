#!/usr/bin/env bash
# =============================================================================
# run_r6_verify.sh —— r6 batch1 闭环验证编排（6 个 run，串行；结果独立目录）
#   带安全层 / 关安全层 × S1-0001（直道）、S1-0093（左转）、S2-0051（加塞）
#   每个 run 输出到 closed_loop_runs/r6_verify_<safety|nosafety>_<case>/
#   长任务用后台 + 日志；不动他人进程/镜像/协议。
# =============================================================================
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOG_DIR="/tmp/opencode/r6_verify"
mkdir -p "$LOG_DIR"
CASES="${IVFC_R6_CASES:-S1-0001 S1-0093 S2-0051}"

log() { printf '[r6-verify] %s %s\n' "$(date +%H:%M:%S)" "$*"; }

for SAFETY in 1 0; do
  if [[ "$SAFETY" == "1" ]]; then LABEL=safety; else LABEL=nosafety; fi
  for CASE in $CASES; do
    NAME="r6_verify_${LABEL}_${CASE}"
    OUT="$HERE/closed_loop_runs/$NAME"
    LOG="$LOG_DIR/$NAME.log"
    log "START $NAME (IVFC_SAFETY_LAYER=$SAFETY) -> $LOG"
    OUTPUT_ROOT="$OUT" \
    IVFC_SAFETY_LAYER="$SAFETY" \
    WALL_TIMEOUT="${WALL_TIMEOUT:-600}" \
      bash "$HERE/run_closed_loop.sh" "$CASE" none >"$LOG" 2>&1
    RC=$?
    log "DONE  $NAME rc=$RC"
    printf '%s %s\n' "$NAME" "$RC" >> "$LOG_DIR/results.txt"
  done
done
log '全部 6 个闭环 run 结束'
