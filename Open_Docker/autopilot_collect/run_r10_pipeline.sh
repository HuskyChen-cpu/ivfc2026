#!/usr/bin/env bash
# 采集 run -> 清洗 SFT -> 传工作站 -> 启动 r10 训练（可重复执行，失败即停）。
# 用法：RUN_DIR=.../runs/high-quality-2026... bash autopilot_collect/run_r10_pipeline.sh
set -euo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
cd "$ROOT"

RUN_DIR="${RUN_DIR:-${1:-}}"
[[ -n "$RUN_DIR" && -d "$RUN_DIR" ]] || { echo "ERROR: RUN_DIR 不存在: ${RUN_DIR:-<empty>}" >&2; exit 2; }
DATASET="${DATASET:-r10}"
WS='/home/root1/桌面/autocar/Open_Docker'
DATA_ROOT='/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets'
SSH_TARGET="${IVFC_WORKSTATION_SSH:-root1@192.168.50.2}"
PY="${PYTHON:-python3}"
LOG="$ROOT/autopilot_collect/${DATASET}_pipeline.log"

exec > >(tee -a "$LOG") 2>&1
echo "===== $(date '+%F %T') $DATASET pipeline: $RUN_DIR ====="

# 1) 新 run 的 SFT（只取 passed）
"$PY" tools/build_r6_sft_from_high_quality.py \
  --runs-root "$RUN_DIR" --out "data/sft/${DATASET}_new.jsonl" --passed-only

# 2) 合并 r8 干净数据 + 新数据，严格 passed + speed>=0.5（S6 停车帧例外）
"$PY" tools/filter_passed_moving.py \
  --runs-root autopilot_collect/runs \
  --input data/sft/r8_34cases_clean.jsonl \
  --input "data/sft/${DATASET}_new.jsonl" \
  --output "data/sft/${DATASET}_clean.jsonl"

ROWS=$("$PY" - "data/sft/${DATASET}_clean.jsonl" <<'PY'
import json,sys
rows=[json.loads(l) for l in open(sys.argv[1]) if l.strip()]
print(len(rows))
PY
)
echo "clean rows=$ROWS"
(( ROWS >= 300 )) || { echo "ERROR: clean rows 太少 ($ROWS)" >&2; exit 3; }

# 3) 传特征和 jsonl 到工作站
ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" \
  "mkdir -p '$DATA_ROOT/precomputed/high_quality' '$WS/sft_data'" 
rsync -az "$RUN_DIR/features/" "$SSH_TARGET:$DATA_ROOT/precomputed/high_quality/"
rsync -az "data/sft/${DATASET}_clean.jsonl" "$SSH_TARGET:$WS/sft_data/"

# 4) 校验路径 + 选 val_cases（优先转弯/停车）
VAL_CASES=$("$PY" - "data/sft/${DATASET}_clean.jsonl" <<'PY'
import json,sys
ids={json.loads(l).get('case_id') for l in open(sys.argv[1]) if l.strip()}
want=[c for c in ('S2-0143','S2-0024','S6-0001','S2-0035') if c in ids][:3]
print(','.join(want) if want else '')
PY
)
[[ -n "$VAL_CASES" ]] || { echo "ERROR: 没有可用 val_cases" >&2; exit 4; }
echo "val_cases=$VAL_CASES"
ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "python3 - '$WS/sft_data/${DATASET}_clean.jsonl'" <<'PY'
import json, os, sys
path=sys.argv[1]
rows=[json.loads(l) for l in open(path) if l.strip()]
missing=[r for r in rows if not os.path.isfile(r.get('bev_feature',''))]
print('remote rows=%d missing_features=%d' % (len(rows), len(missing)))
if missing:
    print('first missing:', missing[0].get('bev_feature'))
    raise SystemExit(5)
PY

# 5) 生成 r10 配置（以工作站 r9 配置为模板）
REMOTE_CFG="$WS/third_party/AutoMoT-release/train/configs/ivfc_sft_${DATASET}.yaml"
ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" \
  "test -f '$WS/third_party/AutoMoT-release/train/configs/ivfc_sft_r9.yaml' && \
   cp '$WS/third_party/AutoMoT-release/train/configs/ivfc_sft_r9.yaml' '$REMOTE_CFG' && \
   sed -i 's|^data_jsonl:.*|data_jsonl: $WS/sft_data/${DATASET}_clean.jsonl|' '$REMOTE_CFG' && \
   sed -i 's|^output_dir:.*|output_dir: $WS/sft_out_${DATASET}|' '$REMOTE_CFG' && \
   sed -i 's|^init_lora:.*|init_lora: $WS/sft_out_r9/final|' '$REMOTE_CFG' && \
   sed -i 's|^val_cases:.*|val_cases: $VAL_CASES|' '$REMOTE_CFG'"

# 6) 启动训练（r9 已结束，GPU 空闲）
ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "
  WS='$WS'
  if [ -f \"\$WS/sft_train_${DATASET}.pid\" ] && kill -0 \$(cat \"\$WS/sft_train_${DATASET}.pid\") 2>/dev/null; then
    echo 'training already running'; exit 0
  fi
  cd \"\$WS/third_party/AutoMoT-release\"
  HF_HOME=\"\$WS/hf_cache\" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false \\
  PYTHONPATH=\"\$WS/carla_stub:\$PYTHONPATH\" \\
  nohup setsid /home/root1/anaconda3/envs/ivfc-light/bin/python -u train/ivfc_sft.py \
    --config '$REMOTE_CFG' >> \"\$WS/sft_train_${DATASET}.log\" 2>&1 < /dev/null &
  echo \$! > \"\$WS/sft_train_${DATASET}.pid\"
  echo \"started pid=\$(cat \"\$WS/sft_train_${DATASET}.pid\")\"
"
echo "===== $DATASET pipeline started ====="
