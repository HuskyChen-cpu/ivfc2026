"""Lightweight S4 work-zone field-evidence detector (camera orange band).

The S4 closure is a full-width row of orange/white street barriers across the
nominal road.  The detector looks for a persistent horizontal orange band in
the road-ahead region of the front camera.  Thresholds are intentionally
conservative and configurable; the runtime only triggers a route replan after
``confirm_frames`` consecutive detections.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np


@dataclass
class S4EvidenceConfig:
    enabled: bool = True
    min_orange_pixels: int = 120
    min_band_width_px: int = 35
    max_band_height_px: int = 140
    roi_top: float = 0.18
    roi_bottom: float = 0.82
    roi_left: float = 0.12
    roi_right: float = 0.88
    # RGB orange/yellow mask thresholds
    min_r: int = 135
    min_r_minus_b: int = 55
    min_g: int = 40
    max_g: int = 210
    max_b: int = 120
    max_g_over_r: float = 0.92
    confirm_frames: int = 3


class S4ClosureDetector:
    def __init__(self, config: S4EvidenceConfig | None = None) -> None:
        self.config = config or S4EvidenceConfig()
        self.reset()

    def reset(self) -> None:
        self.streak = 0
        self.triggered = False
        self.last_telemetry: dict[str, Any] = {'enabled': self.config.enabled}

    def update(self, image_rgb: np.ndarray | None) -> tuple[bool, dict[str, Any]]:
        cfg = self.config
        if not cfg.enabled or image_rgb is None:
            return False, {'enabled': bool(cfg.enabled), 'available': False}
        arr = np.asarray(image_rgb)
        if arr.ndim != 3 or arr.shape[2] < 3 or arr.shape[0] < 32:
            return False, {'enabled': True, 'available': False}
        h, w = arr.shape[:2]
        r = arr[..., 0].astype(np.int16)
        g = arr[..., 1].astype(np.int16)
        b = arr[..., 2].astype(np.int16)
        mask = ((r >= cfg.min_r)
                & ((r - b) >= cfg.min_r_minus_b)
                & (g >= cfg.min_g)
                & (g <= cfg.max_g)
                & (b <= cfg.max_b)
                & (g <= cfg.max_g_over_r * r))
        y0 = int(h * cfg.roi_top)
        y1 = int(h * cfg.roi_bottom)
        x0 = int(w * cfg.roi_left)
        x1 = int(w * cfg.roi_right)
        roi = mask[y0:y1, x0:x1]
        total = int(np.count_nonzero(roi))
        row_counts = roi.sum(axis=1)
        col_any = roi.any(axis=0)
        xs = np.flatnonzero(col_any)
        span = int(xs[-1] - xs[0] + 1) if xs.size else 0
        # Find the strongest horizontal band (max row count) and total height
        # of rows with at least 25% of that row max.
        band_h = 0
        band_peak = 0
        if total > 0 and row_counts.size:
            peak = int(row_counts.max())
            band_peak = peak
            rows = np.flatnonzero(row_counts >= max(4, int(0.25 * peak)))
            if rows.size:
                # Largest contiguous-ish vertical cluster near the peak row.
                ip = int(row_counts.argmax())
                lo = ip
                while lo - 1 >= 0 and row_counts[lo - 1] >= max(
                        4, int(0.25 * peak)):
                    lo -= 1
                hi = ip
                while hi + 1 < row_counts.size and row_counts[hi + 1] >= max(
                        4, int(0.25 * peak)):
                    hi += 1
                band_h = int(hi - lo + 1)
        # Require a wide band with meaningful pixels (a barrier row across
        # the lane), not an isolated small orange object.
        cond = (total >= cfg.min_orange_pixels
                and span >= cfg.min_band_width_px
                and band_peak >= max(8, int(cfg.min_band_width_px * 0.25))
                and band_h <= cfg.max_band_height_px)
        if cond:
            self.streak += 1
        else:
            self.streak = 0
        triggered = self.streak >= max(1, int(cfg.confirm_frames))
        if triggered:
            self.triggered = True
        tel = {
            'enabled': True, 'available': True,
            'orange_pixels': total, 'span_px': span,
            'band_peak_row': band_peak, 'band_height_px': band_h,
            'streak': self.streak, 'triggered': self.triggered,
        }
        self.last_telemetry = tel
        return triggered, tel


__all__ = ['S4EvidenceConfig', 'S4ClosureDetector']
