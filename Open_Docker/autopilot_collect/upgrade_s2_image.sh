#!/usr/bin/env bash
# 在 S2-0024（idx 12）这一 case 结束后，把采集镜像切到带 traffic-light
# 日志的 autopilot-basic-v2，并从 idx 13 继续。避免中途杀掉正在跑的 case。
set -u
ROOT=/home/husky/IdeaProjects/ivfc2026/Open_Docker
RUN="$ROOT/autopilot_collect/runs/high-quality-s2-expand"
LOG="$ROOT/autopilot_collect/collect_s2_expand.log"
OUT="$ROOT/autopilot_collect/upgrade_s2_image.log"
NEW_IMAGE=autocar-environment:autopilot-basic-v2

say() { echo "[$(date '+%F %T')] $*" >>"$OUT"; }

say "watcher start; waiting for idx 12 to finish"
for _ in $(seq 1 240); do
  state=$(systemctl --user show -p ActiveState --value ivfc-s2-collect.service 2>/dev/null)
  case "$state" in
    active|activating) : ;;
    *) say "service state=$state; abort upgrade (leave state untouched)"; exit 0 ;;
  esac
  st=$(python3 - "$RUN/012_S2-0024/session.json" <<'PY' 2>/dev/null || echo missing
import json,sys
try:
    d=json.load(open(sys.argv[1]))
    c=(d.get('cases') or [{}])[0]
    print(c.get('status') or 'unknown')
except Exception:
    print('missing')
PY
)
  if [ "$st" != "missing" ] && [ "$st" != "running" ]; then
    say "idx 12 finished with status=$st"
    break
  fi
  sleep 15
done

# 让采集脚本自己写完整合/收尾，再停
sleep 8
say "stopping collector"
systemctl --user stop ivfc-s2-collect.service 2>/dev/null || true
sleep 3
mapfile -t names < <(docker ps --format '{{.Names}}' | grep competition-test || true)
for n in "${names[@]:-}"; do [ -n "$n" ] && docker rm -f "$n" >/dev/null 2>&1 || true; done
mapfile -t nets < <(docker network ls --format '{{.Name}}' | grep competition-test || true)
for n in "${nets[@]:-}"; do [ -n "$n" ] && docker network rm "$n" >/dev/null 2>&1 || true; done
rm -f "$ROOT/autopilot_collect/.collect_high_quality.lock"

mkdir -p /home/husky/.config/systemd/user/ivfc-s2-collect.service.d
cat > /home/husky/.config/systemd/user/ivfc-s2-collect.service.d/override.conf <<EOF
[Service]
Environment=RESUME_FROM=13
Environment=TIMEOUT=600
Environment=ENV_IMAGE=$NEW_IMAGE
EOF
systemctl --user daemon-reload
systemctl --user reset-failed ivfc-s2-collect.service 2>/dev/null || true
systemctl --user start --no-block ivfc-s2-collect.service
sleep 5
say "restarted: active=$(systemctl --user is-active ivfc-s2-collect.service) image=$NEW_IMAGE resume=13"
tail -n 12 "$LOG" >>"$OUT" 2>/dev/null || true
