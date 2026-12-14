#!/usr/bin/env bash
# 用调参后的安全层跑剩余两个转弯 case：S2-0024 / S2-0143。
set -uo pipefail
SSH_TARGET="${IVFC_WORKSTATION_SSH:-root1@192.168.50.2}"
WS='/home/root1/桌面/autocar/Open_Docker'
MERGED='/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/merged_checkpoints/r10_merged'
LOCAL='/home/husky/IdeaProjects/ivfc2026/Open_Docker'
log() { printf '[r10-tuned-rest] %s %s\n' "$(date +%H:%M:%S)" "$*"; }

ssh -o BatchMode=yes -o ConnectTimeout=15 "$SSH_TARGET" "set -e
  WS='$WS'; M='$MERGED'
  mkdir -p \"\$WS/remote_model_runtime\"; cd \"\$WS\"
  export AUTOMOT_SRC=\"\$WS/third_party/AutoMoT-release\"
  export AUTOMOT_MODEL_PATH=\"\$M\" QWEN3VL_PATH=\"\$M\" IVFC_DEVICE=cuda:0
  export HF_HOME=\"\$WS/hf_cache\" HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
  export PYTHONPATH=\"\$WS/third_party/AutoMoT-release/Automot/mot:\$WS/sdk/examples/carla_stub:\$WS/sdk/examples:\${PYTHONPATH:-}\"
  unset IVFC_LORA_ADAPTER_DIR IVFC_BEV_ADAPTER_PATH
  LOG=\"\$WS/remote_model_runtime/remote_model_r10_tuned_rest.log\"
  nohup /home/root1/anaconda3/envs/ivfc-model/bin/python -u sdk/examples/remote_model_service.py > \"\$LOG\" 2>&1 &
  echo \$! > \"\$WS/remote_model_runtime/remote_model_r10_tuned_rest.pid\"
  echo started-\$(cat \"\$WS/remote_model_runtime/remote_model_r10_tuned_rest.pid\")"
log '等待 /health（最多 12 分钟）'
HEALTH=down
for i in $(seq 1 72); do
  H=$(ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "curl -s --max-time 3 http://127.0.0.1:50052/health" 2>/dev/null || true)
  if echo "$H" | grep -q '"ok": *true'; then HEALTH=up; log "健康：$H"; break; fi
  sleep 10
done
if [[ "$HEALTH" != up ]]; then
  log '服务未就绪，停止'
  ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" "P=\$(cat $WS/remote_model_runtime/remote_model_r10_tuned_rest.pid 2>/dev/null); [ -n \"\$P\" ] && kill \"\$P\" 2>/dev/null || true"
  exit 1
fi

ENTRIES="/tmp/opencode/r10_tuned_rest_entries.jsonl"; : > "$ENTRIES"
for CASE in S2-0024 S2-0143; do
  OUT="$LOCAL/autopilot_collect/closed_loop_runs/r10_tuned_${CASE}"
  rm -rf "$OUT"
  LOG="/tmp/opencode/r10_tuned_${CASE}.log"
  log "START $CASE safety=tuned wall=4200"
  OUTPUT_ROOT="$OUT" IVFC_SAFETY_LAYER=1 IVFC_EMERGENCY_BRAKE_DISTANCE=0 \
    IVFC_TTC_THRESHOLD=0.5 IVFC_FRONT_CORRIDOR_HALF_WIDTH=1.0 WALL_TIMEOUT=4200 \
    AGENT_IMAGE=myteam/model:remote-v4 \
    bash "$LOCAL/autopilot_collect/run_closed_loop.sh" "$CASE" none > "$LOG" 2>&1
  RC=$?
  log "DONE $CASE rc=$RC"
  python3 - "$OUT" "$CASE" "$RC" <<'PY' >> "$ENTRIES"
import json,glob,sys
out,case,rc=sys.argv[1],sys.argv[2],int(sys.argv[3])
summary={}
for p in glob.glob(out+'/closed_loop_summary.json'):
    try: summary=json.load(open(p))
    except Exception: pass
driving=None; tests=[]
r=glob.glob(out+'/*/0001-*/report.json')
if r:
    try: driving=json.load(open(r[0])).get('driving')
    except Exception: pass
e=glob.glob(out+'/*/0001-*/evaluation/case/evaluator.log')
if e:
    try:
        for line in open(e[0],errors='replace'):
            if any(k in line for k in ('RouteCompletion','CollisionTest','AgentBlocked','S2Batch','GLOBAL RESULT')):
                tests.append(line.strip())
    except Exception: pass
print(json.dumps(dict(case_id=case,rc=rc,driving=driving,summary=summary,tests=tests[-10:]),ensure_ascii=False))
PY
done

python3 - "$HEALTH" "$ENTRIES" "$LOCAL/autopilot_collect/r10_tuned_rest_summary.json" <<'PY'
import json,sys,datetime
health,entries,out=sys.argv[1:4]
runs=[json.loads(l) for l in open(entries) if l.strip()]
json.dump(dict(task='r10 tuned safety rest', generated_at=datetime.datetime.now(datetime.timezone.utc).isoformat(),
               health=health, runs=runs), open(out,'w'), ensure_ascii=False, indent=2)
print('summary',out)
PY

ssh -o BatchMode=yes -o ConnectTimeout=10 "$SSH_TARGET" \
  "P=\$(cat $WS/remote_model_runtime/remote_model_r10_tuned_rest.pid 2>/dev/null); [ -n \"\$P\" ] && kill \"\$P\" 2>/dev/null && echo stopped || echo no-pid"
log '完成'
