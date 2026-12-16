#!/usr/bin/env bash
# r21 6ch auditfix 10-case L2 suite (serial, 3600s/case).
# Long-running task: waits for any current controller/container to finish,
# starts the r20 service + SSH tunnel, runs l2_suite.tsv serially, then parses.
set -uo pipefail
export TUNNEL_EDGE_IP_VERSION=4

LOCAL="${IVFC_LOCAL_ROOT:-/home/husky/IdeaProjects/ivfc2026/Open_Docker}"
WS="${IVFC_WORKSTATION_ROOT:-/home/root1/桌面/autocar/Open_Docker}"
SSH_CONFIG="${IVFC_SSH_CONFIG:-$LOCAL/../tools/ssh_config}"
SSH_TARGET="${IVFC_WORKSTATION_SSH:-ws-remote}"
SUITE="${L2_SUITE:-$LOCAL/autopilot_collect/l2_suite.tsv}"
AGENT_IMAGE="${AGENT_IMAGE:-myteam/model:remote-v4-6ch-r21}"
MODEL_PORT="${IVFC_MODEL_PORT:-50053}"
WALL_TIMEOUT="${WALL_TIMEOUT:-3600}"
STEP_TIMEOUT="${STEP_TIMEOUT:-180}"
STAMP="$(date +%Y%m%dT%H%M%S)"
DATA_ROOT="${IVFC_DATA_ROOT:-$(cd "$LOCAL/../.." && pwd)/ivfc2026_data}"
OUT_ROOT="${OUTPUT_ROOT:-$DATA_ROOT/runs/closed_loop_runs/r21_6ch_10case_${STAMP}}"
LOG_DIR="/tmp/opencode"
SERVICE_LOG="$LOG_DIR/r21_6ch_service_10case.log"
TUNNEL_LOG="$LOG_DIR/r21_6ch_tunnel_10case.log"
DRIVER_LOG="$LOG_DIR/r21_6ch_10case_driver.log"
LOCK="$LOCAL/autopilot_collect/.r21_6ch_10case.lock"
TUNNEL_PID_FILE="$LOG_DIR/r21_6ch_tunnel.pid"
TUNNEL_HOST="${IVFC_TUNNEL_HOST:-$(hostname -I 2>/dev/null | awk '{print $1}')}"
ENDPOINT="http://${TUNNEL_HOST}:${MODEL_PORT}/infer"
HEALTH="http://127.0.0.1:${MODEL_PORT}/health"

mkdir -p "$OUT_ROOT/logs" "$LOG_DIR"
log() { printf '[r21-10case] %s %s\n' "$(date '+%F %T')" "$*" | tee -a "$DRIVER_LOG"; }
ssh_q() {
  local n
  for n in 1 2 3; do
    timeout 25 ssh -F "$SSH_CONFIG" -o BatchMode=yes -o ConnectTimeout=20 -o ServerAliveInterval=15 "$SSH_TARGET" "$@" && return 0
    sleep 2
  done
  return 1
}

# single instance
exec 9>"$LOCK"
flock -n 9 || { log "another r20 10-case suite holds $LOCK"; exit 2; }

log "suite=$SUITE image=$AGENT_IMAGE endpoint=$ENDPOINT out=$OUT_ROOT"
[ -r "$SUITE" ] || { log "missing suite $SUITE"; exit 2; }
[ -r "$SSH_CONFIG" ] || { log "missing ssh config $SSH_CONFIG"; exit 2; }
docker image inspect "$AGENT_IMAGE" >/dev/null 2>&1 || { log "missing image $AGENT_IMAGE"; exit 2; }
[ -r "$LOCAL/autopilot_collect/run_closed_loop.sh" ] || { log "missing run_closed_loop.sh"; exit 2; }
[ -r "$LOCAL/tools/r21_6ch_service.sh" ] || { log "missing local r20 service script"; exit 2; }
ssh_q "test -x '$WS/tools/r21_6ch_service.sh'" || {
  log "workstation missing $WS/tools/r21_6ch_service.sh"; exit 2;
}

# ---------------------------------------------------------------------------
# Wait until previous controller/containers are gone. The current S1 auditfix
# run may still be active; do not fight for GPU/CARLA.
# ---------------------------------------------------------------------------
for i in $(seq 1 360); do
  running=0
  pgrep -f '[c]ontroller.py' >/dev/null 2>&1 && running=1
  pgrep -f '[r]un_closed_loop.sh' >/dev/null 2>&1 && running=1
  docker ps --format '{{.Names}}' 2>/dev/null | grep -q '^competition-test-' && running=1
  [ "$running" -eq 0 ] && break
  log "waiting for previous controller/container to finish (${i}/360)"
  sleep 20
done
if pgrep -f '[c]ontroller.py' >/dev/null 2>&1; then
  log "previous controller still running after wait; abort"
  exit 3
fi

# ---------------------------------------------------------------------------
# Tunnel supervisor: local 0.0.0.0:50053 -> workstation 127.0.0.1:50053.
# Reconnects if the Cloudflare SSH link drops.
# ---------------------------------------------------------------------------
start_tunnel() {
  if curl -s --max-time 3 "$HEALTH" | grep -q '"ok"[[:space:]]*:[[:space:]]*true'; then
    return 0
  fi
  # Kill old supervisor first so it cannot respawn an ssh listener while
  # the new supervisor starts and loses the port race.
  pkill -f "^bash $LOG_DIR/r21_6ch_tunnel_supervisor.sh$" 2>/dev/null || true
  pkill -f "[s]sh .* -L 0.0.0.0:${MODEL_PORT}:127.0.0.1:${MODEL_PORT}" 2>/dev/null || true
  sleep 1
  cat > "$LOG_DIR/r21_6ch_tunnel_supervisor.sh" <<'EOF'
#!/usr/bin/env bash
export TUNNEL_EDGE_IP_VERSION=4
while true; do
  ssh -C -F "$SSH_CONFIG" -o BatchMode=yes -o ExitOnForwardFailure=yes \
    -o ControlMaster=no -o ControlPath=none \
    -o ServerAliveInterval=15 -o ServerAliveCountMax=4 \
    -N -L 0.0.0.0:${MODEL_PORT}:127.0.0.1:${MODEL_PORT} "$SSH_TARGET" \
    >>"$TUNNEL_LOG" 2>&1 &
  spid=$!
  ready=0
  for i in $(seq 1 20); do
    sleep 3
    if curl -s --max-time 3 "$HEALTH" | grep -q '"ok"[[:space:]]*:[[:space:]]*true'; then ready=1; break; fi
    kill -0 "$spid" 2>/dev/null || break
  done
  if [ "$ready" -eq 0 ]; then
    kill "$spid" 2>/dev/null || true
    wait "$spid" 2>/dev/null || true
    sleep 2
    continue
  fi
  fails=0
  while kill -0 "$spid" 2>/dev/null; do
    sleep 10
    if curl -s --max-time 3 "$HEALTH" | grep -q '"ok"[[:space:]]*:[[:space:]]*true'; then fails=0; else fails=$((fails+1)); fi
    if [ "$fails" -ge 6 ]; then kill "$spid" 2>/dev/null || true; break; fi
  done
  wait "$spid" 2>/dev/null || true
  sleep 2
done
EOF
  chmod +x "$LOG_DIR/r21_6ch_tunnel_supervisor.sh"
  setsid -f env SSH_CONFIG="$SSH_CONFIG" SSH_TARGET="$SSH_TARGET" TUNNEL_LOG="$TUNNEL_LOG" HEALTH="$HEALTH" MODEL_PORT="$MODEL_PORT" bash "$LOG_DIR/r21_6ch_tunnel_supervisor.sh" >/dev/null 2>&1 < /dev/null
  for i in $(seq 1 90); do
    if curl -s --max-time 3 "$HEALTH" | grep -q '"ok"[[:space:]]*:[[:space:]]*true'; then
      log "tunnel healthy via $TUNNEL_HOST:$MODEL_PORT"
      return 0
    fi
    sleep 3
  done
  log "tunnel health timeout: $(curl -s --max-time 3 "$HEALTH" || true)"
  return 1
}

# ---------------------------------------------------------------------------
# Remote service (restart to guarantee r20 weights, not a stale r19 service).
# ---------------------------------------------------------------------------
start_service() {
  local h
  ssh_q "pkill -f '[r]emote_model_service' 2>/dev/null || true" || true
  sleep 3
  ssh_q "cd '$WS' && : > '$SERVICE_LOG' && setsid -f bash tools/r21_6ch_service.sh '$SERVICE_LOG' >/dev/null 2>&1 < /dev/null" || return 1
  for i in $(seq 1 90); do
    h="$(ssh_q "curl -s --max-time 3 http://127.0.0.1:${MODEL_PORT}/health" 2>/dev/null || true)"
    if echo "$h" | grep -q '"ok"[[:space:]]*:[[:space:]]*true' \
       && echo "$h" | grep -q '"weights_source"[[:space:]]*:[[:space:]]*"heads+lora+bev_adapter"'; then
      log "service healthy: $h"
      return 0
    fi
    sleep 4
  done
  log "service health timeout: $h"
  ssh_q "tail -30 '$SERVICE_LOG'" 2>/dev/null | tail -30 || true
  return 1
}

ensure_ready() {
  local h
  h="$(ssh_q "curl -s --max-time 3 http://127.0.0.1:${MODEL_PORT}/health" 2>/dev/null || true)"
  if ! echo "$h" | grep -q '"ok"[[:space:]]*:[[:space:]]*true'; then
    start_service || return 1
  fi
  start_tunnel || return 1
  return 0
}

stop_tunnel() {
  pkill -f "[s]sh .* -L 0.0.0.0:${MODEL_PORT}:127.0.0.1:${MODEL_PORT}" 2>/dev/null || true
  pkill -f "^bash $LOG_DIR/r21_6ch_tunnel_supervisor.sh$" 2>/dev/null || true
}
trap 'stop_tunnel' EXIT INT TERM

# Force a fresh r20 service so a stale r19 service on the same port cannot
# silently serve the wrong weights.
log "starting fresh r20 service..."
start_service || { log "cannot start r20 service"; exit 4; }
ensure_ready || { log "cannot prepare service/tunnel"; exit 4; }

# ---------------------------------------------------------------------------
# Cases
# ---------------------------------------------------------------------------
: > "$OUT_ROOT/driver.tsv"
printf 'case_id\tstart\tend\trc\n' >> "$OUT_ROOT/driver.tsv"
current=""
# Read suite on fd 3: children (controller/run_closed_loop/ssh) must not consume
# the remaining TSV rows via inherited stdin. This bug truncated the first run
# after S1-0032.
while IFS=$'\t' read -r -u 3 case_id scene level town; do
  [ "$case_id" = "case_id" ] && continue
  [ -z "${case_id:-}" ] && continue
  current="$case_id"
  log "CASE $case_id ($scene/$level/$town) start"
  ensure_ready || { log "CASE $case_id: service/tunnel not ready; record infra"; }
  out="$OUT_ROOT/$case_id"
  rm -rf "$out"
  start="$(date '+%F %T')"
  env \
    OUTPUT_ROOT="$out" \
    AGENT_IMAGE="$AGENT_IMAGE" \
    IVFC_BACKEND=remote \
    IVFC_MODEL_ENDPOINT="$ENDPOINT" \
    IVFC_MODEL_TIMEOUT=60 \
    IVFC_MODEL_MAX_ERRORS=20 \
    IVFC_MODEL_PERIOD_STEPS=20 \
    IVFC_BEV_MODE=6ch \
    IVFC_MIN_TARGET_SPEED=3.5 \
    IVFC_STEER_ROUTE_MODE=global \
    IVFC_SAFETY_LAYER=1 \
    IVFC_EMERGENCY_BRAKE_DISTANCE=1.0 \
    IVFC_FRONT_OBSTACLE_DISTANCE=1.0 \
    IVFC_FRONT_CORRIDOR_HALF_WIDTH=0.4 \
    IVFC_DYNAMIC_CLOSING_MIN=4.5 \
    IVFC_DYNAMIC_AEB_DISTANCE=10.0 \
    IVFC_CAMERA_IDS=front,front_right,rear_right,rear,rear_left,front_left \
    IVFC_HISTORY_STRIDE=10 \
    IVFC_OFFICIAL_SPEED_LIMIT=1 \
    IVFC_BEV_ENCODER_DIR=/app/automot_src/Automot/mot/modeling/bev_encoder \
    WALL_TIMEOUT="$WALL_TIMEOUT" \
    STEP_TIMEOUT="$STEP_TIMEOUT" \
    AGENT_CPUS=8 \
    AGENT_GPU=none \
    SIM_GPU=0 \
    PREVIEW_PORT=8765 \
    EXTRA_ARGS=--skip-check \
    bash "$LOCAL/autopilot_collect/run_closed_loop.sh" "$case_id" none \
    > "$OUT_ROOT/logs/${case_id}.log" 2>&1
  rc=$?
  end="$(date '+%F %T')"
  printf '%s\t%s\t%s\t%s\n' "$case_id" "$start" "$end" "$rc" >> "$OUT_ROOT/driver.tsv"
  log "CASE $case_id done rc=$rc"
  sleep 5
done 3< "$SUITE"

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
python3 "$LOCAL/tools/r17_l2_parse.py" "$OUT_ROOT" "$SUITE" \
  > "$OUT_ROOT/l2_parse.log" 2>&1 || true
log "DONE out=$OUT_ROOT"
log "summary: $OUT_ROOT/l2_summary.tsv"
[ -f "$OUT_ROOT/l2_summary.tsv" ] && cat "$OUT_ROOT/l2_summary.tsv" >> "$DRIVER_LOG"
