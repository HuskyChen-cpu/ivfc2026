#!/usr/bin/env python3
"""本地采集面板「跳过当前 case」HTTP 服务（仅 127.0.0.1:8765）。

设计约束（重要）：
- 只影响**本地** autopilot_collect/collect_s2_expand.log 里最后一个 [NNN/194] CASE；
  不连工作站、不碰 collect_high_quality.sh 主循环、不改官方 SDK/镜像。
- 只给 controller.py（当前 case）及其子进程发信号；主循环 bash 是它的祖先，
  绝不在 kill 列表里（按 ppid 向下找后代，天然排除祖先）。
- 数据同步采用「只追加、不覆盖」：
  * results.tsv 追加一行 status=skipped:manual_button / driving_status=skipped；
  * 当前 case 会话目录写 manual_skip.json 标记（原子替换新文件，不改 session.json）；
  * collect_s2_expand.log 追加醒目的 SKIP: manual skip by dashboard button 行。
  主循环之后仍会按自己的口径再追加一行（failed:<rc>），面板 gen_progress_html.py
  会用 manual_skip 标记去重，因此 skipped +1 而 done 不会重复计数。
- 返回值里 results_synced / marker_written / log_synced 都是真实结果，失败不假装成功。

端点：
  GET  /health              只读探测（当前 case、服务状态），不执行任何跳过
  GET  /preview/stream.mjpg  当前 case 相机实时预览，5FPS multipart MJPEG（只读）
  POST /api/skip            执行跳过（需面板二次确认后调用）
  OPTIONS *                 CORS 预检

MJPEG 流只读 runs 下的 JPEG，不改任何采集/数据文件；相机目录被 slim 删除、
文件写到一半或 case 尚未出图时，回退到内存里最后一帧 / 内置占位帧，绝不崩服务、
也不往 journal 刷屏。
"""
from __future__ import annotations

import base64
import csv
import datetime
import glob
import json
import os
import re
import signal
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = '/home/husky/IdeaProjects/ivfc2026/Open_Docker'
COLLECT_DIR = os.path.join(ROOT, 'autopilot_collect')
S2_LOG = os.path.join(COLLECT_DIR, 'collect_s2_expand.log')
RUN_ROOT = os.path.join(COLLECT_DIR, 'runs', 'high-quality-s2-expand')
RESULTS = os.path.join(RUN_ROOT, 'results.tsv')
PLAN = os.path.join(RUN_ROOT, 'case_plan.tsv')

HOST = '127.0.0.1'
PORT = 8765

# 预览流：约 5FPS（0.2s/帧），与工作站 8766 的推流口径一致。
MJPEG_FPS = 5
MJPEG_INTERVAL = 1.0 / MJPEG_FPS
FRAME_GLOB = os.path.join('0001-*', 'evaluation', 'case', 'autopilot',
                          'cameras', 'front', '*.jpg')
FRAME_RE = re.compile(r'^(\d+)\.jpg$')

# 没有任何可用帧时的内置占位图（160x90 深色 "NO SIGNAL"），避免返回空流。
# base64 解码在导入时完成，运行时不依赖 PIL。
_PLACEHOLDER_B64 = (
    '/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDABcQERQRDhcUEhQaGBcbIjklIh8fIkYyNSk5UkhXVVFI'
    'UE5bZoNvW2F8Yk5QcptzfIeLkpSSWG2grJ+OqoOPko3/2wBDARgaGiIeIkMlJUONXlBejY2NjY2N'
    'jY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY2NjY3/wAARCABaAKADASIA'
    'AhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQA'
    'AAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3'
    'ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWm'
    'p6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEA'
    'AwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSEx'
    'BhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElK'
    'U1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3'
    'uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwDnZZZB'
    'K4DsBuPemebJ/wA9G/Oib/XP/vGm0xDvNk/56N+dHmyf89G/Om0UAO82T/no350ebJ/z0b86bRQA'
    '7zZP+ejfnR5sn/PRvzptFADvNk/56N+dHmyf89G/Om0UAO82T/no350ebJ/z0b86bRQA7zZP+ejf'
    'nR5sn/PRvzptFADvNk/56N+dHmyf89G/Om0UAO82T/no350ebJ/z0b86bRQA7zZP+ejfnT4pZDKg'
    'LsRuHeoqdD/rk/3hQATf65/9402nTf65/wDeNNoAKKKKACiiigAooooAKKKKACiiigAooooAKKKK'
    'ACiiigAp0P8Ark/3hTadD/rk/wB4UAE3+uf/AHjTadN/rn/3jTaACiiigAooqW1RZLuFHGVaRQR6'
    'jNAEVFX1tYmVpAp2Ehlwe21yV/NcVXcJJbmVYxGVcLhScHIPr9P1oAgoq+YIWLGNFMYD4YMc8ISN'
    'wPfj6dajmhRROixD9ycbw3J5AyRnpz2HpQBUoq/dW0StctEuEQEKMn5WDgH9D+tD2kalflHyo4fD'
    'Z+YITk88c9vagChRRRQAUUUUAFFFFABTof8AXJ/vCm06H/XJ/vCgAm/1z/7xptOm/wBc/wDvGm0A'
    'FFFFABSo7RyK6HDKQQfQ0lFAEi3EqRiNXIUPvA9D60kkzyABiAByAqhR+lMooAmN1M2cuOc5woGc'
    'gg59eCaQ3MrRlCwwwAPyjJA6ZP4VFRQBL9qm/e/P/rW3PwOTnP8AOhLiWNmKtyxycgHPBHf6moqK'
    'AHO5dssFB/2VA/lTaKKACiiigAooooAKdD/rk/3hTadD/rk/3hQATf65/wDeNNp03+uf/eNNoAKK'
    'KKACiiigAooooAKKKKACiiigAooooAKKKKACiiigAp0P+uT/AHhTadD/AK5P94UAE3+uf/eNNrUM'
    'UZOSik/Sk8qP/nmv5UwMyitPyo/+ea/lR5Uf/PNfyoAzKK0/Kj/55r+VHlR/881/KgDMorT8qP8A'
    '55r+VHlR/wDPNfyoAzKK0/Kj/wCea/lR5Uf/ADzX8qAMyitPyo/+ea/lR5Uf/PNfyoAzKK0/Kj/5'
    '5r+VHlR/881/KgDMorT8qP8A55r+VHlR/wDPNfyoAzKK0/Kj/wCea/lR5Uf/ADzX8qAMynQ/65P9'
    '4Vo+VH/zzX8qURRg5CKD9KAP/9k=')

PLACEHOLDER_JPEG = base64.b64decode(_PLACEHOLDER_B64)

MANUAL_STATUS = 'skipped:manual_button'
MANUAL_DRIVING = 'skipped'
MANUAL_REASON = 'manual_skip_from_dashboard'

CASE_RE = re.compile(r'^\s*\[(\d+)/(\d+)\]\s+(\S+)', re.M)
CONTAINER_RE = re.compile(r'^competition-test-[0-9a-f]{10}(?:-(?:agent|environment|check))?$')

# 串行化跳过请求：两个面板（本地/双端）可能几乎同时点，不能重复杀同一个 case。
LOCK = threading.Lock()


def log(msg):
    print('[%s] %s' % (datetime.datetime.now().strftime('%H:%M:%S'), msg), flush=True)


def sh(args, timeout=10):
    try:
        return subprocess.run(args, capture_output=True, text=True, timeout=timeout).stdout
    except Exception as exc:
        log('命令失败 %s: %s' % (args, exc))
        return ''


def read_s2_log():
    try:
        with open(S2_LOG, encoding='utf-8', errors='replace') as fh:
            return fh.read()
    except Exception:
        return ''


def current_case():
    """从 collect_s2_expand.log 最后一条 [NNN/194] CASE 找当前 case；只读。"""
    matches = CASE_RE.findall(read_s2_log())
    if not matches:
        return None
    idx_s, total_s, case = matches[-1]
    idx = int(idx_s)
    out = os.path.join(RUN_ROOT, '%03d_%s' % (idx, case))
    if not os.path.isdir(out):
        cands = sorted(glob.glob(os.path.join(RUN_ROOT, '*_%s' % case)))
        out = cands[-1] if cands else out
    return dict(idx=idx, idx_s=idx_s, total=int(total_s), case=case, out=out)


# 预览流的两级缓存，仅存在于进程内存，不写盘、不碰 runs/。
# LAST_FRAME: 最近一次成功读到的有效 JPEG；FRAME_CACHE: 同一文件未变化时不重复读盘。
FRAME_LOCK = threading.Lock()
LAST_FRAME = {'data': None, 'case': None, 'src': None, 'ts': 0.0}
FILE_CACHE = {'key': None, 'data': None}


def valid_jpeg(data):
    """JPEG 头尾校验：SOI(FFD8) + EOI(FFD9)；半写文件通常缺 EOI。"""
    return bool(data) and len(data) >= 4 and data[:2] == b'\xff\xd8' and data[-2:] == b'\xff\xd9'


def latest_front_jpeg(info):
    """从当前 case 的 0001-*/.../cameras/front/ 取帧号最大的有效 JPEG。

    返回 (data, src)；拿不到返回 (None, reason)。只读，不创建/删除任何文件。
    帧号按文件名数字部分比较（000001037.jpg > 000000999.jpg），不用字典序或 mtime。
    """
    pattern = os.path.join(info['out'], FRAME_GLOB)
    cands = []
    for path in glob.glob(pattern):
        m = FRAME_RE.match(os.path.basename(path))
        if m:
            cands.append((int(m.group(1)), path))
    if not cands:
        return None, 'no-camera-jpeg'
    cands.sort(key=lambda item: item[0])
    frame_no, path = cands[-1]
    src = 'frame-%09d' % frame_no
    try:
        st1 = os.stat(path)
        key = (path, st1.st_size, st1.st_mtime_ns)
        with FRAME_LOCK:
            if FILE_CACHE['key'] == key and FILE_CACHE['data'] is not None:
                return FILE_CACHE['data'], src
        with open(path, 'rb') as fh:
            data = fh.read()
        st2 = os.stat(path)
        # 读写之间文件被改写/删除（半写或 slim 清理）则丢弃本帧。
        if (st2.st_size, st2.st_mtime_ns) != (st1.st_size, st1.st_mtime_ns):
            return None, 'file-changing'
        if not valid_jpeg(data):
            return None, 'bad-jpeg'
        with FRAME_LOCK:
            FILE_CACHE['key'] = key
            FILE_CACHE['data'] = data
        return data, src
    except (OSError, ValueError):
        return None, 'read-error'


def stream_frame():
    """给 MJPEG 流选一帧：当前 case 最新帧 > 内存最后一帧 > 内置占位帧。"""
    info = current_case()
    data, src = (None, 'no-current-case')
    if info:
        data, src = latest_front_jpeg(info)
    if data is None:
        with FRAME_LOCK:
            if LAST_FRAME['data'] is not None:
                return LAST_FRAME['data']
        return PLACEHOLDER_JPEG
    with FRAME_LOCK:
        LAST_FRAME.update(data=data, case=(info or {}).get('case'),
                          src=src, ts=time.time())
    return data


def service_active():
    st = sh(['systemctl', '--user', 'show', '-p', 'ActiveState', '-p', 'SubState',
             '--value', 'ivfc-s2-collect.service'], timeout=6).split()
    return bool(st) and st[0] in ('activating', 'active')


def process_table():
    """pid -> (ppid, args)；只从 ps 读，不依赖 pgrep 正则。"""
    out = sh(['ps', '-eo', 'pid=,ppid=,args='], timeout=8)
    table = {}
    for line in out.splitlines():
        parts = line.strip().split(None, 2)
        if len(parts) < 3:
            continue
        try:
            table[int(parts[0])] = (int(parts[1]), parts[2])
        except ValueError:
            continue
    return table


def find_case_processes(table, info):
    """只找当前 case 的 controller.py 及其后代；主循环 bash 是祖先，不会命中。"""
    case, out = info['case'], info['out']
    controllers = []
    for pid, (_ppid, args) in table.items():
        if 'collect_high_quality.sh' in args:
            continue  # 明确排除主循环
        if 'controller.py' not in args:
            continue
        if '--case %s' % case not in args and '--case=%s' % case not in args:
            continue
        if out not in args:
            continue
        controllers.append(pid)
    if not controllers:
        return [], []

    # 从 controller 向下取全部后代（sdk.host / docker wait 等）。
    children = {}
    for pid, (ppid, _args) in table.items():
        children.setdefault(ppid, []).append(pid)
    descendants = []
    for root_pid in controllers:
        stack = list(children.get(root_pid, []))
        seen = set()
        while stack:
            pid = stack.pop()
            if pid in seen or pid in controllers:
                continue
            seen.add(pid)
            if 'collect_high_quality.sh' in table.get(pid, (0, ''))[1]:
                continue
            descendants.append(pid)
            stack.extend(children.get(pid, []))
    return controllers, descendants


def recorded_containers(info):
    """从当前 case 的 report.json 读取该 case 自己的容器/网络名，严格白名单校验。"""
    names, networks = [], []
    for path in glob.glob(os.path.join(info['out'], '*/report.json')):
        try:
            with open(path, encoding='utf-8', errors='replace') as fh:
                data = json.load(fh)
        except Exception:
            continue
        for name in data.get('containers') or []:
            if isinstance(name, str) and CONTAINER_RE.fullmatch(name):
                names.append(name)
        net = data.get('network')
        if isinstance(net, str) and CONTAINER_RE.fullmatch(net):
            networks.append(net)
    return sorted(set(names)), sorted(set(networks))


def pid_alive(pid):
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False
    except PermissionError:
        return True


def signal_pids(pids, sig):
    done = []
    for pid in pids:
        try:
            os.kill(pid, sig)
            done.append(pid)
        except (ProcessLookupError, PermissionError):
            pass
    return done


def terminate(controllers, descendants):
    """先 SIGTERM controller（它自己会 SIGINT 子进程并清理 docker），再兜底。"""
    actions = []
    sigterm = signal_pids(controllers, signal.SIGTERM)
    if sigterm:
        actions.append('SIGTERM controller: %s' % ','.join(map(str, sigterm)))
    time.sleep(1.0)
    alive_desc = [p for p in descendants if pid_alive(p)]
    if alive_desc:
        signal_pids(alive_desc, signal.SIGTERM)
        actions.append('SIGTERM 子进程: %s' % ','.join(map(str, alive_desc)))
    time.sleep(1.0)
    alive = [p for p in controllers + descendants if pid_alive(p)]
    if alive:
        signal_pids(alive, signal.SIGKILL)
        actions.append('SIGKILL 兜底: %s' % ','.join(map(str, alive)))
    return actions


def cleanup_docker(names, networks):
    removed = []
    for name in names:
        r = subprocess.run(['docker', 'rm', '-f', name], capture_output=True,
                           text=True, timeout=25)
        err = (r.stderr or '').lower()
        if r.returncode == 0 or 'no such container' in err:
            removed.append(name)
        else:
            log('docker rm -f %s 失败: %s' % (name, (r.stderr or '').strip()))
    for net in networks:
        r = subprocess.run(['docker', 'network', 'rm', net], capture_output=True,
                           text=True, timeout=20)
        err = (r.stderr or '').lower()
        if r.returncode == 0 or 'no such network' in err or 'has active endpoints' in err:
            removed.append(net)
    return removed


def write_marker(info, now_iso):
    """在 case 会话目录写新文件 manual_skip.json，不触碰 session.json。"""
    path = os.path.join(info['out'], 'manual_skip.json')
    data = {
        'status': MANUAL_STATUS,
        'driving_status': MANUAL_DRIVING,
        'reason': MANUAL_REASON,
        'source': 'dashboard_button',
        'case': info['case'],
        'idx': '%03d' % info['idx'],
        'total': info['total'],
        'skipped_at': now_iso,
        'note': '本地面板手动跳过；collect_high_quality.sh 主循环将继续下一个 case',
    }
    try:
        tmp = path + '.tmp'
        with open(tmp, 'w', encoding='utf-8') as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, path)
        return True, path
    except Exception as exc:
        log('写会话标记失败: %s' % exc)
        return False, str(exc)


def plan_fields(info):
    try:
        with open(PLAN, encoding='utf-8', errors='replace') as fh:
            for row in csv.DictReader(fh, delimiter='\t'):
                if row.get('case_id', '').strip() == info['case']:
                    return row
    except Exception:
        pass
    return {}


def results_has_manual(case):
    try:
        with open(RESULTS, encoding='utf-8', errors='replace') as fh:
            for line in fh:
                cols = line.rstrip('\n').split('\t')
                if len(cols) >= 8 and cols[1] == case and cols[6] == MANUAL_STATUS:
                    return True
    except Exception:
        pass
    return False


def append_results(info, now_iso):
    """只追加一行，绝不重写/截断已有内容；主循环同样用 >> 追加，互不干扰。"""
    if not os.path.isfile(RESULTS):
        return False, 'results.tsv 不存在'
    if results_has_manual(info['case']):
        return True, 'already_marked'
    row_plan = plan_fields(info)
    out = info['out']
    row = [
        '%03d' % info['idx'], info['case'],
        row_plan.get('scene', ''), row_plan.get('level', ''),
        row_plan.get('town', ''), row_plan.get('category', ''),
        MANUAL_STATUS, MANUAL_DRIVING,
        '0', '0', '0', '0', '0',
        out, out + '.log', MANUAL_REASON, '-',
    ]
    try:
        with open(RESULTS, 'a', encoding='utf-8') as fh:
            fh.write('\t'.join(row) + '\n')
            fh.flush()
            os.fsync(fh.fileno())
        return True, 'appended'
    except Exception as exc:
        log('追加 results.tsv 失败: %s' % exc)
        return False, 'write_error: %s' % exc


def append_collect_log(info, now_iso, status_map):
    line = ('SKIP: manual skip by dashboard button | case=%s idx=%03d/%d | '
            'reason=%s | results=%s marker=%s | at=%s\n' % (
                info['case'], info['idx'], info['total'], MANUAL_REASON,
                status_map.get('results', 'unknown'), status_map.get('marker', 'unknown'),
                now_iso))
    try:
        with open(S2_LOG, 'a', encoding='utf-8') as fh:
            fh.write(line)
            fh.flush()
            os.fsync(fh.fileno())
        return True
    except Exception as exc:
        log('追加 collect_s2_expand.log 失败: %s' % exc)
        return False


def do_skip():
    """执行跳过；返回 (http_status, payload)。"""
    with LOCK:
        info = current_case()
        if not info:
            return 409, dict(ok=False, error='无法从 collect_s2_expand.log 找到当前 case')
        if not service_active():
            return 409, dict(ok=False, error='本地采集服务未运行，拒绝跳过', case=info['case'])
        if not os.path.isdir(info['out']):
            return 409, dict(ok=False, error='当前 case 会话目录不存在: %s' % info['out'],
                             case=info['case'])

        table = process_table()
        controllers, descendants = find_case_processes(table, info)
        if not controllers:
            return 409, dict(
                ok=False, error='没有找到当前 case 的 controller.py（可能已自然结束，日志尚未滚动）',
                case=info['case'], idx=info['idx'])

        # 锁定后再确认一次：若主循环已经切到下一个 case，立刻放弃，避免误杀。
        again = current_case()
        if not again or again['case'] != info['case'] or again['idx'] != info['idx']:
            return 409, dict(ok=False, error='当前 case 已变化（%s -> %s），跳过已取消' % (
                info['case'], (again or {}).get('case')), case=info['case'])

        names, networks = recorded_containers(info)
        now_iso = datetime.datetime.now().astimezone().isoformat(timespec='seconds')

        actions = terminate(controllers, descendants)
        removed = cleanup_docker(names, networks) if (names or networks) else []

        marker_ok, marker_detail = write_marker(info, now_iso)
        results_ok, results_detail = append_results(info, now_iso)
        log_ok = append_collect_log(info, now_iso, dict(
            results=results_detail, marker='ok' if marker_ok else 'failed'))

        summary_parts = [
            'controller/子进程已终止',
            'results.tsv=%s' % results_detail,
            '会话标记=%s' % ('ok' if marker_ok else 'failed'),
            '日志=%s' % ('已同步' if log_ok else '未同步'),
            '主循环继续下一 case',
        ]
        payload = {
            'ok': True,
            'case': info['case'],
            'idx': '%03d' % info['idx'],
            'total': info['total'],
            'reason': MANUAL_REASON,
            'status': MANUAL_STATUS,
            'driving_status': MANUAL_DRIVING,
            'results_synced': bool(results_ok and results_detail == 'appended'),
            'results_detail': results_detail,
            'marker_written': bool(marker_ok),
            'log_synced': bool(log_ok),
            'processes_terminated': controllers + descendants,
            'containers_removed': removed,
            'actions': actions,
            'summary': '；'.join(summary_parts),
            'note': ('跳过已完成。results.tsv 只追加未覆盖；面板会去重主循环随后写入的 '
                     'failed:<rc> 行，skipped 显示 +1。' if results_ok else
                     'results.tsv 未能追加，请查看面板日志行的 results 字段；其余动作仍已执行。'),
        }
        log('SKIP %s idx=%s results=%s marker=%s log=%s containers=%s' % (
            info['case'], payload['idx'], results_detail, marker_ok, log_ok, removed))
        return 200, payload


class Handler(BaseHTTPRequestHandler):
    server_version = 'IVFC-Skip-Server/1.0'

    def _send(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def end_headers(self):
        # 面板是 file:// 打开，需要 CORS；只绑 127.0.0.1，外部机器访问不到。
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header('Content-Length', '0')
        self.end_headers()

    def do_GET(self):
        path = self.path.split('?')[0]
        if path == '/preview/stream.mjpg':
            self._mjpeg_stream()
            return
        if path not in ('/health', '/api/health', '/'):
            self._send(404, dict(ok=False, error='not found'))
            return
        info = current_case()
        self._send(200, dict(
            ok=True, service='ivfc-skip-server', bind='%s:%d' % (HOST, PORT),
            collect_active=service_active(),
            case=(info or {}).get('case'), idx=(info or {}).get('idx'),
            total=(info or {}).get('total'), out=(info or {}).get('out'),
            hint='POST /api/skip 执行本地跳过（面板已做二次确认）'))

    def _mjpeg_stream(self):
        """multipart/x-mixed-replace 实时预览；每帧自带 Content-Length。

        不设置响应级 Content-Length，客户端断开（ BrokenPipe/Reset ）即静默结束，
        不记日志，避免 5FPS 长连接把 journal 刷爆。
        """
        self.send_response(200)
        self.send_header('Content-Type', 'multipart/x-mixed-replace; boundary=frame')
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Connection', 'keep-alive')
        self.end_headers()  # 基类在此追加 CORS 头（面板 file:// 打开）
        try:
            while True:
                data = stream_frame()
                self.wfile.write(
                    b'--frame\r\n'
                    b'Content-Type: image/jpeg\r\n'
                    b'Content-Length: ' + str(len(data)).encode('ascii') + b'\r\n'
                    b'\r\n' + data + b'\r\n')
                self.wfile.flush()
                time.sleep(MJPEG_INTERVAL)
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass

    def do_POST(self):
        if self.path.split('?')[0] != '/api/skip':
            self._send(404, dict(ok=False, error='not found'))
            return
        # 读取并丢弃 body，避免 keep-alive 下残留影响下一次请求。
        try:
            n = int(self.headers.get('Content-Length') or 0)
            if n:
                self.rfile.read(n)
        except Exception:
            pass
        try:
            status, payload = do_skip()
        except Exception as exc:
            log('skip 异常: %r' % exc)
            status, payload = 500, dict(ok=False, error='server error: %s' % exc)
        self._send(status, payload)

    def log_message(self, fmt, *args):
        # 健康检查与 MJPEG 长连接都不记日志，避免 2s 刷新/5FPS 把 journal 刷爆。
        if '/health' in (self.path or '') or '/preview/' in (self.path or ''):
            return
        super().log_message(fmt, *args)


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    server.daemon_threads = True
    log('ivfc-skip-server 启动: http://%s:%d  (GET /health, GET /preview/stream.mjpg, '
        'POST /api/skip)' % (HOST, PORT))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
