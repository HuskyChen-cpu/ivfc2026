#!/usr/bin/env bash
# 长任务：等待采集完成 24 个 case → 打包特征 → 传工作站 → 启动 r6 第一批正式训练。
# 只在两个授权目录 + 数据盘内写；启动训练前检查工作站 GPU 无他人任务。
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
SSH_TARGET="${IVFC_WORKSTATION_SSH:-root1@192.168.50.2}"
WS='/home/root1/桌面/autocar/Open_Docker'
DATA_ROOT='/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets'
TARGET_CASES="${TARGET_CASES:-24}"
INTERVAL="${INTERVAL:-120}"
DRY_RUN="${DRY_RUN:-0}"

log() { printf '[batch1] %s %s\n' "$(date +%H:%M:%S)" "$*"; }

while true; do
  # 找所有 high-quality run 目录里已完成的 feature case（features/NNN_case/index.jsonl）
  total=$(find "$HERE/runs"/high-quality-*/features -maxdepth 2 -name index.jsonl 2>/dev/null | wc -l)
  log "已提取特征 case=$total / 目标=$TARGET_CASES"
  if (( total >= TARGET_CASES )); then
    log "达到目标，开始打包第一批（$total cases）"
    if [[ "$DRY_RUN" == 1 ]]; then
      log "[DRY-RUN] 跳过传输/训练"
      exit 0
    fi
    # 1) 用最新 run 目录合并所有 case 的 expert+features 生成第一批 SFT 数据
    LATEST=$(ls -td "$HERE/runs"/high-quality-* 2>/dev/null | head -1)
    python3 "$ROOT/tools/build_r6_sft_from_high_quality.py" --runs-root "$LATEST" \
      --out "$ROOT/data/sft/r6_batch1.jsonl" --meta-actions \
      --feature-base "$DATA_ROOT/precomputed/high_quality" || { log "生成数据失败，重试"; sleep "$INTERVAL"; continue; }
    ROWS=$(wc -l < "$ROOT/data/sft/r6_batch1.jsonl")
    log "第一批数据: $ROWS 行"

    # 2) 传输所有特征 + JSONL 到工作站数据盘
    rsync -avz "$LATEST/features/" "$SSH_TARGET:$DATA_ROOT/precomputed/high_quality/" || { log "传输特征失败"; sleep "$INTERVAL"; continue; }
    rsync -avz "$ROOT/data/sft/r6_batch1.jsonl" "$SSH_TARGET:$WS/sft_data/r6_batch1.jsonl" || { log "传输JSONL失败"; sleep "$INTERVAL"; continue; }
    RESOLVABLE=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "cd '$WS/sft_data' && python3 -c \"
import json,os
rows=[json.loads(l) for l in open('r6_batch1.jsonl')]
print(sum(1 for r in rows if os.path.isfile(r['bev_feature'])))
\"")
    log "工作站可解析特征: $RESOLVABLE / $ROWS"
    if (( RESOLVABLE < ROWS )); then log "特征未全部到位，下轮重试"; sleep "$INTERVAL"; continue; fi

    # 3) GPU 检查（无他人任务才启动）
    GPU=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader")
    if [[ -n "$GPU" ]]; then log "工作站 GPU 有任务: $GPU，等待"; sleep "$INTERVAL"; continue; fi

    # 4) 生成 r6 batch1 配置并启动训练
    ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "set -e
      WS='$WS'
      C=\$WS/sft_data/ivfc_sft_r6_batch1.yaml
      cp \$WS/sft_data/ivfc_sft_r6_try.yaml \"\$C\"
      sed -i 's|^data_jsonl:.*|data_jsonl: '\$WS'/sft_data/r6_batch1.jsonl|' \"\$C\"
      sed -i 's|^output_dir:.*|output_dir: '\$WS'/sft_out_r6_batch1|' \"\$C\"
      sed -i 's|^epochs:.*|epochs: 2|' \"\$C\"
      cd \$WS/third_party/AutoMoT-release
      export HF_HOME=\$WS/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false
      export PYTHONPATH=\$WS/carla_stub:\${PYTHONPATH:-}
      LOG=\$WS/sft_train_r6_batch1.log; : > \"\$LOG\"
      nohup /home/root1/anaconda3/envs/ivfc-light/bin/python -u train/ivfc_sft.py --config \"\$C\" > \"\$LOG\" 2>&1 &
      echo \$! > \$WS/sft_train_r6.pid
      echo \"started r6 batch1 pid=\$(cat \$WS/sft_train_r6.pid)\""
    log "第一批 r6 训练已启动（$ROWS 条样本 / $total cases）"
    exit 0
  fi
  sleep "$INTERVAL"
done
