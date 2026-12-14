# 安装 / 引导 / systemd 单元

这些文件原先散落在仓库根目录，现统一放到 `setup/`，保持根目录干净。

| 文件 | 作用 |
| --- | --- |
| `bootstrap-root.sh` | 系统级安装：Docker + NVIDIA Container Toolkit + 用户组 |
| `configure-mirror.sh` | Docker Hub / pip 国内镜像加速 |
| `setup-ubuntu-server.sh` | Ubuntu 工作站依赖安装 |
| `setup-conda-server.sh` | conda / Python 环境初始化 |
| `setup-workspace-only.sh` | 只初始化工作区（不重装系统依赖） |
| `run-detached.sh` | 以 systemd 用户服务运行长任务，关闭终端不受影响 |
| `environment.yml` | `ivfc2026` conda 环境 |
| `systemd/` | 场景测试/长任务 systemd 用户单元副本 |

常用：

```bash
cd /home/husky/IdeaProjects/ivfc2026
bash setup/bootstrap-root.sh
bash setup/configure-mirror.sh

# 长任务
./setup/run-detached.sh ivfc-check python3 Open_Docker/controller.py \
  --agent-image myteam/model:remote-v4-egohull --agent-gpu none --check-only --view none

systemctl --user status ivfc-check
```

注意：

- `bootstrap-root.sh` / `setup-ubuntu-server.sh` 需要 sudo，会改系统级 Docker/NVIDIA 配置。
- `systemd/` 里的单元是副本；实际安装到 `~/.config/systemd/user/` 后执行
  `systemctl --user daemon-reload`。
