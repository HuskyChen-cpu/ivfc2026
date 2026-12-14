# CARLA 仿真平台联调指南

本指南按文件准备、环境镜像下载、算法构建、接口自检、场景测试和结果查看的顺序介绍公开测试流程。平台使用宿主机 Controller 调度环境容器和算法容器，环境通过 SDK 的 gRPC 接口调用算法。

## 1. 文件准备

将 `sdk.zip` 和 `controller.zip` 解压到同一个目录：

```bash
mkdir -p Open_Docker
python3 -m zipfile -e sdk.zip Open_Docker
python3 -m zipfile -e controller.zip Open_Docker
cd Open_Docker
```

上述命令在两个压缩包所在目录执行。解压后的结构为：

```text
Open_Docker/
├── controller.py
├── README.controller.zh-CN.md
└── sdk/
    ├── host.py
    ├── server.py
    ├── requirements-agent.txt
    ├── ivfc_mkz_scene0061_rig.json
    └── examples/
        ├── agent.py
        └── Dockerfile
```

`controller.py` 直接导入同级 `sdk/` 中的调度模块。后续命令均在 `Open_Docker` 根目录执行。

## 2. 宿主机准备

| 项目 | 配置 |
|---|---|
| 系统 | Linux x86_64 |
| Python | 3.8 或更高版本 |
| 容器引擎 | Docker Engine |
| GPU 支持 | NVIDIA 驱动、NVIDIA Container Toolkit；Docker 可访问 GPU |
| 仿真 GPU | 支持图形/Vulkan |
| 建议 CPU | 至少 12 个逻辑 CPU |
| 建议内存 | 至少 32 GiB |
| 建议可用磁盘 | 100 GiB 以上，另计算法镜像和运行结果 |

Controller 使用 Python 标准库，宿主机无需安装 CARLA、PyTorch 或 grpcio。算法框架和依赖安装到算法镜像内。

```bash
python3 --version
nvidia-smi
sudo docker version
sudo docker info
```

有 Docker 访问权限时可省略下文的 `sudo`。

## 3. 配置并下载环境镜像

### 3.1 HTTP Harbor 仓库

仓库为 `49.208.63.23:80`。在 `/etc/docker/daemon.json` 的 `insecure-registries` 列表中加入该地址：

```json
"insecure-registries": ["49.208.63.23:80"]
```

将配置项合并到现有 JSON 文件，保留已有 `data-root`、NVIDIA runtime 和代理设置。已有 `insecure-registries` 时追加地址，保持字段唯一、JSON 语法正确。Docker 配置代理时，将 `49.208.63.23` 加入其 `no-proxy`。

检查容器状态和 JSON 格式，在测试空闲时重启 Docker：

```bash
sudo docker ps
sudo python3 -m json.tool /etc/docker/daemon.json
# 格式检查成功，且确认没有测试运行后执行
sudo systemctl restart docker
sudo docker info
```

核对 `docker info` 的 `Insecure Registries` 列表包含 `49.208.63.23:80`。

### 3.2 登录与拉取

将 `<仓库账号>` 替换为主办方分配的账号，在 Password 提示下输入密码。

```bash
sudo docker login 49.208.63.23:80 --username <仓库账号>
sudo docker pull \
  49.208.63.23:80/ivfc2026-test/carla-environment:public-v1
sudo docker tag \
  49.208.63.23:80/ivfc2026-test/carla-environment:public-v1 \
  competition-environment:public-v1
sudo docker image inspect competition-environment:public-v1
```

环境镜像包含 CARLA 0.9.16、地图、1300 个公开场景、行为树、导航与任务发布、传感器采集、评测和可选录像。完整场景已位于镜像中，宿主机无需准备 CARLA 或场景源码。

Controller 使用 Docker 引擎中已有的镜像。环境从 Harbor 拉取，算法镜像自行构建，下载和构建均在启动测试前完成。无需执行 `python3 -m sdk.archives images`。换场景无需重新下载或构建环境；环境版本更新时重新拉取并设置本地标签。

## 4. 查询场景与接口

```bash
sudo python3 controller.py --list-cases
sudo python3 controller.py --show-interface
```

查询无需算法镜像。Controller 使用环境镜像启动临时查询容器，读取目录与接口配置。

`--list-cases` 输出四列：场景编号、类别、L1～L5 等级、地图。选择场景时按此列表确认编号和等级。

`--show-interface` 输出 API 版本、传感器列表、配置标识、仿真步长、正常算法请求间隔、历史长度、gRPC 端口、方法及录像视角。

## 5. 构建算法镜像

修改 `sdk/examples/agent.py`，实现 `Agent.reset()`、`Agent.run_step()`、`Agent.close()`。将权重、算法依赖、预处理与轨迹控制器加入自己的镜像。

```bash
docker build -f sdk/examples/Dockerfile -t myteam/model:v1 .
```

构建上下文为 `Open_Docker` 根目录。Dockerfile 从根目录复制 `sdk/requirements-agent.txt`、`sdk/` 和 `sdk/examples/agent.py`。

配套镜像入口为：

```dockerfile
ENTRYPOINT ["python", "-m", "sdk.server", "--agent", "/app/agent.py"]
```

最小示例始终制动，用于接通接口。算法接口、数据格式和完整接入说明见 [参赛者手册](参赛者手册v2.0.zh-CN.md)。

## 6. 运行接口自检

```bash
sudo python3 controller.py \
  --agent-image myteam/model:v1 --agent-gpu none --check-only
```

CPU 示例使用 `none`；GPU 模型改为实际 GPU 编号。环境镜像作为检查客户端调用算法的 Reset、Step 和 Close，无需第三个 checker 镜像。

自检包含两个回合，检查连续初始化、数据接收、历史输入、应答关联和五个控制字段。自检后运行驾驶场景，检查算法的实际驾驶行为。

## 7. 运行驾驶场景

### 7.1 单场测试

```bash
sudo python3 controller.py \
  --environment-image competition-environment:public-v1 \
  --agent-image myteam/model:v1 \
  --case S1-0001 --view both --sim-gpu 0 --agent-gpu 1
```

该命令使用 GPU 0 仿真、GPU 1 运行算法。单卡主机将算法 GPU 改为 `0`，并预留足够显存；CPU 算法使用 `--agent-gpu none`。

换场景时直接执行：

```bash
sudo python3 controller.py \
  --environment-image competition-environment:public-v1 \
  --agent-image myteam/model:v1 \
  --case S1-0005 --view both --sim-gpu 0 --agent-gpu 1
```

### 7.2 顺序模式

`--mode sequence` 按当前环境目录顺序，从指定场景起连续运行。使用 `--max-cases` 控制本次执行数量：

```bash
sudo python3 controller.py \
  --agent-image myteam/model:v1 \
  --case S1-0001 --mode sequence --max-cases 3 \
  --sim-gpu 0 --agent-gpu 0
```

`--max-cases 0` 表示运行至目录末尾。每场完成后先保存结果和清理容器，再启动下一场。

### 7.3 交互模式

在交互终端中运行：

```bash
sudo python3 controller.py \
  --agent-image myteam/model:v1 \
  --case S1-0001 --mode interactive --view both \
  --sim-gpu 0 --agent-gpu 0
```

每场结束后在 Controller 终端输入：

| 输入 | 操作 |
|---|---|
| `n` 或 `next` | 运行目录中的下一场 |
| `a` 或 `auto` | 切换为自动顺序运行 |
| 场景 ID | 运行指定公开场景 |
| `q`、`quit`、`exit` 或空行 | 结束会话 |

### 7.4 查看执行计划

```bash
sudo python3 controller.py \
  --agent-image myteam/model:v1 \
  --case S1-0001 --mode sequence --max-cases 3 --dry-run
```

`--dry-run` 查询本地环境镜像中的目录后输出计划，包含环境镜像、算法镜像、模式和场景列表。执行计划查询同样需要已准备好的环境镜像。

## 8. 实时预览和录像

| `--view` | 保存与预览内容 |
|---|---|
| `none` | 默认值，关闭录像与预览 |
| `front` | 主视图 |
| `topdown` | 俯视图 |
| `both` | 主视图与俯视图 |

选择录像视角后，Controller 打印并尝试打开本机预览地址 `http://127.0.0.1:端口/`。使用 `--preview-port` 指定端口，默认 `0` 为自动分配；`--no-open-browser` 保留地址输出并关闭自动打开浏览器。

预览来自录像 PNG，约 5 Hz 刷新；仿真、正常算法请求与实体传感器采样均按 20 Hz 仿真频率运行。下一场和自动运行模式在 Controller 终端选择。

场景结束后，按所选视角生成 `front.gif` 和 `topdown.gif`。会话结束时预览服务关闭，录像保存在结果目录。

## 9. 全部命令行参数

| 参数 | 默认值 | 说明 |
|---|---|---|
| `--environment-image` | `competition-environment:public-v1` | 本地环境镜像名称或 ID |
| `--agent-image` | 测试时必填 | 算法镜像名称或 ID |
| `--case` | 所选环境第一例 | 起始场景 ID |
| `--mode` | `single` | `single`、`sequence`、`interactive` |
| `--max-cases` | `0` | 本次最多运行场数；0 表示运行至模式的结束条件 |
| `--sim-gpu` | `0` | 仿真 GPU 编号 |
| `--agent-gpu` | `0` | 算法 GPU 编号，CPU 算法填 `none` |
| `--agent-cpus` | `16` | 算法容器 CPU 上限 |
| `--agent-memory` | `20g` | 算法容器内存上限 |
| `--timeout` | `3600` | 单例环境墙钟上限，秒；前置自检另行计时 |
| `--startup-timeout` | `180` | 算法服务就绪等待预算，秒 |
| `--step-timeout` | `30` | 单次算法 Step 墙钟超时，秒 |
| `--view` | `none` | 录像与预览视角 |
| `--preview-port` | `0` | 本机预览端口，0 为自动分配 |
| `--no-open-browser` | 关闭 | 打印预览地址并关闭自动打开浏览器 |
| `--check-only` | 关闭 | 执行接口自检 |
| `--list-cases` | 关闭 | 查询公开场景目录 |
| `--show-interface` | 关闭 | 查询传感器与接口配置 |
| `--dry-run` | 关闭 | 查询目录并输出执行计划 |
| `--continue-on-error` | 关闭 | 案例工作流失败且资源已清理时继续后续场景 |
| `--output` | 自动生成 | 新的会话输出目录 |
| `--use-existing-images` | 兼容参数 | 保留旧命令用法；镜像均提前准备到 Docker 引擎中 |
| `-h` / `--help` | — | 查看命令帮助 |

按宿主机资源设置算法 CPU 和内存上限；例如 12 个逻辑 CPU 的主机可使用 `--agent-cpus 8`，为仿真预留 CPU 资源。

超时和 CPU 数须大于 0，`--max-cases` 须大于等于 0，预览端口范围为 0～65535。`--output` 使用新的目录名，由 Controller 创建会话目录。

## 10. 查看结果

```text
runs/controller-时间-随机编号/
├── session.json
├── 0001-S1-0001.log
├── 0001-S1-0001/
│   ├── report.json
│   ├── sdk_check.log
│   ├── agent.log
│   ├── environment.log             # 驾驶测试生成
│   ├── algorithm_output/
│   └── evaluation/
│       └── case/
│           ├── summary.json
│           ├── controls.jsonl
│           ├── front_frames/       # 开启对应视角后生成
│           ├── topdown_frames/
│           ├── front.gif
│           └── topdown.gif
└── 0002-S1-0002/                    # 后续场景的独立目录
```

`--output` 替换最外层会话目录。每个案例目录包含独立报告、日志和算法输出。

- `session.json`：会话状态、实际环境镜像 ID、算法镜像、模式、案例列表、子进程命令与返回结果。
- `report.json`：案例状态、接口检查结果、驾驶任务状态、容器信息和清理结果。
- `summary.json`：驾驶任务结果和评分信息。
- `controls.jsonl`：按帧保存的控制量记录。
- `algorithm_output/`：算法写入容器 `/output` 的文件。

Controller 正常完成返回 0，会话取消返回 130，失败返回 2。驾驶任务结果查看 `report.json.driving.status` 与 `summary.json`；案例工作流完成时 `report.json.status` 为 `completed`。

## 11. 结束与清理

按 `Ctrl+C` 结束当前测试。Controller 等待子流程保存结果并清理容器；完成后打印会话报告路径。请等待终端返回后再启动新的测试。

每个案例使用独立的 `competition-test-随机编号` 内部网络与容器名称。若会话报告显示 `cleanup_ok` 为 `false`，检查记录中的容器及网络状态，完成清理后再继续。

## 12. 常见问题

| 现象 | 检查项 |
|---|---|
| `No module named sdk` | `controller.py` 与 `sdk/` 同级，且 SDK 解压后层级正确 |
| `No such image` | 环境标签、算法标签、镜像是否在当前 Docker 引擎中 |
| Harbor 报 HTTPS/HTTP 不匹配 | Docker `insecure-registries` 是否包含完整 `49.208.63.23:80` |
| Harbor 超时 | 服务器和网络可达性、代理 no-proxy |
| GPU 启动失败 | NVIDIA 驱动、Toolkit、GPU 编号、图形/Vulkan 能力和显存 |
| 服务无法就绪 | ENTRYPOINT、50051 端口、算法依赖、权重路径、算法日志 |
| 接口自检失败 | `sdk_check.log`、`agent.log`、控制字典字段和类型 |
| 车辆一直制动 | 最小示例是否已替换、自己的控制量与模型加载情况 |
| `interactive模式需要交互终端` | 在可交互终端执行，或使用 single/sequence 模式 |
| 输出目录已存在 | 为 `--output` 选择新的目录名 |
| 没有预览 | `--view` 是否为 front/topdown/both，浏览器是否在测试宿主机上访问 |
| 写文件失败 | 临时文件写 `/tmp`，保留结果写 `/output` |
| 自动顺序运行停止 | 案例报告、返回码、`--max-cases`、`--continue-on-error` 和清理结果 |
