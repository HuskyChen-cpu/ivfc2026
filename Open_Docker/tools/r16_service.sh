#!/usr/bin/env bash
# Start the IVFC remote model service on the workstation for r16 A/B.
#
# Usage (on workstation):
#   setsid -f bash tools/r16_service.sh r14 /tmp/opencode/r16_service_r14.log
#   setsid -f bash tools/r16_service.sh r16 /tmp/opencode/r16_service_r16.log
#   setsid -f bash tools/r16_service.sh base /tmp/opencode/r16_service_base.log
#
# The service loads the official 13 GB AutoMoT checkpoint (which contains the
# official 1ch BEV encoder and route/waypoints/velocity heads), then overlays:
#   r14: r14 LoRA only
#   r16: r16 LoRA + head_params.safetensors
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VARIANT="${1:-r16}"
LOG="${2:-/tmp/opencode/r16_service_${VARIANT}.log}"
PY="${IVFC_MODEL_PY:-/home/root1/anaconda3/envs/ivfc-model/bin/python}"

export AUTOMOT_SRC="$ROOT/third_party/AutoMoT-release"
export AUTOMOT_MODEL_PATH="$AUTOMOT_SRC/Automot/checkpoints"
export QWEN3VL_PATH="$AUTOMOT_MODEL_PATH"
export IVFC_DEVICE="${IVFC_DEVICE:-cuda:0}"
export IVFC_MODEL_PORT="${IVFC_MODEL_PORT:-50052}"
export HF_HOME="${HF_HOME:-/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/ws_collect/ws_offload/hf_cache}"
export HF_HUB_OFFLINE="${HF_HUB_OFFLINE:-1}"
export TRANSFORMERS_OFFLINE="${TRANSFORMERS_OFFLINE:-1}"
export PYTHONPATH="$ROOT/carla_stub:$ROOT/sdk/examples:${PYTHONPATH:-}"
unset IVFC_LORA_ADAPTER_DIR IVFC_BEV_ADAPTER_PATH IVFC_HEAD_PARAMS_PATH
case "$VARIANT" in
  base)
    ;;
  r14)
    export IVFC_LORA_ADAPTER_DIR="$ROOT/sft_out_r14_official/final"
    ;;
  r16)
    export IVFC_LORA_ADAPTER_DIR="$ROOT/sft_out_r16_official_mixed/final"
    export IVFC_HEAD_PARAMS_PATH="$ROOT/sft_out_r16_official_mixed/final/head_params.safetensors"
    ;;
  *)
    echo "unknown variant: $VARIANT (use base|r14|r16)" >&2
    exit 2
    ;;
esac

cd "$ROOT"
mkdir -p "$(dirname "$LOG")"
exec >>"$LOG" 2>&1
exec "$PY" -u sdk/examples/remote_model_service.py
