#!/usr/bin/env bash
# 构建 Autopilot「完整输入范式」测试镜像（新 tag，不覆盖任何既有镜像）。
# 只构建镜像，不启动任何仿真、不连工作站。
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$HERE/.."   # Open_Docker（与 .dockerignore、sdk/、controller.py 同级）

TAG=${TAG:-autocar-environment:autopilot-full-v1}

if [[ ! -f autopilot_collect/remote_agent.py ]]; then
  echo "ERROR: 缺少 autopilot_collect/remote_agent.py；请先放置完整替换版补丁文件。" >&2
  exit 1
fi
if [[ ! -f autopilot_collect/Dockerfile.full ]]; then
  echo "ERROR: 缺少 autopilot_collect/Dockerfile.full。" >&2
  exit 1
fi

docker image inspect competition-environment:public-v1 >/dev/null 2>&1 || {
  echo "ERROR: 本机没有官方镜像 competition-environment:public-v1。" >&2
  exit 1
}

echo "构建 $TAG（上下文：$PWD，网络：host，Dockerfile：autopilot_collect/Dockerfile.full）..."
docker build --network=host -f autopilot_collect/Dockerfile.full -t "$TAG" .

ID="$(docker image inspect "$TAG" --format '{{.Id}}')"
BYTES="$(docker image inspect "$TAG" --format '{{.Size}}')"
awk -v id="$ID" -v b="$BYTES" 'BEGIN { printf "Image ID: %s\nImage size: %.2f GiB (%d bytes)\n", id, b/1024/1024/1024, b }'
echo "完成。只新增 tag $TAG；官方镜像和 autopilot-collect-v1 均未被修改。"
echo "下一步（手动）：bash autopilot_collect/collect_full.sh；本脚本不会自动运行仿真。"
