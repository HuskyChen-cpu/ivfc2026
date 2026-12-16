#!/usr/bin/env bash
# IVFC 采集监督 -> 自动微调(r12/r13) -> 分析 -> 汇总 的长任务流水线。
#
# 设计要点：
#   * 幂等/可续跑：每个阶段完成写 $STATE/<stage>.done；重启后跳过已完成阶段。
#   * 采集服务只读等待，绝不 stop/restart 采集服务。
#   * DRY_RUN=1 只打印将要执行的动作，不写状态标记、不改远端、不启动训练。
#   * 由 systemd 用户服务 ivfc-auto-train.service 常驻运行，日志 append 到 auto_train.log。
#   * r12/r13 训练在工作站用各自的 systemd **用户** oneshot 服务执行，训练完 ActiveState 变 inactive。
#
# 阶段：wait_collect -> rsync -> build_local -> build_ws -> merge -> train_r12 ->
#       report_r12 -> config_r13 -> train_r13 -> report_r13 -> summary
set -uo pipefail

ROOT=/home/husky/IdeaProjects/ivfc2026/Open_Docker
COLLECT_DIR="$ROOT/autopilot_collect"
LOG="$COLLECT_DIR/auto_train.log"
STATE="$COLLECT_DIR/.auto_train_state"

SSH_TARGET="${IVFC_WORKSTATION_SSH:-ws-remote}"
SSH_CONFIG="${IVFC_SSH_CONFIG:-$ROOT/../tools/ssh_config}"
WS="${IVFC_WS_ROOT:-/home/root1/桌面/autocar/Open_Docker}"
DATA_BASE="/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets"
WS_RUNS="$DATA_BASE/ws_collect/runs/ws-expand"
WS_FEATURES="$WS_RUNS/features"
LOCAL_FEATURES="$COLLECT_DIR/runs/high-quality-s2-expand/features"
WS_LOCAL_FEATURES="$DATA_BASE/ws_collect/local_features"
WS_UNIT_DIR="/home/root1/.config/systemd/user"

PYTHON="/home/root1/anaconda3/envs/ivfc-model/bin/python"
LOCAL_BUILD="$ROOT/tools/build_r6_sft_from_high_quality.py"
WS_BUILD="$WS/tools/build_r6_sft_from_high_quality.py"

R12_DATA="$WS/sft_data/r12_mixed.jsonl"
R12_CFG="train/configs/ivfc_sft_r12.yaml"
R13_CFG="train/configs/ivfc_sft_r13.yaml"
R12_UNIT="ivfc-sft-r12.service"
R13_UNIT="ivfc-sft-r13.service"

BASELINE_CE=0.1793
BASELINE_L1=0.1250

INTERVAL="${IVFC_POLL_INTERVAL:-60}"          # 采集监督间隔（秒）
POLL="${IVFC_TRAIN_POLL:-60}"                 # 训练状态轮询间隔（秒）
DRY_RUN="${DRY_RUN:-0}"
MAX_RUNTIME_HOURS="${IVFC_AUTO_TRAIN_MAX_HOURS:-4}"  # 预期工作时间上限（小时）
PIPELINE_START_EPOCH=0

mkdir -p "$STATE" "$ROOT/docs" /tmp/opencode

# ---------------------------------------------------------------------------
# 基础工具
# ---------------------------------------------------------------------------
say() {
  printf '[auto-train] %s %s\n' "$(date '+%F %T %z')" "$*" | tee -a "$LOG"
}
is_done() { [[ -f "$STATE/$1.done" ]]; }
mark_done() { printf '%s\n' "$(date -Is)" > "$STATE/$1.done"; }
skip_if_done() {
  if is_done "$1"; then say "SKIP stage $1 (已完成，标记存在)"; return 0; fi
  return 1
}
ssh_ws() {
  timeout 40 ssh -F "$SSH_CONFIG" -o BatchMode=yes -o ConnectTimeout=20 "$SSH_TARGET" "$@"
}
ssh_rsync_e() { printf 'ssh -F %s -o BatchMode=yes -o ConnectTimeout=20' "$SSH_CONFIG"; }
elapsed_exceeded() {
  (( PIPELINE_START_EPOCH > 0 && $(date +%s) - PIPELINE_START_EPOCH >= MAX_RUNTIME_HOURS * 3600 ))
}
finish_runtime_limit() {
  say "达到预期工作时间上限 ${MAX_RUNTIME_HOURS}h，自动退出流水线（已完成阶段: $(ls "$STATE"/*.done 2>/dev/null | sed 's|.*/||; s|\.done$||' | tr '\n' ' ')）"
  printf '%s\n' "$(date -Is)" > "$STATE/runtime_limit_reached_at" 2>/dev/null || true
  exit 0
}
ssh_wsv() {
  # 远端执行单条命令并返回输出；失败时返回 unknown，保证轮询不会中断。
  ssh_ws "$1" 2>/dev/null || echo unknown
}
ws_svc_state() {
  # $1 = unit 名（工作站 systemd --user）
  ssh_wsv "systemctl --user show -p ActiveState --value '$1' 2>/dev/null"
}
ws_svc_result() {
  ssh_wsv "systemctl --user show -p Result --value '$1' 2>/dev/null"
}
svc_state_local() {
  # 本地采集是本机 systemd **用户**服务，必须在本地执行，不能走 ssh。
  systemctl --user show -p ActiveState --value ivfc-s2-collect.service 2>/dev/null || echo unknown
}
svc_state_ws_collect() {
  # 工作站采集是**系统**服务：systemctl show，不是 --user。
  ssh_wsv "systemctl show -p ActiveState --value ivfc-ws-collect.service 2>/dev/null"
}
remote_ready() {
  local ok
  ok=$(ssh_wsv "echo READY")
  [[ "$ok" == READY ]]
}

# ---------------------------------------------------------------------------
# 失败处理 / 汇总
# ---------------------------------------------------------------------------
write_failure_summary() {
  local msg="$1"
  {
    printf '# IVFC 自动训练流水线 - 中止\n\n'
    printf -- '- 时间: %s\n' "$(date -Is)"
    printf -- '- 原因: %s\n' "$msg"
    printf -- '- 日志: %s\n' "$LOG"
    printf -- '- 已完成阶段: '
    ls "$STATE"/*.done 2>/dev/null | sed 's|.*/||; s|\.done$||' | tr '\n' ' '
    printf '\n'
  } > "$ROOT/../research/project_docs/auto_train_summary.md"
  say "失败摘要已写入 $ROOT/../research/project_docs/auto_train_summary.md"
}
fail() {
  say "FATAL: $*"
  write_failure_summary "$*"
  exit 1
}

# ---------------------------------------------------------------------------
# 远端 Python 辅助脚本（通过 ssh stdin 写入 /tmp，不触碰仓库已有文件）
# ---------------------------------------------------------------------------
upload_merge_script() {
  ssh_ws "cat > /tmp/opencode/auto_train_merge.py" <<'PY'
import argparse, json, os, sys
p = argparse.ArgumentParser()
p.add_argument('--r10'); p.add_argument('--local'); p.add_argument('--ws')
p.add_argument('--out'); p.add_argument('--stats')
a = p.parse_args()

def load(path):
    rows = []
    if not os.path.isfile(path):
        print('missing input: ' + path, file=sys.stderr)
        return rows
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rows.append(json.loads(line))
            except Exception as e:
                print('bad json skipped: %s' % e, file=sys.stderr)
    return rows

srcs = [('r10', a.r10), ('local', a.local), ('ws', a.ws)]
counts = {}
seen = set()
merged = []
for name, path in srcs:
    rows = load(path)
    counts[name] = len(rows)
    for r in rows:
        key = (str(r.get('case_id', '')), str(r.get('source_frame', '')))
        if key in seen:
            continue
        seen.add(key)
        merged.append(r)

present = 0
missing = 0
for r in merged:
    feat = r.get('bev_feature', '')
    if feat and os.path.isfile(feat):
        present += 1
    else:
        missing += 1

with open(a.out, 'w', encoding='utf-8') as f:
    for r in merged:
        f.write(json.dumps(r, ensure_ascii=False) + '\n')

stats = dict(
    r10_rows=counts['r10'], local_rows=counts['local'], ws_rows=counts['ws'],
    merged_rows=len(merged), dedup_removed=sum(counts.values()) - len(merged),
    bev_total=len(merged), bev_present=present, bev_missing=missing,
)
with open(a.stats, 'w', encoding='utf-8') as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)
print(json.dumps(stats, ensure_ascii=False))
PY
}

upload_report_script() {
  ssh_ws "cat > /tmp/opencode/auto_train_report.py" <<'PY'
import argparse, datetime, json, re, sys
p = argparse.ArgumentParser()
p.add_argument('--log'); p.add_argument('--round')
p.add_argument('--start-line', type=int, default=0)
p.add_argument('--baseline-ce', type=float, required=True)
p.add_argument('--baseline-l1', type=float, required=True)
p.add_argument('--out'); p.add_argument('--stats')
a = p.parse_args()

step_re = re.compile(r'epoch=(\d+)\s+step=(\d+)\s+ce=([0-9.]+)\s+l1=([0-9.]+)')
val_re = re.compile(r'validation\s+epoch=(\d+)\s+n=(\d+)\s+ce=([0-9.]+)\s+l1=([0-9.]+)')

with open(a.log, encoding='utf-8', errors='replace') as f:
    all_lines = f.read().splitlines()
lines = all_lines[a.start_line:]

steps = {}
vals = {}
val_evidence = []
for line in lines:
    m = val_re.search(line)
    if m:
        e = int(m.group(1))
        vals[e] = dict(epoch=e, n=int(m.group(2)),
                       ce=float(m.group(3)), l1=float(m.group(4)))
        val_evidence.append(line.strip())
        continue
    m = step_re.search(line)
    if m:
        e = int(m.group(1))
        steps[e] = dict(epoch=e, step=int(m.group(2)),
                        ce=float(m.group(3)), l1=float(m.group(4)))

epochs = sorted(set(steps) | set(vals))
per_epoch = []
for e in epochs:
    per_epoch.append(dict(epoch=e, last_step=steps.get(e), validation=vals.get(e)))

final = None
source = None
for e in reversed(epochs):
    if vals.get(e):
        final = vals[e]
        source = 'validation'
        break
if final is None and epochs:
    final = steps.get(epochs[-1])
    source = 'last_step'

ce = final['ce'] if final else None
l1 = final['l1'] if final else None
ce_delta = l1_delta = None
ce_imp = l1_imp = improved = False
if ce is not None:
    ce_delta = round(ce - a.baseline_ce, 4)
    l1_delta = round(l1 - a.baseline_l1, 4)
    ce_imp = ce < a.baseline_ce
    l1_imp = l1 < a.baseline_l1
    improved = ce_imp and l1_imp

stats = dict(
    round=a.round, generated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
    log=a.log, log_lines_total=len(all_lines), start_line=a.start_line,
    baseline=dict(ce=a.baseline_ce, l1=a.baseline_l1),
    per_epoch=per_epoch, final=final, final_source=source,
    ce_delta=ce_delta, l1_delta=l1_delta,
    ce_improved=ce_imp, l1_improved=l1_imp, improved=improved,
    val_evidence=val_evidence[-8:],
)
with open(a.stats, 'w', encoding='utf-8') as f:
    json.dump(stats, f, ensure_ascii=False, indent=2)

L = []
L.append('# %s 训练分析报告' % a.round)
L.append('')
L.append('- 生成时间: %s' % stats['generated_at'])
L.append('- 训练日志: `%s`' % a.log)
L.append('- 解析范围: 第 %d 行起（共 %d 行）' % (a.start_line, len(all_lines)))
L.append('- r11 基线: CE=%s / L1=%s' % (a.baseline_ce, a.baseline_l1))
L.append('')
L.append('## 每 epoch 指标')
L.append('')
L.append('| epoch | 最后一步 ce | 最后一步 l1 | 验证 n | 验证 ce | 验证 l1 |')
L.append('|---|---|---|---|---|---|')
for row in per_epoch:
    s = row['last_step'] or {}
    v = row['validation'] or {}
    L.append('| %s | %s | %s | %s | %s | %s |' % (
        row['epoch'], s.get('ce', '-'), s.get('l1', '-'),
        v.get('n', '-'), v.get('ce', '-'), v.get('l1', '-')))
L.append('')
L.append('## 与 r11 基线对比')
L.append('')
if final:
    L.append('- 最终指标来源: `%s`（优先 validation，与基线口径一致）' % source)
    L.append('- CE: %.4f -> %.4f (Δ=%+.4f, %s)' % (
        a.baseline_ce, ce, ce_delta, '改进' if ce_imp else '未改进'))
    L.append('- L1: %.4f -> %.4f (Δ=%+.4f, %s)' % (
        a.baseline_l1, l1, l1_delta, '改进' if l1_imp else '未改进'))
    L.append('- 综合判定（CE 与 L1 同时下降）: **%s**' % ('改进' if improved else '未改进'))
else:
    L.append('- 未在日志中解析到任何 `epoch=N step=... ce=... l1=...` 或 `validation epoch=...` 行；无法比较。')
L.append('')
if val_evidence:
    L.append('## 验证行原文（最后 %d 条）' % len(val_evidence))
    L.append('')
    for line in val_evidence:
        L.append('```')
        L.append(line)
        L.append('```')
L.append('')
L.append('> 说明：红绿灯帧数据 `data/sft/traffic_light_frames.jsonl` 来自无 BEV 特征的失败 case，')
L.append('> 没有对应 `.pt`，按约定**未加入训练集**，因此不参与本报告指标。')
L.append('')
with open(a.out, 'w', encoding='utf-8') as f:
    f.write('\n'.join(L))
print(json.dumps(dict(final=final, improved=improved, report=a.out), ensure_ascii=False))
PY
}

upload_config_script() {
  ssh_ws "cat > /tmp/opencode/auto_train_config.py" <<'PY'
import argparse, re
p = argparse.ArgumentParser()
p.add_argument('--src'); p.add_argument('--dst')
p.add_argument('--out-dir'); p.add_argument('--init-lora')
p.add_argument('--lr'); p.add_argument('--epochs')
a = p.parse_args()
text = open(a.src, encoding='utf-8').read()
for key, val in [('output_dir', a.out_dir), ('init_lora', a.init_lora),
                 ('lr', a.lr), ('epochs', a.epochs)]:
    pat = re.compile(r'(?m)^(' + re.escape(key) + r'\s*:\s*)\S+')
    text, n = pat.subn(lambda m: m.group(1) + val, text, count=1)
    if n == 0:
        raise SystemExit('field not found in config: ' + key)
open(a.dst, 'w', encoding='utf-8').write(text)
print('wrote ' + a.dst)
PY
}

# ---------------------------------------------------------------------------
# 阶段 1: 等待两端采集自然结束（只读，不停服务）
# ---------------------------------------------------------------------------
stage_wait_collect() {
  skip_if_done wait_collect && return 0
  if (( DRY_RUN )); then
    say "[DRY_RUN] wait_collect: 每 ${INTERVAL}s 只读检查两端 ActiveState，直到 inactive/failed 才继续；不会停止采集服务"
    say "[DRY_RUN] 当前 local=$(svc_state_local) ws=$(svc_state_ws_collect)"
    return 0
  fi

  local end_file="$STATE/collect_end.txt"
  touch "$end_file"
  local local_done=0 ws_done=0
  grep -q '^local=' "$end_file" 2>/dev/null && local_done=1
  grep -q '^ws=' "$end_file" 2>/dev/null && ws_done=1
  say "等待采集结束: local_done=$local_done ws_done=$ws_done (interval=${INTERVAL}s)"

  while (( local_done == 0 || ws_done == 0 )); do
    elapsed_exceeded && finish_runtime_limit
    local ls_='-' ws_='-'
    if (( local_done == 0 )); then
      ls_=$(systemctl --user show -p ActiveState ivfc-s2-collect.service 2>/dev/null | sed 's/^ActiveState=//')
      ls_=${ls_:-unknown}
      if [[ "$ls_" == inactive || "$ls_" == failed ]]; then
        printf 'local=%s\n' "$(date -Is)" >> "$end_file"
        local_done=1
        say "本地采集结束 ($ls_)"
      fi
    fi
    if (( ws_done == 0 )); then
      ws_=$(ssh_ws "systemctl show -p ActiveState ivfc-ws-collect.service 2>/dev/null | sed 's/^ActiveState=//'" 2>/dev/null)
      ws_=${ws_:-unknown}
      if [[ "$ws_" == inactive || "$ws_" == failed ]]; then
        printf 'ws=%s\n' "$(date -Is)" >> "$end_file"
        ws_done=1
        say "工作站采集结束 ($ws_)"
      fi
    fi
    say "采集监督: local=$ls_ ws=$ws_ done(local=$local_done,ws=$ws_done)"
    (( local_done == 1 && ws_done == 1 )) && break
    sleep "$INTERVAL"
  done
  mark_done wait_collect
  say "两端采集均结束，继续后续阶段"
  return 0
}

# ---------------------------------------------------------------------------
# 阶段 2: rsync 本地特征到工作站
# ---------------------------------------------------------------------------
stage_rsync() {
  skip_if_done rsync && return 0
  if (( DRY_RUN )); then
    say "[DRY_RUN] rsync -av '$LOCAL_FEATURES/' '$SSH_TARGET:$WS_LOCAL_FEATURES/'  (不删除远端任何文件)"
    return 0
  fi
  [[ -d "$LOCAL_FEATURES" ]] || { say "本地特征目录不存在: $LOCAL_FEATURES"; return 1; }
  say "rsync 本地特征 -> 工作站 $WS_LOCAL_FEATURES"
  rsync -av --stats -e "$(ssh_rsync_e)" "$LOCAL_FEATURES/" "$SSH_TARGET:$WS_LOCAL_FEATURES/" >> "$LOG" 2>&1
  local rc=$?
  say "rsync rc=$rc"
  (( rc == 0 )) || return 1
  local n
  n=$(ssh_wsv "find '$WS_LOCAL_FEATURES' -name '*.pt' 2>/dev/null | wc -l")
  say "工作站 local_features .pt 数量=$n"
  mark_done rsync
  return 0
}

# ---------------------------------------------------------------------------
# 阶段 3: 本地生成 r12 jsonl
# ---------------------------------------------------------------------------
stage_build_local() {
  skip_if_done build_local && return 0
  if (( DRY_RUN )); then
    say "[DRY_RUN] 本地 python3 '$LOCAL_BUILD' --runs-root '$COLLECT_DIR/runs/high-quality-s2-expand' --feature-base '$WS_LOCAL_FEATURES' --passed-only --out /tmp/opencode/r12_local.jsonl"
    return 0
  fi
  say "本地构建 r12_local.jsonl"
  python3 "$LOCAL_BUILD" \
    --runs-root "$COLLECT_DIR/runs/high-quality-s2-expand" \
    --feature-base "$WS_LOCAL_FEATURES" \
    --passed-only \
    --out /tmp/opencode/r12_local.jsonl >> "$LOG" 2>&1 || return 1
  local n
  n=$(wc -l < /tmp/opencode/r12_local.jsonl)
  say "本地 r12_local.jsonl 行数=$n"
  (( n > 0 )) || return 1
  mark_done build_local
  return 0
}

# ---------------------------------------------------------------------------
# 阶段 4: 工作站生成 ws 特征 jsonl
# ---------------------------------------------------------------------------
stage_build_ws() {
  skip_if_done build_ws && return 0
  if (( DRY_RUN )); then
    say "[DRY_RUN] 工作站 python '$WS_BUILD' --runs-root '$WS_RUNS' --feature-base '$WS_FEATURES' --passed-only --out /tmp/opencode/r12_ws.jsonl"
    return 0
  fi
  say "工作站构建 r12_ws.jsonl"
  ssh_ws "mkdir -p /tmp/opencode && cd '$WS' && '$PYTHON' '$WS_BUILD' \
    --runs-root '$WS_RUNS' --feature-base '$WS_FEATURES' --passed-only \
    --out /tmp/opencode/r12_ws.jsonl" >> "$LOG" 2>&1 || return 1
  local n
  n=$(ssh_wsv "wc -l < /tmp/opencode/r12_ws.jsonl 2>/dev/null")
  say "工作站 r12_ws.jsonl 行数=$n"
  [[ "$n" =~ ^[0-9]+$ ]] && (( n > 0 )) || return 1
  mark_done build_ws
  return 0
}

# ---------------------------------------------------------------------------
# 阶段 5: 拼接 + 去重 + 校验 + 写 r12_mixed.jsonl
# ---------------------------------------------------------------------------
stage_merge() {
  skip_if_done merge && return 0
  if (( DRY_RUN )); then
    say "[DRY_RUN] 上传合并脚本；scp /tmp/opencode/r12_local.jsonl -> 工作站；合并 r10_mixed + local + ws，按 (case_id,source_frame) 去重，校验 bev_feature 缺失数=0 后写 '$R12_DATA'"
    return 0
  fi
  upload_merge_script || return 1
  scp -F "$SSH_CONFIG" -o BatchMode=yes -o ConnectTimeout=20 /tmp/opencode/r12_local.jsonl "$SSH_TARGET:/tmp/opencode/r12_local.jsonl" >> "$LOG" 2>&1 || return 1
  local out
  out=$(ssh_ws "'$PYTHON' /tmp/opencode/auto_train_merge.py \
    --r10 '$WS/sft_data/r10_mixed.jsonl' \
    --local /tmp/opencode/r12_local.jsonl \
    --ws /tmp/opencode/r12_ws.jsonl \
    --out '$R12_DATA' \
    --stats /tmp/opencode/r12_counts.json" 2>&1) || { say "合并失败: $out"; return 1; }
  say "合并统计: $out"
  ssh_ws "cat /tmp/opencode/r12_counts.json" > "$STATE/counts.json" 2>/dev/null || return 1
  local missing
  missing=$(python3 -c "import json;print(json.load(open('$STATE/counts.json'))['bev_missing'])" 2>/dev/null)
  [[ "$missing" == 0 ]] || { say "bev_feature 缺失数=$missing（要求 0），停止"; return 1; }
  mark_done merge
  return 0
}

# ---------------------------------------------------------------------------
# 训练服务通用：创建 unit / 启动或复用 / 等待结束
# ---------------------------------------------------------------------------
create_sft_unit() {
  # $1=round(r12/r13)  $2=config 相对路径
  local round="$1" cfg="$2"
  ssh_ws "mkdir -p '$WS_UNIT_DIR' && cat > '$WS_UNIT_DIR/ivfc-sft-${round}.service'" <<UNIT
[Unit]
Description=IVFC SFT ${round} fine-tuning
After=network-online.target

[Service]
Type=oneshot
WorkingDirectory=${WS}/third_party/AutoMoT-release
ExecStart=${PYTHON} -u train/ivfc_sft.py --config train/configs/${cfg}
StandardOutput=append:${WS}/sft_train_${round}.log
StandardError=append:${WS}/sft_train_${round}.log

[Install]
WantedBy=default.target
UNIT
  local rc=$?
  (( rc == 0 )) || return 1
  ssh_ws "systemctl --user daemon-reload" || return 1
  return 0
}

run_training() {
  # $1=round  $2=unit  $3=config  $4=stage名
  local round="$1" unit="$2" cfg="$3" stage="$4"
  local log="$WS/sft_train_${round}.log"
  local start_line state result rc=0

  create_sft_unit "$round" "$cfg" || return 1

  start_line=$(ssh_wsv "wc -l < '$log' 2>/dev/null")
  [[ "$start_line" =~ ^[0-9]+$ ]] || start_line=0
  printf '%s\n' "$start_line" > "$STATE/${round}_log_start"

  state=$(ws_svc_state "$unit")
  if [[ "$state" == inactive || "$state" == failed ]]; then
    result=$(ws_svc_result "$unit")
    if [[ "$result" == success ]]; then
      say "$round unit 已成功完成（Result=success），不重复启动"
      mark_done "$stage"
      return 0
    fi
    ssh_ws "systemctl --user reset-failed '$unit' 2>/dev/null || true" >/dev/null 2>&1
    say "启动 $unit (config=$cfg, log从第 ${start_line} 行开始解析)"
    # oneshot 服务的 `systemctl start` 默认会阻塞到训完；必须 --no-block 才能边跑边轮询。
    ssh_ws "systemctl --user start --no-block '$unit'" >> "$LOG" 2>&1 || return 1
  else
    say "$unit 当前 state=$state，复用现有运行，不重复启动"
  fi

  local unknown_streak=0
  while :; do
    elapsed_exceeded && finish_runtime_limit
    state=$(ws_svc_state "$unit")
    if [[ "$state" == active || "$state" == activating || "$state" == unknown ]]; then
      if [[ "$state" == unknown ]]; then
        unknown_streak=$((unknown_streak + 1))
        if (( unknown_streak >= 10 )); then
          say "$round 轮询连续 ${unknown_streak} 次无法读取工作站状态，停止等待"
          return 1
        fi
      else
        unknown_streak=0
      fi
      local tail_line
      tail_line=$(ssh_wsv "tail -n 1 '$log' 2>/dev/null | cut -c1-200")
      say "$round 训练中... state=$state | $tail_line"
      sleep "$POLL"
      continue
    fi
    result=$(ws_svc_result "$unit")
    say "$round 训练结束: ActiveState=$state Result=$result"
    rc=0
    break
  done

  if [[ "$result" == success ]]; then
    mark_done "$stage"
    return 0
  fi
  say "$round 训练失败，最后日志尾部："
  ssh_wsv "tail -n 20 '$log' 2>/dev/null" | tee -a "$LOG"
  return 1
}

stage_train_r12() {
  skip_if_done train_r12 && return 0
  if (( DRY_RUN )); then
    say "[DRY_RUN] 在 ws 创建并启动 '$R12_UNIT'（WorkingDirectory=third_party/AutoMoT-release, config=$R12_CFG），轮询 ActiveState 到 inactive，失败则写报告并停止"
    return 0
  fi
  remote_ready || { say "工作站 SSH 不可用"; return 1; }
  run_training r12 "$R12_UNIT" "$R12_CFG" train_r12
}

# ---------------------------------------------------------------------------
# 阶段 6: 解析 r12 -> 本地 + 工作站报告
# ---------------------------------------------------------------------------
stage_report_r12() {
  skip_if_done report_r12 && return 0
  if (( DRY_RUN )); then
    say "[DRY_RUN] 解析 sft_train_r12.log（每 epoch 最后一步 + validation），与基线 CE=$BASELINE_CE/L1=$BASELINE_L1 比较，写本地与 ws 的 docs/r12_training_report.md"
    return 0
  fi
  upload_report_script || return 1
  local start_line
  start_line=$(cat "$STATE/r12_log_start" 2>/dev/null || echo 0)
  ssh_ws "mkdir -p '$WS/docs'" || return 1
  ssh_ws "'$PYTHON' /tmp/opencode/auto_train_report.py \
    --log '$WS/sft_train_r12.log' --round r12 --start-line $start_line \
    --baseline-ce $BASELINE_CE --baseline-l1 $BASELINE_L1 \
    --out '$WS/docs/r12_training_report.md' \
    --stats /tmp/opencode/r12_stats.json" >> "$LOG" 2>&1 || return 1
  scp -F "$SSH_CONFIG" -o BatchMode=yes -o ConnectTimeout=20 "$SSH_TARGET:'$WS/docs/r12_training_report.md'" "$ROOT/../research/project_docs/r12_training_report.md" >> "$LOG" 2>&1 || return 1
  scp -F "$SSH_CONFIG" -o BatchMode=yes -o ConnectTimeout=20 "$SSH_TARGET:/tmp/opencode/r12_stats.json" "$STATE/r12_stats.json" >> "$LOG" 2>&1 || return 1
  say "r12 报告已写入本地与工作站 docs/r12_training_report.md"
  mark_done report_r12
  return 0
}

# ---------------------------------------------------------------------------
# 阶段 7: 生成 r13 配置（更小 lr、1 epoch、从 r12 final 继续）
# ---------------------------------------------------------------------------
stage_config_r13() {
  skip_if_done config_r13 && return 0
  if (( DRY_RUN )); then
    say "[DRY_RUN] 复制 $R12_CFG -> $R13_CFG 并改 output_dir=sft_out_r13 init_lora=sft_out_r12/final lr=7.5e-6 epochs=1"
    return 0
  fi
  local final_dir="$WS/sft_out_r12/final"
  local ok
  ok=$(ssh_wsv "[ -d '$final_dir' ] && echo YES || echo NO")
  [[ "$ok" == YES ]] || { say "r12 final 权重不存在: $final_dir，不能启动 r13"; return 1; }
  upload_config_script || return 1
  ssh_ws "'$PYTHON' /tmp/opencode/auto_train_config.py \
    --src '$WS/third_party/AutoMoT-release/$R12_CFG' \
    --dst '$WS/third_party/AutoMoT-release/$R13_CFG' \
    --out-dir '$WS/sft_out_r13' \
    --init-lora '$final_dir' \
    --lr 7.5e-6 --epochs 1" >> "$LOG" 2>&1 || return 1
  ssh_ws "grep -E '^(output_dir|init_lora|lr|epochs):' '$WS/third_party/AutoMoT-release/$R13_CFG'" | tee -a "$LOG"
  mark_done config_r13
  return 0
}

# ---------------------------------------------------------------------------
# 阶段 8/9: r13 训练 + 报告
# ---------------------------------------------------------------------------
stage_train_r13() {
  skip_if_done train_r13 && return 0
  if (( DRY_RUN )); then
    say "[DRY_RUN] 在 ws 创建并启动 '$R13_UNIT'（config=$R13_CFG），轮询 ActiveState 到 inactive"
    return 0
  fi
  remote_ready || { say "工作站 SSH 不可用"; return 1; }
  run_training r13 "$R13_UNIT" "$R13_CFG" train_r13
}

stage_report_r13() {
  skip_if_done report_r13 && return 0
  if (( DRY_RUN )); then
    say "[DRY_RUN] 解析 sft_train_r13.log，与 r11 基线比较，写 docs/r13_training_report.md（本地+ws）"
    return 0
  fi
  upload_report_script || return 1
  local start_line
  start_line=$(cat "$STATE/r13_log_start" 2>/dev/null || echo 0)
  ssh_ws "'$PYTHON' /tmp/opencode/auto_train_report.py \
    --log '$WS/sft_train_r13.log' --round r13 --start-line $start_line \
    --baseline-ce $BASELINE_CE --baseline-l1 $BASELINE_L1 \
    --out '$WS/docs/r13_training_report.md' \
    --stats /tmp/opencode/r13_stats.json" >> "$LOG" 2>&1 || return 1
  scp -F "$SSH_CONFIG" -o BatchMode=yes -o ConnectTimeout=20 "$SSH_TARGET:'$WS/docs/r13_training_report.md'" "$ROOT/../research/project_docs/r13_training_report.md" >> "$LOG" 2>&1 || return 1
  scp -F "$SSH_CONFIG" -o BatchMode=yes -o ConnectTimeout=20 "$SSH_TARGET:/tmp/opencode/r13_stats.json" "$STATE/r13_stats.json" >> "$LOG" 2>&1 || return 1
  say "r13 报告已写入本地与工作站 docs/r13_training_report.md"
  mark_done report_r13
  return 0
}

# ---------------------------------------------------------------------------
# 阶段 10: 最终汇总
# ---------------------------------------------------------------------------
stage_summary() {
  skip_if_done summary && return 0
  if (( DRY_RUN )); then
    say "[DRY_RUN] 汇总采集结束时间、各阶段行数、r12/r13 CE/L1、是否改进、权重路径 -> $ROOT/../research/project_docs/auto_train_summary.md"
    return 0
  fi
  python3 - "$STATE" "$ROOT/../research/project_docs/auto_train_summary.md" "$WS" <<'PY'
import datetime, json, os, sys
state, out, ws = sys.argv[1:4]

def read_json(path, default=None):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except Exception:
        return default if default is not None else {}

counts = read_json(os.path.join(state, 'counts.json'))
r12 = read_json(os.path.join(state, 'r12_stats.json'))
r13 = read_json(os.path.join(state, 'r13_stats.json'))
end_times = {}
p = os.path.join(state, 'collect_end.txt')
if os.path.isfile(p):
    for line in open(p, encoding='utf-8'):
        if '=' in line:
            k, v = line.rstrip().split('=', 1)
            end_times[k] = v

def metrics(stats):
    f = stats.get('final') or {}
    return f.get('ce'), f.get('l1'), stats.get('final_source', '-'), stats.get('improved')

r12ce, r12l1, r12src, r12imp = metrics(r12)
r13ce, r13l1, r13src, r13imp = metrics(r13)
def fmt(x):
    return '-' if x is None else ('%.4f' % x)

L = []
L.append('# IVFC 自动训练流水线总结')
L.append('')
L.append('- 生成时间: %s' % datetime.datetime.now(datetime.timezone.utc).isoformat())
L.append('- 流水线日志: `%s/autopilot_collect/auto_train.log`' %
         '/home/husky/IdeaProjects/ivfc2026/Open_Docker')
L.append('')
L.append('## 采集结束时间')
L.append('')
L.append('| 端 | 结束时间 |')
L.append('|---|---|')
L.append('| 本地 ivfc-s2-collect.service | %s |' % end_times.get('local', '-'))
L.append('| 工作站 ivfc-ws-collect.service（系统服务） | %s |' % end_times.get('ws', '-'))
L.append('')
L.append('> 两端均为自然结束；流水线全程只读状态，未停止/重启采集服务。')
L.append('')
L.append('## 数据集各阶段行数')
L.append('')
L.append('| 阶段 | 行数 |')
L.append('|---|---|')
L.append('| 基线 r10_mixed.jsonl | %s |' % counts.get('r10_rows', '-'))
L.append('| 本地 high-quality-s2-expand (passed) | %s |' % counts.get('local_rows', '-'))
L.append('| 工作站 ws-expand (passed) | %s |' % counts.get('ws_rows', '-'))
L.append('| 去重移除 | %s |' % counts.get('dedup_removed', '-'))
L.append('| r12_mixed.jsonl 总计 | %s |' % counts.get('merged_rows', '-'))
L.append('| bev_feature 命中 / 缺失 | %s / %s |' %
         (counts.get('bev_present', '-'), counts.get('bev_missing', '-')))
L.append('')
L.append('> `data/sft/traffic_light_frames.jsonl` 的红绿灯帧来自无 BEV 特征的失败 case，')
L.append('> 没有 `.pt` 文件，按约定**未加入**训练集。')
L.append('')
L.append('## 训练结果（r11 基线 CE=0.1793 / L1=0.1250）')
L.append('')
L.append('| 轮次 | CE | L1 | 指标来源 | 相对基线是否改进 |')
L.append('|---|---|---|---|---|')
L.append('| r12 | %s | %s | %s | %s |' %
         (fmt(r12ce), fmt(r12l1), r12src, '是' if r12imp else '否'))
L.append('| r13 | %s | %s | %s | %s |' %
         (fmt(r13ce), fmt(r13l1), r13src, '是' if r13imp else '否'))
L.append('')
L.append('> 指标来源优先取 `validation epoch=...`（与 r11 基线 0.1793/0.1250 同口径）；')
L.append('> 若日志无验证行则回退到每 epoch 最后一步的 `ce/l1`。判定“改进”要求 CE 与 L1 同时下降。')
L.append('')
L.append('## 权重路径')
L.append('')
L.append('- r12 LoRA: `%s/sft_out_r12/final`' % ws)
L.append('- r13 LoRA: `%s/sft_out_r13/final`' % ws)
L.append('- r12 BEV adapter: `%s/sft_out_r12/final/bev_adapter.safetensors`' % ws)
L.append('- r13 BEV adapter: `%s/sft_out_r13/final/bev_adapter.safetensors`' % ws)
L.append('')
L.append('## 报告文件')
L.append('')
L.append('- `docs/r12_training_report.md`（本地 + 工作站）')
L.append('- `docs/r13_training_report.md`（本地 + 工作站）')
L.append('')
with open(out, 'w', encoding='utf-8') as f:
    f.write('\n'.join(L))
print('summary -> ' + out)
PY
  local rc=$?
  (( rc == 0 )) || return 1
  ssh_ws "mkdir -p '$WS/docs'" >/dev/null 2>&1 || true
  scp -F "$SSH_CONFIG" -o BatchMode=yes -o ConnectTimeout=20 "$ROOT/../research/project_docs/auto_train_summary.md" "$SSH_TARGET:'$WS/docs/auto_train_summary.md'" >> "$LOG" 2>&1 || true
  say "最终汇总已写入 $ROOT/../research/project_docs/auto_train_summary.md（并同步到工作站）"
  mark_done summary
  return 0
}

# ---------------------------------------------------------------------------
# 主流程
# ---------------------------------------------------------------------------
main() {
  PIPELINE_START_EPOCH=$(date +%s)
  say "===== 自动训练流水线启动 DRY_RUN=$DRY_RUN pid=$$ max_hours=$MAX_RUNTIME_HOURS ====="
  say "ROOT=$ROOT WS=$WS SSH=$SSH_TARGET cfg=$SSH_CONFIG interval=${INTERVAL}s poll=${POLL}s"
  if (( DRY_RUN )); then
    say "[DRY_RUN] 计划: wait_collect -> rsync -> build_local -> build_ws -> merge -> train_r12 -> report_r12 -> config_r13 -> train_r13 -> report_r13 -> summary"
  else
    local ws_wait_log=0
    while ! remote_ready; do
      elapsed_exceeded && finish_runtime_limit
      if (( $(date +%s) - ws_wait_log >= 60 )); then
        say "工作站 SSH 暂不可用（${SSH_TARGET} via ${SSH_CONFIG}），继续等待（上限 ${MAX_RUNTIME_HOURS}h）"
        ws_wait_log=$(date +%s)
      fi
      sleep 10
    done
  fi

  elapsed_exceeded && finish_runtime_limit
  stage_wait_collect   || fail "采集监督阶段失败"
  elapsed_exceeded && finish_runtime_limit
  stage_rsync          || fail "rsync 阶段失败"
  elapsed_exceeded && finish_runtime_limit
  stage_build_local    || fail "本地数据集构建失败"
  elapsed_exceeded && finish_runtime_limit
  stage_build_ws       || fail "工作站数据集构建失败"
  elapsed_exceeded && finish_runtime_limit
  stage_merge          || fail "数据集合并/校验失败"
  elapsed_exceeded && finish_runtime_limit
  stage_train_r12      || fail "r12 训练失败（见 $WS/sft_train_r12.log）"
  elapsed_exceeded && finish_runtime_limit
  stage_report_r12     || fail "r12 报告解析失败"
  elapsed_exceeded && finish_runtime_limit
  stage_config_r13     || fail "r13 配置生成失败"
  elapsed_exceeded && finish_runtime_limit
  stage_train_r13      || fail "r13 训练失败（见 $WS/sft_train_r13.log）"
  elapsed_exceeded && finish_runtime_limit
  stage_report_r13     || fail "r13 报告解析失败"
  elapsed_exceeded && finish_runtime_limit
  stage_summary        || fail "汇总失败"

  say "===== 流水线全部完成 ====="
  return 0
}

main "$@"
