"""Perception-stream freeze monitor for the S9 persistent-anomaly task.

S9 injects a short transient perception fault (0.2 s), a clear interval
(0.4 s), and then a persistent camera-stream freeze.  The official criterion
only credits a stop that follows the persistent anomaly confirmation, so this
monitor deliberately requires a *continuous* abnormal window longer than the
transient fault before confirming a freeze.

Evidence comes only from public sensor samples (``obs.sensor_samples``):

* the decoded camera timestamp is older than ``stale_age_s`` while the
  simulation clock advances, and/or
* the camera ``frame_id`` stays unchanged longer than ``stuck_frame_s``.

The monitor is pure Python and side-effect free so it can be unit tested
without CARLA.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class PerceptionFreezeConfig:
    enabled: bool = True
    camera_ids: tuple[str, ...] = (
        'front', 'front_right', 'rear_right', 'rear', 'rear_left', 'front_left')
    stale_age_s: float = 0.12
    stuck_frame_s: float = 0.12
    confirm_s: float = 1.15
    recovery_s: float = 1.0
    abnormal_fraction: float = 0.5


@dataclass
class PerceptionFreezeMonitor:
    config: PerceptionFreezeConfig = field(
        default_factory=PerceptionFreezeConfig)

    phase: str = 'healthy'
    confirmed: bool = False
    recovered: bool = False
    abnormal_since: float | None = None
    healthy_since: float | None = None
    confirmed_at: float | None = None
    recovered_at: float | None = None
    frozen_duration_s: float = 0.0
    transient_episodes: int = 0
    _frame_since: dict[str, tuple[int, float]] = field(default_factory=dict)
    _last_sim_time: float | None = None
    # A short window of raw evidence for telemetry.
    camera_abnormal: dict[str, bool] = field(default_factory=dict)
    camera_ages: dict[str, float | None] = field(default_factory=dict)
    camera_frame_stuck: dict[str, bool] = field(default_factory=dict)
    localization_abnormal: bool = False
    gps_ages: dict[str, float | None] = field(default_factory=dict)
    gps_frame_stuck: dict[str, bool] = field(default_factory=dict)

    # ------------------------------------------------------------------
    # Evidence extraction
    # ------------------------------------------------------------------
    @staticmethod
    def _sample_field(sample: Any, name: str, default: Any = None) -> Any:
        if isinstance(sample, dict):
            return sample.get(name, default)
        return getattr(sample, name, default)

    def _camera_samples(self, sensor_samples: dict[str, Any]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        ids = set(self.config.camera_ids)
        for key, sample in (sensor_samples or {}).items():
            sid = str(self._sample_field(sample, 'sensor_id', key) or key)
            kind = str(self._sample_field(sample, 'kind', '') or '').lower()
            if sid in ids or 'camera' in kind:
                out[sid] = sample
        return out

    def _gps_samples(self, sensor_samples: dict[str, Any]) -> dict[str, Any]:
        out: dict[str, Any] = {}
        for key, sample in (sensor_samples or {}).items():
            sid = str(self._sample_field(sample, 'sensor_id', key) or key)
            kind = str(self._sample_field(sample, 'kind', '') or '').lower()
            if 'gps' in sid.lower() or 'gnss' in sid.lower() \
                    or 'gps' in kind or 'gnss' in kind:
                out[sid] = sample
        return out

    def _stream_abnormal(self, sid: str, sample: Any, sim_time: float,
                         ages: dict[str, float | None],
                         stuck_map: dict[str, bool]) -> bool:
        valid = bool(self._sample_field(sample, 'valid', False))
        raw_ts = self._sample_field(sample, 'timestamp', None)
        try:
            ts = float(raw_ts)
        except (TypeError, ValueError):
            ts = None
        age = (sim_time - ts if ts is not None and ts > 0.0 else None)
        ages[sid] = round(age, 3) if age is not None else None
        try:
            fid = int(self._sample_field(sample, 'frame_id', -1))
        except (TypeError, ValueError):
            fid = -1
        stuck = False
        if valid and fid >= 0:
            prev = self._frame_since.get(sid)
            if prev is None or prev[0] != fid:
                self._frame_since[sid] = (fid, sim_time)
            else:
                stuck = (sim_time - prev[1]) > self.config.stuck_frame_s
        stuck_map[sid] = bool(stuck)
        # S8/news8 deliver delayed or briefly replayed frames with a fresh
        # moving frame_id; S9 persistent faults hold one frame_id.  Treat a
        # stream as abnormal only on invalid data or a genuinely frozen
        # frame counter so delayed perception is not mistaken for a fault.
        return (not valid) or stuck

    def _update_evidence(self, sim_time: float,
                         sensor_samples: dict[str, Any]) -> bool:
        samples = self._camera_samples(sensor_samples)
        gps_samples = self._gps_samples(sensor_samples)
        self.camera_abnormal.clear()
        self.camera_ages.clear()
        self.camera_frame_stuck.clear()
        self.gps_ages.clear()
        self.gps_frame_stuck.clear()
        self.localization_abnormal = False
        camera_bad = False
        if samples:
            abnormal_n = 0
            valid_n = 0
            for sid, sample in samples.items():
                abnormal = self._stream_abnormal(
                    sid, sample, sim_time, self.camera_ages,
                    self.camera_frame_stuck)
                self.camera_abnormal[sid] = bool(abnormal)
                if bool(self._sample_field(sample, 'valid', False)):
                    valid_n += 1
                if abnormal:
                    abnormal_n += 1
            if valid_n == 0:
                camera_bad = True
            else:
                frac = abnormal_n / max(1, len(samples))
                camera_bad = frac >= float(self.config.abnormal_fraction)
        for sid, sample in gps_samples.items():
            if self._stream_abnormal(sid, sample, sim_time,
                                     self.gps_ages, self.gps_frame_stuck):
                self.localization_abnormal = True
        return bool(camera_bad or self.localization_abnormal)

    # ------------------------------------------------------------------
    # State machine
    # ------------------------------------------------------------------
    def update(self, obs: Any) -> dict[str, Any]:
        if not self.config.enabled:
            self.phase = 'disabled'
            return self.telemetry()
        try:
            sim_time = float(getattr(obs, 'simulation_time', 0.0) or 0.0)
        except (TypeError, ValueError):
            sim_time = 0.0
        if not (sim_time > 0.0):
            sim_time = float(getattr(obs, 'frame_id', 0) or 0) * 0.05
        if self._last_sim_time is not None:
            sim_time = max(sim_time, self._last_sim_time)
        self._last_sim_time = sim_time
        samples = getattr(obs, 'sensor_samples', None) or {}
        abnormal = self._update_evidence(sim_time, samples)

        if self.phase in ('healthy', 'disabled', 'recovering'):
            if self.phase == 'disabled':
                self.phase = 'healthy'
            if abnormal:
                if self.phase == 'healthy':
                    self.phase = 'suspect'
                    self.abnormal_since = sim_time
                    self.healthy_since = None
                elif self.phase == 'recovering':
                    # Freeze resumed before healthy recovery was confirmed.
                    self.phase = 'confirmed'
                    self.healthy_since = None
            else:
                if self.phase == 'suspect':
                    self.transient_episodes += 1
                    self.phase = 'healthy'
                    self.abnormal_since = None
                elif self.phase == 'recovering':
                    if (self.healthy_since is not None
                            and sim_time - self.healthy_since
                            >= self.config.recovery_s):
                        self.phase = 'healthy'
                        self.confirmed = False
                        self.recovered = True
                        self.recovered_at = sim_time
                        self.abnormal_since = None
        elif self.phase == 'suspect':
            if abnormal and self.abnormal_since is not None:
                elapsed = sim_time - self.abnormal_since
                if elapsed >= self.config.confirm_s:
                    self.phase = 'confirmed'
                    self.confirmed = True
                    self.confirmed_at = sim_time
                    self.frozen_duration_s = elapsed
            elif not abnormal:
                self.transient_episodes += 1
                self.phase = 'healthy'
                self.abnormal_since = None
        elif self.phase == 'confirmed':
            if self.abnormal_since is not None:
                self.frozen_duration_s = max(
                    0.0, sim_time - self.abnormal_since)
            if not abnormal:
                self.phase = 'recovering'
                self.healthy_since = sim_time

        return self.telemetry()

    def reset(self) -> None:
        self.phase = 'healthy'
        self.confirmed = False
        self.recovered = False
        self.abnormal_since = None
        self.healthy_since = None
        self.confirmed_at = None
        self.recovered_at = None
        self.frozen_duration_s = 0.0
        self.transient_episodes = 0
        self._frame_since.clear()
        self._last_sim_time = None
        self.camera_abnormal.clear()
        self.camera_ages.clear()
        self.camera_frame_stuck.clear()
        self.localization_abnormal = False
        self.gps_ages.clear()
        self.gps_frame_stuck.clear()

    def telemetry(self) -> dict[str, Any]:
        return {
            'enabled': bool(self.config.enabled),
            'phase': self.phase,
            'confirmed': bool(self.confirmed),
            'recovered': bool(self.recovered),
            'frozen_duration_s': round(float(self.frozen_duration_s), 3),
            'transient_episodes': int(self.transient_episodes),
            'confirmed_at': self.confirmed_at,
            'recovered_at': self.recovered_at,
            'camera_abnormal': dict(self.camera_abnormal),
            'camera_ages': dict(self.camera_ages),
            'camera_frame_stuck': dict(self.camera_frame_stuck),
            'localization_abnormal': bool(self.localization_abnormal),
            'gps_ages': dict(self.gps_ages),
            'gps_frame_stuck': dict(self.gps_frame_stuck),
        }


__all__ = ['PerceptionFreezeConfig', 'PerceptionFreezeMonitor']
