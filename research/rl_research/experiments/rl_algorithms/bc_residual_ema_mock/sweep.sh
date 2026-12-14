#!/usr/bin/env bash
# CPU smoke: inference-time residual EMA, 3 training seeds x 4 kappa values.
set -u
cd "$(dirname "$0")"
PY=../../../envs/rl_smoke/bin/python
: > sweep.log

for seed in 0 1 2; do
  tag="seed${seed}"
  echo "[start] $tag $(date -Is)" | tee -a sweep.log
  SEED="$seed" ALPHA=0.1 PENALTY=0.05 TAG="$tag" \
    "$PY" run.py > "run_${tag}.log" 2>&1
  rc=$?
  echo "[exit] $tag rc=$rc $(date -Is)" | tee -a sweep.log
  grep -E "TRAIN_RESULT|EMA_RESULT" "run_${tag}.log" | tee -a sweep.log
done

echo "[done] $(date -Is)" | tee -a sweep.log
