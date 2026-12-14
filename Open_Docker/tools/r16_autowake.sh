#!/usr/bin/env bash
# Auto-wake r16 training on the workstation if the process disappears.
# Runs from the OpenCode automation every 5 minutes.
set -uo pipefail

SSH_TARGET="root1@192.168.50.2"
WS="/home/root1/桌面/autocar/Open_Docker"
CONFIG="train/configs/ivfc_sft_r16_official_mixed.yaml"
OUT="$WS/sft_out_r16_official_mixed"
LOG="/tmp/opencode/r16_train.log"
STATE="/home/husky/IdeaProjects/ivfc2026/Open_Docker/autopilot_collect/.r16_autowake_state"
MAX_RESTARTS=3
PAT='[i]vfc_sft.py --config train/configs/ivfc_sft_r16'
TS=$(date '+%F %T')

mkdir -p "$(dirname "$STATE")"
touch "$STATE"
count=$(cat "$STATE" 2>/dev/null || echo 0)
[[ "$count" =~ ^[0-9]+$ ]] || count=0

running=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "pgrep -af '$PAT' | head -1" 2>/dev/null || true)
if [[ -n "$running" ]]; then
  echo "[$TS] r16 running: $running"
  exit 0
fi

if ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "test -d '$OUT/final'" 2>/dev/null; then
  echo "[$TS] r16 final exists; watchdog idle"
  exit 0
fi

if ! ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "test -f '$WS/$CONFIG'" 2>/dev/null; then
  echo "[$TS] r16 config not created yet; wait"
  exit 0
fi

if (( count >= MAX_RESTARTS )); then
  echo "[$TS] r16 restart budget exhausted ($count/$MAX_RESTARTS)"
  exit 0
fi

count=$((count + 1))
printf '%s\n' "$count" > "$STATE"
echo "[$TS] r16 not running, restart $count/$MAX_RESTARTS"
ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" \
  "cd '$WS' && setsid -f bash tools/r14_train.sh '$CONFIG' >> '$LOG' 2>&1 < /dev/null; sleep 3; pgrep -af '$PAT' | head -1" \
  || echo "[$TS] restart command failed"
exit 0
