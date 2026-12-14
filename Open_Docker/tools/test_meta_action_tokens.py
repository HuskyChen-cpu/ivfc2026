# -*- coding: utf-8 -*-
"""meta_action_tokens 的纯合成单测（不跑仿真、不连工作站）。"""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))

import meta_action_tokens as ma  # noqa: E402


def straight_traj(increments: list[float],
                  lateral_increments: list[float] | None = None) -> list[list[float]]:
    """从 t=0 原点按 6 个 0.5s 步的增量生成 6x2 ego 系轨迹。"""
    lateral_increments = lateral_increments or [0.0] * 6
    points = []
    x = y = 0.0
    for dx, dy in zip(increments, lateral_increments):
        x += dx
        y += dy
        points.append([x, y])
    return points


CONSTANT = straight_traj([2.25] * 6)                       # 4.5 m/s 匀速直线
CONSTANT_STEER = straight_traj([2.25] * 6, [0.3] * 6)      # 持续向右
RIGHT_AT_2S = straight_traj([2.25] * 6, [0.0, 0.0, 0.3, 0.3, 0.0, 0.0])
LEFT_AT_2S = straight_traj([2.25] * 6, [0.0, 0.0, -0.3, -0.3, 0.0, 0.0])
ACCEL_CONST_SLOW = straight_traj([2.25, 2.25, 2.25, 2.25, 1.0, 1.0])
STOPPED = straight_traj([0.0] * 6)


class MetaActionTokensTest(unittest.TestCase):
    def test_constant_straight_keeps_speed_reference(self) -> None:
        # traj 4.5 m/s，当前速度也是 4.5 → 三个槽位都匀速直行
        self.assertEqual(
            ma.decision_token(CONSTANT, 4.5, {}),
            'constant+straight, constant+straight, constant+straight',
        )

    def test_current_speed_is_reference_for_now_slot_only(self) -> None:
        # now 槽位相对当前车速加速；后两槽位按前一个窗口速度比较，保持匀速
        token = ma.decision_token(CONSTANT, 1.0, {})
        self.assertEqual(token, 'accelerate+straight, constant+straight, constant+straight')

    def test_three_slots_can_differ(self) -> None:
        # 4.5 / 4.5 / 2.0 m/s：相对 2.5 起速 → accelerate, constant, slow
        token = ma.decision_token(ACCEL_CONST_SLOW, 2.5, {})
        self.assertEqual(token, 'accelerate+straight, constant+straight, slow+straight')

    def test_stop_when_forward_speed_is_zero(self) -> None:
        self.assertEqual(ma.decision_token(STOPPED, 0.0, {}),
                         'stop+straight, stop+straight, stop+straight')

    def test_lateral_sign_convention_and_slot_position(self) -> None:
        # lateral 正号 = CARLA +y = 右
        self.assertEqual(
            ma.decision_token(CONSTANT_STEER, 4.5, {}),
            'constant+right, constant+right, constant+right',
        )
        # 只有第 2s 窗口转弯，三段必须不同
        self.assertEqual(
            ma.decision_token(RIGHT_AT_2S, 4.5, {}),
            'constant+straight, constant+right, constant+straight',
        )
        self.assertEqual(
            ma.decision_token(LEFT_AT_2S, 4.5, {}),
            'constant+straight, constant+left, constant+straight',
        )

    def test_control_to_meta_actions_returns_three_words(self) -> None:
        actions = ma.control_to_meta_actions(RIGHT_AT_2S, 4.5, {})
        self.assertEqual(len(actions), 3)
        self.assertIsInstance(actions, tuple)
        self.assertEqual(ma.SLOT_SEPARATOR.join(actions),
                         ma.decision_token(RIGHT_AT_2S, 4.5, {}))

    def test_configurable_thresholds(self) -> None:
        cfg = ma.MetaActionConfig(lateral_min_m=1.0)
        self.assertEqual(ma.decision_token(RIGHT_AT_2S, 4.5, {}, cfg),
                         'constant+straight, constant+straight, constant+straight')
        # 提高纵向阈值后原本的加速变成匀速
        cfg = ma.MetaActionConfig(accel_abs=10.0)
        self.assertEqual(ma.decision_token(CONSTANT, 1.0, {}, cfg),
                         'constant+straight, constant+straight, constant+straight')

    def test_control_fallback_for_invalid_traj(self) -> None:
        control = {'throttle': 0.9, 'brake': 0.0, 'steer': 0.5}
        self.assertEqual(ma.decision_token([[0.0, 0.0]] * 5, 3.0, control),
                         'accelerate+right, accelerate+right, accelerate+right')
        control = {'throttle': 0.0, 'brake': 0.9, 'steer': -0.5}
        self.assertEqual(ma.decision_token(None, 3.0, control),
                         'stop+left, stop+left, stop+left')

    def test_vocab_matches_official_word_space(self) -> None:
        vocab = ma.meta_action_vocab()
        self.assertEqual(len(vocab), 4 * 3 * 4 * 3 * 4 * 3)
        self.assertEqual(len(set(vocab.values())), len(vocab))
        for token in vocab:
            parts = token.split(', ')
            self.assertEqual(len(parts), 3)  # parse_decision_sequence 的三槽位
            for part in parts:
                lon, lat = part.split(ma.ACTION_SEPARATOR)
                self.assertIn(lon, ma.LONGITUDINAL_ACTIONS)
                self.assertIn(lat, ma.LATERAL_ACTIONS)
        # 实际输出必须落在词表内
        for traj, speed in ((CONSTANT, 4.5), (RIGHT_AT_2S, 4.5),
                            (ACCEL_CONST_SLOW, 2.5), (STOPPED, 0.0)):
            self.assertIn(ma.decision_token(traj, speed, {}), vocab)

    def test_write_decision_vocab(self) -> None:
        import json
        import tempfile

        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'nested' / 'decision_vocab.json'
            self.assertEqual(ma.write_decision_vocab(str(path), ma.meta_action_vocab()),
                             1728)
            data = json.loads(path.read_text(encoding='utf-8'))
            self.assertEqual(data, ma.meta_action_vocab())


if __name__ == '__main__':
    unittest.main()
