# -*- coding: utf-8 -*-
"""数据流探针：本机合成一个 ModelInput，检查远端推理服务的真实返回。

先在**工作站**启动 ``remote_model_service.py``，再在**本机**运行：

    export IVFC_MODEL_ENDPOINT=http://192.168.50.2:50052/infer
    python sdk/examples/remote_model_probe.py

输出包括：请求里 ``bev_rgb`` 的信封 shape 与 ``bev_pre_cropped`` 标记（确认
客户端裁剪生效）、HTTP 状态码、响应 JSON 的 key 列表、traj/route 的 shape/dtype
与前几个值、decision、latency_s、``meta.bev_pre_cropped``，以及
``RemoteBackend.infer()`` 还原出的 ``TrajectoryPrediction``。可用
``--no-backend`` 只做原始 HTTP POST，或 ``--no-http`` 只走 RemoteBackend。
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.request

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from ivfc_agent.contracts import ModelInput  # noqa: E402
from ivfc_agent.models.remote_backend import (  # noqa: E402
    DEFAULT_ENDPOINT, RemoteBackend, encode_model_input,
)


def synthetic_bev_grid() -> np.ndarray:
    """确定性 6ch 合成 BEV：3 路 camera + lidar + 2 路 radar。"""
    from ivfc_agent.ivfc_bev import IVFC_BEV_CHANNEL_NAMES, IVFC_BEV_SHAPE

    grid = np.zeros(IVFC_BEV_SHAPE, dtype=np.float32)
    rows = np.linspace(0.0, 1.0, IVFC_BEV_SHAPE[1], dtype=np.float32)[:, None]
    cols = np.linspace(0.0, 1.0, IVFC_BEV_SHAPE[2], dtype=np.float32)[None, :]
    grid[0] = (rows * 0.7 + 0.1)            # camera_occupancy
    grid[1] = (1.0 - rows) * 0.5            # camera_depth
    grid[2] = (cols > 0.25) & (cols < 0.75)  # camera_valid
    grid[3, 100:110, 120:130] = 0.8         # lidar_occupancy
    grid[4, 190:200, 60:70] = 0.4           # radar_occupancy
    grid[5, 190:200, 60:70] = -0.3          # radar_velocity
    return grid, list(IVFC_BEV_CHANNEL_NAMES)


def synthetic_input(bev_grid: bool = False) -> ModelInput:
    """4 帧 512x256 RGB + front 全分辨率 RGB + 可选 6ch 预计算 BEV。"""
    rgb_sequence = [
        np.full((256, 512, 3), 80 + 12 * i, dtype=np.uint8)
        for i in range(4)
    ]
    # front 全分辨率（H=900, W=1600）；encode_model_input 会先裁到 384x1024
    # 并置 bev_pre_cropped=true，服务端不再裁剪。
    bev_rgb = np.full((900, 1600, 3), 96, dtype=np.uint8)
    lidar_bev = np.zeros((1, 256, 256), dtype=np.float32)
    lidar_bev[0, 100:110, 120:130] = 0.2
    grid, names = synthetic_bev_grid() if bev_grid else (None, None)
    return ModelInput(
        frame_idx=0,
        timestamp=0.05,
        rgb_sequence=rgb_sequence,
        bev_rgb=bev_rgb,
        lidar_bev=lidar_bev,
        target_point=np.array([10.0, 0.0], dtype=np.float32),
        next_target_point=np.array([20.0, 0.0], dtype=np.float32),
        speed=5.0,
        route_ego=np.array([[i * 0.5, 0.0] for i in range(20)], dtype=np.float32),
        command='LANEFOLLOW',
        task={'instruction': 'follow the route'},
        ego_pose=(0.0, 0.0, 0.0),
        remaining_distance=100.0,
        ivfc_bev_grid=grid,
        bev_channel_names=names,
    )


def raw_post(endpoint: str, model_input: ModelInput, timeout: float):
    """原始 HTTP POST：用于打印状态码与响应 key（不经过 RemoteBackend）。"""
    payload = encode_model_input(model_input)
    body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
    request = urllib.request.Request(
        endpoint, data=body,
        headers={'Content-Type': 'application/json; charset=utf-8'},
        method='POST',
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return int(getattr(response, 'status', 200) or 200), response.read()
    except urllib.error.HTTPError as exc:
        raw = exc.read()
        try:
            exc.close()
        except Exception:
            pass
        return int(exc.code), raw


def _show_array(label: str, values) -> None:
    arr = np.asarray(values)
    flat = arr.reshape(-1)
    preview = flat[:6].tolist()
    print('[probe] %-8s shape=%s dtype=%s first=%s'
          % (label, arr.shape, arr.dtype, preview))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--endpoint', default=os.environ.get(
        'IVFC_MODEL_ENDPOINT', DEFAULT_ENDPOINT))
    parser.add_argument('--timeout', type=float, default=float(os.environ.get(
        'IVFC_MODEL_TIMEOUT', '60')))
    parser.add_argument('--no-http', action='store_true',
                        help='跳过原始 HTTP POST，只调用 RemoteBackend')
    parser.add_argument('--no-backend', action='store_true',
                        help='只做原始 HTTP POST，不调用 RemoteBackend')
    parser.add_argument('--bev-grid', action='store_true',
                        help='附带 6ch 合成 ivfc_bev_grid，验证 6ch BEV adapter')
    args = parser.parse_args(argv)

    model_input = synthetic_input(bev_grid=args.bev_grid)
    payload = encode_model_input(model_input)
    body = json.dumps(payload, ensure_ascii=False).encode('utf-8')
    bev_env = payload.get('bev_rgb') or {}
    print('[probe] endpoint   =', args.endpoint)
    print('[probe] request    = %d bytes (4x RGB PNG + front PNG 384x1024 + lidar BEV%s)'
          % (len(body), ' + 6ch BEV grid' if args.bev_grid else ''))
    print('[probe] keys       =', sorted(payload.keys()))
    print('[probe] bev source shape = %s -> envelope shape = %s (%s)'
          % (tuple(model_input.bev_rgb.shape) if model_input.bev_rgb is not None
             else None, bev_env.get('shape'), bev_env.get('format')))
    print('[probe] bev_pre_cropped =', payload.get('bev_pre_cropped'))
    if args.bev_grid:
        grid_env = payload.get('ivfc_bev_grid') or {}
        print('[probe] ivfc_bev_grid shape = %s (%s)'
              % (grid_env.get('shape'), grid_env.get('format')))

    ok = True
    if not args.no_http:
        try:
            status, raw = raw_post(args.endpoint, model_input, args.timeout)
            print('[probe] HTTP status =', status)
            data = json.loads(raw.decode('utf-8'))
            print('[probe] response keys =', sorted(data.keys()))
            if 'error' in data and data['error']:
                print('[probe] error =', data['error'])
                ok = False
            else:
                _show_array('traj', data.get('traj') or [])
                _show_array('route', data.get('route') or [])
                print('[probe] source    =', data.get('source'))
                print('[probe] decision  =', str(data.get('decision', ''))[:200])
                print('[probe] latency_s = %.3f' % float(data.get('latency_s', 0.0)))
                meta = data.get('meta') or {}
                print('[probe] meta      =', meta)
                if args.bev_grid:
                    bev_shape = list(meta.get('bev_shape') or [])
                    source = meta.get('weights_source')
                    if bev_shape != [6, 256, 256]:
                        print('[probe] FAIL: meta.bev_shape=%s，期望 [6,256,256]'
                              % (bev_shape,))
                        ok = False
                    if not source or 'bev_adapter' not in source:
                        print('[probe] FAIL: meta.weights_source=%r，'
                              '期望包含 bev_adapter' % (source,))
                        ok = False
        except (urllib.error.URLError, OSError, ValueError, KeyError) as exc:
            print('[probe] HTTP POST failed: %s: %s' % (type(exc).__name__, exc))
            print('[probe] hint: start remote_model_service.py on the workstation')
            ok = False

    if not args.no_backend:
        class _Settings:
            remote_endpoint = args.endpoint
            remote_timeout = args.timeout
            backend = 'remote'

        backend = RemoteBackend(_Settings())
        backend.load()
        try:
            t0 = time.perf_counter()
            pred = backend.infer(model_input)
            print('[probe] backend    =', pred.source)
            print('[probe] traj       =', pred.traj.shape, pred.traj.dtype,
                  pred.traj[:3].tolist())
            print('[probe] route      =', pred.route.shape, pred.route.dtype,
                  pred.route[:3].tolist())
            print('[probe] decision   =', pred.decision[:200])
            print('[probe] latency_s  = %.3f (roundtrip %.3f)'
                  % (pred.latency_s, time.perf_counter() - t0))
        except Exception as exc:  # noqa: BLE001 - 探针只报告，不当场崩溃
            print('[probe] RemoteBackend.infer failed: %s: %s'
                  % (type(exc).__name__, exc))
            ok = False
        finally:
            backend.close()

    print('[probe] RESULT:', 'PASS' if ok else 'FAIL')
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
