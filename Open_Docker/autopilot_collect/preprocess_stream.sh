#!/usr/bin/env bash
# Phase 1 Task 1.3：本地特征提取（数据瘦身 90%）。
#
# 只读原始采集目录：调用 tools/precompute_automot_features.py 生成 .pt 特征，
# 调用 tools/build_automot_index.py 生成完整索引，再用轻量工具压成只含
# feature / label_id / frame_window 的 JSONL，并打印磁盘统计与 PASS/WARN。
# 本脚本不删除任何原始文件、不连工作站、不启动仿真。
#
# 环境变量：
#   EXPERT_JSONL  默认 S1-0001 完整范式数据
#   OUT_DIR       默认 data/precomputed/<case>（<case> 取 case.json 的 case_id）
#   STRIDE        默认 10（20Hz -> 2Hz 抽帧）
#   DRY_RUN       默认 0；=1 时只打印命令与预估，不写盘
# 可选调参：HISTORY_FRAMES / BEV_SIZE / HISTORY_H / HISTORY_W / CAMERA_ID / PYTHON
set -euo pipefail
# DRY_RUN 也必须零写盘：禁止 Python 在 tools/__pycache__ 落 .pyc
export PYTHONDONTWRITEBYTECODE=1

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OPEN_DOCKER="$(cd "$HERE/.." && pwd)"
TOOLS="$OPEN_DOCKER/tools"
PRECOMPUTE="$TOOLS/precompute_automot_features.py"
INDEXER="$TOOLS/build_automot_index.py"
UTILS="$TOOLS/preprocess_stream_utils.py"
PYTHON="${PYTHON:-python3}"
# AutoMoT 适配器/官方 backbone 依赖 mot.* 与 sdk.*；按工作区路径显式补齐。
export PYTHONPATH="$OPEN_DOCKER/third_party/AutoMoT-release:$OPEN_DOCKER/sdk/examples:${PYTHONPATH:-}"
export IVFC_BEV_ADAPTER="${IVFC_BEV_ADAPTER:-$OPEN_DOCKER/third_party/AutoMoT-release/Automot/mot/modeling/bev_encoder/ivfc_bev_adapter.py}"

EXPERT_JSONL="${EXPERT_JSONL:-$HERE/runs/full-20261130T031720/0001-S1-0001/evaluation/case/autopilot/expert.jsonl}"
OUT_DIR="${OUT_DIR:-}"
STRIDE="${STRIDE:-10}"
HISTORY_FRAMES="${HISTORY_FRAMES:-4}"
BEV_SIZE="${BEV_SIZE:-256}"
HISTORY_H="${HISTORY_H:-256}"
HISTORY_W="${HISTORY_W:-512}"
CAMERA_ID="${CAMERA_ID:-front}"
BEV_MODE="${BEV_MODE:-official1ch}"
DRY_RUN="${DRY_RUN:-0}"

die() { echo "ERROR: $*" >&2; exit 2; }
print_cmd() { printf '[cmd]'; printf ' %q' "$@"; printf '\n'; }

for tool in "$PRECOMPUTE" "$INDEXER" "$UTILS"; do
  [[ -f "$tool" ]] || die "缺少工具脚本：$tool"
done
command -v "$PYTHON" >/dev/null 2>&1 || die "找不到 Python：$PYTHON"
[[ -f "$EXPERT_JSONL" ]] || die "找不到 expert.jsonl：$EXPERT_JSONL"
[[ "$STRIDE" =~ ^[1-9][0-9]*$ ]] || die "STRIDE 必须是 >=1 的整数，实际：$STRIDE"
[[ "$HISTORY_FRAMES" =~ ^[1-9][0-9]*$ ]] || die "HISTORY_FRAMES 必须是 >=1 的整数"
[[ "$BEV_SIZE" =~ ^[1-9][0-9]*$ ]] || die "BEV_SIZE 必须是 >=1 的整数"
[[ "$HISTORY_H" =~ ^[1-9][0-9]*$ && "$HISTORY_W" =~ ^[1-9][0-9]*$ ]] \
  || die "HISTORY_H / HISTORY_W 必须是 >=1 的整数"
[[ "$DRY_RUN" == 0 || "$DRY_RUN" == 1 ]] || die "DRY_RUN 只能是 0 或 1"
[[ "$BEV_MODE" == official1ch || "$BEV_MODE" == ivfc6ch ]] \
  || die "BEV_MODE 只能是 official1ch 或 ivfc6ch，实际：$BEV_MODE"
if [[ "$BEV_MODE" == ivfc6ch ]]; then BEV_CHANNELS=6; else BEV_CHANNELS=1; fi

# 原始目录 = autopilot 目录（raw/ + cameras/ + expert.jsonl）
ORIG_DIR="$(cd "$(dirname "$EXPERT_JSONL")" && pwd)"
EXPERT_JSONL="$ORIG_DIR/$(basename "$EXPERT_JSONL")"

# 默认输出目录名：优先 case.json 的 case_id，回退到采集目录名
CASE_NAME=''
MANIFEST="$(dirname "$ORIG_DIR")/case.json"
if [[ -f "$MANIFEST" ]]; then
  CASE_NAME="$(sed -n 's/.*"case_id"[[:space:]]*:[[:space:]]*"\([^"]*\)".*/\1/p' \
    "$MANIFEST" | head -n 1)"
fi
if [[ -z "$CASE_NAME" || "$CASE_NAME" == / ]]; then
  CASE_NAME="$(basename "$(dirname "$(dirname "$(dirname "$ORIG_DIR")")")")"
fi
[[ -n "$CASE_NAME" && "$CASE_NAME" != / ]] || CASE_NAME='case'
if [[ -z "$OUT_DIR" ]]; then
  OUT_DIR="$HERE/data/precomputed/$CASE_NAME"
fi

FULL_INDEX="$OUT_DIR/index.full.jsonl"
LIGHT_INDEX="$OUT_DIR/index.jsonl"

# 目录字节数：优先 du -sb（精确），兼容没有 -b 的 du
dir_bytes() {
  local path="$1"
  local bytes
  if bytes="$(du -sb -- "$path" 2>/dev/null | awk '{print $1}')" \
      && [[ -n "$bytes" ]]; then
    printf '%s' "$bytes"
  else
    du -sk -- "$path" | awk '{print $1 * 1024}'
  fi
}

ESTIMATE_ARGS=(estimate --expert "$EXPERT_JSONL" --stride "$STRIDE"
  --history-frames "$HISTORY_FRAMES" --bev-size "$BEV_SIZE"
  --bev-channels "$BEV_CHANNELS"
  --history-h "$HISTORY_H" --history-w "$HISTORY_W")
PRECOMPUTE_ARGS=("$EXPERT_JSONL" -o "$OUT_DIR" --stride "$STRIDE"
  --history-frames "$HISTORY_FRAMES" --camera-id "$CAMERA_ID"
  --bev-mode "$BEV_MODE"
  --bev-size "$BEV_SIZE" --history-size "$HISTORY_H" "$HISTORY_W")
if [[ "$DRY_RUN" == 1 ]]; then
  PRECOMPUTE_ARGS+=(--dry-run)
fi
# 关掉 split（1/0/0 之和为 1），避免重复索引；image-root 指向原始目录
INDEX_ARGS=("$EXPERT_JSONL" -o "$FULL_INDEX" --feature-dir "$OUT_DIR"
  --feature-root "$OUT_DIR" --image-root "$ORIG_DIR" --stride "$STRIDE"
  --history-frames "$HISTORY_FRAMES" --camera-id "$CAMERA_ID"
  --train-ratio 1 --val-ratio 0 --test-ratio 0)
SLIM_ARGS=(slim --input "$FULL_INDEX" --output "$LIGHT_INDEX")

echo "[preprocess_stream] case=$CASE_NAME stride=$STRIDE history=$HISTORY_FRAMES bev=$BEV_MODE"
echo "[preprocess_stream] original=$ORIG_DIR"
echo "[preprocess_stream] out=$OUT_DIR"
echo "[preprocess_stream] dry_run=$DRY_RUN"

if [[ "$DRY_RUN" == 1 ]]; then
  # 只打印将执行的命令与预估；下面所有调用均为只读。
  echo '[dry-run] 以下命令仅展示，不会写盘：'
  print_cmd "$PYTHON" "$PRECOMPUTE" "${PRECOMPUTE_ARGS[@]}"
  print_cmd "$PYTHON" "$INDEXER" "${INDEX_ARGS[@]}"
  print_cmd "$PYTHON" "$UTILS" "${SLIM_ARGS[@]}"
  echo '[dry-run] 预估（只读 expert.jsonl；.pt 大小按张量形状估算）：'
  "$PYTHON" "$UTILS" "${ESTIMATE_ARGS[@]}"
  ORIG_BYTES="$(dir_bytes "$ORIG_DIR")"
  EST_FEATURE_BYTES="$("$PYTHON" "$UTILS" "${ESTIMATE_ARGS[@]}" --field feature_bytes)"
  EST_JSONL_LINES="$("$PYTHON" "$UTILS" "${ESTIMATE_ARGS[@]}" --field jsonl_lines)"
  "$PYTHON" "$UTILS" report --original-bytes "$ORIG_BYTES" \
    --feature-bytes "$EST_FEATURE_BYTES" --jsonl-lines "$EST_JSONL_LINES" \
    --estimated --original-path "$ORIG_DIR" \
    --feature-path "$OUT_DIR (projected)" --jsonl-path "$LIGHT_INDEX (projected)"
  echo '[DRY-RUN] 未创建/修改任何目录或文件；真实执行请设 DRY_RUN=0。'
  exit 0
fi

mkdir -p "$OUT_DIR"
echo '[run] (1/3) 预计算 .pt 特征...'
print_cmd "$PYTHON" "$PRECOMPUTE" "${PRECOMPUTE_ARGS[@]}"
"$PYTHON" "$PRECOMPUTE" "${PRECOMPUTE_ARGS[@]}"

echo '[run] (2/3) 生成完整索引 JSONL...'
print_cmd "$PYTHON" "$INDEXER" "${INDEX_ARGS[@]}"
"$PYTHON" "$INDEXER" "${INDEX_ARGS[@]}"

echo '[run] (3/3) 压缩为轻量 JSONL（feature / label_id / frame_window）...'
print_cmd "$PYTHON" "$UTILS" "${SLIM_ARGS[@]}"
"$PYTHON" "$UTILS" "${SLIM_ARGS[@]}"
[[ -f "$LIGHT_INDEX" ]] || die "轻量索引未生成：$LIGHT_INDEX"

ORIG_BYTES="$(dir_bytes "$ORIG_DIR")"
FEAT_BYTES="$(dir_bytes "$OUT_DIR")"
JSONL_LINES="$(wc -l < "$LIGHT_INDEX" | tr -d '[:space:]')"
"$PYTHON" "$UTILS" report --original-bytes "$ORIG_BYTES" \
  --feature-bytes "$FEAT_BYTES" --jsonl-lines "$JSONL_LINES" \
  --original-path "$ORIG_DIR" --feature-path "$OUT_DIR" --jsonl-path "$LIGHT_INDEX"
echo '[done] 原始数据保持只读，未做任何删除。'
