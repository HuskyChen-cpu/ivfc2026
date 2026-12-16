#!/usr/bin/env bash
# =============================================================================
# run_closed_loop.sh —— IVFC AutoMoT 闭环冒烟（本地 Agent + 工作站 remote 模型服务）
#
# 用法：
#   bash autopilot_collect/run_closed_loop.sh                       # CASE_ID=S1-0001 VIEW=none
#   bash autopilot_collect/run_closed_loop.sh S3-0001 both          # 位置参数优先
#   CASE_ID=S9-0003 VIEW=front bash autopilot_collect/run_closed_loop.sh
#   systemd oneshot: ExecStart=/usr/bin/bash .../run_closed_loop.sh S1-0001 none
#
# 本脚本复用 running/run.sh（workstation_automot 模式）拉起 controller.py：
# 只新增本文件，不改 sdk/、controller.py、running/config.sh 或任何现有文件。
# 输出目录按时间戳独立创建；结束后打印 driving.status / 步数 / fps /
# bev_source / weights_source / 安全层介入次数。拿不到的指标写 null，不伪造。
# =============================================================================
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
RUN_SH="$ROOT/running/run.sh"
LOCK_FILE="$HERE/.run_closed_loop.lock"

log()  { printf '[loop] %s\n' "$*"; }
warn() { printf '[loop][WARN] %s\n' "$*" >&2; }
die()  { printf '[loop][ERROR] %s\n' "$*" >&2; exit 2; }

# 单实例串行：避免两个仿真/两个 Agent 同时抢端口或污染输出目录。
command -v flock >/dev/null 2>&1 || die '本机没有 flock 命令'
exec 9>"$LOCK_FILE"
flock -n 9 || die "已有闭环脚本实例在运行（锁：$LOCK_FILE）"

# ---- 参数 -------------------------------------------------------------------
CASE_ID="${1:-${CASE_ID:-S1-0001}}"
VIEW="${2:-${VIEW:-none}}"
AGENT_IMAGE="${AGENT_IMAGE:-myteam/model:remote-v4}"
MODEL_ENDPOINT="${IVFC_MODEL_ENDPOINT:-http://192.168.50.2:50052/infer}"
CAMERA_IDS="${IVFC_CAMERA_IDS:-front,front_right,rear_right,rear,rear_left,front_left}"
BEV_MODE="${IVFC_BEV_MODE:-6ch}"
SAFETY_LAYER="${IVFC_SAFETY_LAYER:-1}"
BEV_ENCODER_DIR="${IVFC_BEV_ENCODER_DIR:-/app/automot_src/Automot/mot/modeling/bev_encoder}"
HISTORY_STRIDE="${IVFC_HISTORY_STRIDE:-10}"

[[ "$CASE_ID" =~ ^[A-Za-z0-9_-]+$ ]] || die "CASE_ID 含非法字符：$CASE_ID"
case "$VIEW" in
  none|front|topdown|both) ;;
  *) die "VIEW 必须是 none/front/topdown/both，当前：$VIEW" ;;
esac
[[ "$MODEL_ENDPOINT" =~ ^http://[A-Za-z0-9._:/-]+/infer$ ]] || \
  die "IVFC_MODEL_ENDPOINT 必须是 http://host:port/infer，当前：$MODEL_ENDPOINT"

[[ -r "$RUN_SH" ]] || die "找不到 $RUN_SH"
command -v docker >/dev/null 2>&1 || die '本机没有 docker 命令'
docker image inspect "$AGENT_IMAGE" >/dev/null 2>&1 || \
  die "本机没有镜像 $AGENT_IMAGE（请先构建/拉取 remote-v3）"

# host.py 对算法容器只透传固定白名单。若本地 SDK 未包含下列 key，必须确保
# remote-v3 镜像 ENV 已内置它们，否则 6V/6ch/安全层不会真正生效。
if [[ -r "$ROOT/sdk/host.py" ]] \
   && ! grep -q 'IVFC_CAMERA_IDS' "$ROOT/sdk/host.py"; then
  warn '当前 sdk/host.py 不透传 IVFC_CAMERA_IDS/BEV_MODE/SAFETY_LAYER/BEV_ENCODER_DIR；'
  warn '请确认 remote-v3 镜像 ENV 已内置这些值，验收时以 bev_source/安全层日志为准。'
fi

# ---- 输出目录（独立时间戳） --------------------------------------------------
STAMP="$(date +%Y%m%dT%H%M%S)"
OUT_ROOT="${OUTPUT_ROOT:-$HERE/closed_loop_runs/${STAMP}-${CASE_ID}}"
mkdir -p "$OUT_ROOT" || die "无法创建输出目录：$OUT_ROOT"

log "CASE_ID=$CASE_ID VIEW=$VIEW 镜像=$AGENT_IMAGE"
log "endpoint=$MODEL_ENDPOINT camera_ids=$CAMERA_IDS bev_mode=$BEV_MODE"
log "safety_layer=$SAFETY_LAYER bev_encoder_dir=$BEV_ENCODER_DIR"
log "输出目录=$OUT_ROOT"

# ---- 通过 running/run.sh 的 workstation_automot 模式拉起 controller.py ------
# env 高于 config.sh 默认值；未列出的超时/资源变量沿用调用方或 config.sh 默认。
env \
  MODEL_SOURCE=workstation_automot \
  AGENT_IMAGE="$AGENT_IMAGE" \
  CASE_ID="$CASE_ID" \
  VIEW="$VIEW" \
  WORKSTATION_MODEL_ENDPOINT="$MODEL_ENDPOINT" \
  IVFC_BACKEND=remote \
  IVFC_MODEL_ENDPOINT="$MODEL_ENDPOINT" \
  IVFC_MODEL_TIMEOUT="${IVFC_MODEL_TIMEOUT:-60}" \
  IVFC_MODEL_PERIOD_STEPS="${IVFC_MODEL_PERIOD_STEPS:-4}" \
  IVFC_MODEL_MAX_ERRORS="${IVFC_MODEL_MAX_ERRORS:-20}" \
  IVFC_CAMERA_IDS="$CAMERA_IDS" \
  IVFC_BEV_MODE="$BEV_MODE" \
  IVFC_SAFETY_LAYER="$SAFETY_LAYER" \
  IVFC_BEV_ENCODER_DIR="$BEV_ENCODER_DIR" \
  IVFC_HISTORY_STRIDE="$HISTORY_STRIDE" \
  IVFC_OFFICIAL_SPEED_LIMIT="${IVFC_OFFICIAL_SPEED_LIMIT:-1}" \
  WALL_TIMEOUT="${WALL_TIMEOUT:-600}" \
  STEP_TIMEOUT="${STEP_TIMEOUT:-120}" \
  AGENT_CPUS="${AGENT_CPUS:-8}" \
  AGENT_GPU="${AGENT_GPU:-none}" \
  SIM_GPU="${SIM_GPU:-0}" \
  PREVIEW_PORT="${PREVIEW_PORT:-8765}" \
  OUTPUT_ROOT="$OUT_ROOT" \
  bash "$RUN_SH"
RC=$?

# ---- 结果摘要（拿不到写 null，不伪造） ---------------------------------------
SUMMARY_JSON="$OUT_ROOT/closed_loop_summary.json"

PYTHON_BIN="${PYTHON:-}"
if [[ -z "$PYTHON_BIN" ]]; then
  if [[ -x /home/husky/anaconda3/envs/ivfc2026/bin/python ]]; then
    PYTHON_BIN=/home/husky/anaconda3/envs/ivfc2026/bin/python
  elif command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN="$(command -v python3)"
  fi
fi
[[ -n "$PYTHON_BIN" && -x "$PYTHON_BIN" ]] || die '找不到 Python，无法生成摘要'

"$PYTHON_BIN" - "$OUT_ROOT" "$CASE_ID" "$MODEL_ENDPOINT" "$SUMMARY_JSON" "$RC" <<'PY'
import glob
import json
import os
import sys
from urllib.parse import urlparse

out_root, case_id, endpoint, summary_path, rc = sys.argv[1:6]

def jget(obj, *keys):
    for k in keys:
        obj = obj.get(k) if isinstance(obj, dict) else None
    return obj

def first(patterns):
    for pat in patterns:
        hits = sorted(glob.glob(pat))
        if hits:
            return hits[0]
    return ''

report = first([os.path.join(out_root, '*', '0001-*', 'report.json')])
case_dir = os.path.dirname(report) if report else ''
events = os.path.join(case_dir, 'algorithm_output', 'agent_events.jsonl') if case_dir else ''
agent_log = os.path.join(case_dir, 'agent.log') if case_dir else ''
controls = os.path.join(case_dir, 'evaluation', 'case', 'controls.jsonl') if case_dir else ''

# driving.status：官方 report.json 字段；缺失写 null。
driving_status = None
if report and os.path.isfile(report):
    try:
        with open(report, encoding='utf-8') as fh:
            driving_status = jget(json.load(fh), 'driving', 'status')
    except Exception:
        driving_status = None

# step 事件、bev_source、安全层介入次数：来自 agent_events.jsonl。
step_events = []
safety_dedicated = 0
safety_from_steps = 0
if events and os.path.isfile(events):
    try:
        with open(events, encoding='utf-8') as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except Exception:
                    continue
                if obj.get('type') == 'step':
                    step_events.append(obj)
                    tel = obj.get('telemetry')
                    if isinstance(tel, dict) and tel.get('safety_source') == 'safety_layer':
                        safety_from_steps += 1
                elif obj.get('type') == 'safety_layer' and obj.get('applied'):
                    safety_dedicated += 1
    except Exception:
        pass
# 安全层自己在 JSONL 写专事件；若镜像版本未写专事件，退回 step 遥测计数。
safety_events = safety_dedicated if safety_dedicated else safety_from_steps

# bev_source：优先 JSONL 最后一个 step 事件，其次 agent.log 最后一个 bev=。
bev_source = None
for obj in reversed(step_events):
    val = obj.get('bev_source')
    if val:
        bev_source = val
        break
if bev_source is None and agent_log and os.path.isfile(agent_log):
    import re
    found = re.findall(r'bev=([A-Za-z0-9_]+)', open(agent_log, encoding='utf-8', errors='replace').read())
    if found:
        bev_source = found[-1]

# steps / fps：优先 controls.jsonl（官方控制记录），其次 step 事件。
steps = None
fps = None
control_invalid = None
if controls and os.path.isfile(controls):
    rows = []
    try:
        with open(controls, encoding='utf-8') as fh:
            for line in fh:
                line = line.strip()
                if line:
                    rows.append(json.loads(line))
    except Exception:
        rows = []
    if rows:
        steps = len(rows)
        times = [r.get('simulation_time') for r in rows
                 if isinstance(r.get('simulation_time'), (int, float))]
        if len(times) >= 2 and times[-1] > times[0]:
            fps = round((len(times) - 1) / (times[-1] - times[0]), 2)
        need = {'throttle', 'brake', 'steer', 'reverse', 'hand_brake'}
        bad = 0
        for r in rows:
            ctrl = r.get('requested_control')
            if not isinstance(ctrl, dict) or set(ctrl.keys()) != need:
                bad += 1
        control_invalid = bad
if steps is None and step_events:
    steps = len(step_events)
if fps is None and len(step_events) >= 2:
    times = [o.get('simulation_time') for o in step_events
             if isinstance(o.get('simulation_time'), (int, float))]
    if len(times) >= 2 and times[-1] > times[0]:
        fps = round((len(times) - 1) / (times[-1] - times[0]), 2)

# weights_source：从工作站 /health 读取；不可达写 null。
weights_source = None
try:
    u = urlparse(endpoint)
    health = '%s://%s/health' % (u.scheme, u.netloc)
    import urllib.request
    with urllib.request.urlopen(health, timeout=3) as resp:
        weights_source = json.loads(resp.read().decode('utf-8')).get('weights_source')
except Exception:
    weights_source = None

def fmt(v):
    return 'null' if v is None else str(v)

summary = {
    'case_id': case_id,
    'controller_rc': int(rc),
    'driving_status': driving_status,
    'steps': steps,
    'fps': fps,
    'bev_source': bev_source,
    'weights_source': weights_source,
    'safety_layer_interventions': safety_events,
    'control_5field_invalid': control_invalid,
    'report': report or None,
    'output': out_root,
}
with open(summary_path, 'w', encoding='utf-8') as fh:
    json.dump(summary, fh, ensure_ascii=False, indent=2)
    fh.write('\n')

print('\n========== 闭环冒烟摘要 ==========')
print('case_id        : %s' % case_id)
print('driving.status : %s' % fmt(driving_status))
print('步数            : %s' % fmt(steps))
print('fps            : %s' % fmt(fps))
print('bev_source     : %s' % fmt(bev_source))
print('weights_source : %s' % fmt(weights_source))
print('安全层介入次数  : %s' % fmt(safety_events))
if control_invalid is None:
    print('5字段控制       : null')
else:
    print('5字段控制       : %s（invalid=%d）'
          % ('合法' if control_invalid == 0 else '不合法', control_invalid))
print('report         : %s' % fmt(report))
print('输出目录        : %s' % out_root)
print('controller rc  : %d' % int(rc))
print('摘要文件        : %s' % summary_path)
print('==================================')
PY

log "闭环脚本结束（controller rc=$RC）。"
exit "$RC"
