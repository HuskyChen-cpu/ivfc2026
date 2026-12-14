#!/usr/bin/env bash
# 一条命令看工作站 containerd 迁移 + 采集启动：bash tools/check_ws_migration.sh
D=/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/ws_collect
S=(ssh -o BatchMode=yes -o ConnectTimeout=6 root1@192.168.50.2)
printf '\n===== %s =====\n' "$(date '+%F %T')"
"${S[@]}" "
printf 'A13110\n' | sudo -S -p '' du -sh /media/root1/fa7919b0-3b1a-42ed-b910-1df21677c58b/containerd 2>/dev/null | sed 's/^/  已搬: /'
ps -eo pid,etime,cmd | grep '[r]sync -a /var/lib/containerd' | head -1 | sed 's/^/  rsync: /'
echo '  --- 迁移日志 ---'; tail -5 $D/ivfc_move_containerd.log 2>/dev/null | sed 's/^/  /'
echo '  --- 收尾日志 ---'; tail -10 $D/ivfc_after_containerd.log 2>/dev/null | sed 's/^/  /'
echo '  --- 根盘 ---'; df -h / | tail -1 | sed 's/^/  /'
echo -n '  containerd: '; ls -ld /var/lib/containerd 2>/dev/null | awk '{print \$1,\$NF}'
echo -n '  采集服务: '; systemctl --user show -p ActiveState -p SubState --value ivfc-ws-collect.service | paste -sd/
echo -n '  进度页: '; ls -l --time-style=+%T $D/ws_progress.html 2>/dev/null | awk '{print \$6,\$7}' || echo null
echo '  --- 采集日志 ---'; tail -3 $D/ws_collect.log 2>/dev/null | sed 's/^/  /'
"
echo '  面板(工作站屏幕): file:///media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/ws_collect/ws_progress.html'
echo
