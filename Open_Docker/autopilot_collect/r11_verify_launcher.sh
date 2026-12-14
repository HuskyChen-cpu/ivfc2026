#!/usr/bin/env bash
# r11 闭环自动编排：等 r11 训练结束 -> 合并 LoRA+BEV -> 起 base 模式服务 ->
# 本地跑 S2-0143 / S2-0024 / S2-0035 三个转弯 case -> 汇总 -> 停服务。
set -uo pipefail
SSH_TARGET="${IVFC_WORKSTATION_SSH:-root1@192.168.50.2}"
WS='/home/root1/桌面/autocar/Open_Docker'
DATA='/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets'
MERGED="$DATA/merged_checkpoints/r11_merged"
LOCAL='/home/husky/IdeaProjects/ivfc2026/Open_Docker'
INTERVAL="${INTERVAL:-30}"
log() { printf '[r11-verify] %s %s\n' "$(date +%H:%M:%S)" "$*"; }

# 等 S2 采集主动暂停，避免本地 GPU 冲突（采集子代理已收到暂停指令）
while systemctl --user is-active --quiet ivfc-s2-collect.service; do
  log 'waiting for ivfc-s2-collect to pause'
  sleep 20
done


# ---- 1) 等 r11 训练结束且工作站 GPU 无训练进程 ----
for i in $(seq 1 240); do
  R10=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" \
    "P=\$(cat $WS/sft_train_r11.pid 2>/dev/null); [ -n \"\$P\" ] && kill -0 \"\$P\" 2>/dev/null && echo running || echo done" 2>/dev/null)
  MR=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" \
    "[ -f '$MERGED/model.safetensors.index.json' ] && echo ready || echo pending" 2>/dev/null)
  log "r11=$R10 merged=$MR"
  if [[ "$R10" == "done" && "$MR" == "ready" ]]; then break; fi
  if [[ "$R10" == "done" && "$MR" == "pending" ]]; then
    log 'r11 已结束，开始合并 LoRA+BEV'
    ssh -o BatchMode=yes -o ConnectTimeout=15 "$SSH_TARGET" "set -e
      WS='$WS'; M='$MERGED'; mkdir -p \"\$WS/merge_r11_logs\"
      cd \"\$WS\"
      PY=/home/root1/anaconda3/envs/ivfc-light/bin/python
      \$PY tools/merge_r5_weights.py \
        --base-checkpoint \"\$WS/third_party/AutoMoT-release/Automot/checkpoints\" \
        --lora-dir \"\$WS/sft_out_r11/final\" \
        --bev-adapter \"\$WS/sft_out_r11/final/bev_adapter.safetensors\" \
        --out \"\$M\" > \"\$WS/merge_r11_logs/merge.log\" 2>&1
      tail -4 \"\$WS/merge_r11_logs/merge.log\""
    continue
  fi
  sleep "$INTERVAL"
done
MR=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" \
  "[ -f '$MERGED/model.safetensors.index.json' ] && echo ready || echo pending" 2>/dev/null)
[[ "$MR" == "ready" ]] || { log "合并未就绪，退出"; exit 1; }

# ---- 2) 启动工作站模型服务（base 模式，r11 已合并） ----
ssh -o BatchMode=yes -o ConnectTimeout=15 "$SSH_TARGET" "set -e
  WS='$WS'; M='$MERGED'
  mkdir -p \"\$WS/remote_model_runtime\"
  cd \"\$WS\"
  export AUTOMOT_SRC=\"\$WS/third_party/AutoMoT-release\"
  export AUTOMOT_MODEL_PATH=\"\$M\" QWEN3VL_PATH=\"\$M\" IVFC_DEVICE=cuda:0
  export HF_HOME=\"\$WS/hf_cache\" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
  export PYTHONPATH=\"\$WS/third_party/AutoMoT-release/Automot/mot:\$WS/sdk/examples/carla_stub:\$WS/sdk/examples:\${PYTHONPATH:-}\"
  unset IVFC_LORA_ADAPTER_DIR IVFC_BEV_ADAPTER_PATH
  LOG=\"\$WS/remote_model_runtime/remote_model_r11_50052.log\"
  nohup /home/root1/anaconda3/envs/ivfc-model/bin/python -u sdk/examples/remote_model_service.py > \"\$LOG\" 2>&1 &
  echo \$! > \"\$WS/remote_model_runtime/remote_model_r11_50052.pid\"
  echo \"started r11 service pid=\$(cat \$WS/remote_model_runtime/remote_model_r11_50052.pid)\""
log '等待 /health（最多 12 分钟）'
HEALTH=down
for i in $(seq 1 72); do
  H=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" \
    "curl -s --max-time 3 http://127.0.0.1:50052/health" 2>/dev/null || true)
  if echo "$H" | grep -q '"ok": *true'; then HEALTH=up; log "健康：$H"; break; fi
  sleep 10
done
if [[ "$HEALTH" != up ]]; then
  log '服务未就绪，停止并退出'
  ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" \
    "P=\$(cat $WS/remote_model_runtime/remote_model_r11_50052.pid 2>/dev/null); [ -n \"\$P\" ] && kill \"\$P\" 2>/dev/null || true"
  exit 1
fi

# ---- 3) 三个转弯 case ----
ENTRIES="/tmp/opencode/r11_verify_entries.jsonl"
: > "$ENTRIES"
for CASE in S2-0143 S2-0024 S2-0035 S1-0093; do
  OUT="$LOCAL/autopilot_collect/closed_loop_runs/r11_${CASE}"
  rm -rf "$OUT"
  LOG="/tmp/opencode/r11_verify_${CASE}.log"
  log "START $CASE -> $LOG"
  OUTPUT_ROOT="$OUT" IVFC_SAFETY_LAYER=1 WALL_TIMEOUT=4200 IVFC_EMERGENCY_BRAKE_DISTANCE=0 IVFC_TTC_THRESHOLD=0.5 IVFC_FRONT_CORRIDOR_HALF_WIDTH=1.0 \
    AGENT_IMAGE=myteam/model:remote-v4 \
    bash "$LOCAL/autopilot_collect/run_closed_loop.sh" "$CASE" none > "$LOG" 2>&1
  RC=$?
  log "DONE $CASE rc=$RC"
  python3 - "$OUT" "$CASE" "$RC" <<'PY' >> "$ENTRIES"
import json,glob,os,sys,re
out,case,rc=sys.argv[1],sys.argv[2],sys.argv[3]
summary={}
for p in glob.glob(out+'/closed_loop_summary.json'):
    try: summary=json.load(open(p))
    except Exception: pass
report=glob.glob(out+'/*/0001-*/report.json')
driving=None
if report:
    try: driving=json.load(open(report[0])).get('driving')
    except Exception: pass
ev=glob.glob(out+'/*/0001-*/evaluation/case/evaluator.log')
tests=[]
if ev:
    try:
        for line in open(ev[0],errors='replace'):
            if any(k in line for k in ('RouteCompletion','CollisionTest','AgentBlocked','Scene6Parking','S2Batch','GLOBAL RESULT')):
                tests.append(line.strip())
    except Exception: pass
print(json.dumps(dict(case_id=case, rc=int(rc), driving=driving,
                      summary=summary, tests=tests[-8:], log=None),ensure_ascii=False))
PY
done

python3 - "$HEALTH" "$ENTRIES" "$LOCAL/autopilot_collect/r11_verify_summary.json" <<'PY'
import json,sys,datetime
health,entries,out=sys.argv[1:4]
runs=[json.loads(l) for l in open(entries) if l.strip()]
json.dump(dict(task='r11 weights closed-loop verify', generated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
               health=health, runs=runs), open(out,'w'), ensure_ascii=False, indent=2)
print('summary',out)
PY

# ---- 4) 停服务 ----
ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" \
  "P=\$(cat $WS/remote_model_runtime/remote_model_r11_50052.pid 2>/dev/null); [ -n \"\$P\" ] && kill \"\$P\" 2>/dev/null && echo stopped || echo no-pid"
log '完成'
