"""Unit tests for the S4 road-closure replanner and dense route builder."""

import math
import unittest
from types import SimpleNamespace

from ivfc_agent.route import RouteTracker
from ivfc_agent.runtime import DrivingAgent
from ivfc_agent.s4_follow import S4RouteFollower
from ivfc_agent.s4_router import S4Router

XODR = """<?xml version="1.0"?>
<OpenDRIVE>
  <road id="0" length="40" junction="-1">
    <link><successor elementType="junction" elementId="10"/></link>
    <planView><geometry s="0" x="0" y="0" hdg="0" length="40"><line/></geometry></planView>
    <lanes><laneSection s="0"><right>
      <lane id="-1" type="driving"><link><successor id="-1"/></link>
        <width sOffset="0" a="4" b="0" c="0" d="0"/></lane>
    </right></laneSection></lanes>
  </road>
  <road id="10" length="40" junction="-1">
    <link><predecessor elementType="junction" elementId="10"/>
          <successor elementType="junction" elementId="20"/></link>
    <planView><geometry s="0" x="40" y="0" hdg="0" length="40"><line/></geometry></planView>
    <lanes><laneSection s="0"><right>
      <lane id="-1" type="driving"><link><predecessor id="-1"/><successor id="-1"/></link>
        <width sOffset="0" a="4" b="0" c="0" d="0"/></lane>
    </right></laneSection></lanes>
  </road>
  <road id="20" length="40" junction="-1">
    <link><predecessor elementType="junction" elementId="20"/></link>
    <planView><geometry s="0" x="80" y="0" hdg="0" length="40"><line/></geometry></planView>
    <lanes><laneSection s="0"><right>
      <lane id="-1" type="driving"><link><predecessor id="-1"/></link>
        <width sOffset="0" a="4" b="0" c="0" d="0"/></lane>
    </right></laneSection></lanes>
  </road>
  <road id="1" length="15" junction="-1">
    <link><predecessor elementType="junction" elementId="10"/>
          <successor elementType="road" elementId="2" contactPoint="start"/></link>
    <planView><geometry s="0" x="40" y="0" hdg="1.5707963" length="15"><line/></geometry></planView>
    <lanes><laneSection s="0"><right>
      <lane id="-1" type="driving"><link><successor id="-1"/></link>
        <width sOffset="0" a="4" b="0" c="0" d="0"/></lane>
    </right></laneSection></lanes>
  </road>
  <road id="2" length="40" junction="-1">
    <link><predecessor elementType="road" elementId="1" contactPoint="end"/>
          <successor elementType="road" elementId="3" contactPoint="start"/></link>
    <planView><geometry s="0" x="40" y="15" hdg="0" length="40"><line/></geometry></planView>
    <lanes><laneSection s="0"><right>
      <lane id="-1" type="driving"><link><predecessor id="-1"/><successor id="-1"/></link>
        <width sOffset="0" a="4" b="0" c="0" d="0"/></lane>
    </right></laneSection></lanes>
  </road>
  <road id="3" length="15" junction="-1">
    <link><predecessor elementType="road" elementId="2" contactPoint="end"/>
          <successor elementType="junction" elementId="20"/></link>
    <planView><geometry s="0" x="80" y="15" hdg="-1.5707963" length="15"><line/></geometry></planView>
    <lanes><laneSection s="0"><right>
      <lane id="-1" type="driving"><link><predecessor id="-1"/><successor id="-1"/></link>
        <width sOffset="0" a="4" b="0" c="0" d="0"/></lane>
    </right></laneSection></lanes>
  </road>
  <junction id="10">
    <connection id="1" incomingRoad="0" connectingRoad="10" contactPoint="start">
      <laneLink from="-1" to="-1"/></connection>
    <connection id="2" incomingRoad="0" connectingRoad="1" contactPoint="start">
      <laneLink from="-1" to="-1"/></connection>
  </junction>
  <junction id="20">
    <connection id="1" incomingRoad="10" connectingRoad="20" contactPoint="start">
      <laneLink from="-1" to="-1"/></connection>
    <connection id="2" incomingRoad="3" connectingRoad="20" contactPoint="start">
      <laneLink from="-1" to="-1"/></connection>
  </junction>
</OpenDRIVE>"""


class TestOpenDriveParamPoly3(unittest.TestCase):
    def test_param_poly3_normalized_curve(self):
        from ivfc_agent.opendrive import OpenDriveGraph
        xml = '''<OpenDRIVE><road id="1" length="10" junction="-1">
          <planView><geometry s="0" x="0" y="0" hdg="0" length="10">
            <paramPoly3 aU="0" bU="10" cU="0" dU="0"
                        aV="0" bV="10" cV="0" dV="0"
                        pRange="normalized"/>
          </geometry></planView>
          <lanes><laneSection s="0"><right>
            <lane id="-1" type="driving"><width sOffset="0" a="3" b="0" c="0" d="0"/></lane>
          </right></laneSection></lanes>
        </road></OpenDRIVE>'''
        g = OpenDriveGraph.parse(xml)
        x, y, h = g._ref_pose(g.roads['1'], 5.0)
        self.assertAlmostEqual(x, 5.0, places=3)
        self.assertAlmostEqual(y, 5.0, places=3)
        self.assertAlmostEqual(h, math.pi / 4.0, places=3)


class TestS4Router(unittest.TestCase):
    def test_replan_blocks_straight_and_builds_route(self):
        router = S4Router(XODR, gps_anchor=(120.0, 30.0), gps_scale=1e5,
                          world_anchor=(0.0, 2.0))
        # Lane -1 for hdg=0 sits at world y=+2 in our frame; probe both signs.
        # Replan from the straight road to the far straight road with a closure
        # placed on road 10's lane centre.
        lane_y = 2.0
        res = router.replan((10.0, lane_y), 0.0, (60.0, lane_y),
                            radius_m=8.0, goal_xy=(110.0, lane_y))
        self.assertTrue(res['meta']['found'], res['meta'])
        self.assertIn('1', res['meta']['roads'])
        self.assertIn('3', res['meta']['roads'])
        nav = res['navigation']
        dense = nav['routes']['dense']
        self.assertGreater(len(dense['world']), 20)
        self.assertEqual(len(dense['gps']), len(dense['world']))
        tracker = RouteTracker(nav)
        # Synthetic GPS should reproduce absolute world coordinates.
        x, y = res['polyline'][5]
        lon = 120.0 + (x - 0.0) / 1e5
        lat = 30.0 + (y - 2.0) / 1e5
        proj = tracker.project_gps([lat, lon, 0.0])
        self.assertIsNotNone(proj)
        self.assertAlmostEqual(proj.raw_x, x, delta=0.05)
        self.assertAlmostEqual(proj.raw_y, y, delta=0.05)
        self.assertGreater(proj.s, 0.0)

    def test_no_replan_when_closure_blocks_all(self):
        router = S4Router(XODR)
        # Block near the start edge itself -> no unblocked start edge.
        res = router.replan((10.0, 2.0), 0.0, (60.0, 2.0), radius_m=200.0,
                            goal_xy=(110.0, 2.0))
        self.assertFalse(res['meta']['found'])

    def test_runtime_replan_swaps_route_and_reprojects_ego(self):
        agent = object.__new__(DrivingAgent)
        agent.logger = None
        agent.step_index = 0
        agent.frame_idx = 0
        agent._map_xml = XODR
        agent._s4_goal_xy = (110.0, 2.0)
        agent._s4_gps_anchor = (120.0, 30.0)
        agent._s4_gps_scale = 1e5
        agent._s4_world_anchor = (0.0, 2.0)
        agent._s4_replanned = False
        agent._s4_router = None
        agent.route = RouteTracker({'routes': {'dense': {'world': [
            {'x': 0.0, 'y': 2.0, 'yaw': 0.0, 'command': 'LANEFOLLOW'},
            {'x': 120.0, 'y': 2.0, 'yaw': 0.0, 'command': 'LANEFOLLOW'}]}}})
        agent.ego_feature_builder = SimpleNamespace(origin_xy=agent.route.start_xy)
        agent.ego_estimator = SimpleNamespace(route=agent.route)
        agent.policy = None
        agent.s4_follower = S4RouteFollower()
        ego = SimpleNamespace(x=10.0, y=2.0, yaw=0.0, route_s=0.0, route_index=0)
        ok = agent._replan_s4({'frame_id': 1}, None, ego, (60.0, 2.0), radius_m=8.0)
        self.assertTrue(ok)
        self.assertTrue(agent._s4_replanned)
        self.assertTrue(agent.s4_follower.active)
        self.assertIs(agent.ego_estimator.route, agent.route)
        self.assertGreater(agent.route.route_length, 80.0)
        # The replanned polyline starts at the current ego position.
        self.assertGreaterEqual(ego.route_s, 0.0)
        proj2 = agent.route.project_world(20.0, 2.0)
        self.assertIsNotNone(proj2)
        self.assertGreater(proj2.s, 5.0)

    def test_runtime_replan_follower_start_failure_does_not_commit(self):
        class _FailFollower:
            def __init__(self):
                self.reset_called = False

            def start(self, route, ego):
                return False

            def reset(self):
                self.reset_called = True

        agent = object.__new__(DrivingAgent)
        agent.logger = None
        agent.step_index = 0
        agent.frame_idx = 0
        agent._map_xml = XODR
        agent._s4_goal_xy = (110.0, 2.0)
        agent._s4_gps_anchor = (120.0, 30.0)
        agent._s4_gps_scale = 1e5
        agent._s4_world_anchor = (0.0, 2.0)
        agent._s4_replanned = False
        agent._s4_router = None
        agent.route = RouteTracker({'routes': {'dense': {'world': [
            {'x': 0.0, 'y': 2.0, 'yaw': 0.0, 'command': 'LANEFOLLOW'},
            {'x': 120.0, 'y': 2.0, 'yaw': 0.0, 'command': 'LANEFOLLOW'}]}}})
        old_route = agent.route
        agent.ego_feature_builder = SimpleNamespace(origin_xy=agent.route.start_xy)
        agent.ego_estimator = SimpleNamespace(route=agent.route)
        agent.policy = None
        agent.s4_follower = _FailFollower()
        ego = SimpleNamespace(x=10.0, y=2.0, yaw=0.0, route_s=0.0,
                              route_index=0)
        ok = agent._replan_s4({'frame_id': 1}, None, ego, (60.0, 2.0),
                              radius_m=8.0)
        self.assertFalse(ok)
        self.assertFalse(agent._s4_replanned)
        self.assertIs(agent.route, old_route)
        self.assertIs(agent.ego_estimator.route, old_route)
        self.assertTrue(agent.s4_follower.reset_called)

    def test_s4_post_goal_pulse_resets_blocked_timer(self):
        agent = object.__new__(DrivingAgent)
        agent._s4_goal_pulse_start_t = None
        agent._s4_goal_pulse_next_t = None
        ctrl, pulsing = agent._s4_post_goal_control(300.0, 0.0)
        self.assertFalse(pulsing)
        self.assertEqual(ctrl['brake'], 1.0)
        self.assertEqual(agent._s4_goal_pulse_next_t, 325.0)
        # Pulse starts with mild throttle and escalates if brake release
        # latency delays motion.
        ctrl, pulsing = agent._s4_post_goal_control(325.0, 0.0)
        self.assertTrue(pulsing)
        self.assertAlmostEqual(ctrl['throttle'], 0.35)
        self.assertEqual(ctrl['brake'], 0.0)
        ctrl, pulsing = agent._s4_post_goal_control(325.7, 0.0)
        self.assertTrue(pulsing)
        self.assertAlmostEqual(ctrl['throttle'], 0.50)
        ctrl, pulsing = agent._s4_post_goal_control(326.6, 0.0)
        self.assertTrue(pulsing)
        self.assertAlmostEqual(ctrl['throttle'], 0.65)
        # Closed-loop cut-off as soon as measured speed >= 0.25 m/s.
        ctrl, pulsing = agent._s4_post_goal_control(326.65, 0.26)
        self.assertFalse(pulsing)
        self.assertEqual(ctrl['brake'], 1.0)
        self.assertEqual(agent._s4_goal_pulse_next_t, 351.65)
        # Timeout fallback ends the pulse even without speed feedback.
        ctrl, pulsing = agent._s4_post_goal_control(351.65, 0.0)
        self.assertTrue(pulsing)
        ctrl, pulsing = agent._s4_post_goal_control(354.65, 0.0)
        self.assertFalse(pulsing)
        self.assertEqual(ctrl['brake'], 1.0)
        self.assertEqual(agent._s4_goal_pulse_next_t, 379.65)


if __name__ == '__main__':
    unittest.main()
