#!/usr/bin/env bash
# CPU smoke: smoothness-penalty sweep at seed 0 (best config from penalty residual).
set -u
cd "$(dirname "$0")"
PY=../../../envs/rl_smoke/bin/python
: > sweep.log

run_one() {
  local seed=$1 smooth=$2
  local tag="s${seed}_a0.1_p0.05_sm${smooth}"
  echo "[start] $tag $(date -Is)" | tee -a sweep.log
  SEED="$seed" ALPHA=0.1 PENALTY=0.05 SMOOTH="$smooth" TAG="$tag" \
    "$PY" run.py > "sweep_${tag}.log" 2>&1
  local rc=$?
  echo "[exit] $tag rc=$rc $(date -Is)" | tee -a sweep.log
  grep "SMOKE_RESULT" "sweep_${tag}.log" | tee -a sweep.log
}

run_one 0 0.02
run_one 0 0.05
run_one 0 0.10

echo "[done] $(date -Is)" | tee -a sweep.log
