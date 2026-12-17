"""Unit tests for the minimal S4 OpenDRIVE lane graph."""

import math
import unittest

from ivfc_agent.opendrive import OpenDriveGraph

XODR = """<?xml version="1.0"?>
<OpenDRIVE>
  <road id="0" length="20" junction="-1">
    <link><successor elementType="road" elementId="1" contactPoint="start"/></link>
    <planView><geometry s="0" x="0" y="0" hdg="0" length="20"><line/></geometry></planView>
    <lanes><laneSection s="0">
      <right><lane id="-1" type="driving">
        <link><successor id="-1"/></link>
        <width sOffset="0" a="4" b="0" c="0" d="0"/>
      </lane></right>
    </laneSection></lanes>
  </road>
  <road id="1" length="20" junction="-1">
    <link><predecessor elementType="road" elementId="0" contactPoint="end"/></link>
    <planView><geometry s="0" x="20" y="0" hdg="0" length="20"><line/></geometry></planView>
    <lanes><laneSection s="0">
      <right><lane id="-1" type="driving">
        <link><predecessor id="-1"/></link>
        <width sOffset="0" a="4" b="0" c="0" d="0"/>
      </lane></right>
    </laneSection></lanes>
  </road>
</OpenDRIVE>"""


XODR_LANE_OFFSET = """<?xml version="1.0"?>
<OpenDRIVE>
  <road id="0" length="20" junction="-1">
    <planView><geometry s="0" x="0" y="0" hdg="0" length="20"><line/></geometry></planView>
    <lanes>
      <laneOffset s="0" a="-3.5" b="0" c="0" d="0"/>
      <laneSection s="0">
        <left><lane id="1" type="driving">
          <width sOffset="0" a="4" b="0" c="0" d="0"/>
        </lane></left>
        <right><lane id="-1" type="driving">
          <width sOffset="0" a="4" b="0" c="0" d="0"/>
        </lane></right>
      </laneSection>
    </lanes>
  </road>
</OpenDRIVE>"""


class TestOpenDriveGraph(unittest.TestCase):
    def test_lane_offset_shifts_lane_center_with_sign(self):
        g = OpenDriveGraph.parse(XODR_LANE_OFFSET)
        edges = {(e.road_id, e.lane_id): e for e in g.edges}
        # laneOffset -3.5 moves all lanes 3.5m to the right: right lane
        # center t=-2-3.5=-5.5 -> world y=+5.5; left lane t=+2-3.5=-1.5
        # -> world y=+1.5 (signed offset, no abs/sign flip).
        for y in (p[1] for p in edges[('0', -1)].path):
            self.assertAlmostEqual(y, 5.5, places=2)
        for y in (p[1] for p in edges[('0', 1)].path):
            self.assertAlmostEqual(y, 1.5, places=2)

    def test_parse_link_and_route(self):
        g = OpenDriveGraph.parse(XODR)
        self.assertEqual(len(g.roads), 2)
        self.assertEqual(len(g.edges), 2)
        # XODR lane -1 (right lane) at hdg 0: offset along right normal
        # -> XODR y=-2, then CARLA y-flip -> world y=+2.
        self.assertAlmostEqual(g.edges[0].path[0][1], 2.0, places=2)
        s = g.nearest_edge(0.5, 2.0, heading=0.0)
        t = g.nearest_edge(39.5, 2.0, heading=0.0)
        path = g.shortest_path(s, t)
        self.assertIsNotNone(path)
        self.assertEqual(len(path), 2)
        self.assertAlmostEqual(g.edges[path[1]].length, 20.0, delta=1.0)
        g.block_region(10.0, 2.0, radius=5.0)
        self.assertTrue(g.edges[0].blocked)
        self.assertIsNone(g.shortest_path(s, t))


if __name__ == '__main__':
    unittest.main()
