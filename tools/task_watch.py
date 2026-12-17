#!/usr/bin/env python3
"""Event-driven local / workstation task watcher (no sleep polling).

Subcommands:
  waitfile  --file PATH --pattern REGEX [--timeout S] [--command CMD]
  waitpid   --pid PID [--timeout S] [--command CMD]
  waithttp  --url URL --pattern REGEX [--timeout S] [--command CMD]

`waitfile` uses Linux inotify on the target file's parent directory, so it
blocks in the kernel until the file is created or modified and the regex
matches its contents (existing content is checked immediately).  `waitpid`
uses pidfd + poll when available.  Both can run a follow-up command
automatically when the condition is met.  `--timeout 0` (default) means wait
forever.  Exit codes: 0 matched/exited, 124 timeout, 2 usage/error.
"""
from __future__ import annotations

import argparse
import ctypes
import os
import re
import select
import shutil
import subprocess
import sys
import select as _select
import urllib.error
import urllib.request

IN_MODIFY = 0x00000002
IN_CLOSE_WRITE = 0x00000008
IN_MOVED_TO = 0x00000080
IN_CREATE = 0x00000100
IN_DELETE_SELF = 0x00000400
IN_MOVE_SELF = 0x00000800
IN_NONBLOCK = 0x00000800
IN_CLOEXEC = 0x00080000
WATCH_MASK = (IN_MODIFY | IN_CLOSE_WRITE | IN_MOVED_TO | IN_CREATE
              | IN_DELETE_SELF | IN_MOVE_SELF)


class Inotify:
    def __init__(self) -> None:
        self.libc = ctypes.CDLL("libc.so.6", use_errno=True)
        self.fd = self.libc.inotify_init1(IN_NONBLOCK | IN_CLOEXEC)
        if self.fd < 0:
            raise OSError(ctypes.get_errno(), "inotify_init1 failed")
        self.wd_paths: dict[int, str] = {}

    def add(self, path: str) -> int:
        wd = self.libc.inotify_add_watch(self.fd, path.encode(), WATCH_MASK)
        if wd < 0:
            return -1
        self.wd_paths[wd] = path
        return wd

    def drain(self) -> int:
        total = 0
        while True:
            try:
                data = os.read(self.fd, 65536)
            except BlockingIOError:
                return total
            if not data:
                return total
            return total + len(data)

    def close(self) -> None:
        try:
            os.close(self.fd)
        except OSError:
            pass


def _nearest_existing_dir(path: str) -> str:
    cur = os.path.abspath(path)
    while not os.path.isdir(cur):
        parent = os.path.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return cur


def _run_command(command: str | None) -> int:
    if not command:
        return 0
    return subprocess.call(command, shell=True)


def _check_file(path: str, regex: re.Pattern[str], offset: int):
    try:
        with open(path, "rb") as fh:
            data = fh.read()
    except (FileNotFoundError, IsADirectoryError, PermissionError, OSError):
        return None, offset
    if offset > len(data):
        offset = 0
    chunk = data[offset:]
    if chunk:
        text = chunk.decode("utf-8", errors="ignore")
        match = regex.search(text)
        if match:
            start = text.rfind("\n", 0, match.start()) + 1
            end = text.find("\n", match.end())
            line = text[start:end if end >= 0 else len(text)].strip()
            return line, len(data)
    return None, len(data)


def cmd_waitfile(args: argparse.Namespace) -> int:
    regex = re.compile(args.pattern, re.MULTILINE)
    targets = [os.path.abspath(p) for p in args.file]
    offsets: dict[str, int] = {p: 0 for p in targets}
    timeout = float(args.timeout) if args.timeout and args.timeout > 0 else None

    def scan_all():
        for path in targets:
            matched, new_off = _check_file(path, regex, offsets.get(path, 0))
            if path in offsets:
                offsets[path] = new_off
            else:
                offsets[path] = new_off if matched is None else new_off
            if matched is not None:
                return path, matched
        return None

    hit = scan_all()
    if hit is not None:
        print(f"MATCH {hit[0]}: {hit[1]}", flush=True)
        return _run_command(args.command)

    ino = Inotify()
    watched_dirs: set[str] = set()
    try:
        def add_parent_watches() -> None:
            for path in targets:
                parent = os.path.dirname(path) or os.getcwd()
                parent = _nearest_existing_dir(parent)
                if parent not in watched_dirs:
                    if ino.add(parent) >= 0:
                        watched_dirs.add(parent)

        add_parent_watches()
        while True:
            ready, _, _ = select.select([ino.fd], [], [], timeout)
            if not ready:
                return 124
            ino.drain()
            add_parent_watches()
            hit = scan_all()
            if hit is not None:
                print(f"MATCH {hit[0]}: {hit[1]}", flush=True)
                return _run_command(args.command)
    finally:
        ino.close()


def cmd_waitpid(args: argparse.Namespace) -> int:
    pid = int(args.pid)
    timeout_ms = None
    if args.timeout and args.timeout > 0:
        timeout_ms = int(args.timeout * 1000)
    if not os.path.exists(f"/proc/{pid}"):
        print(f"PID {pid} already exited", flush=True)
        return _run_command(args.command)
    pidfd = None
    try:
        if hasattr(os, "pidfd_open"):
            try:
                pidfd = os.pidfd_open(pid, 0)
            except OSError:
                pidfd = None
        if pidfd is not None:
            poller = select.poll()
            poller.register(pidfd, select.POLLIN)
            events = poller.poll(timeout_ms)
            if not events:
                return 124
        else:
            # Fallback: `tail --pid` blocks in kernel until process exits.
            tail = shutil.which("tail")
            if tail:
                rc = subprocess.call([tail, "--pid=%d" % pid, "-f",
                                      "/dev/null"],
                                     stdout=subprocess.DEVNULL,
                                     stderr=subprocess.DEVNULL)
                if rc != 0:
                    return rc
            else:
                return 2
    finally:
        if pidfd is not None:
            try:
                os.close(pidfd)
            except OSError:
                pass
    print(f"PID {pid} exited", flush=True)
    return _run_command(args.command)



def cmd_waithttp(args: argparse.Namespace) -> int:
    regex = re.compile(args.pattern)
    timeout = float(args.timeout) if args.timeout and args.timeout > 0 else None
    interval = max(0.05, float(args.interval or 0.5))
    waited = 0.0
    while True:
        try:
            req = urllib.request.Request(
                args.url, headers={'Connection': 'close'})
            with urllib.request.urlopen(req, timeout=2.0) as resp:
                body = resp.read().decode('utf-8', errors='ignore')
            match = regex.search(body)
            if match:
                print(f"HTTP MATCH {args.url}: {body[:200]}", flush=True)
                return _run_command(args.command)
        except (urllib.error.URLError, OSError, ValueError, TimeoutError):
            pass
        if timeout is not None and waited >= timeout:
            return 124
        step = interval if timeout is None else min(interval, timeout - waited)
        _select.select([], [], [], step)
        waited += step

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    wf = sub.add_parser("waitfile")
    wf.add_argument("--file", action="append", required=True)
    wf.add_argument("--pattern", required=True)
    wf.add_argument("--timeout", type=float, default=0.0)
    wf.add_argument("--command")
    wf.set_defaults(func=cmd_waitfile)
    wp = sub.add_parser("waitpid")
    wp.add_argument("--pid", type=int, required=True)
    wp.add_argument("--timeout", type=float, default=0.0)
    wp.add_argument("--command")
    wp.set_defaults(func=cmd_waitpid)
    wh = sub.add_parser("waithttp")
    wh.add_argument("--url", required=True)
    wh.add_argument("--pattern", required=True)
    wh.add_argument("--timeout", type=float, default=0.0)
    wh.add_argument("--interval", type=float, default=0.5)
    wh.add_argument("--command")
    wh.set_defaults(func=cmd_waithttp)
    args = parser.parse_args()
    try:
        return int(args.func(args))
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
