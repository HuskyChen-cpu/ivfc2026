#!/usr/bin/env bash
# IVFC Autopilot「完整输入范式」单 case 采集测试。
# 用新镜像 autocar-environment:autopilot-full-v1（镜像 ENV 中 RAW+JPEG dump 全开），
# 调用 controller.py --mode single 只跑一个 case，退出后输出完整容量统计。
#
# 约束：不构建镜像、不删除任何东西、不 pkill、不动其他容器。
# 若 controller.py 失败，本脚本仍会打印统计，然后原样返回其退出码。
set -euo pipefail

CALLER_PWD=$PWD
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"     # Open_Docker

PYTHON=${PYTHON:-python3}
ENV_IMAGE=${ENV_IMAGE:-autocar-environment:autopilot-full-v1}
AGENT_IMAGE=${AGENT_IMAGE:-myteam/model:sft-collect-v1}
# TODO: 等容量估算子代理确认「中等帧数」case 后替换默认值（当前 S1-0001 约 455 帧）。
CASE_ID=${CASE_ID:-S1-0001}
TIMEOUT=${TIMEOUT:-1200}
OUT_DIR=${OUT_DIR:-"$HERE/runs/full-$(date +%Y%m%dT%H%M%S)"}
VIEW=${VIEW:-none}

die() { printf 'ERROR: %s\n' "$*" >&2; exit 2; }

[[ -n "$CASE_ID" ]] || die "CASE_ID 不能为空"
[[ "$TIMEOUT" =~ ^[0-9]+([.][0-9]+)?$ ]] || die "TIMEOUT 必须是正数（当前=$TIMEOUT）"
case "$VIEW" in
  none|front|topdown|both) ;;
  *) die "VIEW 只能是 none/front/topdown/both" ;;
esac
command -v "$PYTHON" >/dev/null 2>&1 || die "PYTHON 不可用：$PYTHON"

# controller.py 要求 --output 是全新的目录。
[[ "$OUT_DIR" != /* ]] && OUT_DIR="$CALLER_PWD/$OUT_DIR"
[[ -e "$OUT_DIR" ]] && die "输出目录已存在，controller.py 会拒绝：$OUT_DIR"
mkdir -p "$(dirname "$OUT_DIR")"

docker image inspect "$ENV_IMAGE" >/dev/null 2>&1 || \
  die "找不到环境镜像 $ENV_IMAGE；请先运行 bash autopilot_collect/build_full.sh"

# df 前后对比：观测 OUT_DIR 所在文件系统（raw dump 写在这里）。
DISK_FS="$(dirname "$OUT_DIR")"
disk_avail_bytes() { df -P -B1 "$DISK_FS" 2>/dev/null | awk 'NR==2 {print $4}' || true; }
DISK_BEFORE="$(disk_avail_bytes)"
[[ -n "$DISK_BEFORE" ]] || die "无法读取磁盘剩余空间：$DISK_FS"

echo "CASE_ID=$CASE_ID TIMEOUT=$TIMEOUT VIEW=$VIEW"
echo "ENV_IMAGE=$ENV_IMAGE AGENT_IMAGE=$AGENT_IMAGE"
echo "镜像内 ENV：COLLECT=1 BACKEND=basic_agent CAMERAS=front DUMP_RAW=1 DUMP_CAMERAS=1"
echo "输出目录：$OUT_DIR"
echo "磁盘（开始前）：$(df -h "$DISK_FS" 2>/dev/null | awk 'NR==2 {print "avail=" $4 ", used=" $5}' || true)"

cd "$ROOT"
rc=0
"$PYTHON" -u controller.py \
  --environment-image "$ENV_IMAGE" \
  --agent-image "$AGENT_IMAGE" \
  --mode single \
  --case "$CASE_ID" \
  --skip-check \
  --view "$VIEW" \
  --timeout "$TIMEOUT" \
  --output "$OUT_DIR" || rc=$?

# ---------------- 采集后统计 ----------------
CASE_DIR="$OUT_DIR/0001-$CASE_ID"
AUTO_DIR="$CASE_DIR/evaluation/case/autopilot"
EXPERT="$AUTO_DIR/expert.jsonl"
RAW_DIR="$AUTO_DIR/raw"
CAM_DIR="$AUTO_DIR/cameras"

count_files() {
  local dir="$1" pattern="$2"
  if [[ -d "$dir" ]]; then
    find "$dir" -type f -name "$pattern" 2>/dev/null | wc -l || true
  else
    printf '0\n'
  fi
}
bytes_of() {
  local path="$1" out
  if [[ -e "$path" ]]; then
    out=$(du -sb "$path" 2>/dev/null | awk '{print $1}' || true)
    printf '%s\n' "${out:-0}"
  else
    printf '0\n'
  fi
}
human_of() {
  local path="$1" out
  if [[ -e "$path" ]]; then
    out=$(du -sh "$path" 2>/dev/null | awk '{print $1}' || true)
    printf '%s\n' "${out:-0}"
  else
    printf '0\n'
  fi
}

expert_lines=0
if [[ -f "$EXPERT" ]]; then
  expert_lines=$(wc -l < "$EXPERT")
fi
raw_count=$(count_files "$RAW_DIR" '*.npz')
raw_bytes=$(bytes_of "$RAW_DIR")
cam_count=$(count_files "$CAM_DIR" '*.jpg')
cam_bytes=$(bytes_of "$CAM_DIR")
whole_bytes=$(bytes_of "$OUT_DIR")

DISK_AFTER="$(disk_avail_bytes)"
[[ -n "$DISK_AFTER" ]] || DISK_AFTER=0

echo
echo "===== 采集统计（单 case：$CASE_ID；controller.py 退出码=$rc）====="
echo "输出目录：$OUT_DIR"
echo "expert 行数：$expert_lines  ($EXPERT)"
echo "raw npz 数量：$raw_count  总大小：$(human_of "$RAW_DIR") ($raw_bytes bytes)  $RAW_DIR"
echo "cameras jpg 数量：$cam_count  总大小：$(human_of "$CAM_DIR") ($cam_bytes bytes)  $CAM_DIR"
echo "整目录 du：$(human_of "$OUT_DIR") ($whole_bytes bytes)"
awk -v a="$DISK_BEFORE" -v b="$DISK_AFTER" 'BEGIN {
  printf "磁盘 avail 前：%d bytes\n磁盘 avail 后：%d bytes\n", a, b
  printf "磁盘净消耗（df 前后对比）：%.2f GiB (%d bytes)\n", (a-b)/1024/1024/1024, a-b
}'
df -h "$DISK_FS"
echo
echo "后续预计算（离线，不跑仿真；把 expert.jsonl 连同同目录 raw/、cameras/ 一起读）："
echo "  cd $ROOT"
echo "  $PYTHON tools/precompute_automot_features.py \"$EXPERT\" -o \"$OUT_DIR/features\" --stride 10 --dry-run"

exit "$rc"
