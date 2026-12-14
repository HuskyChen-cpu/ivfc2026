#!/usr/bin/env bash
# 等 r7 完成 → 用 34 case 数据启动 r8 训练 → 生成 r7/r8 对比报告。
set -uo pipefail
SSH_TARGET="${IVFC_WORKSTATION_SSH:-root1@192.168.50.2}"
WS='/home/root1/桌面/autocar/Open_Docker'
INTERVAL="${INTERVAL:-30}"
DRY_RUN="${DRY_RUN:-0}"
log() { printf '[r8] %s %s\n' "$(date +%H:%M:%S)" "$*"; }

while true; do
  R7=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "P=\$(cat $WS/sft_train_r7.pid 2>/dev/null); [ -n \"\$P\" ] && kill -0 \"\$P\" 2>/dev/null && echo running || echo done" 2>/dev/null)
  GPU=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader" 2>/dev/null)
  log "r7=$R7 GPU=[$GPU]"
  if [[ "$R7" == "done" && -z "$GPU" ]]; then
    log "r7 完成且 GPU 空闲，启动 r8（34 case）"
    if [[ "$DRY_RUN" == 1 ]]; then log "[DRY-RUN]"; exit 0; fi
    ssh -o BatchMode=yes -o ConnectTimeout=15 "$SSH_TARGET" "set -e
      WS='$WS'
      C=\$WS/sft_data/ivfc_sft_r8.yaml
      cp \$WS/sft_data/ivfc_sft_r7.yaml \"\$C\"
      sed -i 's|^data_jsonl:.*|data_jsonl: '\$WS'/sft_data/r8_34cases_clean.jsonl|' \"\$C\"
      sed -i 's|^output_dir:.*|output_dir: '\$WS'/sft_out_r8|' \"\$C\"
      cd \$WS/third_party/AutoMoT-release
      export HF_HOME=\$WS/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false
      export PYTHONPATH=\$WS/carla_stub:\${PYTHONPATH:-}
      LOG=\$WS/sft_train_r8.log; : > \"\$LOG\"
      nohup /home/root1/anaconda3/envs/ivfc-light/bin/python -u train/ivfc_sft.py --config \"\$C\" > \"\$LOG\" 2>&1 &
      echo \$! > \$WS/sft_train_r8.pid
      echo \"started r8 pid=\$(cat \$WS/sft_train_r8.pid)\""
    log "r8 已启动（3748 条 / 34 case）"
    exit 0
  fi
  sleep "$INTERVAL"
done
