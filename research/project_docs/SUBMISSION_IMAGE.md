# IVFC 算法镜像打包与验证（r16 1ch，自包含）

> 官方标准以工作站/赛事文档 `docs/参赛者手册v2.0.zh-CN.md` 和
> https://ivfc.caa.org.cn/info/1003/1245.htm 为准。本文只记录本项目实际做法。

## 1. 镜像内容

镜像 tag（本地）：

```text
myteam/model:submit-r16-1ch-v1
```

组成：

- 底座：`myteam/model:remote-v4-egohull-ws-detour`（官方 SDK server 入口、
  Python 3.10.22、`ivfc_agent` 最新代码）；
- 推理依赖：工作站 `ivfc-model` conda 环境的 `site-packages` 直接复制到
  `/opt/ivfc-model/site-packages`（torch 2.7.1+cu128、transformers 4.57.3、
  peft 0.18.1、numpy 1.26.4 等，实测可用的版本组合）；
- 模型源码：`/app/automot_src/Automot`；
- 官方 base 权重：`/app/weights/automot/model.safetensors`（13GB）；
- r16 增量权重：`/app/weights/lora/`（LoRA adapter + `head_params.safetensors`）；
- 模型服务：`/app/remote_model_service.py`，监听 `127.0.0.1:50052`；
- Agent：`/app/agent.py`（`agent_remote.py`，`IVFC_BACKEND=remote`）；
- 启动脚本：`/app/start_submit.sh`：后台启动模型服务，**立即**
  `exec python -m sdk.server --agent /app/agent.py`（50051 前台）。
  模型服务未就绪时 agent 走 rule fallback，不能把 13GB 加载时间算进
  controller 的启动超时。

关键 ENV：

```text
AUTOMOT_SRC=/app/automot_src
AUTOMOT_MODEL_PATH=/app/weights/automot
QWEN3VL_PATH=/app/weights/automot
IVFC_LORA_ADAPTER_DIR=/app/weights/lora
IVFC_HEAD_PARAMS_PATH=/app/weights/lora/head_params.safetensors
IVFC_DEVICE=cuda:0
IVFC_MODEL_ENDPOINT=http://127.0.0.1:50052/infer
IVFC_BACKEND=remote
IVFC_BEV_MODE=1ch
IVFC_CAMERA_IDS=front
IVFC_SAFETY_LAYER=1
IVFC_MODEL_PERIOD_STEPS=4
IVFC_HISTORY_STRIDE=10
IVFC_OFFICIAL_SPEED_LIMIT=1
HF_HOME=/tmp/hf
```

## 2. 构建

工作站上没有 Docker Hub 出网，`pytorch/pytorch` 底座拉不下来；因此使用
本地 agent 镜像 + 复制 conda `site-packages`，不依赖构建期 pip。

构建上下文（工作站数据盘）：

```text
/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_build/
  Dockerfile
  sdk/
  agent.py
  remote_model_service.py
  start_submit.sh
  automot_src/
  site-packages/
  weights/automot/
  weights/lora/
```

构建：

```bash
cd /media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/submit_build
docker build -t myteam/model:submit-r16-1ch-v1 .
```

## 3. 本地验证（官方流程）

> 官方环境镜像 `competition-environment:public-v1` 不在工作站；工作站用
> `autocar-environment:autopilot-basic-v3` + `IVFC_AUTOPILOT_COLLECT=0`
> 做等价联调。最终提交前建议在能拉取官方环境镜像的机器上再跑一次。

官方环境镜像（参赛手册 3.1，需要邮件里的 Harbor 账号）：

```bash
sudo docker login 49.208.63.23:80 --username <仓库账号>
sudo docker pull 49.208.63.23:80/ivfc2026-test/carla-environment:public-v1
sudo docker tag \
  49.208.63.23:80/ivfc2026-test/carla-environment:public-v1 \
  competition-environment:public-v1
```

```bash
cd /home/root1/桌面/autocar/Open_Docker
export IVFC_AUTOPILOT_COLLECT=0

# 1) 接口自检
python3 controller.py \
  --environment-image autocar-environment:autopilot-basic-v3 \
  --agent-image myteam/model:submit-r16-1ch-v1 \
  --agent-gpu 0 --sim-gpu 0 --check-only \
  --startup-timeout 300 --skip-check --no-open-browser \
  --output /tmp/submit_check_$(date +%s)

# 2) 单场景
python3 controller.py \
  --environment-image autocar-environment:autopilot-basic-v3 \
  --agent-image myteam/model:submit-r16-1ch-v1 \
  --case S1-0031 --mode single \
  --agent-gpu 0 --sim-gpu 0 \
  --timeout 1800 --startup-timeout 300 --skip-check --no-open-browser \
  --output /tmp/submit_case_$(date +%s)
```

判据：

- `sdk_check.log` / `agent.log` 出现模型调用；
- 模型服务日志 `model loaded`、`weights_source=heads+lora`；
- 控制五字段合法；
- 单场景有 `report.json` / evaluator `RESULT`。

已完成的容器内自检（未启 CARLA）：

```text
python -m sdk.check_client --endpoint 127.0.0.1:50051
{"status": "passed", "kind": "synthetic_interface_only", "episodes": 2,
 "steps": 12, "max_step_latency_s": 0.493}
model service: {"ok": true, "source": "automot", "weights_source": "heads+lora"}
```

说明 SDK server、Agent、RemoteBackend、本地模型服务、LoRA+heads 全链路可用。

## 4. 推送与提交（官方教程）

```bash
docker login ivfc-registry.cn-beijing.cr.aliyuncs.com
# 账号/密码/仓库名在 12 月 4 日报名邮箱邮件里

docker tag myteam/model:submit-r16-1ch-v1 \
  ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/<仓库名>:<版本号>

docker push \
  ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/<仓库名>:<版本号>
```

推送成功后记录 digest；登录 https://ivfc.caa.org.cn/ → 进入比赛 → 结果提交，
填写镜像仓库/版本号并提交。

## 5. 注意

- 镜像约 20GB（13GB 权重 + 7GB 依赖 + 底座），推送前确认工作站上行带宽；
- `/tmp` 是 4GB tmpfs；模型服务只把 HF 缓存写 `/tmp/hf`，权重在镜像内；
- 根文件系统只读；启动脚本只写 `/tmp`；
- `start_submit.sh` 先启动 SDK server，模型服务后台加载；冷启动读 13GB
  权重在 HDD 上可能数分钟，官方 SSD 通常约 100s。模型未就绪期间 agent
  走 rule fallback，因此启动超时不被权重加载占用；驱动前段可能短暂使用
  rule，模型健康后自动切回；
- 当前 r16 是 1ch `lidar_occupancy`；不要开 6ch（没有 6ch adapter）。
