# CARLA VAD 官方算法范本镜像 `vad_toturial_v1103` 只读参考整理

> **信息边界（先读这段）**
>
> - 目标镜像：`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc:vad_toturial_v1103`
> - **拉取结果：失败（权限 / 认证）。原因是 registry 要求登录且本机没有任何可用凭据。**
> - 因此**镜像内部信息一律记为 `null`**：没有做 `docker image inspect`，没有 `docker create` / `docker cp`，没有 `docker run`，没有运行评测。所有"镜像里是什么"的结论均未推测、未伪造、未用其它 tag 替代。
> - 本文不启动 / 停止任何仿真或容器，不碰任何现有进程（含 PID 738788），不修改官方 SDK / env 镜像 / 评分代码。
> - 文中"本机已有资料"部分来自本机既存文档，**只是待核对线索，不是镜像事实**，已逐条标注来源路径。
> - 整理时间：2026-12-03 21:48 CST。原始拉取日志保留在 `docs/.vad_pull.log`。

---

## 1. 拉取记录

| 项目 | 内容 |
| --- | --- |
| 镜像完整 tag | `ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc:vad_toturial_v1103` |
| 拉取命令（原样执行） | `docker pull ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc:vad_toturial_v1103` |
| 执行目录 / 时间 | `/home/husky/IdeaProjects/ivfc2026` / 2026-12-03 21:48 CST |
| 是否成功 | **否**（pull access denied） |
| 退出码 | `1` |
| 镜像 ID | `null`（拉取失败，无 ID） |
| 镜像大小 | `null`（拉取失败，无大小） |
| Docker 版本 / 平台 | `26.1.5+dfsg1` / `linux` / `x86_64` |

完整错误原文（来自 `docs/.vad_pull.log`）：

```
Error response from daemon: pull access denied for ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc, repository does not exist or may require 'docker login': denied: requested access to the resource is denied
PULL_EXIT=1
```

辅助诊断（均为只读探测，未尝试绕过访问控制）：

| 探测 | 结果 |
| --- | --- |
| 匿名访问 `https://ivfc-registry.cn-beijing.cr.aliyuncs.com/v2/ivfc/ivfc/tags/list` | `HTTP 401`（registry 需要认证） |
| `~/.docker/config.json` | 不存在（无任何已保存的 registry 登录态） |
| 环境变量中的 registry 凭据 | 无（只有无关的通用 `USERNAME` 变量） |
| 本机 `configure-mirror.sh` 配置的加速器 | `https://docker.m.daocloud.io`，仅针对 Docker Hub，与本次 aliyuncs registry 无关，未使用 |

补充事实（**不是目标镜像，未用作替代**）：本机 `docker images` 中存在同仓库的另一 tag
`ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc:environment-public-v20261027`（ID `1c54ec8042a1`，30.6GB）。
它是**不同 tag**，且本机文档中的环境镜像用的是 `environment-public-v20261026` / `v20261027`；
没有任何本机资料提到 `vad_toturial_v1103`。故不把它当作目标镜像检查，也不从中推断范本内容。
另外，任务要求对照的 `myteam/model:automot-agent-port` 在本机 `docker image inspect` 返回
`No such image`（本机只有 `myteam/model:v1`、`framework-v1..v9`、`remote-v1..v4` 等 tag）。

> 说明：tag 中的 `toturial` 拼写按任务原文照抄，未自行改成 `tutorial`。

---

## 2. 镜像内目录结构（关键路径）

| 路径类别 | 镜像内实际情况 |
| --- | --- |
| 入口 agent 文件 | `null` |
| SDK 位置 | `null` |
| 模型 / 权重目录 | `null` |
| 依赖配置（requirements / pyproject 等） | `null` |
| 关键目录树 | `null` |

原因：第 1 节的拉取失败，镜像不在本机，任何路径检查都无从进行。
下面只是**拿到权限后才执行的只读清单**（本次未执行）：

```bash
# 拉取成功后才做，全部只读
docker image inspect ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc:vad_toturial_v1103 \
  --format '{{json .Config}}'
CID=$(docker create ivfc-registry.cn-beijing.cr.aliyuncs.com/ivfc/ivfc:vad_toturial_v1103)
docker cp "$CID:/app" /home/husky/IdeaProjects/ivfc2026/docs/_vad_readonly_app   # 仅只读拷贝
docker rm "$CID"                                                              # 仅删除本次 create 的空壳容器
```

---

## 3. 入口与协议

### 3.1 来自目标镜像的事实

| 项目 | 镜像内事实 |
| --- | --- |
| 启动方式 / Entrypoint / Cmd | `null` |
| 算法入口文件名与类 | `null` |
| Reset / Step / Close 是否存在 | `null` |
| Reset / Step 字段 | `null` |
| 控制输出字段（是否五字段） | `null` |
| 其它协议细节 | `null` |

### 3.2 本机已有资料（**非镜像来源**，仅作待核对线索）

以下内容摘自本机文档，**不能当作 `vad_toturial_v1103` 的事实**，仅供后续拿到镜像后逐条比对：

- IVFC agent 框架：入口为可无参数构造的 `Agent` 类，实现 `reset(request)` / `run_step(request)` / `close()`；
  顺序固定 `Reset → 多次 Step → Close`，同一服务进程支持连续多回合；gRPC 服务名 `competition.v2.Agent`，
  RPC 路径 `/competition.v2.Agent/Reset`、`/Step`、`/Close`；消息为"4 字节大端 JSON 头长度 + UTF-8 JSON 头 + NumPy 连续二进制数组"，单消息上限 256 MiB，由 SDK 封装/解码。
  —— 来源：`docs/AGENT_HANDOFF_CONNECTION.md`（第 30–33 行）、`docs/参赛者手册v2.0.zh-CN.md`。
- 控制输出为五字段：`throttle ∈ [0,1]`、`brake ∈ [0,1]`、`steer ∈ [-1,1]`、`reverse`（bool）、`hand_brake`（bool），由 SDK `validate_control` 校验。
  —— 来源：`docs/AGENT_HANDOFF_CONNECTION.md`（第 51–53 行）、`docs/参赛者手册v2.0.zh-CN.md`。
- AutoMoT 官方 release agent（**另一个项目**，不是本目标镜像）：通过模块级 `get_entry_point()` 返回类名
  `'MOTAgent'`，评测器 `getattr` 实例化；输出用 PID 转成 `carla.VehicleControl(steer, throttle, brake)`。
  —— 来源：`docs/AUTOMOT_OFFICIAL_AGENT_README.md`（第 11–36 行、第 103–107 行）。

---

## 4. 依赖与 Python 版本

| 项目 | 镜像内事实 |
| --- | --- |
| Python 版本 | `null` |
| torch / transformers / carla 等关键库及版本 | `null` |
| requirements / conda env / pyproject 文件路径与内容 | `null` |
| 系统依赖（CUDA、驱动、opencv 等） | `null` |

原因同第 1、2 节：拉取失败，无法读取镜像内任何文件。

---

## 5. 与 `myteam/model:automot-agent-port` / IVFC agent 框架的异同

**镜像侧可确认的相同点：`null`。**
**镜像侧可确认的不同点：`null`。**

| 对照项 | 目标镜像事实 | 本机侧事实（非镜像来源） | 异同结论 |
| --- | --- | --- | --- |
| 入口类 / 注册方式 | `null` | IVFC：无参 `Agent` 类 + `reset/run_step/close`；AutoMoT release：`get_entry_point() -> 'MOTAgent'` | `null` |
| 协议传输 | `null` | IVFC：gRPC `competition.v2.Agent`，4 字节长度头 + JSON + NumPy | `null` |
| 控制输出 | `null` | IVFC：五字段 throttle/brake/steer/reverse/hand_brake；AutoMoT：`carla.VehicleControl` | `null` |
| Reset 字段 | `null` | IVFC：`api_version` / `sensor_profile` / `sensor_configuration_id` / `simulation_dt=0.05` 等 | `null` |
| 传感器与时间步 | `null` | IVFC：20 Hz，`simulation_dt=0.05`，Step 墙钟超时 30 s | `null` |
| Python / 关键库版本 | `null` | 本机未从目标镜像获得任何证据 | `null` |
| `myteam/model:automot-agent-port` 镜像本身 | `null` | 本机不存在该 tag（`No such image`） | `null` |

> 上述"异同结论"全部为 `null` 是正确结果：任务要求"只写能从镜像里确认的"，而镜像未能拉取。
> 任何基于本机框架的推断都会是猜测，故不填写。

---

## 6. README / LICENSE / 示例说明摘录

| 来源路径 | 摘录 |
| --- | --- |
| 镜像内 README | `null`（无法读取） |
| 镜像内 LICENSE | `null`（无法读取） |
| 镜像内示例说明 / 教程 | `null`（无法读取） |

任务提到的"官方算法范本"说明文件是否存在于镜像内，同样为 `null`。

---

## 7. 拿到拉取权限后的只读复核步骤（本次未执行）

1. 由有权限的账号对 registry 执行 `docker login ivfc-registry.cn-beijing.cr.aliyuncs.com`，再重跑第 1 节的 `docker pull`。
2. 记录成功后的 Image ID 与 Size，填入第 1 节表。
3. `docker image inspect` 取 Entrypoint / Cmd / Env / WorkingDir / User / Architecture / Os。
4. `docker create` + `docker cp` 只读导出关键目录，定位入口 agent、SDK、模型/权重、requirements。
5. 只读 `cat` 入口文件前 100–200 行，确认 Reset / Step / Close 与控制输出格式。
6. 逐条回填本文所有 `null`，并把第 3.2 / 5 节的"本机线索"改成有来源的镜像事实对比。
7. 摘录镜像内 README / LICENSE / 示例要点并标注镜像内绝对路径。

全程仍不启动评测、不启动长期容器、不修改官方 SDK / env / 评分代码。

---

## 8. 本机来源路径清单

| 路径 | 用途 |
| --- | --- |
| `docs/.vad_pull.log` | 本次 `docker pull` 原始输出与退出码 |
| `docs/AGENT_HANDOFF_CONNECTION.md` | IVFC agent 框架 Reset/Step/Close、gRPC、五字段控制（非镜像来源） |
| `docs/参赛者手册v2.0.zh-CN.md` | 官方协议主文档（非镜像来源） |
| `docs/AUTOMOT_OFFICIAL_AGENT_README.md` | AutoMoT release agent 架构（非镜像来源，另一项目） |
| `configure-mirror.sh` | 本机 Docker Hub 加速器配置，与本次 registry 无关 |
| `docs/比赛docker准备教程/README.md` | 本机使用 `environment-public-v20261027` 的环境镜像记录（另一 tag） |

---

## 9. 约束遵守情况

- 未启动 / 停止任何仿真或容器；只执行了 `docker pull`（失败）、`docker version`、`docker info`、`docker images`、`docker image inspect`（对不存在的本地 tag，只读查询）、只读 HTTP 探测、读写本文档与日志文件。
- 未触碰 PID 738788 或其它现有进程。
- 未修改官方 SDK / env 镜像 / 评分代码。
- 缺失信息全部写 `null`，无推测、无伪造、无跨 tag 替代。
