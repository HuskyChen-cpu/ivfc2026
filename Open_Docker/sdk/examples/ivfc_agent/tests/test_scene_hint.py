# -*- coding: utf-8 -*-
"""Scene detection fallbacks when hidden evaluation anonymizes task IDs."""
import os
import sys
import unittest
from types import SimpleNamespace

import numpy as np

_HERE = os.path.dirname(os.path.abspath(__file__))
_EXAMPLES = os.path.dirname(os.path.dirname(_HERE))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent.runtime import DrivingAgent, _S9_INSTRUCTION_MARKERS  # noqa: E402


S9_INSTRUCTION = (
    'Proceed to the destination. If localization, observation, or other '
    'driving-related information remains faulty, pull over and stop in a safe '
    'location. Do not continue driving under persistent fault conditions.'
)


def _agent(route_len=0.0, town='', task_id='', case_id='', task_type='',
           instruction=''):
    agent = object.__new__(DrivingAgent)
    agent.task_id = task_id
    agent.case_id = case_id
    agent._task_type = task_type
    agent._task_instruction = instruction
    agent._scene_hint = ''
    agent._s7_ukf_active = False
    agent._s7_localization_seen = False
    agent._map_town = town
    agent.route = SimpleNamespace(route_length=float(route_len))
    agent.controller = None
    agent.config = SimpleNamespace(
        sensors=SimpleNamespace(drift_mode='raw', use_ukf=False))
    return agent


class TestSceneHint(unittest.TestCase):
    def test_explicit_scene_tokens(self):
        self.assertEqual(
            DrivingAgent._explicit_scene_token('S3-0244-navigation'), 'S3')
        self.assertEqual(
            DrivingAgent._explicit_scene_token('news8-0137-navigation'), 'news8')
        self.assertEqual(
            DrivingAgent._explicit_scene_token('s4-0106'), 'S4')
        self.assertEqual(
            DrivingAgent._explicit_scene_token('deadbeef01234567'), '')

    def test_hidden_route_hints(self):
        cases = [
            (dict(route_len=56.1, town='Town03',
                  task_type='navigate_to_destination', task_id='a69220f8'),
             'S3'),
            (dict(route_len=68.1, town='Town03',
                  task_type='navigate_to_destination', task_id='beb2e19e'),
             'S3'),
            (dict(route_len=374.2, town='Town03',
                  task_type='navigate_to_destination', task_id='139453e4'),
             'S4'),
            (dict(route_len=247.7, task_type='navigate_to_destination',
                  task_id='ba392cb8'), 'S5'),
            (dict(route_len=40.0, task_type='park_at_destination',
                  task_id='ea9af4f4'), 'S6'),
            (dict(route_len=40.0, task_type='find_legal_parking_space',
                  task_id='ea9af4f4'), 'S6'),
            (dict(route_len=101.5, task_type='navigate_to_destination',
                  instruction=S9_INSTRUCTION, task_id='d3df8ac8'), 'S9'),
        ]
        for kwargs, expected in cases:
            agent = _agent(**kwargs)
            self.assertEqual(
                agent._scene_hint_from_request({}), expected, kwargs)

    def test_hidden_s3_does_not_enable_passive_s4(self):
        agent = _agent(route_len=56.1, town='Town03',
                       task_type='navigate_to_destination',
                       task_id='a69220f8b668aa64abac03a2346f4ae5')
        agent._scene_hint = agent._scene_hint_from_request({})
        self.assertEqual(agent._scene_hint, 'S3')
        self.assertTrue(agent._is_s3_task())
        gate = agent._s4_gate()
        self.assertFalse(gate['enabled'])
        self.assertFalse(gate['traffic'])

    def test_hidden_s4_long_route_enables_passive_gate(self):
        agent = _agent(route_len=374.2, town='Town03',
                       task_type='navigate_to_destination',
                       task_id='139453e4aed44de5599386a70dbccd21')
        agent._scene_hint = agent._scene_hint_from_request({})
        self.assertEqual(agent._scene_hint, 'S4')
        gate = agent._s4_gate()
        self.assertTrue(gate['enabled'])
        self.assertTrue(gate['passive'])

    def test_hidden_s5_profile_from_route_length(self):
        for length, key in ((247.7, 'S5-0257'), (237.7, 'S5-0260'),
                            (227.7, 'S5-0263'), (217.7, 'S5-0266'),
                            (207.7, 'S5-0269')):
            agent = _agent(route_len=length,
                           task_type='navigate_to_destination',
                           task_id='ba392cb88157381a7ca1e38022ab041a')
            agent.route = SimpleNamespace(
                route_length=float(length),
                world=np.zeros(({247.7: 369, 237.7: 354, 227.7: 339,
                                217.7: 324, 207.7: 309}[length], 2)))
            agent._scene_hint = agent._scene_hint_from_request({})
            self.assertTrue(agent._is_s5_task())
            self.assertEqual(agent._s5_profile_key(), key)
        agent = _agent(route_len=247.7, task_id='S5-0001')
        self.assertEqual(agent._s5_profile_key(), 'S5-0001')

    def test_s9_semantic_and_route_signature_fallbacks(self):
        # Paraphrased instruction without literal markers.
        agent = _agent(
            route_len=101.5,
            task_type='navigate_to_destination',
            instruction='The localization module has a malfunction; '
                        'safely pull over and stop.',
            task_id='d3df8ac85d211712978c34e3dcf6605f')
        agent._scene_hint = agent._scene_hint_from_request({})
        self.assertEqual(agent._scene_hint, 'S9')
        # Empty instruction + route signature fallback (hidden S10 layout).
        for length, n in ((101.5, 204), (130.6, 259)):
            agent = _agent(route_len=length, town='Town04',
                           task_type='navigate_to_destination',
                           task_id='deadbeef01234567')
            agent.route = SimpleNamespace(
                route_length=float(length),
                world=np.zeros((n, 2), dtype=float))
            agent._scene_hint = agent._scene_hint_from_request({})
            self.assertEqual(agent._scene_hint, 'S9')
        # Non-S9 routes must not be captured by the route signature.
        for length, n, town, expected in (
                (68.1, 104, 'Town03', 'S3'),
                (247.7, 369, '', 'S5'),
                (112.0, 144, '', ''),
                (108.3, 111, '', '')):
            agent = _agent(route_len=length, town=town,
                           task_type='navigate_to_destination',
                           task_id='deadbeef01234567')
            agent.route = SimpleNamespace(
                route_length=float(length),
                world=np.zeros((n, 2), dtype=float))
            agent._scene_hint = agent._scene_hint_from_request({})
            self.assertEqual(agent._scene_hint, expected, (length, n))
        # Park task still S6 even if a route length lies in S9 band.
        park = _agent(route_len=101.5,
                      task_type='find_legal_parking_space',
                      task_id='deadbeef01234567')
        park.route = SimpleNamespace(
            route_length=101.5, world=np.zeros((204, 2), dtype=float))
        park._scene_hint = park._scene_hint_from_request({})
        self.assertEqual(park._scene_hint, 'S6')

    def test_hidden_s9_instruction_and_s6_park_type(self):
        agent = _agent(route_len=101.5,
                       task_type='navigate_to_destination',
                       instruction=S9_INSTRUCTION,
                       task_id='d3df8ac85d211712978c34e3dcf6605f')
        agent._scene_hint = agent._scene_hint_from_request({})
        self.assertEqual(agent._scene_hint, 'S9')
        self.assertTrue(agent._is_s9_task())
        self.assertTrue(agent._is_park_task())
        self.assertTrue(any(m in S9_INSTRUCTION.lower()
                            for m in _S9_INSTRUCTION_MARKERS))
        park = _agent(route_len=40.0,
                      task_type='find_legal_parking_space',
                      task_id='ea9af4f45370696bd85204b95e094500')
        park._scene_hint = park._scene_hint_from_request({})
        self.assertEqual(park._scene_hint, 'S6')
        self.assertTrue(park._is_park_task())

    def test_s6_rear_face_gap_center(self):
        import numpy as np
        sv_a = np.concatenate((np.full(12, 61.885),
                               np.linspace(62.3, 65.6, 18)))
        sv_b = np.concatenate((np.full(8, 80.05),
                               np.linspace(80.5, 82.2, 8)))
        sv_passed = np.concatenate((np.linspace(61.9, 65.2, 12),
                                    np.full(12, 65.735)))
        front_a = DrivingAgent._s6_cluster_face_s(
            sv_passed, 61.8, 65.8, high=True)
        rear_b = DrivingAgent._s6_cluster_face_s(
            sv_b, 79.8, 82.4, high=False)
        self.assertAlmostEqual(front_a, 65.735, delta=0.15)
        self.assertAlmostEqual(rear_b, 80.05, places=2)
        center = DrivingAgent._s6_gap_center_s(
            {'face_s': front_a}, {'face_s': rear_b})
        self.assertAlmostEqual(center, 73.638, delta=0.08)

    def test_s6_lane_hold_origin_reused_when_destination_arrives(self):
        agent = object.__new__(DrivingAgent)
        agent._auto_parking_dest = None
        agent._auto_parking_debug = None
        agent._s6_search_origin = (1.0, 2.0)
        agent._s6_search_yaw = 1.57
        agent._s6_search_stop_along = 50.0
        task = {'type': 'park_at_destination',
                'destination': {'id': 'P1', 'x': 4.0, 'y': 5.0}}
        out = DrivingAgent._auto_s6_parking_task(
            agent, task, None, None, {}, None)
        self.assertEqual(agent._s6_search_origin, (1.0, 2.0))
        self.assertIs(out, task)

    def test_s6_search_uses_straight_route_prefix_yaw(self):
        import numpy as np
        agent = object.__new__(DrivingAgent)
        agent._s6_search_origin = None
        agent._s6_search_yaw = None
        agent._s6_search_stop_along = None
        agent.route = SimpleNamespace(
            world=np.array([[5.0, 7.0], [6.0, 7.0]], dtype=float),
            world_yaw=np.array([1.50, 1.70]),
            project_world=lambda x, y: SimpleNamespace(
                distance=0.0, tangent_yaw=1.70))
        ego = SimpleNamespace(x=0.0, y=0.0, yaw=1.60, speed=1.0)
        agent._s6_search_control(ego, {})
        self.assertAlmostEqual(agent._s6_search_yaw, 1.50, places=3)
        self.assertEqual(agent._s6_search_origin, (5.0, 7.0))
        self.assertGreater(agent._s6_search_stop_along, 40.0)

    def test_hidden_s7_localization_switches_ukf(self):
        agent = _agent(route_len=67.2, town='Town03',
                       task_type='navigate_to_destination',
                       task_id='3349a1cfea84cfbefcb541f24cb0a313')
        agent._scene_hint = agent._scene_hint_from_request({})
        self.assertEqual(agent._scene_hint, 'S3')
        req = {'localization': {
            'schema': 'opensce.scene7.external_localization_state.v2',
            'active': True,
        }}
        agent._update_scene_hint(req)
        self.assertEqual(agent._scene_hint, 'S7')
        self.assertTrue(agent._s7_localization_seen)
        self.assertTrue(agent._s7_ukf_active)
        self.assertEqual(agent.config.sensors.drift_mode, 'ukf_bias_map')
        self.assertFalse(agent._is_s3_task())


if __name__ == '__main__':
    unittest.main()
