#!/usr/bin/env python3
"""CPU-only check: S7 6-camera payload transport options.

`remote_backend.encode_array(image=True)` only emits PNG. For 6 fixed-rig
1600x900 cameras that is large (~7.8 MB base64/frame on a sample image).
ORION/MindDrive already use JPEG quality 20, which is ~0.35 MB base64/frame
for the same sample. Putting images in `ModelInput.task` is worse: `_json_safe`
turns ndarrays into nested Python lists (no compression), producing tens of MB
of JSON per frame.

This test quantifies the three options on a sample image:
  1. task -> nested list (estimated from a small image);
  2. encode_array(image=True) -> PNG base64;
  3. JPEG quality 20 -> base64 (the ORION/MindDrive training format).

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import base64
import io
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
SDK_EXAMPLES = ROOT / "sdk/examples"
sys.path.insert(0, str(SDK_EXAMPLES))

from ivfc_agent.contracts import ModelInput  # noqa: E402
from ivfc_agent.models.remote_backend import (  # noqa: E402
    encode_array,
    encode_model_input,
)

SAMPLE = (
    Path("/home/husky/IdeaProjects/ivfc2026/PCLA/pcla_bridge/samples")
    / "sensor_packs/tfv5_alltowns+notown13/rgb_front_f00.jpg"
)


def b64_len(raw: bytes) -> int:
    return len(base64.b64encode(raw))


def main() -> None:
    assert SAMPLE.exists(), SAMPLE
    img = Image.open(SAMPLE).convert("RGB").resize((1600, 900), Image.Resampling.BILINEAR)
    arr = np.asarray(img, dtype=np.uint8)

    # 1. task -> nested list (small 8x8 sample, extrapolate).
    small = np.zeros((8, 8, 3), dtype=np.uint8)
    payload = encode_model_input(
        ModelInput(frame_idx=0, timestamp=0.0, task={"cameras": [small]})
    )
    task_json = json.dumps(payload["task"])
    per_value = len(task_json) / small.size
    estimated_task = per_value * (6 * 1600 * 900 * 3)

    # 2. PNG via encode_array(image=True).
    png_payload = encode_array(arr, image=True)
    png_b64 = len(png_payload["data"])
    png_bytes = png_b64 * 3 / 4

    # 3. JPEG quality 20 (ORION/MindDrive training format).
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=20)
    jpeg_b64 = b64_len(buf.getvalue())

    print("OK: S7 6-camera payload transport (CPU only).")
    print(f"  sample: {SAMPLE.name} resized to 1600x900")
    print(f"  task nested-list estimate: {estimated_task/1e6:.1f} MB/frame (6 cams)")
    print(f"  PNG base64: {png_b64/1e6:.2f} MB/frame, x6={6*png_b64/1e6:.2f} MB")
    print(f"  JPEG20 base64: {jpeg_b64/1e3:.1f} KB/frame, x6={6*jpeg_b64/1e6:.2f} MB")
    print(f"  JPEG20 10Hz x6: {6*jpeg_b64*10/1e6:.2f} MB/s; 20Hz: {6*jpeg_b64*20/1e6:.2f} MB/s")
    print("  -> use a dedicated cameras field with JPEG20, not task nested lists.")
    print("  -> PNG-only encode_array is too large for 6x1600x900 at 10-20Hz.")


if __name__ == "__main__":
    main()
