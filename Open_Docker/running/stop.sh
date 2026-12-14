#!/usr/bin/env bash
# =============================================================================
# 残留清理工具（默认只读列出，绝不误伤别人的仿真，也绝不 pkill 自己）
#
#   bash running/stop.sh                          # 只读列出当前的 competition-test-* 资源
#   bash running/stop.sh --session running/output/2026...-S1-0001
#   bash running/stop.sh --network competition-test-1234abcd12
#   bash running/stop.sh --pid 12345
#   I_KNOW_WHAT_I_AM_DOING=1 bash running/stop.sh --all   # 强制清理全部（危险）
# =============================================================================
set -uo pipefail

HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
PYTHON="${PYTHON:-}"
if [[ -z "$PYTHON" ]]; then
  if [[ -x /home/husky/anaconda3/envs/ivfc2026/bin/python ]]; then
    PYTHON=/home/husky/anaconda3/envs/ivfc2026/bin/python
  else
    PYTHON="$(command -v python3 || true)"
  fi
fi

die() { printf '错误：%s\n' "$*" >&2; exit 2; }
info() { printf '[stop] %s\n' "$*"; }
command -v docker >/dev/null 2>&1 || die '找不到 docker 命令'

list_resources() {
  local networks containers
  networks="$(docker network ls --filter 'name=^competition-test-' --format '{{.Name}}' 2>/dev/null || true)"
  containers="$(docker ps -a --filter 'name=^competition-test-' --format '{{.Names}} {{.Status}}' 2>/dev/null || true)"
  if [[ -z "$networks" && -z "$containers" ]]; then
    info '当前没有 competition-test-* 容器或网络。'
  else
    info '当前 competition-test-* 网络：'
    [[ -z "$networks" ]] || printf '%s\n' "$networks"
    info '当前 competition-test-* 容器：'
    [[ -z "$containers" ]] || printf '%s\n' "$containers"
  fi
}

clean_network() {
  local network="$1" name remain rc=0
  [[ "$network" =~ ^competition-test-[0-9a-f]{10}$ ]] || { info "忽略非法网络名：$network"; return 0; }
  for name in "$network-check" "$network-agent" "$network-environment"; do
    if docker container inspect "$name" >/dev/null 2>&1; then
      info "删除容器 $name"
      docker rm -f "$name" >/dev/null 2>&1 || { info "删除失败：$name"; rc=1; }
    fi
  done
  if docker network inspect "$network" >/dev/null 2>&1; then
    info "删除网络 $network"
    docker network rm "$network" >/dev/null 2>&1 || { info "删除失败：$network"; rc=1; }
  fi
  remain="$(docker ps -a --filter "name=$network-" --format '{{.Names}}' 2>/dev/null || true)"
  [[ -n "$remain" ]] && { info "仍残留：$remain"; rc=1; }
  return "$rc"
}

clean_session() {
  local dir="$1" report network rc=0
  [[ -d "$dir" ]] || die "输出目录不存在：$dir"
  [[ -n "$PYTHON" && -x "$PYTHON" ]] || die '找不到 Python（无法解析 report.json）'
  local found=0
  while IFS= read -r report; do
    [[ -n "$report" ]] || continue
    network="$("$PYTHON" - "$report" <<'PY' 2>/dev/null || true
import json, sys
try:
    print(json.load(open(sys.argv[1], encoding='utf-8')).get('network', ''))
except Exception:
    pass
PY
)"
    [[ "$network" =~ ^competition-test-[0-9a-f]{10}$ ]] || continue
    found=1
    clean_network "$network" || rc=1
  done < <(find "$dir" -mindepth 2 -maxdepth 3 -name report.json -print 2>/dev/null)
  (( found == 1 )) || info "该目录下没有可识别的 session report：$dir"
  return "$rc"
}

clean_pid() {
  local pid="$1" args
  [[ "$pid" =~ ^[0-9]+$ ]] || die "--pid 需要数字 PID：$pid"
  [[ "$pid" == "$$" || "$pid" == "$PPID" ]] && die '拒绝停止当前脚本或其父进程'
  kill -0 "$pid" 2>/dev/null || die "进程不存在：$pid"
  args="$(ps -p "$pid" -o args= 2>/dev/null || true)"
  [[ "$args" == *controller.py* ]] || die "PID $pid 不是 controller.py（$args）"
  info "向 controller PID=$pid 发送 SIGTERM"
  kill -TERM "$pid"
}

if (( $# == 0 )); then
  list_resources
  info '清理指定 session：--session DIR；指定网络：--network NAME；指定 PID：--pid PID'
  exit 0
fi

RC=0
while (( $# > 0 )); do
  case "$1" in
    --session)
      [[ $# -ge 2 ]] || die '--session 缺少目录参数'
      clean_session "$2" || RC=1
      shift 2
      ;;
    --network)
      [[ $# -ge 2 ]] || die '--network 缺少网络名'
      clean_network "$2" || RC=1
      shift 2
      ;;
    --pid)
      [[ $# -ge 2 ]] || die '--pid 缺少 PID'
      clean_pid "$2" || RC=1
      shift 2
      ;;
    --all)
      [[ "${I_KNOW_WHAT_I_AM_DOING:-}" == 1 ]] || die '--all 需要 I_KNOW_WHAT_I_AM_DOING=1（会清理所有 competition-test-* 资源）'
      while IFS= read -r network; do
        [[ -n "$network" ]] && clean_network "$network" || true
      done < <(docker network ls --filter 'name=^competition-test-' --format '{{.Name}}' 2>/dev/null)
      # 兜底：不属于任何已知网络的孤儿容器
      while IFS= read -r name; do
        [[ -n "$name" ]] || continue
        info "删除孤儿容器 $name"
        docker rm -f "$name" >/dev/null 2>&1 || RC=1
      done < <(docker ps -a --filter 'name=^competition-test-' --format '{{.Names}}' 2>/dev/null)
      ;;
    -h|--help)
      head -12 "${BASH_SOURCE[0]}"
      exit 0
      ;;
    *)
      die "未知参数：$1"
      ;;
  esac
done
list_resources
exit "$RC"
