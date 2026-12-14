#!/usr/bin/env bash
# r20 6ch 模型服务（工作站）：
#   官方 1ch base + r20 LoRA + r20 heads + r20 6ch BEV adapter
# 用法（工作站）：
#   setsid -f bash tools/r20_6ch_service.sh /tmp/opencode/r20_6ch_service.log
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LOG="${1:-/tmp/opencode/r20_6ch_service.log}"
PY="${IVFC_MODEL_PY:-/home/root1/anaconda3/envs/ivfc-model/bin/python}"
FIN="$ROOT/sft_out_r20_6ch_full/final"

export AUTOMOT_SRC="$ROOT/third_party/AutoMoT-release"
export AUTOMOT_MODEL_PATH="${AUTOMOT_MODEL_PATH:-/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/base_checkpoints/Automot/checkpoints}"
export QWEN3VL_PATH="${QWEN3VL_PATH:-$AUTOMOT_MODEL_PATH}"
export IVFC_DEVICE="${IVFC_DEVICE:-cuda:0}"
export IVFC_MODEL_PORT="${IVFC_MODEL_PORT:-50053}"
export IVFC_LORA_ADAPTER_DIR="$FIN"
export IVFC_BEV_ADAPTER_PATH="$FIN/bev_adapter.safetensors"
export IVFC_HEAD_PARAMS_PATH="$FIN/head_params.safetensors"
export HF_HOME="${HF_HOME:-/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/ws_collect/ws_offload/hf_cache}"
export HF_HUB_OFFLINE="${HF_HUB_OFFLINE:-1}"
export TRANSFORMERS_OFFLINE="${TRANSFORMERS_OFFLINE:-1}"
export PYTHONPATH="$ROOT/carla_stub:$ROOT/sdk/examples:${PYTHONPATH:-}"

cd "$ROOT"
mkdir -p "$(dirname "$LOG")"
exec >>"$LOG" 2>&1
exec "$PY" -u sdk/examples/remote_model_service.py
