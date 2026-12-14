#!/usr/bin/env python3
"""Isolated 6V camera HTTP service for S7 (mock backend, CPU only).

This is the missing glue between:

  * the client-side JSON-safe camera envelope (`encode_model_input_with_cameras`);
  * the official `decode_model_input` / `encode_prediction` protocol;
  * the model-specific preprocessor (`s7_6v_model_preprocess`);
  * a mock 6V backend that validates camera order/shapes and returns a 6x2.

The official `remote_model_service.py` is NOT modified. This is a test harness
that shows exactly where the server would decode cameras and dispatch by model.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import json
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import numpy as np

HERE = Path(__file__).resolve().parent
EXAMPLES = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/examples")
for p in (HERE, EXAMPLES):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from ivfc_agent.contracts import TrajectoryPrediction  # noqa: E402
from ivfc_agent.models.remote_backend import (  # noqa: E402
    decode_model_input,
    encode_prediction,
)
from s7_6v_model_preprocess import MODEL_SPECS, preprocess_package  # noqa: E402
from s7_camera_model_input import wrap_model_input  # noqa: E402
from s7_remote_cameras_payload import decode_cameras_json  # noqa: E402
from sparsedrivev2_camera_bundle import CameraBundle  # noqa: E402

MAX_BODY = 16 * 1024 * 1024


class CameraMockService:
    def __init__(self, model: str, calib: dict[str, Any]) -> None:
        if model not in MODEL_SPECS:
            raise ValueError(f"unknown model: {model}")
        self.model = model
        self.calib = calib
        self.records: list[dict[str, Any]] = []
        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), self._handler())
        self.port = int(self.httpd.server_address[1])
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)

    def start(self) -> None:
        self.thread.start()

    def close(self) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()
        self.thread.join(timeout=2.0)

    def handle_payload(self, payload: dict[str, Any]) -> TrajectoryPrediction:
        base = decode_model_input(payload)
        bundle = decode_cameras_json(payload["cameras"])

        order = list(MODEL_SPECS[self.model]["camera_order"])
        by_name = {c.name: c for c in bundle.cameras}
        missing = [n for n in order if n not in by_name]
        if missing:
            raise ValueError(f"{self.model}: missing cameras {missing}")

        ordered = CameraBundle(
            frame_idx=bundle.frame_idx,
            timestamp=bundle.timestamp,
            cameras=[by_name[n] for n in order],
        )
        wrapped = wrap_model_input(base, ordered)
        if [c.name for c in wrapped.cameras] != order:
            raise ValueError("camera order mismatch after reorder")

        for cam in wrapped.cameras:
            if cam.K.shape != (3, 3) or cam.lidar2img.shape != (3, 4):
                raise ValueError(f"{cam.name}: bad K/lidar2img shape")
            if cam.image.shape != (900, 1600, 3):
                raise ValueError(f"{cam.name}: bad image shape {cam.image.shape}")

        prep = preprocess_package(self.model, self.calib)
        for name in order:
            item = prep["cameras"][name]
            if item["cam_intrinsic_final"].shape != (3, 3):
                raise ValueError(f"{name}: bad model K")
            expected = (4, 4) if prep["lidar2img_4x4"] else (3, 4)
            if item["lidar2img_final"].shape != expected:
                raise ValueError(f"{name}: bad model lidar2img")

        traj = np.stack([np.arange(1, 7) * 2.5, np.zeros(6)], axis=-1).astype(np.float32)
        route = np.asarray(base.route_ego, dtype=np.float32).reshape(-1, 2)
        if route.shape[0] < 20:
            pad = np.repeat(route[-1:] if route.size else np.zeros((1, 2)), 20 - route.shape[0], axis=0)
            route = np.concatenate([route, pad], axis=0)
        route = route[:20]

        self.records.append({
            "model": self.model,
            "camera_order": order,
            "order_map": prep["order_map"],
            "final_dim": prep["final_dim"],
            "lidar2img_shape": prep["cameras"]["CAM_FRONT"]["lidar2img_final"].shape,
            "lidar2cam_transpose": prep["lidar2cam_transpose"],
            "image_shape": wrapped.cameras[0].image.shape,
            "jpeg_kib": sum(len(c.jpeg) for c in ordered.cameras) / 1024.0,
        })
        return TrajectoryPrediction(
            traj=traj,
            route=route,
            decision="mock-http-6v",
            source=f"mock-http-6v:{self.model}",
            frame_idx=base.frame_idx,
            timestamp=base.timestamp,
            ego_pose=base.ego_pose,
        )

    def _handler(self):
        outer = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self) -> None:  # noqa: N802
                if self.path != "/infer":
                    self._send(404, {"error": "not found"})
                    return
                try:
                    length = int(self.headers.get("Content-Length", "0"))
                except (TypeError, ValueError):
                    self._send(400, {"error": "invalid Content-Length"})
                    return
                if length <= 0 or length > MAX_BODY:
                    self._send(400, {"error": "empty or oversized body"})
                    return
                raw = self.rfile.read(length)
                try:
                    payload = json.loads(raw.decode("utf-8"))
                    pred = outer.handle_payload(payload)
                    self._send(200, encode_prediction(pred))
                except Exception as exc:  # noqa: BLE001
                    self._send(400, {"error": f"{type(exc).__name__}: {exc}"})

            def _send(self, status: int, obj: dict[str, Any]) -> None:
                body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
                self.send_response(status)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, fmt: str, *args: Any) -> None:
                pass

        return Handler
