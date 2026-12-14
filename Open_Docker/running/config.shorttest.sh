#!/usr/bin/env bash
# 短测示例配置：S1-0001 / 20 帧 / 120s / 本机轻量模型
# 用法：CONFIG_FILE=running/config.shorttest.sh bash running/run.sh
CASE_ID=S1-0001
VIEW=none
AGENT_IMAGE=myteam/model:lightweight-v1
MODEL_SOURCE=local_lightweight
END_FRAME=20
WALL_TIMEOUT=120
STEP_TIMEOUT=120
AGENT_CPUS=8
AGENT_GPU=none
SIM_GPU=0
PREVIEW_PORT=8765
WORKSTATION_MODEL_ENDPOINT=http://192.168.50.2:50052/infer
EXTRA_ARGS="--skip-check"
POLL_INTERVAL=0.5
CLEANUP_WAIT=90
