#!/usr/bin/env bash
# 把工作站代码/数据/权重备份到本机，按用途分目录；只 rsync，不删源文件。
set -u
WS='root1@192.168.50.2'
SRC='/home/root1/桌面/autocar/Open_Docker'
DATA='/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets'
DST=/home/husky/IdeaProjects/ivfc2026/backup_ws
LOG=/tmp/opencode/backup_ws.log
mkdir -p "$DST"/{code,data,weights,docs}
say(){ echo "[$(date '+%F %T')] $*" >> "$LOG"; }

say '=== START ==='
say 'code'
mkdir -p "$DST/code"/{third_party,sdk,tools,autopilot_collect,running,configs}
rsync -a --include='*/' --include='*.py' --include='*.sh' --include='*.yaml' --include='*.json' --include='*.md' --exclude='*' \
  "$WS:$SRC/third_party/" "$DST/code/third_party/" >>"$LOG" 2>&1
rsync -a --exclude='__pycache__' "$WS:$SRC/sdk/" "$DST/code/sdk/" >>"$LOG" 2>&1
rsync -a --exclude='__pycache__' "$WS:$SRC/tools/" "$DST/code/tools/" >>"$LOG" 2>&1
mkdir -p "$DST/code/autopilot_collect"
rsync -a --exclude='runs' --exclude='closed_loop_runs' --exclude='__pycache__' \
  "$WS:$SRC/autopilot_collect/" "$DST/code/autopilot_collect/" >>"$LOG" 2>&1
[ -d "$SRC/running" ] && rsync -a "$WS:$SRC/running/" "$DST/code/running/" >>"$LOG" 2>&1 || true

say 'sft_data'
rsync -a "$WS:$SRC/sft_data/" "$DST/data/sft_data/" >>"$LOG" 2>&1

say 'ws_collect (largest)'
rsync -a --exclude='__pycache__' "$WS:$DATA/ws_collect/" "$DST/data/ws_collect/" >>"$LOG" 2>&1

say 'weights: best_r11'
rsync -a "$WS:$DATA/best_r11/" "$DST/weights/best_r11/" >>"$LOG" 2>&1
say 'weights: r11_merged 13G'
rsync -a "$WS:$DATA/merged_checkpoints/r11_merged/" "$DST/weights/r11_merged/" >>"$LOG" 2>&1
say 'weights: r12_merged 13G'
rsync -a "$WS:$DATA/merged_checkpoints/r12_merged/" "$DST/weights/r12_merged/" >>"$LOG" 2>&1
say 'weights: base_checkpoints 13G'
rsync -a "$WS:$DATA/base_checkpoints/" "$DST/weights/base_checkpoints/" >>"$LOG" 2>&1
say 'weights: sft_out_r12 snapshot (live, may need re-copy)'
mkdir -p "$DST/weights/sft_out_r12_snapshot"
rsync -a "$WS:$SRC/sft_out_r12/" "$DST/weights/sft_out_r12_snapshot/" >>"$LOG" 2>&1

say 'closed loop results r12_first'
mkdir -p "$DST/data/closed_loop_results"
rsync -a "$WS:$DATA/closed_loop_results/r12_first/" "$DST/data/closed_loop_results/r12_first/" >>"$LOG" 2>&1 || true

say 'docs/reports'
rsync -a "$WS:$SRC/docs/" "$DST/docs/" >>"$LOG" 2>&1 || true

# manifest
{
  echo '# 工作站备份 manifest'
  echo "生成时间: $(date '+%F %T')"
  echo "源: root1@192.168.50.2:$SRC + $DATA"
  echo '## 目录'
  du -sh "$DST"/* "$DST"/*/* 2>/dev/null | sort -h | tail -25
  echo '## 注意'
  echo '- sft_out_r12_snapshot 是训练进行中的快照，训练结束后需重新 rsync 一次最终权重。'
  echo '- 所有文件为副本，源端未删除、未修改。'
} > "$DST/BACKUP_MANIFEST.md"
say '=== DONE ==='
