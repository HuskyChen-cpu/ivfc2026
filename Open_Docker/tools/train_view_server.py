#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""本地训练监控只读微服务。

数据全部通过 ssh 只读拉取工作站日志 / YAML / systemctl，不在工作站留下任何文件。
本地只监听 127.0.0.1:8767，页面纯 JS + canvas 定时 fetch，不刷新整页。
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import threading
import time
import traceback
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

DEFAULT_SSH_HOST = os.environ.get("TRAIN_VIEW_SSH_HOST", "root1@192.168.50.2")
DEFAULT_LOG = "/home/root1/桌面/autocar/Open_Docker/sft_train_r12.log"
DEFAULT_CONFIG = (
    "/home/root1/桌面/autocar/Open_Docker/third_party/AutoMoT-release/"
    "train/configs/ivfc_sft_r12.yaml"
)
DEFAULT_HTML = Path(__file__).resolve().with_name("train_view.html")
DOCS_DIR = Path(__file__).resolve().parents[1] / "docs"
STEP_METRICS_PATH = DOCS_DIR / "r12_step_metrics.jsonl"
OVERFIT_WARNING_PATH = DOCS_DIR / "r12_overfit_warning.txt"
EPOCH1_REPORT_PATH = DOCS_DIR / "r12_epoch1_report.md"
OVERFIT_CE_THRESHOLD = 0.1
OVERFIT_CONSECUTIVE = 3
DEFAULT_CACHE_SECONDS = 4.0

# 远端只读采集脚本：通过 stdin 传给远端 python3，不落盘、不改任何东西。
REMOTE_COLLECTOR = r'''
import json, os, re, subprocess, sys, time
from datetime import datetime

log_path = sys.argv[1]
config_path = sys.argv[2]
SERVICE = "ivfc-sft-rank16.service"
BASELINE = {"ce": 0.1793, "l1": 0.1250}
MAX_READ_BYTES = 64 * 1024 * 1024
HP_KEYS = (
    "data_jsonl", "output_dir", "init_lora", "checkpoint",
    "lr", "epochs", "batch_size", "grad_accum", "traj_weight", "max_length", "seed", "save_steps",
    "save_total_limit", "class_weights", "class_weights_by_substring",
    "sample_weight_turn", "sample_weight_left_aux", "sample_weight_stop",
    "val_cases", "val_num_cases",
    "bev_real_forward", "bev_channels", "bev_size", "lora_rank", "lora_alpha", "lora_dropout",
    "gradient_checkpointing", "num_workers", "bev_cache_size", "empty_cache_steps",
)
RE_METRIC = re.compile(
    r"\[ivfc_sft\]\s+epoch=(\d+)\s+step=(\d+)\s+"
    r"ce=([-+0-9.eE]+)\s+l1=([-+0-9.eE]+)\s+loss=([-+0-9.eE]+)"
)
RE_MEM = re.compile(
    r"\[ivfc_sft\]\s+(.*?)\s*显存峰值\(max_memory_allocated\):\s*"
    r"([0-9.]+)\s*GiB\s*\((\d+)\s*bytes\)"
)
RE_VAL = re.compile(
    r"\[ivfc_sft\]\s+validation epoch=(\d+)\s+n=(\d+)\s+"
    r"ce=([-+0-9.eE]+)\s+l1=([-+0-9.eE]+)\s+loss=([-+0-9.eE]+)"
)
RE_CKPT = re.compile(r"已保存\s*LoRA\s*adapter:\s*(.*?)\s*->\s*(\S+)")
RE_LR = re.compile(r"(?:\blr|learning_rate|学习率)\s*[=:]\s*([-+0-9.eE]+)", re.I)
RE_ROWS = re.compile(r"train_rows=(\d+)\s+val_rows=(\d+)")
RE_NUM = re.compile(r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?\Z")


def strip_comment(raw):
    quote = ""
    out = []
    for ch in raw:
        if quote:
            out.append(ch)
            if ch == quote:
                quote = ""
        elif ch in ("'", '"'):
            quote = ch
            out.append(ch)
        elif ch == "#":
            break
        else:
            out.append(ch)
    return "".join(out).strip()


def scalar(text):
    text = strip_comment(text)
    if len(text) >= 2 and text[0] == text[-1] and text[0] in ("'", '"'):
        return text[1:-1]
    low = text.lower()
    if low in ("", "null", "none", "~"):
        return None
    if low == "true":
        return True
    if low == "false":
        return False
    if RE_NUM.match(text):
        try:
            return int(text) if re.fullmatch(r"[-+]?\d+", text) else float(text)
        except ValueError:
            return text
    return text


def read_hyperparams(path):
    result = {k: None for k in HP_KEYS}
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if not line.strip() or line.lstrip().startswith("#"):
                    continue
                if line[:1] in (" ", "\t") or ":" not in line:
                    continue
                key, value = line.split(":", 1)
                key = key.strip()
                if key in result:
                    result[key] = scalar(value)
    except (OSError, ValueError) as exc:
        return result, "读取失败: %s" % exc
    return result, None


def parse_systemd_time(text):
    """systemd 形如 'Tue 2026-12-01 19:51:02 CST'。"""
    if not text or text in ("n/a", "0"):
        return None
    m = re.search(r"(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})", text)
    if not m:
        return None
    try:
        return datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S").timestamp()
    except (ValueError, OSError):
        return None


def read_service():
    info = {
        "service": SERVICE, "active": "unknown", "sub": "",
        "main_pid": "0", "text": "unknown", "start_ts": None,
    }
    try:
        proc = subprocess.run(
            ["systemctl", "--user", "show",
             "-p", "ActiveState", "-p", "SubState", "-p", "MainPID",
             "-p", "ActiveEnterTimestamp", "-p", "ExecMainStartTimestamp", SERVICE],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=3,
        )
        kv = {}
        for line in proc.stdout.decode("utf-8", "replace").splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                kv[k] = v
        info["active"] = kv.get("ActiveState", "unknown")
        info["sub"] = kv.get("SubState", "")
        info["main_pid"] = kv.get("MainPID", "0")
        info["text"] = "%s/%s" % (info["active"], info["sub"])
        info["start_ts"] = (
            parse_systemd_time(kv.get("ActiveEnterTimestamp"))
            or parse_systemd_time(kv.get("ExecMainStartTimestamp"))
        )
        if proc.returncode != 0:
            info["error"] = proc.stderr.decode("utf-8", "replace").strip()[:200]
    except Exception as exc:
        info["error"] = str(exc)
    return info


def read_log(path):
    try:
        with open(path, "rb") as fh:
            size = os.fstat(fh.fileno()).st_size
            fh.seek(max(0, size - MAX_READ_BYTES))
            data = fh.read()
        mtime = os.path.getmtime(path)
    except OSError:
        return [], {"path": path, "size": 0, "mtime": 0, "mtime_text": "-", "error": "日志文件不可读"}
    return data.decode("utf-8", "replace").splitlines(), {
        "path": path, "size": size, "mtime": mtime,
        "mtime_text": datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S"),
    }


def build_progress(points, train_rows, hp, service, now_ts):
    latest = points[-1] if points else None
    step = int(latest["step"]) if latest else 0
    epochs = hp.get("epochs")
    total_steps = None
    batch_size = 1
    steps_per_epoch = None
    # 日志里的 step 是 micro-batch 计数：每个 micro-batch 吃 batch_size 行，
    # 每处理一个 micro-batch 打一次点（step += 1）。所以总 micro-step 数 =
    # ceil(train_rows / batch_size) * epochs，而不是 train_rows * epochs
    # （后者等价于错误地按 batch_size=1 计算，会把总步数放大 batch_size 倍）。
    # grad_accum 只决定 optimizer 更新频率，不参与 step 计数。
    # batch_size 从 hyperparams 读取，缺失/非法时回退为 1。
    try:
        raw_bs = hp.get("batch_size")
        if raw_bs is not None:
            batch_size = int(raw_bs)
        if batch_size < 1:
            batch_size = 1
        if train_rows is not None and epochs:
            steps_per_epoch = -(-int(train_rows) // batch_size)  # ceil(train_rows / batch_size)
            total_steps = steps_per_epoch * int(epochs)
    except (TypeError, ValueError):
        batch_size = 1
        steps_per_epoch = None
        total_steps = None
    pct = round(100.0 * step / total_steps, 2) if total_steps and total_steps > 0 else None

    elapsed_s = None
    start_ts = service.get("start_ts")
    if start_ts is not None:
        elapsed_s = max(0, int(now_ts - start_ts))
    steps_per_sec = None
    if elapsed_s and elapsed_s > 0 and step > 0:
        steps_per_sec = round(step / float(elapsed_s), 4)
    eta_s = None
    if total_steps is not None:
        if step >= total_steps:
            eta_s = 0
        elif steps_per_sec and steps_per_sec > 0:
            eta_s = int((total_steps - step) / steps_per_sec)
    return {
        "epoch": latest["epoch"] if latest else None,
        "total_epochs": epochs,
        "step": step,
        "total_steps": total_steps,
        "train_rows": train_rows,
        "batch_size": batch_size,
        "steps_per_epoch": steps_per_epoch,
        "pct": pct,
        "elapsed_s": elapsed_s,
        "steps_per_sec": steps_per_sec,
        "eta_s": eta_s,
        "finished": service.get("active") == "inactive",
    }


def main():
    now_ts = time.time()
    lines, log_info = read_log(log_path)
    points, memory, checkpoints, epoch_ends, lr_points, val_points = [], [], [], [], [], []
    train_rows = None
    val_rows = None
    for line in lines:
        m = RE_METRIC.search(line)
        if m:
            points.append({
                "epoch": int(m.group(1)), "step": int(m.group(2)),
                "ce": float(m.group(3)), "l1": float(m.group(4)),
                "loss": float(m.group(5)),
            })
        vm = RE_VAL.search(line)
        if vm:
            val_points.append({
                "epoch": int(vm.group(1)), "n": int(vm.group(2)),
                "ce": float(vm.group(3)), "l1": float(vm.group(4)),
                "loss": float(vm.group(5)),
            })
        m = RE_MEM.search(line)
        if m:
            tag = m.group(1).strip()
            item = {"tag": tag, "step": None, "gib": float(m.group(2)), "bytes": int(m.group(3))}
            sm = re.search(r"step=(\d+)", tag)
            if sm:
                item["step"] = int(sm.group(1))
            memory.append(item)
            if "epoch 结束" in tag:
                epoch_ends.append(item)
        if ("已保存 LoRA adapter" in line) or ("已保存" in line and "adapter" in line.lower()):
            cm = RE_CKPT.search(line)
            checkpoints.append({"line": line.strip()[:300], "path": cm.group(2) if cm else None})
        lm = RE_LR.search(line)
        if lm:
            lr_points.append(float(lm.group(1)))
        rm = RE_ROWS.search(line)
        if rm:
            train_rows, val_rows = int(rm.group(1)), int(rm.group(2))

    hp, hp_error = read_hyperparams(config_path)
    service_full = read_service()
    service = dict(service_full)
    service.pop("start_ts", None)
    payload = {
        "ok": True,
        "ts": int(now_ts),
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "source": "ssh:" + SERVICE,
        "baseline": BASELINE,
        "service": service,
        "config_path": config_path,
        "hyperparams": hp,
        "log": log_info,
        "latest": points[-1] if points else None,
        "total_points": len(points),
        "points": points[-600:],
        "memory": memory[-600:],
        "epoch_ends": epoch_ends[-20:],
        "validation": val_points[-20:],
        "checkpoints": checkpoints[-10:],
        "lr_points": lr_points[-600:],
        "tail": [ln[:300] for ln in lines[-20:]],
        "progress": build_progress(points, train_rows, hp, service_full, now_ts),
    }
    if hp_error:
        payload["hyperparams_error"] = hp_error
    sys.stdout.write(json.dumps(payload, ensure_ascii=False, allow_nan=False))


try:
    main()
except Exception as exc:
    sys.stdout.write(json.dumps({"ok": False, "error": "%s: %s" % (type(exc).__name__, exc)}, ensure_ascii=False))
'''


def _write_if_changed(path: Path, text: str) -> None:
    """只在内容变化时写文件，避免监控轮询反复刷新 mtime。"""
    try:
        if path.exists() and path.read_text(encoding="utf-8") == text:
            return
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        tmp.write_text(text, encoding="utf-8")
        os.replace(str(tmp), str(path))
    except OSError as exc:
        sys.stderr.write("[warn] write %s failed: %s\n" % (path, exc))


def enrich_payload(payload):
    """从远端日志派生：每100步 CE/L1、过拟合预警、epoch1 验证对比。"""
    points = payload.get("points") or []
    by_step = {}
    for p in points:
        try:
            step = int(p.get("step", 0))
        except (TypeError, ValueError):
            continue
        if step > 0 and step % 100 == 0:
            by_step[step] = p
    step_metrics = [by_step[k] for k in sorted(by_step)]
    payload["step_metrics_100"] = step_metrics
    generated = payload.get("generated", "")

    lines = [
        json.dumps({
            "epoch": p.get("epoch"), "step": p.get("step"),
            "ce": p.get("ce"), "l1": p.get("l1"), "loss": p.get("loss"),
            "generated": generated,
        }, ensure_ascii=False)
        for p in step_metrics
    ]
    _write_if_changed(STEP_METRICS_PATH, "\n".join(lines) + ("\n" if lines else ""))

    # 训练 CE 尾部连续 N 个采样点 < 阈值 -> 过拟合预警
    streak = 0
    for p in reversed(step_metrics):
        ce = p.get("ce")
        if ce is None or float(ce) >= OVERFIT_CE_THRESHOLD:
            break
        streak += 1
    overfit = streak >= OVERFIT_CONSECUTIVE
    payload["overfit"] = {
        "active": overfit,
        "threshold": OVERFIT_CE_THRESHOLD,
        "consecutive_required": OVERFIT_CONSECUTIVE,
        "consecutive": streak,
        "steps": [p["step"] for p in step_metrics[-streak:]] if streak else [],
        "path": str(OVERFIT_WARNING_PATH),
    }
    if overfit:
        tail = step_metrics[-streak:]
        msg = (
            "IVFC r12 过拟合预警（由本地监控从日志派生）\n"
            "触发条件：连续 %d 个每100步采样点 Train CE < %s\n"
            "当前连续点数：%d\n"
            "触发采样：%s\n"
            "生成时间：%s\n"
            "说明：Train CE 正常区间为 [0.5, 2.0] 震荡下降；低于 0.1 且持续，"
            "提示可能过拟合，请结合 Val CE/L1 与 epoch1 报告判断。\n"
            % (OVERFIT_CONSECUTIVE, OVERFIT_CE_THRESHOLD, streak,
               ", ".join("step=%s ce=%s" % (p["step"], p["ce"]) for p in tail),
               generated)
        )
        _write_if_changed(OVERFIT_WARNING_PATH, msg)

    # epoch1 验证集对比 r11 基线
    val1 = None
    for v in (payload.get("validation") or []):
        try:
            if int(v.get("epoch", 0)) == 1:
                val1 = v
        except (TypeError, ValueError):
            pass
    report = None
    if val1 is not None:
        base = payload.get("baseline") or {}
        bce, bl1 = float(base.get("ce", 0)), float(base.get("l1", 0))
        vce, vl1 = float(val1["ce"]), float(val1["l1"])
        dce, dl1 = vce - bce, vl1 - bl1
        better = dce < 0 and dl1 < 0
        verdict = ("优于 r11 基线（CE 与 L1 均下降）" if better else
                   "未全面优于 r11 基线：CE %+.4f / L1 %+.4f" % (dce, dl1))
        report = {
            "epoch": 1, "n": val1["n"], "ce": vce, "l1": vl1,
            "baseline_ce": bce, "baseline_l1": bl1,
            "delta_ce": round(dce, 4), "delta_l1": round(dl1, 4),
            "verdict": verdict, "path": str(EPOCH1_REPORT_PATH),
        }
        md = (
            "# IVFC r12 · Epoch 1 验证报告\n\n"
            "生成时间：%s\n\n"
            "| 指标 | r11 基线 | r12 epoch1 | 差值 | 结论 |\n"
            "| --- | --- | --- | --- | --- |\n"
            "| Val CE | %.4f | %.4f | %+.4f | %s |\n"
            "| Val L1 | %.4f | %.4f | %+.4f | %s |\n\n"
            "验证样本数 n=%d；数据来源：工作站训练日志 `validation epoch=1` 行。\n\n"
            "综合判定：%s\n"
            % (generated, bce, vce, dce, "下降" if dce < 0 else "上升",
               bl1, vl1, dl1, "下降" if dl1 < 0 else "上升",
               val1["n"], verdict)
        )
        _write_if_changed(EPOCH1_REPORT_PATH, md)
    payload["epoch1_report"] = report
    payload["unsupported_keys"] = {
        "save_total_limit": (
            "ivfc_sft.py 的 parse_args 对未知 YAML 键直接报错，"
            "因此该键在 YAML 中仅以注释形式记录，未生效；"
            "实际只保存 ckpt_step_N 与 final。"
        )
    }
    return payload


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "TrainViewLocal/1.0"

    def _send(self, code, content_type, body, cache="no-store"):
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _html(self):
        try:
            return Path(self.server.cfg.html).read_bytes()
        except OSError:
            return (
                "<!doctype html><meta charset='utf-8'><title>train view</title>"
                "<p>Limited: train_view.html not found.</p>"
            ).encode("utf-8")

    def do_GET(self):
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            self._send(200, "text/html; charset=utf-8", self._html())
        elif path == "/api/metrics":
            payload = get_metrics(self.server.cfg)
            body = json.dumps(payload, ensure_ascii=False, allow_nan=False).encode("utf-8")
            self._send(200, "application/json; charset=utf-8", body)
        elif path == "/favicon.ico":
            self._send(204, "image/x-icon", b"")
        else:
            self._send(404, "application/json; charset=utf-8", b'{"ok":false,"error":"not found"}')

    def log_message(self, fmt, *args):
        sys.stderr.write("[%s] %s\n" % (datetime.now().strftime("%H:%M:%S"), fmt % args))


_cache_lock = threading.Lock()
_cache = {"ts": 0.0, "payload": None}


def _fetch_remote(cfg):
    cmd = [
        "ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=5", "-o", "LogLevel=ERROR",
        cfg.ssh_host, "/usr/bin/python3", "-", cfg.log, cfg.config,
    ]
    proc = subprocess.run(
        cmd, input=REMOTE_COLLECTOR.encode("utf-8"),
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=25,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            (proc.stderr.decode("utf-8", "replace").strip() or "ssh/python failed")
        )
    out = proc.stdout.decode("utf-8", "replace").strip()
    if not out:
        raise RuntimeError("远端返回空数据")
    payload = json.loads(out)
    if not payload.get("ok"):
        raise RuntimeError(payload.get("error", "远端采集失败"))
    payload["remote_host"] = cfg.ssh_host
    return payload


def get_metrics(cfg):
    """3–5 秒本地缓存，避免每次 fetch 都 ssh。失败时标记错误，不伪造数据。"""
    now = time.time()
    with _cache_lock:
        cached = _cache["payload"]
        if cached is not None and now - _cache["ts"] < cfg.cache_seconds:
            return cached
    try:
        payload = enrich_payload(_fetch_remote(cfg))
        with _cache_lock:
            _cache["ts"] = time.time()
            _cache["payload"] = payload
        return payload
    except Exception as exc:
        msg = "%s: %s" % (type(exc).__name__, exc)
        sys.stderr.write("[error] remote fetch failed: %s\n" % msg)
        with _cache_lock:
            old = _cache["payload"]
        if old is not None:
            stale = json.loads(json.dumps(old))
            stale.update({"ok": False, "stale": True, "error": msg})
            return stale
        return {
            "ok": False, "error": msg, "points": [], "memory": [],
            "hyperparams": {}, "latest": None, "progress": None, "tail": [],
        }


def main():
    ap = argparse.ArgumentParser(description="本地 IVFC 训练监控只读微服务（ssh 拉取）")
    ap.add_argument("--host", default=os.environ.get("TRAIN_VIEW_HOST", "127.0.0.1"))
    ap.add_argument("--port", type=int, default=int(os.environ.get("TRAIN_VIEW_PORT", "8767")))
    ap.add_argument("--ssh-host", default=DEFAULT_SSH_HOST)
    ap.add_argument("--log", default=DEFAULT_LOG)
    ap.add_argument("--config", default=DEFAULT_CONFIG)
    ap.add_argument("--html", default=os.environ.get("TRAIN_VIEW_HTML", str(DEFAULT_HTML)))
    ap.add_argument("--cache-seconds", type=float, default=DEFAULT_CACHE_SECONDS)
    args = ap.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), Handler)
    server.daemon_threads = True
    server.cfg = args
    sys.stderr.write(
        "train_view (local) on http://%s:%d  ssh=%s  cache=%.1fs\n"
        % (args.host, args.port, args.ssh_host, args.cache_seconds)
    )
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
