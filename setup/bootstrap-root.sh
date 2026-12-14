#!/usr/bin/env bash
# IVFC 2026 比赛环境系统级安装脚本
# 请在 GNOME 终端中运行：bash bootstrap-root.sh
set -euo pipefail

USER_NAME="${SUDO_USER:-husky}"

echo "==> 更新软件源"
sudo apt update

echo "==> 安装 Docker Engine 与基础依赖"
sudo apt install -y docker.io curl ca-certificates gnupg

echo "==> 添加 NVIDIA Container Toolkit 软件源"
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey \
  | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -fsSL https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list \
  | sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' \
  | sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list >/dev/null
sudo apt update

echo "==> 安装 NVIDIA Container Toolkit"
sudo apt install -y nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker

echo "==> 配置 Docker：允许 husky 直接访问 daemon socket"
sudo mkdir -p /etc/systemd/system/docker.service.d
sudo tee /etc/systemd/system/docker.service.d/10-ivfc.conf >/dev/null <<'EOF'
[Service]
ExecStart=
ExecStart=/usr/sbin/dockerd --group=husky $DOCKER_OPTS
EOF

echo "==> 启动 Docker"
sudo systemctl daemon-reload
sudo systemctl enable --now docker
sudo systemctl restart docker

echo "==> 验证"
docker version
nvidia-ctk --version
sudo nvidia-ctk runtime configure --runtime=docker --dry-run

echo "完成。可在 OpenCode 会话中继续拉取镜像、构建与测试。"
