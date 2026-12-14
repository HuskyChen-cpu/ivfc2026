#!/usr/bin/env python3
"""IVFC 本地进度面板（自包含 HTML，2 秒自动刷新）。

数据原则：
- 采集：只读本地 collect_s2_expand.log / runs/high-quality-s2-expand/results.tsv / expert.jsonl / features。
- 训练：只读 ssh 工作站，动态发现最新 sft_train_r*.log 与其 --config，不硬编码轮次。
- 同步：本地 data/sft/r10_mixed.jsonl 与工作站 $WS/sft_data/r10_mixed.jsonl 做行数 + md5 + 缺失特征校验。
- 训练曲线：r8 来自 ../docs/training_steps.csv，r10/r11 来自工作站日志；纯 Canvas 离线绘制。
- 缺失值一律写 null，不沿用旧 run 冒充当前。

注意：后台刷新循环由外部维护（当前是 `while true; do python3 gen_progress_html.py; sleep 2; done`）。
本脚本只负责生成 HTML，不启停采集/训练进程。
"""
import csv
import datetime
import glob
import hashlib
import html
import json
import math
import os
import re
import subprocess

OD = '/home/husky/IdeaProjects/ivfc2026/Open_Docker'
STATE = f'{OD}/tools/.progress_state.json'
SYNC_CACHE = f'{OD}/tools/.progress_sync_cache.json'

# BatchMode=yes + ConnectTimeout=8：面板 2 秒刷新，必须快速失败而不是卡住。
# 训练只读工作站，任何命令都不带写操作。
SSH = ['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=8', 'root1@192.168.50.2']
WS = '/home/root1/桌面/autocar/Open_Docker'

LOCAL_R10 = f'{OD}/data/sft/r10_mixed.jsonl'
REMOTE_R10 = f'{WS}/sft_data/r10_mixed.jsonl'
S2_RUN = f'{OD}/autopilot_collect/runs/high-quality-s2-expand'
S2_LOG = f'{OD}/autopilot_collect/collect_s2_expand.log'
# 本地实时画面走 skip_server.py 的只读 MJPEG 流（127.0.0.1:8765），
# 不再从 tools/preview/latest.jpg|png 拷贝静态帧。
MJPEG_URL = 'http://127.0.0.1:8765/preview/stream.mjpg'

CE_RE = re.compile(r'epoch=(\d+)\s+step=(\d+)\s+ce=([\d.]+)\s+l1=([\d.]+)\s+loss=([\d.]+)')
VAL_RE = re.compile(r'validation epoch=(\d+)\s+n=(\d+)\s+ce=([\d.]+)\s+l1=([\d.]+)\s+loss=([\d.]+)')
TRAIN_SPLIT_RE = re.compile(r'train_rows=(\d+)\s+val_rows=(\d+)')
VAL_CASES_RE = re.compile(r'按 case 划分验证集:\s*cases=\[([^\]]*)\]')
START_RE = re.compile(r'^\s*\[(\d+)/(\d+)\]\s+(\S+)')
ISO_RE = re.compile(r'启动:\s*(\S+)')

# docs/training_steps.csv 位于仓库上一级 ivfc2026/docs/，不在 Open_Docker/docs/。
# 三个候选按优先级尝试，是为了兼容本地开发目录与纯仓库部署两种布局。
TRAINING_CSV_CANDIDATES = [
    f'{OD}/docs/training_steps.csv',
    os.path.normpath(f'{OD}/../docs/training_steps.csv'),
    '/home/husky/IdeaProjects/ivfc2026/docs/training_steps.csv',
]
# 只画这三轮：r8 是基线（有 CSV），r10/r11 是当前主线；更早轮次曲线意义不大。
CURVE_RUNS = ('r8', 'r10', 'r11')
CURVE_METRICS = (
    ('ce', 'CE', '#79b8ff'),
    ('l1', 'L1', '#e3b341'),
    ('loss', 'loss', '#ff8b8b'),
)


# --------------------------------------------------------------------------
# 基础工具
# --------------------------------------------------------------------------
def sh(cmd, timeout=12):
    """执行本地 shell 命令，失败/超时一律返回空串。

    面板是 2 秒刷新的只读视图，任何探测失败都不应中断 HTML 生成，
    所以这里吞掉异常、用空串让上层显示 null。
    """
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True,
                              timeout=timeout).stdout.strip()
    except Exception:
        return ''


def esc(s):
    return html.escape(str(s) if s is not None else '')


def to_int(s, default=None):
    try:
        return int(str(s).strip().split()[0])
    except Exception:
        return default


def yaml_value(text, key, default=''):
    m = re.search(r'(?m)^\s*' + re.escape(key) + r'\s*:\s*([^\n#]+)', text or '')
    return m.group(1).strip() if m else default


def md5_file(path):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def fmt_human_secs(seconds):
    if seconds is None or seconds < 0 or not math.isfinite(seconds):
        return 'null'
    seconds = int(seconds)
    if seconds >= 3600:
        return f'{seconds // 3600}h {seconds % 3600 // 60}m {seconds % 60}s'
    if seconds >= 60:
        return f'{seconds // 60}m {seconds % 60}s'
    return f'{seconds}s'


def fmt_size(nbytes):
    try:
        n = float(nbytes)
    except Exception:
        return 'null'
    for unit in ('B', 'KiB', 'MiB', 'GiB'):
        if n < 1024:
            return f'{int(n)} {unit}' if unit == 'B' else f'{n:.1f} {unit}'
        n /= 1024
    return f'{n:.1f} TiB'


def ts_text(epoch):
    try:
        return datetime.datetime.fromtimestamp(float(epoch)).strftime('%Y-%m-%d %H:%M:%S')
    except Exception:
        return 'null'


def task_elapsed(seconds):
    """把秒数写成 Xh Ym，用于采集 ETA。"""
    if seconds is None or seconds < 0 or not math.isfinite(seconds):
        return 'null'
    seconds = int(seconds)
    if seconds >= 3600:
        return f'{seconds // 3600}h {seconds % 3600 // 60}m'
    return f'{max(1, seconds // 60)}m'


# --------------------------------------------------------------------------
# 本地 JSONL（带 mtime/size 缓存，2 秒刷新不重复算 md5）
# --------------------------------------------------------------------------
def _load_cache():
    try:
        with open(SYNC_CACHE) as f:
            return json.load(f)
    except Exception:
        return {}


def _save_cache(cache):
    try:
        os.makedirs(os.path.dirname(SYNC_CACHE), exist_ok=True)
        tmp = SYNC_CACHE + '.tmp'
        with open(tmp, 'w') as f:
            json.dump(cache, f)
        os.replace(tmp, SYNC_CACHE)
    except Exception:
        pass


def local_jsonl_stats(path):
    """返回 rows / missing_bev / md5 / size / mtime；不存在则 exists=False。"""
    if not os.path.isfile(path):
        return dict(exists=False, path=path)
    st = os.stat(path)
    key = f'{path}|{st.st_mtime_ns}|{st.st_size}'
    cache = _load_cache()
    if cache.get('key') == key and isinstance(cache.get('value'), dict):
        return cache['value']
    rows = missing = 0
    try:
        with open(path, encoding='utf-8') as f:
            for line in f:
                if not line.strip():
                    continue
                rows += 1
                try:
                    obj = json.loads(line)
                except Exception:
                    missing += 1
                    continue
                if not obj.get('bev_feature'):
                    missing += 1
        value = dict(exists=True, path=path, rows=rows, missing_bev=missing,
                     md5=md5_file(path), size=st.st_size, mtime=st.st_mtime)
        _save_cache({'key': key, 'value': value})
        return value
    except Exception as exc:
        return dict(exists=True, path=path, rows=None, missing_bev=None,
                    md5=None, size=st.st_size, mtime=st.st_mtime, error=repr(exc))


def line_count(path):
    try:
        with open(path, 'rb') as f:
            return sum(1 for _ in f)
    except Exception:
        return 0


# --------------------------------------------------------------------------
# 远端只读采集：一次 ssh 拿齐训练、同步、资源
# --------------------------------------------------------------------------
# 设计成一次连接跑完所有探测：面板 2 秒刷新一次，多次 ssh 会把工作站
# 连接数打满。日志段统一 `tail -n 4000`，既够画曲线又不至于每次传全量日志。
REMOTE_SCRIPT = r'''
WS="__WS__"
LOG=$(ls -t "$WS"/sft_train_r*.log 2>/dev/null | head -n 1)
TAG=$(basename "$LOG" .log); TAG=${TAG#sft_train_}
PIDF="${LOG%.log}.pid"
PID=$(cat "$PIDF" 2>/dev/null)
echo '@@tag'; echo "$TAG"
echo '@@logpath'; echo "$LOG"
echo '@@pidpath'; echo "$PIDF"
echo '@@pid'; echo "$PID"

CFG=""
if [ -n "$PID" ] && [ -r "/proc/$PID/cmdline" ]; then
  CFG=$(tr '\0' '\n' < "/proc/$PID/cmdline" | awk '/^--config$/{getline; print; exit}')
fi
if [ -z "$CFG" ] || [ ! -f "$CFG" ]; then
  for c in "$WS/third_party/AutoMoT-release/train/configs/ivfc_sft_$TAG.yaml" \
           "$WS/sft_data/ivfc_sft_$TAG.yaml"; do
    if [ -f "$c" ]; then CFG="$c"; break; fi
  done
fi
echo '@@cfgpath'; echo "$CFG"

DATA=""; OUT=""; INIT=""
if [ -n "$CFG" ] && [ -f "$CFG" ]; then
  DATA=$(awk -F': *' '/^data_jsonl:/{print $2; exit}' "$CFG" | sed 's/[[:space:]]*#.*//')
  OUT=$(awk -F': *' '/^output_dir:/{print $2; exit}' "$CFG" | sed 's/[[:space:]]*#.*//')
  INIT=$(awk -F': *' '/^init_lora:/{print $2; exit}' "$CFG" | sed 's/[[:space:]]*#.*//')
fi
echo '@@data'; echo "$DATA"
echo '@@out'; echo "$OUT"
echo '@@init'; echo "$INIT"
echo '@@cfg'; [ -n "$CFG" ] && cat "$CFG" || echo ''
echo '@@rows'; [ -n "$DATA" ] && wc -l < "$DATA" 2>/dev/null || echo ''

echo '@@alive'
if [ -n "$PID" ] && kill -0 "$PID" 2>/dev/null; then echo RUNNING; else echo STOPPED; fi
echo '@@stat'; [ -n "$PID" ] && ps -o etimes=,%cpu=,rss= -p "$PID" 2>/dev/null || echo '-'
echo '@@cmdline'; [ -n "$PID" ] && tr '\0' ' ' < "/proc/$PID/cmdline" 2>/dev/null || echo ''
echo '@@final'; [ -n "$OUT" ] && [ -d "$OUT/final" ] && echo YES || echo NO
echo '@@ckpt'; { [ -n "$OUT" ] && find "$OUT" -maxdepth 1 -type d -name 'ckpt*' 2>/dev/null | wc -l; } || echo 0
echo '@@lorafiles'; [ -n "$OUT" ] && find "$OUT/final" -maxdepth 1 -name '*.safetensors' -printf '%f %s\n' 2>/dev/null || true
echo '@@args'
if [ -n "$OUT" ] && [ -f "$OUT/sft_args.json" ]; then cat "$OUT/sft_args.json"; else echo '__MISSING__'; fi

echo '@@logstart'
B=$(stat -c %W "$LOG" 2>/dev/null); [ "$B" = "0" ] && B=$(stat -c %Y "$LOG" 2>/dev/null)
echo "$B"
echo '@@logmtime'; stat -c %Y "$LOG" 2>/dev/null || echo 0
echo '@@logtail'; tail -n 80 "$LOG" 2>/dev/null
echo '@@ce'; grep -aE 'epoch=[0-9]+ step=[0-9]+ ce=' "$LOG" 2>/dev/null | tail -n 4000
echo '@@meta'; grep -aE '按 case 划分验证集|micro-batch=|已加载上一轮 LoRA' "$LOG" 2>/dev/null | tail -n 12

# 训练曲线：r8 的 val 从历史日志取；r10/r11 的步级曲线从各自日志取。
echo '@@r8ce'; grep -aE 'epoch=[0-9]+ step=[0-9]+ ce=' "$WS/sft_train_r8.log" 2>/dev/null | tail -n 4000 || true
echo '@@r8val'; grep -aE 'validation epoch=' "$WS/sft_train_r8.log" 2>/dev/null || true
echo '@@r8mtime'; stat -c %Y "$WS/sft_train_r8.log" 2>/dev/null || echo 0
echo '@@r10ce'; grep -aE 'epoch=[0-9]+ step=[0-9]+ ce=' "$WS/sft_train_r10.log" 2>/dev/null | tail -n 4000 || true
echo '@@r10val'; grep -aE 'validation epoch=' "$WS/sft_train_r10.log" 2>/dev/null || true
echo '@@r10mtime'; stat -c %Y "$WS/sft_train_r10.log" 2>/dev/null || echo 0
echo '@@r11ce'; grep -aE 'epoch=[0-9]+ step=[0-9]+ ce=' "$WS/sft_train_r11.log" 2>/dev/null | tail -n 4000 || true
echo '@@r11val'; grep -aE 'validation epoch=' "$WS/sft_train_r11.log" 2>/dev/null || true
echo '@@r11mtime'; stat -c %Y "$WS/sft_train_r11.log" 2>/dev/null || echo 0

R10="$WS/sft_data/r10_mixed.jsonl"
echo '@@r10stat'; stat -c '%s %Y' "$R10" 2>/dev/null || echo ''
echo '@@r10rows'; wc -l < "$R10" 2>/dev/null || echo ''
echo '@@r10md5'; md5sum "$R10" 2>/dev/null | awk '{print $1}'
echo '@@r10missing'
python3 - "$R10" <<'PY' 2>/dev/null || echo ''
import json, sys
n = miss = 0
try:
    for line in open(sys.argv[1], encoding='utf-8'):
        if not line.strip():
            continue
        n += 1
        try:
            obj = json.loads(line)
        except Exception:
            miss += 1
            continue
        if not obj.get('bev_feature'):
            miss += 1
    print(miss)
except Exception:
    print('')
PY

echo '@@s2onws'
[ -d "$WS/autopilot_collect/runs/high-quality-s2-expand" ] && echo YES || echo NO
echo '@@s2wsfiles'
find "$WS/autopilot_collect/runs/high-quality-s2-expand" -name '*.pt' 2>/dev/null | wc -l

echo '@@gpu'; nvidia-smi --query-gpu=utilization.gpu,memory.used,memory.total --format=csv,noheader 2>/dev/null || echo ''
echo '@@cpu'; uptime 2>/dev/null | sed 's/.*load average: //'
echo '@@ncpu'; nproc 2>/dev/null
echo '@@mem'; free -h 2>/dev/null | awk 'NR==2{print $3" / "$2}'
echo '@@mempct'; free 2>/dev/null | awk 'NR==2{printf "%.0f", $3/$2*100}'; echo
echo '@@diskroot'; df -h / 2>/dev/null | tail -1
echo '@@diskdata'; df -h "$WS" 2>/dev/null | tail -1
echo '@@datadisk'; [ -n "$DATA" ] && df -h "$DATA" 2>/dev/null | tail -1 || echo ''
'''


def remote_fields(script, timeout=22):
    """通过一次 ssh 执行脚本，按 @@key 分节解析成 dict。

    远端脚本用 `echo '@@name'` 做分隔符；这里把每个 key 后续行拼成多行值。
    返回: {key: 文本}；ssh 失败时返回 {}，上层据此显示 remote_ok=False。
    边界:
        @@ 行之前的内容被忽略；重复 key 会覆盖（以最后一次为准）。
    """
    try:
        proc = subprocess.run(SSH + [script], capture_output=True, text=True, timeout=timeout)
        out = proc.stdout.strip()
    except Exception:
        out = ''
    data, key = {}, None
    for line in out.splitlines():
        if line.startswith('@@'):
            key = line[2:].strip()
            data[key] = []
        elif key is not None:
            data[key].append(line)
    return {k: '\n'.join(v).strip() for k, v in data.items()}


# --------------------------------------------------------------------------
# 解析
# --------------------------------------------------------------------------
def to_float(s):
    try:
        return float(str(s).strip())
    except Exception:
        return None


def parse_ce(text):
    """把训练日志的 `epoch=.. step=.. ce=..` 行解析成按 step 去重的点。

    返回: list[dict]，元素含 epoch/step/ce/l1/loss（数值仍是字符串）。
    去重原因: 断点续训可能重打同一 step，保留后出现的行更接近当前状态。
    """
    pts = {}
    for m in CE_RE.finditer(text or ''):
        ep, st, ce, l1, loss = m.groups()
        pts[int(st)] = dict(epoch=int(ep), step=int(st), ce=ce, l1=l1, loss=loss)
    return [pts[k] for k in sorted(pts)]


def ce_points_numeric(text):
    """把日志 CE 行转成图表用的数值点。"""
    out = []
    for p in parse_ce(text):
        ce, l1, loss = to_float(p['ce']), to_float(p['l1']), to_float(p['loss'])
        if ce is None or l1 is None or loss is None:
            continue
        out.append(dict(step=p['step'], epoch=p['epoch'], ce=ce, l1=l1, loss=loss))
    return out


def parse_validation(text):
    """解析 validation 行，返回按 (epoch, n) 排序的数值 dict 列表。

    任意指标转不成 float 就跳过该行：图表宁缺勿错，避免 NaN 把曲线拉断。
    """
    vals = []
    for m in VAL_RE.finditer(text or ''):
        ep, n, ce, l1, loss = m.groups()
        ce_v, l1_v, loss_v = to_float(ce), to_float(l1), to_float(loss)
        if ce_v is None or l1_v is None or loss_v is None:
            continue
        vals.append(dict(epoch=int(ep), n=int(n), ce=ce_v, l1=l1_v, loss=loss_v))
    vals.sort(key=lambda x: (x['epoch'], x['n']))
    return vals


def find_training_csv():
    for p in TRAINING_CSV_CANDIDATES:
        if os.path.isfile(p):
            return os.path.normpath(p)
    return None


def load_csv_run(path, run='r8'):
    """读取 docs/training_steps.csv 中指定 run 的步级点；保留来源行数统计。"""
    out = dict(path=path, points=[], rows=0, runs={}, mtime=None)
    if not path or not os.path.isfile(path):
        return out
    out['mtime'] = os.path.getmtime(path)
    by_step = {}
    try:
        with open(path, newline='', encoding='utf-8', errors='replace') as f:
            for row in csv.DictReader(f):
                r = (row.get('run') or '').strip()
                if r:
                    out['runs'][r] = out['runs'].get(r, 0) + 1
                out['rows'] += 1
                if r != run:
                    continue
                step = to_int(row.get('step'))
                epoch = to_int(row.get('epoch'))
                ce, l1, loss = (to_float(row.get('ce')), to_float(row.get('l1')),
                                to_float(row.get('loss')))
                if step is None or epoch is None or None in (ce, l1, loss):
                    continue
                by_step[step] = dict(step=step, epoch=epoch, ce=ce, l1=l1, loss=loss)
        out['points'] = [by_step[k] for k in sorted(by_step)]
    except Exception:
        pass
    return out


def build_curve_run(points, val, source, status):
    """把步级点与验证点整理成单轮曲线对象。

    返回 dict:
        latest     : 最后一个 step 的训练点（面板显示当前进度）
        best_val   : 验证 CE 最小的点（选模依据按 CE，不按 loss）
        current_val: 最后一条验证记录
    边界: points/val 为空时对应字段为 None，不伪造 0。
    """
    points = sorted(points, key=lambda p: p['step'])
    val = sorted(val, key=lambda v: (v['epoch'], v['n']))
    latest = points[-1] if points else None
    best_val = min(val, key=lambda v: v['ce']) if val else None
    current_val = val[-1] if val else None
    return dict(points=points, val=val, latest=latest, best_val=best_val,
                current_val=current_val, points_count=len(points),
                val_count=len(val), source=source, status=status)


def parse_iso(text):
    try:
        return datetime.datetime.fromisoformat(text)
    except Exception:
        return None


def parse_s2(run_dir, log_text, now):
    """从 results.tsv + case_plan.tsv + 采集日志解析 S2 扩展采集进度。

    参数:
        run_dir : high-quality-s2-expand 运行目录，可为 None。
        log_text: collect_s2_expand.log 全文（外部每 2 秒重读）。
        now     : 当前 epoch 秒，用于算当前 case 已耗时/ETA。
    返回:
        dict，含 total/done/passed/failed/skipped/other、帧数、平均墙钟、
        fps、当前 case/耗时、ETA、启动时间等；无法解析的字段保持 None。
    边界:
        * restart 会产生重复 idx，墙钟统计按 idx 去重并保留第一段。
        * 已完成 case 的墙钟 = 下一 case 启动 elapsed - 本 case 启动 elapsed；
          最后一个 case 用当前 elapsed 兜底。
        * ETA 会扣掉当前 case 已跑时间，避免重复计入。
    """
    out = dict(total=None, done=0, passed=0, failed=0, skipped=0, other=0,
               frames_passed=0, avg_frames=None, avg_wall=None, fps=None,
               cur_idx=None, cur_case=None, cur_elapsed=None, case_elapsed=None,
               cur_frames=0, eta=None, started_at=None, results_mtime=None,
               start_elapsed=None)
    if not run_dir:
        return out

    results = f'{run_dir}/results.tsv'
    rows = []
    if os.path.isfile(results):
        try:
            out['results_mtime'] = os.path.getmtime(results)
            with open(results, encoding='utf-8', errors='replace') as f:
                for r in csv.DictReader(f, delimiter='\t'):
                    if (r.get('idx') or '').strip():
                        rows.append(r)
        except Exception:
            rows = []

    # 面板「跳过当前 case」按钮会在 results.tsv 只追加一行 skipped:manual_button；
    # 主循环随后仍会按自己的口径再追加一行 failed:<rc>（它不知道手动跳过）。
    # 这里按 case_id 去重：只要存在手动跳过标记，就隐藏该 case 的主循环结果行，
    # 保证 skipped +1 且 done 不重复计数。没有标记时完全不改变原有口径。
    manual_cases = {
        (r.get('case_id') or '').strip()
        for r in rows
        if (r.get('status') or '').strip() == 'skipped:manual_button'
    }
    if manual_cases:
        rows = [r for r in rows
                if (r.get('status') or '').strip() == 'skipped:manual_button'
                or (r.get('case_id') or '').strip() not in manual_cases]

    for r in rows:
        status = (r.get('status') or '').strip()
        driving = (r.get('driving_status') or '').strip()
        if status.startswith('skipped'):
            out['skipped'] += 1
        elif status == 'ok' and driving == 'passed':
            out['passed'] += 1
        elif status == 'ok':
            out['passed'] += 1
        else:
            out['failed'] += 1
    out['done'] = len(rows)
    # 兜底口径：既非 skipped 也非 passed/failed 的行归 other，保证
    # passed+failed+skipped+other == done，面板数字不会对不上。
    out['other'] = max(0, out['done'] - out['passed'] - out['failed'] - out['skipped'])
    frames = []
    for r in rows:
        if (r.get('status') or '').strip() == 'ok':
            f = to_int(r.get('frames'), 0) or 0
            frames.append(f)
    out['frames_passed'] = sum(frames)
    out['avg_frames'] = round(sum(frames) / len(frames)) if frames else None

    plan = f'{run_dir}/case_plan.tsv'
    if os.path.isfile(plan):
        out['total'] = max(0, line_count(plan) - 1)

    starts = []
    started = None
    total = None
    for ln in (log_text or '').splitlines():
        m = START_RE.match(ln)
        if m:
            idx, tot, case = int(m.group(1)), int(m.group(2)), m.group(3)
            total = tot
            e = re.search(r'elapsed=(\d+)s', ln)
            starts.append(dict(idx=idx, case=case, elapsed=int(e.group(1)) if e else None))
            # 每次匹配都覆盖：restart 后当前 case / 启动时间取最后一批
            out['cur_idx'], out['cur_case'] = idx, case
            if e:
                out['start_elapsed'] = int(e.group(1))
        im = ISO_RE.search(ln)
        if im:
            started = parse_iso(im.group(1))
    if total:
        out['total'] = total
    out['started_at'] = started
    if started:
        try:
            out['cur_elapsed'] = max(0, now - started.timestamp())
            out['case_elapsed'] = max(
                0, out['cur_elapsed'] - (out['start_elapsed'] or 0))
        except Exception:
            pass

    # 每个已完成 case 的墙钟耗时 = 下一个 case 的启动 elapsed - 本 case 启动 elapsed。
    # restart 会产生重复 idx；按 idx 去重，保留第一段可用的墙钟。
    idx_frames = {}
    for r in rows:
        if (r.get('status') or '').strip() == 'ok' and \
                (r.get('driving_status') or '').strip() == 'passed':
            idx_frames[to_int(r.get('idx'), -1)] = to_int(r.get('frames'), 0) or 0
    wall_by_idx = {}
    for i, s in enumerate(starts):
        if s['idx'] not in idx_frames or s['elapsed'] is None:
            continue
        if i + 1 < len(starts) and starts[i + 1]['elapsed'] is not None:
            wall = starts[i + 1]['elapsed'] - s['elapsed']
        elif out['cur_elapsed'] is not None:
            wall = out['cur_elapsed'] - s['elapsed']
        else:
            continue
        if wall > 0 and s['idx'] not in wall_by_idx:
            wall_by_idx[s['idx']] = wall
    walls = list(wall_by_idx.values())
    if walls:
        out['avg_wall'] = sum(walls) / len(walls)
        total_frames = sum(idx_frames[i] for i in wall_by_idx if i in idx_frames)
        done_wall = sum(walls)
        if done_wall > 0:
            out['fps'] = total_frames / done_wall
    if out['avg_wall'] and out['total'] is not None and out['done'] < out['total']:
        remain = out['avg_wall'] * (out['total'] - out['done'])
        if out['case_elapsed'] is not None:
            remain -= out['case_elapsed']
        out['eta'] = max(0, remain)

    # 当前 case 的实时 expert.jsonl 行数
    if out['cur_case']:
        matches = glob.glob(f'{run_dir}/*{out["cur_case"]}*/**/evaluation/case/autopilot/expert.jsonl',
                            recursive=True)
        if matches:
            out['cur_frames'] = line_count(max(matches, key=os.path.getmtime))
    return out


def s2_feature_stats(run_dir):
    """返回 (已生成 .pt 数量, 总字节数)，用于显示特征落盘进度/占用。

    .pt 是每帧特征缓存；统计不到时返回 (0, 0)，不抛异常。
    """
    files = glob.glob(f'{run_dir}/features/*/*.pt') if run_dir else []
    total = 0
    for f in files:
        try:
            total += os.path.getsize(f)
        except Exception:
            pass
    return len(files), total


def camera_frame_available(run_dir, case_id=None):
    """只读探测当前 case 是否已有 camera JPEG，供面板显示 null/帧数说明。

    真正的画面由 skip_server.py 的 MJPEG 流负责；这里不拷贝任何文件，
    也不再用 .pt history 末帧冒充当前 case 的实时画面。
    """
    if not run_dir or not case_id:
        return False, 'null（未找到当前 case）'
    try:
        jpgs = glob.glob(f'{run_dir}/*{case_id}*/0001-*/evaluation/case/autopilot/'
                         f'cameras/front/*.jpg')
    except Exception:
        return False, 'null（相机目录不可读）'
    if not jpgs:
        return False, 'null（当前 case 尚无 camera JPEG；流中显示占位帧）'
    return True, f'{len(jpgs)} 帧可用'


# --------------------------------------------------------------------------
# HTML 片段
# --------------------------------------------------------------------------
def metric(k, v, cls=''):
    return (f'<div class="metric{(" " + cls) if cls else ""}">'
            f'<span class="k">{esc(k)}</span><span class="v num">{esc(v)}</span></div>')


def pbar(pct, label='', cls=''):
    pct = max(0, min(100, int(pct or 0)))
    return (f'<div class="pbar {cls}"><div class="fill" style="width:{pct}%"></div>'
            f'<span>{esc(label or (str(pct) + "%"))}</span></div>')


def badge(text, kind='blue'):
    return f'<span class="badge {kind}">{esc(text)}</span>'


def copy_btn(text, label='复制'):
    enc = html.escape(str(text), quote=True).replace('\n', '&#10;')
    return (f'<button class="btn-copy" type="button" data-copy="{enc}" '
            f"onclick=\"copyText(this.getAttribute('data-copy'),this)\">{esc(label)}</button>")


def panel(title, body, badge_text='', badge_kind='blue', wide=False, dot_kind='blue'):
    cls = 'panel wide' if wide else 'panel'
    b = badge(badge_text, badge_kind) if badge_text else ''
    return (f'<div class="{cls}"><h2><span class="dot {dot_kind}"></span>{esc(title)}'
            f'<span class="badge-slot">{b}</span></h2><div class="panel-body">{body}</div></div>')


def section(name, panels):
    return (f'<div class="section" id="sec-{name}"><div class="section-grid">'
            + ''.join(panels) + '</div></div>')


def source_line(*items):
    """每块底部的更新时间 / 数据源路径。"""
    rows = ''.join(
        f'<div class="src-row"><span>{esc(k)}</span><code>{esc(v)}</code></div>'
        for k, v in items)
    return f'<div class="sources">{rows}</div>'


CSS = r'''
*{box-sizing:border-box}
body{margin:0;padding:26px;background:#0e1014;color:#e8eef5;
     font-family:"Segoe UI",-apple-system,BlinkMacSystemFont,"Microsoft YaHei",sans-serif;
     font-size:13px;display:flex;justify-content:center}
.window{width:min(1560px,100%);background:#191b20;border:1px solid #343a44;border-radius:12px;
        box-shadow:0 24px 70px rgba(0,0,0,.65);overflow:hidden}
.titlebar{height:42px;background:linear-gradient(180deg,#262a31,#202329);display:flex;align-items:center;
          padding:0 16px;border-bottom:1px solid #383d46;user-select:none}
.dots{display:flex;gap:8px;width:110px;flex:none}
.dots i{width:12px;height:12px;border-radius:50%;display:block}
.dots .r{background:#ff5f56}.dots .y{background:#ffbd2e}.dots .g{background:#27c93f}
.title{flex:1;text-align:center;font-size:13px;font-weight:600;color:#cfd8e3;letter-spacing:.3px}
.winbtns{width:110px;text-align:right;color:#9aa4b2;font-size:15px;letter-spacing:10px;flex:none}
.app{display:flex;min-height:720px}
.sidebar{width:176px;flex:none;background:#16181d;border-right:1px solid #30353e;padding:14px 10px}
.brand{font-size:10px;color:#6f7b8a;letter-spacing:1.5px;text-transform:uppercase;
       padding:6px 10px 14px;border-bottom:1px solid #2a2f37;margin-bottom:10px}
.nav{display:flex;align-items:center;gap:9px;padding:9px 11px;margin:3px 0;border-radius:7px;
     color:#9aa4b2;font-size:13px;cursor:pointer;user-select:none}
.nav .ico{width:17px;text-align:center;font-size:15px}
.nav:hover{background:#242b35;color:#dbe5f0}
.nav.active{background:#2a3a52;color:#8fc4ff;box-shadow:inset 3px 0 0 #4b9bff}
.sidefoot{margin-top:24px;padding:10px 12px;color:#626d7b;font-size:11px;line-height:1.7;
          border-top:1px solid #2a2f37}
.main{flex:1;min-width:0;display:flex;flex-direction:column}
.toolbar{display:flex;align-items:center;gap:10px;padding:11px 18px;background:#1d2026;
         border-bottom:1px solid #30353e;flex-wrap:wrap}
.toolbar h1{font-size:17px;margin:0;color:#f0f4f8;font-weight:600}
.toolbar .spacer{flex:1}
.pill{background:#252a32;border:1px solid #39404b;border-radius:999px;padding:4px 11px;
      color:#9fb0c3;font-size:11px;white-space:nowrap}
.pill.live{color:#7ee787;border-color:#2b5c41;background:#16281f}
.content{padding:16px 18px;flex:1}
.section{display:none}
.section.active{display:block}
.section-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(380px,1fr));
              gap:14px;align-content:start}
.panel{background:#1e2127;border:1px solid #343a44;border-radius:9px;overflow:hidden;
       box-shadow:0 3px 12px rgba(0,0,0,.22);min-width:0}
.panel h2{font-size:13px;margin:0;padding:10px 13px;background:#24282f;border-bottom:1px solid #343a44;
          color:#dbe5f0;font-weight:600;display:flex;align-items:center;gap:8px}
.panel h2 .dot{width:8px;height:8px;border-radius:50%;background:#4b9bff;flex:none}
.panel h2 .dot.green{background:#3fb950}.panel h2 .dot.red{background:#f85149}
.panel h2 .dot.yellow{background:#d29922}
.panel h2 .badge-slot{margin-left:auto}
.panel-body{padding:13px}
.big{font-size:26px;font-weight:650;color:#7ee787;margin:1px 0 5px;letter-spacing:.3px;
     font-variant-numeric:tabular-nums}
.big small{font-size:13px;color:#8b98a8;font-weight:400}
.badge{display:inline-block;padding:3px 9px;border-radius:5px;font-size:11px;font-weight:600;white-space:nowrap}
.badge.green{background:#173523;color:#56d364;border:1px solid #2c6142}
.badge.blue{background:#17293d;color:#79b8ff;border:1px solid #2d5580}
.badge.yellow{background:#3a2f19;color:#e3b341;border:1px solid #6b5626}
.badge.red{background:#3a1f22;color:#ff8b8b;border:1px solid #6b3639}
.badge.gray{background:#282c33;color:#9aa4b2;border:1px solid #414852}
.table-wrap{width:100%;max-width:100%;overflow-x:auto}
table{width:100%;border-collapse:collapse;font-size:12px}
th{position:sticky;top:0;background:#2b3038;color:#a8b5c4;text-align:left;font-weight:600;
   padding:8px 9px;border-bottom:1px solid #414852;white-space:nowrap}
td{padding:8px 9px;border-bottom:1px solid #2d323a;color:#d3dce6;vertical-align:middle}
tbody tr:hover{background:#28313d}
tbody tr:last-child td{border-bottom:none}
.name{color:#eaf1f8;font-weight:600}
.mono{font-family:Consolas,"Cascadia Mono",monospace;font-size:11px}
.num{font-variant-numeric:tabular-nums}
th.r,td.r{text-align:right}
.dim{color:#8794a5}
.pbar{position:relative;height:16px;background:#14171b;border:1px solid #39404a;border-radius:3px;
      min-width:100px;overflow:hidden;margin:9px 0}
.pbar .fill{height:100%;background:linear-gradient(90deg,#1f6feb,#3fb950);transition:width .5s}
.pbar.warn .fill{background:linear-gradient(90deg,#9e6a03,#d29922)}
.pbar span{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;
           color:#fff;font-size:10px;font-weight:700;text-shadow:0 1px 2px #000}
.metric{display:flex;justify-content:space-between;gap:12px;padding:6px 0;
        border-bottom:1px solid #2b3038;font-size:12px}
.metric:last-child{border-bottom:none}
.metric .k{color:#97a4b4;white-space:nowrap;flex:none}
.metric .v{color:#e8eef5;text-align:right;overflow-wrap:anywhere;min-width:0}
pre{white-space:pre-wrap;word-break:break-all;font-family:Consolas,"Cascadia Mono",monospace;
    font-size:11px;color:#9fb0c3;background:#14171b;border:1px solid #2d323a;border-radius:6px;
    padding:10px;max-height:190px;overflow:auto;margin:11px 0 0;line-height:1.5}
.thumb{display:block;width:100%;border-radius:6px;margin:8px 0 10px;border:1px solid #39404a;
       background:#0b0d10;min-height:120px;object-fit:contain;max-height:420px}
.statusbar{display:flex;align-items:center;gap:16px;padding:8px 16px;background:#23272e;
           border-top:1px solid #383d46;color:#8592a2;font-size:11px;flex-wrap:wrap}
.statusbar .ok{color:#56d364}
.statusbar .spacer{flex:1}
.wide{grid-column:1/-1}
.btn-copy{background:#2a3038;border:1px solid #414852;color:#9fb0c3;border-radius:5px;
          padding:5px 10px;font-size:11px;cursor:pointer;white-space:nowrap;font-family:inherit}
.btn-copy:hover{background:#34404f;color:#dbe5f0}
.btn-copy.copied{background:#173523;color:#56d364;border-color:#2c6142}
/* 本地采集跳过按钮：仅出现在本地面板，二次确认后调用 127.0.0.1:8765 */
.btn-skip{background:#3a2326;border:1px solid #6b3639;color:#ff9b9b;border-radius:5px;
          padding:5px 10px;font-size:11px;cursor:pointer;white-space:nowrap;font-family:inherit}
.btn-skip:hover{background:#4d2a2e;color:#ffc0c0}
.btn-skip.armed{background:#5c4318;border-color:#b5862b;color:#ffd77a;
                animation:skipPulse 1s ease-in-out infinite alternate}
.btn-skip:disabled{opacity:.45;cursor:not-allowed}
@keyframes skipPulse{from{box-shadow:0 0 0 0 rgba(255,187,46,.35)}
                     to{box-shadow:0 0 0 5px rgba(255,187,46,0)}}
.skip-note{font-size:10px;color:#c99;max-width:360px;overflow-wrap:anywhere;line-height:1.35}
.trend-wrap{background:#16191e;border:1px solid #30353e;border-radius:7px;padding:10px 12px;margin-bottom:12px}
.trend-svg{width:100%;height:210px;display:block}
.legend{display:flex;flex-wrap:wrap;gap:14px;margin-top:8px;font-size:11px;color:#9fb0c3}
.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:5px;vertical-align:-1px}
.trend-note{color:#6f7b8a;font-size:10px;margin-top:6px}
.callout{border-radius:6px;padding:9px 11px;margin:9px 0;font-size:12px;line-height:1.55}
.callout.ok{background:#14261c;border:1px solid #2b5c41;color:#8ee79a}
.callout.warn{background:#2e2716;border:1px solid #6b5626;color:#e7c565}
.callout.bad{background:#321c1f;border:1px solid #6b3639;color:#ff9b9b}
.callout.info{background:#17293d;border:1px solid #2d5580;color:#9ecbff}
.sources{margin-top:11px;padding-top:8px;border-top:1px dashed #333942;font-size:10px;color:#727f8f}
.src-row{display:flex;gap:8px;justify-content:space-between;padding:2px 0}
.src-row span{flex:none;white-space:nowrap}
.src-row code{font-family:Consolas,"Cascadia Mono",monospace;color:#8d9bad;
              overflow-wrap:anywhere;text-align:right;min-width:0}
.kv-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(180px,1fr));gap:8px}
.kv{background:#191c21;border:1px solid #2e343d;border-radius:6px;padding:8px 10px}
.kv .k{color:#8794a5;font-size:10px;text-transform:uppercase;letter-spacing:.5px}
.kv .v{font-size:16px;font-family:Consolas,"Cascadia Mono",monospace;margin-top:3px;
       font-variant-numeric:tabular-nums}
.curve-controls{display:flex;align-items:center;gap:10px;flex-wrap:wrap;margin-bottom:10px}
.curve-tabs{display:flex;gap:5px;background:#14171b;border:1px solid #343a44;border-radius:7px;padding:3px}
.run-btn{background:transparent;border:1px solid transparent;color:#9aa4b2;border-radius:5px;
         padding:5px 11px;font:600 12px Consolas,monospace;cursor:pointer}
.run-btn:hover{background:#242b35;color:#dbe5f0}
.run-btn.active{background:#2a3a52;border-color:#3e5f8a;color:#8fc4ff}
.curve-note{color:#8794a5;font-size:11px}
.curve-summary{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:8px;margin:8px 0 12px}
.curve-kv{background:#191c21;border:1px solid #2e343d;border-radius:6px;padding:8px 10px;min-width:0}
.curve-kv .k{color:#8794a5;font-size:10px;text-transform:uppercase;letter-spacing:.5px}
.curve-kv .v{font:600 12px Consolas,"Cascadia Mono",monospace;color:#e8eef5;margin-top:3px;
             overflow-wrap:anywhere;font-variant-numeric:tabular-nums}
.curve-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}
.chart-card{background:#191c21;border:1px solid #2e343d;border-radius:7px;padding:9px 10px 7px;min-width:0}
.chart-card h3{margin:0 0 1px;font-size:12px;color:#dbe5f0;font-weight:600;display:flex;gap:7px;align-items:center}
.chart-card h3 .swatch{width:8px;height:8px;border-radius:2px;display:inline-block}
.chart-sub{font-size:10px;color:#6f7b8a;margin-bottom:4px}
.chart-card canvas{display:block;width:100%;height:190px}
.chart-foot{font-size:10px;color:#6f7b8a;margin-top:3px;font-family:Consolas,monospace;
            font-variant-numeric:tabular-nums;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.counts{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:4px}
.count{flex:1;min-width:92px;background:#191c21;border:1px solid #2e343d;border-radius:6px;padding:8px 10px}
.count .n{font-size:20px;font-weight:650;font-family:Consolas,monospace;font-variant-numeric:tabular-nums}
.count .l{font-size:10px;color:#8794a5;margin-top:1px}
.c-green{color:#56d364}.c-red{color:#ff8b8b}.c-yellow{color:#e3b341}.c-blue{color:#79b8ff}.c-gray{color:#9aa4b2}
@media (max-width:900px){
  body{padding:8px}
  .window{border-radius:8px}
  .titlebar{height:38px}.winbtns{width:auto;letter-spacing:5px}
  .app{flex-direction:column;min-height:0}
  .sidebar{width:100%;display:flex;gap:4px;overflow-x:auto;padding:8px;border-right:none;
           border-bottom:1px solid #30353e}
  .brand{display:none}.sidefoot{display:none}
  .nav{white-space:nowrap;padding:7px 10px;margin:0;font-size:12px}
  .nav .ico{display:none}
  .toolbar{padding:9px 12px}.toolbar h1{font-size:15px}
  .content{padding:11px}
  .section-grid{grid-template-columns:1fr;gap:11px}
  .panel-body{padding:11px}
  .big{font-size:22px}
  .sources .src-row{flex-direction:column;gap:1px}
  .sources .src-row code{text-align:left}
  .overview-table th:nth-child(5),.overview-table td:nth-child(5),
  .overview-table th:nth-child(6),.overview-table td:nth-child(6){display:none}
  .overview-table{min-width:0}
  .overview-table td,.overview-table th{padding:7px 6px}
  .sync-table th:nth-child(5),.sync-table td:nth-child(5),
  .sync-table th:nth-child(6),.sync-table td:nth-child(6){display:none}
  .sync-table{table-layout:fixed}
  .sync-table th{white-space:normal}
  .sync-table th:nth-child(1),.sync-table td:nth-child(1){width:34%}
  .sync-table th:nth-child(2),.sync-table td:nth-child(2){width:15%;white-space:nowrap}
  .sync-table th:nth-child(3),.sync-table td:nth-child(3){width:29%}
  .sync-table th:nth-child(4),.sync-table td:nth-child(4){width:22%}
  .sync-table td{overflow-wrap:anywhere;word-break:break-word}
  .sync-table td.mono{overflow-wrap:anywhere}
  .curve-summary{grid-template-columns:1fr}
  .curve-grid{grid-template-columns:1fr}
  .chart-card canvas{height:170px}
  .statusbar{display:none}
}
'''

JS = r'''
var HISTORY_KEY='__HISTORY_KEY__';
var SECTION_KEY='__SECTION_KEY__';
function safeGet(k,fb){try{var v=localStorage.getItem(k);return v?JSON.parse(v):fb;}catch(e){return fb;}}
function safeSet(k,v){try{localStorage.setItem(k,JSON.stringify(v));}catch(e){}}
function safeSetStr(k,v){try{localStorage.setItem(k,v);}catch(e){}}

var KEYS=['gpu','vram','cpu','ram'];
var hist=safeGet(HISTORY_KEY,null);
if(!hist||typeof hist!=='object')hist={};
KEYS.forEach(function(k){
  if(!Array.isArray(hist[k]))hist[k]=[];
  var v=Number(CURRENT[k]); if(!isFinite(v))v=0;
  hist[k].push(Math.max(0,Math.min(100,v)));
  if(hist[k].length>60)hist[k]=hist[k].slice(-60);
});
safeSet(HISTORY_KEY,hist);

function drawTrend(){
  var svg=document.getElementById('trend');if(!svg)return;
  var W=900,H=210,s='';
  var colors={gpu:'#56d364',vram:'#79b8ff',cpu:'#e3b341',ram:'#bc8cff'};
  var names={gpu:'GPU 利用率',vram:'显存占用',cpu:'CPU',ram:'内存'};
  for(var g=0;g<=100;g+=25){var y=H-(g/100)*H;
    s+='<line x1="0" y1="'+y+'" x2="'+W+'" y2="'+y+'" stroke="#2d323a" stroke-width="1"/>';
    s+='<text x="4" y="'+(y-4)+'" fill="#626d7b" font-size="10">'+g+'%</text>';}
  KEYS.forEach(function(k){
    var a=hist[k]||[];if(!a.length)return;
    var pts=a.map(function(v,i){var x=a.length===1?0:(i*W/(a.length-1));
      return x.toFixed(1)+','+(H-(v/100)*H).toFixed(1);}).join(' ');
    s+='<polyline points="'+pts+'" fill="none" stroke="'+colors[k]+'" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>';
  });
  svg.innerHTML=s;
  var lg=document.getElementById('legend');
  if(lg)lg.innerHTML=KEYS.map(function(k){return '<span><i style="background:'+colors[k]+'"></i>'+names[k]+' '+Math.round(CURRENT[k])+'% ('+((hist[k]||[]).length)+' 点)</span>';}).join('');
}
drawTrend();

(function(){
  var secs=[].slice.call(document.querySelectorAll('.section'));
  var navs=[].slice.call(document.querySelectorAll('.nav'));
  window.showSection=function(id,remember){
    var ok=false;
    secs.forEach(function(s){var on=s.id==='sec-'+id;s.classList.toggle('active',on);if(on)ok=true;});
    navs.forEach(function(n){n.classList.toggle('active',n.getAttribute('data-sec')===id);});
    if(ok&&remember!==false)safeSetStr(SECTION_KEY,id);
  };
  navs.forEach(function(n){n.addEventListener('click',function(){showSection(n.getAttribute('data-sec'));});});
  var saved=null;try{saved=localStorage.getItem(SECTION_KEY);}catch(e){}
  showSection(saved||'overview');
})();

window.copyText=function(text,btn){
  function finish(ok){
    if(!btn)return;
    if(!btn.dataset.orig)btn.dataset.orig=btn.textContent;
    btn.textContent=ok?'已复制 ✓':'复制失败';
    btn.classList.add('copied');
    setTimeout(function(){btn.textContent=btn.dataset.orig;btn.classList.remove('copied');},1400);
  }
  function fallback(){
    try{
      var ta=document.createElement('textarea');ta.value=text;
      ta.style.position='fixed';ta.style.top='-9999px';document.body.appendChild(ta);
      ta.focus();ta.select();var ok=document.execCommand('copy');
      document.body.removeChild(ta);finish(ok);
    }catch(e){finish(false);}
  }
  if(navigator.clipboard&&navigator.clipboard.writeText){
    navigator.clipboard.writeText(text).then(function(){finish(true);},fallback);
  }else fallback();
};

// SKIP_JS_START 本地采集跳过按钮（只在本地面板保留；工作站面板生成时会整段剥除）
(function(){
  var btn=document.getElementById('skip-case-btn');
  if(!btn)return;
  var note=document.getElementById('skip-note');
  var PEND_KEY='ivfc_skip_pending_v1', RES_KEY='ivfc_skip_result_v1', TTL=20000;
  function setNote(text,color){if(note){note.textContent=text;note.style.color=color||'#c99';}}
  function arm(){
    btn.classList.add('armed');
    btn.textContent='⚠ 再次点击确认跳过';
    safeSet(PEND_KEY,{case:btn.getAttribute('data-case'),ts:Date.now()});
    setNote('第一次点击：待确认（20 秒内有效，页面刷新不会丢失）。','#ffd77a');
  }
  function disarm(){
    btn.classList.remove('armed');
    btn.textContent='⏭ 跳过当前 case';
    try{localStorage.removeItem(PEND_KEY);}catch(e){}
  }
  var pend=safeGet(PEND_KEY,null);
  if(pend&&pend.case===btn.getAttribute('data-case')&&Date.now()-pend.ts<TTL)arm();else disarm();
  var last=safeGet(RES_KEY,null);
  if(last&&Date.now()-last.ts<12000)setNote(last.text,String(last.text).indexOf('已跳过')===0?'#7ee787':'#ff9b9b');
  btn.addEventListener('click',function(){
    if(btn.disabled)return;
    if(!btn.classList.contains('armed')){arm();return;}
    if(!window.confirm('确定跳过当前 case '+(btn.getAttribute('data-case')||'')+' 吗？\n\n'
      +'只终止本地采集的这一次 case，主循环会自动继续下一个 case；不会影响工作站。')){
      disarm();setNote('已取消跳过','#8b97a8');return;
    }
    btn.disabled=true;setNote('正在请求本地跳过服务…','#9ecbff');
    fetch('http://127.0.0.1:8765/api/skip',{method:'POST',cache:'no-store',credentials:'omit'})
      .then(function(r){return r.json();})
      .then(function(d){
        if(d&&d.ok){
          var t='已跳过 '+d.case+' · '+(d.summary||'');
          safeSet(RES_KEY,{text:t,ts:Date.now()});setNote(t,'#7ee787');
        }else{
          var e='跳过失败：'+((d&&d.error)||'服务无响应');
          safeSet(RES_KEY,{text:e,ts:Date.now()});setNote(e,'#ff9b9b');
        }
        disarm();
      })
      .catch(function(err){
        var t='跳过服务不可用（ivfc-skip-server.service 是否在运行？）：'+err.message;
        safeSet(RES_KEY,{text:t,ts:Date.now()});setNote(t,'#ff9b9b');disarm();
      })
      .finally(function(){btn.disabled=false;});
  });
})();
// SKIP_JS_END

// ---- 训练曲线：纯 Canvas，无外部依赖 ----
var CURVES_DATA=null;
var CURVE_RUN='r11';
function curveSetText(id,text){
  var el=document.getElementById(id); if(el)el.textContent=text;
}
function fmtCurve(v,axis){
  if(v===null||v===undefined||!isFinite(v))return 'null';
  var a=Math.abs(v);
  if(axis){
    if(a>=100)return v.toFixed(0);
    if(a>=10)return v.toFixed(1);
    if(a>=1)return v.toFixed(2);
    return v.toFixed(3);
  }
  if(a>=100)return v.toFixed(2);
  return v.toFixed(4);
}
function curveLatestText(d){
  if(!d||!d.latest)return 'null';
  var p=d.latest;
  return 'step '+p.step+' · CE '+fmtCurve(p.ce)+' · L1 '+fmtCurve(p.l1)+' · loss '+fmtCurve(p.loss);
}
function curveBestText(d){
  if(!d||!d.best_val)return 'null';
  var p=d.best_val;
  return 'CE '+fmtCurve(p.ce)+' · L1 '+fmtCurve(p.l1)+' · loss '+fmtCurve(p.loss)+
         ' · epoch '+p.epoch+' · n='+p.n;
}
function curveCurrentText(d){
  if(!d||!d.current_val)return 'null';
  var p=d.current_val;
  return 'CE '+fmtCurve(p.ce)+' / L1 '+fmtCurve(p.l1)+'（epoch '+p.epoch+' · n='+p.n+'）';
}
function updateCurveSummary(run){
  var d=CURVES_DATA&&CURVES_DATA.runs?CURVES_DATA.runs[run]:null;
  curveSetText('curve-latest',curveLatestText(d));
  curveSetText('curve-best-val',curveBestText(d));
  curveSetText('curve-current-val',curveCurrentText(d));
  curveSetText('curve-run-status',d?d.status:'null');
  curveSetText('curve-count',d?(d.points_count+' 训练步 · '+d.val_count+' val'):'null');
  curveSetText('curve-source',d?d.source:'null');
  curveSetText('curve-val-source',d?d.val_source:'null');
  ['ce','l1','loss'].forEach(function(key){
    var p=d&&d.latest;
    curveSetText('curve-foot-'+key,p?('latest step '+p.step+' = '+fmtCurve(p[key])):'no data');
  });
}
function drawCurveChart(key,label,color,data){
  var canvas=document.querySelector('canvas[data-chart="'+key+'"]');
  if(!canvas)return;
  var rect=canvas.getBoundingClientRect();
  var W=Math.max(240,Math.round(rect.width||canvas.parentElement.clientWidth||300));
  var H=Math.round(rect.height||190);
  var dpr=Math.min(2,window.devicePixelRatio||1);
  canvas.width=W*dpr; canvas.height=H*dpr;
  var ctx=canvas.getContext('2d');
  ctx.setTransform(dpr,0,0,dpr,0,0);
  ctx.clearRect(0,0,W,H);

  var pts=(data&&data.points?data.points:[]).filter(function(p){
    return p&&isFinite(p[key]);
  });
  if(!pts.length){
    ctx.fillStyle='#6f7b8a';ctx.font='11px Consolas,monospace';
    ctx.fillText('no data',12,22);
    return;
  }
  var m={l:48,r:12,t:16,b:24};
  var xmax=0,ymin=Infinity,ymax=-Infinity;
  pts.forEach(function(p){
    if(p.step>xmax)xmax=p.step;
    var v=Number(p[key]);
    if(v<ymin)ymin=v;
    if(v>ymax)ymax=v;
  });
  if(!isFinite(ymin)||!isFinite(ymax))return;
  var dataMin=ymin;
  var pad=(ymax-ymin)*0.08;
  if(pad<=0)pad=Math.max(0.001,Math.abs(ymax)*0.1);
  ymin-=pad; ymax+=pad;
  if(dataMin>=0)ymin=0;
  else if(ymin>0&&ymin<ymax*0.2)ymin=0;
  var xspan=xmax||1;
  var yspan=(ymax-ymin)||1;
  function X(v){return m.l+(v/xspan)*(W-m.l-m.r);}
  function Y(v){return m.t+(ymax-v)/yspan*(H-m.t-m.b);}

  ctx.font='9px Consolas,"Cascadia Mono",monospace';
  ctx.textBaseline='middle';
  for(var i=0;i<=4;i++){
    var v=ymin+yspan*i/4;
    var y=Y(v);
    ctx.strokeStyle='#2d323a';ctx.lineWidth=1;
    ctx.beginPath();ctx.moveTo(m.l,y);ctx.lineTo(W-m.r,y);ctx.stroke();
    ctx.fillStyle='#727f8f';ctx.textAlign='right';
    ctx.fillText(fmtCurve(v,true),m.l-6,y);
  }
  ctx.textAlign='center';ctx.textBaseline='top';
  for(var j=0;j<=4;j++){
    var xv=xspan*j/4;
    var x=X(xv);
    ctx.fillStyle='#727f8f';
    ctx.fillText(String(Math.round(xv)),x,H-m.b+6);
  }
  // 横轴即 step；不额外画文字，避免与最右侧刻度重叠。

  // epoch 分界线
  var prevEpoch=null;
  pts.forEach(function(p){
    if(prevEpoch!==null&&p.epoch!==prevEpoch){
      var x=X(p.step);
      ctx.strokeStyle='#3b4350';ctx.setLineDash([3,4]);ctx.lineWidth=1;
      ctx.beginPath();ctx.moveTo(x,m.t);ctx.lineTo(x,H-m.b);ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle='#6f7b8a';ctx.textAlign='left';ctx.textBaseline='top';
      ctx.fillText('ep'+p.epoch,x+3,m.t-1);
    }
    prevEpoch=p.epoch;
  });

  ctx.beginPath();
  pts.forEach(function(p,i){
    var x=X(p.step),y=Y(Number(p[key]));
    if(i===0)ctx.moveTo(x,y);else ctx.lineTo(x,y);
  });
  ctx.strokeStyle=color;ctx.lineWidth=2;ctx.lineJoin='round';ctx.lineCap='round';ctx.stroke();

  if(pts.length<=180){
    ctx.fillStyle=color;ctx.globalAlpha=0.55;
    pts.forEach(function(p){ctx.beginPath();ctx.arc(X(p.step),Y(Number(p[key])),1.7,0,Math.PI*2);ctx.fill();});
    ctx.globalAlpha=1;
  }
  var last=pts[pts.length-1];
  var lx=X(last.step),ly=Y(Number(last[key]));
  ctx.fillStyle=color;ctx.beginPath();ctx.arc(lx,ly,3.2,0,Math.PI*2);ctx.fill();
  ctx.fillStyle='#e8eef5';ctx.font='10px Consolas,monospace';ctx.textAlign='right';
  ctx.textBaseline='bottom';
  var labelText=fmtCurve(last[key]);
  var lx2=Math.min(W-m.r,Math.max(m.l+30,lx));
  ctx.fillText(labelText,lx2,Math.max(12,ly-6));
}
function drawCurveRun(run){
  if(!CURVES_DATA||!CURVES_DATA.runs||!CURVES_DATA.runs[run])run=CURVES_DATA?CURVES_DATA.default:'r11';
  CURVE_RUN=run;
  var d=CURVES_DATA.runs[run];
  var tabs=document.querySelectorAll('.run-btn[data-run]');
  for(var i=0;i<tabs.length;i++){
    var on=tabs[i].getAttribute('data-run')===run;
    tabs[i].classList.toggle('active',on);
    tabs[i].setAttribute('aria-pressed',on?'true':'false');
  }
  updateCurveSummary(run);
  drawCurveChart('ce','CE','#79b8ff',d);
  drawCurveChart('l1','L1','#e3b341',d);
  drawCurveChart('loss','loss','#ff8b8b',d);
  safeSetStr('ivfc_curve_run_v1',run);
}
window.drawCurveRun=drawCurveRun;
(function(){
  var node=document.getElementById('curve-data');if(!node)return;
  try{CURVES_DATA=JSON.parse(node.textContent);}catch(e){CURVES_DATA=null;}
  if(!CURVES_DATA)return;
  var tabs=document.querySelectorAll('.run-btn[data-run]');
  for(var i=0;i<tabs.length;i++){
    tabs[i].addEventListener('click',function(){
      drawCurveRun(this.getAttribute('data-run'));
    });
  }
  var saved=null;try{saved=localStorage.getItem('ivfc_curve_run_v1');}catch(e){}
  var run=(saved&&CURVES_DATA.runs[saved])?saved:(CURVES_DATA.default||'r11');
  drawCurveRun(run);
  // 曲线区块默认隐藏时 canvas 宽度为 0；切到 curves 或窗口变化时重绘。
  var origShow=window.showSection;
  if(origShow){
    window.showSection=function(id,remember){
      origShow(id,remember);
      if(id==='curves')setTimeout(function(){drawCurveRun(CURVE_RUN);},0);
    };
  }
  var active=document.querySelector('.section.active');
  if(active&&active.id==='sec-curves')setTimeout(function(){drawCurveRun(CURVE_RUN);},0);
  var rt=null;
  window.addEventListener('resize',function(){
    if(rt)clearTimeout(rt);
    rt=setTimeout(function(){drawCurveRun(CURVE_RUN);},120);
  });
})();
'''


# --------------------------------------------------------------------------
# 主构建
# --------------------------------------------------------------------------
def build_html(variant='local'):
    """生成整页进度面板 HTML 字符串（不写文件）。

    参数:
        variant: 'local' 生成本地面板；其它值把标题/history key 换成工作站版本。
    返回:
        自包含 HTML（CSS/JS 内联，无外部依赖，可离线打开）。
    数据来源:
        本地日志/结果 + 一次远端 ssh；任何来源缺失都渲染 null，不沿用上一轮数值。
    """
    now_dt = datetime.datetime.now()
    now = now_dt.strftime('%Y-%m-%d %H:%M:%S')
    now_epoch = now_dt.timestamp()

    # ---------- 本地采集 ----------
    try:
        with open(S2_LOG, encoding='utf-8', errors='replace') as f:
            s2_log = f.read()
    except Exception:
        s2_log = ''
    s2_log_mtime = os.path.getmtime(S2_LOG) if os.path.isfile(S2_LOG) else None
    s2_log_tail = "\n".join(s2_log.splitlines()[-24:])
    train_log_tail = ""
    run_dir = S2_RUN if os.path.isdir(S2_RUN) else None
    s2 = parse_s2(run_dir, s2_log, now_epoch)
    feat_count, feat_bytes = s2_feature_stats(run_dir)
    frame_ok, frame_note = camera_frame_available(run_dir, s2.get('cur_case'))

    svc = sh('systemctl --user is-active ivfc-s2-collect.service 2>/dev/null') or 'unknown'
    s2_active = svc in ('activating', 'active')
    service_state = {'activating': '运行中', 'active': '运行中', 'failed': '失败',
                     'inactive': '未运行'}.get(svc, svc)
    if s2_active:
        s2_badge, s2_kind = '运行中', 'green'
    elif svc == 'failed':
        s2_badge, s2_kind = '失败', 'red'
    elif s2.get('total') and s2.get('done', 0) >= s2['total']:
        s2_badge, s2_kind = '已完成', 'blue'
    else:
        s2_badge, s2_kind = '未运行', 'yellow'

    total = s2.get('total')
    done = s2.get('done', 0)
    pct = int(done * 100 / total) if total else 0
    passed = s2.get('passed', 0)
    failed = s2.get('failed', 0)
    skipped = s2.get('skipped', 0)
    other = s2.get('other', 0)
    fps = s2.get('fps')
    fps_text = f'{fps:.2f} 帧/秒' if fps is not None else 'null'
    avg_wall_text = fmt_human_secs(s2.get('avg_wall')) if s2.get('avg_wall') else 'null'
    eta_text = (task_elapsed(s2.get('eta'))
                if s2_active and s2.get('eta') is not None else 'null')
    cur_elapsed_text = (fmt_human_secs(s2.get('case_elapsed'))
                        if s2.get('case_elapsed') is not None else 'null')
    if not s2_active and s2.get('started_at') and s2_log_mtime:
        stopped_elapsed = max(0, s2_log_mtime - s2['started_at'].timestamp()
                              - (s2.get('start_elapsed') or 0))
        cur_elapsed_text = fmt_human_secs(stopped_elapsed)
    s2_case_label = '当前 case' if s2_active else '最后 case'
    avg_frames_text = str(s2.get('avg_frames')) if s2.get('avg_frames') is not None else 'null'

    # ---------- 远端训练 + 同步 + 资源（一次 ssh） ----------
    d = remote_fields(REMOTE_SCRIPT.replace('__WS__', WS))
    remote_ok = bool(d.get('tag'))
    train_log_tail = d.get('logtail') or ''

    tag = d.get('tag') or None
    cfg = d.get('cfg', '')
    cfg_path = d.get('cfgpath') or None
    train_log = d.get('logpath') or None
    data_path = d.get('data') or yaml_value(cfg, 'data_jsonl', '') or None
    out_dir = d.get('out') or yaml_value(cfg, 'output_dir', '') or None
    init_lora = d.get('init') or yaml_value(cfg, 'init_lora', '') or None

    epochs = to_int(yaml_value(cfg, 'epochs'), None)
    batch = to_int(yaml_value(cfg, 'batch_size'), None)
    grad_accum = to_int(yaml_value(cfg, 'grad_accum'), None)
    rows_total = to_int(d.get('rows'), None)

    meta_text = d.get('meta', '')
    split_m = TRAIN_SPLIT_RE.search(meta_text)
    train_rows = int(split_m.group(1)) if split_m else None
    val_rows = int(split_m.group(2)) if split_m else None
    vc_m = VAL_CASES_RE.search(meta_text)
    if vc_m:
        val_cases = [x.strip().strip("'\"") for x in vc_m.group(1).split(',') if x.strip()]
    else:
        jv = yaml_value(cfg, 'val_cases', '')
        val_cases = [x.strip() for x in jv.split(',') if x.strip()] if jv else None

    ce_points = parse_ce(d.get('ce', ''))
    if ce_points:
        last = ce_points[-1]
        step, epoch_now, ce, l1, loss = last['step'], last['epoch'], last['ce'], last['l1'], last['loss']
    else:
        step = epoch_now = None
        ce = l1 = loss = None

    if train_rows is not None and batch and batch > 0 and epochs and epochs > 0:
        total_steps = math.ceil(train_rows / batch) * epochs
    else:
        total_steps = None
    train_pct = (min(100, int(step * 100 / total_steps))
                 if step is not None and total_steps else 0)

    alive = d.get('alive') == 'RUNNING'
    final_ok = d.get('final') == 'YES'
    if final_ok:
        train_badge, train_kind = '已完成', 'blue'
    elif alive:
        train_badge, train_kind = '运行中', 'green'
    elif step:
        train_badge, train_kind = '已停止', 'red'
    else:
        train_badge, train_kind = 'null', 'gray'

    stat = (d.get('stat') or '').split()
    etime_s = to_int(stat[0], 0) if stat else 0
    cpu_train = stat[1] if len(stat) > 1 else None
    rss_mb = round(int(stat[2]) / 1024) if len(stat) > 2 and stat[2].isdigit() else None
    train_eta = None
    if alive and step and total_steps and total_steps > step and etime_s > 0:
        train_eta = (total_steps - step) * etime_s / step

    # ---------- 训练曲线数据：r8 来自 docs/training_steps.csv；r10/r11 来自各自日志 ----------
    csv_path = find_training_csv()
    csv_data = load_csv_run(csv_path, 'r8')
    r8_points = csv_data['points'] or ce_points_numeric(d.get('r8ce', ''))
    if csv_data['points']:
        r8_source = (f'{csv_path} · r8 {len(r8_points)} 点'
                     f' · 到 step {max(p["step"] for p in r8_points)}')
    else:
        r8_source = f'{WS}/sft_train_r8.log · {len(r8_points)} 点（CSV 缺失，回退日志）'
    r10_points = ce_points_numeric(d.get('r10ce', ''))
    r11_points = ce_points_numeric(d.get('r11ce', ''))
    if not r11_points and ce_points:
        r11_points = [dict(step=int(p['step']), epoch=int(p['epoch']),
                           ce=float(p['ce']), l1=float(p['l1']), loss=float(p['loss']))
                      for p in ce_points
                      if to_float(p['ce']) is not None and to_float(p['l1']) is not None
                      and to_float(p['loss']) is not None]
    curve_runs = {
        'r8': build_curve_run(r8_points, parse_validation(d.get('r8val', '')),
                              r8_source, 'CSV 历史'),
        'r10': build_curve_run(r10_points, parse_validation(d.get('r10val', '')),
                               f'{WS}/sft_train_r10.log · {len(r10_points)} 点', '历史日志'),
        'r11': build_curve_run(r11_points, parse_validation(d.get('r11val', '')),
                               f'{WS}/sft_train_r11.log · {len(r11_points)} 点', train_badge),
    }
    curve_runs['r8']['val_source'] = f'{WS}/sft_train_r8.log'
    curve_runs['r10']['val_source'] = f'{WS}/sft_train_r10.log'
    curve_runs['r11']['val_source'] = f'{WS}/sft_train_r11.log'
    curve_payload = {
        'default': 'r11',
        'runs': curve_runs,
        'csv': {
            'path': csv_path,
            'rows': csv_data['rows'],
            'runs': csv_data['runs'],
            'mtime': csv_data['mtime'],
        },
    }
    curve_json = json.dumps(curve_payload, ensure_ascii=False, separators=(',', ':'))
    curve_json = curve_json.replace('</', '<\\/')
    curve_initial = curve_runs['r11']
    curve_counts = ' · '.join(f'{k} {len(curve_runs[k]["points"])}' for k in CURVE_RUNS)

    def curve_fmt(v):
        if v is None:
            return 'null'
        return f'{v:.4f}'

    def curve_latest_text(data):
        p = data.get('latest')
        return (f'step {p["step"]} · CE {curve_fmt(p["ce"])} · L1 {curve_fmt(p["l1"])}'
                f' · loss {curve_fmt(p["loss"])}') if p else 'null'

    def curve_best_text(data):
        p = data.get('best_val')
        return (f'CE {curve_fmt(p["ce"])} · L1 {curve_fmt(p["l1"])} · loss {curve_fmt(p["loss"])}'
                f' · epoch {p["epoch"]} · n={p["n"]}') if p else 'null'

    def curve_current_text(data):
        p = data.get('current_val')
        return (f'CE {curve_fmt(p["ce"])} / L1 {curve_fmt(p["l1"])}'
                f'（epoch {p["epoch"]} · n={p["n"]}）') if p else 'null'

    curve_latest = curve_latest_text(curve_initial)
    curve_best = curve_best_text(curve_initial)
    curve_current = curve_current_text(curve_initial)
    curve_point_count = (f'{curve_initial["points_count"]} 训练步 · '
                         f'{curve_initial["val_count"]} val')
    curve_source_note = curve_initial['source']

    args_raw = (d.get('args') or '').strip()
    args_json = None
    if args_raw and args_raw != '__MISSING__':
        try:
            args_json = json.loads(args_raw)
        except Exception:
            args_json = None
    args_path = f'{out_dir}/sft_args.json' if out_dir else None
    args_text = '存在' if args_json is not None else 'null'

    logstart = to_int(d.get('logstart'), 0) or None
    logmtime = to_int(d.get('logmtime'), 0) or None
    finalmtime = logmtime

    # ---------- 数据同步 ----------
    local_r10 = local_jsonl_stats(LOCAL_R10)
    r10_stat = (d.get('r10stat') or '').split()
    remote_r10 = dict(
        exists=bool(r10_stat),
        rows=to_int(d.get('r10rows'), None),
        md5=(d.get('r10md5') or '').strip() or None,
        missing_bev=to_int(d.get('r10missing'), None),
        size=to_int(r10_stat[0], None) if r10_stat else None,
        mtime=to_int(r10_stat[1], None) if len(r10_stat) > 1 else None,
    )
    remote_available = remote_r10['exists'] and remote_r10['md5'] is not None
    sync_match = (local_r10.get('exists') and remote_available
                  and local_r10.get('md5') == remote_r10.get('md5')
                  and local_r10.get('rows') == remote_r10.get('rows'))
    if sync_match:
        sync_badge, sync_kind = '已同步', 'green'
    elif remote_available:
        sync_badge, sync_kind = '不一致', 'red'
    else:
        sync_badge, sync_kind = '无法校验', 'yellow'

    s2_on_ws = d.get('s2onws') == 'YES'
    s2_ws_files = to_int(d.get('s2wsfiles'), 0) or 0
    if not remote_ok:
        s2_sync_badge, s2_sync_kind = '无法校验', 'yellow'
    elif s2_on_ws:
        s2_sync_badge, s2_sync_kind = '远端已存在副本', 'yellow'
    else:
        s2_sync_badge, s2_sync_kind = '本地未同步', 'yellow'

    # ---------- 资源 ----------
    gm = re.search(r'(\d+)\s*%,\s*(\d+)\s*MiB,\s*(\d+)\s*MiB', d.get('gpu', ''))
    gpu_pct = int(gm.group(1)) if gm else 0
    gpu_used, gpu_total_mem = (int(gm.group(2)), int(gm.group(3))) if gm else (0, 0)
    gpu_mem_pct = round(gpu_used * 100 / gpu_total_mem) if gpu_total_mem else 0
    load = (d.get('cpu') or '-').split(',')[0].strip()
    ncpu = max(1, to_int(d.get('ncpu'), 1) or 1)
    cpu_pct = min(100, round(float(load) * 100 / ncpu)) if re.match(r'[\d.]+', load) else 0
    mem_pct = min(100, to_int(d.get('mempct'), 0) or 0)
    current = dict(gpu=gpu_pct, vram=gpu_mem_pct, cpu=cpu_pct, ram=mem_pct)

    def null(v, suffix=''):
        return f'{v}{suffix}' if v not in (None, '') else 'null'

    # ---------- 采集区 HTML ----------
    counts_html = (
        '<div class="counts">'
        f'<div class="count"><div class="n c-green">{passed}</div><div class="l">通过 passed</div></div>'
        f'<div class="count"><div class="n c-red">{failed}</div><div class="l">失败 failed</div></div>'
        f'<div class="count"><div class="n c-yellow">{skipped}</div><div class="l">跳过 skipped</div></div>'
        f'<div class="count"><div class="n c-blue">{done}</div><div class="l">已完成 / {null(total)}</div></div>'
        + (f'<div class="count"><div class="n c-gray">{other}</div><div class="l">其他</div></div>' if other else '')
        + '</div>'
    )

    collect_body = (
        pbar(pct, f'已完成 {done}/{null(total)} · {pct}%', 'warn' if s2_badge == '失败' else '')
        + counts_html
        + metric('服务状态', f'{svc} · {service_state}')
        + metric(s2_case_label, f'[{null(s2.get("cur_idx"))}/{null(total)}] {null(s2.get("cur_case"))}')
        + metric(f'{s2_case_label} 已运行', cur_elapsed_text)
        + metric(f'{s2_case_label} 帧数', f'{s2.get("cur_frames", 0)} 帧（实时 expert.jsonl）')
        + metric('单 case 帧数（通过样本均值）', avg_frames_text)
        + metric('单 case 墙钟耗时（均值）', avg_wall_text)
        + metric('墙钟 fps（通过样本）', fps_text)
        + metric('本轮累计帧数（通过 case）', f'{s2.get("frames_passed", 0)}')
        + metric('特征 .pt', f'{feat_count} 个 · {fmt_size(feat_bytes)}')
        + metric('预计剩余（按均速）', eta_text)
        + metric('已启动', s2['started_at'].strftime('%Y-%m-%d %H:%M:%S') if s2.get('started_at') else 'null')
        + metric('结果文件更新', ts_text(s2.get('results_mtime')))
        + metric('日志更新', ts_text(s2_log_mtime))
        + source_line(
            ('采集日志', S2_LOG),
            ('本轮目录', run_dir or 'null'),
            ('结果表', f'{run_dir}/results.tsv' if run_dir else 'null'),
            ('数据源时间', ts_text(s2_log_mtime)),
        )
    )

    # 实时画面：直接订阅本地 8765 的 MJPEG 流，面板不再拷贝静态帧。
    # 流的取帧/半写/被 slim 删除的兜底都在 skip_server.py 里处理。
    preview_live = s2_active
    preview_body = (f'<img class="thumb" src="{esc(MJPEG_URL)}" '
                    'alt="本地采集实时画面（MJPEG 流）">')
    preview_body += metric('画面来源', '本地 skip-server MJPEG 流 · 5FPS')
    if not frame_ok:
        # 无图 case 显示 null 占位文字；流本身会推内置 NO SIGNAL 占位帧。
        preview_body += f'<div class="callout warn">当前画面：{esc(frame_note)}</div>'
    else:
        preview_body += metric('相机帧', esc(frame_note))
    preview_body += metric(s2_case_label, null(s2.get('cur_case')))
    preview_body += metric(f'{s2_case_label} camera 目录', f'{run_dir}/*{s2.get("cur_case") or "null"}*/**/cameras/front/' if run_dir else 'null')
    preview_body += source_line(('预览流', esc(MJPEG_URL)),
                                ('推流', '5FPS · multipart/x-mixed-replace · no-store'))

    # ---------- 训练区 HTML ----------
    split_line = (f'{null(rows_total)} 行 = 训练 {null(train_rows)} + 验证 {null(val_rows)}'
                  if rows_total is not None else 'null')
    formula = (f'ceil({train_rows}/{batch}) × {epochs} = {total_steps}'
               if (train_rows is not None and batch and epochs) else 'null')
    train_body = (
        f'<div class="big">step {null(step)} / {null(total_steps)} '
        f'<small>({train_pct}%)</small></div>'
        + pbar(train_pct, f'step {null(step)} / {null(total_steps)} · {train_pct}%')
        + metric('状态', f'{train_badge} · 进程 {"存活" if alive else ("已退出" if remote_ok else "null")}')
        + metric('轮次', null(tag))
        + metric('当前 epoch / step', f'{null(epoch_now)} / {null(step)}')
        + metric('CE / L1 / loss', f'{null(ce)} / {null(l1)} / {null(loss)}')
        + metric('train_rows / val_rows', f'{null(train_rows)} / {null(val_rows)}')
        + metric('val cases', ', '.join(val_cases) if val_cases else 'null')
        + metric('数据总行数（含验证）', f'{split_line}')
        + metric('micro-step 总数', formula)
        + metric('batch / grad_accum', f'{null(batch)} / {null(grad_accum)}（effective {batch * grad_accum if batch and grad_accum else "null"}）')
        + metric('init_lora', null(init_lora))
        + metric('数据文件', null(data_path))
        + metric('输出目录', null(out_dir))
        + metric('sft_args.json', args_text)
        + metric('进程 CPU / RSS', f'{null(cpu_train, "%")} / {null(rss_mb, " MB")}')
        + metric('进程已运行', fmt_human_secs(etime_s) if etime_s else 'null')
        + metric('预计剩余（按均速）', fmt_human_secs(train_eta) if train_eta is not None else 'null')
        + metric('日志更新', ts_text(logmtime))
        + metric('final 产出', '有' if final_ok else 'null')
        + source_line(
            ('训练日志', train_log or 'null'),
            ('配置文件', cfg_path or 'null'),
            ('args 文件', args_path or 'null'),
            ('进程 pid 文件', d.get('pidpath') or 'null'),
            ('数据源时间', ts_text(logmtime)),
        )
    )

    # CE 曲线摘要（不做过拟合断言，只给真实首/中/末/最低）
    if ce_points:
        first, mid, lastp = ce_points[0], ce_points[len(ce_points) // 2], ce_points[-1]
        low = min(ce_points, key=lambda p: float(p['ce']))
        ce_table = ('<div class="table-wrap"><table><thead><tr><th>位置</th><th class="r">epoch</th>'
                    '<th class="r">step</th><th class="r">CE</th><th class="r">L1</th><th class="r">loss</th></tr></thead><tbody>'
                    + ''.join(
                        f'<tr><td class="name">{label}</td><td class="r num">{p["epoch"]}</td>'
                        f'<td class="r num">{p["step"]}</td><td class="r num">{p["ce"]}</td>'
                        f'<td class="r num">{p["l1"]}</td><td class="r num">{p["loss"]}</td></tr>'
                        for label, p in (('首点', first), ('中点', mid), ('末点', lastp), ('CE 最低', low)))
                    + '</tbody></table></div>')
    else:
        ce_table = '<div class="callout warn">训练日志暂无可解析的 ce=/l1= 记录。</div>'

    # ---------- 数据同步区 HTML ----------
    def sync_row(name, st, kind):
        if not st.get('exists') or st.get('rows') is None:
            return (f'<tr><td class="name">{esc(name)}</td><td class="dim">null</td><td class="dim">null</td>'
                    f'<td class="dim">null</td><td class="dim">null</td><td class="dim">null</td></tr>')
        return (f'<tr><td class="name">{esc(name)}</td>'
                f'<td class="r num">{st.get("rows")}</td>'
                f'<td class="mono">{esc(st.get("md5") or "null")}</td>'
                f'<td class="r num">{null(st.get("missing_bev"))}</td>'
                f'<td class="r num">{esc(fmt_size(st.get("size")))}</td>'
                f'<td class="mono">{esc(ts_text(st.get("mtime")))}</td></tr>')

    sync_table = ('<div class="table-wrap"><table class="sync-table"><thead><tr><th>位置</th><th class="r">行数</th><th>md5</th>'
                  '<th class="r">缺失 bev</th><th class="r">大小</th><th>mtime</th></tr></thead><tbody>'
                  + sync_row('本地 data/sft/r10_mixed.jsonl', local_r10, sync_kind)
                  + sync_row('工作站 $WS/sft_data/r10_mixed.jsonl', remote_r10, sync_kind)
                  + '</tbody></table></div>')

    if sync_match:
        sync_callout = ('<div class="callout ok">✓ r10_mixed 本地与工作站行数、md5 完全一致；'
                        'r11 使用的就是这个已同步文件。训练集 1166 行 + 验证集 206 行 = 总文件 1372 行，'
                        '1166 不是总行数。</div>')
    elif remote_available:
        sync_callout = ('<div class="callout bad">✗ r10_mixed 本地与工作站不一致：'
                        '请先核对行数/md5，不要把本地文件当成工作站已同步数据。</div>')
    else:
        sync_callout = ('<div class="callout warn">⚠ 无法读取工作站 r10_mixed（SSH 不可用或文件缺失），'
                        '同步状态为 null/无法校验。</div>')

    s2_seed_callout = (
        f'<div class="callout warn"><b>S2 扩展 = 本地未同步的 r12 种子</b>：'
        f'当前已通过 {passed} 个 case / {s2.get("frames_passed", 0)} 帧，产生 {feat_count} 个 .pt。'
        f'工作站目录状态：{esc(s2_sync_badge)}（远端 .pt={s2_ws_files if remote_ok else "null"}）。'
        f'这些数据不属于 r11，也尚未进入 r10_mixed。</div>'
    )

    sync_body = (
        f'<div class="big">{sync_badge} '
        f'<small>r10_mixed · 本地 ↔ 工作站</small></div>'
        + sync_callout
        + sync_table
        + f'<div style="margin-top:12px">{badge(s2_sync_badge, s2_sync_kind)} '
          f'<span class="dim">S2 扩展 / r12 种子</span></div>'
        + s2_seed_callout
        + metric('本地 r10 数据源', LOCAL_R10)
        + metric('工作站 r10 数据源', REMOTE_R10)
        + metric('本地 S2 扩展目录', run_dir or 'null')
        + metric('工作站 S2 副本', '存在' if s2_on_ws else 'null（未同步）')
        + metric('校验时间', now)
        + source_line(
            ('本地数据时间', ts_text(local_r10.get('mtime'))),
            ('远端数据时间', ts_text(remote_r10.get('mtime'))),
            ('远端 SSH', 'root1@192.168.50.2'),
            ('校验方式', '行数 + md5 + 缺失 bev_feature'),
        )
    )

    # ---------- 总览 ----------
    s2_cur_case = null(s2.get('cur_case'))
    s2_frames_passed = s2.get('frames_passed', 0)
    local_rows_text = null(local_r10.get('rows'))
    remote_rows_text = null(remote_r10.get('rows'))
    local_md5_text = null(local_r10.get('md5'))
    collect_copy = (f'采集 {s2_badge} {done}/{null(total)} {s2_case_label} {s2_cur_case} '
                    f'{fps_text} ETA {eta_text}')
    train_copy = (f'r11 {train_badge} step {null(step)}/{null(total_steps)} CE {null(ce)} '
                  f'L1 {null(l1)} train {null(train_rows)} val {null(val_rows)}')
    sync_copy = (f'r10_mixed {sync_badge} 本地 {local_rows_text} 远端 {remote_rows_text} '
                 f'md5 {local_md5_text}')
    seed_copy = (f'S2 扩展本地未同步 {passed} passed {s2_frames_passed} 帧 {feat_count} pt')

    rows_html = [
        f'<tr><td class="name">S2 扩展采集 <span class="dim mono">local</span></td>'
        f'<td>{badge(s2_badge, s2_kind)}</td>'
        f'<td>{pbar(pct, f"{done}/{null(total)}")}</td>'
        f'<td class="mono">{esc(s2_cur_case)} · {fps_text} · ETA {esc(eta_text)}</td>'
        f'<td class="dim mono">{esc(S2_LOG)}</td>'
        f'<td>{copy_btn(collect_copy)}</td></tr>',
        f'<tr><td class="name">r11 SFT 训练 <span class="dim mono">工作站</span></td>'
        f'<td>{badge(train_badge, train_kind)}</td>'
        f'<td>{pbar(train_pct, f"{train_pct}%")}</td>'
        f'<td class="mono">CE {null(ce)} · train {null(train_rows)} / val {null(val_rows)}</td>'
        f'<td class="dim mono">{esc(train_log or "null")}</td>'
        f'<td>{copy_btn(train_copy)}</td></tr>',
        f'<tr><td class="name">r10_mixed 同步 <span class="dim mono">local ↔ 工作站</span></td>'
        f'<td>{badge(sync_badge, sync_kind)}</td>'
        f'<td>{pbar(100 if sync_match else 0, "md5 一致" if sync_match else "未确认")}</td>'
        f'<td class="mono">本地 {local_rows_text} · 远端 {remote_rows_text} · 缺失 {null(remote_r10.get("missing_bev"))}</td>'
        f'<td class="dim mono">{esc(LOCAL_R10)}</td>'
        f'<td>{copy_btn(sync_copy)}</td></tr>',
        f'<tr><td class="name">S2 扩展同步状态 <span class="dim mono">r12 种子</span></td>'
        f'<td>{badge(s2_sync_badge, s2_sync_kind)}</td>'
        f'<td>{pbar(0, "0%")}</td>'
        f'<td class="mono">{passed} passed · {s2_frames_passed} 帧 · {feat_count} .pt</td>'
        f'<td class="dim mono">{esc(run_dir or "null")}</td>'
        f'<td>{copy_btn(seed_copy)}</td></tr>',
    ]
    table_html = ('<div class="table-wrap"><table class="overview-table"><thead><tr>'
                  '<th>名称</th><th>状态</th><th>进度</th><th>关键指标</th>'
                  '<th>数据源</th><th>复制</th></tr></thead><tbody>'
                  + ''.join(rows_html) + '</tbody></table></div>')

    kpis = (
        '<div class="kv-grid">'
        f'<div class="kv"><div class="k">S2 采集</div><div class="v c-green">{done}/{null(total)}</div></div>'
        f'<div class="kv"><div class="k">r11 step</div><div class="v">{null(step)}/{null(total_steps)}</div></div>'
        f'<div class="kv"><div class="k">r11 CE / L1</div><div class="v">{null(ce)} / {null(l1)}</div></div>'
        f'<div class="kv"><div class="k">train / val</div><div class="v">{null(train_rows)} / {null(val_rows)}</div></div>'
        f'<div class="kv"><div class="k">r10 同步</div><div class="v {"c-green" if sync_match else "c-yellow"}">{sync_badge}</div></div>'
        f'<div class="kv"><div class="k">S2 同步</div><div class="v c-yellow">未同步</div></div>'
        '</div>'
    )

    overview_sec = section('overview', [
        panel('总览 — 当前真实状态', kpis + table_html, wide=True,
              badge_text=now, badge_kind='gray', dot_kind='green'),
        panel('采集', f'<div class="big">{pct}% <small>case {done}/{null(total)}</small></div>'
              + metric('通过 / 失败 / 跳过', f'{passed} / {failed} / {skipped}')
              + metric(s2_case_label, f'{null(s2.get("cur_case"))} · {cur_elapsed_text}')
              + metric('墙钟 fps', fps_text)
              + metric('ETA', eta_text)
              + source_line(('日志', S2_LOG), ('更新时间', ts_text(s2_log_mtime))),
              badge_text=s2_badge, badge_kind=s2_kind),
        panel('r11 训练', f'<div class="big">step {null(step)} <small>/ {null(total_steps)} · {train_pct}%</small></div>'
              + metric('状态', train_badge)
              + metric('CE / L1', f'{null(ce)} / {null(l1)}')
              + metric('train / val', f'{null(train_rows)} / {null(val_rows)}')
              + metric('预计剩余', fmt_human_secs(train_eta) if train_eta is not None else 'null')
              + source_line(('日志', train_log or 'null'), ('更新时间', ts_text(logmtime))),
              badge_text=train_badge, badge_kind=train_kind),
        panel('数据同步', f'<div class="big">{sync_badge}</div>'
              + metric('r10_mixed 本地行数', null(local_r10.get('rows')))
              + metric('r10_mixed 远端行数', null(remote_r10.get('rows')))
              + metric('md5 一致', '是' if sync_match else '否')
              + metric('S2 扩展', '本地未同步 · r12 种子')
              + source_line(('本地', LOCAL_R10), ('远端', REMOTE_R10)),
              badge_text=sync_badge, badge_kind=sync_kind),
    ])

    collect_sec = section('collect', [
        panel('S2 扩展采集 — 135 case', collect_body, wide=True,
              badge_text=s2_badge, badge_kind=s2_kind),
        panel('实时画面 / MJPEG 流', preview_body,
              badge_text='LIVE' if preview_live else 'FRAME',
              badge_kind='green' if preview_live else 'blue', dot_kind='green'),
        panel('采集日志尾部', f'<pre>{esc(s2_log_tail)}</pre>'
              + source_line(('日志', S2_LOG), ('更新时间', ts_text(s2_log_mtime))), wide=True),
    ])

    train_sec = section('train', [
        panel('r11 SFT 训练 — 工作站只读', train_body, wide=True,
              badge_text=train_badge, badge_kind=train_kind, dot_kind='green' if alive else 'blue'),
        panel('CE / L1 曲线摘要', ce_table
              + source_line(('日志', train_log or 'null'), ('更新时间', ts_text(logmtime))),
              wide=True, badge_text=f'{len(ce_points)} 个采样点', badge_kind='gray'),
        panel('训练日志尾部', f'<pre>{esc(train_log_tail or "null")}</pre>'
              + source_line(('日志', train_log or 'null'), ('更新时间', ts_text(logmtime))), wide=True),
    ])

    # ---------- 训练曲线区块（CE / L1 / loss 三张独立图） ----------
    curve_tabs = ''.join(
        f'<button type="button" class="run-btn{" active" if run == "r11" else ""}" '
        f'data-run="{run}" aria-pressed="{"true" if run == "r11" else "false"}">{run}</button>'
        for run in CURVE_RUNS)
    curve_chart_cards = ''.join(
        f'<div class="chart-card">'
        f'<h3><span class="swatch" style="background:{color}"></span>{label}</h3>'
        f'<div class="chart-sub">{label} · 每 2 秒刷新</div>'
        f'<canvas data-chart="{key}" role="img" aria-label="{label} 训练曲线"></canvas>'
        f'<div class="chart-foot" id="curve-foot-{key}">'
        f'{("latest step " + str(curve_initial["latest"]["step"]) + " = " + curve_fmt(curve_initial["latest"][key])) if curve_initial.get("latest") else "no data"}'
        f'</div></div>'
        for key, label, color in CURVE_METRICS)

    curve_rows = []
    for run in CURVE_RUNS:
        data = curve_runs[run]
        latest = data.get('latest')
        best = data.get('best_val')
        current = data.get('current_val')
        curve_rows.append(
            f'<tr><td class="name">{run}</td><td>{badge(data["status"], "green" if run == "r11" and alive else "gray")}</td>'
            f'<td class="r num">{data["points_count"]}</td>'
            f'<td class="r num">{latest["step"] if latest else "null"}</td>'
            f'<td class="mono">{curve_latest_text(data) if latest else "null"}</td>'
            f'<td class="mono">{curve_fmt(best["ce"]) if best else "null"}</td>'
            f'<td class="mono">{curve_current_text(data) if current else "null"}</td>'
            f'<td class="dim mono">{esc(data.get("source") or "null")}</td></tr>')
    curve_table = ('<div class="table-wrap"><table><thead><tr><th>run</th><th>状态</th>'
                   '<th class="r">训练步</th><th class="r">最新 step</th><th>最终/最新点</th>'
                   '<th class="r">best val CE</th><th>当前 val CE / L1</th><th>来源</th></tr></thead><tbody>'
                   + ''.join(curve_rows) + '</tbody></table></div>')

    curve_body = (
        '<div class="curve-controls"><div class="curve-tabs">' + curve_tabs + '</div>'
        + f'<span id="curve-run-status" class="badge blue">{esc(curve_initial["status"])}</span>'
        + '<span class="curve-note">默认 r11 · 切换 run 查看独立曲线；数据点来自 CSV + 工作站日志</span></div>'
        + '<div class="curve-summary">'
        + f'<div class="curve-kv"><div class="k">最终/最新点</div><div class="v" id="curve-latest">{esc(curve_latest)}</div></div>'
        + f'<div class="curve-kv"><div class="k">best val</div><div class="v" id="curve-best-val">{esc(curve_best)}</div></div>'
        + f'<div class="curve-kv"><div class="k">当前 val CE / L1</div><div class="v" id="curve-current-val">{esc(curve_current)}</div></div>'
        + f'<div class="curve-kv"><div class="k">数据点</div><div class="v" id="curve-count">{esc(curve_point_count)}</div></div>'
        + '</div>'
        + '<div class="curve-grid">' + curve_chart_cards + '</div>'
        + '<div class="curve-note" style="margin-top:8px">虚线 = epoch 分界；圆点 = 最新点；'
          'best val 取该 run 全部 validation CE 的最小值，当前 val 取最后一条 validation。</div>'
        + f'<div class="curve-note" style="margin-top:3px">当前数据源：<span id="curve-source">{esc(curve_source_note)}</span>'
        + f' · val 来源：<span id="curve-val-source">{esc(curve_initial.get("val_source") or "null")}</span></div>'
        + source_line(
            ('CSV (r1–r8)', csv_path or 'null'),
            ('r10 日志', f'{WS}/sft_train_r10.log'),
            ('r11 日志', f'{WS}/sft_train_r11.log'),
            ('CSV 行数', f'{csv_data["rows"]} 行 / {len(csv_data["runs"])} 个 run'),
            ('更新时间', now),
        )
    )
    curves_sec = section('curves', [
        panel('训练曲线 — CE / L1 / loss（r8 / r10 / r11）', curve_body,
              wide=True, badge_text=f'{curve_counts}', badge_kind='blue',
              dot_kind='green' if alive else 'blue'),
        panel('曲线口径与验证点', curve_table, wide=True,
              badge_text='只读', badge_kind='gray'),
    ])

    sync_sec = section('sync', [
        panel('数据同步 — r10_mixed 本地 ↔ 工作站', sync_body, wide=True,
              badge_text=sync_badge, badge_kind=sync_kind),
        panel('r11 数据口径', metric('训练数据文件', null(data_path))
              + metric('总行数', null(rows_total))
              + metric('train_rows', null(train_rows))
              + metric('val_rows', null(val_rows))
              + metric('val cases', ', '.join(val_cases) if val_cases else 'null')
              + metric('r11 是否使用 S2 扩展', '否 · 使用已同步的 r10_mixed')
              + metric('S2 扩展用途', 'r12 种子 · 本地未同步')
              + metric('口径说明', '1166 是训练 split，不是总数据行数 1372')
              + source_line(('配置', cfg_path or 'null'),
                            ('训练日志', train_log or 'null'),
                            ('更新时间', ts_text(logmtime)))),
        panel('S2 扩展（r12 种子）', metric('目录', run_dir or 'null')
              + metric('已通过 case', f'{passed} / {null(total)}')
              + metric('通过帧数', f'{s2.get("frames_passed", 0)}')
              + metric('特征 .pt', f'{feat_count} 个 · {fmt_size(feat_bytes)}')
              + metric('工作站副本', ('不存在' if not s2_on_ws else f'{s2_ws_files} 个 .pt') if remote_ok else 'null')
              + metric('状态', '本地未同步 · 不参与 r11')
              + source_line(('远端 S2 目录', f'{WS}/autopilot_collect/runs/high-quality-s2-expand'),
                            ('校验时间', now))),
    ])

    gpu_text = f'{gpu_pct}%' if remote_ok else 'null'
    vram_text = f'{gpu_used} / {gpu_total_mem} MiB ({gpu_mem_pct}%)' if remote_ok else 'null'
    cpu_core_text = f'{ncpu} 核 / {cpu_pct}%' if remote_ok else 'null'
    mem_text = f'{mem_pct}%' if remote_ok else 'null'
    trend_html = (
        '<div class="trend-wrap"><svg id="trend" class="trend-svg" viewBox="0 0 900 210" '
        'preserveAspectRatio="none" aria-label="资源趋势折线图"></svg>'
        '<div class="legend" id="legend"></div>'
        '<div class="trend-note">最近 60 个采样点（约 2 分钟）· localStorage 持久化 · 每 2 秒追加当前值</div></div>'
        + metric('GPU 利用率', gpu_text)
        + metric('GPU 显存', vram_text)
        + metric('CPU load (1/5/15m)', d.get('cpu') or 'null')
        + metric('CPU 核心 / 估算占用', cpu_core_text)
        + metric('内存 used / total', d.get('mem') or 'null')
        + metric('内存占用率', mem_text)
        + metric('工作站根盘 /', d.get('diskroot') or 'null')
        + metric('工作站数据盘', d.get('diskdata') or 'null')
        + metric('训练 JSONL 所在盘', d.get('datadisk') or 'null')
        + metric('本机磁盘', sh('df -h /home/husky | tail -1') or 'null')
    )
    resources_sec = section('resources', [
        panel('工作站资源 — GPU / 显存 / CPU / 内存（只读 ssh）', trend_html, wide=True),
        panel('进程', metric('r11 进程', f'{"存活" if alive else ("未运行" if remote_ok else "null")} · pid {d.get("pid") or "null"}')
              + metric('运行时长', fmt_human_secs(etime_s) if etime_s else 'null')
              + metric('CPU / RSS', f'{null(cpu_train, "%")} / {null(rss_mb, " MB")}')
              + metric('S2 采集服务', f'{svc} · {service_state}')
              + metric('keepawake', sh('systemctl --user is-active ivfc-keepawake.service 2>/dev/null') or 'unknown')
              + source_line(('数据源', 'nvidia-smi / free / df / uptime / ps'),
                            ('SSH', 'root1@192.168.50.2'),
                            ('更新时间', now))),
    ])

    summary_text = '\n'.join([
        f'IVFC 进度摘要 @ {now}',
        f'S2 采集: {s2_badge} {done}/{null(total)} · passed {passed} / failed {failed} / skipped {skipped}'
        f' · {s2_case_label} {null(s2.get("cur_case"))} · {fps_text} · ETA {eta_text}',
        f'r11 训练: {train_badge} epoch {null(epoch_now)} step {null(step)}/{null(total_steps)}'
        f' · CE {null(ce)} L1 {null(l1)} · train {null(train_rows)} / val {null(val_rows)}',
        f'r10_mixed 同步: {sync_badge} · 本地 {null(local_r10.get("rows"))} 行'
        f' md5 {null(local_r10.get("md5"))} · 远端 {null(remote_r10.get("rows"))} 行'
        f' md5 {null(remote_r10.get("md5"))}',
        f'S2 扩展: {s2_sync_badge} · {passed} passed · {s2.get("frames_passed", 0)} 帧 · {feat_count} .pt · r12 种子',
        f'训练曲线(r11): {curve_latest} · best val {curve_best}',
        f'r11 数据文件: {null(data_path)}', 
        f'init_lora: {null(init_lora)}',
    ])

    NAV = [('overview', '▣', '总览'), ('collect', '◉', '采集'), ('train', '◧', '训练'),
           ('curves', '◠', '训练曲线'), ('sync', '⇄', '数据同步'), ('resources', '▤', '资源')]
    sidebar = ''.join(
        f'<div class="nav" data-sec="{k}" onclick="showSection(\'{k}\')">'
        f'<span class="ico">{ico}</span>{label}</div>' for k, ico, label in NAV)

    title = 'IVFC 本地进度面板' if variant == 'local' else 'IVFC 工作站只读面板'
    js = JS.replace('__HISTORY_KEY__', f'ivfc_{variant}_trend_v2').replace('__SECTION_KEY__', f'ivfc_{variant}_section_v2')
    # 跳过按钮只给本地面板；工作站面板在 main() 里按标记整段剥除（UI + JS）。
    skip_disabled = '' if s2_active else ' disabled'
    skip_ui = (
        '<!-- SKIP_UI_START -->'
        '<button class="btn-skip" id="skip-case-btn" type="button"'
        f' data-case="{esc(s2_cur_case)}" data-idx="{null(s2.get("cur_idx"))}"'
        f' title="二次确认后只跳过本地采集的当前 case；主循环自动继续下一个"{skip_disabled}>'
        '⏭ 跳过当前 case</button>'
        '<span class="skip-note" id="skip-note"></span>'
        '<!-- SKIP_UI_END -->')
    return f'''<!DOCTYPE html><html><head><meta charset="utf-8">
 <meta http-equiv="refresh" content="2"><title>{esc(title)}</title><style>{CSS}</style></head>
 <body><div class="window">
 <div class="titlebar"><div class="dots"><i class="r"></i><i class="y"></i><i class="g"></i></div>
 <div class="title">IVFC 进度面板 — r11 训练 / S2 扩展 / 数据同步</div><div class="winbtns">— □ ✕</div></div>
 <div class="app"><aside class="sidebar"><div class="brand">IVFC · LIVE</div>{sidebar}
 <div class="sidefoot">只读监控 · 不启停任务<br>2 秒自动刷新 · 导航可点击<br>缺失值显示 null</div></aside>
 <main class="main"><div class="toolbar"><h1>{esc(title)}</h1><div class="spacer"></div>
 <span class="pill live">● LIVE</span><span class="pill">2s 刷新</span>
 <span class="pill">{now}</span>{copy_btn(summary_text, '📋 复制摘要')} {skip_ui}</div>
 <div class="content">
 {overview_sec}{collect_sec}{train_sec}{curves_sec}{sync_sec}{resources_sec}
 </div></main></div>
 <div class="statusbar"><span class="ok">● 数据源已连接（只读）</span>
 <span>本地: {esc(S2_LOG)}</span>
 <span>工作站: {esc(WS)} · ssh root1@192.168.50.2</span>
 <span>原则: 行数/md5 校验 · 缺失写 null · 不用旧 run 冒充当前</span>
 <span class="spacer"></span><span>刷新: 2s · {now}</span></div>
 </div><script id="curve-data" type="application/json">{curve_json}</script>
 <script>var CURRENT={json.dumps(current)};{js}</script></body></html>'''


def main():
    """生成并落盘两份 HTML：本地面板 + 工作站只读面板。

    后台刷新循环只调用本脚本，所以这里顺手重写 workstation_dashboard.html，
    否则工作站面板会停在上一次单独生成的旧轮次。
    返回: None；路径直接打印到 stdout。
    """
    out = build_html('local')
    path = f'{OD}/tools/progress_dashboard.html'
    with open(path, 'w', encoding='utf-8') as f:
        f.write(out)
    print(path)
    # 兼容旧入口：工作站面板与本地面板共用同一份只读数据。
    # 后台刷新循环只跑本脚本，因此这里同时写工作站 HTML，避免它停在旧轮次。
    ws_path = f'{OD}/tools/workstation_dashboard.html'
    # 工作站面板只读：剥除本地跳过按钮及其 JS，确保按钮只影响本地采集。
    ws_out = re.sub(r'<!-- SKIP_UI_START -->.*?<!-- SKIP_UI_END -->', '', out, flags=re.S)
    ws_out = re.sub(r'// SKIP_JS_START[\s\S]*?// SKIP_JS_END', '', ws_out)
    ws_out = ws_out.replace('IVFC 本地进度面板', 'IVFC 工作站只读面板')
    with open(ws_path, 'w', encoding='utf-8') as f:
        f.write(ws_out)
    print(ws_path)


if __name__ == '__main__':
    main()
