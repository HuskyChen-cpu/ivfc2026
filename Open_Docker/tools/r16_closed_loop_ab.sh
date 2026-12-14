#!/usr/bin/env bash
# r16 closed-loop A/B on S7 L1/L3/L5.
#
# A = r14 LoRA only (official heads + official 1ch BEV, frozen)
# B = r16 LoRA + trained route/waypoints/velocity heads (head_params.safetensors)
#
# Runs on the local controller host; the model service runs on the workstation.
# Does not touch the official controller PID 590025 or any collection process.
#
# Usage:
#   bash tools/r16_closed_loop_ab.sh
#   CASES="S7-0196 S7-0033" bash tools/r16_closed_loop_ab.sh
set -uo pipefail

WS='/home/root1/桌面/autocar/Open_Docker'
SSH_TARGET="${IVFC_WORKSTATION_SSH:-root1@192.168.50.2}"
LOCAL="${IVFC_LOCAL_ROOT:-/home/husky/IdeaProjects/ivfc2026/Open_Docker}"
STAMP="$(date +%Y%m%dT%H%M%S)"
OUT_ROOT="${OUTPUT_ROOT:-$LOCAL/autopilot_collect/closed_loop_runs/r16_ab_$STAMP}"
CASES_STR="${CASES:-S7-0196 S7-0033 S7-0035}"
read -r -a CASES <<< "$CASES_STR"
MODEL_PORT="${IVFC_MODEL_PORT:-50052}"
ENDPOINT="http://192.168.50.2:${MODEL_PORT}/infer"
AGENT_IMAGE="${AGENT_IMAGE:-myteam/model:remote-v4}"

log() { printf '[r16-ab] %s %s\n' "$(date '+%H:%M:%S')" "$*"; }
mkdir -p "$OUT_ROOT/logs"

ssh_q() { ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "$@"; }

health_now() {
  ssh_q "curl -s --max-time 3 http://127.0.0.1:${MODEL_PORT}/health" 2>/dev/null || true
}

wait_health() {
  local want="$1" i h
  for i in $(seq 1 90); do
    h="$(health_now)"
    if echo "$h" | grep -q '"ok"[[:space:]]*:[[:space:]]*true' \
       && echo "$h" | grep -q "\"weights_source\"[[:space:]]*:[[:space:]]*\"$want\""; then
      log "health ok: $h"
      return 0
    fi
    sleep 8
  done
  log "health timeout (want weights_source=$want): $h"
  return 1
}

stop_service() {
  local pid="$1"
  if [ -n "${pid:-}" ]; then
    ssh_q "kill $pid 2>/dev/null || true"
    log "stopped service pid=$pid"
  fi
  for i in $(seq 1 30); do
    used=$(ssh_q "nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits 2>/dev/null | head -1" || echo 9999)
    [ "${used:-9999}" -lt 2000 ] && return 0
    sleep 3
  done
  log "WARN GPU still used=${used:-?} MiB after service stop"
}

start_variant() {
  local variant="$1"
  local logfile="/tmp/opencode/r16_service_${variant}.log"
  local existing
  existing="$(ssh_q "pgrep -f '[s]dk/examples/remote_model_service.py' | head -1" || true)"
  if [ -n "${existing:-}" ]; then
    log "ERROR model service already running pid=$existing; refuse to start $variant"
    return 1
  fi
  if [ -n "$(health_now)" ]; then
    log "ERROR port ${MODEL_PORT} already has a health endpoint; refuse to start"
    return 1
  fi
  ssh_q "cd '$WS' && : > '$logfile' && setsid -f bash tools/r16_service.sh '$variant' '$logfile' >/dev/null 2>&1 < /dev/null"
  sleep 5
  local pid
  pid="$(ssh_q "pgrep -f '[s]dk/examples/remote_model_service.py' | head -1" || true)"
  echo "$pid" > "$OUT_ROOT/logs/${variant}.pid"
  log "started $variant service pid=${pid:-?} log=$logfile"
  local want='lora'
  [ "$variant" = 'r16' ] && want='heads+lora'
  [ "$variant" = 'base' ] && want='base'
  if ! wait_health "$want"; then
    ssh_q "tail -30 '$logfile'" || true
    stop_service "$pid"
    return 1
  fi
  return 0
}

run_cases() {
  local variant="$1"
  local out="$OUT_ROOT/$variant"
  mkdir -p "$out"
  local case rc
  for case in "${CASES[@]}"; do
    log "CASE $variant $case start"
    rm -rf "$out/$case"
    env \
      OUTPUT_ROOT="$out/$case" \
      IVFC_MODEL_ENDPOINT="$ENDPOINT" \
      IVFC_BEV_MODE=1ch \
      IVFC_SAFETY_LAYER=1 \
      IVFC_MODEL_PERIOD_STEPS=1 \
      IVFC_MODEL_TIMEOUT=60 \
      IVFC_CAMERA_IDS=front,front_right,rear_right,rear,rear_left,front_left \
      IVFC_HISTORY_STRIDE=10 \
      IVFC_BEV_ENCODER_DIR=/app/automot_src/Automot/mot/modeling/bev_encoder \
      AGENT_IMAGE="$AGENT_IMAGE" \
      WALL_TIMEOUT="${WALL_TIMEOUT:-1200}" \
      STEP_TIMEOUT="${STEP_TIMEOUT:-120}" \
      EXTRA_ARGS="--skip-check" \
      bash "$LOCAL/autopilot_collect/run_closed_loop.sh" "$case" none \
      > "$out/$case.log" 2>&1
    rc=$?
    log "CASE $variant $case done rc=$rc"
  done
}

run_variant() {
  local variant="$1" pid
  start_variant "$variant" || return 1
  pid="$(cat "$OUT_ROOT/logs/${variant}.pid" 2>/dev/null || true)"
  run_cases "$variant"
  stop_service "$pid"
}

# ---- preflight --------------------------------------------------------------
[ -r "$LOCAL/autopilot_collect/run_closed_loop.sh" ] || { log "missing local run_closed_loop.sh"; exit 2; }
ssh_q "test -f '$WS/tools/r16_service.sh'" || { log "missing workstation tools/r16_service.sh"; exit 2; }
local_agent="$(docker image inspect "$AGENT_IMAGE" >/dev/null 2>&1 && echo yes || echo no)"
log "local agent image $AGENT_IMAGE = $local_agent"
[ "$local_agent" = yes ] || { log "missing local agent image; abort"; exit 2; }
if ! ssh_q "test -f '$WS/sft_out_r14_official/final/adapter_model.safetensors'"; then
  log "missing r14 adapter on workstation"; exit 2
fi
if ! ssh_q "test -f '$WS/sft_out_r16_official_mixed/final/adapter_model.safetensors' && test -f '$WS/sft_out_r16_official_mixed/final/head_params.safetensors'"; then
  log "missing r16 adapter/head_params on workstation"; exit 2
fi

log "output root: $OUT_ROOT"
log "cases: ${CASES[*]}"

run_variant r14 || { log "r14 variant failed"; exit 1; }
run_variant r16 || { log "r16 variant failed"; exit 1; }

# ---- summarize --------------------------------------------------------------
python3 - "$OUT_ROOT" "${CASES[@]}" <<'PY'
import glob, json, os, sys
root=sys.argv[1]; cases=sys.argv[2:]
rows=[]
for variant in ('r14','r16'):
    for case in cases:
        out=os.path.join(root,variant,case)
        summary={}
        for p in glob.glob(out+'/closed_loop_summary.json'):
            try: summary=json.load(open(p))
            except Exception: pass
        report=None
        for p in glob.glob(out+'/**/report.json',recursive=True):
            try:
                d=json.load(open(p)); report=d.get('status'); break
            except Exception: pass
        rows.append(dict(variant=variant,case=case,driving_status=summary.get('driving_status'),
                         steps=summary.get('steps'),fps=summary.get('fps'),
                         weights_source=summary.get('weights_source'),
                         safety_layer_interventions=summary.get('safety_layer_interventions'),
                         controller_rc=summary.get('controller_rc'),report_status=report,
                         output=out))
json.dump(dict(task='r16 S7 closed-loop A/B', generated_at=__import__('datetime').datetime.now().isoformat(),
               root=root, cases=cases, runs=rows),open(os.path.join(root,'ab_summary.json'),'w'),
          ensure_ascii=False, indent=2)
print('\n=== r16 A/B summary ===')
print('%-4s %-9s %-9s %6s %6s %-12s %8s %6s' % ('var','case','driving','steps','fps','weights','safety','rc'))
for r in rows:
    print('%-4s %-9s %-9s %6s %6s %-12s %8s %6s' % (
        r['variant'],r['case'],str(r['driving_status']),str(r['steps']),str(r['fps']),
        str(r['weights_source']),str(r['safety_layer_interventions']),str(r['controller_rc'])))
print('summary:',os.path.join(root,'ab_summary.json'))
PY
log "DONE -> $OUT_ROOT"
