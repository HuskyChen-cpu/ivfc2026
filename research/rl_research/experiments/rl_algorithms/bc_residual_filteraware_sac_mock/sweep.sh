#!/usr/bin/env bash
# CPU smoke: filter-aware residual SAC, kappa=0.5/0.7 x 3 seeds.
set -u
cd "$(dirname "$0")"
PY=../../../envs/rl_smoke/bin/python
: > sweep.log

run_one() {
  local seed=$1 kappa=$2
  local tag="s${seed}_k${kappa}"
  echo "[start] $tag $(date -Is)" | tee -a sweep.log
  SEED="$seed" ALPHA=0.1 PENALTY=0.05 KAPPA="$kappa" TAG="$tag" \
    "$PY" run.py > "run_${tag}.log" 2>&1
  local rc=$?
  echo "[exit] $tag rc=$rc $(date -Is)" | tee -a sweep.log
  grep "FILTER_RESULT" "run_${tag}.log" | tee -a sweep.log
}

for kappa in 0.5 0.7; do
  for seed in 0 1 2; do
    run_one "$seed" "$kappa"
  done
done

echo "[done] $(date -Is)" | tee -a sweep.log
