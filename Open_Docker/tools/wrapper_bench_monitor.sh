#!/bin/bash
# 采样 GPU 利用率/显存、wrapper 进程 RSS/CPU、worker 数、主机内存/swap。
WS=/home/root1/桌面/autocar/Open_Docker
LOG="$WS/sft_wrapper_bench_monitor.log"
: > "$LOG"
while true; do
  TS=$(date "+%H:%M:%S")
  GPU=$(nvidia-smi --query-gpu=utilization.gpu,memory.used,power.draw,clocks.sm --format=csv,noheader 2>/dev/null | head -1)
  PROCS=$(ps -eo pid,ppid,pcpu,rss,args | grep "ivfc_dataloader_wrapper.py" | grep -v grep)
  TOTAL_RSS=$(printf "%s\n" "$PROCS" | awk '{s+=$4} END{print int(s/1024)}')
  NPROC=$(printf "%s\n" "$PROCS" | grep -c .)
  CPU=$(printf "%s\n" "$PROCS" | awk '{s+=$3} END{printf "%.1f", s}')
  MEM=$(LC_ALL=C free -m | awk '/^Mem:/{printf "used=%dMi avail=%dMi", $3, $7}')
  SWAP=$(LC_ALL=C free -m | awk '/^Swap:/{printf "used=%dMi", $3}')
  echo "[$TS] GPU:$GPU | wrapper_procs=$NPROC sumRSS=${TOTAL_RSS}Mi cpu=${CPU}% | $MEM | swap $SWAP" >> "$LOG"
  printf "%s\n" "$PROCS" | awk -v t="$TS" '{print "[" t "] proc pid=" $1 " ppid=" $2 " cpu=" $3 "% rss=" int($4/1024) "Mi"}' >> "$LOG"
  sleep 3
done
