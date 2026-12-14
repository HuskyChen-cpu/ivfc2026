#!/usr/bin/env python3
"""工作站只读资源监控：CPU / GPU / 内存 / 磁盘 / 网络 / 进程 / 容器。

仅绑定 127.0.0.1:8888；所有数据来自本机命令，不修改任何系统状态。
"""
from __future__ import annotations

import json
import re
import subprocess
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = 8888
DATA_DISKS = [
    "/media/root1/fa7919b0-3b1a-42ed-b910-1df21677c58b",
    "/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71",
]
SIM_ROOT = Path("/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/closed_loop_results/r12_first")
SIM_CASES = ["S1-0093", "S2-0143"]
PLAN_FILE = Path("/home/root1/桌面/autocar/Open_Docker/tools/task_plan.json")


def run(cmd: str, timeout: float = 4.0) -> str:
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return p.stdout.strip()
    except Exception:
        return ""


def read_meminfo() -> dict:
    vals = {}
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            k, _, rest = line.partition(":")
            vals[k] = int(rest.strip().split()[0]) / 1024.0  # MB
    except Exception:
        pass
    total = vals.get("MemTotal", 0.0)
    avail = vals.get("MemAvailable", 0.0)
    return dict(total_mb=round(total), available_mb=round(avail),
                used_mb=round(total - avail),
                pct=round(100.0 * (total - avail) / total, 1) if total else 0.0,
                swap_total_mb=round(vals.get("SwapTotal", 0.0)),
                swap_free_mb=round(vals.get("SwapFree", 0.0)))


def read_net() -> dict:
    def counters():
        rx = tx = 0
        try:
            for line in Path("/proc/net/dev").read_text().splitlines()[2:]:
                parts = line.split()
                if len(parts) >= 10:
                    rx += int(parts[1]); tx += int(parts[9])
        except Exception:
            pass
        return rx, tx
    return counters()


_prev_net = [None]
_prev_cpu = [None]


def cpu_pct() -> float:
    def snap():
        parts = Path("/proc/stat").read_text().splitlines()[0].split()[1:]
        nums = [int(x) for x in parts]
        return nums[3] + nums[4], sum(nums)
    now = snap()
    old = _prev_cpu[0]
    _prev_cpu[0] = now
    if not old:
        return 0.0
    dt = now[1] - old[1]
    di = now[0] - old[0]
    return round(100.0 * (1.0 - di / dt), 1) if dt > 0 else 0.0


def gpu_info() -> list:
    out = run("nvidia-smi --query-gpu=index,name,memory.used,memory.total,utilization.gpu,"
              "power.draw,temperature.gpu --format=csv,noheader,nounits", 4)
    gpus = []
    for line in out.splitlines():
        p = [x.strip() for x in line.split(",")]
        if len(p) < 7:
            continue
        def num(x):
            try:
                return float(x)
            except Exception:
                return 0.0
        gpus.append(dict(index=p[0], name=p[1], mem_used_mb=round(num(p[2])),
                         mem_total_mb=round(num(p[3])), util_pct=round(num(p[4]), 1),
                         power_w=round(num(p[5]), 1), temp_c=round(num(p[6]), 1)))
    procs = []
    out2 = run("nvidia-smi --query-compute-apps=pid,process_name,used_memory "
               "--format=csv,noheader,nounits", 4)
    for line in out2.splitlines():
        p = [x.strip() for x in line.split(",")]
        if len(p) >= 3:
            procs.append(dict(pid=p[0], name=p[1], mem_mb=p[2]))
    return dict(gpus=gpus, processes=procs)


def disks() -> list:
    out = run("df -P -B1 / /home /tmp " + " ".join(DATA_DISKS), 4)
    result = []
    seen = set()
    for line in out.splitlines()[1:]:
        p = line.split()
        if len(p) < 6 or p[0] in seen:
            continue
        seen.add(p[0])
        total = int(p[1]) / 1024 ** 3
        used = int(p[2]) / 1024 ** 3
        if total < 1:
            continue
        result.append(dict(mount=p[5], total_gb=round(total, 1), used_gb=round(used, 1),
                           pct=round(100.0 * used / total, 1)))
    return result


def top_procs() -> list:
    out = run("ps -eo pid,user,pcpu,pmem,rss,comm --sort=-pcpu | head -10", 4)
    rows = []
    for line in out.splitlines()[1:]:
        p = line.split()
        if len(p) >= 6:
            rows.append(dict(pid=p[0], user=p[1], cpu=float(p[2]), mem=float(p[3]),
                             rss_mb=round(float(p[4]) / 1024), name=p[5]))
    return rows


def containers() -> list:
    out = run("docker ps --format '{{.Names}}|{{.Status}}|{{.Image}}'", 4)
    rows = []
    stats = {}
    s = run("docker stats --no-stream --format '{{.Name}}|{{.CPUPerc}}|{{.MemPerc}}|{{.MemUsage}}'", 6)
    for line in s.splitlines():
        p = line.split("|")
        if len(p) >= 3:
            stats[p[0]] = dict(cpu=p[1], mem=p[2], usage=p[3])
    for line in out.splitlines():
        p = line.split("|")
        if len(p) >= 3:
            rows.append(dict(name=p[0], status=p[1], image=p[2],
                             cpu=stats.get(p[0], {}).get("cpu"),
                             mem=stats.get(p[0], {}).get("mem"),
                             usage=stats.get(p[0], {}).get("usage")))
    return rows


def sim_status() -> dict:
    """闭环进度与官方判定：只读产物文件，缺失写 null。"""
    rows = []
    current = None
    try:
        for line in (SIM_ROOT / "run.log").read_text(errors="replace").splitlines():
            m = re.search(r"CASE (\S+) start", line)
            if m:
                current = m.group(1)
    except Exception:
        pass
    for case in SIM_CASES:
        d = SIM_ROOT / case
        session = {}
        try:
            session = (json.load(open(d / "session.json")).get("cases") or [{}])[0]
        except Exception:
            pass
        attempts = sorted([p for p in d.iterdir() if p.is_dir()],
                          key=lambda p: p.name) if d.is_dir() else []
        att = attempts[-1] if attempts else None
        report, official = {}, {}
        route = None
        frame = simtime = steps = last_total = None
        if att:
            try:
                report = json.load(open(att / "report.json"))
            except Exception:
                pass
            for p in (att / "evaluation/case/summary.json", att / "summary.json"):
                if p.is_file():
                    try:
                        official = json.load(open(p))
                        break
                    except Exception:
                        pass
            try:
                rp = list((att / "evaluation/case").glob("RouteScenario_*.json"))
                if rp:
                    rj = json.load(open(rp[-1]))
                    route = dict(success=rj.get("success"), criteria=rj.get("criteria"))
            except Exception:
                pass
            ev = att / "algorithm_output/agent_events.jsonl"
            if ev.is_file():
                try:
                    for line in ev.read_text(errors="replace").splitlines():
                        try:
                            o = json.loads(line)
                        except Exception:
                            continue
                        if o.get("type") == "step":
                            steps = (steps or 0) + 1
                            frame = o.get("frame_id")
                            simtime = o.get("simulation_time")
                            last_total = (o.get("timing_ms") or {}).get("total")
                except Exception:
                    pass
        verdict = official.get("status") if official else None
        if route:
            verdict = "passed" if route.get("success") is True else "task_failed"
        rows.append(dict(case=case,
                         status=session.get("status") or session.get("driving_status") or report.get("status"),
                         report=report.get("status"), verdict=verdict,
                         frame=frame, sim_time=round(simtime, 2) if simtime else None,
                         steps=steps, last_total_ms=last_total,
                         criteria=route.get("criteria") if route else None))
    return dict(current=current, cases=rows)


def plan_status():
    try:
        return json.load(open(PLAN_FILE))
    except Exception:
        return dict(updated_at=None, tasks=[])


_cache = dict(data=None, at=0.0)


def collect():
    cpu = cpu_pct()
    net = read_net()
    old = _prev_net[0]
    _prev_net[0] = net
    dt = max(0.001, time.time() - _cache["at"])
    rx = max(0, net[0] - old[0]) / dt / 1024 ** 2 if old else 0.0
    tx = max(0, net[1] - old[1]) / dt / 1024 ** 2 if old else 0.0
    load = Path("/proc/loadavg").read_text().split()[:3] if Path("/proc/loadavg").exists() else []
    return dict(
        ts=time.strftime("%F %T"), host="192.168.50.2",
        cpu=dict(pct=cpu, loadavg=[float(x) for x in load], cores=__import__("os").cpu_count()),
        memory=read_meminfo(), gpu=gpu_info(), disks=disks(),
        net=dict(rx_mbps=round(rx, 2), tx_mbps=round(tx, 2)),
        processes=top_procs(), containers=containers(), sim=sim_status(), plan=plan_status(),
    )


def poller():
    while True:
        try:
            _cache["data"] = collect()
            _cache["at"] = time.time()
        except Exception:
            pass
        time.sleep(3)


HTML = r"""<!DOCTYPE html><html><head><meta charset='utf-8'><title>IVFC 工作站资源监控</title>
<style>
*{box-sizing:border-box}body{margin:0;padding:22px;background:#0d1117;color:#e6edf3;
font:14px/1.5 "Segoe UI",system-ui,"Microsoft YaHei"}
h1{font-size:20px;margin:0 0 4px}#ts{color:#8b949e;font-size:12px;margin-bottom:16px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:14px}
.card{background:#161b22;border:1px solid #30363d;border-radius:10px;padding:14px}
.card h2{margin:0 0 8px;font-size:13px;color:#8b949e;font-weight:600}
.big{font-size:28px;font-weight:700;font-variant-numeric:tabular-nums}
.sub{color:#8b949e;font-size:12px}
.bar{height:7px;background:#21262d;border-radius:4px;margin-top:8px;overflow:hidden}
.bar>i{display:block;height:100%;background:#3fb950}
.bar.warn>i{background:#d29922}.bar.hot>i{background:#f85149}
table{width:100%;border-collapse:collapse;margin-top:8px;font-size:12px}
th,td{text-align:left;padding:4px 6px;border-bottom:1px solid #21262d;white-space:nowrap}
th{color:#8b949e;font-weight:600}
.warn{color:#d29922}.hot{color:#f85149}.ok{color:#3fb950}
.mono{font-family:ui-monospace,Consolas,monospace}
</style></head><body>
<h1>IVFC 工作站资源监控 <span class='sub'>192.168.50.2 · 只读 · 3s 刷新</span></h1>
<div id='ts'>连接中…</div>
<div class='cards' id='cards'></div>
<div style='display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px'>
<div class='card'><h2>磁盘</h2><div id='disks'></div></div>
<div class='card'><h2>GPU 进程 / 网络</h2><div id='gpuproc'></div></div>
</div>
<div style='display:grid;grid-template-columns:1fr 1fr;gap:14px;margin-top:14px'>
<div class='card'><h2>Top 进程</h2><div id='procs'></div></div>
<div class='card'><h2>Docker 容器</h2><div id='dockers'></div></div>
</div>
<div class='card' style='margin-top:14px'><h2>闭环仿真进度 / 官方判定</h2><div id='sim'></div></div>
<div class='card' style='margin-top:14px'><h2>长时间任务规划表 <span id='plan_ts' class='sub'></span></h2><div id='plan'></div></div>
<script>
function cls(p){return p>=90?'hot':p>=70?'warn':''}
function bar(p){return `<div class='bar ${cls(p)}'><i style='width:${Math.min(100,p)}%'></i></div>`}
function esc(s){return String(s==null?'null':s).replace(/[&<>]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;'}[c]))}
async function load(){
 try{
  const d=await (await fetch('/api/metrics',{cache:'no-store'})).json();
  document.getElementById('ts').textContent='更新 '+d.ts+' · CPU '+d.cpu.pct+'% · 负载 '+d.cpu.loadavg.join(' / ')+' · '+d.cpu.cores+' 核';
  let h='';
  h+=`<div class='card'><h2>CPU</h2><div class='big ${cls(d.cpu.pct)}'>${d.cpu.pct}%</div>${bar(d.cpu.pct)}<div class='sub'>load ${d.cpu.loadavg.join(' / ')}</div></div>`;
  h+=`<div class='card'><h2>内存</h2><div class='big ${cls(d.memory.pct)}'>${d.memory.pct}%</div>${bar(d.memory.pct)}<div class='sub'>${d.memory.used_mb} / ${d.memory.total_mb} MB · avail ${d.memory.available_mb}</div></div>`;
  for(const g of d.gpu.gpus){const p=g.mem_total_mb?100*g.mem_used_mb/g.mem_total_mb:0;
   h+=`<div class='card'><h2>GPU${g.index} ${esc(g.name)}</h2><div class='big ${cls(p)}'>${p.toFixed(1)}%</div>${bar(p)}<div class='sub'>显存 ${g.mem_used_mb}/${g.mem_total_mb} MB · util ${g.util_pct}% · ${g.power_w}W · ${g.temp_c}°C</div></div>`}
  h+=`<div class='card'><h2>网络</h2><div class='big'>${d.net.rx_mbps}</div><div class='sub'>RX MB/s · TX ${d.net.tx_mbps} MB/s</div></div>`;
  document.getElementById('cards').innerHTML=h;
  document.getElementById('disks').innerHTML='<table><tr><th>挂载点</th><th>已用/总量</th><th>占比</th></tr>'+d.disks.map(x=>`<tr><td class='mono'>${esc(x.mount)}</td><td>${x.used_gb}/${x.total_gb} GB</td><td class='${cls(x.pct)}'>${x.pct}%</td></tr>`).join('')+'</table>';
  document.getElementById('gpuproc').innerHTML="<div class='sub'>"+(d.gpu.processes.length?d.gpu.processes.map(p=>`pid ${esc(p.pid)} ${esc(p.name)} ${esc(p.mem_mb)} MB`).join('<br>'):'无 GPU 计算进程')+"</div>";
  document.getElementById('procs').innerHTML='<table><tr><th>PID</th><th>用户</th><th>CPU%</th><th>RSS MB</th><th>进程</th></tr>'+d.processes.map(p=>`<tr><td>${p.pid}</td><td>${esc(p.user)}</td><td class='${cls(p.cpu)}'>${p.cpu}</td><td>${p.rss_mb}</td><td>${esc(p.name)}</td></tr>`).join('')+'</table>';
  document.getElementById('dockers').innerHTML='<table><tr><th>容器</th><th>状态</th><th>CPU</th><th>MEM</th></tr>'+d.containers.map(x=>`<tr><td>${esc(x.name)}</td><td>${esc(x.status)}</td><td>${esc(x.cpu)}</td><td>${esc(x.mem)}</td></tr>`).join('')+'</table>';
  const sim=d.sim||{current:null,cases:[]};
  document.getElementById('sim').innerHTML="<table><tr><th>case</th><th>状态</th><th>帧号</th><th>仿真时间</th><th>步数</th><th>末步耗时</th><th>官方判定</th></tr>"+sim.cases.map(x=>`<tr><td>${esc(x.case)}</td><td>${esc(x.status)}</td><td>${esc(x.frame)}</td><td>${esc(x.sim_time)} s</td><td>${esc(x.steps)}</td><td>${esc(x.last_total_ms)} ms</td><td class='${x.verdict==='passed'?'ok':x.verdict?'hot':''}'>${esc(x.verdict)}</td></tr>`).join('')+"</table><div class='sub'>当前 case: "+esc(sim.current)+"</div>";
  const plan=d.plan||{updated_at:null,tasks:[]};
  document.getElementById('plan_ts').textContent='更新 '+esc(plan.updated_at);
  document.getElementById('plan').innerHTML="<table><tr><th>任务</th><th>状态</th><th>详情</th></tr>"+plan.tasks.map(x=>`<tr><td>${esc(x.name)}</td><td class='${x.status==='done'?'ok':x.status==='running'?'warn':x.status==='blocked'?'hot':''}'>${esc(x.status)}</td><td>${esc(x.detail)}</td></tr>`).join('')+"</table>";
 }catch(e){document.getElementById('ts').textContent='连接失败: '+e}
}
load();setInterval(load,3000);
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_a):
        pass

    def do_GET(self):
        if self.path == "/api/metrics":
            body = json.dumps(_cache["data"] or {}, ensure_ascii=False).encode()
            ctype = "application/json; charset=utf-8"
        elif self.path in ("/", "/index.html"):
            body = HTML.encode()
            ctype = "text/html; charset=utf-8"
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    threading.Thread(target=poller, daemon=True).start()
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
