"""Tests for S4 gate, LiDAR confirmation/route consistency and retry."""

import json
import os
import tempfile
import unittest
from types import SimpleNamespace

import numpy as np

from ivfc_agent.route import RouteTracker
from ivfc_agent.runtime import DrivingAgent
from ivfc_agent.s4_evidence import S4ClosureDetector, S4EvidenceConfig


def _straight_route(length=100.0, y=0.0):
    world = [{'x': float(x), 'y': float(y), 'yaw': 0.0,
              'command': 'LANEFOLLOW'}
             for x in np.arange(0.0, length + 1.0, 5.0)]
    return RouteTracker({'routes': {'dense': {'world': world}}})


def _lidar_barrier(row_x=25.0):
    rng = np.random.default_rng(3)
    ground = np.column_stack([
        rng.uniform(2.5, 60.0, 600), rng.uniform(-8.0, 8.0, 600),
        np.full(600, -1.5)])
    row = np.column_stack([
        rng.normal(row_x, 0.15, 90), rng.uniform(-4.5, 4.5, 90),
        rng.uniform(-0.8, -0.5, 90)])
    return np.vstack([ground, row]).astype(np.float32)


def _lidar_ground_only():
    rng = np.random.default_rng(4)
    return np.column_stack([
        rng.uniform(2.5, 60.0, 600), rng.uniform(-8.0, 8.0, 600),
        np.full(600, -1.5)]).astype(np.float32)


class TestS4RuntimeFixes(unittest.TestCase):
    def _gate(self, task_id='', case_id='', task_type='', town=''):
        agent = object.__new__(DrivingAgent)
        agent.task_id = task_id
        agent.case_id = case_id
        agent._task_type = task_type
        agent._map_town = town
        return agent._s4_gate()

    def test_task_gate_boundary_token_and_passive_town03(self):
        self.assertTrue(DrivingAgent._has_s4_boundary_token('S4-0106-navigation'))
        self.assertTrue(DrivingAgent._has_s4_boundary_token('case_s4_x'))
        self.assertFalse(DrivingAgent._has_s4_boundary_token('xs4-0106'))
        self.assertFalse(DrivingAgent._has_s4_boundary_token('s4foo'))
        g = self._gate(task_id='S4-0106-navigation')
        self.assertTrue(g['enabled'])
        self.assertTrue(g['traffic'])
        g = self._gate(task_id='private_task_52', case_id='hash',
                       task_type='navigate_to_destination', town='Town03')
        self.assertTrue(g['passive'])
        self.assertTrue(g['enabled'])
        self.assertTrue(g['traffic'])
        # Other explicitly-tagged scenes must never enable S4 passively.
        g = self._gate(task_id='S7-0057-navigation',
                       task_type='navigate_to_destination', town='Town03')
        self.assertFalse(g['enabled'])
        g = self._gate(task_id='S1-0032-navigation',
                       task_type='navigate_to_destination', town='Town03')
        self.assertFalse(g['enabled'])
        g = self._gate(task_id='xs4-0106',
                       task_type='navigate_to_destination', town='')
        self.assertFalse(g['enabled'])

    def test_s4_hard_safety_precedence_helper(self):
        self.assertTrue(DrivingAgent._s4_hard_safety_active(
            {'safety_layer': {'applied': True, 'reason': 'ttc_brake'}}))
        self.assertTrue(DrivingAgent._s4_hard_safety_active(
            {'safety_layer': {'applied': True, 'reason': 'emergency_brake'}}))
        self.assertFalse(DrivingAgent._s4_hard_safety_active(
            {'safety_layer': {'applied': True, 'reason': 'front_corridor'}}))
        self.assertFalse(DrivingAgent._s4_hard_safety_active(
            {'safety_layer': {'applied': False, 'reason': 'ttc_brake'}}))
        self.assertTrue(DrivingAgent._s4_hard_safety_active(
            {'safety_layer': {'applied': False, 'reason': 'already_braking',
                              'reasons': ['already_braking', 'ttc_brake']}}))
        self.assertFalse(DrivingAgent._s4_hard_safety_active(
            {'safety_layer': {'applied': False, 'reason': 'already_braking',
                              'reasons': ['already_braking']}}))

    def test_detect_map_town_from_header_date(self):
        self.assertEqual(
            DrivingAgent._detect_map_town(
                '<OpenDRIVE><header date="2020-07-31T16:15:37"/></OpenDRIVE>'),
            'Town03')
        self.assertEqual(
            DrivingAgent._detect_map_town(
                '<OpenDRIVE><header date="2020-07-29T12:17:19"/></OpenDRIVE>'),
            '')

    def test_lidar_streak_confirmation_median_and_reset(self):
        agent = object.__new__(DrivingAgent)
        agent._s4_detector = S4ClosureDetector(S4EvidenceConfig())
        agent.route = _straight_route()
        agent._s4_lidar_streak = []
        obs = SimpleNamespace(cameras={})
        ego = SimpleNamespace(x=5.0, y=0.0, yaw=0.0, route_s=5.0)
        self.assertIsNone(agent._detect_s4_closure(
            obs, ego, _lidar_barrier(24.0)))
        self.assertEqual(agent._s4_detector.last_telemetry.get('lidar_streak'), 1)
        self.assertIsNone(agent._detect_s4_closure(
            obs, ego, _lidar_barrier(26.0)))
        self.assertEqual(agent._s4_detector.last_telemetry.get('lidar_streak'), 2)
        closure = agent._detect_s4_closure(
            obs, ego, _lidar_barrier(25.0))
        self.assertIsNotNone(closure)
        self.assertAlmostEqual(closure[0], 34.0, delta=0.5)
        self.assertAlmostEqual(closure[1], 0.0, delta=0.5)
        self.assertAlmostEqual(
            agent._s4_detector.last_telemetry.get('lidar_row_x'), 25.0,
            delta=0.5)
        # A missing frame resets the consecutive streak.
        self.assertIsNone(agent._detect_s4_closure(
            obs, ego, _lidar_ground_only()))
        self.assertEqual(agent._s4_detector.last_telemetry.get('lidar_streak'), 0)
        self.assertEqual(agent._s4_lidar_streak, [])

    def test_lidar_candidate_off_route_never_confirms(self):
        agent = object.__new__(DrivingAgent)
        agent._s4_detector = S4ClosureDetector(S4EvidenceConfig())
        agent.route = _straight_route()
        agent._s4_lidar_streak = []
        obs = SimpleNamespace(cameras={})
        ego = SimpleNamespace(x=5.0, y=5.0, yaw=0.0, route_s=5.0)
        for _ in range(4):
            self.assertIsNone(agent._detect_s4_closure(
                obs, ego, _lidar_barrier(25.0)))
            self.assertEqual(agent._s4_lidar_streak, [])

    def test_replan_failure_clears_closure_and_retries_after_cooldown(self):
        from test_runtime_fake import _reset_request, _step_request

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = {
            'IVFC_BACKEND': 'rule',
            'IVFC_LOG_DIR': tmp.name,
            'IVFC_WARMUP_STEPS': '0',
            'IVFC_MODEL_PERIOD_STEPS': '1',
            'IVFC_PRINT_EVERY_N': '1000',
        }
        old = {k: os.environ.get(k) for k in env}
        os.environ.update(env)
        for k, v in old.items():
            if v is None:
                self.addCleanup(os.environ.pop, k, None)
            else:
                self.addCleanup(os.environ.__setitem__, k, v)

        req = _reset_request('s4-retry-episode')
        req['task'] = {'task_id': 'S4-test',
                       'type': 'navigate_to_destination',
                       'instruction': 'follow the route'}
        agent = DrivingAgent()
        agent.reset(req)
        self.assertTrue(agent._s4_gate()['enabled'])

        def raw_lidar_barrier():
            rng = np.random.default_rng(5)
            ground = np.column_stack([
                rng.uniform(2.5, 60.0, 300), rng.uniform(-8.0, 8.0, 300),
                np.full(300, -2.53)])
            row = np.column_stack([
                rng.normal(25.0, 0.15, 90), rng.uniform(-4.5, 4.5, 90),
                rng.uniform(-1.9, -1.3, 90)])
            return np.vstack([ground, row]).astype(np.float32)

        def step(frame):
            r = _step_request(frame)
            r['task'] = {'task_id': 'S4-test',
                         'type': 'navigate_to_destination'}
            r['sensors']['lidar']['data'] = raw_lidar_barrier()
            agent.run_step(r)

        def fail_count():
            path = os.path.join(tmp.name, 'agent_events.jsonl')
            with open(path, encoding='utf-8') as fh:
                rows = [json.loads(line) for line in fh]
            return sum(1 for row in rows
                       if row.get('source') == 's4_router'
                       and row.get('decision') == 's4_replan_failed'), rows

        # Three LiDAR frames confirm the closure; map has no road graph so
        # branch_point/replan fails and must release the latch with cooldown.
        for frame in range(1, 4):
            step(frame)
        self.assertIsNone(agent._s4_closure_xy)
        self.assertEqual(agent._s4_retry_cooldown, 100)
        self.assertEqual(agent._s4_lidar_streak, [])
        count, rows = fail_count()
        self.assertEqual(count, 1)
        resets = [row for row in rows if row.get('type') == 'reset']
        self.assertTrue(resets[0]['_case_s4'])
        self.assertEqual(resets[0]['s4_gate']['task_id'], 'S4-test')

        # Inside the cooldown detection stays gated.
        for frame in range(4, 7):
            step(frame)
        count, _ = fail_count()
        self.assertEqual(count, 1)
        self.assertEqual(agent._s4_retry_cooldown, 97)

        # After cooldown expires three fresh frames retry and log again.
        agent._s4_retry_cooldown = 0
        for frame in range(7, 10):
            step(frame)
        count, _ = fail_count()
        self.assertEqual(count, 2)
        self.assertIsNone(agent._s4_closure_xy)
        self.assertEqual(agent._s4_retry_cooldown, 100)
        agent.close()


if __name__ == '__main__':
    unittest.main()
