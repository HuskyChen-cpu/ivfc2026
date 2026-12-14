#!/usr/bin/env bash
# usb_inspect.sh —— 只读收集【本机】USB / 网络信息，用于判断 USB 线被识别成什么。
# 用法：bash tools/usb_inspect.sh
# 注意：本脚本不修改任何系统配置（不 modprobe、不 ip、不 ethtool 写操作）。
#       工作站请用 SSH 执行同样的只读命令（见 docs/USB_LINK.md）。

set -u

hr() { printf '\n===== %s =====\n' "$*"; }

hr "时间 / 主机"
date 2>/dev/null || true
printf 'HOST=%s USER=%s\n' "$(hostname 2>/dev/null || echo '?')" "${USER:-?}"

hr "lsusb（设备清单）"
lsusb 2>&1 || echo "(lsusb 不可用)"

hr "lsusb -t（拓扑与驱动）"
lsusb -t 2>&1 || echo "(lsusb -t 不可用)"

hr "ip -br addr / link"
ip -br addr 2>&1 || echo "(ip 不可用)"
ip -br link 2>&1 || true

hr "sysfs 协商速率（speed=-1 表示非物理网卡/虚拟接口）"
for i in /sys/class/net/*; do
    [ -e "$i/speed" ] || continue
    printf '%-40s %s\n' "$i" "$(cat "$i/speed" 2>/dev/null)"
done

hr "USB 网络相关内核模块（rndis / cdc_ether / ax88179 / asix / usbnet / r8152）"
lsmod 2>/dev/null | grep -E 'rndis|cdc_ether|ax88179|asix|usbnet|r8152|cdc_ncm|cdc_mbim' || echo "(未加载相关模块)"

hr "USB 设备 sysfs（VID:PID / 设备 class）"
for d in /sys/bus/usb/devices/[0-9]*; do
    [ -f "$d/idVendor" ] || continue
    printf '%s  %s:%s  class=%s  product=%s\n' \
        "$(basename "$d")" \
        "$(cat "$d/idVendor" 2>/dev/null)" \
        "$(cat "$d/idProduct" 2>/dev/null)" \
        "$(cat "$d/bDeviceClass" 2>/dev/null)" \
        "$(cat "$d/product" 2>/dev/null | tr -d '\n')"
done

hr "最近内核日志中的 USB / 网卡事件（可能需要 root）"
(dmesg 2>/dev/null | tail -40 | grep -Ei 'usb|rndis|cdc|eth|ax88179|r815|asix' ) || echo "(无权限或无相关日志)"

hr "完成 —— 本脚本为只读检查，未做任何更改"
