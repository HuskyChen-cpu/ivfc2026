#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""IVFC2026 实时任务板 / 日志生成器（纯标准库，只读证据 + 只写本目录内文件）。

用法：
    python3 Open_Docker/tools/ivfc_live_status.py
    python3 Open_Docker/tools/ivfc_live_status.py --note "完成 backend 字段对齐"

输入：  docs/live_tasks.json        任务清单（人工/代理编辑）
输出：  docs/LIVE_TASK_BOARD.md     实时任务板（Markdown）
        docs/live_task_board.html   同一份数据的网页视图（60s 自动刷新）
        docs/live_status.log        追加式 JSONL 日志（每次运行一行）
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TASKS_JSON = ROOT / "docs" / "live_tasks.json"
BOARD_MD = ROOT / "docs" / "LIVE_TASK_BOARD.md"
BOARD_HTML = ROOT / "docs" / "live_task_board.html"
LOG = ROOT / "docs" / "live_status.log"

TZ = timezone(timedelta(hours=8))
STATUS_ICON = {"doing": "🟢", "todo": "⚪", "blocked": "🔴", "done": "✅", "paused": "⏸️"}
STATUS_TEXT = {"doing": "进行中", "todo": "待办", "blocked": "受阻", "done": "完成", "paused": "暂停"}


def now() -> datetime:
    return datetime.now(TZ)


def stamp(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S %z")


def age_text(path: Path) -> str:
    if not path.exists():
        return "缺失"
    dt = datetime.fromtimestamp(path.stat().st_mtime, TZ)
    sec = (now() - dt).total_seconds()
    if sec < 60:
        return f"{int(sec)}秒前"
    if sec < 3600:
        return f"{int(sec / 60)}分钟前"
    if sec < 86400:
        return f"{sec / 3600:.1f}小时前"
    return f"{sec / 86400:.1f}天前"


def service_active(name: str) -> str:
    try:
        r = subprocess.run(
            ["systemctl", "--user", "is-active", name],
            capture_output=True, text=True, timeout=5,
        )
        return (r.stdout or r.stderr or "unknown").strip()
    except Exception as exc:  # noqa: BLE001 - 巡检脚本不能因环境问题崩溃
        return f"err:{type(exc).__name__}"


def evidence_state(ev: dict) -> dict:
    """返回 {text, fresh, detail}。"""
    kind = ev.get("type", "none")
    path_s = ev.get("path")
    threshold = float(ev.get("stale_minutes", 60))
    if kind == "service":
        state = service_active(ev.get("name", ""))
        return {"text": state, "fresh": state == "active", "detail": f"systemd {ev.get('name', '')}"}
    if kind in ("file", "dir") and path_s:
        p = Path(path_s).expanduser()
        if not p.is_absolute():
            p = ROOT / p
        if not p.exists():
            return {"text": "缺失", "fresh": False, "detail": str(p)}
        age = age_text(p)
        dt = datetime.fromtimestamp(p.stat().st_mtime, TZ)
        stale = (now() - dt).total_seconds() > threshold * 60
        detail = str(p)
        if p.is_file():
            try:
                with p.open("r", encoding="utf-8", errors="replace") as f:
                    lines = f.read().splitlines()
                if lines:
                    detail += f" | 末行: {lines[-1][:120]}"
            except OSError:
                pass
        return {"text": age, "fresh": not stale, "detail": detail}
    return {"text": ev.get("text", "—"), "fresh": True, "detail": ""}


def render_md(ts: str, tasks: list, notes: list, services: dict) -> str:
    counts = {}
    for t in tasks:
        counts[t.get("status", "todo")] = counts.get(t.get("status", "todo"), 0) + 1
    summary = "  ".join(
        f"{STATUS_ICON.get(k, '•')} {STATUS_TEXT.get(k, k)} {v}"
        for k, v in sorted(counts.items())
    )
    lines = [
        "# IVFC2026 实时任务板",
        "",
        f"> 最近刷新：**{ts}**　{summary}",
        "> 由 `Open_Docker/tools/ivfc_live_status.py` 生成；任务定义在 `docs/live_tasks.json`，",
        "> 每次唤醒自动重建本文件并追加一行 `docs/live_status.log`。",
        "",
        "## 任务清单",
        "",
        "| 状态 | 任务 | 模块 | 下一步 | 唤醒节奏 | 证据 / 新鲜度 |",
        "|---|---|---|---|---|---|",
    ]
    for t in tasks:
        st = t.get("status", "todo")
        ev = t.get("evidence", {})
        s = evidence_state(ev)
        mark = "🟢" if s["fresh"] else "🟡"
        lines.append(
            "| {icon} {state} | **{title}** | {module} | {next} | {cadence} | {mark} {age} |".format(
                icon=STATUS_ICON.get(st, "•"),
                state=STATUS_TEXT.get(st, st),
                title=t.get("title", t.get("id", "?")),
                module=t.get("module", "—"),
                next=str(t.get("next_action", "—")).replace("|", "\\|"),
                cadence=t.get("cadence", "—"),
                mark=mark,
                age=s["text"],
            )
        )
    lines += ["", "## 本机常驻服务", "", "| 服务 | 状态 |", "|---|---|"]
    for name, state in services.items():
        lines.append(f"| `{name}` | {state} |")
    lines += ["", "## 最近日志（尾部 15 条）", ""]
    if notes:
        for n in notes[-15:]:
            lines.append(f"- `{n.get('ts', '')}` {n.get('text', '')}")
    else:
        lines.append("- （暂无）")
    lines += [
        "",
        "## 说明",
        "",
        "- 🟢/🟡 表示证据新鲜度（超过 `stale_minutes` 变黄），不等于任务成功。",
        "- 长任务（训练/评测/闭环）用 5–15 分钟唤醒；集成/适配类 30 分钟；日报 1 次/天。",
        "- 工作站属公共环境：任何唤醒只做**只读**检查，不终止/降速他人进程，不写授权目录外的文件。",
        "",
    ]
    return "\n".join(lines)


def render_html(ts: str, tasks: list, notes: list, services: dict) -> str:
    def esc(x) -> str:
        return (str(x).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

    rows = []
    for t in tasks:
        st = t.get("status", "todo")
        s = evidence_state(t.get("evidence", {}))
        rows.append(
            "<tr><td>{} {}</td><td><b>{}</b><br><small>{}</small></td><td>{}</td>"
            "<td>{}</td><td>{} {}</td></tr>".format(
                STATUS_ICON.get(st, "•"), STATUS_TEXT.get(st, st),
                esc(t.get("title", t.get("id", "?"))), esc(t.get("module", "—")),
                esc(t.get("next_action", "—")), esc(t.get("cadence", "—")),
                "🟢" if s["fresh"] else "🟡", esc(s["text"]),
            )
        )
    svc = "".join(f"<li><code>{esc(k)}</code> {esc(v)}</li>" for k, v in services.items())
    logs = "".join(f"<li><code>{esc(n.get('ts',''))}</code> {esc(n.get('text',''))}</li>" for n in notes[-15:])
    return """<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta http-equiv="refresh" content="60"><title>IVFC2026 实时任务板</title>
<style>
body{{font-family:-apple-system,"PingFang SC",sans-serif;background:#f6f8fb;color:#1e293b;margin:0;padding:24px}}
.card{{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:18px 22px;margin:14px 0;box-shadow:0 2px 10px rgba(15,23,42,.05)}}
h1{{font-size:24px;margin:0 0 4px}}h2{{font-size:17px;margin:0 0 10px}}
table{{border-collapse:collapse;width:100%;font-size:13px}}th{{background:#eef2ff;text-align:left;padding:8px 10px}}
td{{padding:8px 10px;border-bottom:1px solid #e2e8f0;vertical-align:top}}small{{color:#64748b}}
ul{{margin:4px 0;padding-left:20px;line-height:1.7}}code{{background:#f1f5f9;border-radius:4px;padding:1px 5px}}
</style></head><body>
<div class="card"><h1>IVFC2026 实时任务板</h1><small>刷新时间 {ts} · 每 60 秒自动刷新 · 数据由唤醒脚本更新</small></div>
<div class="card"><h2>任务清单</h2><table><thead><tr><th>状态</th><th>任务</th><th>下一步</th><th>唤醒节奏</th><th>证据</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<div class="card"><h2>本机常驻服务</h2><ul>{svc}</ul></div>
<div class="card"><h2>最近日志</h2><ul>{logs}</ul></div>
</body></html>""".format(ts=esc(ts), rows="".join(rows), svc=svc or "<li>无</li>", logs=logs or "<li>暂无</li>")


def read_notes(limit: int = 200) -> list:
    if not LOG.exists():
        return []
    out = []
    for line in LOG.read_text(encoding="utf-8", errors="replace").splitlines()[-limit:]:
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            out.append({"ts": "", "text": line[:200]})
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--note", help="向实时日志追加一条人工/代理备注")
    args = ap.parse_args()

    if not TASKS_JSON.exists():
        print(f"missing {TASKS_JSON}", file=sys.stderr)
        return 2
    data = json.loads(TASKS_JSON.read_text(encoding="utf-8"))
    tasks = data.get("tasks", [])
    ts = stamp(now())

    if args.note:
        with LOG.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"ts": ts, "text": args.note, "kind": "note"}, ensure_ascii=False) + "\n")

    service_names = [
        "ivfc-r12-reporter.service", "ivfc-skip-server.service", "ivfc-train-view.service",
        "ivfc-ws-resource-tunnel.service", "ivfc-ws-window.service",
    ]
    services = {n: service_active(n.replace(".service", "")) for n in service_names}

    # 面板只展示人工/代理备注，不展示状态快照自身（否则会出现空行）
    notes = [n for n in read_notes() if n.get("kind") == "note" or n.get("text")]
    BOARD_MD.write_text(render_md(ts, tasks, notes, services), encoding="utf-8")
    BOARD_HTML.write_text(render_html(ts, tasks, notes, services), encoding="utf-8")

    entry = {
        "ts": ts,
        "kind": "status",
        "tasks": [{"id": t.get("id"), "status": t.get("status")} for t in tasks],
        "services": services,
    }
    with LOG.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    print(f"updated {BOARD_MD.name} / {BOARD_HTML.name} / {LOG.name} at {ts}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
