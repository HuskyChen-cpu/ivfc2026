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
        base = {'throttle': 0.0, 'brake': True}
        # 判定帧只记录 stuck_detected；下一帧才开始蠕动（便于逐帧日志对齐）。
        first = esc.update_stuck(0.0, base)
        self.assertEqual(first['throttle'], 0.0)
        self.assertEqual(esc.force_move, esc.creep_duration)
        out = esc.update_stuck(0.0, base)
        self.assertGreaterEqual(out['throttle'], 0.4)
        self.assertFalse(out['brake'])

    def test_force_move_and_parking_start_guard(self):
        esc = ParkingEscape()
        esc.stuck_detector = esc.stuck_threshold + 1
        base = {'throttle': 0.0, 'brake': True}
        esc.update_stuck(0.0, base)  # 判定帧
        out = esc.update_stuck(0.0, base)  # 蠕动首帧
        self.assertGreaterEqual(out['throttle'], 0.4)
        self.assertFalse(out['brake'])
        parked = ParkingEscape()
        parked.start_detected = True
        parked.stuck_detector = parked.stuck_threshold + 1
        guarded = parked.update_stuck(0.0, {'throttle': 0.1, 'brake': True})
        self.assertEqual(guarded['throttle'], 0.1)
        self.assertEqual(parked.force_move, 0)

    def test_stuck_creep_decision_events_and_timing(self):
        esc = ParkingEscape(stuck_threshold=2, creep_duration=3)
        base = {'throttle': 0.0, 'brake': True}
        controls = []
        for _ in range(7):
            controls.append(esc.update_stuck(0.0, base))
        # 第 3 次调用越过阈值：仅判定，不立刻给油
        self.assertEqual(controls[2]['throttle'], 0.0)
        # 第 4~6 次调用实际蠕动 3 帧；第 7 次恢复正常控制
        for out in controls[3:6]:
            self.assertGreaterEqual(out['throttle'], 0.4)
            self.assertFalse(out['brake'])
        self.assertEqual(controls[6]['throttle'], 0.0)
        decisions = [ev['decision'] for ev in esc.events]
        self.assertEqual(decisions, ['stuck_detected', 'creep_start',
                                     'creep_end'])
        start = next(ev for ev in esc.events if ev['decision'] == 'creep_start')
        self.assertEqual(start['frames'], 3)

    def test_creep_throttle_capped_and_detector_reset_after_creep(self):
        esc = ParkingEscape(stuck_threshold=2, creep_duration=2)
        base = {'throttle': 0.75, 'brake': True}
        controls = [esc.update_stuck(0.0, base) for _ in range(6)]
        # 蠕动油门固定 0.4，不跟随模型 0.75 放大
        creep = [c for c in controls if not c.get('brake')]
        self.assertTrue(creep)
        for out in creep:
            self.assertAlmostEqual(out['throttle'], 0.4)
        self.assertEqual(esc.stuck_detector, 0)
        self.assertFalse(esc._stuck_reported)
        # 下一帧不会立刻再次触发
        n_events = len(esc.events)
        out = esc.update_stuck(0.0, base)
        self.assertEqual(len(esc.events), n_events)
        self.assertEqual(out['throttle'], 0.75)

    def test_intentional_stop_suppresses_creep_with_reason(self):
        esc = ParkingEscape(stuck_threshold=2, creep_duration=3)
        base = {'throttle': 0.0, 'brake': 1.0}
        info = {'reason': 'intentional_stop_no_static_obstacle',
                'obstacle_kind': 'unknown', 'throttle': 0.0, 'brake': 1.0}
        for _ in range(4):
            out = esc.update_stuck(0.0, base, allow_creep=False,
                                   block_info=info)
            self.assertEqual(out['throttle'], 0.0)
        decisions = [ev['decision'] for ev in esc.events]
        self.assertIn('stuck_detected', decisions)
        self.assertIn('creep_suppressed', decisions)
        self.assertNotIn('creep_start', decisions)
        detected = next(ev for ev in esc.events
                        if ev['decision'] == 'stuck_detected')
        self.assertFalse(detected['allow_creep'])
        self.assertEqual(detected['reason'],
                         'intentional_stop_no_static_obstacle')
        # 速度恢复后清除卡死状态并记录 stuck_cleared
        esc.update_stuck(1.0, base, allow_creep=False, block_info=info)
        self.assertIn('stuck_cleared', [ev['decision'] for ev in esc.events])


if __name__ == '__main__':
    unittest.main()
