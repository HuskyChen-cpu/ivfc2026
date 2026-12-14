# RTX 3090 服务器部署与排查手册

目标：Ubuntu 22.04 + RTX 3090（或 4×A100），从零构建并跑通 IVFC 2026
算法镜像。所有命令在目标服务器上执行，工作目录建议 `/workspace/ivfc2026`。

## 0. 显存预算（重要）

| 组件 | 显存 |
| --- | --- |
| CARLA 渲染（环境镜像） | 6–8 GB |
| AutoMoT 4B + 1.6B bf16 权重 | 约 11–12 GB |
| BEV encoder + 激活/KV cache | 2–4 GB |
| **合计** | **19–24 GB** |

单张 3090 的 24GB 非常紧张，可能 OOM。推荐：

1. 先用 `rule` 后端跑通闭环（`AGENT_GPU=none`）；
2. AutoMoT 用双卡：CARLA 用 GPU 0，Agent 用 GPU 1（`AGENT_GPU=1`）；
3. 单卡时降低 `IVFC_MAX_NUM_TOKENS=8192` 并尽量避免同时开预览。

## 1. 安装驱动与 Docker

```bash
# NVIDIA 驱动（>=550）
sudo apt-get update
sudo apt-get install -y ubuntu-drivers-common
sudo ubuntu-drivers autoinstall
sudo reboot
nvidia-smi

# Docker CE
sudo apt-get install -y ca-certificates curl gnupg
sudo install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg \
  | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" \
  | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io \
  docker-buildx-plugin docker-compose-plugin
sudo usermod -aG docker "$USER"   # 重新登录生效

# NVIDIA Container Toolkit
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey \
  | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list \
  | sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' \
  | sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker

docker run --rm --gpus all nvidia/cuda:12.8.1-base-ubuntu22.04 nvidia-smi
```

## 2. 同步源码与环境镜像

```bash
cd /home/husky/IdeaProjects/ivfc2026/Open_Docker   # 或直接从拷贝介质复制
bash deploy-3090.sh workspace
bash deploy-3090.sh images
# 若官方镜像在私有 registry：
REGISTRY=registry.example.com bash deploy-3090.sh images
bash deploy-3090.sh status
```

## 3. 构建算法镜像

```bash
cd /workspace/ivfc2026
bash deploy-3090.sh build
# 仅 rule 镜像：
docker build --platform linux/amd64 --network=host -f sdk/examples/Dockerfile -t myteam/model:rule-v1 .
```

## 4. 下载 AutoMoT 权重（可选）

```bash
cd /workspace/ivfc2026
python3 -m pip install huggingface_hub
# 若系统 Python 禁止 pip 安装，请使用 conda 环境：
# conda create -n ivfc2026 python=3.10 -y && conda activate ivfc2026
# python -m pip install huggingface_hub
bash deploy-3090.sh weights
# 或手动下载 https://huggingface.co/Oscar-Huang/AutoMoT 到 automot_weights/
du -sh automot_weights   # 约 13GB
```

必须存在：`config.json`、`model.safetensors`、`tokenizer.json`、
`preprocessor_config.json`、`bev_config.json`。

```bash
docker build --platform linux/amd64 --network=host -f sdk/examples/Dockerfile.automot \
  -t myteam/model:automot-v1 .
```

## 5. 跑通测试

```bash
cd /workspace/ivfc2026
# 接口检查
bash deploy-3090.sh check

# 单场景短测（rule，CPU agent）
bash deploy-3090.sh smoke

# AutoMoT（双卡：CARLA GPU0，Agent GPU1）
AGENT_GPU=1 AGENT_IMAGE=myteam/model:automot-v1 \
IVFC_BACKEND=automot bash deploy-3090.sh smoke

# 批量
bash deploy-3090.sh batch S1-0001 S2-0001 S9-0003
```

## 6. 查看数据流

每次运行会生成：

```
runs/controller-<时间>/0001-S1-0001/algorithm_output/agent_events.jsonl
```

```bash
python3 sdk/examples/ivfc_agent/tools/dataflow_report.py \
  runs/controller-<时间>/0001-S1-0001
# 退出码：0 通过；1 硬错误；2 有警告（例如车没动）
```

事件包含 reset / step / error / close，step 里记录传感器 shape、BEV 非零率、
ego 状态、控制量、后端来源、推理延迟与耗时分解。

## 7. 常见问题

| 现象 | 排查 |
| --- | --- |
| `Cannot connect to Docker daemon` | `sudo usermod -aG docker $USER` 后重新登录；`docker info` |
| `nvidia-smi` 找不到 | 安装驱动并 reboot；检查 `lsmod \| grep nvidia` |
| `docker run --gpus all` 报错 | 重装 NVIDIA Container Toolkit；`sudo nvidia-ctk runtime configure --runtime=docker && sudo systemctl restart docker` |
| 环境镜像拉取失败 | 设置 `REGISTRY` / `MIRROR`，或 `docker load -i env.tar` |
| `No space left on device` | `docker system df`；`bash deploy-3090.sh clean --yes`；磁盘至少 50GB |
| 场景跑得很慢 | 用 `--view none --agent-cpus 2`；关闭预览；CARLA 渲染是主要瓶颈 |
| Agent 一直刹车 | 看 JSONL 的 `telemetry.reason`；常见 `prediction_stale` / `gps_invalid` / `front_obstacle` |
| `Step` 超时 | 检查 agent.log；AutoMoT 单帧推理应 < 1s；必要时降低 `IVFC_MAX_NUM_TOKENS` |
| AutoMoT 加载失败 | 检查 `AUTOMOT_SRC` / `AUTOMOT_MODEL_PATH` / torch/CUDA；`python tools/check_env.py --require automot` |
| 单卡 OOM | 优先双卡，或退回 rule 后端；`nvidia-smi` 看占用 |

## 8. 提交前

最终只提交**算法镜像**：

```bash
docker save myteam/model:rule-v1 -o model-rule-v1.tar
# 或 AutoMoT 镜像
docker save myteam/model:automot-v1 -o model-automot-v1.tar
```

环境镜像由主办方提供，不要合并打包。
