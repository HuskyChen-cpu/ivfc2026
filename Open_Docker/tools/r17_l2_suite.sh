#!/usr/bin/env bash
# r17 L2 nine-scene suite: one L2 case per scene S1..S9, serial.
#
# Usage:
#   ADAPTER=/home/root1/.../sft_out_r17_e1_lowlr_cosine/final \
#   HEAD=/home/root1/.../sft_out_r17_e1_lowlr_cosine/final/head_params.safetensors \
#   TAG=e1 bash tools/r17_l2_suite.sh
#
# ADAPTER "-" = base official model; HEAD optional.
# Writes <OUT_ROOT>/l2_summary.{json,tsv} and per-case closed_loop_summary.json.
set -uo pipefail

WS='/home/root1/桌面/autocar/Open_Docker'
SSH_TARGET="${IVFC_WORKSTATION_SSH:-root1@192.168.50.2}"
LOCAL="${IVFC_LOCAL_ROOT:-/home/husky/IdeaProjects/ivfc2026/Open_Docker}"
SUITE="${L2_SUITE:-$LOCAL/autopilot_collect/l2_suite.tsv}"
ADAPTER="${ADAPTER:--}"
HEAD="${HEAD:-}"
TAG="${TAG:-$(basename "$(dirname "${ADAPTER%/}")")}"
STAMP="$(date +%Y%m%dT%H%M%S)"
OUT_ROOT="${OUTPUT_ROOT:-$LOCAL/autopilot_collect/closed_loop_runs/r17_l2_${TAG}_${STAMP}}"
MODEL_PORT="${IVFC_MODEL_PORT:-50052}"
ENDPOINT="${IVFC_MODEL_ENDPOINT:-http://192.168.50.2:${MODEL_PORT}/infer}"
AGENT_IMAGE="${AGENT_IMAGE:-myteam/model:remote-v4}"
WALL_TIMEOUT="${WALL_TIMEOUT:-1200}"
PREVIEW_PORT="${PREVIEW_PORT:-8769}"
ENVIRONMENT_IMAGE="${ENVIRONMENT_IMAGE:-autocar-environment:autopilot-lean-v2}"
STEP_TIMEOUT="${STEP_TIMEOUT:-120}"
SERVICE_LOG="/tmp/opencode/r17_service_${TAG}.log"
SERVICE_PID=""

log() { printf '[r17-l2] %s %s\n' "$(date '+%H:%M:%S')" "$*"; }
mkdir -p "$OUT_ROOT/logs"

ssh_q() { ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "$@"; }
health_now() { ssh_q "curl -s --max-time 3 http://127.0.0.1:${MODEL_PORT}/health" 2>/dev/null || true; }

stop_service() {
  if [ -n "${SERVICE_PID:-}" ]; then
    ssh_q "kill $SERVICE_PID 2>/dev/null || true"
    log "stopped service pid=$SERVICE_PID"
    SERVICE_PID=""
  fi
}
trap 'stop_service' EXIT INT TERM

start_service() {
  local existing
  existing="$(ssh_q "pgrep -f '[s]dk/examples/remote_model_service.py' | head -1" || true)"
  if [ -n "${existing:-}" ]; then
    log "ERROR existing model service pid=$existing; refuse to start"
    return 1
  fi
  if [ -n "$(health_now)" ]; then
    log "ERROR port ${MODEL_PORT} already has health endpoint"
    return 1
  fi
  ssh_q "cd '$WS' && : > '$SERVICE_LOG' && setsid -f bash tools/r17_service.sh '$ADAPTER' '$HEAD' '$SERVICE_LOG' >/dev/null 2>&1 < /dev/null"
  sleep 5
  SERVICE_PID="$(ssh_q "pgrep -f '[s]dk/examples/remote_model_service.py' | head -1" || true)"
  log "started service pid=${SERVICE_PID:-?} log=$SERVICE_LOG"
  local want='base'
  [ "$ADAPTER" != '-' ] && [ -n "$ADAPTER" ] && want='lora'
  [ -n "$HEAD" ] && [ "$HEAD" != '-' ] && want='heads+lora'
  local h
  for i in $(seq 1 60); do
    h="$(health_now)"
    if echo "$h" | grep -q '"ok"[[:space:]]*:[[:space:]]*true' \
       && echo "$h" | grep -q "\"weights_source\"[[:space:]]*:[[:space:]]*\"$want\""; then
      log "health ok: $h"
      return 0
    fi
    sleep 8
  done
  log "health timeout (want=$want): $h"
  ssh_q "tail -25 '$SERVICE_LOG'" || true
  return 1
}

run_cases() {
  local case scene level town
  while IFS=$'\t' read -r case scene level town; do
    [ "$case" = "case_id" ] && continue
    [ -z "${case:-}" ] && continue
    local out="$OUT_ROOT/$case"
    rm -rf "$out"
    log "CASE $case ($scene/$level/$town) start"
    env \
      OUTPUT_ROOT="$out" \
      IVFC_MODEL_ENDPOINT="$ENDPOINT" \
      IVFC_BEV_MODE=1ch \
      IVFC_SAFETY_LAYER=1 \
      IVFC_MODEL_PERIOD_STEPS=4 \
      IVFC_MODEL_TIMEOUT=60 \
      IVFC_CAMERA_IDS=front \
      IVFC_HISTORY_STRIDE=10 \
      IVFC_OFFICIAL_SPEED_LIMIT="${IVFC_OFFICIAL_SPEED_LIMIT:-1}" \
      IVFC_BEV_ENCODER_DIR=/app/automot_src/Automot/mot/modeling/bev_encoder \
      AGENT_IMAGE="$AGENT_IMAGE" \
      WALL_TIMEOUT="$WALL_TIMEOUT" \
      PREVIEW_PORT="$PREVIEW_PORT" \
      STEP_TIMEOUT="$STEP_TIMEOUT" \
      EXTRA_ARGS="--skip-check --environment-image ${ENVIRONMENT_IMAGE}" \
      bash "$LOCAL/autopilot_collect/run_closed_loop.sh" "$case" none \
      > "$OUT_ROOT/logs/${case}.log" 2>&1
    log "CASE $case done rc=$?"
  done < "$SUITE"
}

# ---- preflight --------------------------------------------------------------
[ -r "$LOCAL/autopilot_collect/run_closed_loop.sh" ] || { log "missing local run_closed_loop.sh"; exit 2; }
[ -r "$SUITE" ] || { log "missing suite tsv: $SUITE"; exit 2; }
ssh_q "test -f '$WS/tools/r17_service.sh'" || { log "missing workstation tools/r17_service.sh"; exit 2; }
if [ "$ADAPTER" != '-' ] && [ -n "$ADAPTER" ]; then
  ssh_q "test -d '$ADAPTER'" || { log "missing adapter dir: $ADAPTER"; exit 2; }
fi
if [ -n "$HEAD" ] && [ "$HEAD" != '-' ]; then
  ssh_q "test -f '$HEAD'" || { log "missing head params: $HEAD"; exit 2; }
fi
docker image inspect "$AGENT_IMAGE" >/dev/null 2>&1 || { log "missing local agent image $AGENT_IMAGE"; exit 2; }

log "TAG=$TAG adapter=$ADAPTER head=${HEAD:-none} env=$ENVIRONMENT_IMAGE"
log "suite=$SUITE output=$OUT_ROOT"
start_service || exit 1
run_cases
stop_service
python3 "$LOCAL/tools/r17_l2_parse.py" "$OUT_ROOT" "$SUITE" || exit 3
log "DONE -> $OUT_ROOT"
