#!/usr/bin/env python3
"""Terminal-style r17 E1 training convergence dashboard."""
from __future__ import annotations

import html
import re
import subprocess
import time
from pathlib import Path

OUT = Path(__file__).resolve().parent / "review_videos" / "train_terminal.html"
REMOTE = "root1@192.168.50.2"
TRAIN_LOG = "/tmp/opencode/r17_e1_train.log"
BASELINE = {"ce": 0.6085, "l1": 0.3243, "route": 2.8510}   # r16 current best
EPOCHS = 1
SAMPLES_PER_EPOCH = 10679
TOTAL_MICRO = SAMPLES_PER_EPOCH * EPOCHS
GRAD_ACCUM = 16

VAL_RE = re.compile(
    r"validation epoch=(\d+) step=(\d+) n=(\d+) "
    r"ce=([0-9.]+) l1=([0-9.]+) loss=([0-9.]+) route_l1=([0-9.]+)"
)
VAL_END_RE = re.compile(
    r"validation epoch=(\d+) n=(\d+) ce=([0-9.]+) l1=([0-9.]+) "
    r"loss=([0-9.]+)"
)
STEP_RE = re.compile(r"epoch=(\d+) step=(\d+)")


def fetch():
    cmd = (
        f"cat {TRAIN_LOG} 2>/dev/null; echo '===META==='; "
        "ps -eo pid,etime,cmd | grep 'ivfc_sft.py --config train/configs/ivfc_sft_r17_lowlr_cosine' | grep -v grep; "
        "echo '===GPU==='; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader"
    )
    r = subprocess.run(["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", REMOTE, cmd],
                       capture_output=True, text=True, timeout=25)
    if r.returncode != 0:
        return "", "", "ssh failed: " + (r.stderr or "")[-200:]
    parts = r.stdout.split("===META===", 1)
    log = parts[0]
    meta = parts[1] if len(parts) > 1 else ""
    gpu = ""
    if "===GPU===" in meta:
        meta, gpu = meta.split("===GPU===", 1)
    return log, f"{meta.strip()}\nGPU {gpu.strip()}", ""


def parse_log(text: str):
    vals = []
    epoch_vals = []
    max_step = 0
    for line in text.splitlines():
        m = VAL_RE.search(line)
        if m:
            vals.append(dict(epoch=int(m.group(1)), step=int(m.group(2)), n=int(m.group(3)),
                             ce=float(m.group(4)), l1=float(m.group(5)),
                             loss=float(m.group(6)), route=float(m.group(7))))
            continue
        m = VAL_END_RE.search(line)
        if m:
            epoch_vals.append(dict(epoch=int(m.group(1)), step="end", n=int(m.group(2)),
                                   ce=float(m.group(3)), l1=float(m.group(4)),
                                   loss=float(m.group(5)), route=None))
            continue
        for m in STEP_RE.finditer(line):
            max_step = max(max_step, int(m.group(2)))
    return vals, epoch_vals, max_step


def spark(vals):
    if not vals:
        return ""
    lo, hi = min(vals), max(vals)
    if hi - lo < 1e-9:
        return "▄" * len(vals)
    chars = "▁▂▃▄▅▆▇█"
    return "".join(chars[int(round((v - lo) / (hi - lo) * (len(chars) - 1)))] for v in vals)


def fmt(v, nd=4):
    return "—" if v is None else f"{v:.{nd}f}"


def main():
    log, meta, err = fetch()
    vals, epoch_vals, max_step = parse_log(log)
    running = "ivfc_sft.py" in meta
    opt_step = min((SAMPLES_PER_EPOCH * EPOCHS + GRAD_ACCUM - 1) // GRAD_ACCUM, (max_step + GRAD_ACCUM - 1) // GRAD_ACCUM) if max_step else 0
    opt_total = (SAMPLES_PER_EPOCH * EPOCHS + GRAD_ACCUM - 1) // GRAD_ACCUM
    cur_epoch = min(EPOCHS, max_step // SAMPLES_PER_EPOCH + 1) if max_step else 1
    pct = max_step / TOTAL_MICRO * 100 if TOTAL_MICRO else 0
    last = vals[-1] if vals else (epoch_vals[-1] if epoch_vals else None)
    first = vals[0] if vals else None

    rows = []
    for v in vals[-14:]:
        rows.append(
            f"<tr><td>{v['step']:>4}</td><td>{v['ce']:.4f}</td><td>{v['l1']:.4f}</td>"
            f"<td>{v['route']:.4f}</td><td>{v['loss']:.4f}</td></tr>"
        )
    if epoch_vals:
        v = epoch_vals[-1]
        rows.append(
            f"<tr class='final'><td>{html.escape(str(v['step']))}</td><td>{v['ce']:.4f}</td>"
            f"<td>{v['l1']:.4f}</td><td>{fmt(v['route'])}</td><td>{v['loss']:.4f}</td></tr>"
        )

    ce_line = " ".join(f"{v['ce']:.3f}" for v in vals[-6:])
    l1_line = " ".join(f"{v['l1']:.3f}" for v in vals[-6:])
    route_line = " ".join(f"{v['route']:.3f}" for v in vals[-6:])
    ce_spark = spark([v["ce"] for v in vals])
    l1_spark = spark([v["l1"] for v in vals])
    route_spark = spark([v["route"] for v in vals])

    d_ce = (first["ce"] - last["ce"]) if first and last else 0
    d_l1 = (first["l1"] - last["l1"]) if first and last else 0
    d_route = (first["route"] - last["route"]) if first and last else 0
    verdict = []
    verdict.append(("CE", d_ce, "明显改善" if d_ce > 0.5 else "改善" if d_ce > 0.1 else "平"))
    verdict.append(("traj L1", d_l1, "改善" if d_l1 > 0.02 else "缓慢" if d_l1 > 0.005 else "平"))
    verdict.append(("route L1", d_route, "改善" if d_route > 0.02 else "几乎不动" if d_route > 0.005 else "平"))
    verdict_html = "<br>".join(
        f"  {name:<8} Δ={d:+.4f}  <span class='{'ok' if d > 0.005 else 'warn'}'>{label}</span>"
        for name, d, label in verdict
    )

    if err:
        status = f"<span class='bad'>OFFLINE</span> {html.escape(err)}"
    elif running:
        status = f"<span class='ok'>RUNNING</span> {html.escape(meta.splitlines()[0] if meta else '')}"
    else:
        status = f"<span class='warn'>NOT RUNNING</span>（可能已结束）"

    html_doc = f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta http-equiv="refresh" content="10">
<title>r17_e1_train.log</title>
<style>
:root {{ --bg:#050807; --panel:#07110b; --line:#1f5a35; --text:#c8ffd4; --dim:#4f8f68;
        --blue:#58a6ff; --yellow:#d8b45a; --red:#ff6b6b; }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--bg); color:var(--text); font:14px/1.45 "Courier New",monospace; padding:24px; }}
.window {{ max-width:1120px; margin:0 auto; background:var(--panel); border:1px solid var(--line);
          border-radius:8px; box-shadow:0 0 30px rgba(40,255,120,.12); overflow:hidden; position:relative; }}
.titlebar {{ background:#0b1a12; border-bottom:1px solid var(--line); padding:8px 12px; color:#7fe0a0;
            display:flex; align-items:center; gap:10px; font-size:13px; }}
.dots {{ display:flex; gap:6px; }} .dot {{ width:10px; height:10px; border-radius:50%; display:inline-block; }}
.d1{{background:#ff5f56}} .d2{{background:#ffbd2e}} .d3{{background:#27c93f}}
.term {{ padding:18px 20px; }}
.prompt {{ color:var(--blue); }} .cmd {{ color:#efe; }} .dim {{ color:var(--dim); }}
.ok {{ color:#6bff9e; }} .warn {{ color:var(--yellow); }} .bad {{ color:var(--red); }}
pre {{ margin:8px 0 16px; white-space:pre-wrap; }}
table {{ border-collapse:collapse; width:100%; margin:8px 0 16px; }}
th {{ color:var(--dim); border-bottom:1px solid var(--line); text-align:right; font-weight:400; padding:4px 10px; }}
td {{ border-bottom:1px dotted #143d27; text-align:right; padding:4px 10px; }}
th:first-child, td:first-child {{ text-align:left; }}
tr.final td {{ color:var(--yellow); }}
.bar {{ letter-spacing:2px; color:#6bff9e; }}
.footer {{ color:var(--dim); border-top:1px solid var(--line); padding:8px 20px 12px; font-size:12px; }}
.blink {{ animation:blink 1s steps(2,start) infinite; }} @keyframes blink {{ to {{ visibility:hidden; }} }}
.scan {{ position:absolute; inset:0; pointer-events:none;
        background:repeating-linear-gradient(0deg,rgba(0,0,0,.16) 0 1px,transparent 1px 3px); }}
</style></head><body>
<div class="window"><div class="scan"></div>
<div class="titlebar"><span class="dots"><i class="dot d1"></i><i class="dot d2"></i><i class="dot d3"></i></span>
r17_e1_train.log — watch · {time.strftime('%Y-%m-%d %H:%M:%S')}</div>
<div class="term">
<pre><span class="prompt">root@ivfc:/home/root1/桌面/autocar/Open_Docker$</span> <span class="cmd">watch -n 10 "grep validation /tmp/opencode/r17_e1_train.log"</span></pre>
<pre>status : {status}
epoch  : <b>{cur_epoch}/{EPOCHS}</b> · micro <b>{max_step}</b>/{TOTAL_MICRO} ({pct:.1f}%)  ·  optimizer ~<b>{opt_step}</b>/{opt_total}
model  : official 1ch BEV + r14 LoRA + heads (lr 5e-6/5e-6, warmup 100, cosine, clip 1.0)
data   : {SAMPLES_PER_EPOCH} samples/epoch · 116 cases · L2 9-case suite is primary acceptance
L2     : 10-case DONE 3/10 (<5) FAIL_DATA_METHOD; pass S7/S8/news8
         safetycone S1 retest: fail route 19.24% stuck 16.3m (right curb);
         S2 infra_error CARLA 139, retry needed; S3 fail 17.7% (safety 384);
         S4 fail road-closure 0.0; S5 fail 13.75%; S6 parking 62.0%;
         safetycone DONE 0/10 (all fail/infra/timeout; S7/S8/news8 regressed)
         globalsteer DONE: parser 2/10 (S7,S8), strict 1/10 (S7 only);
         sfixgs 10-case VALID DONE: 3/10 PASS (S7,S8,news8); S2 rerun real fail.
         Official public-v1: S7 PASS (419), S8 PASS (527); news8 interrupted by
         server restart (invalid, rerun needed). Remote 192.168.50.2 currently down.
         <5, no E2/E3.
r16    : CE {BASELINE['ce']:.4f} · traj L1 {BASELINE['l1']:.4f} · route L1 ~{BASELINE['route']:.2f}</pre>

<pre><span class="dim"># convergence trend (validation, n=169)</span>
CE      <span class="bar">{ce_spark}</span>  {ce_line}
traj L1 <span class="bar">{l1_spark}</span>  {l1_line}
route   <span class="bar">{route_spark}</span>  {route_line}</pre>

<pre><span class="dim"># delta first → last</span>
{verdict_html}</pre>

<pre><span class="dim"># validation metrics</span></pre>
<table><thead><tr><th>opt step</th><th>CE</th><th>traj L1</th><th>route L1</th><th>loss</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table>

<pre><span class="dim"># tail</span>
{html.escape(chr(10).join(log.splitlines()[-8:]))}</pre>
<pre><span class="prompt">root@ivfc:~$</span> <span class="blink">█</span></pre>
</div>
<div class="footer">自动刷新 10s · 数据源 {html.escape(TRAIN_LOG)} · 页面只读，不干预训练</div>
</div></body></html>"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html_doc, encoding="utf-8")
    print(OUT)


if __name__ == "__main__":
    main()
