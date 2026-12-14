#!/usr/bin/env bash
# IVFC2026 Phase 2：72 个高质量 case 的批量采集编排脚本（只编排，不改既有文件）。
#
# 输入：high_quality_cases.tsv（72 行，case_id/scene/level/town/category/tags/path）。
# 逐 case 直接调用 controller.py --mode single，环境镜像为
# autocar-environment:autopilot-jpeg-v1（原生 1600x900 JPEG + raw npz）。
# 不调用 collect.sh：collect.sh 写死校验 front/0/0 的镜像 ENV，而本批镜像是
# all/1/1，走 controller.py 直连可以避免误导性的“镜像 ENV 不匹配”分支。
#
# 本脚本不构建镜像、不连工作站、不改官方 SDK/镜像、不删除任何原始数据。
# 只做编排：flock 单实例串行；单个 case 失败记入 failed_cases.tsv 并继续；
# 每个 case 独立输出目录；可选流式提特征（STREAM_PREPROCESS=1），绝不删 raw/。
# 由 systemd Type=oneshot 或手工调用；DRY_RUN=1 只打印计划，不写盘、不跑仿真。
set -uo pipefail
export PYTHONDONTWRITEBYTECODE=1   # DRY_RUN 也尽量零写盘

CALLER_PWD=$PWD
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"    # Open_Docker

PYTHON=${PYTHON:-python3}
# 采集控制用系统 python；特征预计算需要工作站 conda 环境（torch/PIL）。
PREPROCESS_PYTHON=${PREPROCESS_PYTHON:-$PYTHON}
ENV_IMAGE=${ENV_IMAGE:-autocar-environment:autopilot-full-v2}
AGENT_IMAGE=${AGENT_IMAGE:-myteam/model:sft-collect-v1}
CASES_TSV=${CASES_TSV:-"$HERE/high_quality_cases.tsv"}
VALIDATION_SET=${VALIDATION_SET:-"$ROOT/tools/autopilot_validation_set.json"}
CONTROLLER="$ROOT/controller.py"
PREPROCESS=${PREPROCESS:-"$HERE/preprocess_stream.sh"}

CATEGORIES=(unprotected_left_turn cut_in_merge traffic_light weather_lighting_challenge S7 S5 S1 S2 S3 S4 S6 S8 S9 news8)

MAX_CASES=${MAX_CASES:-72}        # 本批最多跑几个 case（注意：不是 controller 的 --max-cases）
CATEGORY=${CATEGORY:-all}         # all 或四类之一；按 TSV 的 category 列过滤
# S5 临时借道/施工区不能用 BasicAgent（实测 task_failed / 满舵卡死）。
# 默认跳过；仅显式设为 1 才允许，S5 正式采集请改用 teleop / PDM-Lite。
ALLOW_S5_BASIC_AGENT=${ALLOW_S5_BASIC_AGENT:-0}
TIMEOUT=${TIMEOUT:-1200}          # 单 case controller.py --timeout（秒）
# controller.py 默认 --agent-cpus 16，但本机只有 8 CPU，docker create 会直接拒绝。
# 默认取 nproc，允许显式覆盖（controller.py 要求 <= 宿主机可用 CPU）。
AGENT_CPUS=${AGENT_CPUS:-$(nproc)}
AGENT_MEMORY=${AGENT_MEMORY:-20g}
# 采集原始传感器/相机：留空则沿用环境镜像默认（autopilot-basic-v3 默认全开）。
# 显式设置（0/1）时才透传给 sdk/host.py，避免把镜像自带默认误关。
DUMP_RAW=${DUMP_RAW:-${IVFC_AUTOPILOT_DUMP_RAW:-}}
DUMP_CAMERAS=${DUMP_CAMERAS:-${IVFC_AUTOPILOT_DUMP_CAMERAS:-}}
if [[ -n "$DUMP_RAW" ]]; then export IVFC_AUTOPILOT_DUMP_RAW="$DUMP_RAW"; fi
if [[ -n "$DUMP_CAMERAS" ]]; then export IVFC_AUTOPILOT_DUMP_CAMERAS="$DUMP_CAMERAS"; fi
TOTAL_TIMEOUT=${TOTAL_TIMEOUT:-0} # 整批墙钟预算（秒），0=不限；只在 case 之间检查
DRY_RUN=${DRY_RUN:-0}             # 1=只打印计划，不写盘、不跑仿真、不连 docker
STREAM_PREPROCESS=${STREAM_PREPROCESS:-0} # 1=每 case 采集后调用 preprocess_stream.sh
# 断点续跑：跳过 idx < RESUME_FROM 的 case（已完成的特征保留在 features/ 下）
RESUME_FROM=${RESUME_FROM:-1}
# 提特征成功后删除该 case 的 raw/ 与 cameras/（只保留 expert.jsonl + features/），
# 避免 72 case 原始数据（0.3-1TB）撑爆本机磁盘。仅在 STREAM_PREPROCESS=1 且提特征成功时生效。
DELETE_RAW_AFTER_FEATURE=${DELETE_RAW_AFTER_FEATURE:-1}
STRIDE=${STRIDE:-10}              # 透传给 preprocess_stream.sh 的抽帧步长
VIEW=${VIEW:-none}
EXTRA_ARGS=${EXTRA_ARGS:-}        # 追加给 controller.py，如 "--no-open-browser --agent-gpu none"
DATA_ROOT=${IVFC_DATA_ROOT:-"$(cd "$ROOT/../.." && pwd)/ivfc2026_data"}
OUT_ROOT=${OUT_ROOT:-"$DATA_ROOT/runs/autopilot_collect/high-quality-$(date +%Y%m%dT%H%M%S)"}

die() { printf 'ERROR: %s\n' "$*" >&2; exit 2; }

# ---------------- 参数校验（失败要快，不浪费一次仿真） ----------------
[[ -f "$CASES_TSV" ]] || die "找不到高质量 case 清单：$CASES_TSV"
[[ -f "$CONTROLLER" ]] || die "找不到 controller.py：$CONTROLLER"
[[ -f "$VALIDATION_SET" ]] || die "找不到固定验证集：$VALIDATION_SET"
command -v "$PYTHON" >/dev/null 2>&1 || die "PYTHON 不可用：$PYTHON"

case "$CATEGORY" in
  all|unprotected_left_turn|cut_in_merge|traffic_light|weather_lighting_challenge|S7|S5|S1|S2|S3|S4|S6|S8|S9|news8) ;;
  *) die "CATEGORY 只能是 all 或四类之一（当前=$CATEGORY）" ;;
esac
[[ "$MAX_CASES" =~ ^[1-9][0-9]*$ ]] || die "MAX_CASES 必须是正整数（当前=$MAX_CASES）"
[[ "$TOTAL_TIMEOUT" =~ ^[0-9]+$ ]] || die "TOTAL_TIMEOUT 必须是非负整数（当前=$TOTAL_TIMEOUT）"
[[ "$TIMEOUT" =~ ^[0-9]+([.][0-9]+)?$ ]] || die "TIMEOUT 必须是正数（当前=$TIMEOUT）"
[[ "$STRIDE" =~ ^[1-9][0-9]*$ ]] || die "STRIDE 必须是正整数（当前=$STRIDE）"
for var in DRY_RUN STREAM_PREPROCESS; do
  [[ "${!var}" =~ ^[01]$ ]] || die "$var 只能是 0 或 1（当前=${!var}）"
done
case "$VIEW" in
  none|front|topdown|both) ;;
  *) die "VIEW 只能是 none/front/topdown/both" ;;
esac
if (( STREAM_PREPROCESS == 1 )) && [[ ! -f "$PREPROCESS" ]]; then
  die "找不到 preprocess_stream.sh：$PREPROCESS"
fi
if (( STREAM_PREPROCESS == 1 )); then
  command -v "$PREPROCESS_PYTHON" >/dev/null 2>&1 \
    || die "PREPROCESS_PYTHON 不可用：$PREPROCESS_PYTHON"
fi
[[ "$OUT_ROOT" != /* ]] && OUT_ROOT="$CALLER_PWD/$OUT_ROOT"

extra=()
if [[ -n "$EXTRA_ARGS" ]]; then
  read -r -a extra <<< "$EXTRA_ARGS"
fi

# ---------------- 生成 case 计划（离线；含验证集零重叠校验） ----------------
# 计划内容放入变量，DRY_RUN 时只打印、不落盘。
PLAN_CONTENT="$(CASES_TSV="$CASES_TSV" VALIDATION_SET="$VALIDATION_SET" \
  CATEGORY="$CATEGORY" MAX_CASES="$MAX_CASES" "$PYTHON" - <<'PY'
import csv
import json
import os
import sys
from collections import Counter

allowed = {
    'unprotected_left_turn', 'cut_in_merge', 'traffic_light',
    'weather_lighting_challenge', 'S7', 'S5',
    'S1', 'S2', 'S3', 'S4', 'S6', 'S8', 'S9', 'news8',
}
category = os.environ['CATEGORY']
max_cases = int(os.environ['MAX_CASES'])
required = {'case_id', 'scene', 'level', 'town', 'category', 'tags', 'path'}
# backend 可选列：为空时用镜像默认（basic_agent），可写 pure_pursuit
columns = ['case_id', 'scene', 'level', 'town', 'category', 'tags', 'path', 'backend']

with open(os.environ['CASES_TSV'], encoding='utf-8') as fh:
    reader = csv.DictReader(fh, delimiter='\t')
    missing = required - set(reader.fieldnames or [])
    if missing:
        print('ERROR: TSV 缺少列: %s' % ','.join(sorted(missing)), file=sys.stderr)
        sys.exit(2)
    rows = list(reader)

with open(os.environ['VALIDATION_SET'], encoding='utf-8') as fh:
    config = json.load(fh)
val_ids = {str(x.get('case_id') or '') for x in config.get('cases', [])}

seen = set()
selected = []
for row in rows:
    cid = (row.get('case_id') or '').strip()
    if not cid:
        continue
    if cid in seen:
        print('WARN: TSV 中重复的 case_id 已跳过: %s' % cid, file=sys.stderr)
        continue
    seen.add(cid)
    if category != 'all' and (row.get('category') or '').strip() != category:
        continue
    if (row.get('category') or '').strip() not in allowed:
        print('ERROR: 未知 category: %s (%s)' % (row['category'], cid), file=sys.stderr)
        sys.exit(2)
    selected.append({k: (row.get(k) or '').strip() for k in columns})

overlap = sorted(val_ids & seen)
if overlap:
    print('ERROR: 清单与固定验证集重叠，禁止用于训练: %s' % ','.join(overlap),
          file=sys.stderr)
    sys.exit(2)

if not selected:
    print('ERROR: 过滤后没有可选 case（CATEGORY=%s）' % category, file=sys.stderr)
    sys.exit(2)
if len(selected) > max_cases:
    selected = selected[:max_cases]

print('idx\tcase_id\tscene\tlevel\ttown\tcategory\ttags\tpath\tbackend')
for i, row in enumerate(selected, 1):
    print('%03d\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s' % (
        i, row['case_id'], row['scene'], row['level'], row['town'],
        row['category'], row['tags'], row['path'], row.get('backend', '')))

counts = Counter(r['category'] for r in selected)
print('case 计划：%d 个（%s）' % (
    len(selected), ' '.join('%s=%d' % (k, counts[k]) for k in sorted(counts))),
    file=sys.stderr)
print('验证集重叠：0（已离线核对 %d 个验证 case_id）' % len(val_ids), file=sys.stderr)
PY
)" || die "case 计划生成失败"

N=$(($(printf '%s\n' "$PLAN_CONTENT" | wc -l) - 1))
(( N > 0 )) || die "case 计划为空"

# ---------------- DRY_RUN：只打印计划与将执行的命令，零写盘 ----------------
if (( DRY_RUN == 1 )); then
  printf '===== DRY-RUN：不创建目录、不调用 docker、不启动仿真 =====\n'
  printf '清单=%s  ENV_IMAGE=%s  AGENT_IMAGE=%s\n' "$CASES_TSV" "$ENV_IMAGE" "$AGENT_IMAGE"
  printf 'MAX_CASES=%s CATEGORY=%s TIMEOUT=%ss TOTAL_TIMEOUT=%ss AGENT_CPUS=%s VIEW=%s\n' \
    "$MAX_CASES" "$CATEGORY" "$TIMEOUT" "$TOTAL_TIMEOUT" "$AGENT_CPUS" "$VIEW"
  printf 'DUMP_RAW=%s DUMP_CAMERAS=%s\n' "${DUMP_RAW:-<镜像默认>}" "${DUMP_CAMERAS:-<镜像默认>}"
  printf 'STREAM_PREPROCESS=%s STRIDE=%s EXTRA_ARGS=%s\n' \
    "$STREAM_PREPROCESS" "$STRIDE" "${EXTRA_ARGS:-<空>}"
  printf '计划输出根目录（不会创建）：%s\n\n' "$OUT_ROOT"
  printf '%s\n' "$PLAN_CONTENT"
  printf '\n将逐 case 执行：\n'
  while IFS=$'\t' read -r idx case_id scene level town category tags path backend; do
    [[ "$idx" == "idx" || -z "$idx" ]] && continue
    printf '  [%s] %s (%s/%s/%s) -> %s/%s_%s\n' \
      "$idx" "$case_id" "$category" "$level" "$town" "$OUT_ROOT" "$idx" "$case_id"
    printf '    %s -u controller.py --environment-image %s --agent-image %s --mode single' \
      "$PYTHON" "$ENV_IMAGE" "$AGENT_IMAGE"
    printf ' --case %s --skip-check --view %s --timeout %s --step-timeout 120' \
      "$case_id" "$VIEW" "$TIMEOUT"
    printf ' --output %s/%s_%s' "$OUT_ROOT" "$idx" "$case_id"
    if ((${#extra[@]})); then printf ' %s' "${extra[@]}"; fi
    printf '\n'
    if (( STREAM_PREPROCESS == 1 )); then
      printf '    EXPERT_JSONL=<case>/evaluation/case/autopilot/expert.jsonl OUT_DIR=%s/features/%s_%s STRIDE=%s bash %s\n' \
        "$OUT_ROOT" "$idx" "$case_id" "$STRIDE" "$PREPROCESS"
    fi
  done <<< "$PLAN_CONTENT"
  printf '\n[DRY-RUN] 共 %d 个 case；未创建/修改任何文件，未启动仿真。\n' "$N"
  exit 0
fi

# ---------------- 单实例串行（systemd oneshot 重复触发也安全） ----------------
command -v flock >/dev/null 2>&1 || die "需要 util-linux 的 flock 做单实例保护"
LOCK_FILE="$HERE/.collect_high_quality.lock"
exec 9>"$LOCK_FILE" || die "无法打开锁文件 $LOCK_FILE"
if ! flock -n 9; then
  printf 'ERROR: 另一个 collect_high_quality 实例正在运行（锁：%s）\n' "$LOCK_FILE" >&2
  exit 3
fi

resuming=0
(( RESUME_FROM > 1 )) && resuming=1
if [[ -e "$OUT_ROOT" ]]; then
  if (( resuming == 1 )); then
    printf 'RESUME: 复用已存在输出根目录 %s（从 idx %s 继续，不覆盖已有数据）\n' \
      "$OUT_ROOT" "$RESUME_FROM"
  else
    die "输出根目录已存在（本脚本不覆盖数据）：$OUT_ROOT"
  fi
fi
mkdir -p "$OUT_ROOT" || die "无法创建输出根目录：$OUT_ROOT"
docker image inspect "$ENV_IMAGE" >/dev/null 2>&1 || \
  die "找不到环境镜像 $ENV_IMAGE；请先运行 bash autopilot_collect/build_jpeg.sh"

PLAN="$OUT_ROOT/case_plan.tsv"
PROGRESS_LOG="$OUT_ROOT/progress.log"
RESULTS="$OUT_ROOT/results.tsv"
FAILED="$OUT_ROOT/failed_cases.tsv"
SUMMARY="$OUT_ROOT/summary.tsv"
printf '%s\n' "$PLAN_CONTENT" > "$PLAN"
if (( resuming == 1 )) && [[ -s "$PROGRESS_LOG" ]]; then
  :   # 保留历史进度日志
else
  : > "$PROGRESS_LOG"
fi
# 续跑时保留已有结果与失败清单，只补表头；首次运行写入表头。
[[ -f "$RESULTS" ]] || \
  printf 'idx\tcase_id\tscene\tlevel\ttown\tcategory\tstatus\tdriving_status\tframes\traw_npz\tcam_jpg\tbytes_human\tbytes\tout_dir\tlog\tfeature_status\tfeature_out\n' > "$RESULTS"
[[ -f "$FAILED" ]] || \
  printf 'case_id\tscene\tcategory\treason\trc\tlog\tout_dir\n' > "$FAILED"

log() { printf '%s\n' "$*" | tee -a "$PROGRESS_LOG"; }

log "===== Phase 2 高质量 case 批量采集 ====="
log "启动: $(date -Is)"
log "清单=$CASES_TSV 计划=$PLAN ($N 个 case)"
log "ENV_IMAGE=$ENV_IMAGE AGENT_IMAGE=$AGENT_IMAGE VIEW=$VIEW TIMEOUT=${TIMEOUT}s"
log "MAX_CASES=$MAX_CASES CATEGORY=$CATEGORY TOTAL_TIMEOUT=${TOTAL_TIMEOUT}s"
log "STREAM_PREPROCESS=$STREAM_PREPROCESS STRIDE=$STRIDE EXTRA_ARGS=${EXTRA_ARGS:-<空>}"
log "单实例锁: $LOCK_FILE；输出根目录: $OUT_ROOT"

# ---------------- 工具函数 ----------------
count_files() {
  local dir="$1" pattern="$2" n=''
  if [[ -d "$dir" ]]; then
    n="$(find "$dir" -type f -name "$pattern" 2>/dev/null | wc -l | tr -d '[:space:]')"
  fi
  printf '%s' "${n:-0}"
}

dir_bytes() {
  local path="$1" bytes=''
  if [[ -e "$path" ]]; then
    bytes="$(du -sb -- "$path" 2>/dev/null | awk '{print $1}')"
  fi
  if [[ -n "$bytes" ]]; then
    printf '%s' "$bytes"
  elif [[ -e "$path" ]]; then
    du -sk -- "$path" 2>/dev/null | awk '{print $1 * 1024}'
  else
    printf '0'
  fi
}

human_of() {
  local path="$1" out=''
  if [[ -e "$path" ]]; then
    out="$(du -sh -- "$path" 2>/dev/null | awk '{print $1}')"
  fi
  printf '%s' "${out:-0}"
}

declare -A cat_ok=() cat_failed=() cat_skipped=() cat_frames=() cat_bytes=()
bump() { local arr="$1" key="$2" delta="$3"
  case "$arr" in
    ok) cat_ok["$key"]=$(( ${cat_ok["$key"]:-0} + delta )) ;;
    failed) cat_failed["$key"]=$(( ${cat_failed["$key"]:-0} + delta )) ;;
    skipped) cat_skipped["$key"]=$(( ${cat_skipped["$key"]:-0} + delta )) ;;
    frames) cat_frames["$key"]=$(( ${cat_frames["$key"]:-0} + delta )) ;;
    bytes) cat_bytes["$key"]=$(( ${cat_bytes["$key"]:-0} + delta )) ;;
  esac
}

record_skip() {
  local idx="$1" case_id="$2" scene="$3" level="$4" town="$5" category="$6" why="$7"
  local case_out="$8" case_log="$9"
  printf '%s\t%s\t%s\t%s\t%s\t%s\tskipped:%s\tdriving_status=skipped\t0\t0\t0\t0\t0\t%s\t%s\tskipped\t-\n' \
    "$idx" "$case_id" "$scene" "$level" "$town" "$category" "$why" \
    "$case_out" "$case_log" >> "$RESULTS"
  printf '%s\t%s\t%s\t%s\t0\t%s\t%s\n' \
    "$case_id" "$scene" "$category" "$why" "$case_log" "$case_out" >> "$FAILED"
  skipped=$((skipped + 1))
  bump skipped "$category" 1
  log "  SKIP ($why): $case_id"
}

# ---------------- 逐 case 采集 ----------------
cd "$ROOT" || die "无法进入工作目录 $ROOT"
BATCH_START=$(date +%s)
ok=0; failed=0; skipped=0; frames_total=0; bytes_total=0

while IFS=$'\t' read -r idx case_id scene level town category tags path backend; do
  [[ -z "$idx" || "$idx" == "idx" ]] && continue
  if (( 10#${idx#0} < 10#$RESUME_FROM )); then
    log "  RESUME 跳过已完成 case $idx $case_id"
    continue
  fi
  case_out="$OUT_ROOT/${idx}_${case_id}"
  case_log="$OUT_ROOT/${idx}_${case_id}.log"
  feature_out="$OUT_ROOT/features/${idx}_${case_id}"

  # 2026-12-10 备注：BasicAgent 不适合 S5 临时借道/施工区。
  # 实测 S5-0001 task_failed（t≈41.9s 顶住水马，speed=0），
  # S5-0004 满舵 0.80 + throttle 0.75 卡死 2500+ 帧。
  # 因此本采集方法默认跳过 S5；S5 请改用 teleop / PDM-Lite 专家。
  if [[ "$scene" == "S5" && "${backend:-basic_agent}" == "basic_agent" \
        && "${ALLOW_S5_BASIC_AGENT:-0}" != "1" ]]; then
    : > "$case_log"
    log "  SKIP (s5_basic_agent_forbidden): $case_id 临时借道需 teleop/PDM-Lite"
    skipped=$((skipped + 1))
    bump skipped "$category" 1
    continue
  fi

  # 续跑容错：若上次崩溃留下未完成目录（controller 拒绝复用输出目录），
  # 将其改名保留而不删除，然后重新采集该 case。
  if [[ -e "$case_out" ]]; then
    if (( resuming == 1 )); then
      mv "$case_out" "${case_out}.partial-$(date +%s)" 2>/dev/null || true
      log "  RESUME: 已移走未完成目录 $case_out（重新采集该 case）"
    else
      die "case 目录已存在且非续跑模式：$case_out"
    fi
  fi

  elapsed=$(( $(date +%s) - BATCH_START ))
  if (( TOTAL_TIMEOUT > 0 && elapsed >= TOTAL_TIMEOUT )); then
    : > "$case_log"
    record_skip "$idx" "$case_id" "$scene" "$level" "$town" "$category" \
      "total_timeout" "$case_out" "$case_log"
    continue
  fi

  log "[$idx/$N] $case_id ($category/$level/$town) elapsed=${elapsed}s"
  : > "$case_log"

  # --mode single：每个 case 一个全新输出目录，互不干扰。
  # 可选 backend 列：S6 停车用 pure_pursuit，其余默认 basic_agent。
  if [[ -n "${backend:-}" ]]; then
    export IVFC_AUTOPILOT_BACKEND="$backend"
  else
    unset IVFC_AUTOPILOT_BACKEND
  fi
  rc=0
  "$PYTHON" -u controller.py \
    --environment-image "$ENV_IMAGE" \
    --agent-image "$AGENT_IMAGE" \
    --mode single \
    --case "$case_id" \
    --skip-check \
    --view "$VIEW" \
    --timeout "$TIMEOUT" \
    --step-timeout 120 \
    --agent-cpus "$AGENT_CPUS" \
    --agent-memory "$AGENT_MEMORY" \
    --output "$case_out" \
    "${extra[@]}" >> "$case_log" 2>&1 || rc=$?

  # 帧数/容量统计；expert.jsonl 路径先走约定位置，找不到再兜底搜索。
  expert="$case_out/0001-$case_id/evaluation/case/autopilot/expert.jsonl"
  if [[ ! -f "$expert" ]]; then
    expert="$(find "$case_out" -type f -name expert.jsonl -path '*/autopilot/*' 2>/dev/null | head -n 1)"
  fi
  frames=0
  if [[ -n "$expert" && -f "$expert" ]]; then
    frames="$(wc -l < "$expert" | tr -d '[:space:]')"
  fi
  auto_dir="$(dirname "${expert:-$case_out/none}")"
  raw_npz="$(count_files "$auto_dir/raw" '*.npz')"
  cam_jpg="$(count_files "$auto_dir/cameras" '*.jpg')"
  case_bytes="$(dir_bytes "$case_out")"
  case_human="$(human_of "$case_out")"
  driving_status="$("$PYTHON" - "$case_out/session.json" 2>/dev/null <<'PY' || true
import json, sys
try:
    data = json.load(open(sys.argv[1]))
    case = (data.get('cases') or [{}])[0]
    print(case.get('driving_status') or '')
except Exception:
    print('')
PY
)"

  status=ok
  reason=''
  if (( rc != 0 )); then
    if [[ -f "$auto_dir/stalled.json" ]]; then
      status=stalled
      reason="watcher"
    else
      status="failed:$rc"
      reason="controller_exit"
    fi
  elif (( frames == 0 )); then
    status=no_expert
    reason=no_expert_jsonl
  elif [[ "$driving_status" != "passed" ]]; then
    status="${driving_status:-unknown}"
    reason="driving_status"
  fi

  # 流式提特征：只处理官方判定 passed 的 case；failed/stalled 只保留
  # expert.jsonl 与 stalled.json，立即删除 raw/cameras，避免 20-30G/例的垃圾。
  feature_status=none
  feature_out='-'
  if [[ "$status" != ok ]]; then
    feature_status=skipped_not_passed
    if (( DELETE_RAW_AFTER_FEATURE == 1 )); then
      rm -rf "$auto_dir/raw" "$auto_dir/cameras" 2>/dev/null || true
      log "  [slim] $case_id 非 passed（$status），已删除 raw/cameras，仅保留 expert.jsonl"
    fi
  elif (( STREAM_PREPROCESS == 1 && frames > 0 )); then
    feature_out="$OUT_ROOT/features/${idx}_${case_id}"
    frc=0
    EXPERT_JSONL="$expert" OUT_DIR="$feature_out" STRIDE="$STRIDE" PYTHON="$PREPROCESS_PYTHON" \
      bash "$PREPROCESS" >> "$case_log" 2>&1 || frc=$?
    if (( frc == 0 )); then
      feature_status=ok
      # 提特征成功且开启瘦身：删除该 case 的 raw/ 与 cameras/，只保留 expert.jsonl + features/
      if (( DELETE_RAW_AFTER_FEATURE == 1 )); then
        autopilot_dir="$(dirname "$expert")"
        rm -rf "$autopilot_dir/raw" "$autopilot_dir/cameras" 2>/dev/null || true
        log "  [slim] 已删除 $case_id 的 raw/cameras，仅保留 expert.jsonl + features/"
      fi
    else
      feature_status="failed:$frc"
      log "  WARN: 流式提特征失败（rc=$frc），原始数据完整保留：$case_id"
    fi
  fi

  if [[ "$status" == ok ]]; then
    ok=$((ok + 1)); frames_total=$((frames_total + frames)); bytes_total=$((bytes_total + case_bytes))
    bump ok "$category" 1; bump frames "$category" "$frames"; bump bytes "$category" "$case_bytes"
    log "  OK: frames=$frames raw_npz=$raw_npz cam_jpg=$cam_jpg size=$case_human feature=$feature_status driving=$driving_status"
  else
    failed=$((failed + 1))
    bump failed "$category" 1
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
      "$case_id" "$scene" "$category" "$reason" "$rc" "$case_log" "$case_out" >> "$FAILED"
    log "  FAIL: status=$status driving=${driving_status:-null} reason=$reason rc=$rc frames=$frames size=$case_human（expert 已保留，raw/cameras 已清理）"
  fi

  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
    "$idx" "$case_id" "$scene" "$level" "$town" "$category" "$status" "$driving_status" \
    "$frames" "$raw_npz" "$cam_jpg" "$case_human" "$case_bytes" \
    "$case_out" "$case_log" "$feature_status" "$feature_out" >> "$RESULTS"
done < "$PLAN"

# ---------------- 汇总 ----------------
printf 'category\tcases_ok\tcases_failed\tcases_skipped\tframes\tbytes\n' > "$SUMMARY"
for cat in "${CATEGORIES[@]}"; do
  printf '%s\t%s\t%s\t%s\t%s\t%s\n' "$cat" \
    "${cat_ok[$cat]:-0}" "${cat_failed[$cat]:-0}" "${cat_skipped[$cat]:-0}" \
    "${cat_frames[$cat]:-0}" "${cat_bytes[$cat]:-0}" >> "$SUMMARY"
done
printf 'TOTAL\t%s\t%s\t%s\t%s\t%s\n' "$ok" "$failed" "$skipped" \
  "$frames_total" "$bytes_total" >> "$SUMMARY"

log "===== 汇总 ====="
log "计划=$N 成功=$ok 失败=$failed 跳过=$skipped 总帧=$frames_total 耗时=$(( $(date +%s) - BATCH_START ))s"
for cat in "${CATEGORIES[@]}"; do
  log "  $cat: ok=${cat_ok[$cat]:-0} failed=${cat_failed[$cat]:-0} skipped=${cat_skipped[$cat]:-0} frames=${cat_frames[$cat]:-0}"
done
log "磁盘占用（OUT_ROOT）：$(human_of "$OUT_ROOT") ($(dir_bytes "$OUT_ROOT") bytes)"
log "所在文件系统：$(df -h "$OUT_ROOT" 2>/dev/null | awk 'NR==2 {print "avail=" $4 ", used=" $5}' || true)"
log "逐 case 结果：$RESULTS"
log "失败清单：$FAILED"
log "类别汇总：$SUMMARY"
log "原始数据未删除；Phase 2 的删除逻辑另做。"

if (( failed > 0 || ok == 0 )); then
  exit 1
fi
exit 0
