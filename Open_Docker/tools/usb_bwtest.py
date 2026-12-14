#!/usr/bin/env python3
"""usb_bwtest.py —— 纯 Python 的 TCP 带宽测试工具（不依赖 iperf3）。

一端监听、另一端连接，测量 TCP 吞吐并以 MB/s 与 Gbps 打印。
适合在任意新增网卡（USB 转网卡 / RNDIS / USB 网桥）接口上做实测。

用法示例：
  # 在 192.168.50.1 上监听
  python3 tools/usb_bwtest.py --listen --port 5201 --duration 10
  # 在 192.168.50.2 上连接并打流
  python3 tools/usb_bwtest.py --connect 192.168.50.1 --port 5201 --duration 10

  # 反向打流（服务端发、客户端收），用于测上行/下行不对称链路
  python3 tools/usb_bwtest.py --listen --reverse
  python3 tools/usb_bwtest.py --connect 192.168.50.1 --reverse

  # 多连接（单 TCP 流受 BDP/CPU 限制时，用 4 条并发流聚合）
  python3 tools/usb_bwtest.py --listen --parallel 4
  python3 tools/usb_bwtest.py --connect 192.168.50.1 --parallel 4

说明：统计以【接收端实际收到的字节数】为准，发送端仅打印参考值。
"""

import argparse
import os
import socket
import sys
import threading
import time

# 1 MiB 发送块，减少系统调用次数
SEND_BLOCK = 1024 * 1024
# 接收缓冲区 256 KiB，可通过 SO_RCVBUF 再放大
RECV_BLOCK = 256 * 1024
SOCK_BUF = 4 * 1024 * 1024


def human(bits_per_sec):
    """bits/s -> (MB/s 十进制, MiB/s 二进制, Gbps)。"""
    mb_s = bits_per_sec / 8.0 / 1_000_000
    mib_s = bits_per_sec / 8.0 / 1024.0 / 1024.0
    gbps = bits_per_sec / 1_000_000_000.0
    return f"{mb_s:.2f} MB/s ({mib_s:.2f} MiB/s) = {gbps:.3f} Gbps"


def tune_socket(sock):
    try:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, SOCK_BUF)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, SOCK_BUF)
    except OSError:
        pass
    try:
        sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
    except OSError:
        pass


def make_payload():
    # 固定内容即可，避免每次生成随机数的开销；用 os.urandom 一次填入后复用
    try:
        return os.urandom(SEND_BLOCK)
    except Exception:
        return b"x" * SEND_BLOCK


def send_worker(addr, port, duration, payload, results, lock, bind=None):
    """客户端：持续发送 duration 秒后关闭连接。"""
    total = 0
    try:
        s = socket.create_connection((addr, port), timeout=10,
                                     source_address=(bind, 0) if bind else None)
        tune_socket(s)
        end = time.monotonic() + duration
        while time.monotonic() < end:
            s.sendall(payload)  # sendall 保证整块发完，返回 None
            total += len(payload)
        s.shutdown(socket.SHUT_WR)
        s.close()
    except Exception as exc:
        with lock:
            results.append(("send", str(exc)))
        return
    with lock:
        results.append(("send", total))


def recv_worker(conn, duration, results, lock, reverse=False):
    """服务端（普通模式）：收数据直到对端关闭；reverse 模式：先收再发。"""
    total = 0
    start = None
    end = None
    conn.settimeout(15)
    tune_socket(conn)
    try:
        while True:
            try:
                data = conn.recv(RECV_BLOCK)
            except socket.timeout:
                break
            if not data:
                break
            if start is None:
                start = time.monotonic()
            total += len(data)
            end = time.monotonic()
        if reverse:
            # 反向模式：收到 EOF 后向对端发送 duration 秒数据
            payload = make_payload()
            deadline = time.monotonic() + duration
            while time.monotonic() < deadline:
                conn.sendall(payload)
    except Exception as exc:
        with lock:
            results.append(("recv", str(exc)))
        return
    finally:
        try:
            conn.close()
        except Exception:
            pass
    elapsed = (end - start) if (start and end) else 0.0
    with lock:
        results.append(("recv", total, elapsed))


def client_receive_worker(addr, port, duration, results, lock, bind=None):
    """reverse 模式下客户端接收服务端发来的数据。"""
    total = 0
    start = None
    end = None
    try:
        s = socket.create_connection((addr, port), timeout=10,
                                     source_address=(bind, 0) if bind else None)
        tune_socket(s)
        s.settimeout(15)
        # 先发一个短握手字节，触发服务端开始发送
        s.sendall(b"R")
        while True:
            try:
                data = s.recv(RECV_BLOCK)
            except socket.timeout:
                break
            if not data:
                break
            if start is None:
                start = time.monotonic()
            total += len(data)
            end = time.monotonic()
        s.close()
    except Exception as exc:
        with lock:
            results.append(("recv", str(exc)))
        return
    elapsed = (end - start) if (start and end) else 0.0
    with lock:
        results.append(("recv", total, elapsed))


def run_listen(args):
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    tune_socket(srv)
    srv.bind((args.bind, args.port))
    srv.listen(args.parallel + 5)
    print(f"[listen] {args.bind}:{args.port} 等待 {args.parallel} 条连接，"
          f"duration={args.duration}s reverse={args.reverse}", flush=True)

    threads = []
    lock = threading.Lock()
    results = []
    accepted = 0
    srv.settimeout(30)
    while accepted < args.parallel:
        try:
            conn, peer = srv.accept()
        except socket.timeout:
            print("[listen] 等待连接超时", file=sys.stderr)
            break
        print(f"[listen] 连接来自 {peer}", flush=True)
        if args.reverse:
            # reverse：服务端先收 1 字节握手，然后发 duration 秒
            t = threading.Thread(target=_reverse_send_worker,
                                 args=(conn, args.duration, results, lock),
                                 daemon=True)
        else:
            t = threading.Thread(target=recv_worker,
                                 args=(conn, args.duration, results, lock, False),
                                 daemon=True)
        t.start()
        threads.append(t)
        accepted += 1
    srv.close()
    for t in threads:
        t.join()

    tot_bytes = 0.0
    tot_rate = 0.0
    errs = []
    label = "发送" if args.reverse else "接收"
    for r in results:
        if r[0] in ("recv", "send") and len(r) >= 3:
            total, elapsed = r[1], r[2]
            tot_bytes += total
            if elapsed > 0:
                tot_rate += total / elapsed * 8.0
            print(f"[{r[0]:4s}] {total/1_000_000:.2f} MB / {elapsed:.2f}s"
                  f" -> {human(total / elapsed * 8.0) if elapsed else 'n/a'}", flush=True)
        else:
            errs.append(f"{r[0]} 错误: {r[1]}")
    if errs:
        for e in errs:
            print(f"[ERROR] {e}", file=sys.stderr)
    if tot_bytes <= 0:
        print(f"[ERROR] 未{label}任何数据", file=sys.stderr)
        return 1
    print(f"[TOTAL] {label} {tot_bytes/1_000_000:.2f} MB"
          f" | 聚合吞吐 {human(tot_rate)}", flush=True)
    return 0


def _reverse_send_worker(conn, duration, results, lock):
    """reverse 模式服务端：先收握手字节，再发送 duration 秒。"""
    tune_socket(conn)
    conn.settimeout(10)
    total = 0
    start = None
    end_t = None
    try:
        conn.recv(1)  # 等客户端握手
        payload = make_payload()
        start = time.monotonic()
        end = start + duration
        while time.monotonic() < end:
            conn.sendall(payload)
            total += len(payload)
        end_t = time.monotonic()
        conn.close()
    except Exception as exc:
        with lock:
            results.append(("send", str(exc)))
        return
    elapsed = (end_t - start) if (start and end_t) else 0.0
    with lock:
        results.append(("send", total, elapsed))


def run_connect(args):
    lock = threading.Lock()
    results = []
    threads = []
    if args.reverse:
        target = client_receive_worker
    else:
        target = send_worker
    for _ in range(args.parallel):
        if args.reverse:
            t = threading.Thread(target=target,
                                 args=(args.host, args.port, args.duration,
                                       results, lock, args.bind), daemon=True)
        else:
            t = threading.Thread(target=target,
                                 args=(args.host, args.port, args.duration,
                                       make_payload(), results, lock, args.bind),
                                 daemon=True)
        t.start()
        threads.append(t)
    for t in threads:
        t.join()

    tot_bytes = 0.0
    errs = []
    for r in results:
        if r[0] == "send" and isinstance(r[1], int):
            tot_bytes += r[1]
            print(f"[send ] 发送 {r[1]/1_000_000:.2f} MB / {args.duration:.2f}s"
                  f" -> {human(r[1] / args.duration * 8.0)}", flush=True)
        elif r[0] == "recv" and len(r) >= 3:
            total, elapsed = r[1], r[2]
            tot_bytes += total
            print(f"[recv ] 接收 {total/1_000_000:.2f} MB / {elapsed:.2f}s"
                  f" -> {human(total / elapsed * 8.0) if elapsed else 'n/a'}", flush=True)
        else:
            errs.append(f"{r[0]} 错误: {r[1]}")
    if errs:
        for e in errs:
            print(f"[ERROR] {e}", file=sys.stderr)
    if tot_bytes <= 0:
        print("[ERROR] 未传输任何数据", file=sys.stderr)
        return 1
    if not args.reverse:
        print(f"[TOTAL] 发送 {tot_bytes/1_000_000:.2f} MB / {args.duration:.2f}s"
              f" | 发送参考 {human(tot_bytes / args.duration * 8.0)}", flush=True)
        print("[提示] 请以接收端打印的 [TOTAL] 为准确认吞吐。", flush=True)
    return 0


def main():
    p = argparse.ArgumentParser(description="纯 Python TCP 带宽测试（MB/s + Gbps）")
    mode = p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--listen", action="store_true", help="监听模式（接收端）")
    mode.add_argument("--connect", metavar="HOST", dest="host", help="连接模式，后跟对端 IP")
    p.add_argument("--port", type=int, default=5201, help="TCP 端口（默认 5201）")
    p.add_argument("--duration", type=float, default=5.0, help="打流秒数（默认 5）")
    p.add_argument("--parallel", type=int, default=1, help="并发连接数（默认 1）")
    p.add_argument("--bind", default="0.0.0.0", help="监听/源地址绑定（默认 0.0.0.0）")
    p.add_argument("--reverse", action="store_true", help="反向打流：服务端发、客户端收")
    args = p.parse_args()
    if args.duration <= 0 or args.parallel < 1:
        p.error("duration 必须 > 0，parallel 必须 >= 1")
    if args.listen:
        return run_listen(args)
    return run_connect(args)


if __name__ == "__main__":
    sys.exit(main())
