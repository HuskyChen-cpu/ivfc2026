#!/usr/bin/env bash
# 本机重启后执行：恢复本地采集 + 重传镜像 + 启动工作站采集 + 面板
set -u
ROOT=/home/husky/IdeaProjects/ivfc2026/Open_Docker
echo "[$(date +%F\ %T)] resume start"
# 1. 本地采集
systemctl --user daemon-reload
systemctl --user reset-failed ivfc-s2-collect.service 2>/dev/null || true
rm -f "$ROOT/autopilot_collect/.collect_high_quality.lock"
systemctl --user start --no-block ivfc-s2-collect.service
echo "local active=$(systemctl --user show -p ActiveState --value ivfc-s2-collect.service)"
# 2. 清理工作站的半成品镜像
ssh -o BatchMode=yes root1@192.168.50.2 'docker ps -aq | xargs -r docker rm -f >/dev/null 2>&1; docker rmi -f autocar-environment:autopilot-basic-v3 >/dev/null 2>&1 || true'
# 3. 重传两个镜像（I/O 恢复后应很快）
docker save autocar-environment:autopilot-basic-v3 | ssh -o BatchMode=yes root1@192.168.50.2 "docker load"
echo "env image done"
docker save myteam/model:sft-collect-v1 | ssh -o BatchMode=yes root1@192.168.50.2 "docker load"
echo "agent image done"
# 4. 启动工作站采集
ssh -o BatchMode=yes root1@192.168.50.2 'systemctl --user reset-failed ivfc-ws-collect.service 2>/dev/null; systemctl --user start --no-block ivfc-ws-collect.service; sleep 6; systemctl --user is-active ivfc-ws-collect.service'
# 5. 面板
systemctl --user daemon-reload
systemctl --user start ivfc-dual-dashboard.service ivfc-ws-window.service 2>/dev/null || true
echo "[$(date +%F\ %T)] resume done"
