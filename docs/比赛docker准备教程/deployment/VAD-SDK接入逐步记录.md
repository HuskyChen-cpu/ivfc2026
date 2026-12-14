# VAD 接入比赛 SDK：复现步骤与测试、迁移、提交指南

本文按独立电脑复现的需要整理。环境准备、依赖调整和适配实现的完整命令见 [VAD 算法接入与参赛教程](VAD算法接入与参赛教程.md)；目标机测试、迁移与提交命令见[步骤 14—23](#vad-followup)。

## 复现起点

- **从源码构建：**准备 `vad_base:v1`、官方 SDK、Controller、完整 `algorithm/vad/` 和 `deployment/compat/`。基础镜像包含 VAD 代码、权重、Python 环境与已编译算子；本文件夹不包含基础镜像归档。
- **仅运行已构建镜像：**准备交付的算法镜像归档、SHA256、镜像 ID，以及目标机的 Docker、GPU 环境、官方环境镜像、SDK 和 Controller。无需复制开发容器或基础镜像。
- 项目根目录以 `~/Open_Docker` 为例，可放在其他路径；`controller.py` 与 `sdk/` 必须同级。命令从宿主机项目根目录执行。
- 镜像内部代码目录为 `/root/Bench2DriveZoo`，Python 为 `/root/miniconda3/envs/b2d_zoo/bin/python`。这些是镜像内部约定，不是宿主机个人路径。
- 镜像标签、GPU 编号、资源上限和输出目录按本机调整；每次测试使用新的输出目录。

基础镜像的内容与用途见 [VAD 基础镜像说明](vad-base-v1.md)。

## 步骤 1—13：接入与验证要点

接入过程按实际操作顺序编号。复现时执行对应教程中的命令；目标机迁移与提交流程接续步骤 14—23。

| 步骤 | 要完成的工作 | 操作位置与判断依据 |
| --- | --- | --- |
| 1：镜像、Python、GPU | 确认基础镜像、代码、配置、权重和 CUDA 可用 | 教程第 2.5、3.1 节；不要依赖旧容器 ID 或原机器配置 |
| 2：原 Agent 数据链路 | 理解六路相机、车辆状态、轨迹预测及 PID | 教程第 3.2—3.5 节；原 Agent 参考源码在 `algorithm/vad/reference/` |
| 3：SDK 与标定 | 核对实际传感器、坐标系、定位和路线定义 | 教程第 3.3—3.4 节；读取所用版本 SDK 的实际数据 |
| 4：SDK 与模型 | 复制开发材料，验证导入、模型构建和严格权重加载 | 教程第 3.1、3.8 节；最终须验证真实推理 |
| 5：依赖适配 | NumPy 1.23.5、定制 mmcv 声明与 SDK 约束同时满足 | 教程第 3.1 节；`pip check` 和 `check_environment.py` 均通过 |
| 6：原实现参考 | 阅读原 Agent、PID 和路线规划器 | 使用已有 `algorithm/vad/reference/`，无需重新复制原机器文件 |
| 7：相机坐标转换 | 核对原 VAD 回归、官方位姿和投影方向 | 教程第 3.8 节的 `check_geometry.py` |
| 8：导航定位 | 核对指令映射、world/GPS 拟合和 GNSS 安装偏移 | 教程第 3.8 节的 `check_navigation.py` |
| 9：路线跟踪 | 核对路线进度、回环、前视点和 PID 局部坐标 | 教程第 3.8 节的 `check_route.py` |
| 10：真实模型与 SDK | 验证连续两个回合、12 次 Step、真实推理及 Close 清理 | 教程第 3.8 节的 `check_agent.py` |
| 11：构建候选镜像 | 从基础镜像固化依赖、SDK、适配代码与自动入口 | 教程第 4.2 节；开发容器中的改动不会自动进入镜像 |
| 12：独立容器自检 | 在正式运行约束下检查 SDK 和真实模型 | 教程第 4.3 节；`sdk_check` 通过，合成自检的 `driving.status=not_run` 正常 |
| 13：真实 CARLA 场景 | 运行首场并查看驾驶、日志及录像 | 教程第 4.4、5.2 节；`completed` 不能代替驾驶任务通过 |

### 依赖与适配的有效结论

原基础镜像的 NumPy 1.20.0 与 SDK 的 `numpy>=1.23,<2` 声明存在冲突，定制 mmcv 又固定 NumPy 1.20.0。配套构建流程安装离线 NumPy 1.23.5、修改源码声明并重新生成元数据。不能只修改版本号后跳过模型验证，也不能直接用 PyPI 的通用 mmcv 替换定制实现。

[兼容性实验报告](compat/兼容性验证结论.md)保留原实验环境、脚本和数值对照，可用于理解依赖选择；其中的容器状态和“尚未实现”描述属于该实验阶段。实际适配能力应结合配套源码、当前镜像和本机报告判断。

当前适配代码覆盖相机标定、定位、名义路线跟踪、真实 VAD 推理和 PID。目的地变更后的改道、寻找停车位和故障定位后的安全靠边仍需继续实现。接口自检通过仅证明协议与模型调用路径可用，驾驶能力须通过真实场景评估。

### 保留的参考附件

`records/` 中的附件按记录顺序从步骤01连续编号至步骤14，文件名标明用途。保留的源码摘录、传感器参数、适配检查输出、镜像构建摘要和 Controller 接口自检报告供 README 引用，便于读者对照数据格式与检查结果。附件编号与本文的操作流程编号独立。这些是历史输出；其中的提示符、路径、容器名、镜像 ID 和时间戳不作为新电脑的配置或通过标准，也不应整段复制执行。

- [传感器参数示例](records/步骤04-传感器参数输出.txt)：以当前官方 SDK 实际标定为准。
- [真实模型合成联通输出](records/步骤12-真实模型与SDK联通输出.txt)：展示模型与 SDK 检查结果。
- [独立容器自检摘要](records/步骤14-Controller自检/summary.json)、[案例报告](records/步骤14-Controller自检/report.json)：展示工作流、自检、驾驶与清理字段。

常见问题按[参赛教程第 5.4 节](VAD算法接入与参赛教程.md#54-常见问题与处理位置)定位。CARLA readiness、渲染超时或 OOM 应先检查仿真日志、驱动及实际资源；具体机器的重复失败参数不宜作为通用配置。

<a id="vad-followup"></a>

## 后续复现与提交流程（步骤 14—23，操作指南）

本节以目标机器为执行位置；所有命令在宿主机执行，除非命令中显式包含 `docker exec`。宿主机无需安装 VAD、PyTorch 或 CARLA Python 环境。准备与所用官方环境镜像配套的 SDK、Controller 和参赛手册；赛事要求参阅[参赛指南](https://ivfc.caa.org.cn/cs/cszn.htm)。本文件按整理后的流程连续编号；README 保留其原有章节编号。

### 步骤 14：目标机准备与导入迁移包

**目的：**核对迁移文件完整性，在目标机 Docker 中恢复算法镜像。已成功导入者只需核对镜像，无需重复导入。

目标机需要官方环境镜像；尚未准备时按[参赛教程第 2.2 节](VAD算法接入与参赛教程.md#22-准备官方环境镜像)获取。准备配套的官方 `controller.py` 与完整 `sdk/`，确保二者在 `Open_Docker` 同一级。仅测试已构建镜像时，不必复制开发用的 VAD 基础镜像或整个开发容器；后续要修改、重新构建时，才需要完整项目源码和构建依赖。

向镜像提供方获取算法 tar、同目录的 sha256 文件及对应镜像 ID。以下归档名、校验文件名和标签均为示例，应一起替换为实际交付版本。在 tar 和 sha256 文件所在目录执行：

```bash
sha256sum -c vad-sdk-v1.tar.sha256
docker load -i vad-sdk-v1.tar
docker image inspect myteam/vad:sdk-v1 \
  --format 'ID={{.Id}} 系统={{.Os}} 架构={{.Architecture}} 入口={{json .Config.Entrypoint}}'
```

**预期：**归档校验通过，镜像导入成功，系统/架构为 `linux/amd64`。镜像 ID 与提供方交付记录一致，入口指向 `sdk.server` 和 `/opt/ivfc/algorithm/vad/agent.py`。重新构建会产生自己的镜像 ID，不能使用旧日志中的 ID 作为所有版本的通过标准。

### 步骤 15：设置测试参数、查询场景和接口

**目的：**明确本次用什么镜像、GPU 和场景，避免误用旧版本。

进入目标机 `Open_Docker` 根目录，例如 `cd ~/Open_Docker`；实际放在其他位置时使用自己的路径。以下变量在**同一终端**后续命令中复用，新开终端需重新设置：

```bash
export VAD_ENV_IMAGE=competition-environment:public-v1
export VAD_AGENT_IMAGE=myteam/vad:sdk-v1
export VAD_SIM_GPU=0
export VAD_ALGO_GPU=0
export VAD_TEST_STAMP=$(date +%Y%m%d-%H%M%S)

docker image inspect "$VAD_ENV_IMAGE" "$VAD_AGENT_IMAGE" \
  --format '标签={{json .RepoTags}} ID={{.Id}}'
nvidia-smi
free -h
python3 controller.py --environment-image "$VAD_ENV_IMAGE" --list-cases
python3 controller.py --environment-image "$VAD_ENV_IMAGE" --show-interface
```

`VAD_ENV_IMAGE` 应改为目标机实际已安装的**原始官方环境镜像标签**。若使用本文对应的官方完整标签，可使用：

```bash
export VAD_ENV_IMAGE=ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc:environment-public-v20261026
```

**预期：**镜像均存在；查询能列出案例及接口信息。本文对应版本使用 API v2、fixed-rig-v1、0.05 秒仿真步长和 Reset/Step/Close；案例数量与可选 ID 以所用环境的查询结果为准。

单卡可将仿真和算法都设为 0；双卡通常使用仿真 0、算法 1。资源配置应使用目标机已验证的值。官网配置参考为 32 GiB 或以上内存并预留系统空间；`--agent-memory 20g` 是容器上限，不能增加物理内存。

### 步骤 16：本地 SDK 镜像自检

**目的：**在正式运行约束下检查协议、跨回合初始化和真实模型推理。

```bash
export VAD_CHECK_OUT="runs/vad-target-check-$VAD_TEST_STAMP"
python3 controller.py \
  --environment-image "$VAD_ENV_IMAGE" \
  --agent-image "$VAD_AGENT_IMAGE" \
  --case S1-0001 --agent-gpu "$VAD_ALGO_GPU" --agent-cpus 8 \
  --startup-timeout 180 --step-timeout 30 \
  --check-only --no-open-browser \
  --output "$VAD_CHECK_OUT"
```

**预期：**会话与案例报告为 completed，sdk_check 退出码为 0；本次 SDK 检查两个回合、12 次 Step。`kind=synthetic_interface_only`、`driving.status=not_run` 是正常结果，因为本步没有启动驾驶场景。在 `agent.log` 检查 VAD_RESET/VAD_STEP/VAD_CLOSE。

输出目录必须不存在；再次运行请更新 `VAD_TEST_STAMP` 或目录名，不覆盖旧结果。

### 步骤 17：本地单场真实驾驶测试与结果核验

**目的：**运行“官方 Host 观测 → SDK → VAD 推理/PID → 控制 → CARLA”闭环。

```bash
export VAD_SINGLE_OUT="runs/vad-target-S1-0001-$VAD_TEST_STAMP"
python3 controller.py \
  --environment-image "$VAD_ENV_IMAGE" \
  --agent-image "$VAD_AGENT_IMAGE" \
  --case S1-0001 --sim-gpu "$VAD_SIM_GPU" --agent-gpu "$VAD_ALGO_GPU" \
  --agent-cpus 8 --agent-memory 20g \
  --startup-timeout 180 --step-timeout 30 --timeout 3600 \
  --view both --no-open-browser \
  --output "$VAD_SINGLE_OUT"
```

**预期运行过程：**再次完成 sdk_check，算法进程重启后进入 carla_case；出现本机预览地址，手动在同一机器打开该地址可查看行车与俯视图。Host 与 VAD 都由本地 Docker 启动；这不是连接远端赛事评分服务器。远程无桌面机器可先留存录像，不能在另一台电脑直接使用它的 `127.0.0.1` 地址。

正常结束应保存报告、算法/环境日志及开启视角的录像，并清理测试容器、网络。模型输出可能导致驾驶失败。需要中止时在 Controller 终端按 Ctrl+C，等待其保存和清理。

测试结束后，直接读取关键字段：

```bash
python3 - <<'PY'
import json, os
from pathlib import Path
root = Path(os.environ['VAD_SINGLE_OUT'])
session = json.loads((root / 'session.json').read_text())
print('会话状态:', session.get('status'))
for item in session['cases']:
    case = Path(item['output'])
    report = json.loads((case / 'report.json').read_text())
    print('案例:', item['case'])
    print('工作流:', report.get('status'))
    print('驾驶:', report.get('driving'))
    print('清理:', report.get('cleanup_ok'))
    print('实际镜像ID:', report.get('images'))
    print('结果目录:', case)
PY
```

| 报告或现象                                                  | 应如何记录                                          |
| ----------------------------------------------------------- | --------------------------------------------------- |
| `report.status=completed`、`driving.status=passed`      | 工作流完成且驾驶任务通过                            |
| `report.status=completed`、`driving.status=task_failed` | 测试链路正常执行，但驾驶任务失败，需要改进算法      |
| `agent_error`、`infrastructure_error`、超时、OOM        | 未完成有效驾驶评估，先定位算法/环境/资源问题        |
| `cleanup_ok=false`                                        | 清理异常，先处理再继续批量测试                      |
| 仅 sdk_check 中有 VAD_STEP                                  | 需核对真实 episode 的日志 |

本版 Host 会将正常返回的 task_failed 分类为工作流 completed，但必须单独看驾驶字段。与目标机实际 Controller/Host 版本不同时，以对应版本报告为准。

单场案例目录通常为 `$VAD_SINGLE_OUT/0001-S1-0001/`：

- `report.json`：实际镜像 ID、工作流、驾驶状态、清理状态。
- `sdk_check.log`、`agent.log`、`environment.log`：接口、算法与环境日志。
- `evaluation/case/summary.json`、`evaluator.log`、`simulator.log`：驾驶结论与场景、仿真过程。
- `evaluation/case/front.gif`、`topdown.gif`：本版 SDK 在对应视角有有效帧时导出的录像。
- `algorithm_output/`：算法写入 `/output` 的保留结果。

保存目标机配置、实际命令、镜像 ID、报告状态和录像路径，作为该版本的验证记录。

### 步骤 18：扩大场景覆盖、顺序与交互测试

**目的：**避免只在一个案例上验证。先用查询结果选择不同类别、地图、等级，逐个核对报告；不是所有类别的功能都已由当前 VAD 适配器实现。

从 S1-0001 起按官方目录顺序运行 3 场：

```bash
python3 controller.py \
  --environment-image "$VAD_ENV_IMAGE" --agent-image "$VAD_AGENT_IMAGE" \
  --case S1-0001 --mode sequence --max-cases 3 \
  --sim-gpu "$VAD_SIM_GPU" --agent-gpu "$VAD_ALGO_GPU" --agent-cpus 8 \
  --startup-timeout 180 --step-timeout 30 --timeout 3600 \
  --view both --no-open-browser \
  --output "runs/vad-sequence-$VAD_TEST_STAMP"
```

需要失败后继续收集其他案例证据时添加 `--continue-on-error`，它不会把失败改成通过。`--timeout` 为各案例 Host 执行预算，`--max-cases 3` 限制场数。

交互选场：

```bash
python3 controller.py \
  --environment-image "$VAD_ENV_IMAGE" --agent-image "$VAD_AGENT_IMAGE" \
  --case S1-0001 --mode interactive \
  --sim-gpu "$VAD_SIM_GPU" --agent-gpu "$VAD_ALGO_GPU" --agent-cpus 8 \
  --startup-timeout 180 --step-timeout 30 --timeout 3600 \
  --view both --no-open-browser \
  --output "runs/vad-interactive-$VAD_TEST_STAMP"
```

每场结束后按提示输入 `n` 下一场、具体场景 ID、`a` 自动顺序运行或 `q` 退出。全公开集评估可用 `--mode sequence --max-cases 0` 从指定起点一直运行到目录末尾；运行成本与日志/录像空间较大，是否全量测试按参赛计划和官方要求安排，全量测试要求以赛事说明为准。

**预期：**每场独立生成报告，算法跨回合状态正确清理；按类别统计实际驾驶结论。当前适配器的任务改道、寻找车位和 S9 靠边策略仍未实现。

### 步骤 19：有修改时重建算法镜像并回归

**目的：**保证提交的确实是测试过的代码。只在容器内修改、未写入构建过程的内容，不会自动进入下一次 `docker build`。

如果没有修改，可跳过本步；如果修改了适配源码、权重或依赖，在**具备完整构建材料的项目根目录**执行，例如生成新版本：

```bash
docker build --pull=false --network=none \
  -f algorithm/vad/Dockerfile -t myteam/vad:sdk-v2 .
export VAD_AGENT_IMAGE=myteam/vad:sdk-v2
export VAD_TEST_STAMP=$(date +%Y%m%d-%H%M%S)
```

本例 Dockerfile 依赖 `vad_base:v1`、本地离线 wheel、SDK、适配源码等。仅导入 sdk-v1 的测试机不一定具备这些材料；可以在开发机重建，再迁移新镜像测试。后续版本用自己的版本号，不覆盖已冻结的提交版本。

**预期：**新镜像构建成功、入口正确。对新镜像重做步骤 16—18，失败则继续修正。源码和参数有变动也应重新记录。

### 步骤 20：冻结最终候选与保存测试证据

**目的：**把“测试过的镜像”和“最终导出镜像”关联到同一个镜像 ID。

选定完成回归的 `$VAD_AGENT_IMAGE` 后执行。`submit-v1` 为示例发布标签；已有同名发布版本时应使用新版本号：

```bash
export VAD_SOURCE_ID=$(docker image inspect "$VAD_AGENT_IMAGE" --format '{{.Id}}')
export VAD_RELEASE_IMAGE=myteam/vad:submit-v1
export VAD_RELEASE_DIR="$PWD/release/vad-submit-v1"
mkdir -p "$VAD_RELEASE_DIR"
docker tag "$VAD_SOURCE_ID" "$VAD_RELEASE_IMAGE"
printf '%s\n' "$VAD_SOURCE_ID" > "$VAD_RELEASE_DIR/expected-image-id.txt"
printf '%s\n' "$VAD_RELEASE_IMAGE" > "$VAD_RELEASE_DIR/image-tag.txt"
docker image inspect "$VAD_RELEASE_IMAGE" > "$VAD_RELEASE_DIR/image-inspect.json"
docker image inspect "$VAD_ENV_IMAGE" > "$VAD_RELEASE_DIR/environment-inspect.json"
```

另存已完成自检和真实场景输出，例如本终端步骤 16、17 的结果：

```bash
cp -a "$VAD_CHECK_OUT" "$VAD_RELEASE_DIR/validation-sdk"
cp -a "$VAD_SINGLE_OUT" "$VAD_RELEASE_DIR/validation-S1-0001"
```

如做了多场回归，也归档对应报告、日志和录像。每当版本变动，确保这两个变量指向**新版本实际通过/完成的测试目录**，而不是旧版本目录。比较归档报告 `images.agent` 与 `expected-image-id.txt`；标签可以不同，ID 应一致。

**预期：**正式标签只是给同一个 ID 增加名称，不会安装、修改或重新训练模型。保留运行时入口、配置、权重和依赖，自动前台提供 SDK 服务，无需进入容器手动激活环境或额外启动命令。

### 步骤 21：最终镜像导出、生成完整性校验

**目的：**制作最终交付归档。只保存参赛算法镜像，不打包 Host 环境、开发容器。

在有足够空间、当前用户可写的发布目录执行。VAD 镜像归档可能超过 4 GiB，应使用支持大文件的文件系统，并按实际镜像大小预留空间。若将 `VAD_RELEASE_DIR` 设为其他盘，先确认目录存在且可写，不要直接写入无权限的磁盘根目录。

```bash
(
  set -e
  df -h "$VAD_RELEASE_DIR"
  test -w "$VAD_RELEASE_DIR"
  # 输出文件名应尚不存在；重复发布使用新的目录或版本号。
  test ! -e "$VAD_RELEASE_DIR/vad-submit-v1.tar"
  test ! -e "$VAD_RELEASE_DIR/vad-submit-v1.tar.sha256"
  docker save -o "$VAD_RELEASE_DIR/vad-submit-v1.tar" "$VAD_RELEASE_IMAGE"
  cd "$VAD_RELEASE_DIR"
  sha256sum vad-submit-v1.tar > vad-submit-v1.tar.sha256
  sha256sum -c vad-submit-v1.tar.sha256
  ls -lh vad-submit-v1.tar
)
```

**预期：**docker save 成功返回；生成 tar 与 sha256，校验结果为 `vad-submit-v1.tar: OK`。执行时如任何检查失败，先处理，不继续后续命令。SHA256 用于核对文件完整性；镜像 ID 用于核对导入后的镜像身份，二者不是同一个值。

除 tar 外建议自留：版本说明、镜像标签与 ID、环境版本、测试报告、代码版本、校验文件。这些是复现材料；平台是否要求上传每项，按提交页面实际规定，不将测试日志或整个 Open_Docker 误当作必交作品。

### 步骤 22：重新导入交付包并复测

**目的：**满足官方“导出后导入复测”的流程，验证最终交付文件。可在干净的目标机验证；在原机器导入相同镜像也无需删除现有开发镜像。

在最终 tar 所在目录执行；若换了机器，重新进入其 Open_Docker 并设置步骤 15 的环境/GPU 变量：

```bash
cd "$VAD_RELEASE_DIR"
sha256sum -c vad-submit-v1.tar.sha256
docker load -i vad-submit-v1.tar
docker image inspect myteam/vad:submit-v1 --format '{{.Id}}'
cat expected-image-id.txt
```

**预期：**校验成功，导入成功，镜像 ID 与 `expected-image-id.txt` 完全一致。随后回到目标机项目根目录：

```bash
cd ~/Open_Docker  # 替换为目标机实际项目目录
export VAD_AGENT_IMAGE=myteam/vad:submit-v1
export VAD_TEST_STAMP=$(date +%Y%m%d-%H%M%S)
python3 controller.py \
  --environment-image "$VAD_ENV_IMAGE" --agent-image "$VAD_AGENT_IMAGE" \
  --case S1-0001 --agent-gpu "$VAD_ALGO_GPU" --agent-cpus 8 \
  --startup-timeout 180 --step-timeout 30 --check-only --no-open-browser \
  --output "runs/vad-submit-reload-check-$VAD_TEST_STAMP"

python3 controller.py \
  --environment-image "$VAD_ENV_IMAGE" --agent-image "$VAD_AGENT_IMAGE" \
  --case S1-0001 --sim-gpu "$VAD_SIM_GPU" --agent-gpu "$VAD_ALGO_GPU" \
  --agent-cpus 8 --agent-memory 20g \
  --startup-timeout 180 --step-timeout 30 --timeout 3600 \
  --view both --no-open-browser \
  --output "runs/vad-submit-reload-S1-0001-$VAD_TEST_STAMP"
```

两条测试命令分开判断：第一条自检通过后，再运行第二条。按步骤 17 核对第二条的报告、真实 episode 推理、控制与录像，并保留记录。需要的代表性场景回归也应使用这个最终镜像。

**预期：**最终 tar 导入的镜像能自动启动，接口自检通过，真实场景可执行，驾驶结果与最后一次回归相符。若导入复测失败，不能仅凭导出前成功就提交；先修正并重新冻结、导出和复测。

### 步骤 23：按赛事入口提交并保存回执

**目的：**将已复测的最终算法作品交付平台，并建立“提交版本—镜像 ID—本地测试”对应关系。

1. 打开官网[参赛指南](https://ivfc.caa.org.cn/cs/cszn.htm)，从导航点击[进入比赛](https://ivfc.caa.org.cn/bsdl.jsp?urltype=tree.TreeTempUrl&wbtreeid=1053)，使用参赛账号登录。核对的是自己的队伍和对应赛项。
2. 阅读登录后页面的当期交付说明，确认接受归档上传还是镜像仓库交付、文件大小限制、版本命名和附件要求。上传字段、仓库地址和 `docker push` 命令以登录后的提交说明为准。
3. 若页面接受 Docker 归档，选择步骤 21 并在步骤 22 复测过的 `vad-submit-v1.tar`；按页面要求填写镜像标签 `myteam/vad:submit-v1`、版本说明等，并附其实际要求的材料。若要求仓库交付，严格使用平台给出的仓库、认证和标签规则；不要把 tar 当成镜像推送，也不要猜测上传地址。
4. 提交前核对文件名、大小、SHA256、镜像 ID 和所选赛项；确认是最终算法镜像，不是 `vad_base:v1`、环境镜像或源码压缩包。
5. 完成页面的上传及最终提交动作。保存提交编号、时间、文件/镜像版本和平台回执；若平台有排队、镜像校验、评分状态，再记录其最终反馈。
6. 如果平台反馈需修改，生成新版本，重新走步骤 19—22 后再按平台规则更新提交，避免更换同一标签内容却继续引用旧测试结果。

**预期：**平台生成可保存的提交记录或回执，并与本地发布包对应。记录页面实际要求的字段和平台反馈。

建议自行保存一份提交记录，至少包括：

| 项目                 | 记录内容                                 |
| -------------------- | ---------------------------------------- |
| 队伍、赛项、发布版本 | 实际队伍和赛项；例如 submit-v1           |
| 算法镜像标签与 ID    | image-tag.txt、expected-image-id.txt     |
| 交付归档及 SHA256    | tar 文件名、字节数、完整 SHA256          |
| 本地验证             | 自检与代表场景目录、驾驶状态、目标机配置 |
| 平台反馈             | 提交编号、时间、回执、校验与评分状态     |

