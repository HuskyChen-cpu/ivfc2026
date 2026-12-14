# -*- coding: utf-8 -*-
"""Non-intrusive safety trace writer.

The safety layer is allowed to change the control, but this logger is not.
It writes one compact JSONL record per safety-layer call to
``/output/safety_trace.jsonl`` (or ``IVFC_SAFETY_TRACE_PATH``) so the team can
sync decisions with the simulator clock / review video.

Design rules:
* never raise into the control path;
* never block on I/O (line buffered, no threads);
* if the output directory is not writable, fall back to ``/tmp`` once;
* every record carries ``frame_id`` + ``simulation_time`` + ``wall_time``.
"""
from __future__ import annotations

import json
import os
import sys
import time
from typing import Any


_DEFAULT_PATH = '/output/safety_trace.jsonl'
_FALLBACK_PATH = '/tmp/ivfc_safety_trace.jsonl'
_SCHEMA = 'ivfc_safety_trace_v1'


def _env_bool(name: str, default: bool) -> bool:
    raw = os.environ.get(name)
    if raw is None or not raw.strip():
        return default
    return raw.strip().lower() not in ('0', 'false', 'no', 'off')


class SafetyTraceLogger:
    """Append-only JSONL writer; all failures are swallowed."""

    def __init__(self, path: str | None = None, episode_id: str = '',
                 enabled: bool | None = None):
        self.path = path or os.environ.get('IVFC_SAFETY_TRACE_PATH') or _DEFAULT_PATH
        self.episode_id = str(episode_id or '')
        self.enabled = _env_bool('IVFC_SAFETY_TRACE', True) if enabled is None else bool(enabled)
        self.written = 0
        self.dropped = 0
        self._fh = None
        self._error_logged = False
        if self.enabled:
            self._open()

    # ------------------------------------------------------------------
    # lifecycle
    # ------------------------------------------------------------------
    def _open(self, path: str | None = None) -> bool:
        target = path or self.path
        try:
            parent = os.path.dirname(target) or '.'
            os.makedirs(parent, exist_ok=True)
            self._fh = open(target, 'a', encoding='utf-8', buffering=1)
            self.path = target
            return True
        except Exception as exc:  # noqa: BLE001 - trace must not break control
            self._fh = None
            if not self._error_logged:
                print('[safety_trace] disabled: %s (%s)' % (target, exc),
                      file=sys.stderr, flush=True)
                self._error_logged = True
            if target != _FALLBACK_PATH:
                return self._open(_FALLBACK_PATH)
            self.enabled = False
            return False

    def set_episode(self, episode_id: str) -> None:
        self.episode_id = str(episode_id or '')

    def close(self) -> None:
        if self._fh is not None:
            try:
                self._fh.flush()
                self._fh.close()
            except Exception:
                pass
            self._fh = None

    # ------------------------------------------------------------------
    # writes
    # ------------------------------------------------------------------
    def write(self, record: dict[str, Any]) -> None:
        if not self.enabled or self._fh is None:
            return
        try:
            record.setdefault('schema', _SCHEMA)
            if not record.get('episode_id'):
                record['episode_id'] = self.episode_id
            record.setdefault('wall_time', time.time())
            self._fh.write(json.dumps(record, ensure_ascii=False, default=str) + '\n')
            self.written += 1
        except Exception as exc:  # noqa: BLE001
            self.dropped += 1
            if not self._error_logged:
                print('[safety_trace] write failed: %s' % (exc,),
                      file=sys.stderr, flush=True)
                self._error_logged = True
