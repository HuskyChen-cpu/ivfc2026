#!/usr/bin/env bash
# 一条命令看两端采集 + 镜像传输进度：bash tools/check_progress.sh
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
L="$ROOT/autopilot_collect/runs/high-quality-s2-expand"
W='/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/ws_collect/runs/ws-expand'
WLOG='/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/ws_collect/ws_collect.log'
SSH="ssh -o BatchMode=yes -o ConnectTimeout=6 root1@192.168.50.2"

printf '\n===== %s =====\n' "$(date '+%F %T')"

echo '--- 镜像传输 ---'
p=$(pgrep -f '^docker save autocar-environment' | head -1)
if [ -n "$p" ]; then
  r=$(awk '/^rchar/{printf "%.2f",$2/1024/1024/1024}' /proc/$p/io 2>/dev/null)
  echo "  已发送 ${r} GB / 约 28.5 GB (docker save → 工作站 docker load)"
else
  echo '  本机 docker save 已结束'
fi
wsimgs=$($SSH 'docker images --format "{{.Repository}}:{{.Tag}} {{.Size}}"' 2>/dev/null | grep -E 'autopilot-basic-v3|sft-collect-v1')
if [ -n "$wsimgs" ]; then
  printf '%s\n' "$wsimgs" | sed 's/^/  工作站已加载: /'
else
  echo '  工作站镜像: 尚未加载'
fi

echo '--- 本地采集 ---'
printf '  服务: '; systemctl --user show -p ActiveState -p SubState --value ivfc-s2-collect.service | paste -sd/
tail -n 200 "$ROOT/autopilot_collect/collect_s2_expand.log" 2>/dev/null | grep -oE '\[[0-9]+/194\] [^ ]+' | tail -1 | sed 's/^/  当前: /'
printf '  完成: '; grep -rh '"driving_status"' "$L"/[0-9][0-9][0-9]_*/session.json 2>/dev/null \
  | sed -E 's/.*"driving_status": *"([^"]+)".*/\1/' | grep -v null | sort | uniq -c \
  | awk '{printf "%s=%s ",$2,$1} END{print ""}'
printf '  特征: '; find "$L/features" -name '*.pt' 2>/dev/null | wc -l | sed 's/^/          /;s/$/ 个 .pt/'

echo '--- 工作站采集 ---'
$SSH "printf '  服务: '; systemctl --user show -p ActiveState -p SubState --value ivfc-ws-collect.service | paste -sd/; tail -n 100 '$WLOG' 2>/dev/null | grep -oE '\[[0-9]+/106\] [^ ]+' | tail -1 | sed 's/^/  当前: /'; printf '  完成: '; grep -rh '\"driving_status\"' '$W'/[0-9][0-9][0-9]_*/session.json 2>/dev/null | sed -E 's/.*\"driving_status\": *\"([^\"]+)\".*/\1/' | sort | uniq -c | awk '{printf \"%s=%s \",\$2,\$1} END{print \"\"}'; df -h / /media/root1/fa7919b0-3b1a-42ed-b910-1df21677c58b /media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71 2>/dev/null | tail -3 | sed 's/^/  /'"

echo '--- 面板 ---'
echo '  本地双端: file:///home/husky/IdeaProjects/ivfc2026/Open_Docker/tools/dual_progress.html'
echo '  工作站单页: file:///home/husky/IdeaProjects/ivfc2026/Open_Docker/tools/ws_window.html'
echo
