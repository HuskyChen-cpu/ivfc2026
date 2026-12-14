#!/usr/bin/env bash
# 把本地流式提取的 6ch BEV 特征 + 索引 JSONL 传到工作站授权目录（不打包大 zip）。
# 只写 /home/root1/桌面/autocar/Open_Docker/ 下；不动其他数据。
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
SSH_TARGET="${IVFC_WORKSTATION_SSH:-root1@192.168.50.2}"
WS_ROOT='/home/root1/桌面/autocar/Open_Docker'
# 数据盘（独立 378G，避免根盘切片）；训练代码/配置仍在 WS_ROOT，数据在此盘
DATA_ROOT="${IVFC_DATA_ROOT:-/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets}"
RUN_DIR="${RUN_DIR:-$(ls -td "$HERE/runs"/high-quality-* 2>/dev/null | head -1)}"
DRY_RUN="${DRY_RUN:-0}"

[[ -n "$RUN_DIR" && -d "$RUN_DIR" ]] || { echo "ERROR: 找不到采集目录 $RUN_DIR" >&2; exit 2; }
FEAT_ROOT="$RUN_DIR/features"
[[ -d "$FEAT_ROOT" ]] || { echo "ERROR: 找不到特征目录 $FEAT_ROOT" >&2; exit 2; }
PT_COUNT=$(find "$FEAT_ROOT" -name '*.pt' | wc -l)
echo "run_dir=$RUN_DIR feature_dir=$FEAT_ROOT .pt=$PT_COUNT"

# 合并各 case 的 index.jsonl 为 r6 训练数据（绝对路径指向工作站目标目录）
MERGED="$HERE/runs/r6_features_index.jsonl"
: > "$MERGED"
for idx in "$FEAT_ROOT"/*/index.jsonl; do
  [[ -f "$idx" ]] || continue
  case_dir="$(basename "$(dirname "$idx")")"
  while IFS= read -r line; do
    [[ -z "$line" ]] && continue
    feat="$(python3 -c "import json,sys;print(json.loads(sys.argv[1]).get('feature',''))" "$line" 2>/dev/null || true)"
    if [[ -n "$feat" ]]; then
      abs="$DATA_ROOT/precomputed/high_quality/$case_dir/$feat"
      python3 -c "
import json,sys
d=json.loads(sys.argv[1]); d['bev_feature']=sys.argv[2]
print(json.dumps(d,ensure_ascii=False))
" "$line" "$abs" >> "$MERGED"
    fi
  done < "$idx"
done
N=$(wc -l < "$MERGED")
echo "merged index: $N rows -> $MERGED"
if (( PT_COUNT == 0 || N == 0 )); then echo "ERROR: 无特征或无索引" >&2; exit 2; fi

if [[ "$DRY_RUN" == 1 ]]; then
  echo "[DRY-RUN] 将 rsync $FEAT_ROOT -> $SSH_TARGET:$DATA_ROOT/precomputed/high_quality/"
  echo "[DRY-RUN] 将 rsync $MERGED -> $SSH_TARGET:$WS_ROOT/sft_data/r6_features_index.jsonl"
  exit 0
fi

ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "mkdir -p '$DATA_ROOT/precomputed/high_quality' '$WS_ROOT/sft_data'" || exit 3
rsync -avz "$FEAT_ROOT/" "$SSH_TARGET:$DATA_ROOT/precomputed/high_quality/" || exit 3
rsync -avz "$MERGED" "$SSH_TARGET:$WS_ROOT/sft_data/r6_features_index.jsonl" || exit 3
echo "=== 工作站校验 ==="
ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "cd '$WS_ROOT/sft_data' && python3 -c \"
import json,os
rows=[json.loads(l) for l in open('r6_features_index.jsonl')]
print('rows',len(rows),'resolvable',sum(1 for r in rows if os.path.isfile(r['bev_feature'])))
\""
echo "传输完成"
