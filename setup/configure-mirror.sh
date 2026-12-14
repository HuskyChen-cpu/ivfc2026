#!/usr/bin/env bash
# 配置 Docker Hub 国内镜像加速器（Docker Hub 直连不可达时使用）
set -euo pipefail
MIRROR="https://docker.m.daocloud.io"

if grep -q '"registry-mirrors"' /etc/docker/daemon.json 2>/dev/null; then
  echo "registry-mirrors 已存在，跳过配置"
else
  python3 - <<'PY'
import json
p = '/etc/docker/daemon.json'
cfg = json.load(open(p))
cfg['registry-mirrors'] = ['https://docker.m.daocloud.io']
with open(p, 'w') as f:
    json.dump(cfg, f, indent=4)
PY
fi
systemctl restart docker
docker info --format '{{json .RegistryConfig.Mirrors}}'
