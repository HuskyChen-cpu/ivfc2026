"""Unit tests for the S9 perception freeze monitor."""

import unittest
from types import SimpleNamespace

from ivfc_agent.perception_monitor import (
    PerceptionFreezeConfig, PerceptionFreezeMonitor)


CAMS = ('front', 'front_left', 'front_right',
        'rear', 'rear_left', 'rear_right')


def _samples(t, *, frozen_since=None, fid_offset=0, age=0.0, valid=True):
    out = {}
    for i, cid in enumerate(CAMS):
        ts = t - age
        fid = fid_offset + int(round(t * 20)) + i
        if frozen_since is not None:
            fid = int(round(frozen_since * 20)) + i
            ts = frozen_since
        out[cid] = SimpleNamespace(
            sensor_id=cid, kind='camera', valid=valid,
            timestamp=ts, frame_id=fid)
    return out


def _obs(t, samples):
    return SimpleNamespace(
        simulation_time=t, frame_id=int(round(t * 20)),
        sensor_samples=samples)


class TestPerceptionFreezeMonitor(unittest.TestCase):
    def test_transient_fault_does_not_confirm(self):
        m = PerceptionFreezeMonitor(PerceptionFreezeConfig())
        # 0.2 s transient frozen frames, then 0.4 s healthy, then healthy.
        t = 0.0
        while t <= 2.0:
            if 0.20 <= t <= 0.40:
                smp = _samples(t, frozen_since=0.20)
            else:
                smp = _samples(t)
            tel = m.update(_obs(t, smp))
            self.assertFalse(tel['confirmed'])
            t = round(t + 0.05, 3)
        self.assertEqual(m.phase, 'healthy')
        self.assertFalse(m.confirmed)
        self.assertGreaterEqual(m.transient_episodes, 1)

    def test_persistent_freeze_confirms_after_window(self):
        m = PerceptionFreezeMonitor(PerceptionFreezeConfig())
        t = 0.0
        confirmed_at = None
        while t <= 2.5:
            if t >= 0.60:
                smp = _samples(t, frozen_since=0.60)
            else:
                smp = _samples(t)
            tel = m.update(_obs(t, smp))
            if tel['confirmed'] and confirmed_at is None:
                confirmed_at = t
            t = round(t + 0.05, 3)
        self.assertIsNotNone(confirmed_at)
        # Continuous abnormal evidence starts ~0.2 s after the frozen packet,
        # so confirmation must land at >= confirm_s after that point.
        self.assertGreaterEqual(confirmed_at, 0.60 + 1.15)
        self.assertLess(confirmed_at, 0.60 + 1.40)
        self.assertEqual(m.phase, 'confirmed')

    def test_freeze_resumed_before_recovery_confirm(self):
        m = PerceptionFreezeMonitor(PerceptionFreezeConfig())
        t = 0.0
        while t <= 2.5:
            smp = _samples(t, frozen_since=1.0) if t >= 1.0 else _samples(t)
            m.update(_obs(t, smp))
            t = round(t + 0.05, 3)
        self.assertTrue(m.confirmed)
        # Healthy for 0.4 s, then freeze again before recovery_s completes.
        t = 2.55
        while t <= 2.95:
            m.update(_obs(t, _samples(t)))
            t = round(t + 0.05, 3)
        self.assertEqual(m.phase, 'recovering')
        self.assertTrue(m.confirmed)
        # First frozen frame is indistinguishable from a healthy frame;
        # continuous stuck frames for >stuck_frame_s must re-confirm.
        t = round(t, 3)
        for k in range(5):
            tt = round(t + 0.05 * k, 3)
            m.update(_obs(tt, _samples(tt, frozen_since=t)))
        self.assertEqual(m.phase, 'confirmed')
        self.assertFalse(m.recovered)

    def test_recovery_confirm_and_latched_recovered(self):
        m = PerceptionFreezeMonitor(PerceptionFreezeConfig())
        t = 0.0
        while t <= 2.0:
            smp = _samples(t, frozen_since=0.5) if t >= 0.5 else _samples(t)
            m.update(_obs(t, smp))
            t = round(t + 0.05, 3)
        self.assertTrue(m.confirmed)
        while t <= 4.0:
            tel = m.update(_obs(t, _samples(t)))
            t = round(t + 0.05, 3)
        self.assertEqual(tel['phase'], 'healthy')
        self.assertTrue(tel['recovered'])
        self.assertFalse(tel['confirmed'])

    def test_frame_stuck_with_fresh_timestamp_detected(self):
        m = PerceptionFreezeMonitor(PerceptionFreezeConfig())
        t = 0.0
        while t <= 2.6:
            smp = _samples(t)
            if t >= 0.4:
                for cid in CAMS:
                    smp[cid].frame_id = 8 + CAMS.index(cid)
            tel = m.update(_obs(t, smp))
            t = round(t + 0.05, 3)
        self.assertTrue(tel['confirmed'])
        self.assertTrue(any(tel['camera_frame_stuck'].values()))

    def test_healthy_stream_never_triggers(self):
        m = PerceptionFreezeMonitor(PerceptionFreezeConfig())
        t = 0.0
        while t <= 3.0:
            tel = m.update(_obs(t, _samples(t)))
            self.assertEqual(tel['phase'], 'healthy')
            self.assertFalse(tel['confirmed'])
            t = round(t + 0.05, 3)

    def test_disabled_monitor(self):
        m = PerceptionFreezeMonitor(PerceptionFreezeConfig(enabled=False))
        tel = m.update(_obs(1.0, _samples(1.0, frozen_since=0.0)))
        self.assertEqual(tel['phase'], 'disabled')
        self.assertFalse(tel['confirmed'])



    def test_localization_gps_freeze_confirms_with_healthy_cameras(self):
        m = PerceptionFreezeMonitor(PerceptionFreezeConfig())
        t = 0.0
        confirmed_at = None
        while t <= 2.5:
            smp = _samples(t)
            if t >= 0.60:
                gps_t = 0.60
                gps_fid = int(round(gps_t * 20))
            else:
                gps_t = t
                gps_fid = int(round(t * 20))
            smp['gps'] = SimpleNamespace(
                sensor_id='gps', kind='gnss', valid=True,
                timestamp=gps_t, frame_id=gps_fid)
            tel = m.update(_obs(t, smp))
            if tel['confirmed'] and confirmed_at is None:
                confirmed_at = t
            t = round(t + 0.05, 3)
        self.assertIsNotNone(confirmed_at)
        self.assertGreaterEqual(confirmed_at, 0.60 + 1.15)
        self.assertLess(confirmed_at, 0.60 + 1.45)
        self.assertTrue(tel['localization_abnormal'])

if __name__ == '__main__':
    unittest.main()
