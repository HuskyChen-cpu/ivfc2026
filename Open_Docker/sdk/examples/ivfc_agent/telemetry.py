# -*- coding: utf-8 -*-
"""JSONL telemetry for the IVFC agent.

The competition mounts a writable directory at /output.  We write one event per
line so a run can be inspected without opening the container:

    agent_events.jsonl

The format is intentionally flat and defensive: arrays are summarized by shape
and statistics, never serialized in full.
"""
from __future__ import annotations

import json
import math
import os
import time
from typing import Any

import numpy as np


# 事件里 prediction.route_ego 位于 event -> telemetry -> prediction -> route_ego
# -> [i] -> [x,y]，深度可达 6。旧的 depth>4 会把模型路线每个坐标替换为
# "<max-depth>" 字符串，导致所有模型路线可视化拿到的是假数据。
_JSON_MAX_DEPTH = 12


def _jsonable(value: Any, depth: int = 0) -> Any:
    if depth > _JSON_MAX_DEPTH:
        return '<max-depth>'
    if isinstance(value, np.ndarray):
        item = {'shape': list(value.shape), 'dtype': str(value.dtype)}
        if value.size and value.dtype.kind in 'biuf':
            finite = value[np.isfinite(value)] if value.dtype.kind == 'f' else value
            if finite.size:
                item['min'] = float(np.min(finite))
                item['max'] = float(np.max(finite))
                item['mean'] = float(np.mean(finite))
        return item
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, dict):
        return {str(k): _jsonable(v, depth + 1) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v, depth + 1) for v in value]
    if isinstance(value, float):
        return value if math.isfinite(value) else None
    if isinstance(value, (int, bool)) or value is None:
        return value
    if isinstance(value, str):
        return value if len(value) <= 500 else value[:500] + '...<%d chars>' % len(value)
    return '<%s>' % type(value).__name__


class EventLogger:
    """Append-only JSONL writer with a hard failure fallback."""

    def __init__(self, settings, episode_id: str = ''):
        self.settings = settings
        self.episode_id = episode_id
        self.path = os.path.join(settings.log_dir, 'agent_events.jsonl')
        self._fh = None
        self._error = ''
        try:
            os.makedirs(settings.log_dir, exist_ok=True)
            self._fh = open(self.path, 'a', encoding='utf-8', buffering=1)
        except OSError as exc:
            self._error = str(exc)
            self._fh = None

    @property
    def available(self) -> bool:
        return self._fh is not None

    def write(self, event: dict) -> None:
        if self._fh is None:
            return
        event = dict(event)
        event.setdefault('episode_id', self.episode_id)
        event.setdefault('wall_time', time.time())
        try:
            self._fh.write(json.dumps(_jsonable(event), ensure_ascii=False) + '\n')
            if self.settings.flush:
                self._fh.flush()
        except (OSError, TypeError, ValueError):
            # Telemetry must never take down the driving loop.
            pass

    def close(self) -> None:
        if self._fh is not None:
            try:
                self._fh.flush()
                self._fh.close()
            except OSError:
                pass
            self._fh = None
