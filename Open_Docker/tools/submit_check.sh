#!/usr/bin/env bash
# Official-style local verification for the self-contained submission image.
#
#   bash tools/submit_check.sh              # check-only + S1-0031
#   CASE=S7-0057 bash tools/submit_check.sh
#   IMG=myteam/model:submit-r16-1ch-v1 bash tools/submit_check.sh
#
# Requires: workstation Docker, one GPU (sim + agent share it), and the
# environment image below. The official image can be substituted with
# ENV_IMG=competition-environment:public-v1 on a host that has it.
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
IMG="${IMG:-myteam/model:submit-r16-1ch-v1}"
ENV_IMG="${ENV_IMG:-autocar-environment:autopilot-basic-v3}"
CASE="${CASE:-S1-0031}"
STAMP="$(date +%Y%m%dT%H%M%S)"
OUT_ROOT="${OUTPUT_ROOT:-/tmp/ivfc_submit_check_${STAMP}}"
export IVFC_AUTOPILOT_COLLECT="${IVFC_AUTOPILOT_COLLECT:-0}"

echo "[submit-check] image=$IMG env=$ENV_IMG case=$CASE"
echo "[submit-check] output=$OUT_ROOT"
docker image inspect "$IMG" >/dev/null 2>&1 || { echo "missing image $IMG" >&2; exit 2; }
docker image inspect "$ENV_IMG" >/dev/null 2>&1 || { echo "missing env image $ENV_IMG" >&2; exit 2; }

python3 "$ROOT/controller.py" \
  --environment-image "$ENV_IMG" \
  --agent-image "$IMG" \
  --agent-gpu 0 --sim-gpu 0 \
  --check-only \
  --startup-timeout 300 \
  --skip-check \
  --no-open-browser \
  --output "$OUT_ROOT/check"

python3 "$ROOT/controller.py" \
  --environment-image "$ENV_IMG" \
  --agent-image "$IMG" \
  --case "$CASE" --mode single \
  --agent-gpu 0 --sim-gpu 0 \
  --timeout "${WALL_TIMEOUT:-1800}" \
  --startup-timeout 300 \
  --skip-check \
  --no-open-browser \
  --output "$OUT_ROOT/case"

echo "[submit-check] done -> $OUT_ROOT"
