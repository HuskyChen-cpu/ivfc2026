#!/usr/bin/env bash
# 在 idx 18 跑完后，把采集计划从纯 S2 切换为 mixed_expand.tsv：
# S1/S3/S4/S5/S6/S7/S8/S9/news8 各一小批 + 剩余 S2。
set -u
ROOT=/home/husky/IdeaProjects/ivfc2026/Open_Docker
RUN="$ROOT/autopilot_collect/runs/high-quality-s2-expand"
LOG="$ROOT/autopilot_collect/collect_s2_expand.log"
OUT="$ROOT/autopilot_collect/upgrade_mixed.log"
NEW_IMAGE=autocar-environment:autopilot-basic-v3
TSV="$ROOT/autopilot_collect/mixed_expand.tsv"

say() { echo "[$(date '+%F %T')] $*" >>"$OUT"; }

next_idx() {
  python3 - "$RUN" <<'PY'
import glob,json,os,re,sys
root=sys.argv[1]; done=[]
for d in glob.glob(os.path.join(root,'[0-9][0-9][0-9]_*')):
    m=re.match(r'(\d{3})_',os.path.basename(d))
    if not m: continue
    s=os.path.join(d,'session.json')
    if not os.path.isfile(s): continue
    try: d0=json.load(open(s))
    except Exception: continue
    if ((d0.get('cases') or [{}])[0].get('status') or '')=='completed': done.append(int(m.group(1)))
print((max(done)+1) if done else 1)
PY
}

start=$(next_idx)
say "watcher start; waiting for idx 18 to finish (next_idx=$start)"
for _ in $(seq 1 240); do
  state=$(systemctl --user show -p ActiveState --value ivfc-s2-collect.service 2>/dev/null)
  case "$state" in active|activating) : ;; *) say "service state=$state; abort"; exit 0 ;; esac
  now=$(next_idx)
  if [ "$now" -gt 18 ]; then say "idx 18 done; next_idx=$now"; break; fi
  sleep 15
done

resume=$(next_idx)
say "stopping collector (resume=$resume)"
systemctl --user stop ivfc-s2-collect.service 2>/dev/null || true
sleep 3
while read -r n; do [ -n "$n" ] && docker rm -f "$n" >/dev/null 2>&1 || true; done < <(docker ps --format '{{.Names}}' | grep competition-test || true)
while read -r n; do [ -n "$n" ] && docker network rm "$n" >/dev/null 2>&1 || true; done < <(docker network ls --format '{{.Name}}' | grep competition-test || true)
rm -f "$ROOT/autopilot_collect/.collect_high_quality.lock"

mkdir -p /home/husky/.config/systemd/user/ivfc-s2-collect.service.d
cat > /home/husky/.config/systemd/user/ivfc-s2-collect.service.d/override.conf <<EOF
[Service]
Environment=RESUME_FROM=$resume
Environment=TIMEOUT=600
Environment=MAX_CASES=300
Environment=CATEGORY=all
Environment=CASES_TSV=$TSV
Environment=ENV_IMAGE=$NEW_IMAGE
Environment=IVFC_COLLECT_STALL_S=90
Environment=IVFC_COLLECT_STALL_LIGHT_S=120
Environment=IVFC_COLLECT_END_STALL_S=60
Environment=IVFC_COLLECT_MAX_SIM_S=240
EOF
systemctl --user daemon-reload
systemctl --user reset-failed ivfc-s2-collect.service 2>/dev/null || true
systemctl --user start --no-block ivfc-s2-collect.service
sleep 6
say "restarted: active=$(systemctl --user is-active ivfc-s2-collect.service) tsv=mixed_expand.tsv resume=$resume"
tail -n 14 "$LOG" >>"$OUT" 2>/dev/null || true
