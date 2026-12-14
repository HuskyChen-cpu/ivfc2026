#!/usr/bin/env python3
"""工作站单项进度窗口：通过一次 ssh 读取工作站自己的状态。

输出 tools/ws_window.html，由本地 5s 刷新循环改写；本地浏览器单独开一页显示。
"""
from __future__ import annotations
import os
import time

from gen_dual_progress import remote_state, card, esc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'ws_window.html')


def main():
    R = remote_state()
    now = time.strftime('%Y-%m-%d %H:%M:%S')
    if not R.get('ok'):
        body = card('工作站 · 连接失败', [('ssh', 'null')], '#ff6b6b')
    else:
        cur = R.get('cur')
        body = card('工作站 · ws_expand（106 case，与本地零重叠）', [
            ('服务', esc(' '.join(R.get('state') or []) or 'null')),
            ('当前', ('[%d/%d] %s' % (cur['idx'], cur['total'], cur['case'])) if cur else 'null'),
            ('完成', 'passed %s / failed %s' % (R.get('passed'), R.get('failed'))),
            ('特征', '%s 个 .pt' % R.get('pts')),
            ('Docker root', esc(R.get('root') or 'null')),
            ('GPU', esc(R.get('gpu') or 'null')),
            ('最近结果', esc(R.get('last') or 'null')),
        ], '#7ee787')
        body += card('工作站磁盘', [
            ('分区', '<span class="mono">%s</span>' % '<br>'.join(esc(x) for x in (R.get('df') or []))),
        ], '#ffbd2e')
        body += card('工作站采集镜像', [('已加载', esc(R.get('images') or '无'))], '#4cc2ff')
    html = """<!DOCTYPE html><html><head><meta charset="utf-8">
<meta http-equiv="refresh" content="6"><title>工作站采集进度</title>
<style>
body{margin:0;padding:24px;background:#0e1014;color:#e8eef5;
 font-family:"Segoe UI","Microsoft YaHei",sans-serif;font-size:13px}
.wrap{max-width:900px;margin:0 auto}
.head{display:flex;justify-content:space-between;margin-bottom:16px}
h1{font-size:18px;margin:0}.live{color:#7ee787;font-weight:600}
.card{background:#191b20;border:1px solid #343a44;border-radius:10px;padding:16px 18px;margin-bottom:14px}
.card h2{font-size:14px;margin:0 0 12px;color:#cfd8e3}
.kv{display:flex;justify-content:space-between;gap:12px;padding:6px 0;border-bottom:1px dashed #2a2f37}
.kv span{color:#8b97a8}.kv b{font-weight:600;text-align:right;word-break:break-all}
.mono{font-family:ui-monospace,Consolas,monospace}
.foot{color:#6f7b8a;font-size:11px;margin-top:8px;text-align:right}
</style></head><body><div class="wrap">
<div class="head"><h1>IVFC 工作站采集进度</h1><div><span class="live">● LIVE</span> · 6s 刷新 · __NOW__</div></div>
__BODY__
<div class="foot">只读 · 缺失值显示 null</div></div></body></html>"""
    html = html.replace('__NOW__', now).replace('__BODY__', body)
    with open(OUT, 'w', encoding='utf-8') as fh:
        fh.write(html)


if __name__ == '__main__':
    main()
