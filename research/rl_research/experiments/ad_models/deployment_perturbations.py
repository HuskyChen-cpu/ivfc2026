#!/usr/bin/env python3
"""CPU-only deployment perturbations inspired by Bench2Drive-Robust.

No CARLA/GPU/model. These helpers are for offline S7 robustness tests:
  * burst camera frame drop (frozen cached frame)
  * partial observation (black rectangle)
  * GPS Gaussian noise / multiplicative speed noise
  * FIFO action delay
  * relative degradation RD = 1 - DS_pert / DS_clean

Usage:
  python3 deployment_perturbations.py   # self-test
"""
from __future__ import annotations

from collections import deque

import numpy as np


def apply_burst_drop(frames: list[np.ndarray], start: int, length: int) -> list[np.ndarray]:
    """Replace frames[start:start+length] with the last valid frame before start."""
    if not frames:
        return []
    out = [np.array(f, copy=True) for f in frames]
    last = out[max(0, start - 1)]
    for i in range(max(0, start), min(len(out), start + length)):
        out[i] = last.copy()
    return out


def occlude(image: np.ndarray, ratio: float, seed: int = 0) -> np.ndarray:
    """Apply a deterministic black rectangle covering ~ratio of the image area."""
    if not (0.0 <= ratio <= 1.0):
        raise ValueError("ratio must be in [0,1]")
    out = np.array(image, copy=True)
    h, w = out.shape[:2]
    if ratio <= 0 or h == 0 or w == 0:
        return out
    rng = np.random.default_rng(seed)
    # rectangle dimensions: keep aspect roughly square-ish, clamp to image
    side = int(round(np.sqrt(ratio * h * w)))
    bh = min(h, max(1, side))
    bw = min(w, max(1, int(round(ratio * h * w / bh))))
    y0 = int(rng.integers(0, max(1, h - bh + 1)))
    x0 = int(rng.integers(0, max(1, w - bw + 1)))
    out[y0:y0 + bh, x0:x0 + bw] = 0
    return out


def gps_noise(gps: np.ndarray, sigma_m: float, rng: np.random.Generator) -> np.ndarray:
    g = np.asarray(gps, dtype=np.float64).copy()
    g[:2] += rng.normal(0.0, sigma_m, size=2)
    return g


def speed_noise(speed: float, mu: float, sigma: float = 0.2, rng: np.random.Generator | None = None) -> float:
    rng = rng or np.random.default_rng(0)
    return float(max(0.0, speed * rng.normal(mu, sigma)))


class FIFOActionBuffer:
    """Fixed-delay FIFO: push current action, pop the action from delay steps ago."""

    def __init__(self, delay_steps: int):
        if delay_steps < 0:
            raise ValueError("delay_steps must be >= 0")
        self.delay = int(delay_steps)
        self._q: deque = deque()

    def push(self, action):
        self._q.append(action)
        if len(self._q) <= self.delay:
            return None
        return self._q.popleft()


def robustness_degradation(ds_clean: float, ds_pert: float) -> float:
    if ds_clean <= 1e-9:
        return float("nan")
    return 1.0 - float(ds_pert) / float(ds_clean)


def _self_test() -> None:
    # burst drop
    frames = [np.full((8, 8, 3), i, dtype=np.uint8) for i in range(5)]
    dropped = apply_burst_drop(frames, start=2, length=2)
    assert np.all(dropped[2] == 1) and np.all(dropped[3] == 1)
    assert np.all(dropped[4] == 4)

    # occlusion ~25%
    img = np.full((80, 100, 3), 255, dtype=np.uint8)
    occ = occlude(img, 0.25, seed=7)
    black = np.all(occ == 0, axis=2).sum()
    assert 0.20 * 80 * 100 <= black <= 0.30 * 80 * 100, black

    # GPS noise std
    rng = np.random.default_rng(0)
    samples = np.array([gps_noise([0.0, 0.0, 0.0], 15.0, rng) for _ in range(20000)])
    assert abs(samples[:, 0].std() - 15.0) < 0.5

    # speed noise mean
    rng = np.random.default_rng(0)
    vals = np.array([speed_noise(10.0, 0.5, 0.2, rng) for _ in range(20000)])
    assert abs(vals.mean() - 5.0) < 0.1

    # FIFO delay
    buf = FIFOActionBuffer(3)
    outs = [buf.push(i) for i in range(6)]
    assert outs[:3] == [None, None, None]
    assert outs[3:] == [0, 1, 2], outs

    # RD
    assert abs(robustness_degradation(80.0, 60.0) - 0.25) < 1e-9

    print("OK: burst drop / occlusion / GPS+speed noise / FIFO delay / RD helpers.")


if __name__ == "__main__":
    _self_test()
