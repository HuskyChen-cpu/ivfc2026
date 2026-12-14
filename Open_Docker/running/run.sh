#!/usr/bin/env bash
# =============================================================================
# ivfc2026 配置化一键测试执行脚本（前台运行；长任务请用 systemd 调用它）
#
#   bash running/run.sh
#   CONFIG_FILE=/path/to/config.sh bash running/run.sh
#
# 读取 config.sh -> 校验 -> 按 MODEL_SOURCE 设置镜像/环境变量 -> 后台启动
# controller.py -> （可选）轮询 controls.jsonl 到 END_FRAME 提前停止 -> 汇总。
# 本脚本只新增/使用 running/output/ 下的文件，不会修改 controller.py / sdk。
# =============================================================================
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
CONFIG_FILE="${CONFIG_FILE:-$HERE/config.sh}"
OUTPUT_ROOT="${OUTPUT_ROOT:-$HERE/output}"

die() { printf '错误：%s\n' "$*" >&2; exit 2; }
info() { printf '[run] %s\n' "$*"; }

[[ -r "$CONFIG_FILE" ]] || die "配置文件不可读：$CONFIG_FILE"

# 调用方通过环境变量显式传入的镜像优先于配置文件默认值。
ENV_AGENT_IMAGE="${AGENT_IMAGE-}"
# shellcheck disable=SC1090
. "$CONFIG_FILE"
: "${AGENT_IMAGE_DEFAULT:=myteam/model:lightweight-v1}"
: "${ENVIRONMENT_IMAGE:=competition-environment:public-v1}"
: "${CASE_ID:=S1-0001}"
: "${VIEW:=none}"
: "${AGENT_IMAGE:=$AGENT_IMAGE_DEFAULT}"
: "${MODEL_SOURCE:=local_lightweight}"
: "${END_FRAME:=0}"
: "${WALL_TIMEOUT:=600}"
: "${STEP_TIMEOUT:=120}"
: "${AGENT_CPUS:=8}"
: "${AGENT_GPU:=none}"
: "${SIM_GPU:=0}"
: "${PREVIEW_PORT:=8765}"
: "${WORKSTATION_MODEL_ENDPOINT:=http://192.168.50.2:50052/infer}"
: "${EXTRA_ARGS:=}"
: "${PYTHON:=}"
: "${POLL_INTERVAL:=1}"
: "${CLEANUP_WAIT:=90}"

# ---- Python 解释器 -----------------------------------------------------------
if [[ -z "$PYTHON" ]]; then
  if [[ -x /home/husky/anaconda3/envs/ivfc2026/bin/python ]]; then
    PYTHON=/home/husky/anaconda3/envs/ivfc2026/bin/python
  elif command -v python3 >/dev/null 2>&1; then
    PYTHON="$(command -v python3)"
  else
    die '找不到可用的 Python 解释器，请在 config.sh 里设置 PYTHON'
  fi
fi
[[ -x "$PYTHON" ]] || die "Python 不可执行：$PYTHON"
command -v docker >/dev/null 2>&1 || die '找不到 docker 命令'
[[ -f "$ROOT/controller.py" ]] || die "找不到 $ROOT/controller.py"

# ---- 参数校验 ---------------------------------------------------------------
[[ "$CASE_ID" =~ ^[A-Za-z0-9_-]+$ ]] || die "CASE_ID 含非法字符：$CASE_ID"
case "$VIEW" in
  none|front|topdown|both) ;;
  *) die "VIEW 必须是 none/front/topdown/both，当前：$VIEW" ;;
esac
case "$MODEL_SOURCE" in
  local_lightweight|workstation_automot|workstation_lightweight|local_rule) ;;
  *) die "MODEL_SOURCE 必须是 local_lightweight/workstation_automot/workstation_lightweight/local_rule，当前：$MODEL_SOURCE" ;;
esac
[[ "$END_FRAME" =~ ^[0-9]+$ ]] || die "END_FRAME 必须是非负整数，当前：$END_FRAME"
[[ "$WALL_TIMEOUT" =~ ^[0-9]+$ ]] && (( WALL_TIMEOUT > 0 )) || die "WALL_TIMEOUT 必须是正整数，当前：$WALL_TIMEOUT"
[[ "$STEP_TIMEOUT" =~ ^[0-9]+$ ]] && (( STEP_TIMEOUT > 0 )) || die "STEP_TIMEOUT 必须是正整数，当前：$STEP_TIMEOUT"
[[ "$AGENT_CPUS" =~ ^[0-9]+$ ]] && (( AGENT_CPUS > 0 )) || die "AGENT_CPUS 必须是正整数，当前：$AGENT_CPUS"
[[ "$SIM_GPU" =~ ^[0-9]+$ ]] || die "SIM_GPU 必须是数字，当前：$SIM_GPU"
[[ "$AGENT_GPU" == none || "$AGENT_GPU" =~ ^[0-9]+$ ]] || die "AGENT_GPU 必须是 none 或数字，当前：$AGENT_GPU"
[[ "$PREVIEW_PORT" =~ ^[0-9]+$ ]] && (( PREVIEW_PORT >= 0 && PREVIEW_PORT <= 65535 )) || die "PREVIEW_PORT 必须在 0~65535，当前：$PREVIEW_PORT"
[[ "$POLL_INTERVAL" =~ ^[0-9]+([.][0-9]+)?$ ]] || die "POLL_INTERVAL 必须是正数，当前：$POLL_INTERVAL"
[[ "$CLEANUP_WAIT" =~ ^[0-9]+$ ]] && (( CLEANUP_WAIT > 0 )) || die "CLEANUP_WAIT 必须是正整数，当前：$CLEANUP_WAIT"
if [[ "$VIEW" != none ]] && (( PREVIEW_PORT == 0 )); then
  die "VIEW=$VIEW 需要真实预览端口，请设置 PREVIEW_PORT>0"
fi
if [[ "$MODEL_SOURCE" == workstation_automot ]]; then
  [[ "$WORKSTATION_MODEL_ENDPOINT" =~ ^https?://[A-Za-z0-9._:/-]+$ ]] || \
    die "WORKSTATION_MODEL_ENDPOINT 格式不对：$WORKSTATION_MODEL_ENDPOINT"
fi
if [[ "$MODEL_SOURCE" == workstation_lightweight ]]; then
  [[ "$WORKSTATION_LIGHT_ENDPOINT" =~ ^https?://[A-Za-z0-9._:/-]+$ ]] || \
    die "WORKSTATION_LIGHT_ENDPOINT 格式不对：$WORKSTATION_LIGHT_ENDPOINT"
fi

# VIEW != none 时提前确认端口没被占用，避免 controller 启动后才失败。
if [[ "$VIEW" != none ]]; then
  "$PYTHON" - "$PREVIEW_PORT" <<'PY' || die "预览端口 $PREVIEW_PORT 已被占用"
import socket, sys
s = socket.socket()
try:
    s.bind(('127.0.0.1', int(sys.argv[1])))
except OSError as exc:
    print('port check failed:', exc, file=sys.stderr)
    sys.exit(1)
finally:
    s.close()
PY
fi

# ---- 根据 MODEL_SOURCE 选择镜像与环境变量 -----------------------------------
case "$MODEL_SOURCE" in
  local_lightweight)
    MODEL_IMAGE='myteam/model:lightweight-v1'
    unset IVFC_BACKEND IVFC_MODEL_ENDPOINT IVFC_MODEL_TIMEOUT IVFC_MODEL_PERIOD_STEPS IVFC_LIGHT_ENDPOINT IVFC_LIGHT_TIMEOUT
    MODEL_ENV='（不设置远端 endpoint，清空残留 IVFC_MODEL_*/IVFC_LIGHT_*）'
    ;;
  workstation_lightweight)
    MODEL_IMAGE='myteam/model:lightweight-v2'
    export IVFC_LIGHT_ENDPOINT="$WORKSTATION_LIGHT_ENDPOINT"
    export IVFC_LIGHT_TIMEOUT=60
    unset IVFC_BACKEND IVFC_MODEL_ENDPOINT IVFC_MODEL_TIMEOUT IVFC_MODEL_PERIOD_STEPS
    MODEL_ENV="IVFC_LIGHT_ENDPOINT=$IVFC_LIGHT_ENDPOINT IVFC_LIGHT_TIMEOUT=60"
    ;;
  workstation_automot)
    MODEL_IMAGE='myteam/model:remote-v2'
    export IVFC_BACKEND=remote
    export IVFC_MODEL_ENDPOINT="$WORKSTATION_MODEL_ENDPOINT"
    export IVFC_MODEL_TIMEOUT="${IVFC_MODEL_TIMEOUT:-60}"
    # 远端链路慢时可放宽调用周期；默认仍为 4，保持旧行为。
    export IVFC_MODEL_PERIOD_STEPS="${IVFC_MODEL_PERIOD_STEPS:-4}"
    MODEL_ENV="IVFC_BACKEND=remote IVFC_MODEL_ENDPOINT=$IVFC_MODEL_ENDPOINT IVFC_MODEL_TIMEOUT=$IVFC_MODEL_TIMEOUT IVFC_MODEL_PERIOD_STEPS=$IVFC_MODEL_PERIOD_STEPS"
    ;;
  local_rule)
    MODEL_IMAGE='myteam/model:framework-v9'
    export IVFC_BACKEND=rule
    unset IVFC_MODEL_ENDPOINT IVFC_MODEL_TIMEOUT IVFC_MODEL_PERIOD_STEPS
    MODEL_ENV='IVFC_BACKEND=rule'
    ;;
esac

# 用户值优先：环境变量 > config.sh 里改过的值 > 模型来源推荐镜像。
if [[ -n "$ENV_AGENT_IMAGE" ]]; then
  AGENT_IMAGE="$ENV_AGENT_IMAGE"
elif [[ "$AGENT_IMAGE" == "$AGENT_IMAGE_DEFAULT" ]]; then
  AGENT_IMAGE="$MODEL_IMAGE"
fi

docker image inspect "$AGENT_IMAGE" >/dev/null 2>&1 || die "本机没有镜像 $AGENT_IMAGE（请先构建/拉取）"
if [[ -n "$ENVIRONMENT_IMAGE" ]]; then
  docker image inspect "$ENVIRONMENT_IMAGE" >/dev/null 2>&1 || \
    die "本机没有环境镜像 $ENVIRONMENT_IMAGE（可用 ENVIRONMENT_IMAGE=... 覆盖）"
fi

EXTRA_ARGS_ARRAY=()
if [[ -n "$EXTRA_ARGS" ]]; then
  read -r -a EXTRA_ARGS_ARRAY <<< "$EXTRA_ARGS"
fi

# ---- 输出目录 ---------------------------------------------------------------
mkdir -p "$OUTPUT_ROOT" || die "无法创建输出根目录：$OUTPUT_ROOT"
RUN_STAMP="$(date +%Y%m%dT%H%M%S)"
RUN_NAME="${RUN_STAMP}-${CASE_ID}"
if [[ -e "$OUTPUT_ROOT/$RUN_NAME" ]]; then
  RUN_NAME="${RUN_STAMP}-${CASE_ID}-$$"
fi
SESSION_DIR="$OUTPUT_ROOT/$RUN_NAME"
RUN_LOG="$OUTPUT_ROOT/${RUN_NAME}.log"        # controller 的 stdout/stderr
SUMMARY_JSON="$OUTPUT_ROOT/${RUN_NAME}.summary.json"
# 注意：controller.py 要求 --output 目录不存在，所以这里只确定路径，不 mkdir。

info "配置来源：$CONFIG_FILE"
info "场景=$CASE_ID 视角=$VIEW 模型来源=$MODEL_SOURCE 镜像=$AGENT_IMAGE"
info "环境变量：$MODEL_ENV"
info "END_FRAME=$END_FRAME WALL_TIMEOUT=${WALL_TIMEOUT}s STEP_TIMEOUT=${STEP_TIMEOUT}s"
info "输出目录：$SESSION_DIR"
info "controller 日志：$RUN_LOG"

# ---- 小工具 -----------------------------------------------------------------
json_field() {
  local file="$1"; shift
  [[ -f "$file" ]] || return 0
  "$PYTHON" - "$file" "$@" <<'PY' 2>/dev/null || true
import json, sys
try:
    with open(sys.argv[1], encoding='utf-8') as fh:
        obj = json.load(fh)
except Exception:
    sys.exit(0)
for key in sys.argv[2:]:
    obj = obj.get(key) if isinstance(obj, dict) else None
if obj is None:
    print('')
elif isinstance(obj, (dict, list)):
    print(json.dumps(obj, ensure_ascii=False))
else:
    print(obj)
PY
}

find_controls() {
  local f
  if [[ -f "$SESSION_DIR/0001-$CASE_ID/evaluation/case/controls.jsonl" ]]; then
    printf '%s' "$SESSION_DIR/0001-$CASE_ID/evaluation/case/controls.jsonl"
    return
  fi
  for f in "$SESSION_DIR"/0001-*/evaluation/case/controls.jsonl; do
    if [[ -f "$f" ]]; then printf '%s' "$f"; return; fi
  done
  printf ''
}

find_report() {
  local f
  for f in "$SESSION_DIR"/0001-*/report.json; do
    if [[ -f "$f" ]]; then printf '%s' "$f"; return; fi
  done
  printf ''
}

last_frame() {
  local controls="$1" line
  [[ -n "$controls" ]] || { printf '0'; return; }
  line="$(tail -n 1 "$controls" 2>/dev/null || true)"
  [[ -n "$line" ]] || { printf '0'; return; }
  printf '%s\n' "$line" | "$PYTHON" -c '
import json, sys
try:
    obj = json.loads(sys.stdin.read().strip() or "{}")
    v = obj.get("frame_id", 0) if isinstance(obj, dict) else 0
    print(v if isinstance(v, int) and v >= 0 else 0)
except Exception:
    print(0)
' 2>/dev/null || printf '0'
}

# 只清理“本次 session 的 report.json 里记录的”容器/网络，绝不影响其它仿真。
cleanup_session() {
  local report network name remain
  report="$(find_report)"
  network="$(json_field "$report" network)"
  [[ "$network" =~ ^competition-test-[0-9a-f]{10}$ ]] || return 0
  for name in "$network-agent" "$network-environment" "$network-check"; do
    if docker container inspect "$name" >/dev/null 2>&1; then
      info "清理残留容器：$name"
      docker rm -f "$name" >/dev/null 2>&1 || info "清理失败：$name"
    fi
  done
  if docker network inspect "$network" >/dev/null 2>&1; then
    info "清理残留网络：$network"
    docker network rm "$network" >/dev/null 2>&1 || info "清理失败：$network"
  fi
  remain="$(docker ps -a --filter "name=$network-" --format '{{.Names}}' 2>/dev/null || true)"
  [[ -z "$remain" ]]
}

# ---- 启动 controller --------------------------------------------------------
"$PYTHON" -u "$ROOT/controller.py" \
  --environment-image "$ENVIRONMENT_IMAGE" \
  --agent-image "$AGENT_IMAGE" \
  --case "$CASE_ID" \
  --mode single \
  --view "$VIEW" \
  --sim-gpu "$SIM_GPU" \
  --agent-gpu "$AGENT_GPU" \
  --agent-cpus "$AGENT_CPUS" \
  --timeout "$WALL_TIMEOUT" \
  --step-timeout "$STEP_TIMEOUT" \
  --preview-port "$PREVIEW_PORT" \
  --no-open-browser \
  "${EXTRA_ARGS_ARRAY[@]}" \
  --output "$SESSION_DIR" \
  > "$RUN_LOG" 2>&1 &
CONTROLLER_PID=$!

info "controller PID=$CONTROLLER_PID"
info "可用 tail -f '$RUN_LOG' 实时看日志"
if [[ "$VIEW" != none ]]; then
  info "预览地址：http://127.0.0.1:${PREVIEW_PORT}/（等 controller 写入 session.json 后可见）"
fi

CONTROLLER_PID_SAVED="$CONTROLLER_PID"
on_signal() {
  printf '\n[run] 收到信号，向 controller(%s) 发送 SIGTERM…\n' "$CONTROLLER_PID_SAVED"
  kill -TERM "$CONTROLLER_PID_SAVED" 2>/dev/null || true
}
trap on_signal INT TERM

# ---- 轮询：END_FRAME 到帧 / 墙钟超时 ----------------------------------------
START_TS="$(date +%s)"
LAST_FRAME=0
REACHED_FRAME=0
WALL_HIT=0

while kill -0 "$CONTROLLER_PID" 2>/dev/null; do
  CONTROLS="$(find_controls)"
  if [[ -n "$CONTROLS" ]]; then
    value="$(last_frame "$CONTROLS")"
    [[ "$value" =~ ^[0-9]+$ ]] && LAST_FRAME="$value"
  fi

  if (( END_FRAME > 0 && LAST_FRAME >= END_FRAME )); then
    info "达到 END_FRAME=$END_FRAME（当前 frame_id=$LAST_FRAME），发送 SIGTERM 给 controller"
    kill -TERM "$CONTROLLER_PID" 2>/dev/null || true
    REACHED_FRAME=1
    break
  fi

  NOW="$(date +%s)"
  if (( NOW - START_TS >= WALL_TIMEOUT )); then
    info "墙钟超时 ${WALL_TIMEOUT}s（当前 frame_id=$LAST_FRAME），发送 SIGTERM 给 controller"
    kill -TERM "$CONTROLLER_PID" 2>/dev/null || true
    WALL_HIT=1
    break
  fi
  sleep "$POLL_INTERVAL"
done

# controller 收到 TERM 后会等 sdk.host 清理容器并保存 report；最多等 CLEANUP_WAIT。
DEADLINE=$(( $(date +%s) + CLEANUP_WAIT ))
KILLED=0
while kill -0 "$CONTROLLER_PID" 2>/dev/null; do
  if (( $(date +%s) >= DEADLINE )); then
    info "controller 超过 ${CLEANUP_WAIT}s 未退出，发送 SIGKILL；将按 report 兜底清理"
    kill -KILL "$CONTROLLER_PID" 2>/dev/null || true
    KILLED=1
    break
  fi
  sleep 1
done
wait "$CONTROLLER_PID" 2>/dev/null
CTRL_RC=$?
trap - INT TERM

ELAPSED=$(( $(date +%s) - START_TS ))

# 收尾时再读一次最终帧号（controller 可能刚写完最后几行）。
CONTROLS="$(find_controls)"
if [[ -n "$CONTROLS" ]]; then
  value="$(last_frame "$CONTROLS")"
  [[ "$value" =~ ^[0-9]+$ ]] && LAST_FRAME="$value"
fi
if (( KILLED == 1 )); then sleep 3; fi
if cleanup_session; then CLEAN_OK=yes; else CLEAN_OK=no; fi

# ---- 结果摘要 ---------------------------------------------------------------
REPORT="$(find_report)"
SESSION_JSON="$SESSION_DIR/session.json"
STATUS="$(json_field "$REPORT" status)"
DRIVING="$(json_field "$REPORT" driving status)"
SESSION_STATUS="$(json_field "$SESSION_JSON" status)"
CONTROL_SAMPLE="$(tail -n 1 "$CONTROLS" 2>/dev/null | tr -d '\r\n' | cut -c1-300)"
[[ -n "$CONTROL_SAMPLE" ]] || CONTROL_SAMPLE='（无控制记录）'

if (( END_FRAME > 0 )); then
  if (( REACHED_FRAME == 1 )) && (( LAST_FRAME >= END_FRAME )); then
    FINAL='REACHED_END_FRAME'
  else
    FINAL='NOT_REACHED'
  fi
else
  if (( CTRL_RC == 0 )) && [[ "$SESSION_STATUS" == completed ]]; then
    FINAL='COMPLETED'
  else
    FINAL='NOT_COMPLETED'
  fi
fi

printf '\n========== 结果摘要 ==========\n'
printf '结果            : %s\n' "$FINAL"
printf '停止帧          : frame_id=%s（目标 END_FRAME=%s）\n' "$LAST_FRAME" "$END_FRAME"
printf '耗时            : %ss（墙钟上限 %ss；超时触发=%s）\n' "$ELAPSED" "$WALL_TIMEOUT" "$WALL_HIT"
printf 'controller rc   : %s（提前停止时 130 属正常）\n' "$CTRL_RC"
printf 'session status  : %s\n' "$SESSION_STATUS"
printf 'case report     : status=%s driving.status=%s\n' "${STATUS:-unknown}" "${DRIVING:-unknown}"
printf 'report 文件     : %s\n' "${REPORT:-（不存在）}"
printf '容器清理        : %s\n' "$CLEAN_OK"
printf '控制样例(末行)  : %s\n' "$CONTROL_SAMPLE"
printf '输出目录        : %s\n' "$SESSION_DIR"
printf 'controller 日志 : %s\n' "$RUN_LOG"
printf '==============================\n'

"$PYTHON" - "$SUMMARY_JSON" \
  "final=$FINAL" "case_id=$CASE_ID" "view=$VIEW" "model_source=$MODEL_SOURCE" \
  "agent_image=$AGENT_IMAGE" "end_frame=$END_FRAME" "last_frame=$LAST_FRAME" \
  "reached_end_frame=$REACHED_FRAME" "wall_timeout=$WALL_TIMEOUT" "wall_hit=$WALL_HIT" \
  "elapsed_s=$ELAPSED" "controller_rc=$CTRL_RC" "session_status=$SESSION_STATUS" \
  "report_status=$STATUS" "driving_status=$DRIVING" "cleanup_ok=$CLEAN_OK" \
  "output=$SESSION_DIR" "controller_log=$RUN_LOG" "control_sample=$CONTROL_SAMPLE" <<'PY'
import json, sys
out = {}
for kv in sys.argv[2:]:
    key, _, value = kv.partition('=')
    out[key] = value
with open(sys.argv[1], 'w', encoding='utf-8') as fh:
    json.dump(out, fh, ensure_ascii=False, indent=2)
    fh.write('\n')
PY
info "摘要文件：$SUMMARY_JSON"

case "$FINAL" in
  REACHED_END_FRAME|COMPLETED) exit 0 ;;
  *) exit 3 ;;
esac
