#!/usr/bin/env python3
"""Run any competition API algorithm against the standalone environment image."""
import argparse
import collections
import datetime
import heapq
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import threading
import time
from urllib.parse import parse_qs, urlparse
import uuid
import webbrowser

ROOT = Path(__file__).resolve().parent
from sdk.host import environment_info, DEFAULT_ENVIRONMENT


def write_json(path, value):
    pending = path.with_suffix(path.suffix + '.tmp')
    pending.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    pending.replace(path)


def read_report(out):
    try:
        return json.loads((out / 'report.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def ordered_cases(environment_image):
    return environment_info(environment_image)['cases']


def next_case(case_ids, current):
    index = case_ids.index(current) + 1
    return case_ids[index] if index < len(case_ids) else None


def choose_next(case_ids, current, mode, input_fn=input):
    following = next_case(case_ids, current)
    if mode == 'single':
        return None, mode
    if mode == 'sequence':
        return following, mode
    while True:
        print('下一场：{}；输入 n 运行下一场，a 自动顺序运行，场景ID 指定场景，q 结束。'.format(
            following or '已到目录末尾'), flush=True)
        try:
            answer = input_fn('controller> ').strip()
        except EOFError:
            return None, mode
        if answer.lower() in ('', 'q', 'quit', 'exit'):
            return None, mode
        if answer.lower() in ('n', 'next', 'a', 'auto'):
            if following is None:
                print('没有下一场；可输入其他场景ID或q。', flush=True)
                continue
            return following, 'sequence' if answer.lower() in ('a', 'auto') else mode
        if answer in case_ids:
            return answer, mode
        print('场景不在当前公开目录内：' + answer, flush=True)


def child_command(args, case_id, out, reuse_images=True):
    command = [sys.executable, '-u', '-m', 'sdk.host',
        '--environment-image', args.environment_image, '--agent-image', args.agent_image,
        '--case', case_id, '--sim-gpu', args.sim_gpu, '--agent-gpu', args.agent_gpu,
        '--timeout', str(args.timeout), '--startup-timeout', str(args.startup_timeout),
        '--step-timeout', str(args.step_timeout), '--agent-cpus', str(args.agent_cpus),
        '--agent-memory', args.agent_memory, '--view', args.view, '--output', str(out)]
    if args.check_only: command.append('--check-only')
    if getattr(args, 'skip_check', False): command.append('--skip-check')
    if getattr(args, 'agent_host', None):
        command += ['--agent-host', args.agent_host,
                    '--agent-delay', str(getattr(args, 'agent_delay', 0.0))]
    return command


def complete_png(path):
    try:
        with path.open('rb') as stream:
            if stream.read(8) != b'\x89PNG\r\n\x1a\n':
                return False
            stream.seek(-12, os.SEEK_END)
            return stream.read() == b'\x00\x00\x00\x00IEND\xaeB`\x82'
    except (OSError, ValueError):
        return False


def latest_frame(directory):
    try:
        with os.scandir(directory) as entries:
            names = heapq.nlargest(3, (entry.name for entry in entries
                if re.fullmatch(r'[0-9]+\.png', entry.name)), key=lambda name: int(name[:-4]))
        return next((name for name in names if complete_png(directory / name)), None)
    except OSError:
        return None


class RateWindow:
    """Count events in sliding wall-clock windows (1s/5s), safe for HTTP readers."""

    def __init__(self, keep_s=6.0):
        self.events = collections.deque()  # (monotonic timestamp, event count)
        self.keep_s = keep_s
        self.lock = threading.Lock()

    def add(self, count, when=None):
        if not count or count <= 0:
            return
        now = time.monotonic() if when is None else when
        with self.lock:
            self.events.append((now, int(count)))
            self._trim(now)

    def _trim(self, now):
        while self.events and now - self.events[0][0] > self.keep_s:
            self.events.popleft()

    def rate(self, window_s):
        """Events per second over the last window_s seconds."""
        now = time.monotonic()
        with self.lock:
            self._trim(now)
            cutoff = now - window_s
            total = sum(count for stamp, count in self.events if stamp >= cutoff)
        return round(total / window_s, 2)


class PreviewSampler:
    """Watch PNG arrivals and controls.jsonl growth without touching the simulation."""

    def __init__(self, state, interval=0.1):
        self.state = state
        self.interval = interval
        self.preview = RateWindow()
        self.sim = RateWindow()
        self.last_frame = {}
        self.controls = {}
        self.last_key = None
        self.last_preview_id = None
        self.last_arrival = None
        self.stop = threading.Event()
        self.thread = None

    def start(self):
        try:
            self.sample()  # avoid an initial "not connected" window
        except (OSError, ValueError):
            pass
        self.thread = threading.Thread(target=self._run, name='preview-stats', daemon=True)
        self.thread.start()

    def close(self):
        self.stop.set()
        if self.thread is not None:
            self.thread.join(timeout=2)

    def _run(self):
        while not self.stop.wait(self.interval):
            try:
                self.sample()
            except (OSError, ValueError):
                pass

    def sample(self):
        with self.state.lock:
            out, key, views = self.state.out, self.state.case_key, self.state.views
        if not out:
            return
        if key != self.last_key:
            self.last_key, self.last_frame, self.controls = key, {}, {}
            self.last_preview_id, self.last_arrival = None, None
        for view in views:
            directory = out / 'evaluation/case' / (view + '_frames')
            name = latest_frame(directory)
            previous = self.last_frame.get(view)
            if name and name != previous:
                self.last_frame[view] = name
                frame_id = int(name[:-4])
                if self.last_preview_id is None or frame_id > self.last_preview_id:
                    self.last_preview_id = frame_id
                    self.preview.add(1)  # one refresh per new frame id, even with both views
                    self.last_arrival = time.time()
            elif not name:
                self.last_frame.pop(view, None)
        self._sample_controls(out, key)

    def _sample_controls(self, out, key):
        """Read only newly appended complete lines of controls.jsonl."""
        path = out / 'evaluation/case/controls.jsonl'
        record = self.controls.get(key)
        if record is None:
            record = dict(offset=0, last=None)
            self.controls[key] = record
        try:
            size = path.stat().st_size
        except OSError:
            return
        if size < record['offset']:
            record['offset'] = 0
        if size == record['offset']:
            return
        try:
            with path.open('rb') as stream:
                stream.seek(record['offset'])
                chunk = stream.read()
        except OSError:
            return
        head, separator, _ = chunk.rpartition(b'\n')
        if not separator:
            return  # last line still being written; retry next sample
        record['offset'] += len(head) + 1
        added, last = 0, None
        for line in head.split(b'\n'):
            line = line.strip()
            if not line:
                continue
            added += 1
            try:
                item = json.loads(line)
                last = dict(frame_id=int(item.get('frame_id') or 0),
                            simulation_time=float(item.get('simulation_time') or 0.0))
            except (ValueError, TypeError, AttributeError):
                pass
        if added:
            self.sim.add(added)
            record['last'] = last

    def stats(self):
        """JSON payload for the lightweight /stats endpoint."""
        with self.state.lock:
            out, key, case_id, status = self.state.out, self.state.case_key, self.state.case_id, self.state.status
        report = read_report(out) if out else {}
        images = {}
        for view in self.state.views:
            directory = out / 'evaluation/case' / (view + '_frames') if out else None
            name = latest_frame(directory) if directory else None
            images[view] = name
        frame_id = next((int(name[:-4]) for name in images.values() if name), None)
        last = (self.controls.get(key) or {}).get('last') if key else None
        connected = last is not None
        return dict(
            case=case_id, case_key=key, status=status,
            stage=report.get('stage', report.get('status', 'waiting')),
            preview_fps=self.preview.rate(1.0), preview_fps_5s=self.preview.rate(5.0),
            sim_fps=self.sim.rate(1.0) if connected else None,
            sim_fps_5s=self.sim.rate(5.0) if connected else None,
            frame_id=frame_id,
            sim_frame_id=last.get('frame_id') if last else None,
            simulation_time=last.get('simulation_time') if last else None,
            last_update=(datetime.datetime.fromtimestamp(self.last_arrival).isoformat(timespec='milliseconds')
                         if self.last_arrival else None),
            views=images,
            sim_note='' if connected else '未接入：未从 controls.jsonl 读到仿真步记录',
        )


class LiveState:
    def __init__(self, views):
        self.views = views
        self.lock = threading.Lock()
        self.out = None
        self.case_key = ''
        self.case_id = ''
        self.status = 'preparing'

    def activate(self, case_id, out, index):
        with self.lock:
            self.case_id, self.out, self.case_key = case_id, out, str(index)
            self.status = 'starting'

    def set_status(self, status):
        with self.lock:
            self.status = status

    def snapshot(self):
        with self.lock:
            out, key, case_id, status = self.out, self.case_key, self.case_id, self.status
        report = read_report(out) if out else {}
        images = {}
        for view in self.views:
            directory = out / 'evaluation/case' / (view + '_frames') if out else None
            name = latest_frame(directory) if directory else None
            images[view] = dict(name=name, url='/frame/{}?case={}&name={}'.format(view, key, name)
                               if name else None)
        return dict(case=case_id, case_key=key, status=status,
                    stage=report.get('stage', report.get('status', 'waiting')),
                    error=report.get('error'), views=images)

    def frame_path(self, view, key, name):
        with self.lock:
            if view not in self.views or key != self.case_key or not self.out:
                return None
            if not re.fullmatch(r'[0-9]+\.png', name):
                return None
            return self.out / 'evaluation/case' / (view + '_frames') / name


PREVIEW_HTML = '''<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>CARLA controller</title><style>
body{margin:0;padding:24px;background:#111827;color:#e5e7eb;font:16px system-ui}
h1{font-size:22px;margin:0 0 12px}#status{white-space:pre-wrap;color:#a5b4fc}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,480px),1fr));gap:20px}
section{background:#1f2937;border-radius:12px;padding:16px}h2{font-size:16px;margin-top:0}
img{display:block;width:100%;height:65vh;object-fit:contain;background:#030712}
small{color:#9ca3af}#error{color:#fca5a5;white-space:pre-wrap}
#fps{color:#86efac;white-space:pre-wrap;font-variant-numeric:tabular-nums}</style>
<h1>CARLA 场景实时预览</h1><p id="status">等待控制器…</p><p id="error"></p>
<p id="fps">FPS：预览 —（1s）/ —（5s）；仿真步率 —（1s）/ —（5s）</p><main></main>
<p><small>预览来自录像PNG，约5Hz；不改变仿真/算法频率。下一场和自动运行在控制器终端选择。</small></p>
<script>
const views=__VIEWS__, keys={};
for(const view of views){const box=document.createElement('section');
const title=document.createElement('h2');title.textContent=view==='front'?'主视图':'俯视图';
const img=document.createElement('img');img.id=view;img.alt='等待场景图像';
box.append(title,img);document.querySelector('main').append(box);}
async function refresh(){try{const response=await fetch('/api/status',{cache:'no-store'});
if(!response.ok)throw Error('连接中断');const data=await response.json();
document.querySelector('#status').textContent=`场景：${data.case||'—'}  状态：${data.status}  阶段：${data.stage}`;
document.querySelector('#error').textContent=data.error||'';
for(const view of views){const item=data.views[view],img=document.getElementById(view);
const key=data.case_key+':'+(item.name||'');
if(keys[view]!==key){keys[view]=key;if(item.url){img.src=item.url;img.onerror=()=>{delete keys[view]};}
else{img.removeAttribute('src');img.alt='等待当前场景图像';}}}
}catch(error){document.querySelector('#status').textContent='控制器已结束或连接中断；录像和日志保留在输出目录。';}
setTimeout(refresh,250);}refresh();
function fmt(v){return (v===null||v===undefined||!isFinite(v))?'—':Number(v).toFixed(1);}
async function refreshStats(){try{const response=await fetch('/stats',{cache:'no-store'});
if(!response.ok)throw Error('stats unavailable');const s=await response.json();
const sim=s.sim_fps===null?('未接入'+(s.sim_note?'：'+s.sim_note:'')):
  fmt(s.sim_fps)+'（1s）/ '+fmt(s.sim_fps_5s)+'（5s）';
document.getElementById('fps').textContent='FPS：预览 '+fmt(s.preview_fps)+'（1s）/ '+fmt(s.preview_fps_5s)+
  '（5s）；仿真步率 '+sim+'  帧号 '+(s.frame_id===null?'—':s.frame_id)+'  更新 '+(s.last_update||'—');
}catch(error){}setTimeout(refreshStats,800);}refreshStats();</script></html>'''



class PreviewServer:
    def __init__(self, state, port=0):
        self.state = state
        sampler = PreviewSampler(state)
        self.sampler = sampler
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *_args):
                pass

            def do_GET(handler):
                request = urlparse(handler.path)
                if request.path == '/':
                    body = PREVIEW_HTML.replace('__VIEWS__', json.dumps(state.views)).encode('utf-8')
                    content_type = 'text/html; charset=utf-8'
                elif request.path == '/api/status':
                    body = json.dumps(state.snapshot(), ensure_ascii=False).encode('utf-8')
                    content_type = 'application/json; charset=utf-8'
                elif request.path == '/stats':
                    body = json.dumps(sampler.stats(), ensure_ascii=False).encode('utf-8')
                    content_type = 'application/json; charset=utf-8'
                elif request.path.startswith('/frame/'):
                    query = parse_qs(request.query)
                    path = state.frame_path(request.path[len('/frame/'):],
                        query.get('case', [''])[0], query.get('name', [''])[0])
                    if path is None or not complete_png(path):
                        handler.send_error(404); return
                    try:
                        body = path.read_bytes()
                    except OSError:
                        handler.send_error(404); return
                    content_type = 'image/png'
                else:
                    handler.send_error(404); return
                handler.send_response(200)
                handler.send_header('Content-Type', content_type)
                handler.send_header('Content-Length', str(len(body)))
                handler.send_header('Cache-Control', 'no-store')
                handler.send_header('X-Content-Type-Options', 'nosniff')
                handler.end_headers()
                try:
                    handler.wfile.write(body)
                except (BrokenPipeError, ConnectionResetError):
                    pass
        self.server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
        self.server.daemon_threads = True
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.url = 'http://127.0.0.1:{}/'.format(self.server.server_port)

    def start(self):
        self.thread.start()
        self.sampler.start()

    def close(self):
        self.sampler.close()
        self.server.shutdown(); self.server.server_close(); self.thread.join(timeout=2)


def force_cleanup(report):
    """Last resort for an interrupted child; only its recorded unique names."""
    network = report.get('network', '')
    if not re.fullmatch(r'competition-test-[0-9a-f]{10}', network):
        return not report.get('containers') and not network
    ok = True
    commands = []
    for name in reversed(report.get('containers', [])):
        if name not in (network + '-agent', network + '-environment', network + '-check'):
            return False
        commands.append(['docker', 'rm', '-f', name])
    commands.append(['docker', 'network', 'rm', network])
    for command in commands:
        try:
            result = subprocess.run(command, capture_output=True, text=True, timeout=20)
            missing = 'No such container' in result.stderr or 'No such network' in result.stderr
            ok = ok and (result.returncode == 0 or missing)
        except (OSError, subprocess.TimeoutExpired):
            ok = False
    return ok


def execute_case(command, out, log_path):
    """Wait for the entire child workflow, including cleanup and GIF creation."""
    cancelled = False
    with log_path.open('w', encoding='utf-8') as log:
        process = subprocess.Popen(command, cwd=str(ROOT), stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace', start_new_session=True)
        def stream():
            for line in process.stdout:
                log.write(line); log.flush()
                print(line, end='', flush=True)
        reader = threading.Thread(target=stream, daemon=True); reader.start()
        try:
            code = process.wait()
        except KeyboardInterrupt:
            cancelled = True
            print('\n停止当前场景，等待容器清理和录像保存…', flush=True)
            try:
                os.killpg(process.pid, signal.SIGINT)
            except ProcessLookupError:
                pass
            try:
                code = process.wait(timeout=60)
            except (subprocess.TimeoutExpired, KeyboardInterrupt):
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                code = process.wait()
                report = read_report(out)
                report.update(status='cancelled', forced_cleanup=True, cleanup_ok=force_cleanup(report))
                if out.is_dir():
                    write_json(out / 'report.json', report)
        finally:
            reader.join(timeout=5)
            process.stdout.close()
    report = read_report(out)
    return dict(returncode=code, status=report.get('status', 'failed'),
                driving_status=report.get('driving', {}).get('status'),
                images_ready=bool(report.get('images')), cancelled=cancelled,
                cleanup_ok=report.get('cleanup_ok', not bool(report.get('network') or report.get('containers'))),
                error=report.get('error', ''), report=str(out / 'report.json'))


def run_controller(args, rows, execute=execute_case, input_fn=input):
    case_ids = [row['case_id'] for row in rows]
    current = args.case or case_ids[0]
    if current not in case_ids: raise ValueError('Case not in selected environment: '+current)
    if args.dry_run:
        planned = case_ids[case_ids.index(current):] if args.mode == 'sequence' else [current]
        if args.max_cases:
            planned = planned[:args.max_cases]
        print(json.dumps(dict(environment_image=args.environment_image, mode=args.mode, cases=planned,
            view=args.view, agent_image=args.agent_image, build='never',
            interactive_after_case=args.mode == 'interactive'), ensure_ascii=False, indent=2))
        return 0
    stamp = datetime.datetime.now().strftime('%Y%m%dT%H%M%S%f')
    session_dir = args.output.resolve() if args.output else ROOT / 'runs' / ('controller-' + stamp + '-' + uuid.uuid4().hex[:6])
    session_dir.mkdir(parents=True, exist_ok=False)
    views = [] if args.view == 'none' else ['front', 'topdown'] if args.view == 'both' else [args.view]
    state = LiveState(views)
    preview = None
    session = dict(status='running', environment_image=args.environment_image, agent_image=args.agent_image, mode=args.mode, view=args.view,
                   cases=[], output=str(session_dir))
    save = lambda: write_json(session_dir / 'session.json', session)
    save()
    print('Controller output: ' + str(session_dir), flush=True)
    mode = args.mode
    images_ready = True
    try:
        if views:
            preview = PreviewServer(state, args.preview_port); preview.start()
            session['preview_url'] = preview.url; save()
            print('实时预览：' + preview.url, flush=True)
            if not args.no_open_browser:
                try:
                    if not webbrowser.open(preview.url):
                        print('未能自动打开浏览器，请手动打开预览地址。', flush=True)
                except webbrowser.Error:
                    print('请手动打开预览地址。', flush=True)
        while current is not None:
            index = len(session['cases']) + 1
            out = session_dir / ('{:04d}-{}'.format(index, current))
            reuse = True
            command = child_command(args, current, out, reuse)
            item = dict(index=index, case=current, status='running', command=command, output=str(out))
            session['cases'].append(item); save(); state.activate(current, out, index)
            print('\n=== 第{}轮：{}，{}镜像 ==='.format(index, current, '复用' if reuse else '构建'), flush=True)
            try:
                result = execute(command, out, session_dir / ('{:04d}-{}.log'.format(index, current)))
            except Exception as exc:
                item.update(status='failed', returncode=None, error=str(exc)); save()
                raise
            item.update(result); save(); state.set_status(result['status'])
            images_ready = images_ready or result.get('images_ready', False)
            if result.get('cancelled'):
                session['status'] = 'cancelled'; break
            completed = result['returncode'] == 0 and result['status'] == 'completed'
            if not result.get('cleanup_ok', True):
                session.update(status='failed', error='Container cleanup was not confirmed; no next case started.'); break
            if not completed and not args.continue_on_error:
                session.update(status='failed', error='Workflow failed; inspect the case report before continuing.'); break
            if args.max_cases and index >= args.max_cases:
                break
            current, mode = choose_next(case_ids, current, mode, input_fn)
            session['mode'] = mode; save()
        if session['status'] == 'running':
            session['status'] = 'completed' if all(item['status'] == 'completed' and item['returncode'] == 0
                for item in session['cases']) else 'failed'
    except KeyboardInterrupt:
        session['status'] = 'cancelled'
    except Exception as exc:
        session.update(status='failed', error=str(exc))
    finally:
        state.set_status(session['status']); save()
        if preview:
            preview.close()
        print('Controller report: ' + str(session_dir / 'session.json'), flush=True)
    return 0 if session['status'] == 'completed' else 130 if session['status'] == 'cancelled' else 2


def parser():
    p=argparse.ArgumentParser(description='通用双镜像测试入口：不构建镜像，不依赖任何特定算法。')
    p.add_argument('--environment-image',default=DEFAULT_ENVIRONMENT)
    p.add_argument('--agent-image',help='参赛镜像标签或ID；查询场景和接口时无需提供')
    p.add_argument('--case',help='场景编号；默认所选环境的第一例')
    p.add_argument('--mode',choices=['single','sequence','interactive'],default='single')
    p.add_argument('--max-cases',type=int,default=0)
    p.add_argument('--sim-gpu',default='0');p.add_argument('--agent-gpu',default='0',help='GPU编号，CPU算法使用none')
    p.add_argument('--agent-cpus',type=int,default=16);p.add_argument('--agent-memory',default='20g')
    p.add_argument('--agent-host',default=None,help='分布式调试：远端 Agent 服务 IP')
    p.add_argument('--agent-delay',type=float,default=0.0,help='分布式调试：每步转发前节流秒数')
    p.add_argument('--timeout',type=float,default=3600)
    p.add_argument('--startup-timeout',type=float,default=180)
    p.add_argument('--step-timeout',type=float,default=30)
    p.add_argument('--view',choices=['none','front','topdown','both'],default='none',help='选择要保存和预览的录像视角')
    p.add_argument('--check-only',action='store_true',help='只验证标准接口，不运行驾驶场景')
    p.add_argument('--skip-check',action='store_true',help='本地分布式调试：跳过重复的接口自检')
    p.add_argument('--continue-on-error',action='store_true')
    p.add_argument('--preview-port',type=int,default=0);p.add_argument('--no-open-browser',action='store_true')
    p.add_argument('--output',type=Path)
    p.add_argument('--list-cases',action='store_true',help='从环境镜像读取场景目录；不需要算法镜像')
    p.add_argument('--show-interface',action='store_true',help='从环境镜像查询传感器、频率及协议')
    p.add_argument('--dry-run',action='store_true',help='只读取环境目录并显示计划，不启动驾驶测试')
    p.add_argument('--use-existing-images',action='store_true',help='兼容旧命令；本入口始终只使用已有镜像')
    return p

def main(argv=None):
    p=parser();args=p.parse_args(argv)
    if min(args.timeout,args.startup_timeout,args.step_timeout,args.agent_cpus)<=0 or args.max_cases<0 or not 0<=args.preview_port<=65535:
        p.error('超时和CPU数须为正数，max-cases须非负，预览端口范围0~65535')
    if not (args.list_cases or args.show_interface) and not args.agent_image:
        p.error('测试必须指定 --agent-image；Controller没有默认算法')
    try:info=environment_info(args.environment_image)
    except Exception as exc:p.error(str(exc))
    rows=info['cases']
    # Pin this session to the inspected environment image even if a tag is moved later.
    args.environment_image=info['image_id']
    if args.show_interface:
        print(json.dumps({k:v for k,v in info.items() if k!='cases'},indent=2,ensure_ascii=False));return 0
    if args.list_cases:
        for row in rows:print('{}\t{}\t{}\t{}'.format(row['case_id'],row['scene'],row['level'],row['town']))
        return 0
    if args.case and args.case not in [r['case_id'] for r in rows]:p.error('场景不在所选环境镜像中')
    if args.mode=='interactive' and not args.dry_run and not sys.stdin.isatty():p.error('interactive模式需要交互终端')
    if args.output and args.output.exists() and not args.dry_run:p.error('请选择新的输出目录')
    return run_controller(args,rows)

if __name__=='__main__':
    def interrupted(*_):raise KeyboardInterrupt
    signal.signal(signal.SIGTERM,interrupted)
    raise SystemExit(main())
