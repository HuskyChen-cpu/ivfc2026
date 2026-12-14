#!/usr/bin/env bash
# r7 闭环自动编排：等 r8 训练结束 + GPU 空闲 + r7 合并权重就绪 →
# 启动 base 模式模型服务 → 跑 2 个本地 case（左转/直道）→ 停服务 → 写汇总。
# 不碰本地采集容器、不改官方镜像/SDK/协议；缺失指标写 null 不伪造。
set -uo pipefail
SSH_TARGET="${IVFC_WORKSTATION_SSH:-root1@192.168.50.2}"
WS='/home/root1/桌面/autocar/Open_Docker'
MERGED='/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/merged_checkpoints/r7_merged'
LOCAL='/home/husky/IdeaProjects/ivfc2026/Open_Docker'
INTERVAL="${INTERVAL:-30}"
DRY_RUN="${DRY_RUN:-0}"
log() { printf '[r7-verify] %s %s\n' "$(date +%H:%M:%S)" "$*"; }

while true; do
  R8=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" \
    "P=\$(cat $WS/sft_train_r8.pid 2>/dev/null); [ -n \"\$P\" ] && kill -0 \"\$P\" 2>/dev/null && echo running || echo done" 2>/dev/null)
  GPU=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" \
    "nvidia-smi --query-compute-apps=pid,used_memory --format=csv,noheader" 2>/dev/null)
  MR=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" \
    "[ -f '$MERGED/model.safetensors.index.json' ] && echo ready || echo pending" 2>/dev/null)
  log "r8=$R8 GPU=[$GPU] merged=$MR"
  if [[ "$R8" == "done" && -z "$GPU" && "$MR" == "ready" ]]; then
    log "条件满足，启动 r7 闭环"
    [[ "$DRY_RUN" == 1 ]] && { log '[DRY-RUN]'; exit 0; }
    break
  fi
  sleep "$INTERVAL"
done

# ---- 1) 启动工作站模型服务（base 模式，r7 权重已离线合并） ----
ssh -o BatchMode=yes -o ConnectTimeout=15 "$SSH_TARGET" "set -e
  WS='$WS'; M='$MERGED'
  cd \$WS
  export AUTOMOT_SRC=\$WS/third_party/AutoMoT-release
  export AUTOMOT_MODEL_PATH=\$M QWEN3VL_PATH=\$M IVFC_DEVICE=cuda:0
  export HF_HOME=\$WS/hf_cache HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
  export PYTHONPATH=\$WS/third_party/AutoMoT-release/Automot/mot:\$WS/sdk/examples/carla_stub:\$WS/sdk/examples:\${PYTHONPATH:-}
  unset IVFC_LORA_ADAPTER_DIR IVFC_BEV_ADAPTER_PATH
  LOG=\$WS/remote_model_runtime/remote_model_r7_50052.log
  nohup /home/root1/anaconda3/envs/ivfc-model/bin/python -u sdk/examples/remote_model_service.py > \"\$LOG\" 2>&1 &
  echo \$! > \$WS/remote_model_runtime/remote_model_r7_50052.pid
  echo \"started r7 service pid=\$(cat \$WS/remote_model_runtime/remote_model_r7_50052.pid)\"" 
log '等待 /health（最多 12 分钟，模型加载约 6 分钟）'
HEALTH=down
for i in $(seq 1 72); do
  H=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" \
    "curl -s --max-time 3 http://127.0.0.1:50052/health" 2>/dev/null || true)
  if echo "$H" | grep -q '"ok": *true'; then HEALTH=up; log "健康：$H"; break; fi
  sleep 10
done
if [[ "$HEALTH" != up ]]; then
  log '服务未就绪，放弃闭环并停服务'
  ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" \
    "P=\$(cat $WS/remote_model_runtime/remote_model_r7_50052.pid 2>/dev/null); [ -n \"\$P\" ] && kill \"\$P\" 2>/dev/null || true"
  exit 1
fi

# ---- 2) 跑 2 个闭环 case（左转 + 直道），带安全层 ----
SUMMARY="$LOCAL/autopilot_collect/r7_verify_summary.json"
ENTRIES="/tmp/opencode/r7_verify_entries.jsonl"
: > "$ENTRIES"
for CASE in S1-0114 S1-0001; do
  NAME="r7_verify_safety_${CASE}"
  OUT="$LOCAL/autopilot_collect/closed_loop_runs/$NAME"
  LOG="/tmp/opencode/r7_verify_${CASE}.log"
  log "START $CASE -> $LOG"
  OUTPUT_ROOT="$OUT" IVFC_SAFETY_LAYER=1 WALL_TIMEOUT=480 \
    bash "$LOCAL/autopilot_collect/run_closed_loop.sh" "$CASE" none > "$LOG" 2>&1
  RC=$?
  log "DONE $CASE rc=$RC"
  REPORT=$(find "$OUT" -name report.json 2>/dev/null | head -1)
  python3 - "$REPORT" "$CASE" "$RC" <<'PY' >> "$ENTRIES"
import json,sys,os
p,case,rc=sys.argv[1],sys.argv[2],sys.argv[3]
d={}
if p and os.path.isfile(p):
    try: d=json.load(open(p))
    except Exception: d={}
print(json.dumps(dict(case_id=case, rc=int(rc), status=d.get('status'),
  driving_status=d.get('driving'), error=d.get('error'),
  checks=d.get('checks') if isinstance(d.get('checks'),dict) else None,
  report=p or None), ensure_ascii=False))
PY
done
python3 - "$H" "$ENTRIES" "$SUMMARY" <<'PY'
import json,sys,datetime
health,entries,out=sys.argv[1:4]
runs=[json.loads(l) for l in open(entries) if l.strip()]
try: h=json.loads(health)
except Exception: h={'raw':health}
json.dump(dict(task='r7 weights closed-loop verify',
  generated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
  health=h, runs=runs), open(out,'w'), ensure_ascii=False, indent=2)
PY
log "汇总：$SUMMARY"

# ---- 3) 停服务，释放 GPU ----
ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" \
  "P=\$(cat $WS/remote_model_runtime/remote_model_r7_50052.pid 2>/dev/null); [ -n \"\$P\" ] && kill \"\$P\" 2>/dev/null && echo stopped || echo no-pid"
log '完成'
