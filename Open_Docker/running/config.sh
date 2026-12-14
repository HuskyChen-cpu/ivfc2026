#!/usr/bin/env bash
# =============================================================================
# ivfc2026 配置化一键测试 —— 默认配置（唯一需要修改的文件）
#
# 用法：
#   bash /home/husky/IdeaProjects/ivfc2026/Open_Docker/running/run.sh
#   CONFIG_FILE=/path/to/my-config.sh bash .../running/run.sh   # 换成别的配置
#   CASE_ID=S3-0001 END_FRAME=0 bash .../running/run.sh        # 临时覆盖某字段
#
# 所有字段都写成 VAR="${VAR:-默认值}"：
#   * 直接编辑本文件即可改默认值；
#   * 调用方已 export 的环境变量优先级更高，便于 systemd/CI 临时覆盖。
#
# 出厂默认值速查（便于检索/复制）：
#   CASE_ID=S1-0001
#   VIEW=none
#   AGENT_IMAGE=myteam/model:lightweight-v1
#   MODEL_SOURCE=local_lightweight
#   END_FRAME=0
#   WALL_TIMEOUT=600
#   STEP_TIMEOUT=120
#   AGENT_CPUS=8
#   AGENT_GPU=none
#   SIM_GPU=0
#   PREVIEW_PORT=8765
#   WORKSTATION_MODEL_ENDPOINT=http://192.168.50.2:50052/infer
#   EXTRA_ARGS=""
# =============================================================================

# ---- 场景 ------------------------------------------------------------------
# 必须是环境镜像公开目录里的 case_id（例如 S1-0001、S3-0001、S9-0003）。
# 可用 controller.py --list-cases 查看完整列表。
CASE_ID="${CASE_ID:-S1-0001}"

# ---- 录像/预览视角 ----------------------------------------------------------
# none     = 不录像、不启预览（最快，推荐短测）
# front    = 仅前视相机；topdown = 仅俯视；both = 两路都录
# VIEW!=none 时 run.sh 会启动本地预览服务并打印地址（默认端口 8765）。
# 注意：controller 在测试正常结束时才生成 GIF；END_FRAME 提前停止可能没有 GIF。
VIEW="${VIEW:-none}"

# ---- Agent 镜像 -------------------------------------------------------------
# 出厂默认等价于 AGENT_IMAGE=myteam/model:lightweight-v1。
# AGENT_IMAGE_DEFAULT 只是“哨兵值”：若 AGENT_IMAGE 仍等于它，且 MODEL_SOURCE
# 指定了别的来源，则 run.sh 会自动换成该来源的推荐镜像。
# 想强制用某个镜像（含非推荐镜像），把 AGENT_IMAGE 改成其它值，或调用前
# export AGENT_IMAGE=xxx 即可；用户值永远优先。
AGENT_IMAGE_DEFAULT="myteam/model:lightweight-v1"
AGENT_IMAGE="${AGENT_IMAGE:-$AGENT_IMAGE_DEFAULT}"

# ---- 环境（CARLA）镜像 ------------------------------------------------------
# 官方默认是 competition-environment:public-v1；本机/工作站已有别的等价镜像时，
# 用 ENVIRONMENT_IMAGE=... 覆盖，run.sh 会原样传给 controller.py。
ENVIRONMENT_IMAGE="${ENVIRONMENT_IMAGE:-competition-environment:public-v1}"

# ---- 模型来源 ---------------------------------------------------------------
# local_lightweight    : 本机轻量 ONNX 策略，镜像 myteam/model:lightweight-v1，
#                        不设置任何远端 endpoint（清空残留 IVFC_MODEL_*）。
# workstation_lightweight : 本地 Agent + 工作站 1.36M ONNX 模型服务，镜像
#                        myteam/model:lightweight-v2；自动 export
#                        IVFC_LIGHT_ENDPOINT=$WORKSTATION_LIGHT_ENDPOINT
#                        IVFC_LIGHT_TIMEOUT=60
#                        此时 host.py 不会给 docker 网络加 --internal。
# workstation_automot  : 本机仅跑 DrivingAgent + 远端 AutoMoT 模型服务，镜像
#                        myteam/model:remote-v2；自动 export
#                        IVFC_BACKEND=remote
#                        IVFC_MODEL_ENDPOINT=$WORKSTATION_MODEL_ENDPOINT
#                        IVFC_MODEL_TIMEOUT=60
#                        IVFC_MODEL_PERIOD_STEPS=4
#                        （此时 host.py 不会给 docker 网络加 --internal，
#                          否则 Agent 容器无法访问工作站。）
# local_rule           : 纯规则兜底策略，镜像 myteam/model:framework-v9，
#                        自动 export IVFC_BACKEND=rule。
MODEL_SOURCE="${MODEL_SOURCE:-local_lightweight}"

# ---- 停止条件 ---------------------------------------------------------------
# END_FRAME=0  : 不按帧截断，完全交给 controller 的 WALL_TIMEOUT / 场景自然结束。
# END_FRAME>0  : 轮询 0001-$CASE_ID/evaluation/case/controls.jsonl 的最后一个
#                frame_id，达到阈值后给 controller 发 TERM（提前停止）。
#                frame_id 到阈值 ≠ 官方通过；report 通常是 cancelled。
END_FRAME="${END_FRAME:-0}"

# 墙钟总超时（秒）。同时传给 controller --timeout（即 docker wait 环境容器的
# 超时）；run.sh 自己也有一个同样时长的看门狗，确保前台脚本一定会退出。
WALL_TIMEOUT="${WALL_TIMEOUT:-600}"

# 单步 SDK 通信超时（秒），传给 controller --step-timeout。
STEP_TIMEOUT="${STEP_TIMEOUT:-120}"

# ---- 资源 -------------------------------------------------------------------
# Agent 容器 CPU 配额；CPU 算法用 AGENT_GPU=none，GPU 算法填卡号如 0。
AGENT_CPUS="${AGENT_CPUS:-8}"
AGENT_GPU="${AGENT_GPU:-none}"

# CARLA 环境容器使用的 GPU 编号（controller 会传 --gpus device=<SIM_GPU>）。
SIM_GPU="${SIM_GPU:-0}"

# ---- 预览 -------------------------------------------------------------------
# VIEW!=none 时的预览端口；0~65535，VIEW!=none 时不可为 0。
# 端口被占用时 run.sh 会直接报错，不会静默换端口。
PREVIEW_PORT="${PREVIEW_PORT:-8765}"

# ---- 工作站模型服务（仅 MODEL_SOURCE=workstation_automot 使用） -------------
# 必须是 http(s):// 开头的 /infer 地址；本机轻量/规则来源会忽略它。
WORKSTATION_MODEL_ENDPOINT="${WORKSTATION_MODEL_ENDPOINT:-http://192.168.50.2:50052/infer}"

# 工作站轻量模型服务（仅 MODEL_SOURCE=workstation_lightweight 使用），端口 50054。
WORKSTATION_LIGHT_ENDPOINT="${WORKSTATION_LIGHT_ENDPOINT:-http://192.168.50.2:50054/infer}"

# ---- 额外参数 ---------------------------------------------------------------
# 原样追加到 controller.py 命令行，例如：
#   EXTRA_ARGS="--skip-check --agent-memory 12g --continue-on-error"
# 短测建议加 --skip-check 省去接口自检时间；正式跑留空即可。
EXTRA_ARGS="${EXTRA_ARGS:-}"

# ---- 高级可选项（一般不用改） -----------------------------------------------
# PYTHON 留空时自动探测 /home/husky/anaconda3/envs/ivfc2026/bin/python 或 python3。
PYTHON="${PYTHON:-}"
# END_FRAME 轮询间隔（秒），支持小数如 0.5。
POLL_INTERVAL="${POLL_INTERVAL:-1}"
# 给 controller 发送 TERM 后等待其清理容器/保存 report 的最长秒数。
CLEANUP_WAIT="${CLEANUP_WAIT:-90}"
