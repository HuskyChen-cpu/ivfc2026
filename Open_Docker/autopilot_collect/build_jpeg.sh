#!/usr/bin/env bash
# 构建「压缩但合规」采集镜像（方案 C：原生分辨率 JPEG + 原始数组）。
# 新 tag，不覆盖任何现有镜像。
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
TAG=${TAG:-autocar-environment:autopilot-jpeg-v1}
cd "$ROOT"
docker build --network=host -f autopilot_collect/Dockerfile.jpeg -t "$TAG" .
echo "=== 镜像 ==="
docker image inspect "$TAG" --format 'ID={{.Id}} Size={{.Size}}'
