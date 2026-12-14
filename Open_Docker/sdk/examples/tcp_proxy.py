# -*- coding: utf-8 -*-
"""Minimal TCP relay used only for local distributed debugging.

It listens on ``0.0.0.0:50051`` (the Docker alias ``agent``) and forwards raw
bytes to a remote IVFC agent service.  No SDK protocol is modified; gRPC
HTTP/2 frames are relayed verbatim.

Env:
    UPSTREAM_HOST   remote agent host (required)
    UPSTREAM_PORT   remote agent port (default 50051)
    REQUEST_DELAY   seconds to sleep before forwarding each downstream chunk;
                    used to throttle the simulation when the link/model is slow.
"""
import os
import socket
import socketserver
import threading
import time

UP_HOST = os.environ.get('UPSTREAM_HOST', '')
UP_PORT = int(os.environ.get('UPSTREAM_PORT', '50051') or 50051)
REQUEST_DELAY = max(0.0, float(os.environ.get('REQUEST_DELAY', '0') or 0))


class RelayHandler(socketserver.BaseRequestHandler):
    def handle(self):
        if not UP_HOST:
            return
        # 每个连接只延迟一次；绝不能对每个 recv 分片 sleep，
        # 否则 100MB 的 Step 包会被拆成上千片，累计延迟数百秒。
        if REQUEST_DELAY > 0:
            time.sleep(REQUEST_DELAY)
        try:
            upstream = socket.create_connection((UP_HOST, UP_PORT), timeout=30)
        except OSError:
            return
        upstream.settimeout(None)

        def relay(src, dst, delay):
            try:
                while True:
                    data = src.recv(64 * 1024)
                    if not data:
                        break
                    if delay > 0:
                        time.sleep(delay)
                    dst.sendall(data)
            except OSError:
                pass
            finally:
                try:
                    dst.shutdown(socket.SHUT_WR)
                except OSError:
                    pass

        t_down = threading.Thread(target=relay, args=(self.request, upstream, 0.0))
        t_up = threading.Thread(target=relay, args=(upstream, self.request, 0.0))
        t_down.start()
        t_up.start()
        t_down.join()
        t_up.join()
        upstream.close()


class RelayServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def main():
    if not UP_HOST:
        raise SystemExit('UPSTREAM_HOST is required')
    server = RelayServer(('0.0.0.0', 50051), RelayHandler)
    print('proxy -> %s:%d delay=%.3f' % (UP_HOST, UP_PORT, REQUEST_DELAY), flush=True)
    server.serve_forever()


if __name__ == '__main__':
    main()
