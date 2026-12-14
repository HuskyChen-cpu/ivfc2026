#!/usr/bin/env python3
"""CPU-only 6V camera HTTP loopback for S7.

Client: official `encode_model_input` + JSON-safe `cameras` envelope.
Server: isolated mock service that
  * uses official `decode_model_input` for the base fields;
  * decodes the camera envelope;
  * reorders by model camera names (HiP-AD differs);
  * applies the model-specific K/crop/lidar2cam preprocessor;
  * returns a mock 6x2 via official `encode_prediction`.

This is a local 127.0.0.1 loopback, not CARLA/GPU/model inference.
"""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
EXAMPLES = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/examples")
for p in (HERE, EXAMPLES):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from ivfc_agent.contracts import ModelInput  # noqa: E402
from ivfc_agent.models.remote_backend import decode_prediction  # noqa: E402
from s7_6v_model_preprocess import MODEL_SPECS  # noqa: E402
from s7_camera_http_service import CameraMockService  # noqa: E402
from s7_remote_cameras_payload import encode_model_input_with_cameras  # noqa: E402
from sparsedrivev2_camera_bundle import CameraBundle, CameraFrame  # noqa: E402

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
CAL = HERE / "sparsedrivev2_fixed_rig_calib.json"
ORDER = ["CAM_FRONT", "CAM_FRONT_RIGHT", "CAM_FRONT_LEFT",
         "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT"]


def make_jpeg(seed: int) -> bytes:
    rng = np.random.default_rng(seed)
    img = rng.integers(0, 256, (900, 1600, 3), dtype=np.uint8)
    ok, buf = cv2.imencode(".jpg", img, [int(cv2.IMWRITE_JPEG_QUALITY), 20])
    assert ok
    return buf.tobytes()


def make_bundle() -> CameraBundle:
    cal = json.loads(CAL.read_text())
    frames = [
        CameraFrame(
            name=name,
            width=1600,
            height=900,
            K=np.asarray(cal["cameras"][name]["cam_intrinsic"], dtype=np.float64),
            lidar2img=np.asarray(cal["cameras"][name]["lidar2img"], dtype=np.float64),
            jpeg=make_jpeg(i),
            timestamp=4.0,
        )
        for i, name in enumerate(ORDER)
    ]
    return CameraBundle(frame_idx=17, timestamp=4.0, cameras=frames)


def make_input() -> ModelInput:
    route = np.stack([
        np.arange(20, dtype=np.float32),
        np.zeros(20, dtype=np.float32),
    ], axis=-1)
    return ModelInput(
        frame_idx=17,
        timestamp=4.0,
        speed=4.0,
        command="LANEFOLLOW",
        target_point=np.array([10.0, 0.0], dtype=np.float32),
        route_ego=route,
        ego_pose=(5.0, 6.0, 0.2),
        remaining_distance=70.0,
    )


def post(port: int, payload: dict) -> dict:
    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/infer",
        data=body,
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        raw = resp.read()
        assert resp.status == 200, (resp.status, raw[:200])
    return json.loads(raw.decode("utf-8"))


def main() -> None:
    calib = json.loads(CAL.read_text())
    bundle = make_bundle()
    base = make_input()
    rows = []

    for model in ("sparsedrivev2", "aligndrive", "hipad"):
        service = CameraMockService(model, calib)
        service.start()
        try:
            payload = encode_model_input_with_cameras(base, bundle)
            body_kib = len(json.dumps(payload).encode("utf-8")) / 1024.0
            data = post(service.port, payload)
            pred = decode_prediction(data)
            assert pred.traj.shape == (6, 2)
            assert pred.route.shape == (20, 2)
            assert pred.frame_idx == base.frame_idx
            assert pred.timestamp == base.timestamp
            assert pred.source == f"mock-http-6v:{model}"
            assert np.isfinite(pred.traj).all()

            rec = service.records[-1]
            assert rec["camera_order"] == MODEL_SPECS[model]["camera_order"]
            assert rec["final_dim"] == MODEL_SPECS[model]["final_dim"]
            assert rec["image_shape"] == (900, 1600, 3)
            expected_p = (4, 4) if MODEL_SPECS[model]["lidar2img_4x4"] else (3, 4)
            assert rec["lidar2img_shape"] == expected_p
            rows.append((
                model,
                body_kib,
                rec["order_map"],
                rec["final_dim"],
                rec["lidar2img_shape"],
                rec["lidar2cam_transpose"],
                rec["jpeg_kib"],
            ))
        finally:
            service.close()

    # HiP-AD must be reordered by name; the others keep source order.
    assert rows[2][2] == [0, 2, 1, 3, 4, 5]
    assert rows[0][2] == rows[1][2] == [0, 1, 2, 3, 4, 5]

    print("OK: S7 6V camera HTTP loopback (CPU only).")
    print("  model          body KiB  order_map          final     lidar2img  lidar2cam")
    for model, kib, omap, dim, pshape, trans, jpeg_kib in rows:
        lform = "transposed" if trans else "standard"
        print(f"  {model:14s} {kib:8.1f}  {str(omap):18s} {dim[1]}x{dim[0]:<6d} {pshape[0]}x{pshape[1]}      {lform}")
    print("  client: official encode_model_input + base64 camera envelope")
    print("  server: official decode_model_input + cameras decode + name reorder + model preprocess")
    print("  response: official encode_prediction -> 6x2/20x2")


if __name__ == "__main__":
    main()
