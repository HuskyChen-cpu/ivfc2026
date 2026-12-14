#!/usr/bin/env bash
# 下载官方 AutoMoT 单文件权重到授权目录（不构建镜像、不启动评测）。
# 说明：不要用 model-*.safetensors 分片——分片索引共 8.88GB 且无 bev_encoder.* 权重；
#       单文件 model.safetensors 为 13.44GB，含 1146 个 bev_encoder.* 张量（已用 Range 头部核实）。
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
DEST="$ROOT/Open_Docker/weights/automot"
MIRROR="${HF_ENDPOINT:-https://hf-mirror.com}"
MODEL="Oscar-Huang/AutoMoT"
FILE="model.safetensors"
EXPECTED_BYTES=13441415278

mkdir -p "$DEST"
if [ ! -f "$DEST/config.json" ] || [ ! -f "$DEST/tokenizer.json" ]; then
  echo "ERROR: 请先下载 config.json / tokenizer.json（小文件），见 AGENT_OFFICIAL_TEMPLATE_ADAPTATION.md" >&2
  exit 2
fi

FREE_GB="$(df -Bg "$ROOT" | awk 'NR==2{gsub(/G/,"",$4); print $4}')"
if [ "${FREE_GB:-0}" -lt 20 ]; then
  echo "ERROR: 可用空间 ${FREE_GB}GB < 20GB，请先清理授权目录内空间" >&2
  exit 3
fi
echo "下载目标: $DEST/$FILE （期望 ${EXPECTED_BYTES} 字节，可用 ${FREE_GB}GB）"

# -C - 支持断点续传；失败可重复执行本脚本
curl -L --retry 5 --retry-all-errors -C - \
  -o "$DEST/$FILE" "$MIRROR/$MODEL/resolve/main/$FILE"

ACTUAL_BYTES="$(stat -c %s "$DEST/$FILE")"
echo "实际大小: $ACTUAL_BYTES"
if [ "$ACTUAL_BYTES" -ne "$EXPECTED_BYTES" ]; then
  echo "ERROR: 大小不符，请重新运行本脚本续传/重下；未构建、未伪造" >&2
  exit 4
fi

python3 - "$DEST/$FILE" <<'PY'
import json, struct, sys
b = open(sys.argv[1], 'rb').read(400000)
n = struct.unpack('<Q', b[:8])[0]
if len(b) < 8 + n:
    raise SystemExit('ERROR: 头部不完整')
d = json.loads(b[8:8+n].decode('utf-8'))
bev = [k for k in d if k.startswith('bev_encoder.')]
print('tensors=%d bev_encoder=%d' % (len(d)-1, len(bev)))
if len(bev) < 1000:
    raise SystemExit('ERROR: BEV encoder 权重数量异常')
PY

echo "OK: 权重完整。下一步：python3 Open_Docker/tools/check_official_weights.py"
