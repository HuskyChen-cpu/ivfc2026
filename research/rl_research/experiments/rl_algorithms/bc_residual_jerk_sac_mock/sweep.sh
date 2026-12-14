#!/usr/bin/env bash
# CPU smoke: executed-action jerk penalty, seed 0 sweep.
set -u
cd "$(dirname "$0")"
PY=../../../envs/rl_smoke/bin/python
: > sweep.log

run_one() {
  local seed=$1 jerk=$2
  local tag="s${seed}_j${jerk}"
  echo "[start] $tag $(date -Is)" | tee -a sweep.log
  SEED="$seed" ALPHA=0.1 PENALTY=0.05 JERK="$jerk" TAG="$tag" \
    "$PY" run.py > "run_${tag}.log" 2>&1
  local rc=$?
  echo "[exit] $tag rc=$rc $(date -Is)" | tee -a sweep.log
  grep "JERK_RESULT" "run_${tag}.log" | tee -a sweep.log
}

run_one 0 0.05
run_one 0 0.10
run_one 0 0.20

echo "[done] $(date -Is)" | tee -a sweep.log
