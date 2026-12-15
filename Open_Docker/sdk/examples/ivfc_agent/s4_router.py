"""S4 road-closure replanning helper (OpenDRIVE lane graph + dense route).

The public reset map does not contain the temporary closure.  Once field
evidence locates the closure, ``S4Router.replan`` blocks the closure region
in the OpenDRIVE lane graph, routes around it with A*, and converts the
result to the same dense ``navigation`` schema used by ``RouteTracker``
(world + optional synthetic GPS points so EgoStateEstimator keeps absolute
GNSS positions after the route swap).
"""

from __future__ import annotations

import math
import xml.etree.ElementTree as ET
from typing import Any, Iterable

import numpy as np

from .geometry import sample_polyline, wrap_angle
from .opendrive import OpenDriveGraph


def _wrap(a: float) -> float:
    return (float(a) + math.pi) % (2.0 * math.pi) - math.pi


def _densify(points: list[tuple[float, float]],
             step: float = 1.5) -> list[tuple[float, float]]:
    out: list[tuple[float, float]] = []
    for a, b in zip(points, points[1:]):
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        if d < 1e-6:
            continue
        if not out:
            out.append(a)
        n = max(1, int(math.ceil(d / max(0.2, step))))
        for k in range(1, n + 1):
            t = k / n
            out.append((a[0] + (b[0] - a[0]) * t,
                        a[1] + (b[1] - a[1]) * t))
    if not out and points:
        out = [points[0]]
    return out


class S4Router:
    """Lane-graph route replanner and dense-navigation builder."""

    def __init__(self, map_xml: str, *, gps_anchor: tuple[float, float] | None = None,
                 gps_scale: float = 1.0,
                 world_anchor: tuple[float, float] | None = None) -> None:
        self.map_xml = map_xml
        self.gps_anchor = gps_anchor
        self.world_anchor = world_anchor
        self.gps_scale = float(gps_scale) if gps_scale > 1e-12 else 1.0
        self.last_meta: dict[str, Any] = {}

    def _trim_path(self, polyline: list[tuple[float, float]],
                   start_xy: tuple[float, float],
                   goal_xy: tuple[float, float] | None,
                   ) -> list[tuple[float, float]]:
        if len(polyline) < 2:
            return polyline
        arr = np.asarray(polyline, dtype=np.float64)
        arc = np.concatenate(([0.0],
                              np.cumsum(np.hypot(np.diff(arr[:, 0]),
                                                 np.diff(arr[:, 1])))))
        start = np.asarray(start_xy, dtype=np.float64)
        i0 = int(np.argmin(((arr - start) ** 2).sum(axis=1)))
        i_end = len(arr) - 1
        end = arr[-1]
        if goal_xy is not None:
            g = np.asarray(goal_xy, dtype=np.float64)
            ig = int(np.argmin(((arr - g) ** 2).sum(axis=1)))
            # Stop at the goal projection instead of continuing to the edge's
            # far end (avoids driving past the goal and looping back).
            if ig > i0:
                i_end = ig
                end = arr[ig]
        pts = [(float(start[0]), float(start[1]))]
        for k in range(i0, i_end + 1):
            x, y = float(arr[k, 0]), float(arr[k, 1])
            if math.hypot(x - pts[-1][0], y - pts[-1][1]) > 0.25:
                pts.append((x, y))
        if math.hypot(end[0] - pts[-1][0],
                      end[1] - pts[-1][1]) > 0.05:
            pts.append((float(end[0]), float(end[1])))
        return pts

    def _dense_navigation(self, pts: list[tuple[float, float]]) -> dict:
        world = []
        gps = []
        n = len(pts)
        for i, (x, y) in enumerate(pts):
            j0 = max(0, i - 1)
            j1 = min(n - 1, i + 1)
            dx = pts[j1][0] - pts[j0][0]
            dy = pts[j1][1] - pts[j0][1]
            yaw = math.degrees(math.atan2(dy, dx)) if n > 1 else 0.0
            world.append({'x': float(x), 'y': float(y), 'z': 0.0,
                          'yaw': float(yaw), 'command': 'LANEFOLLOW'})
            if self.gps_anchor is not None:
                lon0, lat0 = self.gps_anchor
                wx0, wy0 = (self.world_anchor
                            if self.world_anchor is not None else pts[0])
                lon = lon0 + (x - wx0) / self.gps_scale
                lat = lat0 + (y - wy0) / self.gps_scale
                gps.append({'lon': float(lon), 'lat': float(lat), 'z': 0.0,
                            'command': 'LANEFOLLOW'})
        dense: dict[str, Any] = {'world': world}
        if gps:
            dense['gps'] = gps
        return {'routes': {'dense': dense}}

    def branch_point(self, route_world: Iterable[Iterable[float]],
                     closure_xy: tuple[float, float], *,
                     radius_m: float = 12.0) -> tuple[tuple[float, float], dict] | None:
        """Return the nominal/detour divergence point for a closure."""
        rw = [(float(p[0]), float(p[1])) for p in route_world]
        if len(rw) < 2:
            return None
        goal_xy = rw[-1]
        start_heading = math.atan2(rw[1][1] - rw[0][1],
                                   rw[1][0] - rw[0][0])
        g0 = OpenDriveGraph.parse(self.map_xml)
        s0 = g0.nearest_edge(rw[0][0], rw[0][1], heading=start_heading)
        t0 = g0.nearest_edge(goal_xy[0], goal_xy[1])
        if s0 is None or t0 is None:
            return None
        orig = g0.shortest_path(s0, t0)
        g1 = OpenDriveGraph.parse(self.map_xml)
        blocked = g1.block_region(float(closure_xy[0]), float(closure_xy[1]),
                                  float(radius_m))
        s1 = g1.nearest_edge(rw[0][0], rw[0][1], heading=start_heading)
        t1 = g1.nearest_edge(goal_xy[0], goal_xy[1])
        if s1 is None or t1 is None:
            return None
        detour = g1.shortest_path(s1, t1)
        if not orig or not detour:
            return None
        prefix = 0
        for a, b in zip(orig, detour):
            if a == b:
                prefix += 1
            else:
                break
        if prefix <= 0 or prefix >= len(orig):
            return None
        edge = g0.edges[orig[prefix - 1]]
        px, py = edge.path[-1]
        meta = {
            'prefix_edges': prefix,
            'branch_edge': edge.eid,
            'blocked_edges': blocked,
            'orig_edges': len(orig),
            'detour_edges': len(detour),
        }
        return (float(px), float(py)), meta

    def replan(self, ego_xy: tuple[float, float], heading: float,
               closure_xy: tuple[float, float], *,
               radius_m: float = 12.0,
               goal_xy: tuple[float, float] | None = None,
               route_world: Iterable[Iterable[float]] | None = None,
               ) -> dict:
        """Return ``{'navigation': ..., 'polyline': ..., 'meta': ...}``."""
        graph = OpenDriveGraph.parse(self.map_xml)
        blocked = graph.block_region(float(closure_xy[0]),
                                     float(closure_xy[1]),
                                     float(radius_m))
        if goal_xy is None:
            if route_world is None:
                raise ValueError('goal_xy or route_world is required')
            rw = list(route_world)
            if not rw:
                raise ValueError('empty route_world')
            goal_xy = (float(rw[-1][0]), float(rw[-1][1]))
        start_idx = graph.nearest_edge(float(ego_xy[0]), float(ego_xy[1]),
                                       heading=heading)
        goal_idx = graph.nearest_edge(float(goal_xy[0]), float(goal_xy[1]))
        if start_idx is None or goal_idx is None:
            self.last_meta = {'found': False, 'reason': 'no_endpoint_edge',
                              'blocked_edges': blocked}
            return {'navigation': {}, 'polyline': [], 'meta': dict(self.last_meta)}
        path = graph.shortest_path(start_idx, goal_idx)
        if not path:
            self.last_meta = {'found': False, 'reason': 'no_path',
                              'blocked_edges': blocked,
                              'start_edge': graph.edges[start_idx].eid,
                              'goal_edge': graph.edges[goal_idx].eid}
            return {'navigation': {}, 'polyline': [], 'meta': dict(self.last_meta)}
        poly = graph.path_polyline(path)
        pts = self._trim_path(poly, (float(ego_xy[0]), float(ego_xy[1])),
                              (float(goal_xy[0]), float(goal_xy[1])))
        pts = _densify(pts, 1.5)
        if len(pts) < 2:
            self.last_meta = {'found': False, 'reason': 'short_path'}
            return {'navigation': {}, 'polyline': [], 'meta': dict(self.last_meta)}
        nav = self._dense_navigation(pts)
        roads = []
        edges = []
        for ei in path:
            e = graph.edges[ei]
            edges.append(e.eid)
            if not roads or roads[-1] != e.road_id:
                roads.append(e.road_id)
        length = sum(math.hypot(b[0] - a[0], b[1] - a[1])
                     for a, b in zip(pts, pts[1:]))
        self.last_meta = {
            'found': True, 'blocked_edges': blocked,
            'edge_ids': edges, 'roads': roads,
            'length_m': length, 'points': len(pts),
        }
        return {'navigation': nav, 'polyline': pts,
                'meta': dict(self.last_meta)}


__all__ = ['S4Router']
