#!/usr/bin/env bash
# 在当前 S2 case 结束后，把采集镜像切到 v3（红绿灯记录 forward/lateral），
# 并从“下一个未跑 idx”继续，不重跑已完成的 case。
set -u
ROOT=/home/husky/IdeaProjects/ivfc2026/Open_Docker
RUN="$ROOT/autopilot_collect/runs/high-quality-s2-expand"
LOG="$ROOT/autopilot_collect/collect_s2_expand.log"
OUT="$ROOT/autopilot_collect/upgrade_s2_v3.log"
NEW_IMAGE=autocar-environment:autopilot-basic-v3

say() { echo "[$(date '+%F %T')] $*" >>"$OUT"; }

next_idx() {
  python3 - "$RUN" <<'PY'
import glob,json,os,re,sys
root=sys.argv[1]
done=[]
for d in glob.glob(os.path.join(root,'[0-9][0-9][0-9]_*')):
    m=re.match(r'(\d{3})_',os.path.basename(d))
    if not m: continue
    s=os.path.join(d,'session.json')
    if not os.path.isfile(s): continue
    try: d0=json.load(open(s))
    except Exception: continue
    c=(d0.get('cases') or [{}])[0]
    if (c.get('status') or '')=='completed': done.append(int(m.group(1)))
print((max(done)+1) if done else 1)
PY
}

say "watcher start; waiting for the in-flight case to finish"
start_idx=$(next_idx)
say "current next_idx=$start_idx"
for _ in $(seq 1 240); do
  state=$(systemctl --user show -p ActiveState --value ivfc-s2-collect.service 2>/dev/null)
  case "$state" in active|activating) : ;; *) say "service state=$state; abort"; exit 0 ;; esac
  now=$(next_idx)
  if [ "$now" -gt "$start_idx" ]; then say "progress: next_idx $start_idx -> $now"; break; fi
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
Environment=ENV_IMAGE=$NEW_IMAGE
EOF
systemctl --user daemon-reload
systemctl --user reset-failed ivfc-s2-collect.service 2>/dev/null || true
systemctl --user start --no-block ivfc-s2-collect.service
sleep 5
say "restarted: active=$(systemctl --user is-active ivfc-s2-collect.service) image=$NEW_IMAGE resume=$resume"
tail -n 10 "$LOG" >>"$OUT" 2>/dev/null || true
