#!/usr/bin/env bash
# 以独立于 OpenCode 的 systemd 用户服务运行长任务。
# 用法：./run-detached.sh <单元名> <命令> [参数...]
# 示例：./run-detached.sh ivfc-check python3 controller.py --agent-image myteam/model:v1 --check-only
set -euo pipefail

UNIT="${1:?需要单元名}"
shift || true

LOG_DIR=/home/husky/IdeaProjects/ivfc2026/Open_Docker/logs
mkdir -p "$LOG_DIR"

systemd-run --user --unit="$UNIT" --collect \
  --property=WorkingDirectory=/home/husky/IdeaProjects/ivfc2026/Open_Docker \
  --property=Environment=DISPLAY=:1 \
  --property=Environment=PYTHONUNBUFFERED=1 \
  --property="StandardOutput=append:$LOG_DIR/$UNIT.log" \
  --property="StandardError=append:$LOG_DIR/$UNIT.log" \
  -- "$@"

echo "已启动：$UNIT（日志：$LOG_DIR/$UNIT.log）"
echo "状态：systemctl --user status $UNIT"
