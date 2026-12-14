#!/usr/bin/env bash
# 把本地代码/配置增量同步到工作站（不传数据、权重、日志、视频）。
# 用法：
#   ./tools/push_ws.sh            # 实际同步
#   ./tools/push_ws.sh --dry-run  # 只看会改哪些文件
set -euo pipefail

ROOT=/home/husky/IdeaProjects/ivfc2026
WS=/home/root1/桌面/autocar/Open_Docker
SSH_OPTS=(-F "$ROOT/tools/ssh_config" -o BatchMode=yes)
RSYNC_SSH="ssh ${SSH_OPTS[*]}"

DRY=()
[ "${1:-}" = "--dry-run" ] && DRY=(--dry-run)

EXCLUDES=(
  --exclude='__pycache__/' --exclude='*.pyc' --exclude='.pytest_cache/'
  --exclude='*.log' --exclude='*.mp4' --exclude='*.png' --exclude='*.jpg'
  --exclude='*.safetensors' --exclude='*.pt' --exclude='*.pth' --exclude='*.bin'
  --exclude='runs/' --exclude='closed_loop_runs/' --exclude='output/'
  --exclude='.auto_train_state/' --exclude='*.lock' --exclude='.r16_autowake_state'
  --exclude='viewer_frames/' --exclude='review_videos/' --exclude='pt_videos/'
  --exclude='combined_videos/' --exclude='preview/' --exclude='dist/' --exclude='archive/'
)

sync_dir() {
  local src=$1 dst=$2
  echo "== $src -> $WS/$dst"
  rsync -az --partial --compress --info=progress2 "${DRY[@]}" \
    -e "$RSYNC_SSH" "${EXCLUDES[@]}" "$ROOT/$src" "ws-remote:$WS/$dst"
}

sync_file() {
  local src=$1 dst=$2
  echo "== $src -> $WS/$dst"
  rsync -az --partial --compress --info=progress2 "${DRY[@]}" \
    -e "$RSYNC_SSH" "$ROOT/$src" "ws-remote:$WS/$dst"
}

sync_dir Open_Docker/sdk/ sdk/
sync_dir Open_Docker/tools/ tools/
sync_dir Open_Docker/autopilot_collect/ autopilot_collect/
sync_dir Open_Docker/running/ running/
sync_dir research/project_docs/ docs/
sync_file Open_Docker/controller.py .
sync_file Open_Docker/.dockerignore .

echo "done. 大文件/数据/权重/日志未同步；日志用 tools/ws_logs.sh 远程查看。"
