#!/usr/bin/env python3
"""双端采集进度面板：本地 mixed_expand + 工作站 ws_expand + 镜像传输。

只读：本地读日志/session.json，工作站走一次 ssh。缺数据一律显示 null。
输出 tools/dual_progress.html，5 秒自动刷新，无外部 CDN。
"""
from __future__ import annotations
import glob
import json
import os
import re
import subprocess
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOCAL_RUN = os.path.join(ROOT, 'autopilot_collect', 'runs', 'high-quality-s2-expand')
LOCAL_LOG = os.path.join(ROOT, 'autopilot_collect', 'collect_s2_expand.log')
LOCAL_TSV = os.path.join(ROOT, 'autopilot_collect', 'mixed_expand.tsv')
OUT = os.path.join(HERE, 'dual_progress.html')
# 本地实时画面走 8765 的 MJPEG 流；工作站那一侧用自己的 8766 流，此处不动。
MJPEG_URL = 'http://127.0.0.1:8765/preview/stream.mjpg'
WS = '/home/root1/桌面/autocar/Open_Docker'
WS_RUN = '/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/ws_collect/runs/ws-expand'
WS_LOG = '/media/root1/3b683efe-17ed-4ba0-86a6-7e4e1bbe8e71/tmp/datasets/ws_collect/ws_collect.log'
SSH = ['ssh', '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=6', 'root1@192.168.50.2']
CACHE = os.path.join('/tmp/opencode', 'dual_progress_ws.json')
CACHE_TTL = 8


def sh(cmd, timeout=20):
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout).stdout
    except Exception:
        return ''


def esc(x):
    return str(x).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def count_rows(path):
    try:
        with open(path, 'rb') as fh:
            return sum(1 for _ in fh)
    except Exception:
        return None


def local_state():
    state = sh(['systemctl', '--user', 'show', '-p', 'ActiveState', '-p', 'SubState',
                '--value', 'ivfc-s2-collect.service']).split()
    tail = ''
    try:
        with open(LOCAL_LOG, 'r', errors='replace') as fh:
            tail = ''.join(fh.readlines()[-120:])
    except Exception:
        pass
    cur = None
    m = re.findall(r'\[(\d+)/(\d+)\]\s+(\S+)', tail)
    if m:
        cur = dict(idx=int(m[-1][0]), total=int(m[-1][1]), case=m[-1][2])
    last = None
    for line in tail.splitlines()[::-1]:
        if line.startswith(('  OK:', '  FAIL:')):
            last = line.strip()
            break
    passed = failed = done = 0
    for d in glob.glob(os.path.join(LOCAL_RUN, '[0-9][0-9][0-9]_*')):
        s = os.path.join(d, 'session.json')
        if not os.path.isfile(s):
            continue
        try:
            c = (json.load(open(s)).get('cases') or [{}])[0]
        except Exception:
            continue
        if (c.get('status') or '') != 'completed':
            continue
        done += 1
        if c.get('driving_status') == 'passed':
            passed += 1
        else:
            failed += 1
    # 面板手动跳过：skip_server.py 在 case 目录写 manual_skip.json，
    # 并在 collect_s2_expand.log 追加 SKIP 行；这里只读这两个标记。
    skipped = 0
    for d in glob.glob(os.path.join(LOCAL_RUN, '[0-9][0-9][0-9]_*')):
        if os.path.isfile(os.path.join(d, 'manual_skip.json')):
            skipped += 1
    last_skip = None
    for line in tail.splitlines()[::-1]:
        if line.startswith('SKIP: manual skip by dashboard button'):
            last_skip = line.strip()
            break
    pts = len(glob.glob(os.path.join(LOCAL_RUN, 'features', '*', '*.pt')))
    # 只读探测当前 case 是否已有 camera JPEG，无图时面板显示 null 占位文字。
    frames = 0
    if cur:
        frames = len(glob.glob(os.path.join(
            LOCAL_RUN, '*%s' % cur['case'], '0001-*', 'evaluation', 'case',
            'autopilot', 'cameras', 'front', '*.jpg')))
    gpu = sh(['nvidia-smi', '--query-gpu=memory.used,utilization.gpu',
              '--format=csv,noheader']).strip()
    transfer = None
    pid = sh(['pgrep', '-f', '^docker save autocar-environment']).strip().split()
    if pid:
        try:
            io = open('/proc/%s/io' % pid[0]).read()
            rchar = int(re.search(r'rchar:\s*(\d+)', io).group(1))
            transfer = dict(gb=rchar / 1024 ** 3)
        except Exception:
            transfer = dict(gb=None)
    try:
        log2 = open('/tmp/opencode/ws_image_transfer3.log', errors='replace').read()
    except Exception:
        log2 = ''
    transfer_state = ('done' if 'agent rc=0' in log2 else
                      'env_done' if 'env rc=0' in log2 else
                      'running' if transfer else 'idle')
    return dict(state=state, cur=cur, last=last, passed=passed, failed=failed,
                done=done, skipped=skipped, last_skip=last_skip,
                pts=pts, frames=frames, gpu=gpu, transfer=transfer,
                transfer_state=transfer_state,
                r10=count_rows(os.path.join(ROOT, 'data', 'sft', 'r10_mixed.jsonl')))


REMOTE = r'''
set -u
echo "@@state"; systemctl --user show -p ActiveState -p SubState --value ivfc-ws-collect.service 2>/dev/null
echo "@@root"; docker info --format '{{.DockerRootDir}}' 2>/dev/null
echo "@@df"; df -h / "__DISK__" 2>/dev/null | tail -2
echo "@@images"; docker images --format '{{.Repository}}:{{.Tag}} {{.Size}}' 2>/dev/null | grep -E 'autopilot-basic-v3|sft-collect' || true
echo "@@gpu"; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader 2>/dev/null
echo "@@log"; tail -n 80 "__LOG__" 2>/dev/null || true
echo "@@rows"; python3 - "__RUN__" <<'PY' 2>/dev/null || true
import glob,json,os,sys
root=sys.argv[1]; p=f=0
for d in glob.glob(os.path.join(root,'[0-9][0-9][0-9]_*')):
    s=os.path.join(d,'session.json')
    if not os.path.isfile(s): continue
    try: c=(json.load(open(s)).get('cases') or [{}])[0]
    except Exception: continue
    if (c.get('status') or '')!='completed': continue
    if c.get('driving_status')=='passed': p+=1
    else: f+=1
print(p,f)
PY
echo "@@pts"; find "__RUN__/features" -name '*.pt' 2>/dev/null | wc -l
'''


def remote_state():
    try:
        if os.path.isfile(CACHE) and time.time() - os.path.getmtime(CACHE) < CACHE_TTL:
            return json.load(open(CACHE))
    except Exception:
        pass
    script = (REMOTE.replace('__DISK__', '/media/root1/fa7919b0-3b1a-42ed-b910-1df21677c58b')
              .replace('__LOG__', WS_LOG).replace('__RUN__', WS_RUN))
    # ssh 直接把脚本作为远端命令执行；不要用 `bash -s`（无 stdin 会挂到超时）
    try:
        p = subprocess.run(SSH + [script], capture_output=True, text=True, timeout=25)
        raw = p.stdout
    except Exception:
        raw = ''
    out = {}
    for block in re.split(r'^@@', raw, flags=re.M):
        if not block.strip():
            continue
        key, _, val = block.partition('\n')
        out[key.strip()] = val.rstrip('\n')
    data = {}
    try:
        st = out.get('state', '').split()
        data['state'] = st
        data['root'] = out.get('root', '').strip()
        dfb = [l for l in out.get('df', '').splitlines() if l.strip()]
        data['df'] = dfb
        data['images'] = out.get('images', '').strip()
        data['gpu'] = out.get('gpu', '').strip()
        log = out.get('log', '')
        data['last_log'] = log.splitlines()[-1] if log.strip() else None
        m = re.findall(r'\[(\d+)/(\d+)\]\s+(\S+)', log)
        data['cur'] = dict(idx=int(m[-1][0]), total=int(m[-1][1]), case=m[-1][2]) if m else None
        last = None
        for line in log.splitlines()[::-1]:
            if line.startswith(('  OK:', '  FAIL:')):
                last = line.strip()
                break
        data['last'] = last
        rows = out.get('rows', '').split()
        data['passed'] = int(rows[0]) if len(rows) >= 2 else None
        data['failed'] = int(rows[1]) if len(rows) >= 2 else None
        try:
            data['pts'] = int(out.get('pts', '').strip())
        except Exception:
            data['pts'] = None
        data['ok'] = True
    except Exception:
        data = dict(ok=False)
    try:
        json.dump(data, open(CACHE, 'w'))
    except Exception:
        pass
    return data


def bar(done, total, color='#4cc2ff'):
    try:
        pct = max(0.0, min(100.0, 100.0 * done / total))
    except Exception:
        pct = 0.0
    return ('<div class="bar"><i style="width:%.1f%%;background:%s"></i></div>'
            '<div class="sub">%.1f%%</div>' % (pct, color, pct))


def card(title, items, accent='#4cc2ff'):
    rows = ''.join('<div class="kv"><span>%s</span><b>%s</b></div>' % (esc(k), v)
                   for k, v in items)
    return ('<section class="card" style="border-top:3px solid %s">'
            '<h2>%s</h2>%s</section>' % (accent, esc(title), rows))


def main():
    L = local_state()
    R = remote_state()
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    lc = L['cur']
    rc = R.get('cur') if R.get('ok') else None
    local_prog = bar(lc['idx'] - 1, lc['total']) if lc else '<div class="sub">null</div>'
    ws_prog = bar(rc['idx'] - 1, rc['total'], '#7ee787') if rc else '<div class="sub">null</div>'
    t = L['transfer']
    if L['transfer_state'] == 'done':
        transfer_txt = '两个镜像都已加载完成'
    elif L['transfer_state'] == 'env_done':
        transfer_txt = '环境镜像完成，正在传 agent 镜像'
    elif L['transfer_state'] == 'running':
        transfer_txt = '传输中 · 已读 %.1f GB' % (t['gb'] or 0)
    else:
        transfer_txt = '未在传输'
    ws_state = ' '.join(R.get('state') or []) if R.get('ok') else 'null'
    root = R.get('root') or 'null' if R.get('ok') else 'null'
    df = '<br>'.join(esc(x) for x in (R.get('df') or [])) if R.get('ok') else 'null'
    gpu = R.get('gpu') or 'null' if R.get('ok') else 'null'

    local_card = card('本地 · mixed_expand', [
        ('服务', esc(' '.join(L['state']) or 'null')),
        ('当前', ('[%d/%d] %s' % (lc['idx'], lc['total'], lc['case'])) if lc else 'null'),
        ('完成', '%d 个（passed %d / failed %d / skipped %d）'
         % (L['done'], L['passed'], L['failed'], L['skipped'])),
        ('手动跳过', esc(L['last_skip'] or 'null')),
        ('特征', '<b>%d</b> 个 .pt' % L['pts']),
        ('实时画面', ('<img class="thumb" src="%s" alt="本地采集实时画面（MJPEG 流）">' % MJPEG_URL)
         + ('<div class="sub">当前 case 帧数：%d</div>' % L['frames'] if L['frames']
            else '<div class="sub">画面：null（当前 case 尚无 camera JPEG）</div>')),
        ('r10_mixed', '%s 行' % (L['r10'] if L['r10'] is not None else 'null')),
        ('GPU', esc(L['gpu'] or 'null')),
        ('最近结果', esc(L['last'] or 'null')),
    ]) + local_prog

    ws_card = card('工作站 · ws_expand', [
        ('服务', esc(ws_state)),
        ('当前', ('[%d/%d] %s' % (rc['idx'], rc['total'], rc['case'])) if rc else 'null'),
        ('完成', ('passed %s / failed %s' % (R.get('passed'), R.get('failed')))
         if R.get('ok') else 'null'),
        ('特征', ('%s 个 .pt' % R.get('pts')) if R.get('ok') else 'null'),
        ('Docker root', esc(root)),
        ('GPU', esc(gpu)),
        ('最近结果', esc(R.get('last') or 'null') if R.get('ok') else 'null'),
    ], '#7ee787') + ws_prog

    html = """<!DOCTYPE html><html><head><meta charset="utf-8">
<meta http-equiv="refresh" content="5">
<title>IVFC 双端采集进度</title>
<style>
*{box-sizing:border-box}
body{margin:0;padding:24px;background:#0e1014;color:#e8eef5;
 font-family:"Segoe UI","Microsoft YaHei",sans-serif;font-size:13px}
.wrap{max-width:1200px;margin:0 auto}
.head{display:flex;align-items:center;justify-content:space-between;margin-bottom:16px}
h1{font-size:18px;margin:0;letter-spacing:.5px}
.live{color:#7ee787;font-weight:600}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px}
.card{background:#191b20;border:1px solid #343a44;border-radius:10px;padding:16px 18px;margin-bottom:16px}
.card h2{font-size:14px;margin:0 0 12px;color:#cfd8e3}
.kv{display:flex;justify-content:space-between;gap:12px;padding:6px 0;border-bottom:1px dashed #2a2f37}
.kv span{color:#8b97a8}.kv b{font-weight:600;text-align:right;word-break:break-all}
.bar{height:10px;background:#0e1014;border-radius:6px;overflow:hidden;margin-top:12px;border:1px solid #2a2f37}
.bar i{display:block;height:100%;transition:width .4s}
.sub{color:#8b97a8;font-size:11px;margin-top:4px}
/* 本地 MJPEG 实时画面：深色底，与本地面板 .thumb 样式一致 */
.thumb{display:block;width:100%;border-radius:6px;margin:8px 0 2px;border:1px solid #39404a;
 background:#0b0d10;min-height:120px;object-fit:contain;max-height:360px}
.transfer{background:#191b20;border:1px solid #343a44;border-left:3px solid #ffbd2e;
 border-radius:10px;padding:12px 16px;margin-bottom:16px;display:flex;justify-content:space-between}
.mono{font-family:ui-monospace,Consolas,monospace}
.foot{color:#6f7b8a;font-size:11px;margin-top:8px;text-align:right}
/* 跳过按钮只作用于本地采集，不影响工作站那一列 */
.btn-skip{background:#3a2326;border:1px solid #6b3639;color:#ff9b9b;border-radius:5px;
 padding:5px 10px;font-size:11px;cursor:pointer;font-family:inherit}
.btn-skip:hover{background:#4d2a2e;color:#ffc0c0}
.btn-skip.armed{background:#5c4318;border-color:#b5862b;color:#ffd77a;
 animation:skipPulse 1s ease-in-out infinite alternate}
.btn-skip:disabled{opacity:.45;cursor:not-allowed}
@keyframes skipPulse{from{box-shadow:0 0 0 0 rgba(255,187,46,.35)}
 to{box-shadow:0 0 0 5px rgba(255,187,46,0)}}
.skip-note{font-size:10px;color:#c99;margin-left:8px}
</style></head><body><div class="wrap">
<div class="head"><h1>IVFC 双端采集进度</h1>
<div><button class="btn-skip" id="skip-case-btn" type="button" data-case="__SKIP_CASE__"
 title="二次确认后只跳过本地采集的当前 case；工作站不受影响">⏭ 跳过本地当前 case</button>
<span class="skip-note" id="skip-note"></span> · <span class="live">● LIVE</span> · 5s 刷新 · <span class="mono">__NOW__</span></div></div>
<div class="transfer"><b>镜像传输</b><span>__TRANSFER__</span></div>
<div class="grid">__LOCAL__ __WS__</div>
<div class="card"><h2>工作站磁盘</h2><div class="mono" style="line-height:1.7">__DF__</div></div>
<div class="foot">只读面板 · 不启停任务 · 缺失值显示 null（跳过按钮仅作用于本地采集）</div>
</div>
<script>
// 与本地面板一致的二次确认：第一点击置 pending 到 localStorage（刷新不丢），
// 第二点击再走原生 confirm，确认后 POST 本地跳过服务。
(function(){
  var btn=document.getElementById('skip-case-btn');
  if(!btn)return;
  var note=document.getElementById('skip-note');
  var PEND_KEY='ivfc_skip_dual_pending_v1', RES_KEY='ivfc_skip_dual_result_v1', TTL=20000;
  function get(k,fb){try{var v=localStorage.getItem(k);return v?JSON.parse(v):fb;}catch(e){return fb;}}
  function put(k,v){try{localStorage.setItem(k,JSON.stringify(v));}catch(e){}}
  function setNote(t,c){if(note){note.textContent=t;note.style.color=c||'#c99';}}
  function arm(){btn.classList.add('armed');btn.textContent='⚠ 再次点击确认跳过';
    put(PEND_KEY,{case:btn.getAttribute('data-case'),ts:Date.now()});
    setNote('待确认，20 秒内有效（刷新不丢）','#ffd77a');}
  function disarm(){btn.classList.remove('armed');btn.textContent='⏭ 跳过本地当前 case';
    try{localStorage.removeItem(PEND_KEY);}catch(e){}}
  var pend=get(PEND_KEY,null);
  if(pend&&pend.case===btn.getAttribute('data-case')&&Date.now()-pend.ts<TTL)arm();else disarm();
  var last=get(RES_KEY,null);
  if(last&&Date.now()-last.ts<12000)setNote(last.text,String(last.text).indexOf('已跳过')===0?'#7ee787':'#ff9b9b');
  btn.addEventListener('click',function(){
    if(btn.disabled)return;
    if(!btn.classList.contains('armed')){arm();return;}
    if(!window.confirm('确定跳过本地当前 case '+(btn.getAttribute('data-case')||'')+' 吗？\\n\\n'
      +'工作站采集不受影响；本地主循环会自动继续下一个 case。')){
      disarm();setNote('已取消跳过','#8b97a8');return;
    }
    btn.disabled=true;setNote('正在请求本地跳过服务…','#9ecbff');
    fetch('http://127.0.0.1:8765/api/skip',{method:'POST',cache:'no-store',credentials:'omit'})
      .then(function(r){return r.json();})
      .then(function(d){
        var t=d&&d.ok?('已跳过 '+d.case+' · '+(d.summary||'')):('跳过失败：'+((d&&d.error)||'服务无响应'));
        put(RES_KEY,{text:t,ts:Date.now()});setNote(t,d&&d.ok?'#7ee787':'#ff9b9b');disarm();
      })
      .catch(function(e){
        var t='跳过服务不可用（ivfc-skip-server.service 是否在运行？）：'+e.message;
        put(RES_KEY,{text:t,ts:Date.now()});setNote(t,'#ff9b9b');disarm();
      })
      .finally(function(){btn.disabled=false;});
  });
})();
</script></body></html>"""
    html = (html.replace('__NOW__', now).replace('__TRANSFER__', esc(transfer_txt))
            .replace('__LOCAL__', local_card).replace('__WS__', ws_card)
            .replace('__DF__', df)
            .replace('__SKIP_CASE__', esc(lc['case'] if lc else '')))
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(html)


if __name__ == '__main__':
    main()
