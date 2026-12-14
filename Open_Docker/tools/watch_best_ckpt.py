#!/usr/bin/env python3
"""外挂式 checkpoint 监控：只读训练日志，不碰训练进程。

保留多个训练时间段：
- 每个 epoch 的第一份验证快照永久保留（per-epoch 代表）；
-  additionally 全局 Top-K（按 val CE）保留 --keep 份；
- best_state.json 始终指向全局最优；history.jsonl 记录每次验证。

用法（工作站）：
  python3 -u tools/watch_best_ckpt.py --log sft_train_r12.log \
      --ckpt-root sft_out_r12 --best sft_out_r12/best --interval 10 --keep 5
"""
from __future__ import annotations
import argparse
import json
import re
import shutil
import time
from pathlib import Path

VAL_RE = re.compile(
    r"validation epoch=(\d+)\s+n=(\d+)\s+ce=([0-9.]+)\s+l1=([0-9.]+)\s+loss=([0-9.]+)"
)
STEP_RE = re.compile(r"epoch=(\d+)\s+step=(\d+)\s+ce=")
CKPT_RE = re.compile(r"^ckpt_step_(\d+)$")


def complete_ckpts(root: Path):
    out = []
    for d in root.iterdir():
        m = CKPT_RE.match(d.name)
        if not m or not d.is_dir():
            continue
        if (d / "adapter_model.safetensors").is_file() and (d / "bev_adapter.safetensors").is_file():
            out.append((int(m.group(1)), d))
    return sorted(out)


def load_json(path, default):
    try:
        if path.is_file():
            return json.load(open(path))
    except Exception:
        pass
    return default


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", required=True)
    ap.add_argument("--ckpt-root", required=True)
    ap.add_argument("--best", required=True)
    ap.add_argument("--interval", type=float, default=10.0)
    ap.add_argument("--grad-accum", type=int, default=4)
    ap.add_argument("--keep", type=int, default=5)
    ap.add_argument("--log-file", default="")
    args = ap.parse_args()

    log_path = Path(args.log)
    root = Path(args.ckpt_root)
    best = Path(args.best)
    best.mkdir(parents=True, exist_ok=True)
    state_file = best / "best_state.json"
    snaps_file = best / "snapshots.json"
    history_file = best / "history.jsonl"

    best_ce = float("inf")
    seen_lines = 0
    last_micro_step = 0
    st = load_json(state_file, {})
    if isinstance(st, dict):
        try:
            best_ce = float(st.get("val_ce", float("inf")))
        except Exception:
            pass
    snapshots = load_json(snaps_file, {})   # ckpt_step -> meta
    if not isinstance(snapshots, dict):
        snapshots = {}
    seen_keys = set()
    try:
        for line in history_file.read_text(encoding="utf-8").splitlines():
            d = json.loads(line)
            seen_keys.add((d.get("epoch"), d.get("source_frame_tag", d.get("ckpt_step"))))
    except Exception:
        pass

    def note(msg):
        line = "[%s] %s" % (time.strftime("%F %T"), msg)
        print(line, flush=True)
        if args.log_file:
            with open(args.log_file, "a", encoding="utf-8") as f:
                f.write(line + "\n")

    def copy_ckpt(step, src):
        dst = best / ("ckpt_step_%d" % step)
        if dst.is_dir():
            return dst
        tmp = best / (".snap_tmp_%d" % int(time.time() * 1000))
        if tmp.exists():
            shutil.rmtree(tmp, ignore_errors=True)
        shutil.copytree(src, tmp)
        if dst.exists():
            shutil.rmtree(dst, ignore_errors=True)
        tmp.rename(dst)
        return dst

    def prune():
        """保留：每个 epoch 的代表 + Top-K，其余删除。"""
        entries = list(snapshots.values())
        per_epoch = {}
        for e in sorted(entries, key=lambda x: (x["epoch"], x["val_ce"])):
            per_epoch.setdefault(int(e["epoch"]), e)
        topk = sorted(entries, key=lambda x: x["val_ce"])[:max(1, args.keep)]
        keep = {}
        for e in list(per_epoch.values()) + topk:
            keep[int(e["ckpt_step"])] = e
        for step in list(snapshots):
            if int(step) not in keep:
                snapshots.pop(step, None)
                d = best / ("ckpt_step_%s" % step)
                if d.is_dir():
                    shutil.rmtree(d, ignore_errors=True)
                m = best / ("ckpt_step_%s.json" % step)
                if m.exists():
                    m.unlink()
        json.dump(snapshots, open(snaps_file, "w"), ensure_ascii=False, indent=2)
        return sorted(keep)

    note("watch start log=%s best=%s best_ce=%s keep=%d snapshots=%d" %
         (log_path, best, best_ce, args.keep, len(snapshots)))
    while True:
        try:
            lines = log_path.read_text(encoding="utf-8", errors="replace").splitlines()
            for ln in lines[seen_lines:]:
                sm = STEP_RE.search(ln)
                if sm:
                    last_micro_step = max(last_micro_step, int(sm.group(2)))
                see = VAL_RE.search(ln)
                if not see:
                    continue
                epoch, n, ce, l1, loss = (int(see.group(1)), int(see.group(2)),
                                           float(see.group(3)), float(see.group(4)),
                                           float(see.group(5)))
                cks = complete_ckpts(root)
                if not cks:
                    note("epoch=%d val_ce=%.4f but no complete checkpoint; skip" % (epoch, ce))
                    continue
                opt_step = last_micro_step // max(1, args.grad_accum)
                eligible = [c for c in cks if c[0] <= opt_step] or cks[:1]
                step, src = eligible[-1]
                key = (epoch, step)
                if key in seen_keys and str(step) in snapshots:
                    continue
                meta = dict(epoch=epoch, val_ce=ce, val_l1=l1, val_loss=loss,
                            n=n, ckpt_step=step, copied_at=time.strftime("%F %T"),
                            source=str(src))
                is_epoch_rep = not any(int(v["epoch"]) == epoch for v in snapshots.values())
                is_global_best = ce < best_ce
                worst = min((v["val_ce"] for v in snapshots.values()), default=float("inf"))
                is_topk = len(snapshots) < max(1, args.keep) or ce < worst
                if not (is_epoch_rep or is_global_best or is_topk):
                    note("epoch=%d val_ce=%.4f step=%s not kept (best=%.4f)" %
                         (epoch, ce, step, best_ce))
                    with open(history_file, "a", encoding="utf-8") as f:
                        f.write(json.dumps(dict(meta, kept=False), ensure_ascii=False) + "\n")
                    seen_keys.add(key)
                    continue
                copy_ckpt(step, src)
                snapshots[str(step)] = meta
                json.dump(meta, open(best / ("ckpt_step_%d.json" % step), "w"),
                          ensure_ascii=False, indent=2)
                kept_steps = prune()
                with open(history_file, "a", encoding="utf-8") as f:
                    f.write(json.dumps(dict(meta, kept=True), ensure_ascii=False) + "\n")
                seen_keys.add(key)
                if is_global_best:
                    json.dump(meta, open(state_file, "w"), ensure_ascii=False, indent=2)
                    best_ce = ce
                note("KEPT epoch=%d val_ce=%.4f val_l1=%.4f <- %s ; "
                     "kept_steps=%s ; global_best=%.4f" %
                     (epoch, ce, l1, src.name, kept_steps, best_ce))
            seen_lines = len(lines)
        except FileNotFoundError:
            pass
        except Exception as exc:
            note("ERROR %r" % (exc,))
        time.sleep(args.interval)


if __name__ == "__main__":
    main()
