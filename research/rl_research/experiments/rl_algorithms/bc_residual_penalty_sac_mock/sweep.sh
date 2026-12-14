#!/usr/bin/env bash
# CPU sweep: 3 seeds for the best config + one-at-a-time alpha/penalty variants.
set -u
cd "$(dirname "$0")"
PY=../../../envs/rl_smoke/bin/python
: > sweep.log

run_one() {
  local seed=$1 alpha=$2 penalty=$3
  local tag="s${seed}_a${alpha}_p${penalty}"
  echo "[start] $tag $(date -Is)" | tee -a sweep.log
  SEED="$seed" ALPHA="$alpha" PENALTY="$penalty" TAG="$tag" \
    "$PY" run.py > "sweep_${tag}.log" 2>&1
  local rc=$?
  echo "[exit] $tag rc=$rc $(date -Is)" | tee -a sweep.log
  grep "SMOKE_RESULT" "sweep_${tag}.log" | tee -a sweep.log
}

# best config, 3 seeds
run_one 0 0.1 0.05
run_one 1 0.1 0.05
run_one 2 0.1 0.05

# one-at-a-time sensitivity at seed 0
run_one 0 0.05 0.05
run_one 0 0.2 0.05
run_one 0 0.1 0.02
run_one 0 0.1 0.1

echo "[done] $(date -Is)" | tee -a sweep.log
