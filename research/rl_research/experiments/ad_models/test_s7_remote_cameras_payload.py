#!/usr/bin/env python3
"""CPU-only remote payload check for S7 6-camera transport.

Proves the exact transport gap and the fix:

  * official `encode_model_input` drops a `cameras` subclass field;
  * round 106's raw `bytes` blob cannot pass `json.dumps` (the real client
    serializes the payload to JSON);
  * a base64 `cameras` envelope survives `json.dumps` -> `json.loads` and
    decodes back to the same 6-camera bundle;
  * the server-side `decode_model_input` still ignores unknown `cameras`
    (silent drop) until the service explicitly decodes it;
  * the 128 MiB request-body limit has plenty of headroom.

No CARLA, no GPU, no weights, no HTTP.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import cv2
import numpy as np

HERE = Path(__file__).resolve().parent
EXAMPLES = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/sdk/examples")
for p in (HERE, EXAMPLES):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from ivfc_agent.models import remote_backend as rb  # noqa: E402
from s7_camera_model_input import add_cameras_to_payload  # noqa: E402
from s7_model_input_cameras_field import ModelInputCameras  # noqa: E402
from s7_remote_cameras_payload import (  # noqa: E402
    add_cameras_to_payload_json,
    decode_cameras_json,
    encode_model_input_with_cameras,
)
from sparsedrivev2_camera_bundle import CameraBundle, CameraFrame  # noqa: E402

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
CAL = ROOT / "rl_research/experiments/ad_models/sparsedrivev2_fixed_rig_calib.json"
ORDER = ["CAM_FRONT", "CAM_FRONT_RIGHT", "CAM_FRONT_LEFT",
         "CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT"]
MAX_BODY = 128 * 1024 * 1024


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
            timestamp=2.0,
        )
        for i, name in enumerate(ORDER)
    ]
    return CameraBundle(frame_idx=9, timestamp=2.0, cameras=frames)


def make_input(bundle: CameraBundle) -> ModelInputCameras:
    from contracts import ModelInput

    route = np.stack([np.arange(20, dtype=np.float32), np.zeros(20, np.float32)], axis=-1)
    base = ModelInput(
        frame_idx=bundle.frame_idx,
        timestamp=bundle.timestamp,
        speed=4.0,
        command="LANEFOLLOW",
        target_point=np.array([10.0, 0.0], dtype=np.float32),
        route_ego=route,
        ego_pose=(3.0, 4.0, 0.5),
        remaining_distance=88.0,
    )
    return ModelInputCameras.from_model_input(base, bundle)


def expect_error(fn, needle: str) -> None:
    try:
        fn()
    except Exception as exc:  # noqa: BLE001 - test asserts the failure mode
        assert needle.lower() in str(exc).lower(), (needle, str(exc))
    else:
        raise AssertionError(f"expected error containing {needle!r}")


def main() -> None:
    bundle = make_bundle()
    wrapped = make_input(bundle)
    assert wrapped.cameras is not None and len(wrapped.cameras) == 6

    # 1) Official encoder only knows the original ModelInput fields.
    sdk_payload = rb.encode_model_input(wrapped)
    assert "cameras" not in sdk_payload
    json.dumps(sdk_payload)  # plain payload is JSON-safe

    # 2) Round 106 raw-bytes envelope is not JSON transport-safe.
    raw_payload = add_cameras_to_payload(sdk_payload, bundle)
    raw_blob = raw_payload["cameras"]["blob"]
    assert isinstance(raw_blob, bytes) and raw_blob.startswith(b"IVFCAM1\n")
    expect_error(lambda: json.dumps(raw_payload), "not json serializable")

    # 3) Base64 envelope survives the real client serialization.
    safe_payload = encode_model_input_with_cameras(wrapped, bundle)
    assert "cameras" in safe_payload
    cameras_json = safe_payload["cameras"]
    assert cameras_json["format"] == "ivfc_cam1"
    assert cameras_json["encoding"] == "base64"
    assert isinstance(cameras_json["blob"], str)
    body = json.dumps(safe_payload, ensure_ascii=False).encode("utf-8")
    assert len(body) < MAX_BODY, len(body)

    wire = json.loads(body.decode("utf-8"))
    bundle2 = decode_cameras_json(wire["cameras"])
    assert bundle2.frame_idx == bundle.frame_idx
    assert bundle2.timestamp == bundle.timestamp
    assert [c.name for c in bundle2.cameras] == ORDER
    for a, b in zip(bundle.cameras, bundle2.cameras):
        assert a.width == b.width and a.height == b.height
        assert np.array_equal(a.K, b.K)
        assert np.array_equal(a.lidar2img, b.lidar2img)
        assert a.jpeg == b.jpeg

    # 4) The current server decode ignores the new key (no error, no cameras).
    decoded = rb.decode_model_input(wire)
    assert decoded.frame_idx == 9
    assert decoded.timestamp == 2.0
    assert decoded.speed == 4.0
    assert decoded.command == "LANEFOLLOW"
    assert not hasattr(decoded, "cameras")

    # 5) Envelope validation rejects wrong format/order.
    expect_error(lambda: decode_cameras_json({**cameras_json, "format": "x"}), "format")
    expect_error(
        lambda: decode_cameras_json({
            **cameras_json,
            "camera_order": list(reversed(cameras_json["camera_order"])),
        }),
        "camera_order",
    )

    raw_kib = len(raw_blob) / 1024
    b64_kib = len(cameras_json["blob"]) / 1024
    body_kib = len(body) / 1024
    pct = 100.0 * len(body) / MAX_BODY
    print("OK: S7 remote cameras payload (CPU only).")
    print("  official encode_model_input: `cameras` key absent (subclass field dropped)")
    print(f"  raw add_cameras_to_payload: bytes blob {raw_kib:.1f} KiB -> json.dumps TypeError")
    print(f"  base64 envelope: {b64_kib:.1f} KiB ASCII, 6 cameras, order preserved")
    print(f"  wire body: {body_kib:.1f} KiB ({pct:.2f}% of 128 MiB limit)")
    print("  json.loads -> decode_cameras_json: K/lidar2img/JPEG identical")
    print("  decode_model_input: accepts JSON but ignores `cameras` (server not wired)")
    print("  => remote needs an explicit client field + server-side camera decode")


if __name__ == "__main__":
    main()
