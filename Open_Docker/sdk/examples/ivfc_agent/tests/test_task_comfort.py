# -*- coding: utf-8 -*-
"""Per-task comfort overrides in DrivingAgent._configure_task_comfort."""
import os
import sys
import unittest
from types import SimpleNamespace

_HERE = os.path.dirname(os.path.abspath(__file__))
_EXAMPLES = os.path.dirname(os.path.dirname(_HERE))
if _EXAMPLES not in sys.path:
    sys.path.insert(0, _EXAMPLES)

from ivfc_agent.config import ControlSettings  # noqa: E402
from ivfc_agent.runtime import DrivingAgent  # noqa: E402


class TestTaskComfortOverrides(unittest.TestCase):
    def _agent(self):
        agent = object.__new__(DrivingAgent)
        agent.controller = SimpleNamespace(settings=ControlSettings(
            comfort_enabled=True, comfort_launch_speed=1.0,
            comfort_launch_throttle_max=0.45))
        return agent

    def test_s6_s9_disable_launch_cap(self):
        agent = self._agent()
        for task in ('S9-0006-navigation', 'S6-0003-parking'):
            agent.task_id = task
            agent._configure_task_comfort()
            self.assertTrue(agent.controller.settings.comfort_enabled)
            self.assertEqual(
                agent.controller.settings.comfort_launch_speed, 0.0)

    def test_s3_disables_comfort_and_restores_launch_speed(self):
        agent = self._agent()
        agent.task_id = 'S3-0002-navigation'
        agent._configure_task_comfort()
        self.assertFalse(agent.controller.settings.comfort_enabled)
        self.assertEqual(agent.controller.settings.comfort_launch_speed, 1.0)

    def test_other_tasks_keep_launch_cap(self):
        agent = self._agent()
        for task in ('S1-0032-navigation', 'S7-0057-navigation',
                     'S4-0002-navigation'):
            agent.task_id = task
            agent._configure_task_comfort()
            self.assertTrue(agent.controller.settings.comfort_enabled)
            self.assertEqual(
                agent.controller.settings.comfort_launch_speed, 1.0)


if __name__ == '__main__':
    unittest.main()
