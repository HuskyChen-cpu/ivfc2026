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
    min_orange_pixels: int = 100
    min_band_width_px: int = 120
    max_band_height_px: int = 40
    roi_top: float = 0.515
    roi_bottom: float = 0.595
    roi_left: float = 0.365
    roi_right: float = 0.670
    # RGB warm/orange barrier mask thresholds (covers light tan/terracotta
    # streetbarrier faces under clear/overcast daylight).
    min_r: int = 115
    min_r_minus_b: int = 35
    min_r_minus_g: int = 8
    # contiguous horizontal run may tolerate small gaps (fence/pole pixels)
    max_run_gap_px: int = 4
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
                & ((r - g) >= cfg.min_r_minus_g))
        y0 = max(0, int(h * cfg.roi_top))
        y1 = min(h, int(h * cfg.roi_bottom))
        x0 = max(0, int(w * cfg.roi_left))
        x1 = min(w, int(w * cfg.roi_right))
        roi = mask[y0:y1, x0:x1]
        total = int(np.count_nonzero(roi))
        best_len = 0
        best_row = y0
        best_span = (x0, x0)
        long_rows = 0
        if roi.size:
            for iy in range(roi.shape[0]):
                xs = np.flatnonzero(roi[iy])
                if xs.size == 0:
                    continue
                start = prev = int(xs[0])
                best_for_row = (0, start, prev)
                for xv in xs[1:]:
                    xi = int(xv)
                    if xi - prev <= max(1, cfg.max_run_gap_px):
                        prev = xi
                    else:
                        if prev - start + 1 > best_for_row[0]:
                            best_for_row = (prev - start + 1, start, prev)
                        start = prev = xi
                if prev - start + 1 > best_for_row[0]:
                    best_for_row = (prev - start + 1, start, prev)
                length = best_for_row[0]
                if length > best_len:
                    best_len = length
                    best_row = y0 + iy
                    best_span = (x0 + best_for_row[1], x0 + best_for_row[2])
                if length >= max(20, cfg.min_band_width_px // 2):
                    long_rows += 1
        band_h = 0
        # vertical thickness of rows whose own max run is at least half the
        # global best run (barrier row is a multi-pixel tall band).
        if best_len > 0 and roi.size:
            rows_ok = []
            for iy in range(roi.shape[0]):
                xs = np.flatnonzero(roi[iy])
                if xs.size == 0:
                    rows_ok.append(0)
                    continue
                start = prev = int(xs[0])
                mx = 0
                for xv in xs[1:]:
                    xi = int(xv)
                    if xi - prev <= max(1, cfg.max_run_gap_px):
                        prev = xi
                    else:
                        mx = max(mx, prev - start + 1)
                        start = prev = xi
                mx = max(mx, prev - start + 1)
                rows_ok.append(mx)
            rows_ok = np.asarray(rows_ok)
            peak = int(rows_ok.max())
            ip = int(rows_ok.argmax())
            thr = max(20, int(0.5 * peak))
            lo = ip
            while lo - 1 >= 0 and rows_ok[lo - 1] >= thr:
                lo -= 1
            hi = ip
            while hi + 1 < rows_ok.size and rows_ok[hi + 1] >= thr:
                hi += 1
            band_h = int(hi - lo + 1)
        center_x = 0.5 * w
        covers_center = bool(best_len > 0
                             and best_span[0] <= center_x <= best_span[1])
        cond = (total >= cfg.min_orange_pixels
                and best_len >= cfg.min_band_width_px
                and covers_center
                and band_h >= 2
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
            'orange_pixels': total, 'best_run_px': best_len,
            'best_row': best_row, 'span_px': best_span,
            'band_height_px': band_h, 'long_rows': long_rows,
            'streak': self.streak, 'triggered': self.triggered,
        }
        self.last_telemetry = tel
        return triggered, tel


__all__ = ['S4EvidenceConfig', 'S4ClosureDetector']
