#!/usr/bin/env bash
# Round-robin lean collection with stuck detection + front-camera preservation.
#
# - Uses autocar-environment:autopilot-lean-v1 (lidar + front camera only)
# - Runs one case per invocation of collect_high_quality.sh
# - Hardlinks front JPEGs while the case runs, so failure cleanup cannot
#   destroy the review video (S5-0004 was recovered this way)
# - watch_case.py kills a stuck case and records the reason
#
# Queue TSV columns: case_id scene level town category tags path backend
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
QUEUE=${QUEUE:-"$HERE/rotate_lean_candidates.tsv"}
ENV_IMAGE=${ENV_IMAGE:-autocar-environment:autopilot-lean-v1}
AGENT_IMAGE=${AGENT_IMAGE:-myteam/model:sft-collect-v1}
AGENT_CPUS=${AGENT_CPUS:-8}
AGENT_MEMORY=${AGENT_MEMORY:-8g}
RAW_COMPRESS_WORKERS=${IVFC_RAW_COMPRESS_WORKERS:-2}
TIMEOUT=${TIMEOUT:-600}
MAX_CASES=${MAX_CASES:-0}
START_INDEX=${START_INDEX:-1}
DRY_RUN=${DRY_RUN:-0}
STREAM_PREPROCESS=${STREAM_PREPROCESS:-1}
DELETE_RAW_AFTER_FEATURE=${DELETE_RAW_AFTER_FEATURE:-1}
STRIDE=${STRIDE:-10}
BEV_MODE=${BEV_MODE:-official1ch}
PREPROCESS_PYTHON=${PREPROCESS_PYTHON:-/home/root1/anaconda3/envs/ivfc-model/bin/python}
SKIP_STREAK_LIMIT=${SKIP_STREAK_LIMIT:-4}
STATE_DIR=${STATE_DIR:-"$HERE/state"}
SKIP_FILE="$STATE_DIR/skipped_scenes.txt"
mkdir -p "$STATE_DIR"

# Watch thresholds: normal traffic-light stops brake; only throttle-on/speed-0
# counts as stuck. S5-0004 spent >150s sim at speed 0.01 with throttle 0.75.
STUCK_SIM_SEC=${STUCK_SIM_SEC:-30}
STUCK_WALL_SEC=${STUCK_WALL_SEC:-60}
NO_PROGRESS_WALL=${NO_PROGRESS_WALL:-150}
STARTUP_GRACE=${STARTUP_GRACE:-180}
MIN_AVAIL_MB=${MIN_AVAIL_MB:-6000}
MEM_WAIT_MAX=${MEM_WAIT_MAX:-600}

OUT_ROOT=${OUT_ROOT:-"/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/autopilot_collect/rotate_lean_$(date +%Y%m%dT%H%M%S)"}
RESULT="$OUT_ROOT/results.tsv"
mkdir -p "$OUT_ROOT"/{cases,review_frames,_queue}
cp -f "$QUEUE" "$OUT_ROOT/queue.plan.tsv" 2>/dev/null || true

die() { printf 'ERROR: %s\n' "$*" >&2; exit 2; }
log() { printf '%s\n' "$*" | tee -a "$OUT_ROOT/batch.log"; }

[[ -f "$QUEUE" ]] || die "找不到队列：$QUEUE"
[[ -f "$HERE/watch_case.py" ]] || die "找不到 watch_case.py"
[[ -f "$HERE/collect_high_quality.sh" ]] || die "找不到 collect_high_quality.sh"
command -v setsid >/dev/null 2>&1 || die "缺少 setsid"
command -v flock >/dev/null 2>&1 || die "缺少 flock"

# 内层 collect_high_quality.sh 的单实例锁。watchdog 杀进程后，docker/清理
# 子进程可能短暂继承锁 fd，导致紧接着的下一个 case 立刻“锁冲突”失败。
# 每个 case 启动前先等锁真正释放，避免把环境锁冲突记成 case failed。
COLLECT_LOCK="$HERE/.collect_high_quality.lock"
LOCK_WAIT_SEC=${LOCK_WAIT_SEC:-180}
lock_is_free() {
  ( exec 9>"$COLLECT_LOCK"; flock -n 9 ) 2>/dev/null
}
wait_lock_free() {
  local start now
  start=$(date +%s)
  while ! lock_is_free; do
    now=$(date +%s)
    if (( now - start >= LOCK_WAIT_SEC )); then
      log "  LOCK BUSY: $COLLECT_LOCK 等待 ${LOCK_WAIT_SEC}s 仍未释放"
      return 1
    fi
    log "  lock busy: 上一采集实例尚未完全退出，等待 3s..."
    sleep 3
  done
  return 0
}

if (( DRY_RUN == 1 )); then
  printf 'DRY-RUN queue=%s env=%s out=%s\n' "$QUEUE" "$ENV_IMAGE" "$OUT_ROOT"
  awk -F'\t' 'NR>1 {printf "  %-12s %-5s %-4s %-6s backend=%s\n", $1,$2,$3,$4,$8}' "$QUEUE"
  exit 0
fi

printf 'case_id\tscene\tlevel\ttown\tstatus\treason\tframes\tsim_end\tout_dir\n' > "$RESULT"

# 场景级永久跳过：连续 4 个真正“卡死”的 case（不是环境启动失败）。
if [[ "${RESET_SKIPPED_SCENES:-0}" == "1" ]]; then
  : > "$SKIP_FILE"
fi
declare -A SKIP_SCENE=()
declare -A STUCK_STREAK=()
if [[ -f "$SKIP_FILE" ]]; then
  while IFS= read -r s; do
    [[ -n "$s" ]] && SKIP_SCENE["$s"]=1
  done < "$SKIP_FILE"
fi

mark_scene_skip() {
  local s="$1"
  [[ -n "${SKIP_SCENE[$s]:-}" ]] && return 0
  SKIP_SCENE["$s"]=1
  printf '%s\n' "$s" >> "$SKIP_FILE"
  sort -u -o "$SKIP_FILE" "$SKIP_FILE" 2>/dev/null || true
  log "  SCENE SKIP: $s 连续 ${SKIP_STREAK_LIMIT} 个卡死，后续永久跳过"
}

mirror_frames() {
  local src="$1" dst="$2" running="$3"
  mkdir -p "$dst/cameras/front"
  while [[ -e "$running" ]]; do
    if [[ -d "$src/cameras/front" ]]; then
      find "$src/cameras/front" -maxdepth 1 -type f -name '*.jpg' -print0 2>/dev/null \
        | while IFS= read -r -d '' f; do
            local b; b=$(basename "$f")
            [[ -e "$dst/cameras/front/$b" ]] && continue
            ln "$f" "$dst/cameras/front/$b" 2>/dev/null || cp -n "$f" "$dst/cameras/front/$b" 2>/dev/null || true
          done
    fi
    if [[ -f "$src/expert.jsonl" ]]; then
      cp -f "$src/expert.jsonl" "$dst/expert.jsonl" 2>/dev/null || true
    fi
    sleep 5
  done
}

wait_memory() {
  local start now avail
  start=$(date +%s)
  while :; do
    avail=$(awk '/^MemAvailable:/ {print int($2/1024)}' /proc/meminfo 2>/dev/null || echo 0)
    if (( avail >= MIN_AVAIL_MB )); then
      log "  memory available=${avail}MB (limit=${MIN_AVAIL_MB}MB)"
      return 0
    fi
    now=$(date +%s)
    if (( now - start >= MEM_WAIT_MAX )); then
      log "  LOW MEMORY: available=${avail}MB < ${MIN_AVAIL_MB}MB for ${MEM_WAIT_MAX}s"
      return 1
    fi
    log "  LOW MEMORY: available=${avail}MB < ${MIN_AVAIL_MB}MB, wait 30s"
    sleep 30
  done
}

idx=0
ok=0; failed=0; stuck=0; skipped=0; frames_total=0
while IFS=$'\t' read -r case_id scene level town category tags path backend; do
  [[ -z "$case_id" || "$case_id" == "case_id" ]] && continue
  idx=$((idx + 1))
  (( idx < START_INDEX )) && continue
  (( MAX_CASES > 0 && idx >= START_INDEX + MAX_CASES )) && break

  if [[ -n "${SKIP_SCENE[$scene]:-}" ]]; then
    log "[$idx] $case_id scene=$scene SKIP (scene 已被永久跳过)"
    skipped=$((skipped + 1))
    continue
  fi

  if ! wait_memory; then
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
      "$case_id" "$scene" "$level" "$town" "skipped" "low_memory" 0 0 "-" >> "$RESULT"
    skipped=$((skipped + 1))
    continue
  fi

  if ! wait_lock_free; then
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
      "$case_id" "$scene" "$level" "$town" "skipped" "lock_busy" 0 0 "-" >> "$RESULT"
    skipped=$((skipped + 1))
    continue
  fi

  case_root="$OUT_ROOT/cases/${idx}_${case_id}"
  run_root="$case_root/run"
  one_tsv="$OUT_ROOT/_queue/${idx}_${case_id}.tsv"
  # collect_high_quality.sh 每次只喂 1 行队列，内层 idx 恒为 001。
  src_auto="$run_root/001_${case_id}/0001-${case_id}/evaluation/case/autopilot"
  dst="$OUT_ROOT/review_frames/${case_id}"
  mkdir -p "$case_root" "$dst/cameras/front"
  {
    printf 'case_id\tscene\tlevel\ttown\tcategory\ttags\tpath\tbackend\n'
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
      "$case_id" "$scene" "$level" "$town" "$category" "$tags" "$path" "$backend"
  } > "$one_tsv"

  log "[$idx] $case_id ($scene/$level/$town) backend=${backend:-basic_agent}"
  touch "$case_root/.running"
  mirror_frames "$src_auto" "$dst" "$case_root/.running" &
  mirror_pid=$!

  setsid env ENV_IMAGE="$ENV_IMAGE" AGENT_IMAGE="$AGENT_IMAGE" AGENT_CPUS="$AGENT_CPUS" \
    AGENT_MEMORY="$AGENT_MEMORY" IVFC_RAW_COMPRESS_WORKERS="$RAW_COMPRESS_WORKERS" \
    CASES_TSV="$one_tsv" CATEGORY="$scene" MAX_CASES=1 TIMEOUT="$TIMEOUT" \
    STREAM_PREPROCESS="$STREAM_PREPROCESS" DELETE_RAW_AFTER_FEATURE="$DELETE_RAW_AFTER_FEATURE" \
    STRIDE="$STRIDE" BEV_MODE="$BEV_MODE" PREPROCESS_PYTHON="$PREPROCESS_PYTHON" \
    VIEW=none OUT_ROOT="$run_root" EXTRA_ARGS="--agent-gpu none" DRY_RUN=0 \
    bash "$HERE/collect_high_quality.sh" > "$case_root/collect.log" 2>&1 &
  run_pid=$!

  python3 "$HERE/watch_case.py" \
    --expert "$src_auto/expert.jsonl" --pid "$run_pid" --flag "$case_root/stuck_reason" \
    --startup-grace "$STARTUP_GRACE" --stuck-sim-sec "$STUCK_SIM_SEC" \
    --stuck-wall-sec "$STUCK_WALL_SEC" --no-progress-wall "$NO_PROGRESS_WALL" \
    > "$case_root/watch.log" 2>&1 &
  wd_pid=$!

  wait "$run_pid"; rc=$?
  kill "$wd_pid" 2>/dev/null || true
  wait "$wd_pid" 2>/dev/null || true
  rm -f "$case_root/.running"
  wait "$mirror_pid" 2>/dev/null || true

  # Final expert copy (mirror may have stopped just before the last append).
  cp -f "$src_auto/expert.jsonl" "$dst/expert.jsonl" 2>/dev/null || true
  frames=0
  [[ -s "$dst/expert.jsonl" ]] && frames=$(wc -l < "$dst/expert.jsonl")
  frames_total=$((frames_total + frames))
  sim_end=0
  if [[ -s "$dst/expert.jsonl" ]]; then
    sim_end=$(python3 -c 'import json,sys
try:
  print(round(float(json.loads([l for l in open(sys.argv[1]) if l.strip()][-1]).get("simulation_time",0)),1))
except Exception: print(0)' "$dst/expert.jsonl" 2>/dev/null || echo 0)
  fi
  reason=""
  [[ -s "$case_root/stuck_reason" ]] && reason=$(head -1 "$case_root/stuck_reason")
  status=ok
  if [[ -n "$reason" ]]; then status=stuck; stuck=$((stuck + 1))
  elif (( rc != 0 )); then status=failed; failed=$((failed + 1))
  else ok=$((ok + 1)); fi

  # 只有“有 expert 且确实卡死”才计入场景连续卡死；no_expert 属于环境启动问题。
  if [[ "$status" == "stuck" && ( "$reason" == "stuck_speed" || "$reason" == "no_progress" ) ]]; then
    STUCK_STREAK["$scene"]=$(( ${STUCK_STREAK[$scene]:-0} + 1 ))
    log "  scene=$scene stuck_streak=${STUCK_STREAK[$scene]}/$SKIP_STREAK_LIMIT"
    if (( STUCK_STREAK[$scene] >= SKIP_STREAK_LIMIT )); then
      mark_scene_skip "$scene"
    fi
  elif [[ "$status" == "ok" ]]; then
    STUCK_STREAK["$scene"]=0
  fi
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
    "$case_id" "$scene" "$level" "$town" "$status" "${reason:--}" "$frames" "$sim_end" "$run_root" >> "$RESULT"
  log "  -> $status reason=${reason:--} frames=$frames sim_end=${sim_end}s"

  # 失败/校验跳过不留数据；stuck 保留 review 帧用于合成视频。
  if [[ "$status" == "failed" || "$status" == "skipped" ]]; then
    rm -rf "$case_root" "$dst" 2>/dev/null || true
    log "  [discard] $case_id 失败数据已删除（仅保留 results.tsv 状态行）"
  fi
done < "$QUEUE"

log "===== rotate summary: ok=$ok failed=$failed stuck=$stuck frames=$frames_total ====="
[[ -s "$SKIP_FILE" ]] && log "skipped scenes: $(tr '\n' ' ' < "$SKIP_FILE")"
log "results: $RESULT"
log "review frames: $OUT_ROOT/review_frames"
