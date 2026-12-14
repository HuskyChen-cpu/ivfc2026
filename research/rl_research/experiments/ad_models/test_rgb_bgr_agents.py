#!/usr/bin/env python3
"""CPU-only RGB/BGR contract check for PCLA S7 agents on fixed-rig-v1.

fixed-rig SDK (`sdk/examples/ivfc_agent/sensors.py`) returns **RGB**:
    Image.frombuffer('RGB', ..., 'raw', 'BGRX') -> RGB uint8

ORION/MindDrive (`tick`) and SimLingo treat the CARLA sensor frame as **BGR**:
  * ORION/MindDrive: cv2.imencode/imdecode -> BGR, then
    NormalizeMultiviewImage(to_rgb=True) -> RGB
  * SimLingo: cv2.imdecode(..., IMREAD_UNCHANGED) -> BGR,
    cv2.cvtColor(..., COLOR_BGR2RGB) -> RGB

If fixed-rig RGB is fed directly, the R/B channels are swapped twice/once and
the model sees the wrong color order. This script demonstrates the fix:
convert RGB -> BGR before the agent tick/pipeline.

No CARLA/GPU/model; pure numpy only.
"""
from __future__ import annotations

import numpy as np


def imnormalize_rgb(img_bgr: np.ndarray, to_rgb: bool = True) -> np.ndarray:
    """Minimal BGR->RGB + ImageNet-style normalize (no mean/std needed for order)."""
    out = img_bgr.astype(np.float32)
    if to_rgb:
        out = out[..., ::-1].copy()
    return out


def cvt_bgr2rgb(img_bgr: np.ndarray) -> np.ndarray:
    return img_bgr[..., ::-1].copy()


def main() -> None:
    # 1 pixel with distinct R/G/B values: R=10, G=20, B=30
    rgb = np.array([[[10, 20, 30]]], dtype=np.uint8)
    bgr = rgb[..., ::-1].copy()

    # ORION/MindDrive: fixed-rig RGB fed directly -> pipeline to_rgb=True swaps it
    direct = imnormalize_rgb(rgb, to_rgb=True)
    fixed = imnormalize_rgb(bgr, to_rgb=True)
    assert tuple(direct[0, 0]) == (30.0, 20.0, 10.0)
    assert tuple(fixed[0, 0]) == (10.0, 20.0, 30.0)

    # SimLingo: fixed-rig RGB fed directly -> cvtColor(BGR2RGB) swaps it
    direct_sim = cvt_bgr2rgb(rgb)
    fixed_sim = cvt_bgr2rgb(bgr)
    assert tuple(direct_sim[0, 0]) == (30, 20, 10)
    assert tuple(fixed_sim[0, 0]) == (10, 20, 30)

    print("RGB (SDK)      :", tuple(rgb[0, 0]))
    print("BGR (agent)    :", tuple(bgr[0, 0]))
    print("ORION direct   :", tuple(direct[0, 0]), "-> WRONG (R/B swapped)")
    print("ORION with BGR :", tuple(fixed[0, 0]), "-> OK")
    print("SimLingo direct:", tuple(direct_sim[0, 0]), "-> WRONG")
    print("SimLingo + BGR :", tuple(fixed_sim[0, 0]), "-> OK")
    print("\nOK: fixed-rig RGB must be converted to BGR before ORION/MindDrive/SimLingo tick.")


if __name__ == "__main__":
    main()
