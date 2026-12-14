#!/usr/bin/env bash
# 一键生成 planning_model_S1.mp4
# 用法: make_planning_model_S1.sh <agent_events.jsonl> [output.mp4]
set -euo pipefail

TOOLS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
INPUT="${1:-}"
OUTPUT="${2:-/home/husky/IdeaProjects/ivfc2026/backup_ws/reports/viz/planning_model_S1.mp4}"

if [[ -z "$INPUT" || ! -f "$INPUT" ]]; then
    echo "usage: $0 <agent_events.jsonl> [output.mp4]" >&2
    exit 2
fi

python3 "$TOOLS_DIR/model_route_video.py" "$INPUT" "$OUTPUT" \
    --fps 12 \
    --stride 1 \
    --title "S1-0011 model route_ego (raw 20-point)"
