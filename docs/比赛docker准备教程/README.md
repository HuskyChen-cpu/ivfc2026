# 比赛 Docker 准备教程

## 以 Bench2Drive 版本的 VAD 自动驾驶算法为例

先构建能够运行自己模型的 Docker 环境，再接入比赛 SDK，完成本地测试并打包提交。

## 算法接入流程

比赛平台由 Controller、Host 和 Client 三部分组成。Controller 在宿主机管理测试，Host 提供 CARLA、场景、传感器和评测，Client 算法容器运行 SDK 服务与 VAD。

```text
Controller 启动测试
    → Host 提供传感器、导航和任务
    → SDK 调用 VAD Agent
    → 图像与车辆状态转换 → VAD 轨迹预测 → PID 控制
    → 返回油门、制动、转向 → Host 推进仿真并评测
```

算法通过 SDK 的 `Reset → 多次 Step → Close` 完成一个回合。算法容器不直接连接 CARLA，也不负责生成传感器或计算赛事评分。

本例使用六路相机、GNSS、IMU、车速及密集导航路线。环境还提供激光雷达和毫米波雷达，当前 VAD 适配器未使用这些观测。固定传感器配置由环境统一提供，算法读取其标定信息完成适配。

## 第一步：先构建好专门能运行自己模型的 Docker

因为很多模型运行环境安装较为复杂，可以先把能专门运行自己模型的 Docker 环境构建好，之后再尝试安装 SDK 等内容。

### 1.1 准备本地测试环境

宿主机使用 Linux x86\_64、Python 3.8 或更高版本、Docker Engine、NVIDIA 驱动及 NVIDIA Container Toolkit。配置参考为至少 12 个逻辑 CPU、32 GiB 内存和 100 GiB 可用磁盘；同时为 VAD 镜像、权重和测试录像预留额外空间。GPU 需支持 CARLA 所需的图形与 Vulkan 功能，并有足够显存同时容纳仿真和模型。

宿主机运行 Controller，无需安装 VAD、PyTorch 或 CARLA Python 环境。算法依赖安装在算法镜像中。

### 1.2 官方拉取初始 CUDA 镜像

**在宿主机执行：**

```bash
docker pull nvidia/cuda:11.8.0-devel-ubuntu20.04
```

### 1.3 如果官方拉取网络不通畅，可以选择以下方案

国内有很多可用的镜像源：

```text
https://docker.aityp.com/image/docker.io/nvidia
https://docker.aityp.com/image/docker.io/nvidia/cuda:11.8.0-devel-ubuntu20.04
```

寻找适合自己模型的 Docker 镜像。比如对示例 Bench2Drive 版本的 VAD 来说，CUDA 11.8、Ubuntu 20.04 的镜像很合适。

**在宿主机执行：**

```bash
docker pull swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/nvidia/cuda:11.8.0-devel-ubuntu20.04
docker tag \
  swr.cn-north-4.myhuaweicloud.com/ddn-k8s/docker.io/nvidia/cuda:11.8.0-devel-ubuntu20.04 \
  nvidia/cuda:11.8.0-devel-ubuntu20.04
docker images
```

### 1.4 创建 Docker 容器，进入容器安装 VAD 环境

**在宿主机执行：**

```bash
docker run -it \
  --net=host \
  -e DISPLAY=$DISPLAY \
  -v /tmp/.X11-unix:/tmp/.X11-unix \
  -w /root \
  --privileged \
  --gpus all \
  --name vad_competition_base \
  -e NVIDIA_DRIVER_CAPABILITIES=compute,utility \
  -e NVIDIA_VISIBLE_DEVICES=all \
  nvidia/cuda:11.8.0-devel-ubuntu20.04 bash
```

`vad_competition_base` 可替换为自己的容器名称，镜像名及标签替换为 `docker images` 中实际使用的名称。

成功进入容器后，先安装一些基本软件，方便后续安装环境。

**在容器内执行：**

```bash
apt-get update
apt-get install -y --no-install-recommends \
  git \
  wget \
  curl \
  ca-certificates \
  build-essential \
  ninja-build \
  cmake \
  libglib2.0-0 \
  libgl1 \
  libsm6 \
  libxext6 \
  libxrender1 \
  unzip \
  zip \
  bzip2 \
  vim \
  nano \
  tmux \
  htop
```

### 1.5 安装 Conda（Miniconda3）

**在容器内执行：**

```bash
wget https://mirrors.tuna.tsinghua.edu.cn/anaconda/miniconda/Miniconda3-latest-Linux-x86_64.sh --no-check-certificate
chmod +x Miniconda3-latest-Linux-x86_64.sh
./Miniconda3-latest-Linux-x86_64.sh
```

按安装提示接受并完成安装。安装完成后，重新打开终端或手动激活：

```bash
source ~/.bashrc
```

或者：

```bash
source ~/miniconda3/bin/activate
```

初始化 Bash：

```bash
~/miniconda3/bin/conda init bash
source ~/.bashrc
conda deactivate
```

### 1.6 构建 Bench2Drive 版本 VAD 的运行环境

示例中 Bench2Drive 使用 `0.0.3` 分支。

**在容器内执行：**

```bash
# 如果网络问题导致无法克隆，可以在网络合适的地方克隆好之后再将其复制到容器内
#在宿主机上的终端里
# docker cp /宿主机/文件夹路径 容器名或ID:/容器内/目标路径
# docker cp /your_path/Bench2Drive vad_competition_base:/root/
# docker cp /your_path/Downloads/Bench2DriveZoo vad_competition_base:/root/
git clone https://github.com/Thinklab-SJTU/Bench2Drive/

conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/main
conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/r

conda create -n b2d_zoo python=3.8 -y
conda activate b2d_zoo

export CUDA_HOME=/usr/local/cuda-11.8/
export PATH=$CUDA_HOME/bin:$PATH

pip install torch==2.4.0 torchvision==0.19.0 torchaudio==2.4.0 \
  --index-url https://download.pytorch.org/whl/cu118

pip install ninja packaging

git clone https://github.com/Thinklab-SJTU/Bench2DriveZoo
cd /root/Bench2DriveZoo
pip install -v -e .

mkdir ckpts
```

从算法项目提供的[权重下载页面](https://huggingface.co/rethinklab/Bench2DriveZoo/tree/main)下载 VAD 权重并放入 `ckpts/`，包括 `vad_b2d_base.pth`、`resnet50-19c8e357.pth`、`r101_dcn_fcos3d_pretrain.pth`。
建议可以在有合适网络的地方下载好之后再传到容器里面。
**在宿主机执行：**

```bash
docker cp /your_path/vad_b2d_base.pth vad_competition_base:/root/Bench2DriveZoo/ckpts/
docker cp /your_path/Downloads/r101_dcn_fcos3d_pretrain.pth vad_competition_base:/root/Bench2DriveZoo/ckpts/
docker cp /your_path/Downloads/resnet50-19c8e357.pth vad_competition_base:/root/Bench2DriveZoo/ckpts/

```

处理 Pillow 冲突：

```bash
pip install "Pillow==9.5.0"
```

安装完成后，在宿主机另开终端，将开发容器保存为后续构建使用的基础镜像：

```bash
docker commit vad_competition_base vad_base:v1
```

## 第二步：准备比赛环境镜像和项目文件

### 2.1 准备官方环境镜像

在宿主机执行：

```bash
docker pull ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc:environment-public-v20261027
docker tag \
  ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc:environment-public-v20261027 \
  competition-environment:public-v1
docker image inspect competition-environment:public-v1
```

后续命令使用 `competition-environment:public-v1`。如主办方更新环境版本，请使用配套版本的镜像、SDK 和 Controller。

### 2.2 整理项目目录

从官网获取 SDK、Controller 和配套文档，将 `controller.py` 与 `sdk/` 放在同一级目录。本例还需要随教程提供的 `algorithm/vad/` 和 `deployment/compat/` 构建材料：

```text
Open_Docker/
├── controller.py
├── sdk/                              # 官方 SDK
├── algorithm/vad/
│   ├── agent.py                      # VAD 的 SDK 入口
│   ├── geometry.py                   # 相机标定与坐标转换
│   ├── navigation.py                 # 定位、导航及路线跟踪
│   ├── check_agent.py                # 真实模型合成联通检查
│   └── Dockerfile                    # 算法镜像构建文件
├── deployment/compat/
│   ├── patch_requirements.py          # 本例基础镜像的依赖调整
│   ├── wheel-sha256.txt
│   └── wheels/
│       └── numpy-1.23.5-cp38-cp38-manylinux_2_17_x86_64.manylinux2014_x86_64.whl
└── runs/                             # 测试时生成
```

**本节命令在宿主机的 `Open_Docker` 根目录执行**；后续步骤会分别标明宿主机与容器内的执行位置。项目可放在任意位置，无需沿用开发者的本地路径。命令需要当前用户具备 Docker 使用权限。

解压后检查目录层级，保证是 `Open_Docker/sdk/server.py`，而不是多嵌套一层的 `Open_Docker/sdk/sdk/server.py`。Controller 在宿主机运行时也需要导入同级的 `sdk/`。

**放入 VAD 适配代码和构建材料。** 将本教程配套项目中的整个 `algorithm/vad/` 目录放到 `Open_Docker/algorithm/vad/`，将 `deployment/compat/` 放到 `Open_Docker/deployment/compat/`，可通过文件管理器复制。

如果当前使用的就是完整配套项目，以上文件已经存在，可先阅读第 3 节的适配实现，再按第 3 节构建和运行。VAD 入口应放在 `algorithm/vad/agent.py`；`sdk/examples/agent.py` 是官方最小接口示例，本例构建使用前者。应保留配套目录中的其余文件，因为 Agent 还会导入几何与导航模块。

**核对宿主机与容器内路径的对应关系。**

| 内容           | 宿主机位置，相对 `Open_Docker`               | 算法容器内位置                        | 如何进入镜像                             |
| -------------- | -------------------------------------------- | ------------------------------------- | ---------------------------------------- |
| 官方 SDK       | `sdk/`                                       | `/opt/ivfc/sdk/`                      | Dockerfile 的 `COPY sdk/ /opt/ivfc/sdk/` |
| VAD SDK 入口   | `algorithm/vad/agent.py`                     | `/opt/ivfc/algorithm/vad/agent.py`    | 复制整个 `algorithm/vad/` 目录           |
| 几何与导航模块 | `algorithm/vad/geometry.py`、`navigation.py` | `/opt/ivfc/algorithm/vad/` 下同名文件 | 与入口一起复制                           |
| 镜像构建文件   | `algorithm/vad/Dockerfile`                   | 构建时使用，无需作为运行入口          | `docker build -f` 指定                   |
| Controller     | `controller.py`                              | 在宿主机运行                          | 无需复制到算法镜像                       |
| VAD 模型与权重 | 已在基础镜像内                               | `/root/Bench2DriveZoo/` 下对应文件    | 从 `vad_base:v1` 继承                    |

`/opt/ivfc/algorithm/vad/agent.py` 是算法容器里的路径。宿主机只需按上表整理项目文件，不需要在宿主机 `/opt` 下创建目录，也不需要在每次测试前手动 `docker cp`。第 3.17 节的构建命令会自动完成复制。

### 2.3 查看算法镜像内部目录

以下为已构建的 `myteam/vad:sdk-v1` 镜像内主要目录，省略缓存、构建产物和部分文件。`/root/Bench2DriveZoo/` 来自 VAD 基础镜像，`/opt/ivfc/` 下的 SDK 和适配代码在构建算法镜像时加入。

```text
算法容器/
├── root/
│   ├── Bench2DriveZoo/                   # 原始算法项目
│   │   ├── adzoo/
│   │   │   ├── vad/                      # VAD 配置和训练、测试工具
│   │   │   │   ├── configs/
│   │   │   │   │   └── VAD/
│   │   │   │   │       └── VAD_base_e2e_b2d.py
│   │   │   │   ├── apis/
│   │   │   │   ├── data_converter/
│   │   │   │   ├── analysis_tools/
│   │   │   │   ├── train.py
│   │   │   │   └── test.py
│   │   │   ├── bevformer/
│   │   │   └── uniad/
│   │   ├── mmcv/                        # 定制框架、模型模块和算子
│   │   │   ├── models/
│   │   │   ├── datasets/
│   │   │   ├── ops/
│   │   │   ├── core/
│   │   │   └── ...
│   │   ├── team_code/
│   │   │   ├── vad_b2d_agent.py          # 原 Bench2Drive VAD 入口
│   │   │   ├── vad_b2d_agent_visualize.py
│   │   │   ├── pid_controller.py         # 轨迹跟踪控制器
│   │   │   └── planner.py
│   │   ├── ckpts/
│   │   │   ├── vad_b2d_base.pth          # 本例使用的 VAD 权重
│   │   │   ├── r101_dcn_fcos3d_pretrain.pth
│   │   │   └── resnet50-19c8e357.pth
│   │   ├── data/
│   │   ├── docs/
│   │   ├── requirements.txt
│   │   └── setup.py
│   └── miniconda3/envs/b2d_zoo/          # VAD Python 运行环境
│
└── opt/ivfc/
    ├── sdk/                             # 官方 SDK
    │   ├── server.py                    # 接收请求，调用 Agent
    │   ├── wire.py                      # 通信数据编解码
    │   └── ...
    └── algorithm/vad/                   # 本例新增的 SDK 适配代码
        ├── agent.py                     # 比赛实际启动的算法入口
        ├── geometry.py                  # 相机标定与坐标转换
        ├── navigation.py                # 定位、导航与路线跟踪
        ├── check_agent.py
        ├── check_geometry.py
        ├── check_navigation.py
        ├── check_route.py
        ├── reference/                   # 原算法参考代码
        └── Dockerfile
```

## 第三步：VAD 接入比赛 SDK 与官方镜像联通：逐步记录与测试（包含指令及其输出）

以下按实际接入顺序记录命令、输出和测试结果。

### 复现前提

完成第一步后，使用已保存的 VAD 基础镜像和开发容器继续操作。已有镜像的部署情况见 [VAD 本地部署记录](deployment/vad-base-v1.md)。

- 宿主机项目目录：`/home/robert/桌面/Open_Docker`，包含官网提供的 SDK、Controller 和参赛手册。
- 基础镜像：`vad_base:v1`；开发容器：`vad_competition_base`。
- 镜像中的代码目录：`/root/Bench2DriveZoo`。
- 镜像中的 conda 环境：`b2d_zoo`。
- 容器已配置 GPU 访问，宿主机 GPU 为 NVIDIA GeForce RTX 3060。

本文的容器 ID、创建时长、文件时间和部分提示符属于本次机器的实际输出，其他机器可不同。其他算法需替换镜像名、容器名、代码路径和 Python 环境名。只复制命令代码块，不复制终端提示符。

### 步骤 3.1：确认已有 VAD 镜像和容器

#### 目的与执行位置

确认基础镜像的系统和架构、开发容器状态，以及镜像默认启动方式。

在宿主机终端执行，任意目录均可。本次终端位于 `~/桌面/Open_Docker`。如 Docker 权限不足，可在 Docker 命令前加 `sudo`。

#### 命令

```bash
docker image inspect vad_base:v1 \
  --format '镜像ID={{.Id}} 系统={{.Os}} 架构={{.Architecture}}'

docker ps -a --filter 'name=^/vad_competition_base$'

docker image inspect vad_base:v1 \
  --format '工作目录={{.Config.WorkingDir}} 入口={{json .Config.Entrypoint}} 默认命令={{json .Config.Cmd}}'
```

#### 实际输出

第一条命令：

```text
镜像ID=sha256:9059f5af46427a4ce52d2a7b4d8003d6278752b479b9a57070afd0d87148ec06 系统=linux 架构=amd64
```

第二条命令：

```text
CONTAINER ID   IMAGE         COMMAND                   CREATED          STATUS          PORTS     NAMES
b96bcbee443b   vad_base:v1   "/bin/bash -lc 'exec…"   18 minutes ago   Up 18 minutes             vad_competition_base
```

第三条命令：

```text
工作目录=/root 入口=["/opt/nvidia/nvidia_entrypoint.sh"] 默认命令=["bash"]
```

#### 结论

基础镜像存在，平台为 `linux/amd64`；开发容器正在运行。镜像默认运行 Bash，比赛 SDK 服务入口在步骤 3.17 配置。这里查询的默认入口属于镜像，容器实际启动命令可以覆盖镜像默认值。

### 步骤 3.2：进入容器并激活 VAD 的 Python 环境

#### 目的与执行位置

确认后续运行 VAD 所使用的代码目录、Python 解释器，以及算法入口、配置和权重文件。

第一条命令在宿主机执行；进入容器后，其余命令均在容器内执行。

#### 命令

宿主机：

```bash
docker exec -it -w /root/Bench2DriveZoo vad_competition_base bash
```

容器内：

```bash
source /root/miniconda3/etc/profile.d/conda.sh
conda activate b2d_zoo

pwd
which python
python --version

ls -lh \
  team_code/vad_b2d_agent.py \
  adzoo/vad/configs/VAD/VAD_base_e2e_b2d.py \
  ckpts/vad_b2d_base.pth
```

#### 实际输出

进入时提示符为 `(base) root@b96bcbee443b:~/Bench2DriveZoo#`，激活环境后变为 `(b2d_zoo) root@b96bcbee443b:~/Bench2DriveZoo#`。初始化和激活命令没有其他文本输出。

`pwd`、`which python`、`python --version` 依次输出：

```text
/root/Bench2DriveZoo
/root/miniconda3/envs/b2d_zoo/bin/python
Python 3.8.20
```

文件检查输出：

```text
-rw-rw-r-- 1 1000 1000  23K Aug 23 20:56 adzoo/vad/configs/VAD/VAD_base_e2e_b2d.py
-rw-r--r-- 1 1000 1000 668M Oct 26 23:09 ckpts/vad_b2d_base.pth
-rw-rw-r-- 1 1000 1000  22K Aug 23 20:56 team_code/vad_b2d_agent.py
```

#### 结论

已进入 VAD 代码目录，使用 Python 3.8.20 的 `b2d_zoo` 环境。算法入口、Bench2Drive 配置和约 668 MiB 的权重文件均存在。后续步骤 3.3—3.5 均保持在此容器、目录和环境中执行。

### 步骤 3.3：检查 GPU 和关键依赖

#### 目的与执行位置

确认 PyTorch 能访问 GPU 并执行 CUDA 运算，检查关键模块可发现性，以及 VAD 配置和模型构建接口能否导入。

执行位置：容器内 `/root/Bench2DriveZoo`，conda 环境 `b2d_zoo`。本步不安装软件。

#### 命令

```bash
python - <<'PYCODE'
import importlib.util
import torch

print("=== PyTorch 与 GPU ===")
print("PyTorch:", torch.__version__)
print("PyTorch CUDA:", torch.version.cuda)
print("CUDA 可用:", torch.cuda.is_available())

if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))
    result = (torch.ones(3, device="cuda") * 2).sum().item()
    print("CUDA 运算结果:", result, "（预期 6.0）")

print("\n=== 关键模块是否可发现 ===")
for name in ("numpy", "cv2", "torchvision", "mmcv",
             "grpc", "carla", "leaderboard"):
    spec = importlib.util.find_spec(name)
    print(f"{name}: {'已找到' if spec else '未找到'}")

print("\n=== VAD 配置与模型构建接口 ===")
from mmcv import Config
from mmcv.models import build_model

cfg = Config.fromfile("adzoo/vad/configs/VAD/VAD_base_e2e_b2d.py")
print("数据集类型:", cfg.dataset_type)
print("模型类型:", cfg.model["type"])
print("模型构建接口导入成功")
PYCODE
```

说明：为避免嵌套记录时混淆，本文将原命令的 heredoc 结束标记 `PY` 改为 `PYCODE`，Python 内容和行为不变。

#### 实际输出

```text
=== PyTorch 与 GPU ===
PyTorch: 2.4.0+cu118
PyTorch CUDA: 11.8
CUDA 可用: True
GPU: NVIDIA GeForce RTX 3060
CUDA 运算结果: 6.0 （预期 6.0）

=== 关键模块是否可发现 ===
numpy: 已找到
cv2: 已找到
torchvision: 已找到
mmcv: 已找到
grpc: 已找到
carla: 未找到
leaderboard: 未找到

=== VAD 配置与模型构建接口 ===
/root/Bench2DriveZoo/mmcv/models/modules/multi_scale_deformable_attn_function.py:18: FutureWarning: `torch.cuda.amp.custom_fwd(args...)` is deprecated. Please use `torch.amp.custom_fwd(args..., device_type='cuda')` instead.
  @custom_fwd(cast_inputs=torch.float16)
/root/Bench2DriveZoo/mmcv/models/modules/multi_scale_deformable_attn_function.py:57: FutureWarning: `torch.cuda.amp.custom_bwd(args...)` is deprecated. Please use `torch.amp.custom_bwd(args..., device_type='cuda')` instead.
  def backward(ctx, grad_output):
/root/Bench2DriveZoo/mmcv/models/modules/multi_scale_deformable_attn_function.py:93: FutureWarning: `torch.cuda.amp.custom_fwd(args...)` is deprecated. Please use `torch.amp.custom_fwd(args..., device_type='cuda')` instead.
  @custom_fwd(cast_inputs=torch.float32)
/root/Bench2DriveZoo/mmcv/models/modules/multi_scale_deformable_attn_function.py:133: FutureWarning: `torch.cuda.amp.custom_bwd(args...)` is deprecated. Please use `torch.amp.custom_bwd(args..., device_type='cuda')` instead.
  def backward(ctx, grad_output):
数据集类型: B2D_VAD_Dataset
模型类型: VAD
模型构建接口导入成功
```

#### 结论

CUDA 运算验证通过，VAD 配置解析和 `build_model` 接口导入成功。`FutureWarning` 是接口弃用提示，本次检查继续执行并完成。

`find_spec()` 用于检查模块能否被定位。当前环境未发现 `carla` 和 `leaderboard`，原始 Agent 依赖这些模块，后续需分析后处理。

### 步骤 3.4：查看原始 VAD Agent 的结构

#### 目的与执行位置

定位初始化、导航、传感器读取、模型推理、控制输出和资源清理代码，为 SDK 适配设计提供依据。

执行位置：容器内 `/root/Bench2DriveZoo`，conda 环境 `b2d_zoo`。本步只读取源文件。

#### 命令

```bash
grep -nE '^(class |def |    def )' team_code/vad_b2d_agent.py

sed -n '1,150p' team_code/vad_b2d_agent.py

grep -nE \
'input_data|self\.model|self\.pidcontroller|VehicleControl|return control|global_plan|lidar2img|can_bus' \
team_code/vad_b2d_agent.py
```

#### 实际输出

方法结构完整输出：

```text
33:def get_entry_point():
37:class VadAgent(autonomous_agent.AutonomousAgent):
38:    def setup(self, path_to_conf_file):
173:    def _init(self):
196:    def sensors(self):
275:    def tick(self, input_data):
315:    def run_step(self, input_data, timestamp):
428:    def save(self, tick_data):
448:    def destroy(self):
452:    def gps_to_location(self, gps):
```

另外两条命令输出较长，完整内容保存在 [步骤 3.4 用户终端原始输出](deployment/records/步骤01-原始VAD入口输出.txt)。该文件保留原始提示符，不应整段作为命令执行。

`sed` 输出包含模型构建和加载逻辑（节选）：

```python
self.model = build_model(cfg.model, train_cfg=cfg.get('train_cfg'), test_cfg=cfg.get('test_cfg'))
checkpoint = load_checkpoint(self.model, self.ckpt_path, map_location='cpu', strict=True)
self.model.cuda()
self.model.eval()
```

定位输出中的关键位置（节选）：

```text
284:        bev = cv2.cvtColor(input_data['bev'][1][:, :, :3], cv2.COLOR_BGR2RGB)
285:        gps = input_data['GPS'][1][:2]
286:        speed = input_data['SPEED'][1]['speed']
287:        compass = input_data['IMU'][1][-1]
288:        acceleration = input_data['IMU'][1][:3]
289:        angular_velocity = input_data['IMU'][1][3:6]
392:        output_data_batch = self.model(input_data_batch, return_loss=False, rescale=True)
396:        steer_traj, throttle_traj, brake_traj, metadata_traj = self.pidcontroller.control_pid(out_truck, tick_data['speed'], local_command_xy)
400:        control = carla.VehicleControl()
425:        return control
449:        del self.model
```

#### 结论

| 原有方法     | 代码中的作用                         | 后续适配方向                       |
| ------------ | ------------------------------------ | ---------------------------------------------- |
| `setup()`    | 配置、模型、权重、预处理和标定初始化 | SDK `reset()` 的初始化部分                     |
| `_init()`    | 定位参考与导航路线初始化             | 转换 SDK 导航数据                              |
| `sensors()`  | 声明原评测所用传感器                 | 对照官方固定传感器配置；不能自行更改官方传感器 |
| `tick()`     | 图像和车辆状态处理                   | SDK 观测转换                                   |
| `run_step()` | 推理、PID 控制和驾驶指令输出         | SDK `run_step(request)`                        |
| `destroy()`  | 删除模型、释放 CUDA 缓存             | SDK `close()` 与回合资源管理                   |

源代码导入 `carla` 并继承 leaderboard 的 `AutonomousAgent`。相机标定矩阵写死在代码中，需要与 SDK 实际标定对照。源代码读取 `bev`，其是否参与推理需通过下一步继续检查。

### 步骤 3.5：读完整的数据处理链路

#### 目的与执行位置

确认导航初始化、原始传感器、模型输入构造、轨迹输出和 PID 控制的关系；判断原有可视化和评测依赖的用途。

执行位置：容器内 `/root/Bench2DriveZoo`，conda 环境 `b2d_zoo`。本步只读取源文件。

#### 命令

```bash
# 导航初始化和原始传感器定义
sed -n '170,274p' team_code/vad_b2d_agent.py

# 传感器处理、模型推理和控制输出
sed -n '275,427p' team_code/vad_b2d_agent.py

# 可视化保存、资源清理和定位转换
sed -n '428,490p' team_code/vad_b2d_agent.py
```

#### 实际输出

三条命令的完整输出保存在 [步骤 3.5 用户终端原始输出](deployment/records/步骤02-VAD数据处理链路输出.txt)，包括导航初始化、传感器定义、推理和保存逻辑。以下按用途摘录实际代码。

导航初始化（节选）：

```python
self._route_planner = RoutePlanner(4.0, 50.0, lat_ref=self.lat_ref, lon_ref=self.lon_ref)
self._route_planner.set_route(self._global_plan, True)
```

传感器处理（节选）：

```python
for cam in ['CAM_FRONT','CAM_FRONT_LEFT','CAM_FRONT_RIGHT','CAM_BACK','CAM_BACK_LEFT','CAM_BACK_RIGHT']:
    img = cv2.cvtColor(input_data[cam][1][:, :, :3], cv2.COLOR_BGR2RGB)
    _, img = cv2.imencode('.jpg', img, encode_param)
    img = cv2.imdecode(img, cv2.IMREAD_COLOR)
    imgs[cam] = img
bev = cv2.cvtColor(input_data['bev'][1][:, :, :3], cv2.COLOR_BGR2RGB)
gps = input_data['GPS'][1][:2]
speed = input_data['SPEED'][1]['speed']
compass = input_data['IMU'][1][-1]
acceleration = input_data['IMU'][1][:3]
angular_velocity = input_data['IMU'][1][3:6]
```

模型推理、轨迹累加和 PID 控制（节选）：

```python
output_data_batch = self.model(input_data_batch, return_loss=False, rescale=True)
all_out_truck_d1 = output_data_batch[0]['pts_bbox']['ego_fut_preds'].cpu().numpy()
all_out_truck = np.cumsum(all_out_truck_d1,axis=1)
out_truck = all_out_truck[command]
steer_traj, throttle_traj, brake_traj, metadata_traj = self.pidcontroller.control_pid(out_truck, tick_data['speed'], local_command_xy)
```

控制量构造（节选）：

```python
control = carla.VehicleControl()
self.pid_metadata = metadata_traj
self.pid_metadata['agent'] = 'only_traj'
control.steer = np.clip(float(steer_traj), -1, 1)
control.throttle = np.clip(float(throttle_traj), 0, 0.75)
control.brake = np.clip(float(brake_traj), 0, 1)
```

原有评测与保存逻辑（节选）：

```python
metric_info = self.get_metric_info()
self.metric_info[self.step] = metric_info
if SAVE_PATH is not None and self.step % 1 == 0:
    self.save(tick_data)
```

`save()` 中的 BEV 保存代码：

```python
Image.fromarray(tick_data['bev']).save(self.save_path / 'bev' / ('%04d.png' % frame))
```

#### 结论与后续设计依据

从代码确认的数据链路如下：

```text
六路图像 + GPS + IMU + 车速 + 导航
→ 图像预处理、定位和坐标转换、导航指令
→ 模型输入组装及预处理流水线
→ VAD 输出多组未来轨迹增量
→ 累加轨迹增量，按导航指令选择轨迹
→ PID 跟踪轨迹
→ 油门、制动、转向
```

- 在已查看的原始 Agent 中，`bev` 被读入并交给保存逻辑，没有进入模型输入；适配时可移除相应读取和保存依赖，而不需要伪造 BEV 观测。
- `get_metric_info()` 未在该文件中定义，属于需要进一步处理的原评测依赖；后续适配应使用比赛官方环境提供的评测结果。
- 原始 `sensors()` 不是官方比赛的传感器配置。SDK 接入时需读取官方 Reset 配置，核对相机顺序、内外参、坐标系及 GNSS/IMU 安装位置。
- 原代码使用 `self.step / 20` 作为时间、固定 `frame_idx` 和 `scene_token`；后续需对照 SDK 帧号、仿真时间和回合标识处理，并验证模型时序状态的重置。
- `destroy()` 删除模型并调用 `torch.cuda.empty_cache()`；后续需将其对应到连续回合的 `close()`/`reset()`。
- 图像预处理包含颜色转换与 JPEG 编解码，接入时需要完整核对。

### 步骤 3.6：检查 SDK 的传感器、导航和控制定义

#### 目的与执行位置

读取官方 SDK，明确固定传感器配置、导航路线结构以及控制量约束，为 SDK → VAD 数据转换建立依据。

执行位置：宿主机项目根目录 `/home/robert/桌面/Open_Docker`。

#### 命令

```bash
cat sdk/fixed_sensors.py
cat sdk/navigation.py
cat sdk/public_contract.py
```

如仍位于容器内，应先执行 `exit` 回到宿主机，再执行：

```bash
cd /home/robert/桌面/Open_Docker
```

#### 实际输出

三条命令均输出对应源文件，完整原始输出保存在 [步骤 3.6 用户终端原始输出](deployment/records/步骤03-SDK接口定义输出.txt)。以下为关键节选。

固定配置和时序：

```python
SIMULATION_DT = 0.05
HISTORY_FRAMES = 2
RIG_PATH = Path(__file__).with_name('ivfc_mkz_scene0061_rig.json')
VEHICLE_BLUEPRINT = 'vehicle.ivfc.mkz_final'
```

传感器 ID 对应关系：

```python
channels = [('front', 'CAM_FRONT'), ('rear', 'CAM_BACK'),
            ('front_left', 'CAM_FRONT_LEFT'), ('front_right', 'CAM_FRONT_RIGHT'),
            ('rear_left', 'CAM_BACK_LEFT'), ('rear_right', 'CAM_BACK_RIGHT'),
            ('radar_front', 'RADAR_FRONT'), ('radar_front_left', 'RADAR_FRONT_LEFT'),
            ('radar_front_right', 'RADAR_FRONT_RIGHT'),
            ('radar_rear_left', 'RADAR_BACK_LEFT'), ('radar_rear_right', 'RADAR_BACK_RIGHT'),
            ('lidar', 'LIDAR_TOP'), ('gps', 'GPS'), ('imu', 'IMU')]
```

相机参数从 rig JSON 读取，包括 `target_intrinsic_k`、输出尺寸、渲染尺寸和裁剪偏移；所有实体传感器使用 `SIMULATION_DT`。另追加 `speed` 车速状态。

导航结构与默认路线：

```python
SCHEMA = 'competition.route_variants.v1'
```

```python
navigation['route_schema'] = SCHEMA
navigation['routes'] = deepcopy(bundle['routes'])
navigation['world_frame'] = bundle['world_frame']
navigation['gps_frame'] = bundle['gps_frame']
navigation['default_route'] = 'dense'
```

控制量校验（节选）：

```python
if set(control) != {'throttle','brake','steer','reverse','hand_brake'}:
    raise ValueError('Control fields mismatch')
for key, lo, hi in [('throttle',0,1),('brake',0,1),('steer',-1,1)]:
    value = control[key]
    if type(value) not in (int, float) or not math.isfinite(value) or not lo <= value <= hi:
        raise ValueError('Invalid '+key)
if any(type(control[k]) is not bool for k in ('reverse','hand_brake')):
    raise ValueError('Gear/brake flags must be boolean')
```

#### 结论

- 官方配置为 API v2、`fixed-rig-v1`，仿真步长 0.05 秒，SDK 历史观测最多两帧；Reset 会核对传感器配置及其标识。
- 六路相机、五路雷达、一路激光雷达、GNSS、IMU 共 14 个实体传感器，另有 `speed` 状态。实际内外参数值需继续查看 `standard_sensors()` 的解析结果。
- SDK 相机字典的顺序不能直接作为 VAD 输入顺序：原 VAD 顺序是前、前左、前右、后、后左、后右，需按 ID 显式组装。
- 导航包含 `start_end` 与 `dense` 两种路线，每种同时提供 world/GPS 序列，默认 `dense`；指令为字符串，转换为 VAD 整数指令前还需核对其编码。
- 控制返回须包含且仅包含五个字段；数值必须为有限的 Python `int`/`float`，标志为 Python `bool`。`np.clip()` 的结果需显式转换，不能直接依赖 NumPy 标量类型。

| SDK ID/内容         | 原 VAD 名称/用途                | 适配要点                                                   |
| ------------------- | ------------------------------- | ---------------------------------------------------------- |
| `front`             | `CAM_FRONT`                     | 六路图像按 VAD 顺序组装，核对颜色处理与标定                |
| `front_left`        | `CAM_FRONT_LEFT`                | 同上                                                       |
| `front_right`       | `CAM_FRONT_RIGHT`               | 同上                                                       |
| `rear`              | `CAM_BACK`                      | 同上                                                       |
| `rear_left`         | `CAM_BACK_LEFT`                 | 同上                                                       |
| `rear_right`        | `CAM_BACK_RIGHT`                | 同上                                                       |
| `gps`               | `GPS`                           | 纬经度到模型位置的坐标转换及安装位置核对                   |
| `imu`               | `IMU`                           | 加速度、角速度、航向及坐标方向核对                         |
| `speed`             | `SPEED`                         | SDK 数值数组转换为原算法需要的速度值                       |
| `navigation.routes` | 原路线规划器输入                | 路线、坐标和指令编码转换                                   |
| 五路雷达、`lidar`   | 所查看 VAD 运行路径未使用其观测 | 保留官方输入协议，按模型需求选择使用；投影参考坐标仍需核对 |

### 步骤 3.7：打印官方固定传感器的实际标定

#### 目的与执行位置

解析 `standard_sensors()` 的返回值，确认六路相机内外参及其他传感器位姿，为替换 VAD 原始标定提供依据。

执行位置：宿主机 `/home/robert/桌面/Open_Docker`。

#### 命令

在项目根目录执行（heredoc 标记由 `PY` 改为 `PYCODE`，内容不变）：

```bash
python3 - <<'PYCODE'
import json
from sdk.fixed_sensors import standard_sensors, SIMULATION_DT, HISTORY_FRAMES

specs = standard_sensors()

print("仿真步长:", SIMULATION_DT)
print("历史帧数:", HISTORY_FRAMES)
print("传感器及状态数量:", len(specs))

for spec in specs:
    print("\n===", spec["id"], "===")
    print("类型:", spec["type"])

    if spec["type"] == "sensor.speedometer":
        print("读取频率:", spec["reading_frequency"])
        continue

    print("位置 xyz（米）:",
          [spec[k] for k in ("x", "y", "z")])
    print("姿态 yaw/pitch/roll（度）:",
          [spec[k] for k in ("yaw", "pitch", "roll")])

    if spec["type"] == "sensor.camera.rgb":
        print("输出尺寸:", spec["width"], spec["height"])
        print("内参 K:", json.dumps(spec["intrinsic"]))
        print("原始渲染尺寸:",
              spec["render_width"], spec["render_height"])
        print("裁剪偏移:", spec["source_pixel_offset_xy"])
PYCODE
```

#### 实际输出

以下参数已由用户终端回传。本次归档用相同命令从本地 SDK 重新打印参数，保存为 [步骤 3.7 传感器参数输出](deployment/records/步骤04-传感器参数输出.txt)，不包含原终端提示符。

```text
仿真步长: 0.05
历史帧数: 2
传感器及状态数量: 15

=== front ===
类型: sensor.camera.rgb
位置 xyz（米）: [0.307193473237662, -0.01594595803161135, 1.4774820887500422]
姿态 yaw/pitch/roll（度）: [-0.32545546280695703, -0.3232263229509442, -0.04612792884708483]
输出尺寸: 1600 900
内参 K: [[1266.417203046554, 0.0, 816.2670197447984], [0.0, 1266.417203046554, 491.50706579294757], [0.0, 0.0, 1.0]]
原始渲染尺寸: 1660 1004
裁剪偏移: [13.732980255201596, 10.492934207052429]

=== rear ===
类型: sensor.camera.rgb
位置 xyz（米）: [-1.365271685366538, -0.0034516932314713495, 1.5456279110600422]
姿态 yaw/pitch/roll（度）: [-179.8574068065161, 0.9593960537425801, 0.22922899316048984]
输出尺寸: 1600 900
内参 K: [[809.2209905677063, 0.0, 829.2196003259838], [0.0, 809.2209905677063, 481.77842384512485], [0.0, 0.0, 1.0]]
原始渲染尺寸: 1660 1004
裁剪偏移: [0.7803996740161665, 20.22157615487515]

=== front_left ===
类型: sensor.camera.rgb
位置 xyz（米）: [0.130280265047662, -0.4946316621677114, 1.4758526710600421]
姿态 yaw/pitch/roll（度）: [-55.16066720280375, 0.14022468184646186, 0.1214364575951663]
输出尺寸: 1600 900
内参 K: [[1272.5979470598488, 0.0, 826.6154927353808], [0.0, 1272.5979470598488, 479.75165386361925], [0.0, 0.0, 1.0]]
原始渲染尺寸: 1660 1004
裁剪偏移: [3.384507264619174, 22.248346136380746]

=== front_right ===
类型: sensor.camera.rgb
位置 xyz（米）: [0.15725003799766202, 0.4934044708022886, 1.4622724558100422]
姿态 yaw/pitch/roll（度）: [56.39731591915918, -0.781991522709518, 0.5188921860611799]
输出尺寸: 1600 900
内参 K: [[1260.8474446004698, 0.0, 807.968244525554], [0.0, 1260.8474446004698, 495.3344268742088], [0.0, 0.0, 1.0]]
原始渲染尺寸: 1660 1004
裁剪偏移: [22.03175547444596, 6.665573125791184]

=== rear_left ===
类型: sensor.camera.rgb
位置 xyz（米）: [-0.357906714122338, -0.4847953583297114, 1.5574945978000423]
姿态 yaw/pitch/roll（度）: [-108.59680056356835, -0.9173567273016943, -0.21521034153045093]
输出尺寸: 1600 900
内参 K: [[1256.7414812095406, 0.0, 792.1125740759628], [0.0, 1256.7414812095406, 492.7757465151356], [0.0, 0.0, 1.0]]
原始渲染尺寸: 1660 1004
裁剪偏移: [37.88742592403719, 9.224253484864391]

=== rear_right ===
类型: sensor.camera.rgb
位置 xyz（米）: [-0.3787196175023382, 0.48056789410628864, 1.5289199009000423]
姿态 yaw/pitch/roll（度）: [110.78921259451624, -0.9320123648149661, 0.6191766810708828]
输出尺寸: 1600 900
内参 K: [[1259.5137405846733, 0.0, 807.2529053838625], [0.0, 1259.5137405846733, 501.19579884916527], [0.0, 0.0, 1.0]]
原始渲染尺寸: 1660 1004
裁剪偏移: [22.747094616137474, 0.8042011508347287]

=== radar_front ===
类型: sensor.other.radar
位置 xyz（米）: [2.018402283697662, -3.2561671134920453e-07, 0.46652444962004225]
姿态 yaw/pitch/roll（度）: [-0.19999999999998863, 0.0, 0.0]

=== radar_front_left ===
类型: sensor.other.radar
位置 xyz（米）: [1.028402283697662, -0.8000003256167114, 0.7465244496200423]
姿态 yaw/pitch/roll（度）: [-88.35999999999999, 0.0, 0.0]

=== radar_front_right ===
类型: sensor.other.radar
位置 xyz（米）: [1.028402283697662, 0.7999996743832887, 0.7365244496200423]
姿态 yaw/pitch/roll（度）: [90.98000000000002, 0.0, 0.0]

=== radar_rear_left ===
类型: sensor.other.radar
位置 xyz（米）: [-1.9555977163023381, -0.6280003256167114, 0.4965244496200423]
姿态 yaw/pitch/roll（度）: [-174.41, 0.0, 0.0]

=== radar_rear_right ===
类型: sensor.other.radar
位置 xyz（米）: [-1.9555977163023381, 0.6179996743832886, 0.4965244496200423]
姿态 yaw/pitch/roll（度）: [176.11, 0.0, 0.0]

=== lidar ===
类型: sensor.lidar.ray_cast
位置 xyz（米）: [-0.44988471630233806, -3.2561671134920453e-07, 1.8067544496200423]
姿态 yaw/pitch/roll（度）: [-0.12469267748150514, -1.3883758328252895, 0.3381262662299207]

=== gps ===
类型: sensor.other.gnss
位置 xyz（米）: [-1.393597716302338, -3.2561671134920453e-07, -0.03347555037995776]
姿态 yaw/pitch/roll（度）: [0.0, 0.0, 0.0]

=== imu ===
类型: sensor.other.imu
位置 xyz（米）: [-1.393597716302338, -3.2561671134920453e-07, -0.03347555037995776]
姿态 yaw/pitch/roll（度）: [0.0, 0.0, 0.0]

=== speed ===
类型: sensor.speedometer
读取频率: 20

```

#### 结论与适配要求

- 解析成功：步长 0.05 秒，最多两帧历史，14 个实体传感器加 1 项车速状态，共 15 项。
- 六路输出图像均为 1600×900，原始渲染尺寸均为 1660×1004；各相机的焦距、主点、裁剪偏移和安装位姿不同。
- 与步骤 3.5 的原 VAD 传感器定义相比，官方相机位姿与内参存在差异，不能沿用原代码中的固定 `lidar2img`、`lidar2cam` 矩阵。
- SDK 给出的内参用于输出图像。适配时不能再把裁剪偏移重复扣除；若后续缩放或裁剪图像，须同步更新投影几何。
- 位姿为车辆 Actor 局部坐标，不能直接当作模型参考坐标。下一步需查看原 VAD 的 `lidar2ego` 和路线处理，再确定参考坐标转换。
- 原 VAD 的原始传感器列表没有声明 LiDAR，但推理使用了以 LiDAR 命名的参考变换；不能未经核对就用官方物理 LiDAR 位姿替换模型参考系。
- GPS 和 IMU 的安装点基本一致，约为 x=-1.3936 米、z=-0.03348 米；相机及模型参考点与它们不同，定位转换需考虑这一关系。

### 步骤 3.8：核对 VAD 参考坐标、导航和模型配置

#### 目的与执行位置

检查原模型的参考变换、路线输入结构及推理流水线，为适配层设计提供依据。

先在宿主机进入容器，再在容器内激活环境并读取代码、解析配置。

#### 命令

宿主机：

```bash
docker exec -it -w /root/Bench2DriveZoo vad_competition_base bash
```

容器内：

```bash
source /root/miniconda3/etc/profile.d/conda.sh
conda activate b2d_zoo
sed -n '145,172p' team_code/vad_b2d_agent.py
cat team_code/planner.py
python - <<'PYCODE'
from pprint import pprint
from mmcv import Config

cfg = Config.fromfile("adzoo/vad/configs/VAD/VAD_base_e2e_b2d.py")
for key in ("plugin", "plugin_dir", "model", "inference_only_pipeline"):
    print("\n===", key, "===")
    pprint(cfg.get(key))
PYCODE
```

#### 实际输出

完整内容（包括整个模型配置）见 [步骤 3.8 用户终端原始输出](deployment/records/步骤05-VAD坐标与模型配置输出.txt)。以下摘录关键部分。

参考变换：

```python
self.lidar2ego = np.array([[ 0. ,  1. ,  0. , -0.39],
                           [-1. ,  0. ,  0. ,  0.  ],
                           [ 0. ,  0. ,  1. ,  1.84],
                           [ 0. ,  0. ,  0. ,  1.  ]])
```

路线规划器的输入迭代及指令使用（节选）：

```python
for pos, cmd in global_plan:
    if gps:
        pos = self.gps_to_location(np.array([pos['lat'], pos['lon']]))
```

```python
g = 255 * int(self.route[i][1].value == 4)
```

配置输出关键字段（节选）：

```text
=== plugin ===
None

=== plugin_dir ===
None
```

模型为 `VAD`，图像主干为 ResNet-50，配置中的预训练路径为 `ckpts/resnet50-19c8e357.pth`，`video_test_mode=True`。推理流水线包括图像加载、NormalizeMultiviewImage、PadMultiViewImage、MultiScaleFlipAug3D；内部使用 0.8 倍缩放、再次 padding、VADFormatBundle3D 及 CustomCollect3D，最终收集 `img` 和 `ego_fut_cmd`。解析期间仍出现此前相同的 AMP FutureWarning，配置正常输出。

#### 结论

- 已获得模型使用的固定参考变换，包含轴方向旋转和平移；这不是直接读取官方物理 LiDAR 位姿的逻辑。具体车辆坐标与模型坐标的组合方式仍须在适配实现时验证。
- 原路线规划器读取 `(位置, 指令)` 元组，内部访问指令的 `.value`，原 Agent 还对返回指令做数值运算。不能把 SDK 的指令字符串直接塞入原路线规划器；需要明确编码并保证类型一致。
- 本配置未提供 plugin/plugin_dir；构建模型时仍要验证定制 mmcv 的注册和依赖是否完整。
- 图像流水线会缩放图像，需核对其是否同步更新投影矩阵，避免重复缩放。
- 下一阶段可以把 SDK 放入开发容器，验证 SDK 基础模块导入，再逐项实现真实模型接入。

#### SDK 与 Controller 的放置原则

| 文件                     | 宿主机         | 最终算法镜像 | 原因                                     |
| ------------------------ | -------------- | ------------ | ---------------------------------------- |
| `sdk/`                   | 保留           | 需要打包     | SDK 服务在算法容器内接收请求，调用适配层 |
| `controller.py`          | 保留并运行     | 无需复制     | 它在宿主机调度官方环境容器和算法容器     |
| VAD 适配层               | 保存可复现源码 | 需要打包     | 实现 Reset/Step/Close 到 VAD 的转换      |
| VAD 代码、权重、运行依赖 | 保存构建依据   | 需要打包     | 运行时必须能够独立推理                   |

开发阶段可使用 `docker cp` 把 SDK 放入现有容器验证；最终用 Dockerfile 的 `COPY` 固化进新算法镜像。仅 `docker cp` 不会更新基础镜像 `vad_base:v1`。无需在算法容器内安装 Docker 或挂载宿主机 Docker socket。

### 步骤 3.9：复制 SDK 到开发容器并验证导入

#### 目的与执行位置

将官方 SDK 放入已有 VAD 开发容器，检查 VAD Python 环境是否能导入 SDK 服务与传感器定义。

全部命令在宿主机项目根目录执行；`docker exec` 调用容器内程序。用户回传从宿主机开始，没有包含前一步建议的容器 `exit` 命令。

#### 命令

```bash
cd /home/robert/桌面/Open_Docker
docker exec vad_competition_base mkdir -p /opt/ivfc
docker cp ./sdk vad_competition_base:/opt/ivfc/
docker exec \
  -w /opt/ivfc \
  vad_competition_base \
  /root/miniconda3/envs/b2d_zoo/bin/python -c '
import sys
import grpc
import numpy
from sdk.server import make_server
from sdk.fixed_sensors import standard_sensors
from sdk.wire import SERVICE

print("Python:", sys.executable)
print("grpc:", grpc.__version__)
print("numpy:", numpy.__version__)
print("SDK 服务名:", SERVICE)
print("传感器及状态数量:", len(standard_sensors()))
print("SDK 基础导入成功")
'
```

#### 实际输出

创建目录命令没有文本输出。复制和导入检查输出如下，另存为 [步骤 3.9 用户终端输出](deployment/records/步骤06-SDK导入检查输出.txt)。

```text
Successfully copied 131kB to vad_competition_base:/opt/ivfc/
Python: /root/miniconda3/envs/b2d_zoo/bin/python
grpc: 1.70.0
numpy: 1.20.0
SDK 服务名: competition.v2.Agent
传感器及状态数量: 15
SDK 基础导入成功

```

#### 结论

- SDK 已复制到开发容器 `/opt/ivfc/sdk`，基础导入成功，识别到服务 `competition.v2.Agent` 和 15 项传感器/状态。
- Python 使用 VAD 的 `b2d_zoo` 环境，grpcio 1.70.0，NumPy 1.20.0。SDK 的 `requirements-agent.txt` 声明 `grpcio>=1.60,<2`、`numpy>=1.23,<2`；当前 NumPy 低于声明下限，后续按兼容性验证结果调整。
- Python 通过工作目录 `/opt/ivfc` 找到 SDK；当前检查未永久设置 PATH/PYTHONPATH，也没有启动 SDK 服务。
- 本步改动只存在于现有容器的可写层，基础镜像 `vad_base:v1` 未改变。最终需要通过 Dockerfile 打包 SDK 和适配代码。
- `controller.py` 仍留在宿主机，本步没有复制到容器。

### 步骤 3.10：独立构建 VAD 模型并加载权重

#### 目的与执行位置

先在原有 VAD 环境验证模型构建、完整权重加载和 GPU 迁移，为后续排查 SDK 适配问题建立基线。

命令在宿主机终端执行，使用 `docker exec -i` 将 Python 脚本送入容器；容器工作目录为 `/root/Bench2DriveZoo`，解释器为 `b2d_zoo` 环境。

#### 命令

```bash
docker exec -i \
  -w /root/Bench2DriveZoo \
  vad_competition_base \
  /root/miniconda3/envs/b2d_zoo/bin/python - <<'PY'
from pathlib import Path
import torch
from mmcv import Config
from mmcv.models import build_model
from mmcv.utils import load_checkpoint

config_path = "adzoo/vad/configs/VAD/VAD_base_e2e_b2d.py"
checkpoint_path = "ckpts/vad_b2d_base.pth"

print("1. 检查权重文件", flush=True)
assert Path(checkpoint_path).is_file(), checkpoint_path
print("权重字节数:", Path(checkpoint_path).stat().st_size, flush=True)

print("2. 读取配置", flush=True)
cfg = Config.fromfile(config_path)

# 本次加载完整 VAD 权重，不另外加载图像主干预训练权重。
# 只修改内存中的配置，不修改原配置文件。
cfg.model.pretrained = None

print("3. 构建模型", flush=True)
model = build_model(
    cfg.model,
    train_cfg=cfg.get("train_cfg"),
    test_cfg=cfg.get("test_cfg"),
)
print("模型类:", type(model).__name__, flush=True)

print("4. 严格加载完整 VAD 权重", flush=True)
load_checkpoint(
    model,
    checkpoint_path,
    map_location="cpu",
    strict=True,
)
print("权重加载成功", flush=True)

print("5. 迁移到 GPU 并设置评估模式", flush=True)
model = model.cuda()
model.eval()
torch.cuda.synchronize()

print("参数所在设备:", next(model.parameters()).device, flush=True)
print("模型参数量:", sum(p.numel() for p in model.parameters()), flush=True)
print("当前进程已分配显存 MiB:",
      round(torch.cuda.memory_allocated() / 1024**2, 1), flush=True)
print("VAD 模型构建及权重加载验证通过", flush=True)
PY
```

#### 实际输出

主要输出如下；完整警告及原始终端内容见 [步骤 3.10 用户终端原始输出](deployment/records/步骤07-模型构建与权重加载输出.txt)。

```text
1. 检查权重文件
权重字节数: 699792372
2. 读取配置
3. 构建模型
模型类: VAD
4. 严格加载完整 VAD 权重
load checkpoint from path: ckpts/vad_b2d_base.pth
权重加载成功
5. 迁移到 GPU 并设置评估模式
参数所在设备: cuda:0
模型参数量: 58379338
当前进程已分配显存 MiB: 226.6
VAD 模型构建及权重加载验证通过
```

此外出现 AMP、Transformer 参数弃用提示以及 `torch.load(weights_only=False)` 的 FutureWarning；程序继续执行并输出成功结果。此处按用户回传顺序归档，stdout/stderr 缓冲可能影响警告显示顺序。

#### 结论

- 实际构建出 `VAD` 模型，权重文件为 699792372 字节，`strict=True` 加载调用成功返回。
- 模型迁移至 `cuda:0`，参数量为 58379338；本次进程已分配显存为 226.6 MiB。
- `cfg.model.pretrained = None` 仅更改内存配置，避免额外加载主干预训练权重；原配置文件未修改，随后加载的是完整 VAD 权重。

- 此次验证使用原 NumPy 1.20.0；下一步按已验证的兼容方案调整 NumPy 及相关依赖声明。
- 脚本退出后本次模型进程结束，开发容器继续待机；未启动 SDK 服务。

### 步骤 3.11：在原开发容器同步已验证的依赖调整

#### 目的与执行位置

根据用户选择，后续正式开发继续使用 `vad_competition_base`。把实验验证过的 NumPy 1.23.5 与定制项目声明调整同步到该容器，不再使用实验容器作为主要开发环境。

全部命令在宿主机项目根目录执行，Docker 命令操作已有 `vad_competition_base`。本步有意修改该开发容器，原始镜像 `vad_base:v1` 不变。

#### 命令

```bash
cd /home/robert/桌面/Open_Docker
docker cp deployment/compat/wheels vad_competition_base:/opt/ivfc/
docker cp deployment/compat/patch_requirements.py \
  vad_competition_base:/opt/ivfc/patch_requirements.py

docker exec vad_competition_base \
  /root/miniconda3/envs/b2d_zoo/bin/python -m pip install \
  --no-index --no-deps --find-links=/opt/ivfc/wheels \
  numpy==1.23.5

docker exec vad_competition_base \
  /root/miniconda3/envs/b2d_zoo/bin/python \
  /opt/ivfc/patch_requirements.py

docker exec -w /root/Bench2DriveZoo vad_competition_base \
  /root/miniconda3/envs/b2d_zoo/bin/python setup.py egg_info

docker exec vad_competition_base \
  /root/miniconda3/envs/b2d_zoo/bin/python -m pip check

docker exec vad_competition_base \
  /root/miniconda3/envs/b2d_zoo/bin/python -c \
  'import numpy; print("NumPy:", numpy.__version__)'
```

#### 实际输出

```text
Successfully copied 17.1MB to vad_competition_base:/opt/ivfc/
Successfully copied 2.05kB to vad_competition_base:/opt/ivfc/patch_requirements.py
Looking in links: /opt/ivfc/wheels
Processing /opt/ivfc/wheels/numpy-1.23.5-cp38-cp38-manylinux_2_17_x86_64.manylinux2014_x86_64.whl
Installing collected packages: numpy
  Attempting uninstall: numpy
    Found existing installation: numpy 1.20.0
    Uninstalling numpy-1.20.0:
      Successfully uninstalled numpy-1.20.0
Successfully installed numpy-1.23.5
WARNING: Running pip as the 'root' user can result in broken permissions and conflicting behaviour with the system package manager, possibly rendering your system unusable.It is recommended to use a virtual environment instead: https://pip.pypa.io/warnings/venv. Use the --root-user-action option if you know what you are doing and want to suppress this warning.
running egg_info
writing mmcv.egg-info/PKG-INFO
writing dependency_links to mmcv.egg-info/dependency_links.txt
writing requirements to mmcv.egg-info/requires.txt
writing top-level names to mmcv.egg-info/top_level.txt
reading manifest file 'mmcv.egg-info/SOURCES.txt'
adding license file 'LICENSE'
writing manifest file 'mmcv.egg-info/SOURCES.txt'
No broken requirements found.
NumPy: 1.23.5
```

输出另存为 [步骤 3.11 用户终端输出](deployment/records/步骤08-依赖适配检查输出.txt)。修改脚本成功退出但不打印文本，原 requirements 备份位于容器 `/opt/ivfc/requirements.original.txt`。

#### 结论与当前开发约定

- `vad_competition_base` 已使用 NumPy 1.23.5，mmcv 源码依赖声明已同步调整，并通过 setup.py 正式重新生成元数据；`pip check` 无冲突。
- 单环境依赖与真实推理的兼容性验证见 [兼容性验证结论](deployment/compat/兼容性验证结论.md)。
- pip 的 root 提示没有阻止安装。没有因此额外创建虚拟环境。
- 后续开发容器统一使用 `vad_competition_base`；`vad-sdk-compat` 与 `vad-sdk-baseline` 保留为实验记录，保持停止。
- 正式适配源码保存在宿主机 `algorithm/vad/`，复制到开发容器验证；最终通过 Dockerfile 生成新的参赛算法镜像，不依赖容器可写层交付。

### 步骤 3.12：保存原 VAD 参考代码

#### 目的与执行位置

宿主机项目根目录创建 `algorithm/vad/reference/`，保存原 Agent、导航和 PID 源码供适配对照；本步没有修改容器文件。

#### 命令

```bash
cd /home/robert/桌面/Open_Docker
mkdir -p algorithm/vad/reference
docker cp vad_competition_base:/root/Bench2DriveZoo/team_code/vad_b2d_agent.py algorithm/vad/reference/
docker cp vad_competition_base:/root/Bench2DriveZoo/team_code/planner.py algorithm/vad/reference/
docker cp vad_competition_base:/root/Bench2DriveZoo/team_code/pid_controller.py algorithm/vad/reference/
ls -lh algorithm/vad/reference/
```

#### 实际输出

```text
Successfully copied 24.1kB to /home/robert/桌面/Open_Docker/algorithm/vad/reference/
Successfully copied 6.14kB to /home/robert/桌面/Open_Docker/algorithm/vad/reference/
Successfully copied 6.14kB to /home/robert/桌面/Open_Docker/algorithm/vad/reference/
总用量 40K
-rw-rw-r-- 1 robert robert 4.5K 8月  23 20:56 pid_controller.py
-rw-rw-r-- 1 robert robert 4.2K 8月  23 20:56 planner.py
-rw-rw-r-- 1 robert robert  22K 8月  23 20:56 vad_b2d_agent.py
```

#### 结论

三个参考文件均保存到宿主机。Docker 复制进度显示的是传输大小，不要求与 `ls -lh` 的文件大小完全相同。后续适配源码放在 `algorithm/vad/`，参考副本用于对照回归。

### 步骤 3.13：实现并校验相机坐标转换

#### 目的与文件

- [geometry.py](algorithm/vad/geometry.py)：将 SDK Reset 相机位姿和输出图像内参转换为原 VAD 模型参考坐标下的 `lidar2cam`、`lidar2img`；显式固定六路输入顺序。
- [check_geometry.py](algorithm/vad/check_geometry.py)：用原 VAD 硬编码矩阵做回归，并与官方 JSON 独立提供的位姿矩阵、光轴及左右/上下测试点核对。

上述源码由助手写入宿主机。保留原模型参考变换，不拿官方物理 LiDAR 的位姿直接替换；使用输出图像内参，不重复扣除裁剪偏移，也不在此处重复进行后续流水线的 0.8 倍缩放。

实际结果：原 VAD `lidar2cam` 最大误差约 `4.289e-09`、`lidar2img` 最大误差约 `4.606e-06`，均满足对原系数舍入误差的容差；官方位姿矩阵最大误差约 `4.441e-16`。六相机光轴、偏移测试点、后方深度符号以及传感器输入顺序打乱检查通过。

#### 用户执行的容器复核命令

以下在宿主机项目根目录执行：

```bash
docker exec vad_competition_base mkdir -p /opt/ivfc/algorithm
docker cp ./algorithm/vad vad_competition_base:/opt/ivfc/algorithm/
docker exec -w /opt/ivfc vad_competition_base /root/miniconda3/envs/b2d_zoo/bin/python /opt/ivfc/algorithm/vad/check_geometry.py
```

#### 用户容器实际输出与结论

```text
Successfully copied 49.2kB to vad_competition_base:/opt/ivfc/algorithm/
原 VAD 六路 lidar2cam 最大误差: 4.288991828360622e-09
原 VAD 六路 lidar2img 最大误差: 4.6063084937486565e-06
官方相机校验通过: front
官方相机校验通过: front_left
官方相机校验通过: front_right
官方相机校验通过: rear
官方相机校验通过: rear_left
官方相机校验通过: rear_right
官方位姿矩阵最大误差: 4.440892098500626e-16
相机顺序: ['front', 'front_left', 'front_right', 'rear', 'rear_left', 'rear_right']
几何转换校验通过（未运行模型或驾驶场景）
```

实际输出另存为 [步骤 3.13 用户终端输出](deployment/records/步骤09-相机坐标转换检查输出.txt)。本次开发容器结果与宿主机回归一致，第 3.13步完成。

### 步骤 3.14：导航与定位基础转换

#### 目的与源码

已在宿主机新增 [navigation.py](algorithm/vad/navigation.py) 和 [check_navigation.py](algorithm/vad/check_navigation.py)。本阶段实现：

- 六类具名路线指令转换为 VAD 的零起始模式；未知指令明确报错，不静默当作跟车。
- 由 SDK 同序配对的 world/GPS 路线拟合缩放 Mercator 投影，避免猜测地图经纬度原点；检查退化路线及拟合残差。
- IMU compass 转为 CARLA yaw，在平面车辆假设下补偿 GNSS 安装点相对 Actor 原点的水平偏移。

路线进度跟踪在步骤 3.15 接入，任务变化、停车和故障处理见步骤 3.16 的实现范围。

#### 助手宿主机校验

运行 `python3 algorithm/vad/check_navigation.py` 通过。固定已知原点及缩放的路线拟合残差约 `1.145e-10` 米，路线外测试点误差约 `1.415e-09` 米；SDK 合成路线、四朝向 GNSS 偏移、未知指令及退化/不一致路线拒绝测试通过。

#### 用户执行命令

执行位置：宿主机项目根目录，复制后在 `vad_competition_base` 的 VAD Python 环境复核。

```bash
docker cp ./algorithm/vad vad_competition_base:/opt/ivfc/algorithm/
docker exec -w /opt/ivfc vad_competition_base /root/miniconda3/envs/b2d_zoo/bin/python /opt/ivfc/algorithm/vad/check_navigation.py
```

#### 用户容器实际输出与结论

```text
Successfully copied 63.5kB to vad_competition_base:/opt/ivfc/algorithm/
六类导航指令映射和未知指令拒绝检查通过
配对路线定位拟合最大残差（米）: 1.1449509528268568e-10
路线外测试点定位误差（米）: 1.4151737559586763e-09
SDK 合成自检路线定位检查通过
四个朝向的 GNSS 安装偏移补偿检查通过（平面假设）
不一致及退化路线拒绝检查通过
导航与定位基础转换校验通过（未运行模型或驾驶场景）

```

输出另存为 [步骤 3.14 用户终端输出](deployment/records/步骤10-导航定位检查输出.txt)。开发容器复核通过，第 3.14步完成。

### 步骤 3.15：密集路线跟踪

#### 目的与文件

在 [navigation.py](algorithm/vad/navigation.py) 中新增 `DenseRouteFollower` 与 `pid_target_xy`，新增 [check_route.py](algorithm/vad/check_route.py)。根据发布的名义 world 路线与车辆 Actor XY 选择前方目标点及 VAD 指令，并将目标点转换到原 PID 的“X 向右、Y 向前”局部坐标。

跟踪器沿弧长维护不回退的进度，在局部前向窗口内查找投影，避免直接按全局最近点跳到回环远端；明显偏离路线时仅报告偏离而不推进进度。当前默认搜索窗口 30 米、偏离阈值 5 米、前视距离 4 米，可根据路线跟踪测试结果调整。

Agent 根据 off_route/at_end 等状态处理偏离路线与终点制动。

#### 用户执行命令

宿主机项目根目录：

```bash
docker cp ./algorithm/vad vad_competition_base:/opt/ivfc/algorithm/
docker exec -w /opt/ivfc vad_competition_base /root/miniconda3/envs/b2d_zoo/bin/python /opt/ivfc/algorithm/vad/check_route.py
```

#### 用户容器实际输出与结论

```text
Successfully copied 74.2kB to vad_competition_base:/opt/ivfc/algorithm/
前视目标点及路线进度不回退检查通过
明显偏离路线时不推进进度检查通过
转向指令及终点判定检查通过
回环位置不跳到远端路线分支检查通过
重复路线点及零长度路线检查通过
PID 局部目标点左右/前后方向检查通过
密集路线跟踪校验通过（未运行模型或驾驶场景）

```

输出另存为 [步骤 3.15 用户终端输出](deployment/records/步骤11-路线跟踪检查输出.txt)。开发容器校验通过，第 3.15步完成。

### 步骤 3.16：串联真实 VAD Agent 与 SDK

#### 目的与文件

新增 [agent.py](algorithm/vad/agent.py)，实现 `reset/run_step/close`，将官方相机标定、配对路线定位、GNSS 安装补偿、名义路线跟踪接入实际 VAD 权重与 PID。新增 [check_agent.py](algorithm/vad/check_agent.py)，在开发容器内启动临时 loopback gRPC 服务并调用官方 SDK 包内的合成客户端，检查两个回合、12 步都实际执行模型。

#### 实现范围

- Reset 校验官方固定配置，加载完整模型（同进程复用模型权重），重置 PID 与 BEV 时序状态。
- Step 读取当前观测与来源时间，组装实际相机投影、车辆状态、导航模式、时序标识；执行真实 VAD forward 和轨迹累加/PID，返回五字段 Python 控制字典。
- 无效/陈旧观测、明显偏离路线或到达名义终点时返回制动，并记录原因。S9 安全靠边策略待补充。
- 任务目的地变更、寻找停车位尚未实现：明确记录未实现原因并制动。
- Close 清空回合时序及导航/PID 状态，保留模型权重供同进程后续 Reset 使用。
- 未使用 reference 中旧 Agent 的 CARLA/leaderboard 评测接口，也未使用原来写死的相机标定。

几何、定位、路线跟踪回归在宿主机均再次通过。Agent/check_agent 已完成语法编译检查，并收到用户容器的真实模型与 gRPC 联通通过结果。

#### 用户执行命令

在宿主机项目根目录执行：

```bash
docker cp ./algorithm/vad vad_competition_base:/opt/ivfc/algorithm/
docker exec -w /opt/ivfc vad_competition_base /root/miniconda3/envs/b2d_zoo/bin/python /opt/ivfc/algorithm/vad/check_agent.py
```

`check_agent.py` 自动设置导入目录，并启动临时本机端口，不要求用户手动常驻服务；完成后关闭服务并退出 Python。期望两个回合、12 次真实 forward，Close 后 BEV 状态为空。完整 stdout 日志保存在容器 `/tmp/vad-agent-check.log`；Python 警告仍显示在终端。此次检查使用合成图像。

#### 用户容器实际输出与结论

```text
Successfully copied 100kB to vad_competition_base:/opt/ivfc/algorithm/
SDK 客户端状态: passed
连续回合: 2
Step 次数: 12
真实模型推理次数: 12
最大 Step RPC 耗时（秒）: 6.329310009998153
Close 后模型时序状态已清空
真实 VAD Agent 与 SDK 合成联通校验通过（未运行驾驶场景）
完整日志: /tmp/vad-agent-check.log
```

完整终端输出及警告已保存为 [步骤 3.16 用户终端原始输出](deployment/records/步骤12-真实模型与SDK联通输出.txt)。AMP/Transformer API 弃用、张量创建方式等警告没有阻止本次检查。

第 3.16步完成：当前适配源码在开发容器中完成两个连续回合、12 次真实模型推理及 gRPC 控制返回。

### 步骤 3.17：构建算法候选镜像

#### 目的与文件

新增 [algorithm/vad/Dockerfile](algorithm/vad/Dockerfile)。从原始 `vad_base:v1` 镜像出发，重现已验证的 NumPy 安装与源码声明调整，加入 SDK 和适配源码，设置自动 SDK 服务入口。它不依赖开发容器的可写层，不复制宿主机 Controller，也不重新安装整个 VAD。

#### 构建内容

- 使用本地 wheel 和 SHA256 文件，无需构建时联网下载；重新生成定制 mmcv 包声明并执行 pip check。
- 镜像保留原基础镜像已有代码、权重与编译扩展，复制官方 SDK 和当前适配源码。
- 配置 Python 搜索路径与 `/tmp` 缓存路径，入口为 VAD Python 执行 `sdk.server --agent .../agent.py`；清空原镜像的默认 bash 命令。
- 候选标签为 `myteam/vad:sdk-test`，不会覆盖 `vad_base:v1`。

#### 用户执行命令

宿主机项目根目录：

```bash
cd /home/robert/桌面/Open_Docker
docker build --pull=false --network=none -f algorithm/vad/Dockerfile -t myteam/vad:sdk-test .
docker image inspect myteam/vad:sdk-test --format \
'镜像ID={{.Id}} 工作目录={{.Config.WorkingDir}} 入口={{json .Config.Entrypoint}} 默认命令={{json (index .Config "Cmd")}}'
```

命令末尾的 `.` 是宿主机 `Open_Docker` 构建上下文，构建命令不在容器内执行。Dockerfile 通过 COPY 使用该目录中的 SDK、源码与本地 wheel；不需要宿主机安装 VAD。构建过程中 `setup.py egg_info` 不要求编译模型算子，也不执行 GPU 推理。

#### 实际输出与结论

用户回传 BuildKit 构建 `FINISHED`，15/15 步完成，耗时 5.9 秒。

```text
镜像ID=sha256:7c6e29e1499bbc2e3f31d7761d758130d9e533f963933a27f5b0f9bdbde3e9e8
工作目录=/opt/ivfc
入口=["/root/miniconda3/envs/b2d_zoo/bin/python","-m","sdk.server","--agent","/opt/ivfc/algorithm/vad/agent.py"]
默认命令=null
```

[构建输出摘要](deployment/records/步骤13-镜像构建输出摘要.txt)依据回传整理，部分较长 BuildKit 行改写为可读摘要。新镜像已经生成，自动启动入口正确，原 bash 命令已清空。

### 步骤 3.18：Controller 独立容器接口自检

#### 目的与执行位置

宿主机项目根目录运行 Controller，使用已构建算法镜像创建全新容器，由本机已有官方环境镜像充当 SDK 检查客户端。与开发容器内测试不同，本步会使用 Controller 的只读根文件系统、临时目录、内部网络、资源限制和自动清理流程；不使用开发容器状态，也不启动 CARLA 驾驶场景。

#### 用户执行命令

```bash
python3 controller.py \
  --environment-image ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc:environment-public-v20261027 \
  --agent-image myteam/vad:sdk-test \
  --case S1-0001 --agent-gpu 0 --agent-cpus 8 \
  --startup-timeout 180 --step-timeout 30 \
  --check-only --no-open-browser \
  --output runs/vad-sdk-v1-check-01
```

输出目录必须不存在；如已有同名目录，修改为新的序号，不覆盖旧测试记录。若提示 Docker 权限不足，在 `python3` 前加 sudo。官方环境镜像直接使用其现有完整标签，无需额外重新下载或设置别名。

期望 `session.json.status=completed`，案例 `report.json.status=completed`、`kind=synthetic_interface_only`、`driving.status=not_run`、`cleanup_ok=true`，且 `sdk_check.log` 为 passed。命令结束后应检查报告与 agent 日志。

#### 实际输出与报告核验

用户终端正常返回案例报告和会话报告路径。助手直接读取生成的 session.json、report.json、sdk_check.log 和 agent.log，核验如下：

```json
{
  "session_status": "completed",
  "case_status": "completed",
  "kind": "synthetic_interface_only",
  "driving_status": "not_run",
  "cleanup_ok": true,
  "sdk_status": "passed",
  "episodes": 2,
  "steps": 12,
  "max_step_latency_s": 5.942297340996447,
  "real_vad_steps": 12,
  "vad_stop_count": 0,
  "images": {
    "environment": "sha256:6cbc44bd248ed3839c5debb47b376c833de38e9bbe21c59ecb0f26e62ef68b6f",
    "agent": "sha256:7c6e29e1499bbc2e3f31d7761d758130d9e533f963933a27f5b0f9bdbde3e9e8"
  }
}
```

实际报告及日志已归档到 [步骤 3.18 原始记录](deployment/records/步骤14-Controller自检/summary.json)，包含 [会话报告](deployment/records/步骤14-Controller自检/session.json)、[案例报告](deployment/records/步骤14-Controller自检/report.json)、[SDK 检查日志](deployment/records/步骤14-Controller自检/sdk_check.log)、[算法日志](deployment/records/步骤14-Controller自检/agent.log)。报告中的 containers/network 字段为历史资源标识；清理结果为成功。

第 3.18步通过：新镜像在 Controller 配置的独立容器运行约束下完成官方客户端两个回合、12 次实际模型推理，未触发 VAD_STOP。本步为接口自检，驾驶状态为 not_run。

### 步骤 3.19：第一个真实 CARLA 场景

#### 测试命令

```bash
python3 controller.py \
  --environment-image ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc:environment-public-v20261027 \
  --agent-image myteam/vad:sdk-test \
  --case S1-0001 --sim-gpu 0 --agent-gpu 0 --agent-cpus 8 \
  --startup-timeout 180 --step-timeout 30 --timeout 3600 \
  --view both --no-open-browser \
  --output runs/vad-sdk-v1-S1-0001-01
```

本步去掉 --check-only。Controller 先再次自检，再重启算法进程接收真实场景观测，并启动 CARLA 环境。开启两种视图后终端会打印本机预览地址，按该地址手动打开浏览器。输出目录必须是新目录；需要提前结束时在 Controller 终端按 Ctrl+C，等待保存与清理。

配套记录中，用户已反馈目标机成功运行测试，详见 [VAD 接入逐步记录](deployment/VAD-SDK接入逐步记录.md)。

#### 结果判断

检查工作流状态与驾驶状态两个维度：session/report 的 completed 表示工作流正常完成；驾驶是否成功看 report.driving.status 及 evaluation/case/summary.json。工作流完成但驾驶任务失败仍需根据录像、控制记录及 VAD_STEP/VAD_STOP 日志分析。

### 3.20 查看报告、日志和录像

默认输出位于 `runs/controller-时间-随机编号/`，主要文件如下：

```text
会话输出目录/
├── session.json
└── 0001-S1-0001/
    ├── report.json
    ├── sdk_check.log
    ├── agent.log
    ├── algorithm_output/
    └── evaluation/case/
        ├── summary.json
        ├── controls.jsonl
        ├── front.gif
        └── topdown.gif
```

录像在对应视角已开启并产生有效帧时生成。也可用 `--output runs/自定义版本目录` 指定新的输出目录，便于区分测试版本；每次应使用尚不存在的目录。

| 查看内容         | 文件及判断方法                                    |
| ---------------- | ------------------------------------------------- |
| 接口是否接通     | `sdk_check.log`：自检是否通过                     |
| 模型是否正常运行 | `agent.log`：模型加载、真实场景中的推理及制动原因 |
| 工作流是否完成   | `session.json.status`、`report.json.status`       |
| 驾驶任务是否通过 | `report.json.driving.status`、`summary.json`      |
| 车辆具体行为     | `controls.jsonl`、行车和俯视录像                  |

`report.status=completed` 表示测试工作流完成；驾驶任务仍可能为 `task_failed`，需单独查看驾驶字段。发生模型异常、超时或环境启动失败时，先根据日志处理，再进行回归。


---
![运行效果图](vad.png)

## 第四步：打包与作品提交

### 4.1 整理最终版本

选择已完成回归的算法镜像，设置提交标签并保存镜像 ID。下面以 `sdk-test` 为例，实际使用时替换为自己的最终测试版本：

```bash
mkdir -p release/vad-submit-v1
docker tag myteam/vad:sdk-test myteam/vad:submit-v1
docker image inspect myteam/vad:submit-v1 --format '{{.Id}}' > release/vad-submit-v1/image-id.txt
```

同时保存对应测试报告、运行日志和版本说明。最终导出版本应与报告中记录的算法镜像 ID 一致。

### 4.2 导出算法镜像

```bash
docker save -o release/vad-submit-v1/vad-submit-v1.tar myteam/vad:submit-v1
(
  cd release/vad-submit-v1
  sha256sum vad-submit-v1.tar > vad-submit-v1.tar.sha256
  sha256sum -c vad-submit-v1.tar.sha256
)
```

归档应包含 SDK、算法代码、配置、权重及运行依赖。使用 `docker save` 保存镜像；环境镜像无需作为参赛算法一起打包。发布目录需有足够空间，并支持大文件。

### 4.3 重新导入并复测

在原机器或另一台具备官方测试环境的机器上校验并导入：

```bash
(
  cd release/vad-submit-v1
  sha256sum -c vad-submit-v1.tar.sha256
)
docker load -i release/vad-submit-v1/vad-submit-v1.tar
docker image inspect myteam/vad:submit-v1 --format '{{.Id}}'
cat release/vad-submit-v1/image-id.txt
```

确认导入后的镜像 ID 与保存值一致。随后在项目根目录执行：

```bash
python3 controller.py \
  --agent-image myteam/vad:submit-v1 --agent-gpu 0 --agent-cpus 8 \
  --check-only

python3 controller.py \
  --agent-image myteam/vad:submit-v1 --case S1-0001 --view both \
  --sim-gpu 0 --agent-gpu 0 --agent-cpus 8
```

第一条自检通过后，再运行第二条场景测试，并按第 3.20 节查看驾驶结果。仅运行已构建镜像时，目标机无需安装 VAD 开发环境或保留基础镜像。

### 4.4 提交参赛作品

从官网“进入比赛”登录对应队伍和赛项，按照当期提交说明交付已复测的算法镜像，并保存提交编号及回执。交付格式、上传方式、文件限制和附件要求以提交页面为准。

提交前确认：

- 镜像包含全部运行材料，能够自动启动 SDK 服务。
- 最终归档重新导入后已完成接口自检和场景复测。
- 镜像 ID、归档校验值、测试报告及版本说明对应同一版本。

## 配套资料

- [IVFC2026 参赛指南及官方资源下载](https://ivfc.caa.org.cn/cs/cszn.htm)：平台说明、SDK、Controller 与赛事提交要求。
- `参赛者手册 v2.0`：Reset/Step 字段、传感器格式、导航、任务及控制协议。
- [VAD 适配源码](algorithm/vad/agent.py)、[相机转换](algorithm/vad/geometry.py)、[导航转换](algorithm/vad/navigation.py)、[镜像构建文件](algorithm/vad/Dockerfile)：本例实现。
- [VAD 接入逐步记录](deployment/VAD-SDK接入逐步记录.md)：详细实现过程和验证结果。
- [兼容性验证结论](deployment/compat/兼容性验证结论.md)：NumPy 与 VAD、SDK 的单环境兼容验证。
