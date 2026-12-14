#!/usr/bin/env bash
# Generic IVFC candidate model service for r17 experiments.
#
# Usage (on workstation):
#   setsid -f bash tools/r17_service.sh <adapter_dir|-> [head_params.safetensors|""] [log]
#
# Examples:
#   bash tools/r17_service.sh /home/root1/.../sft_out_r17_e1_lowlr_cosine/final \
#     /home/root1/.../sft_out_r17_e1_lowlr_cosine/final/head_params.safetensors
#   bash tools/r17_service.sh /home/root1/.../sft_out_r16_official_mixed/final \
#     /home/root1/.../sft_out_r16_official_mixed/final/head_params.safetensors
#
# The service always loads the official 13 GB AutoMoT checkpoint (official 1ch BEV
# + heads), then overlays the candidate LoRA and optional head params.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ADAPTER="${1:-}"
HEAD="${2:-}"
LOG="${3:-/tmp/opencode/r17_service.log}"
PY="${IVFC_MODEL_PY:-/home/root1/anaconda3/envs/ivfc-model/bin/python}"

abspath() {
  local p="$1"
  case "$p" in
    /*) printf '%s\n' "$p" ;;
    -|"") printf '%s\n' "$p" ;;
    *) printf '%s/%s\n' "$PWD" "$p" ;;
  esac
}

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
if [ -n "$ADAPTER" ] && [ "$ADAPTER" != "-" ]; then
  export IVFC_LORA_ADAPTER_DIR="$(abspath "$ADAPTER")"
fi
if [ -n "$HEAD" ] && [ "$HEAD" != "-" ]; then
  export IVFC_HEAD_PARAMS_PATH="$(abspath "$HEAD")"
fi

cd "$ROOT"
mkdir -p "$(dirname "$LOG")"
exec >>"$LOG" 2>&1
exec "$PY" -u sdk/examples/remote_model_service.py
