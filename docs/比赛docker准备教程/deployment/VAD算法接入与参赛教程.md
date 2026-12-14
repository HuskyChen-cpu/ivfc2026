# VAD 算法接入与参赛教程

本文以 Bench2Drive 版本的 VAD 为实际示例，介绍如何将已有自动驾驶算法接入比赛 SDK，构建算法镜像，完成本地测试并打包提交。章节安排参照 [IVFC2026 参赛指南](https://ivfc.caa.org.cn/cs/cszn.htm)，具体实现依据本项目的 [VAD 接入记录](VAD-SDK接入逐步记录.md)。教程按“准备环境与文件 → VAD 适配开发 → 构建与启动 → 场景测试 → 打包提交”的顺序展开。

本教程从已有可运行的 VAD 基础镜像开始，不涉及模型训练和 VAD 从零安装。配套适配代码已提供，可直接阅读、构建并用于联调；其他算法也可参考其中的数据转换和镜像组织方法。

### 阅读前确认：本教程需要哪些材料

复现起点是**已有本文对应的 VAD 基础镜像**。仅有教程或 `algorithm.zip` 无法从零生成该镜像。开始前准备：

| 材料                                                                                    | 获取方式与用途                                                                              |
| --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------- |
| `vad_base:v1` 或其 Docker 归档                                                        | 由本例镜像提供方交付；包含代码、权重、Python 环境和已编译 CUDA 扩展。本文不提供公开下载地址 |
| 官方环境镜像、`sdk.zip`、`controller.zip`                                           | 从赛事官网获取与本文兼容的版本                                                              |
| 完整 `algorithm/vad/`                                                                 | 使用本项目最新代码，包含坐标转换实现及检查脚本                                              |
| `deployment/compat/patch_requirements.py`、`check_environment.py`、wheel 与校验文件 | 从配套项目获取；wheel 缺失时按第 3.1 节下载                                                 |
| `algorithm/vad/Dockerfile` 与根目录 `.dockerignore` | 使用配套 Dockerfile；按第 2.4 节创建 `.dockerignore` |

**需要补充的交付材料：**如果向其他参赛者单独分发本文，应一并提供上述适配源码、兼容性脚本及基础镜像的合法获取方式。

本文统一用 `myteam/vad:sdk-v2` 作为示例算法镜像的构建标签。读者应从最新源码重新构建，并保存实际镜像 ID。每个步骤检查成功后再执行下一步；命令失败时先处理该错误。

## 1 算法接入流程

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

## 2 环境准备与项目文件

### 2.1 准备本地测试环境

宿主机使用 Linux x86_64、Python 3.8 或更高版本、Docker Engine、NVIDIA 驱动及 NVIDIA Container Toolkit。配置参考为至少 12 个逻辑 CPU、32 GiB 内存和 100 GiB 可用磁盘；同时为 VAD 镜像、权重和测试录像预留额外空间。GPU 需支持 CARLA 所需的图形与 Vulkan 功能，并有足够显存同时容纳仿真和模型。

宿主机运行 Controller，无需安装 VAD、PyTorch 或 CARLA Python 环境。算法依赖安装在算法镜像中。

### 2.2 准备官方环境镜像

在宿主机执行：

```bash
docker pull ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc:environment-public-v20261026
docker tag \
  ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc:environment-public-v20261026 \
  competition-environment:public-v1
```

后续命令使用 `competition-environment:public-v1`。如主办方更新环境版本，请使用配套版本的镜像、SDK 和 Controller。

### 2.3 整理项目目录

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
│   ├── check_environment.py           # SDK 与数值依赖验证
│   ├── wheel-sha256.txt
│   └── wheels/
│       └── numpy-1.23.5-cp38-cp38-manylinux_2_17_x86_64.manylinux2014_x86_64.whl
└── runs/                             # 测试时生成
```

**后续命令均在宿主机的 `Open_Docker` 根目录执行**；只有包含 `docker exec` 的命令在容器内运行。项目可放在任意位置，无需沿用开发者的本地路径。命令需要当前用户具备 Docker 使用权限。

### 2.4 将 SDK 和算法文件放到指定位置

先在宿主机准备文件，再由 Dockerfile 将文件复制到算法镜像中。以下以 `~/Open_Docker` 为项目目录；已有项目时直接进入自己的项目根目录，不必重新解压。

**第一步：解压官方 SDK 和 Controller。** 在下载的 `sdk.zip` 与 `controller.zip` 所在目录执行：

```bash
mkdir -p ~/Open_Docker
python3 -m zipfile -e sdk.zip ~/Open_Docker
python3 -m zipfile -e controller.zip ~/Open_Docker
cd ~/Open_Docker
ls controller.py sdk/server.py sdk/requirements-agent.txt
```

解压后检查目录层级，保证是 `Open_Docker/sdk/server.py`，而不是多嵌套一层的 `Open_Docker/sdk/sdk/server.py`。Controller 在宿主机运行时也需要导入同级的 `sdk/`。

**第二步：放入 VAD 适配代码和构建材料。** 将本教程配套项目中的整个 `algorithm/vad/` 目录放到 `Open_Docker/algorithm/vad/`，将 `deployment/compat/` 放到 `Open_Docker/deployment/compat/`。可以通过文件管理器复制，也可以执行以下命令，将占位路径替换为配套项目的实际位置：

```bash
mkdir -p algorithm deployment
cp -a /配套项目所在目录/algorithm/vad algorithm/
cp -a /配套项目所在目录/deployment/compat deployment/
ls algorithm/vad/agent.py algorithm/vad/geometry.py algorithm/vad/navigation.py
ls algorithm/vad/Dockerfile deployment/compat/patch_requirements.py
```

如果当前使用的就是完整配套项目，以上文件已经存在，可先阅读第 3 节的适配实现，再按第 4 节构建和运行。VAD 入口应放在 `algorithm/vad/agent.py`；`sdk/examples/agent.py` 是官方最小接口示例，本例构建使用前者。应保留配套目录中的其余文件，因为 Agent 还会导入几何与导航模块。

构建前在项目根目录创建 `.dockerignore`，已有文件时核对其规则，至少包含以下内容，避免将镜像归档、运行录像等无关大文件发送到 Docker 构建上下文：

```text
.git/
runs/
images/
release/
**/__pycache__/
**/*.pyc
*.tar
*.zip
```

保留 `sdk/`、`algorithm/`、`deployment/compat/`，特别是 wheel 文件，不能将它们排除。

**第三步：核对宿主机与容器内路径的对应关系。**

| 内容           | 宿主机位置，相对 `Open_Docker`                 | 算法容器内位置                          | 如何进入镜像                               |
| -------------- | ------------------------------------------------ | --------------------------------------- | ------------------------------------------ |
| 官方 SDK       | `sdk/`                                         | `/opt/ivfc/sdk/`                      | Dockerfile 的 `COPY sdk/ /opt/ivfc/sdk/` |
| VAD SDK 入口   | `algorithm/vad/agent.py`                       | `/opt/ivfc/algorithm/vad/agent.py`    | 复制整个 `algorithm/vad/` 目录           |
| 几何与导航模块 | `algorithm/vad/geometry.py`、`navigation.py` | `/opt/ivfc/algorithm/vad/` 下同名文件 | 与入口一起复制                             |
| 镜像构建文件   | `algorithm/vad/Dockerfile`                     | 构建时使用，无需作为运行入口            | `docker build -f` 指定                   |
| Controller     | `controller.py`                                | 在宿主机运行                            | 无需复制到算法镜像                         |
| VAD 模型与权重 | 已在基础镜像内                                   | `/root/Bench2DriveZoo/` 下对应文件    | 从 `vad_base:v1` 继承                    |

`/opt/ivfc/algorithm/vad/agent.py` 是算法容器里的路径。宿主机只需按上表整理项目文件，不需要在宿主机 `/opt` 下创建目录，也不需要在每次测试前手动 `docker cp`。第 4.2 节的构建命令会自动完成复制。

### 2.5 准备 VAD 基础镜像

本例使用已部署好代码、权重和 CUDA 扩展的 `vad_base:v1`。若持有该基础镜像的 Docker 归档，可先执行 `docker load -i <基础镜像归档文件>`；归档内标签不同的，需将实际镜像标记为 `vad_base:v1`，或同步修改 Dockerfile 的 `FROM`。

本例约定的容器内部路径如下：

| 内容        | 容器内部位置                                                |
| ----------- | ----------------------------------------------------------- |
| VAD 代码    | `/root/Bench2DriveZoo`                                    |
| Python 环境 | `/root/miniconda3/envs/b2d_zoo/bin/python`                |
| 模型配置    | `adzoo/vad/configs/VAD/VAD_base_e2e_b2d.py`，相对代码目录 |
| 模型权重    | `ckpts/vad_b2d_base.pth`，相对代码目录                    |

这些路径是镜像内部约定，无需在宿主机创建同名目录。使用其他 VAD 镜像时，需同步调整 Dockerfile 中的 Python 路径、`VAD_ROOT` 及 Agent 中的配置、权重路径。基础镜像的内容与用途可参阅 [VAD 基础镜像说明](vad-base-v1.md)。

### 2.6 查看算法镜像内部目录

以下为本例算法镜像的主要目录，省略缓存、构建产物和部分文件。`/root/Bench2DriveZoo/` 来自 VAD 基础镜像，`/opt/ivfc/` 下的 SDK 和适配代码在构建算法镜像时加入。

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

比赛实际调用 `/opt/ivfc/algorithm/vad/agent.py`。该适配入口加载 `/root/Bench2DriveZoo/` 中的模型配置、模型代码、权重和 PID 控制器；原来的 `team_code/vad_b2d_agent.py` 用作适配参考。

以上是容器内路径，宿主机文件放置方式见第 2.4 节。镜像内 SDK 和适配代码的位置由本例 Dockerfile 约定；更换路径时，按第 3.6 节同步修改复制位置、模块搜索路径和启动入口。

## 3 VAD 算法适配开发

### 3.1 创建开发容器并完成 NumPy 适配

本节全部命令从**宿主机项目根目录**执行。使用独立开发容器 `vad-sdk-dev`；同名容器已存在时先确认其用途，或自行更换本节全部命令中的名称，不要重复创建。

#### 步骤一：检查镜像和基础文件

```bash
docker image inspect vad_base:v1 --format '{{.Os}}/{{.Architecture}} {{.Id}}'
docker image inspect competition-environment:public-v1 --format '{{.Id}}'
ls sdk/requirements-agent.txt algorithm/vad/agent.py \
  deployment/compat/patch_requirements.py deployment/compat/check_environment.py
```

**通过标准：**两个镜像存在，VAD 镜像为 `linux/amd64`，列出的文件均存在。没有基础镜像时，先向镜像提供方获取归档并 `docker load`；不要直接拿其他框架的镜像替代。

#### 步骤二：准备离线 NumPy wheel

本例 Python 为 CPython 3.8、Linux x86_64，所以使用 `cp38` wheel。已有配套 wheel 时直接校验；缺失时在可联网的宿主机执行以下下载命令，不在算法环境中升级整个依赖集合：

```bash
mkdir -p deployment/compat/wheels
python3 -m pip download --only-binary=:all: \
  --platform manylinux2014_x86_64 --python-version 38 \
  --implementation cp --abi cp38 --no-deps \
  numpy==1.23.5 -d deployment/compat/wheels
(
  cd deployment/compat/wheels
  sha256sum -c ../wheel-sha256.txt
)
```

**通过标准：**校验显示 wheel 文件 `OK`。配套校验文件记录的 SHA256 为：

```text
d208a0f8729f3fb790ed18a003f3a57895b989b40ea4dce4717e9cf4af62c6bb  numpy-1.23.5-cp38-cp38-manylinux_2_17_x86_64.manylinux2014_x86_64.whl
```

若缺少 `wheel-sha256.txt`，将上面这一整行保存到 `deployment/compat/wheel-sha256.txt`。校验失败时重新核实下载文件，不要用重新生成校验值的方法跳过检查。宿主机没有 pip 时需先安装或在其他机器下载该 wheel 后复制过来。

#### 步骤三：启动开发容器并复制 SDK

```bash
docker run -d --name vad-sdk-dev --gpus device=0 \
  --shm-size=1g --network none --entrypoint /bin/bash \
  vad_base:v1 -lc 'exec sleep infinity'
docker exec vad-sdk-dev mkdir -p /opt/ivfc/algorithm
docker cp sdk vad-sdk-dev:/opt/ivfc/
docker cp algorithm/vad vad-sdk-dev:/opt/ivfc/algorithm/
docker cp deployment/compat vad-sdk-dev:/opt/ivfc/
```

这些 `docker cp` 只用于本节开发验证；正式镜像由后续 Dockerfile 自动复制文件。开发容器不联网，依赖从本地 wheel 安装。

检查实际解释器、版本和 GPU：

```bash
docker exec -i -w /root/Bench2DriveZoo vad-sdk-dev \
  /root/miniconda3/envs/b2d_zoo/bin/python - <<'PYCODE'
import sys, torch, numpy, grpc
from pathlib import Path
print('Python:', sys.version)
print('NumPy:', numpy.__version__, 'grpcio:', grpc.__version__)
print('PyTorch:', torch.__version__, 'CUDA:', torch.version.cuda)
assert torch.cuda.is_available(), '容器无法使用 GPU'
print('CUDA 运算:', (torch.ones(3, device='cuda') * 2).sum().item())
for name in ('adzoo/vad/configs/VAD/VAD_base_e2e_b2d.py', 'ckpts/vad_b2d_base.pth'):
    assert Path(name).is_file(), name
PYCODE
```

**本例基线：**Python 3.8.20、PyTorch 2.4.0+cu118、NumPy 1.20.0、grpcio 1.70.0，CUDA 运算结果为 6.0。若实际镜像差异明显，先评估依赖兼容性。

#### 步骤四：升级 NumPy 并修复定制 mmcv 的版本约束

官方 `sdk/requirements-agent.txt` 要求 `numpy>=1.23,<2` 和 `grpcio>=1.60,<2`。本例原 NumPy 1.20.0 不满足要求，而定制 mmcv 又将 NumPy 固定为 1.20.0，因此需要同时调整运行版本和源码依赖声明。

```bash
docker exec vad-sdk-dev /root/miniconda3/envs/b2d_zoo/bin/python \
  -m pip install --no-index --no-deps \
  --find-links=/opt/ivfc/compat/wheels numpy==1.23.5

docker exec vad-sdk-dev /root/miniconda3/envs/b2d_zoo/bin/python -m pip check
```

**这一中间步骤可能报告预期冲突：**`mmcv 0.0.1 has requirement numpy==1.20.0`。这说明源码声明尚未同步。继续使用配套脚本修改 `/root/Bench2DriveZoo/requirements.txt`：

```diff
-numpy==1.20.0 # In order to adapt numba
+numpy==1.23.5 # IVFC SDK compatibility experiment
```

执行修改、重新生成包声明并检查：

```bash
docker exec vad-sdk-dev /root/miniconda3/envs/b2d_zoo/bin/python \
  /opt/ivfc/compat/patch_requirements.py
docker exec -w /root/Bench2DriveZoo vad-sdk-dev \
  /root/miniconda3/envs/b2d_zoo/bin/python setup.py egg_info
docker exec vad-sdk-dev /root/miniconda3/envs/b2d_zoo/bin/python -m pip check
```

**通过标准：**最后输出 `No broken requirements found.`。补丁会备份原声明到容器 `/opt/ivfc/requirements.original.txt`。若报 `Unexpected requirements content`，说明镜像源码与本例不一致，先查看其实际依赖，不要直接删除断言。

本步骤仅重新生成依赖元数据，不重新编译 CUDA 扩展，也不安装 PyPI 的另一个 mmcv 包。本例 `mmcv` 是定制实现，直接替换可能导致模型接口或算子失效。若 `grpcio` 不满足 SDK 要求，同样需要准备匹配 Python/平台的 wheel 并重新验证；本例已有 1.70.0，无需额外安装。不要默认执行 `pip install -U` 或升级到 NumPy 2.x。

#### 步骤五：验证 SDK 与数值依赖

```bash
docker exec -e PYTHONPATH=/opt/ivfc:/root/Bench2DriveZoo \
  -w /root/Bench2DriveZoo vad-sdk-dev \
  /root/miniconda3/envs/b2d_zoo/bin/python \
  /opt/ivfc/compat/check_environment.py
```

**通过标准：**程序成功退出，输出 NumPy 1.23.5，SDK 版本约束满足，`jit`、`numpy_torch_roundtrip`、`sdk_array_roundtrip` 均为 `true`。这只验证依赖和基本数组通路，真实模型检查见第 3.8 节。

原兼容性实验还比较了新旧 NumPy 下 432 个模型预测值，测试路径中最大差异为 0，详见 [兼容性验证结论](compat/兼容性验证结论.md)。

完成后的开发容器保留待后续检查使用。它的修改不会自动进入 `vad_base:v1`，第 4.2 节 Dockerfile 会从基础镜像重新执行同样的 NumPy 安装、源码补丁和依赖检查。

### 3.2 实现 Agent 生命周期

本例入口为 [algorithm/vad/agent.py](../algorithm/vad/agent.py)，提供可无参数构造的 `Agent` 类。

| SDK 方法              | VAD 适配内容                                                                                 |
| --------------------- | -------------------------------------------------------------------------------------------- |
| `reset(request)`    | 校验固定传感器配置，读取相机标定和密集路线，加载模型与权重，初始化导航、PID 和本回合时序状态 |
| `run_step(request)` | 读取六路图像及车辆状态，构造 VAD 输入，执行轨迹预测和 PID，返回控制字典                      |
| `close()`           | 清理回合状态及 BEV 历史，为下一回合初始化做好准备                                            |

模型权重可在同一服务进程中复用；BEV 历史、位置、航向、路线进度和 PID 状态需按回合清空，避免上一场的信息影响下一场。

原 VAD Agent 依赖 leaderboard 和 `carla.VehicleControl`。本例将推理和控制逻辑接入 SDK，使用 Python 字典返回控制量，移除原评测框架与 BEV 可视化读取逻辑。原模型需要的代码和编译算子仍由基础镜像提供。

### 3.3 转换传感器与车辆状态

VAD 的主要输入对应关系如下：

| SDK 输入                                                                            | VAD 用途                   |
| ----------------------------------------------------------------------------------- | -------------------------- |
| `front`、`front_left`、`front_right`、`rear`、`rear_left`、`rear_right` | 六路相机输入               |
| `gps`                                                                             | 车辆定位                   |
| `imu`                                                                             | 加速度、角速度和航向       |
| `speed`                                                                           | 当前速度及 PID 控制        |
| `navigation.routes.dense`，来自 Reset                                             | 路线跟踪、目标点和导航模式 |
| `episode_id`、`frame_id`、`simulation_time`                                   | 回合、帧及模型时序信息     |

接入时需处理以下内容：

1. **固定相机顺序。** 本例按前、左前、右前、后、左后、右后排列，对应原 VAD 六路输入顺序，不直接依赖字典遍历顺序。
2. **读取实际标定。** [geometry.py](../algorithm/vad/geometry.py) 根据 Reset 的相机内外参，构造 VAD 所需的 `lidar2cam` 和 `lidar2img`。保留模型参考坐标定义，图像裁剪和缩放只在对应环节处理一次。
3. **保持图像预处理一致。** SDK 图像为 BGRA 数组。本例按原 VAD 的颜色转换、JPEG 编解码和推理流水线处理图像，不能仅替换相机名称。
4. **转换车辆状态。** 将 GNSS、IMU、速度转换为 VAD 的位置、航向及 `can_bus`，核对坐标轴、正负号和单位。
5. **检查观测时间。** 使用各观测的 `valid`、`timestamp` 和 `frame_id` 处理无效或陈旧数据。SDK 最多提供两条历史观测，VAD 自身的 BEV 状态另行维护。

相机、定位和路线转换实现见对应源码。开发时可使用配套 `check_geometry.py`、`check_navigation.py`、`check_route.py` 定位转换问题；日常构建与联调可直接使用第 4.3 节的镜像自检流程。

### 3.4 将导航路线转换为 VAD 输入

[navigation.py](../algorithm/vad/navigation.py) 使用 SDK 配对的 world/GPS 路线建立定位转换，并补偿 GNSS 安装点相对车辆原点的水平偏移。随后沿密集路线维护车辆进度，选择前视目标点，将具名导航指令转换为 VAD 的六类模式。

目标点转换到原 PID 使用的局部坐标系，保持“X 向右、Y 向前”的约定。路线跟踪维护不回退的进度，并限制搜索范围，以减少回环或交叉路线上的误选。

这部分属于适配器逻辑。其他算法使用不同坐标系或控制器时，需按自己的输入定义转换。

**跨场景坐标转换：**使用 `navigation.py` 根据配对 world/GPS 路线确定纬度与世界 Y 的方向关系，保留比例、有限值、退化路线与残差校验；不能直接将原模型的坐标约定用于所有环境。

### 3.5 将模型轨迹转换为驾驶控制

VAD 输出多组未来轨迹增量。本例先沿时间累加得到轨迹，再按导航模式选出一组，交给 PID 生成油门、制动和转向。

`run_step()` 最终返回五个字段：

```python
return {
    'throttle': float(throttle),  # [0, 1]
    'brake': float(brake),        # [0, 1]
    'steer': float(steer),        # [-1, 1]
    'reverse': False,
    'hand_brake': False,
}
```

控制值需为有限的 Python 数值，两个标志字段需为布尔值；不要直接返回 NumPy 标量、模型张量或 `carla.VehicleControl` 对象。

### 3.6 设置镜像自动启动入口

本例 [Dockerfile](../algorithm/vad/Dockerfile) 已包含以下服务入口：

```dockerfile
ENTRYPOINT ["/root/miniconda3/envs/b2d_zoo/bin/python", "-m", "sdk.server", "--agent", "/opt/ivfc/algorithm/vad/agent.py"]
CMD []
```

上述入口与 Dockerfile 的文件复制、模块搜索路径配套使用：

```dockerfile
COPY sdk/ /opt/ivfc/sdk/
COPY algorithm/vad/ /opt/ivfc/algorithm/vad/
WORKDIR /opt/ivfc
ENV PYTHONPATH=/opt/ivfc:/opt/ivfc/algorithm/vad:/root/Bench2DriveZoo
```

`COPY` 的左侧是相对构建上下文（命令末尾的 `.`）的宿主机路径，右侧是镜像内部路径。`python -m sdk.server` 通过模块搜索路径找到 `/opt/ivfc/sdk/server.py`，再由 `--agent` 指定的路径加载 VAD 的 `Agent` 类。

**如需更换 Agent 位置，怎样修改？** 例如将宿主机目录改为 `my_vad/`，容器内目录改为 `/app/my_vad/`，需将整个适配目录移过去，并同步修改 Dockerfile 中对应的复制、搜索路径和入口：

```dockerfile
COPY sdk/ /opt/ivfc/sdk/
COPY my_vad/ /app/my_vad/
ENV PYTHONPATH=/opt/ivfc:/app/my_vad:/root/Bench2DriveZoo
ENTRYPOINT ["/root/miniconda3/envs/b2d_zoo/bin/python", "-m", "sdk.server", "--agent", "/app/my_vad/agent.py"]
CMD []
```

这是替换路径时的片段，其他基础镜像和依赖构建步骤仍需保留。若 Dockerfile 也移到了 `my_vad/`，构建命令中的 `-f` 应改为 `-f my_vad/Dockerfile`。每次修改后重新构建镜像，再运行自检；仅修改宿主机文件不会更新已经构建的镜像。

**Controller 如何取得 Agent 的输出？** Controller 通过 `sdk.host` 将环境容器与算法容器加入同一个 Docker 网络，给算法容器设置网络别名 `agent`。环境端连接 `agent:50051`，SDK 服务收到 Step 请求后调用 `Agent.run_step(request)`，把其返回的控制字典作为 gRPC 响应发回环境。Controller 无需知道 `agent.py` 的文件路径；文件位置由上述镜像入口决定。`print()` 的日志或写入 `/output` 的文件不会自动作为驾驶控制量发送。

入口直接使用 VAD 环境的 Python，无需启动后手动激活 conda。`CMD []` 清除基础镜像继承的 Bash 默认命令。SDK 服务在前台运行，默认监听容器内 50051 端口。

算法镜像应适应 Controller 的只读根文件系统等运行约束。日志输出到终端，临时文件和缓存写入 `/tmp`，需要保留的结果写入 `/output`。

### 3.7 示例能力范围

本例完成了实际标定、定位与名义路线跟踪、真实 VAD 推理和 PID 控制的接入。任务目的地变更后的改道、寻找合法停车位，以及定位故障时的安全靠边策略仍需参赛者补充。当前适配器对部分异常或未实现任务返回制动。

因此，应结合目标赛项继续完善 `request.get('task')` 的处理，并通过真实场景报告判断驾驶能力。

### 3.8 验证适配代码与真实模型

完成第 3.1 节并准备好全部配套源码后，在同一个开发容器逐项执行；每条成功后再运行下一条：

```bash
docker exec -w /opt/ivfc vad-sdk-dev /root/miniconda3/envs/b2d_zoo/bin/python \
  /opt/ivfc/algorithm/vad/check_geometry.py
docker exec -w /opt/ivfc vad-sdk-dev /root/miniconda3/envs/b2d_zoo/bin/python \
  /opt/ivfc/algorithm/vad/check_navigation.py
docker exec -w /opt/ivfc vad-sdk-dev /root/miniconda3/envs/b2d_zoo/bin/python \
  /opt/ivfc/algorithm/vad/check_route.py
docker exec -w /opt/ivfc vad-sdk-dev /root/miniconda3/envs/b2d_zoo/bin/python \
  /opt/ivfc/algorithm/vad/check_agent.py
```

**通过标准：**前三项分别报告几何、定位和路线跟踪检查通过；最后一项报告两个回合、12 次 Step、12 次真实模型推理，Close 后模型时序状态清空。模型构建或严格加载权重失败时，检查配置、权重及定制框架是否配套，不能用返回固定制动的示例代替真实推理检查。

运行途中有 PyTorch API 弃用警告时，以是否异常退出和断言结果判断。完整模型检查日志位于开发容器 `/tmp/vad-agent-check.log`，可保存到宿主机：

```bash
mkdir -p runs/vad-dev-evidence
docker cp vad-sdk-dev:/tmp/vad-agent-check.log runs/vad-dev-evidence/
docker stop vad-sdk-dev
```

开发容器保留但停止。后续需要继续开发时先 `docker start vad-sdk-dev`，修改宿主机源码后重新复制对应目录，再验证。本节是合成输入测试；第 4 节还需检查独立镜像的运行约束和真实场景。

## 4 构建并启动 VAD 示例

### 4.1 查询场景与算法接口

先确认默认环境别名确实存在：

```bash
docker image inspect competition-environment:public-v1 --format '{{.Id}}'
```

若只有官方完整镜像标签，按第 2.2 节设置别名，或为每条 Controller 命令显式添加 `--environment-image <实际镜像标签>`。`--check-only` 也需要环境镜像来运行自检客户端。

```bash
python3 controller.py --list-cases
python3 controller.py --show-interface
```

确认环境可用，并查看场景编号、传感器配置及协议。本例对应 API v2、`fixed-rig-v1`，仿真步长为 0.05 秒。

### 4.2 构建算法镜像

```bash
docker build --pull=false --network=none \
  -f algorithm/vad/Dockerfile -t myteam/vad:sdk-v2 .
```

末尾的 `.` 为项目根目录构建上下文。Dockerfile 从 `vad_base:v1` 继承 VAD 环境和权重，加入官方 SDK、适配代码及依赖调整，生成能自动启动服务的算法镜像。

本例使用离线 wheel 将 NumPy 调整为 1.23.5，并更新定制 mmcv 源码中的依赖声明、重新生成包声明和执行依赖检查。该组合已在本例模型推理路径上验证。此调整针对本例基础镜像，换用其他 VAD 环境时应重新核对依赖，勿直接套用版本补丁。

构建过程不依赖运行中的开发容器，也不需要宿主机安装模型依赖。修改算法后，应将修改保存到项目文件并重新构建镜像。

构建结束后，先核对入口、依赖和打包进去的投影代码：

```bash
docker image inspect myteam/vad:sdk-v2 \
  --format 'ID={{.Id}} 入口={{json .Config.Entrypoint}} 默认命令={{json .Config.Cmd}}'
docker run --rm --network none --read-only --tmpfs /tmp \
  --entrypoint /root/miniconda3/envs/b2d_zoo/bin/python \
  myteam/vad:sdk-v2 -m pip check
docker run --rm --network none --read-only --tmpfs /tmp \
  --entrypoint /root/miniconda3/envs/b2d_zoo/bin/python \
  myteam/vad:sdk-v2 /opt/ivfc/algorithm/vad/check_navigation.py
```

**通过标准：**入口指向 `sdk.server` 和正确 Agent 路径，没有继承的 Bash 参数；依赖检查通过；定位检查包含纬度双方向及路线外坐标检查。这些检查不需要 GPU，下一步接口自检需要 GPU。

### 4.3 完成接口自检

```bash
python3 controller.py \
  --agent-image myteam/vad:sdk-v2 --agent-gpu 0 --agent-cpus 8 \
  --startup-timeout 180 --step-timeout 30 \
  --check-only
```

Controller 使用独立算法容器执行接口检查，包括两个连续回合的 Reset、共 12 次 Step 和 Close。查看 `sdk_check.log` 确认协议检查通过，并在 `agent.log` 查看模型加载及 `VAD_RESET`、`VAD_STEP`、`VAD_CLOSE` 日志。

自检使用合成输入，不启动驾驶场景；报告中 `driving.status=not_run` 属于正常结果。自检通过后，再验证真实驾驶表现。

### 4.4 启动第一个驾驶场景

下面使用 GPU 0 同时运行仿真和 VAD：

```bash
python3 controller.py \
  --environment-image competition-environment:public-v1 \
  --agent-image myteam/vad:sdk-v2 \
  --case S1-0001 --view both \
  --sim-gpu 0 --agent-gpu 0 --agent-cpus 8 \
  --startup-timeout 180 --step-timeout 30 --timeout 3600
```

双卡主机可将 `--agent-gpu 0` 改为 `--agent-gpu 1`，为仿真与模型分配不同 GPU。单卡运行时需按实际内存和显存安排资源。

Controller 会先自检，再启动真实场景，并打印本机预览地址。在测试主机浏览器打开该地址，可查看行车视角与俯视图。结束后保留报告、日志和录像；提前结束时按 `Ctrl+C`，等待结果保存和容器清理。

## 5 本地测试与结果查看

### 5.1 顺序与交互测试

接口及首个场景测试完成后，可扩大测试范围：

```bash
# 从 S1-0001 起顺序运行 3 场
python3 controller.py \
  --agent-image myteam/vad:sdk-v2 --case S1-0001 \
  --mode sequence --max-cases 3 --view both \
  --sim-gpu 0 --agent-gpu 0 --agent-cpus 8

# 每场结束后选择下一场
python3 controller.py \
  --agent-image myteam/vad:sdk-v2 --case S1-0001 \
  --mode interactive --view both \
  --sim-gpu 0 --agent-gpu 0 --agent-cpus 8
```

交互模式输入 `n` 运行下一场，输入场景 ID 选择指定场景，输入 `a` 转为顺序运行，输入 `q` 结束。应从场景列表选择不同类别和等级，按实际结果评估算法。

建议在首个 S1 场景后单独测试 S2-0001，避免只覆盖同一方向的道路：

```bash
python3 controller.py \
  --agent-image myteam/vad:sdk-v2 --case S2-0001 --view both \
  --sim-gpu 0 --agent-gpu 0 --agent-cpus 8
```

S7 会注入位置/航向漂移；S8/news8 有观测时序退化；S9 会冻结 GNSS 或相机数据。本例没有完整实现故障定位融合与安全靠边。S4 改道、S6 找车位等任务也需要继续开发。

### 5.2 查看报告、日志和录像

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

| 查看内容         | 文件及判断方法                                      |
| ---------------- | --------------------------------------------------- |
| 接口是否接通     | `sdk_check.log`：自检是否通过                     |
| 模型是否正常运行 | `agent.log`：模型加载、真实场景中的推理及制动原因 |
| 工作流是否完成   | `session.json.status`、`report.json.status`     |
| 驾驶任务是否通过 | `report.json.driving.status`、`summary.json`    |
| 车辆具体行为     | `controls.jsonl`、行车和俯视录像                  |

`report.status=completed` 表示测试工作流完成；驾驶任务仍可能为 `task_failed`，需单独查看驾驶字段。发生模型异常、超时或环境启动失败时，先根据日志处理，再进行回归。

### 5.3 修改后重新构建与回归

修改 Agent、配置、权重或依赖后，使用新版本标签构建，例如：

```bash
docker build --pull=false --network=none \
  -f algorithm/vad/Dockerfile -t myteam/vad:sdk-v3 .
```

将测试命令中的镜像改为 `myteam/vad:sdk-v3`，重新完成接口自检和代表性场景测试。模型初始化、Step 和单场测试预算分别通过 `--startup-timeout`、`--step-timeout`、`--timeout` 调整；这些是实际经过的时间，与 0.05 秒仿真步长不同。

### 5.4 常见问题与处理位置

| 现象                                                             | 检查与处理                                                                                                    |
| ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------- |
| `docker image inspect competition-environment:public-v1` 失败  | 先直接运行该命令查看原始错误；镜像缺失则拉取/设置别名，权限或 daemon 错误则修复 Docker，勿当作 VAD 问题       |
| Docker socket `permission denied`                              | 使用具备 Docker 权限的账号，或按机器管理方式对 Docker/Controller 使用 sudo；全文命令的权限方式保持一致        |
| `could not select device driver`、CUDA 不可用                  | 确认宿主机 `nvidia-smi` 正常、Container Toolkit 已配置，并核对 GPU 编号 |
| wheel 不支持该平台                                               | 核对 CPython 3.8、x86_64 与 wheel 标签；其他 Python/架构不能安装本例 cp38 wheel                               |
| 构建 `COPY` 找不到文件                                         | 在项目根目录构建、保留末尾 `.`，核对 SDK、compat、wheel 和源码；确认 `.dockerignore` 未排除这些文件       |
| `Unexpected requirements content`                              | 基础镜像的依赖源码与补丁不匹配，先查看实际 requirements 并重新评估兼容性                                      |
| 权重缺失、strict 加载失败、算子导入失败                          | 核对基础镜像、VAD 配置、权重与定制 mmcv 是否配套，不用通用 mmcv 覆盖定制包                                    |
| `VAD_STOP`、车辆持续制动                                       | 查看日志中的具体 reason：观测陈旧、偏离路线、到终点或未实现任务分别处理             |
| `Read-only file system`、缓存写入失败                          | 将模型库缓存配置到 `/tmp`，保留输出写 `/output`，不要运行时修改 `/root` 下源码或权重                    |
| 超时或服务连接失败                                               | 先看 `agent.log` 是否启动、导入和加载成功，再评估推理耗时；不要只增加 timeout 掩盖异常                      |
| CARLA readiness 超时、Vulkan/渲染报错                            | 查看 `environment.log`、`simulator.log`，核对图形驱动、GPU 与资源；先区分环境未启动和算法失败             |
| 容器退出 137 / OOM                                               | 查看内存、显存和内核 OOM 信息；容器 `--agent-memory` 只是上限，调大不会增加物理内存。双卡可分离仿真和模型   |
| 修改源码后结果不变                                               | 宿主机源码、开发容器和构建镜像是三份状态；重新复制用于开发检查，重新 build 用于正式测试，核对报告镜像 ID      |
| 输出目录已存在                                                   | `--output` 使用新目录，避免覆盖历史结果                                                                     |
| 另一台电脑打不开预览地址                                         | `127.0.0.1` 指测试主机本身；使用适当端口转发或在测试主机查看，亦可测试后回看录像                            |


## 6 打包与作品提交

### 6.1 整理最终版本

选择已完成回归的算法镜像，设置提交标签并保存镜像 ID。下面以 `sdk-v2` 为例，实际使用时替换为自己的最终测试版本：

```bash
mkdir -p release/vad-submit-v1
docker tag myteam/vad:sdk-v2 myteam/vad:submit-v1
docker image inspect myteam/vad:submit-v1 --format '{{.Id}}' \
  > release/vad-submit-v1/image-id.txt
```

同时保存对应测试报告、运行日志和版本说明。最终导出版本应与报告中记录的算法镜像 ID 一致。

### 6.2 导出算法镜像

```bash
docker save -o release/vad-submit-v1/vad-submit-v1.tar myteam/vad:submit-v1
(
  cd release/vad-submit-v1
  sha256sum vad-submit-v1.tar > vad-submit-v1.tar.sha256
  sha256sum -c vad-submit-v1.tar.sha256
)
```

归档应包含 SDK、算法代码、配置、权重及运行依赖。使用 `docker save` 保存镜像；环境镜像无需作为参赛算法一起打包。发布目录需有足够空间，并支持大文件。

### 6.3 重新导入并复测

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

第一条自检通过后，再运行第二条场景测试，并按第 5 节查看驾驶结果。仅运行已构建镜像时，目标机无需安装 VAD 开发环境或保留基础镜像。

### 6.4 提交参赛作品

从官网“进入比赛”登录对应队伍和赛项，按照当期提交说明交付已复测的算法镜像，并保存提交编号及回执。交付格式、上传方式、文件限制和附件要求以提交页面为准。

提交前确认：

- 镜像包含全部运行材料，能够自动启动 SDK 服务。
- 最终归档重新导入后已完成接口自检和场景复测。
- 镜像 ID、归档校验值、测试报告及版本说明对应同一版本。

## 7 配套资料

- [IVFC2026 参赛指南及官方资源下载](https://ivfc.caa.org.cn/cs/cszn.htm)：平台说明、SDK、Controller 与赛事提交要求。
- 与所用 SDK 配套的官方参赛者手册：从赛事官网下载，查阅 Reset/Step 字段、传感器格式、导航、任务及控制协议。
- [VAD 适配源码](../algorithm/vad/agent.py)、[相机转换](../algorithm/vad/geometry.py)、[导航转换](../algorithm/vad/navigation.py)、[镜像构建文件](../algorithm/vad/Dockerfile)：本例实现。
- [VAD 接入复现步骤](VAD-SDK接入逐步记录.md)：接入检查要点、目标机测试、迁移与提交流程。

命令用于指导复现；环境镜像、SDK 与 Controller 应使用配套版本，驾驶结果以实际报告为准。

