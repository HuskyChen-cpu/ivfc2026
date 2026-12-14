#!/usr/bin/env bash
# IVFC Autopilot 数据采集批量 runner。
# 用派生环境镜像 autocar-environment:autopilot-collect-v1 驱动 controller.py，
# 按 --mode sequence 从 CASE_ID 起顺序跑 MAX_CASES 个场景。
# 本脚本不构建镜像、不修改官方镜像；先用 build.sh 构建派生镜像。
set -euo pipefail

CALLER_PWD=$PWD
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"   # Open_Docker

PYTHON=${PYTHON:-python3}
ENV_IMAGE=${ENV_IMAGE:-autocar-environment:autopilot-collect-v1}
AGENT_IMAGE=${AGENT_IMAGE:-myteam/model:sft-collect-v1}

CASE_ID=${CASE_ID:-S1-0001}
MAX_CASES=${MAX_CASES:-1}
TIMEOUT=${TIMEOUT:-600}
OUT_DIR=${OUT_DIR:-"$HERE/runs/$(date +%Y%m%dT%H%M%S)"}
VIEW=${VIEW:-none}

# 下面三个变量仅在 Dockerfile 的 ENV 中生效（见 README 的 env 透传说明）。
# 这里接受它们是为了显式校验，避免误以为运行时改了其实没改。
CAMERAS=${CAMERAS:-front}
DUMP_RAW=${DUMP_RAW:-0}
DUMP_CAMERAS=${DUMP_CAMERAS:-0}

# 额外参数原样追加给 controller.py，例如：
#   EXTRA_ARGS="--no-open-browser --agent-gpu none --continue-on-error"
# 注意：controller.py / sdk.host 都没有 --env，EXTRA_ARGS 不能注入容器环境变量。
EXTRA_ARGS=${EXTRA_ARGS:-}
extra=()
if [[ -n "$EXTRA_ARGS" ]]; then
  read -r -a extra <<< "$EXTRA_ARGS"
fi

# ---------- 参数校验 ----------
[[ "$MAX_CASES" =~ ^[1-9][0-9]*$ ]] || { echo "ERROR: MAX_CASES 必须是正整数" >&2; exit 2; }
[[ "$TIMEOUT" =~ ^[0-9]+([.][0-9]+)?$ ]] || { echo "ERROR: TIMEOUT 必须是正数" >&2; exit 2; }
case "$VIEW" in
  none|front|topdown|both) ;;
  *) echo "ERROR: VIEW 只能是 none/front/topdown/both" >&2; exit 2 ;;
esac

# 镜像内写死的取值：front / 0 / 0。若请求不同，明确报错而不是悄悄跑错数据。
if [[ "$CAMERAS" != "front" || "$DUMP_RAW" != "0" || "$DUMP_CAMERAS" != "0" ]]; then
  echo "ERROR: CAMERAS/DUMP_RAW/DUMP_CAMERAS 无法在运行时注入到环境容器。" >&2
  echo "  controller.py 没有 --env；sdk/host.py 只透传固定的 4 个变量给环境容器" >&2
  echo "  （AGENT_ENDPOINT / STEP_TIMEOUT_S / AGENT_STARTUP_TIMEOUT_S / RECORD_VIEW）。" >&2
  echo "  请修改 autopilot_collect/Dockerfile 里的对应 ENV 后重新运行 build.sh。" >&2
  echo "  当前镜像内写死为 front/0/0；确认接受时可设 ALLOW_BAKED_ENV_MISMATCH=1。" >&2
  if [[ "${ALLOW_BAKED_ENV_MISMATCH:-0}" != "1" ]]; then
    exit 2
  fi
  echo "WARNING: 按镜像内写死的 front/0/0 继续。" >&2
fi

# controller.py 要求 --output 是全新的目录。
if [[ "$OUT_DIR" != /* ]]; then
  OUT_DIR="$CALLER_PWD/$OUT_DIR"
fi
if [[ -e "$OUT_DIR" ]]; then
  echo "ERROR: 输出目录已存在，controller.py 会拒绝：$OUT_DIR" >&2
  exit 2
fi
mkdir -p "$(dirname "$OUT_DIR")"

docker image inspect "$ENV_IMAGE" >/dev/null 2>&1 || {
  echo "ERROR: 找不到环境镜像 $ENV_IMAGE；请先运行 autopilot_collect/build.sh。" >&2
  exit 1
}

cd "$ROOT"
echo "CASE_ID=$CASE_ID MAX_CASES=$MAX_CASES TIMEOUT=$TIMEOUT VIEW=$VIEW"
echo "ENV_IMAGE=$ENV_IMAGE AGENT_IMAGE=$AGENT_IMAGE"
echo "镜像内 ENV：IVFC_AUTOPILOT_COLLECT=1 CAMERAS=front DUMP_RAW=0 DUMP_CAMERAS=0"
echo "输出目录：$OUT_DIR"

"$PYTHON" -u controller.py \
  --environment-image "$ENV_IMAGE" \
  --agent-image "$AGENT_IMAGE" \
  --mode sequence \
  --case "$CASE_ID" \
  --max-cases "$MAX_CASES" \
  --skip-check \
  --view "$VIEW" \
  --timeout "$TIMEOUT" \
  --step-timeout 120 \
  --output "$OUT_DIR" \
  "${extra[@]}"

echo
echo "===== 采集结束 ====="
echo "输出目录：$OUT_DIR"
echo "会话汇总：$OUT_DIR/session.json"
echo "后续转换（离线，不跑仿真）："
echo "  cd $ROOT"
echo "  $PYTHON sdk/examples/ivfc_agent/tools/collect_sft.py \"$OUT_DIR\" --out \"$OUT_DIR/sft_samples.jsonl\""
echo "  $PYTHON tools/convert_collect_sft.py \"$OUT_DIR/sft_samples.jsonl\" -o \"$OUT_DIR/automot_sft.jsonl\""
