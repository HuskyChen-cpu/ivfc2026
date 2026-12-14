#!/usr/bin/env bash
# 等线程1闭环验证结束（GPU 空闲且无 remote_model_service）→ 自动启动 r7 训练。
set -uo pipefail
SSH_TARGET="${IVFC_WORKSTATION_SSH:-root1@192.168.50.2}"
WS='/home/root1/桌面/autocar/Open_Docker'
INTERVAL="${INTERVAL:-30}"
DRY_RUN="${DRY_RUN:-0}"
log() { printf '[r7-launch] %s %s\n' "$(date +%H:%M:%S)" "$*"; }

while true; do
  GPU=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader" 2>/dev/null)
  SVC=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "ps -eo pid,cmd | grep remote_model_service.py | grep -v grep | wc -l" 2>/dev/null)
  TRAIN=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "ps -eo pid,cmd | grep 'train/ivfc_sft.py' | grep -v grep | wc -l" 2>/dev/null)
  log "GPU=[$GPU] service=$SVC training=$TRAIN"
  if [[ -z "$GPU" && "$SVC" == "0" && "$TRAIN" == "0" ]]; then
    log "工作站空闲，启动 r7"
    if [[ "$DRY_RUN" == 1 ]]; then log "[DRY-RUN]"; exit 0; fi
    ssh -o BatchMode=yes -o ConnectTimeout=15 "$SSH_TARGET" "set -e
      WS='$WS'
      cd \$WS/third_party/AutoMoT-release
      export HF_HOME=\$WS/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false
      export PYTHONPATH=\$WS/carla_stub:\${PYTHONPATH:-}
      LOG=\$WS/sft_train_r7.log; : > \"\$LOG\"
      nohup /home/root1/anaconda3/envs/ivfc-light/bin/python -u train/ivfc_sft.py --config \$WS/sft_data/ivfc_sft_r7.yaml > \"\$LOG\" 2>&1 &
      echo \$! > \$WS/sft_train_r7.pid
      echo \"started r7 pid=\$(cat \$WS/sft_train_r7.pid)\""
    log "r7 已启动"
    exit 0
  fi
  sleep "$INTERVAL"
done
