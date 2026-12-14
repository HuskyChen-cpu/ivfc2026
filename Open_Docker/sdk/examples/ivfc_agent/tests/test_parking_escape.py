# -*- coding: utf-8 -*-
"""官方停车脱困 / force_move 回补件单测（opt-in，默认关闭）。"""
import os
import sys
import unittest

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EXAMPLES = os.path.dirname(os.path.dirname(_HERE))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent.parking_escape import ParkingEscape  # noqa: E402


class TestParkingEscape(unittest.TestCase):
    def test_deadlock_detected_after_window(self):
        esc = ParkingEscape()
        detected = False
        # runtime 每帧调用；快照每 200 帧记录一次，窗口 1500 帧在第 1500 帧满足。
        for step in range(0, 1601):
            detected = esc.update((0.0, 0.0), 0.0, step)
            if detected:
                break
        self.assertTrue(detected)
        self.assertEqual(step, 1500)

    def test_movement_prevents_deadlock(self):
        esc = ParkingEscape()
        detected = False
        for step in range(0, 1601):
            detected = esc.update((step * 0.05, 0.0), 0.0, step)
        self.assertFalse(detected)

    def test_phase1_override_and_exit(self):
        esc = ParkingEscape()
        esc.activate((0.0, 0.0), 0.0)
        control = {'throttle': 0.1, 'brake': False, 'steer': 0.0,
                   'reverse': False, 'hand_brake': False}
        overridden = esc.override(control, (1.0, 0.0), 0.0)
        self.assertAlmostEqual(overridden['steer'], -0.65)
        self.assertAlmostEqual(overridden['throttle'], 0.45)
        self.assertFalse(overridden['brake'])
        # 位移 >6 m：结束脱困并进入冷却，控制交还给模型
        after = esc.override(control, (7.0, 0.0), 0.0)
        self.assertEqual(after, control)
        self.assertFalse(esc.active)
        self.assertEqual(esc.cooldown, 2400)

    def test_heading_exit_and_start_detection(self):
        esc = ParkingEscape()
        esc.activate((0.0, 0.0), 0.0)
        esc.override({'steer': 0.0, 'throttle': 0.0, 'brake': True},
                     (1.0, 0.0), np.deg2rad(30.0))
        self.assertFalse(esc.active)
        parked = ParkingEscape()
        self.assertTrue(parked.check_start(
            (0.0, 0.0), 231, start_parked_guard=True))
        self.assertTrue(parked.start_detected)

    def test_non_parking_start_does_not_disable_force_move(self):
        esc = ParkingEscape()
        self.assertFalse(esc.check_start((0.0, 0.0), 231, start_parked_guard=False))
        self.assertFalse(esc.start_detected)
        esc.stuck_detector = esc.stuck_threshold + 1
        out = esc.update_stuck(0.0, {'throttle': 0.0, 'brake': True})
        self.assertGreaterEqual(out['throttle'], 0.4)
        self.assertFalse(out['brake'])

    def test_force_move_and_parking_start_guard(self):
        esc = ParkingEscape()
        esc.stuck_detector = esc.stuck_threshold + 1
        out = esc.update_stuck(0.0, {'throttle': 0.0, 'brake': True})
        self.assertGreaterEqual(out['throttle'], 0.4)
        self.assertFalse(out['brake'])
        parked = ParkingEscape()
        parked.start_detected = True
        parked.stuck_detector = parked.stuck_threshold + 1
        guarded = parked.update_stuck(0.0, {'throttle': 0.1, 'brake': True})
        self.assertEqual(guarded['throttle'], 0.1)
        self.assertEqual(parked.force_move, 0)


if __name__ == '__main__':
    unittest.main()
