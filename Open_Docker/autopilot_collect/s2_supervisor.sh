#!/usr/bin/env bash
# IVFC S2 expansion collection supervisor.
# 持续监控 ivfc-s2-collect.service；服务异常退出时用 RESUME_FROM=最后完成 idx+1 续跑。
# 不改官方镜像/场景/SDK；不删除已完成 case 数据；保持 ivfc-keepawake 活跃。
set -uo pipefail
ROOT=/home/husky/IdeaProjects/ivfc2026/Open_Docker
OUT=$ROOT/autopilot_collect/runs/high-quality-s2-expand
SVC=ivfc-s2-collect.service
LOG=$ROOT/autopilot_collect/s2_supervisor.log
TOTAL=${TOTAL:-135}
INTERVAL=${INTERVAL:-300}
MAX_HOURS=${MAX_HOURS:-24}
DROPIN_DIR=$HOME/.config/systemd/user/ivfc-s2-collect.service.d
DROPIN=$DROPIN_DIR/resume.conf
mkdir -p "$DROPIN_DIR"

say() { printf '%s %s\n' "$(date -Is)" "$*" | tee -a "$LOG"; }

rows() { awk -F'\t' 'NR>1 && $1 ~ /^[0-9]+$/ {s[$1+0]=1} END{print length(s)}' "$OUT/results.tsv" 2>/dev/null; }
lastidx() { awk -F'\t' 'NR>1 && $1 ~ /^[0-9]+$/ {i=$1+0; if(i>m)m=i} END{print m+0}' "$OUT/results.tsv" 2>/dev/null; }
statline() {
  # 同一 idx 可能因重跑出现多行，按 idx 保留最后一行计统计。
  awk -F'\t' '
    NR>1 && $1 ~ /^[0-9]+$/ {idx=$1+0; st[idx]=$7; fr[idx]=$9; seen[idx]=1}
    END{for (i in seen) {
          n++; s[st[i]]++;
          if (st[i]=="ok") {ok++; f+=fr[i]} else bad++
        }
        printf "rows=%d ok=%d bad=%d frames=%d", n+0, ok+0, bad+0, f+0;
        for (k in s) printf " [%s=%d]", k, s[k]}' "$OUT/results.tsv" 2>/dev/null
}
ensure_keepawake() {
  if ! systemctl --user is-active --quiet ivfc-keepawake.service; then
    say "WARN keepawake inactive, recreating"
    systemctl --user reset-failed ivfc-keepawake.service 2>/dev/null || true
    systemd-run --user --unit=ivfc-keepawake --description="IVFC long task keep-awake" \
      /usr/bin/systemd-inhibit --what=sleep:idle --mode=block \
      --why="IVFC collection/training long task" sleep infinity >>"$LOG" 2>&1 || true
  fi
}

START=$(date +%s)
say "SUPERVISOR start pid=$$ interval=${INTERVAL}s total=$TOTAL"
while :; do
  ensure_keepawake
  n=$(rows); li=$(lastidx)
  active=$(systemctl --user is-active "$SVC")
  cur=$(grep -o '\[[0-9][0-9][0-9]/[0-9]*\]' "$OUT/progress.log" 2>/dev/null | tail -1)
  avail=$(df -h "$ROOT" 2>/dev/null | awk 'NR==2{print $4}')
  say "STATUS rows=$n/$TOTAL last_idx=$li current=$cur active=$active avail=$avail $(statline)"
  # 连续失败告警（最近 8 条）
  if (( n > 0 )); then
    recent_bad=$(tail -n 40 "$OUT/results.tsv" | awk -F'\t' 'NR>1 && $1 ~ /^[0-9]+$/ {a[++k]=$7} END{c=0; for(i=k;i>=1;i--){if(a[i]!="ok")c++;else break} print c+0}')
    if (( recent_bad >= 5 )); then
      say "ALERT consecutive_non_ok=$recent_bad (systemic failure suspected)"
    fi
  fi
  if (( n >= TOTAL )); then
    say "DONE all $TOTAL rows recorded"
    break
  fi
  if (( $(date +%s) - START > MAX_HOURS * 3600 )); then
    say "TIMEOUT supervisor exceeded ${MAX_HOURS}h, leaving service as-is"
    break
  fi
  if [[ "$active" != "active" && "$active" != "activating" ]]; then
    next=$((li + 1))
    if (( next < 1 )); then next=1; fi
    if (( next > TOTAL )); then next=$TOTAL; fi
    say "RESTART service inactive/$( systemctl --user show "$SVC" -p Result --value 2>/dev/null ), resume from idx=$next"
    # 清理可能残留的失败 transient 状态
    systemctl --user reset-failed "$SVC" 2>/dev/null || true
    printf '[Service]\nEnvironment=RESUME_FROM=%s\n' "$next" > "$DROPIN"
    systemctl --user daemon-reload
    systemctl --user start --no-block "$SVC"
    sleep 20
  fi
  sleep "$INTERVAL"
done
say "SUPERVISOR exit"
