#!/usr/bin/env bash
# IVFC Autopilot 多样化场景批量采集（分层抽样 + 逐 case 调用 collect.sh）。
#
# controller.py 的 --mode sequence 只会从 CASE_ID 沿 catalog 顺序往下跑，
# 无法跳到分散的 S1/S2/S3/S4 场景；因此本脚本按 case 逐个调用 collect.sh
# （每次 MAX_CASES=1），但复用同一套已验证的镜像 / runner / 输出结构。
#
# 只做编排：不构建镜像、不直接启动仿真、不连工作站、不改任何既有文件。
# 由 systemd Type=oneshot 调用；flock 保证同一时刻只有一个实例。
set -uo pipefail

CALLER_PWD=$PWD
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"

# ---------------- 可配置项（全部可经环境变量覆盖） ----------------
PYTHON=${PYTHON:-python3}
ENV_IMAGE=${ENV_IMAGE:-autocar-environment:autopilot-collect-v1}
AGENT_IMAGE=${AGENT_IMAGE:-myteam/model:sft-collect-v1}
CATALOG=${CATALOG:-"$ROOT/cases.txt"}
VALIDATION_SET=${VALIDATION_SET:-"$ROOT/tools/autopilot_validation_set.json"}

SCENES=${SCENES:-"S1 S2 S3 S4"}
CASES_PER_SCENE=${CASES_PER_SCENE:-6}
N_S1=${N_S1:-$CASES_PER_SCENE}
N_S2=${N_S2:-$CASES_PER_SCENE}
N_S3=${N_S3:-$CASES_PER_SCENE}
N_S4=${N_S4:-$CASES_PER_SCENE}

TIMEOUT=${TIMEOUT:-600}          # 单 case docker wait 超时（秒），透传给 collect.sh
TOTAL_TIMEOUT=${TOTAL_TIMEOUT:-0} # 整批墙钟预算（秒），0=不限；只在 case 之间检查
VIEW=${VIEW:-none}
EXTRA_ARGS=${EXTRA_ARGS:-}

# 0=优先使用固定验证集里的 case（L1-L5/ towns 已分层），不足部分从 catalog 补；
# 1=完全排除验证集 case（训练数据要用这个值，避免 train/val 泄漏）。
EXCLUDE_VALIDATION=${EXCLUDE_VALIDATION:-0}
SEED=${SEED:-20261130}           # catalog 候选在同 level 组内打散用的固定种子
MAX_TOTAL_CASES=${MAX_TOTAL_CASES:-0} # 只跑前 N 个 case，0=不限（冒烟用）
DRY_RUN=${DRY_RUN:-0}            # 1=只生成 case 计划并打印，不调用 collect.sh
OUT_ROOT=${OUT_ROOT:-"$HERE/runs/diverse-$(date +%Y%m%dT%H%M%S)"}

die() { printf 'ERROR: %s\n' "$*" >&2; exit 2; }

# ---------------- 参数校验（失败要快速，不浪费一次仿真） ----------------
[[ -n "${SCENES// /}" ]] || die "SCENES 不能为空"
[[ -f "$CATALOG" ]] || die "找不到官方 catalog 副本：$CATALOG"
[[ -f "$VALIDATION_SET" ]] || die "找不到固定验证集：$VALIDATION_SET"
[[ -f "$HERE/collect.sh" ]] || die "找不到 collect.sh：$HERE/collect.sh"
command -v "$PYTHON" >/dev/null 2>&1 || die "PYTHON 不可用：$PYTHON"
command -v flock >/dev/null 2>&1 || die "需要 util-linux 的 flock 做单实例保护"

for var in CASES_PER_SCENE N_S1 N_S2 N_S3 N_S4 TOTAL_TIMEOUT MAX_TOTAL_CASES; do
  [[ "${!var}" =~ ^[0-9]+$ ]] || die "$var 必须是非负整数（当前=${!var}）"
done
for var in TIMEOUT; do
  [[ "${!var}" =~ ^[0-9]+([.][0-9]+)?$ ]] || die "$var 必须是正数（当前=${!var}）"
done
for var in EXCLUDE_VALIDATION DRY_RUN; do
  [[ "${!var}" =~ ^[01]$ ]] || die "$var 只能是 0 或 1（当前=${!var}）"
done
case "$VIEW" in
  none|front|topdown|both) ;;
  *) die "VIEW 只能是 none/front/topdown/both" ;;
esac
[[ "$OUT_ROOT" != /* ]] && OUT_ROOT="$CALLER_PWD/$OUT_ROOT"
[[ -e "$OUT_ROOT" ]] && die "输出根目录已存在（controller.py 要求全新目录）：$OUT_ROOT"

# 单实例串行：systemd oneshot / 手工重复触发都不会并发跑仿真。
LOCK_FILE="$HERE/.collect_diverse.lock"
exec 9>"$LOCK_FILE" || die "无法打开锁文件 $LOCK_FILE"
if ! flock -n 9; then
  printf 'ERROR: 另一个 collect_diverse 实例正在运行（锁：%s）\n' "$LOCK_FILE" >&2
  exit 3
fi

mkdir -p "$OUT_ROOT" || die "无法创建输出目录 $OUT_ROOT"
PLAN="$OUT_ROOT/case_plan.tsv"
PROGRESS_LOG="$OUT_ROOT/progress.log"
RESULTS="$OUT_ROOT/results.tsv"
FAILED="$OUT_ROOT/failed_cases.tsv"
: > "$PROGRESS_LOG"
printf 'idx\tcase_id\tscene\tlevel\ttown\torigin\tstatus\tframes\tout_dir\tlog\n' > "$RESULTS"
printf 'case_id\tscene\treason\trc\tlog\tout_dir\n' > "$FAILED"

log() { printf '%s\n' "$*" | tee -a "$PROGRESS_LOG"; }

plan_desc=""
for scene in $SCENES; do
  n_var="N_$scene"
  n_val=${!n_var:-}
  [[ "$n_val" =~ ^[0-9]+$ ]] || die "N_$scene / CASES_PER_SCENE 必须是非负整数（当前=$n_val）"
  plan_desc+="${scene}=${n_val} "
done

log "===== 多样化分层采集 ====="
log "启动: $(date -Is)"
log "场景配额: $plan_desc"
log "EXCLUDE_VALIDATION=$EXCLUDE_VALIDATION SEED=$SEED TOTAL_TIMEOUT=${TOTAL_TIMEOUT}s"
log "ENV_IMAGE=$ENV_IMAGE AGENT_IMAGE=$AGENT_IMAGE VIEW=$VIEW TIMEOUT=${TIMEOUT}s"
log "DRY_RUN=$DRY_RUN MAX_TOTAL_CASES=$MAX_TOTAL_CASES"
log "输出根目录: $OUT_ROOT"

# ---------------- 分层选 case：写 case_plan.tsv ----------------
CATALOG="$CATALOG" VALIDATION_SET="$VALIDATION_SET" PLAN_OUT="$PLAN" \
SCENES="$SCENES" EXCLUDE_VALIDATION="$EXCLUDE_VALIDATION" SEED="$SEED" \
N_S1="$N_S1" N_S2="$N_S2" N_S3="$N_S3" N_S4="$N_S4" \
"$PYTHON" - <<'PY' || die "case 选择失败"
import json
import os
import random
import sys
from collections import defaultdict

catalog = {}
with open(os.environ['CATALOG'], encoding='utf-8') as fh:
    for raw in fh:
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        parts = line.split('\t') if '\t' in line else line.split()
        if len(parts) < 2:
            continue
        cid = parts[0]
        catalog[cid] = {
            'case_id': cid,
            'scene': parts[1],
            'level': parts[2] if len(parts) > 2 else '',
            'town': parts[3] if len(parts) > 3 else '',
        }

scenes = os.environ['SCENES'].split()
counts = {s: int(os.environ.get('N_' + s, 0)) for s in scenes}
exclude_val = os.environ.get('EXCLUDE_VALIDATION', '0') in ('1', 'true', 'yes', 'on')
seed = int(os.environ.get('SEED', '0') or 0)

with open(os.environ['VALIDATION_SET'], encoding='utf-8') as fh:
    config = json.load(fh)

val_by_scene = defaultdict(list)
val_ids = set()
for item in config.get('cases', []):
    cid = str(item.get('case_id') or '')
    if not cid:
        continue
    val_ids.add(cid)
    scene = str(item.get('scene') or '')
    meta = catalog.get(cid, {})
    val_by_scene[scene].append({
        'case_id': cid,
        'scene': scene,
        'level': meta.get('level') or str(item.get('level') or ''),
        'town': meta.get('town') or str(item.get('town') or ''),
        'origin': 'validation',
    })


def level_key(level):
    level = str(level)
    if level.startswith('L') and level[1:].isdigit():
        return (0, int(level[1:]), '')
    return (1, 0, level)


selected = []
seen = set()
for scene_index, scene in enumerate(scenes):
    want = counts.get(scene, 0)
    if want <= 0:
        continue
    picked = []

    # 默认先用验证集：它已按 L1-L5 与 towns 轮换，天然是分层样本。
    if not exclude_val:
        for item in val_by_scene.get(scene, []):
            if len(picked) >= want:
                break
            if item['case_id'] not in catalog or item['case_id'] in seen:
                continue
            picked.append(item)
            seen.add(item['case_id'])

    # 不足部分（或 EXCLUDE_VALIDATION=1 时全部）从 catalog 取：
    # 先按 level 分组、组内按 town 轮询，再跨 level 轮询取样；
    # 即使某 scene 大量 case 集中在同一个 town，也能拉开 L1-L5 / town。
    need = want - len(picked)
    if need > 0:
        rest = [r for r in catalog.values()
                if r['scene'] == scene and r['case_id'] not in seen
                and (not exclude_val or r['case_id'] not in val_ids)]
        rng = random.Random(seed + scene_index)
        by_level = defaultdict(list)
        for row in rest:
            by_level[row['level']].append(row)
        levels = sorted(by_level, key=level_key)
        if seed:
            for level in levels:
                rng.shuffle(by_level[level])
        if need > len(rest):
            print('WARN: %s 需要 %d 个，catalog 只剩 %d 个可用'
                  % (scene, want, len(rest)), file=sys.stderr)

        # 跨 level 轮询；每次优先取“全局已选次数最少”的 town，
        # 避免 S3 这类 75% case 都在 Town01 的 scene 全落在同一个 town。
        town_used = defaultdict(int)
        chosen = []
        cursor = 0
        while len(chosen) < need and any(by_level.values()):
            for offset in range(len(levels)):
                level = levels[(cursor + offset) % len(levels)]
                bucket = by_level[level]
                if not bucket:
                    continue
                pos = min(range(len(bucket)),
                          key=lambda k: (town_used[bucket[k]['town']], k))
                row = bucket.pop(pos)
                town_used[row['town']] += 1
                chosen.append(row)
                cursor = (cursor + offset + 1) % len(levels)
                break
        for row in chosen:
            if row['case_id'] in seen:
                continue
            picked.append({
                'case_id': row['case_id'], 'scene': row['scene'],
                'level': row['level'], 'town': row['town'], 'origin': 'catalog',
            })
            seen.add(row['case_id'])

    selected.extend(picked)
    n_val = sum(1 for item in picked if item['origin'] == 'validation')
    print('%s: plan=%d (validation=%d catalog=%d)'
          % (scene, len(picked), n_val, len(picked) - n_val))

if not selected:
    print('ERROR: 没有选中任何 case，检查 SCENES / N_* / EXCLUDE_VALIDATION',
          file=sys.stderr)
    raise SystemExit(2)

with open(os.environ['PLAN_OUT'], 'w', encoding='utf-8') as fh:
    fh.write('case_id\tscene\tlevel\ttown\torigin\n')
    for item in selected:
        fh.write('%s\t%s\t%s\t%s\t%s\n'
                 % (item['case_id'], item['scene'], item['level'],
                    item['town'], item['origin']))
print('case plan -> %s (%d cases)' % (os.environ['PLAN_OUT'], len(selected)))
PY

[[ -s "$PLAN" ]] || die "case 计划为空：$PLAN"
total=$(($(wc -l < "$PLAN") - 1))
(( total > 0 )) || die "case 计划没有 case：$PLAN"
log "case 计划: $PLAN ($total 个)"

# ---------------- 逐 case 调用 collect.sh ----------------
record_skip() {
  local cid="$1" scene="$2" why="$3"
  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
    "skip" "$cid" "$scene" "-" "-" "-" "skipped:$why" 0 "-" "-" >> "$RESULTS"
  printf '%s\t%s\t%s\t0\t%s\t%s\n' "$cid" "$scene" "$why" "-" "-" >> "$FAILED"
  skipped=$((skipped + 1))
  log "  SKIP ($why): $cid"
}

SECONDS=0
ok=0
failed=0
skipped=0
frames_total=0
i=0

while IFS=$'\t' read -r case_id scene level town origin; do
  [[ -z "$case_id" || "$case_id" == "case_id" ]] && continue
  i=$((i + 1))
  idx=$(printf '%03d' "$i")
  case_out="$OUT_ROOT/${idx}_${case_id}"
  case_log="$OUT_ROOT/${idx}_${case_id}.log"

  if (( MAX_TOTAL_CASES > 0 && i > MAX_TOTAL_CASES )); then
    record_skip "$case_id" "$scene" "max_total_cases"
    continue
  fi
  if (( TOTAL_TIMEOUT > 0 && SECONDS >= TOTAL_TIMEOUT )); then
    record_skip "$case_id" "$scene" "total_timeout"
    continue
  fi

  log "[$i/$total] $scene $case_id ($level/$town/$origin) elapsed=${SECONDS}s"
  if (( DRY_RUN == 1 )); then
    log "  [DRY-RUN] 不调用 collect.sh；将用 OUT_DIR=$case_out"
    printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
      "$idx" "$case_id" "$scene" "$level" "$town" "$origin" "dry_run" 0 "$case_out" "$case_log" >> "$RESULTS"
    skipped=$((skipped + 1))
    continue
  fi

  if CASE_ID="$case_id" MAX_CASES=1 TIMEOUT="$TIMEOUT" VIEW="$VIEW" \
     OUT_DIR="$case_out" ENV_IMAGE="$ENV_IMAGE" AGENT_IMAGE="$AGENT_IMAGE" \
     PYTHON="$PYTHON" EXTRA_ARGS="$EXTRA_ARGS" \
     bash "$HERE/collect.sh" > "$case_log" 2>&1; then
    expert="$case_out/0001-$case_id/evaluation/case/autopilot/expert.jsonl"
    frames=0
    if [[ -f "$expert" ]]; then
      frames=$(wc -l < "$expert")
    fi
    if (( frames > 0 )); then
      status=ok
      ok=$((ok + 1))
      frames_total=$((frames_total + frames))
      log "  OK: $frames 帧"
    else
      status=no_expert
      failed=$((failed + 1))
      printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
        "$case_id" "$scene" "no_expert_jsonl" 0 "$case_log" "$case_out" >> "$FAILED"
      log "  FAIL: 缺少 expert.jsonl 或为空，日志：$case_log"
    fi
  else
    rc=$?
    status="failed:$rc"
    failed=$((failed + 1))
    printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
      "$case_id" "$scene" "collect.sh_exit" "$rc" "$case_log" "$case_out" >> "$FAILED"
    log "  FAIL: collect.sh 退出码 $rc，日志：$case_log"
  fi

  printf '%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
    "$idx" "$case_id" "$scene" "$level" "$town" "$origin" \
    "$status" "$frames" "$case_out" "$case_log" >> "$RESULTS"
done < "$PLAN"

# ---------------- 汇总（供 systemd journald / 人工检查） ----------------
log "===== 汇总 ====="
log "计划=$total 成功=$ok 失败=$failed 跳过/未运行=$skipped 总帧=$frames_total 耗时=${SECONDS}s"
log "结果表: $RESULTS"
log "失败清单: $FAILED"
log "合并转换（离线，不跑仿真）:"
log "  cd $ROOT"
log "  $PYTHON tools/convert_autopilot_sft.py \"$OUT_ROOT\" -o data/sft/autopilot_diverse.jsonl"
log "  $PYTHON tools/autopilot_data_stats.py data/sft/autopilot_diverse.jsonl"

if (( DRY_RUN == 1 )); then
  exit 0
fi
if (( failed > 0 || ok == 0 )); then
  exit 1
fi
exit 0
