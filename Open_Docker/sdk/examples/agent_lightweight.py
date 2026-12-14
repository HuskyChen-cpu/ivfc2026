# -*- coding: utf-8 -*-
"""P0 lightweight agent: 1.36M ONNX policy, local Agent, official protocol.

Inputs (from the released policy):
    vision    (1,5,96,96,3) float32, RGB in [0,1]
    lidar     (1,5,64,64,1) float32, front-only BEV histogram, x 0..30m, y -10..10m
    telemetry (1,5,5)       float32, [speed_mps, speed_kph, accel_mps2, v_forward, v_lateral]
    waypoints (1,5,25,3)    float32, (x/d, y/d, d/50), 25 points 2m apart
Output:
    controls  (1,3) float32 [throttle, brake, steer]
"""
from __future__ import annotations

import base64
import json
import os
import sys
import urllib.request
from collections import deque

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
if _HERE not in sys.path:
    sys.path.insert(0, _HERE)

from ivfc_agent.config import AgentConfig  # noqa: E402
from ivfc_agent.controller import sanitize_control  # noqa: E402
from ivfc_agent.ego_state import EgoStateEstimator  # noqa: E402
from ivfc_agent.geometry import sensor_to_ego  # noqa: E402
from ivfc_agent.route import RouteTracker  # noqa: E402
from ivfc_agent.sensors import (  # noqa: E402
    SensorRegistry, decode_observation, resize_rgb,
)

_DEFAULT_ONNX = (
    '/home/root1/桌面/autocar/Open_Docker/lightweight_136m/weights/policy.onnx'
)
_STACK = 5


def _encode_array(arr: np.ndarray) -> dict:
    a = np.ascontiguousarray(arr)
    return {
        'dtype': str(a.dtype),
        'shape': list(a.shape),
        'data': base64.b64encode(a.tobytes()).decode('ascii'),
    }


def _post_controls(endpoint: str, feeds: dict) -> np.ndarray:
    """Send the compact ONNX feeds to the workstation model service."""
    payload = json.dumps({k: _encode_array(v) for k, v in feeds.items()}).encode('utf-8')
    req = urllib.request.Request(
        endpoint, data=payload, headers={'Content-Type': 'application/json'})
    timeout = float(os.environ.get('IVFC_LIGHT_TIMEOUT', '60'))
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        reply = json.loads(resp.read().decode('utf-8'))
    if 'controls' not in reply:
        raise RuntimeError('remote model reply missing controls: %s' % reply)
    return np.asarray(reply['controls'], dtype=np.float32).reshape(-1)


def _lidar_bev_64(lidar_sensor: np.ndarray | None, spec: dict) -> np.ndarray:
    """Front-only 64x64 BEV histogram aligned with the released policy."""
    bev = np.zeros((64, 64, 1), dtype=np.float32)
    if lidar_sensor is None or not isinstance(lidar_sensor, np.ndarray) or len(lidar_sensor) == 0:
        return bev
    pts = sensor_to_ego(lidar_sensor[:, :3], spec)
    x, y = pts[:, 0], pts[:, 1]
    keep = (x > 0.0) & (x < 30.0) & (y > -10.0) & (y < 10.0)
    if not np.any(keep):
        return bev
    xbins = np.linspace(0.0, 30.0, 65)
    ybins = np.linspace(-10.0, 10.0, 65)
    hist = np.histogramdd(np.stack((x[keep], y[keep]), axis=1), bins=(xbins, ybins))[0]
    hist = hist.T  # (H=y, W=x)
    peak = float(hist.max()) if hist.size else 0.0
    if peak > 0:
        hist = hist / peak
    bev[..., 0] = hist.astype(np.float32)
    return bev


def _waypoints_25(route_ego: np.ndarray) -> np.ndarray:
    """Resample ego route to 25 points at 2m spacing, encoded as (x/d,y/d,d/50)."""
    out = np.zeros((25, 3), dtype=np.float32)
    pts = np.asarray(route_ego, dtype=np.float32).reshape(-1, 2)
    if len(pts) == 0:
        return out
    if pts[0, 0] > 0.1 and np.linalg.norm(pts[0]) > 0.5:
        pts = np.vstack((np.zeros((1, 2), np.float32), pts))
    arc = np.concatenate(([0.0], np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))))
    total = float(arc[-1])
    if total < 1e-6:
        return out
    queries = np.minimum(np.arange(25, dtype=np.float32) * 2.0, total)
    for i, q in enumerate(queries):
        seg = int(np.searchsorted(arc, q, side='right') - 1)
        seg = max(0, min(seg, len(pts) - 2))
        span = max(1e-6, arc[seg + 1] - arc[seg])
        t = float(np.clip((q - arc[seg]) / span, 0.0, 1.0))
        p = pts[seg] + t * (pts[seg + 1] - pts[seg])
        d = max(1.0, float(np.linalg.norm(p)))
        out[i] = (p[0] / d, p[1] / d, min(d / 50.0, 1.0))
    return out


class Agent:
    """Official IVFC Agent protocol implemented by the 1.36M ONNX policy."""

    def __init__(self):
        self.session = None
        self.cfg = AgentConfig.from_env()

    def reset(self, request: dict) -> None:
        self.cfg = AgentConfig.from_env()
        self.registry = SensorRegistry(request.get('sensors', []))
        self.route = RouteTracker(request.get('navigation', {}))
        self.ego_estimator = EgoStateEstimator(self.cfg.sensors, self.route)
        self.ego_estimator.reset()
        self.dt = float(request.get('simulation_dt', 0.05))

        self._vision = deque(maxlen=_STACK)
        self._lidar = deque(maxlen=_STACK)
        self._telemetry = deque(maxlen=_STACK)
        self._waypoints = deque(maxlen=_STACK)
        blank = np.zeros((96, 96, 3), np.float32)
        blank_bev = np.zeros((64, 64, 1), np.float32)
        blank_telem = np.zeros(5, np.float32)
        blank_wp = np.zeros((25, 3), np.float32)
        for _ in range(_STACK):
            self._vision.append(blank)
            self._lidar.append(blank_bev)
            self._telemetry.append(blank_telem)
            self._waypoints.append(blank_wp)

        endpoint = os.environ.get('IVFC_LIGHT_ENDPOINT', '')
        onnx_path = os.environ.get('IVFC_LIGHT_ONNX', _DEFAULT_ONNX)
        if endpoint:
            print('lightweight agent ready (remote model): ' + endpoint, flush=True)
        else:
            if self.session is None:
                import onnxruntime as ort
                if not os.path.isfile(onnx_path):
                    raise FileNotFoundError('ONNX policy not found: ' + onnx_path)
                self.session = ort.InferenceSession(
                    onnx_path, providers=['CPUExecutionProvider'])
            print('lightweight agent ready (local onnx): ' + onnx_path, flush=True)

    def run_step(self, request: dict) -> dict:
        obs = decode_observation(request, self.registry, self.cfg.sensors)
        obs.dt = self.dt
        ego = self.ego_estimator.update(obs, self.route)

        front = obs.cameras.get('front')
        if front is None:
            vision = np.zeros((96, 96, 3), np.float32)
        else:
            vision = resize_rgb(front, (96, 96)).astype(np.float32) / 255.0
        self._vision.append(vision)

        bev = _lidar_bev_64(
            obs.lidar,
            self.registry.specs.get(self.registry.lidar_id, {}) if self.registry.lidar_id else {},
        )
        self._lidar.append(bev)

        telem = np.asarray([
            ego.speed, ego.speed * 3.6, ego.accel, ego.speed, 0.0,
        ], dtype=np.float32)
        self._telemetry.append(telem)

        route_ego = self.route.ego_route(ego, horizon_m=50.0, step_m=2.0)
        self._waypoints.append(_waypoints_25(route_ego))

        feeds = {
            'vision': np.ascontiguousarray(np.stack(list(self._vision))[None, ...]),
            'lidar': np.ascontiguousarray(np.stack(list(self._lidar))[None, ...]),
            'telemetry': np.ascontiguousarray(np.stack(list(self._telemetry))[None, ...]),
            'waypoints': np.ascontiguousarray(np.stack(list(self._waypoints))[None, ...]),
        }
        endpoint = os.environ.get('IVFC_LIGHT_ENDPOINT', '')
        if endpoint:
            raw = _post_controls(endpoint, feeds)
        else:
            raw = self.session.run(['controls'], feeds)[0][0]
        throttle, brake, steer = [float(v) for v in raw[:3]]
        return sanitize_control({
            'throttle': throttle, 'brake': brake, 'steer': steer,
            'reverse': False, 'hand_brake': False,
        })

    def close(self) -> None:
        self.session = None
