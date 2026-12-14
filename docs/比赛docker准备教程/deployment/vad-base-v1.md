# VAD 基础镜像说明

本文说明配套 `vad_base:v1` 的内容及用途。基础镜像包含 VAD 模型环境；接入比赛 SDK 后，应另行构建能够自动启动 SDK 服务的算法镜像。

## 获取与检查

本文件夹不包含基础镜像归档，需向镜像提供方获取，或按 README 准备对应的 VAD 环境。持有 Docker 镜像归档时，在宿主机执行（将占位路径替换为实际文件）：

```bash
docker load -i /基础镜像归档所在目录/vad_base_v1.tar
docker image inspect vad_base:v1 \
  --format 'ID={{.Id}} 系统={{.Os}} 架构={{.Architecture}} 入口={{json .Config.Entrypoint}}'
```

本例为 `linux/amd64`。归档内标签不同时，将实际导入镜像标记为 `vad_base:v1`，或同步调整 Dockerfile 的 `FROM`。文件路径、Docker 数据目录和开发容器名称由各机器自行决定。

## 镜像内部约定

| 内容 | 位置或版本 |
| --- | --- |
| VAD 代码 | `/root/Bench2DriveZoo` |
| Python | `/root/miniconda3/envs/b2d_zoo/bin/python`，Python 3.8.20 |
| 配置 | `/root/Bench2DriveZoo/adzoo/vad/configs/VAD/VAD_base_e2e_b2d.py` |
| 权重 | `/root/Bench2DriveZoo/ckpts/vad_b2d_base.pth` |
| 原 Agent | `/root/Bench2DriveZoo/team_code/vad_b2d_agent.py` |
| PyTorch / CUDA | 2.4.0+cu118 / 11.8 |
| 原始 NumPy / grpcio | 1.20.0 / 1.70.0 |

原 Agent 导入 `carla`，继承 leaderboard 的 `AutonomousAgent`；B2D 配置使用 `B2D_VAD_Dataset`。这些文件用于确认是 CARLA / Bench2Drive 版本，而非仅有 nuScenes 配置的环境。使用不同基础镜像时，应重新核对路径、依赖、模型配置、权重及编译算子。

本例通过比赛 SDK 接收观测并返回控制字典，无需直接导入原 CARLA / leaderboard Agent。不要仅因原 Agent 导入失败，就在算法容器中安装完整仿真环境。

## 从基础镜像到参赛算法镜像

- 原基础镜像默认入口为 NVIDIA entrypoint 和 Bash，不能直接当作比赛 SDK 服务运行。
- 配套 Dockerfile 从 `vad_base:v1` 构建，安装 NumPy 1.23.5、同步定制 mmcv 依赖声明并检查 SDK 约束；详见[兼容性实验报告](compat/兼容性验证结论.md)。
- SDK 复制到 `/opt/ivfc/sdk/`，适配代码复制到 `/opt/ivfc/algorithm/vad/`，入口使用 VAD 环境的 Python 启动 `sdk.server`。
- 开发容器中的安装和 `docker cp` 不会自动修改基础镜像；最终改动应写入项目构建材料并重新构建。

完整的开发容器创建、依赖适配、源码检查和构建命令见[参赛教程第 3、4 节](VAD算法接入与参赛教程.md)。已有完整算法镜像、只需在另一台电脑测试时，直接按[目标机复现步骤](VAD-SDK接入逐步记录.md#vad-followup)导入和验证。

## 验证范围

配套记录包含模型构建、严格权重加载、真实 forward 和两个回合 / 12 次 Step 的 SDK 合成接口检查。参考自检结果见[摘要](records/步骤14-Controller自检/summary.json)。其他机器应对实际使用的镜像重新执行接口自检和真实场景测试，保存自己的镜像 ID 与结果。

当前适配器包含名义路线跟踪；任务改道、寻找停车位和定位故障时的安全靠边仍需补充。驾驶结果以实际场景报告为准。
