"""Minimal OpenDRIVE lane-graph and A* routing helper (S4 prototype).

Only uses public map.content supplied in Reset.  Coordinates are converted
from OpenDRIVE's right-handed x/y frame into the CARLA world convention used
by the rest of the agent (y is negated, heading yaw negated).  Parses line
and arc planView geometries and driving lanes with constant/polynomial lane
widths; enough for the Town01-Town05 road graphs used by S4.
"""

from __future__ import annotations

import heapq
import math
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from typing import Any


def _wrap(a: float) -> float:
    return (float(a) + math.pi) % (2.0 * math.pi) - math.pi


def _poly(rec: dict[str, float], ds: float) -> float:
    return (rec.get('a', 0.0) + rec.get('b', 0.0) * ds
            + rec.get('c', 0.0) * ds * ds
            + rec.get('d', 0.0) * ds * ds * ds)


@dataclass
class _Geom:
    s: float
    length: float
    x: float
    y: float
    hdg: float
    kind: str
    k: float = 0.0
    param: tuple[float, ...] = ()
    p_range: str = 'normalized'


@dataclass
class LaneEdge:
    eid: str
    road_id: str
    lane_id: int
    s_start: float
    s_end: float
    length: float
    path: list[tuple[float, float]] = field(default_factory=list)
    yaw_start: float = 0.0
    yaw_end: float = 0.0
    succ: list[int] = field(default_factory=list)
    blocked: bool = False


class OpenDriveGraph:
    def __init__(self) -> None:
        self.roads: dict[str, Any] = {}
        self.junctions: dict[str, Any] = {}
        self.edges: list[LaneEdge] = []
        self._edge_by_lane: dict[tuple[str, int, int], int] = {}

    # ------------------------------------------------------------------
    # Geometry in OpenDRIVE coordinates (before CARLA y-flip)
    # ------------------------------------------------------------------
    def _ref_pose(self, road: dict, s: float) -> tuple[float, float, float]:
        geoms: list[_Geom] = road['geoms']
        g = geoms[0]
        for cand in geoms:
            if cand.s <= s + 1e-6:
                g = cand
            else:
                break
        ds = max(0.0, min(g.length, s - g.s))
        if g.kind == 'paramPoly3' and len(g.param) >= 8 and g.length > 1e-9:
            a_u, b_u, c_u, d_u, a_v, b_v, c_v, d_v = g.param[:8]
            if str(g.p_range).lower() == 'arclength':
                p = ds
                dscale = 1.0
            else:
                p = ds / g.length
                dscale = 1.0 / g.length
            u = a_u + b_u * p + c_u * p * p + d_u * p * p * p
            v = a_v + b_v * p + c_v * p * p + d_v * p * p * p
            du = (b_u + 2.0 * c_u * p + 3.0 * d_u * p * p) * dscale
            dv = (b_v + 2.0 * c_v * p + 3.0 * d_v * p * p) * dscale
            ch = math.cos(g.hdg)
            sh = math.sin(g.hdg)
            x = g.x + ch * u - sh * v
            y = g.y + sh * u + ch * v
            h = (g.hdg + math.atan2(dv, du)
                 if math.hypot(du, dv) > 1e-9 else g.hdg)
        elif abs(g.k) < 1e-9 or g.kind != 'arc':
            x = g.x + ds * math.cos(g.hdg)
            y = g.y + ds * math.sin(g.hdg)
            h = g.hdg
        else:
            k = g.k
            x = g.x + (math.sin(g.hdg + k * ds) - math.sin(g.hdg)) / k
            y = g.y - (math.cos(g.hdg + k * ds) - math.cos(g.hdg)) / k
            h = g.hdg + k * ds
        return x, y, h

    def _lane_offset(self, road: dict, sec_idx: int, lane_id: int,
                     s_in_road: float) -> float:
        sec = road['sections'][sec_idx]
        ds = max(0.0, s_in_road - sec['s'])
        lanes = sec['lanes']
        if lane_id < 0:
            total = 0.0
            for lid in range(-1, lane_id - 1, -1):
                w = _poly(lanes[lid]['width'], ds)
                if lid == lane_id:
                    total += 0.5 * w
                    break
                total += w
            return total
        if lane_id > 0:
            total = 0.0
            for lid in range(1, lane_id + 1):
                w = _poly(lanes[lid]['width'], ds)
                if lid == lane_id:
                    total += 0.5 * w
                    break
                total += w
            return -total
        return 0.0

    @staticmethod
    def _lane_offset_poly(road: dict, s: float) -> float:
        recs = road.get('lane_offsets') or []
        if not recs:
            return 0.0
        rec = recs[0]
        for cand in recs:
            if cand['s'] <= s + 1e-6:
                rec = cand
            else:
                break
        return _poly(rec, s - rec['s'])

    def _lane_point(self, road: dict, sec_idx: int, lane_id: int,
                    s: float) -> tuple[float, float, float]:
        x, y, h = self._ref_pose(road, s)
        # Signed rightward offset; laneOffset is signed left-positive t in
        # OpenDRIVE, so subtract it from the lane's own rightward offset.
        off = (self._lane_offset(road, sec_idx, lane_id, s)
               - self._lane_offset_poly(road, s))
        # OpenDRIVE right normal in XODR coords = (sin h, -cos h)
        rx, ry = math.sin(h), -math.cos(h)
        x2 = x + rx * off
        y2 = y + ry * off
        # Convert to CARLA world frame (y flip, yaw flip)
        return x2, -y2, -h

    # ------------------------------------------------------------------
    # Parse
    # ------------------------------------------------------------------
    @classmethod
    def parse(cls, xml_text: str) -> 'OpenDriveGraph':
        root = ET.fromstring(xml_text)
        g = cls()
        for j in root.findall('junction'):
            conns = []
            for c in j.findall('connection'):
                links = [(int(ll.get('from')), int(ll.get('to')))
                         for ll in c.findall('laneLink')]
                conns.append({
                    'incoming': str(c.get('incomingRoad')),
                    'connecting': str(c.get('connectingRoad')),
                    'cp': str(c.get('contactPoint') or 'start'),
                    'links': links,
                })
            g.junctions[str(j.get('id'))] = conns

        for rd in root.findall('road'):
            rid = str(rd.get('id'))
            geoms = []
            for gg in rd.findall('.//planView/geometry'):
                ch = list(gg)[0] if len(gg) else None
                kind = ch.tag if ch is not None else 'line'
                k = float(ch.get('curvature', 0.0)) if (ch is not None
                                                        and kind == 'arc') else 0.0
                param = ()
                p_range = 'normalized'
                if ch is not None and kind == 'paramPoly3':
                    param = tuple(float(ch.get(key, 0.0) or 0.0) for key in (
                        'aU', 'bU', 'cU', 'dU', 'aV', 'bV', 'cV', 'dV'))
                    p_range = str(ch.get('pRange', 'normalized') or 'normalized')
                geoms.append(_Geom(
                    s=float(gg.get('s', 0.0)),
                    length=float(gg.get('length', 0.0)),
                    x=float(gg.get('x', 0.0)), y=float(gg.get('y', 0.0)),
                    hdg=float(gg.get('hdg', 0.0)), kind=kind, k=k,
                    param=param, p_range=p_range))
            geoms.sort(key=lambda z: z.s)
            lane_offsets = []
            for lo in rd.findall('.//lanes/laneOffset'):
                rec = {'s': float(lo.get('s', 0.0))}
                for key in ('a', 'b', 'c', 'd'):
                    rec[key] = float(lo.get(key, 0.0) or 0.0)
                lane_offsets.append(rec)
            lane_offsets.sort(key=lambda z: z['s'])
            sections = []
            for sec in rd.findall('.//laneSection'):
                s_sec = float(sec.get('s', 0.0))
                lanes = {}
                for side in ('left', 'center', 'right'):
                    side_el = sec.find(side)
                    if side_el is None:
                        continue
                    for ln in side_el.findall('lane'):
                        lid = int(ln.get('id'))
                        wrec = {'a': 0.0, 'b': 0.0, 'c': 0.0, 'd': 0.0}
                        wr = ln.find('width')
                        if wr is not None:
                            for key in wrec:
                                wrec[key] = float(wr.get(key, 0.0) or 0.0)
                        link = ln.find('link')
                        pred = None
                        succ = None
                        if link is not None:
                            pr = link.find('predecessor')
                            su = link.find('successor')
                            if pr is not None and pr.get('id') is not None:
                                pred = int(pr.get('id'))
                            if su is not None and su.get('id') is not None:
                                succ = int(su.get('id'))
                        lanes[lid] = {
                            'id': lid, 'type': str(ln.get('type') or ''),
                            'width': wrec, 'pred': pred, 'succ': succ,
                            'side': side,
                        }
                sections.append({'s': s_sec, 'lanes': lanes})
            sections.sort(key=lambda z: z['s'])
            road_len = float(rd.get('length', 0.0))
            for i, sec in enumerate(sections):
                sec['s_end'] = (sections[i + 1]['s']
                                if i + 1 < len(sections) else road_len)
            link = rd.find('link')
            pre = {}
            suc = {}
            if link is not None:
                if link.find('predecessor') is not None:
                    pre = dict(link.find('predecessor').attrib)
                if link.find('successor') is not None:
                    suc = dict(link.find('successor').attrib)
            g.roads[rid] = {
                'id': rid, 'length': road_len,
                'junction': rd.get('junction'),
                'geoms': geoms, 'sections': sections,
                'lane_offsets': lane_offsets,
                'predecessor': pre, 'successor': suc,
            }

        g._build_edges()
        g._link_edges()
        return g

    def _build_edges(self) -> None:
        for rid, road in self.roads.items():
            for si, sec in enumerate(road['sections']):
                for lid, lane in sec['lanes'].items():
                    if lane['type'] != 'driving':
                        continue
                    if lid < 0:
                        s0, s1 = sec['s'], sec['s_end']
                    elif lid > 0:
                        s0, s1 = sec['s_end'], sec['s']
                    else:
                        continue
                    n = max(2, int(abs(s1 - s0) / 2.0) + 1)
                    pts = []
                    for k in range(n):
                        sv = s0 + (s1 - s0) * k / (n - 1)
                        x, y, _ = self._lane_point(road, si, lid, sv)
                        pts.append((x, y))
                    length = 0.0
                    for a, b in zip(pts, pts[1:]):
                        length += math.hypot(b[0] - a[0], b[1] - a[1])
                    yaw0 = math.atan2(pts[1][1] - pts[0][1],
                                      pts[1][0] - pts[0][0])
                    yaw1 = math.atan2(pts[-1][1] - pts[-2][1],
                                      pts[-1][0] - pts[-2][0])
                    edge = LaneEdge(
                        eid=f'{rid}:{si}:{lid}', road_id=rid, lane_id=lid,
                        s_start=s0, s_end=s1, length=length,
                        path=pts, yaw_start=yaw0, yaw_end=yaw1)
                    idx = len(self.edges)
                    self.edges.append(edge)
                    self._edge_by_lane[(rid, si, lid)] = idx

    def _section_edge(self, rid: str, si: int, lid: int) -> int | None:
        return self._edge_by_lane.get((rid, si, lid))

    def _target_edge_enter(self, rid: str, lid: int, cp: str) -> int | None:
        road = self.roads.get(rid)
        if road is None:
            return None
        if lid < 0:
            si = 0
        elif lid > 0:
            si = len(road['sections']) - 1
        else:
            return None
        return self._section_edge(rid, si, lid)

    def _link_edges(self) -> None:
        for idx, e in enumerate(self.edges):
            rid = e.road_id
            road = self.roads[rid]
            sec_idx = int(e.eid.split(':')[1])
            sec = road['sections'][sec_idx]
            lane = sec['lanes'][e.lane_id]
            if e.lane_id < 0:
                # travel along s increasing, exit at section/road end
                if sec_idx + 1 < len(road['sections']):
                    next_sec = road['sections'][sec_idx + 1]
                    tid = lane['succ']
                    if tid is None or tid not in next_sec['lanes']:
                        tid = e.lane_id
                    t = self._section_edge(rid, sec_idx + 1, tid)
                    if t is not None:
                        e.succ.append(t)
                    continue
                lnk = road['successor']
                self._connect_road_link(e, lnk, lane.get('succ'),
                                        forward=True)
            else:
                # positive lanes travel along s decreasing, exit at s=0
                if sec_idx > 0:
                    prev_sec = road['sections'][sec_idx - 1]
                    tid = lane['pred']
                    if tid is None or tid not in prev_sec['lanes']:
                        tid = e.lane_id
                    t = self._section_edge(rid, sec_idx - 1, tid)
                    if t is not None:
                        e.succ.append(t)
                    continue
                lnk = road['predecessor']
                self._connect_road_link(e, lnk, lane.get('pred'),
                                        forward=False)

    def _connect_road_link(self, e: LaneEdge, link: dict,
                           lane_target_hint: int | None,
                           forward: bool) -> None:
        if not link:
            return
        etype = str(link.get('elementType') or '')
        target_id = str(link.get('elementId') or '')
        cp = str(link.get('contactPoint') or 'start')
        if etype == 'road':
            road = self.roads.get(target_id)
            if road is None:
                return
            lid = lane_target_hint if lane_target_hint is not None else e.lane_id
            # target lane travels increasing if lid<0, decreasing if lid>0
            # contact point tells where current road attaches on target;
            # pick matching section endpoint.
            if lid < 0:
                si = 0
            elif lid > 0:
                si = len(road['sections']) - 1
            else:
                return
            t = self._section_edge(target_id, si, lid)
            if t is not None:
                e.succ.append(t)
            return
        if etype != 'junction':
            return
        conns = self.junctions.get(target_id, [])
        for c in conns:
            if c['incoming'] != e.road_id:
                continue
            for lf, lt in c['links']:
                if lf != e.lane_id:
                    continue
                t = self._target_edge_enter(c['connecting'], lt, c['cp'])
                if t is not None:
                    e.succ.append(t)

    # ------------------------------------------------------------------
    # Blocking & routing
    # ------------------------------------------------------------------
    def block_region(self, x: float, y: float, radius: float = 12.0) -> int:
        n = 0
        for e in self.edges:
            if any(math.hypot(px - x, py - y) <= radius
                   for px, py in e.path):
                e.blocked = True
                n += 1
        return n

    def nearest_edge(self, x: float, y: float,
                     heading: float | None = None) -> int | None:
        best = None
        for idx, e in enumerate(self.edges):
            if e.blocked:
                continue
            # Check direction compatibility against path tangent at closest pt.
            for i in range(len(e.path)):
                px, py = e.path[i]
                d = math.hypot(px - x, py - y)
                if best is None or d < best[0]:
                    if heading is not None:
                        t = e.yaw_start if i == 0 else math.atan2(
                            py - e.path[i - 1][1], px - e.path[i - 1][0])
                        if abs(_wrap(t - heading)) > math.radians(110):
                            continue
                    best = (d, idx)
        return best[1] if best else None

    def shortest_path(self, start_idx: int, goal_idx: int) -> list[int] | None:
        # A* over lane edges (edge weight = lane length).
        if self.edges[start_idx].blocked or self.edges[goal_idx].blocked:
            return None
        goal_pt = self.edges[goal_idx].path[-1]
        h = lambda i: math.hypot(
            self.edges[i].path[-1][0] - goal_pt[0],
            self.edges[i].path[-1][1] - goal_pt[1])
        heap = [(h(start_idx), 0.0, start_idx)]
        best = {start_idx: 0.0}
        parent = {start_idx: None}
        while heap:
            f, d, u = heapq.heappop(heap)
            if d > best.get(u, 1e18) + 1e-9:
                continue
            if u == goal_idx:
                out = []
                cur = u
                while cur is not None:
                    out.append(cur)
                    cur = parent[cur]
                return list(reversed(out))
            for v in self.edges[u].succ:
                if self.edges[v].blocked:
                    continue
                nd = d + self.edges[v].length
                if nd < best.get(v, 1e18) - 1e-9:
                    best[v] = nd
                    parent[v] = u
                    heapq.heappush(heap, (nd + h(v), nd, v))
        return None

    def path_polyline(self, edge_ids: list[int]) -> list[tuple[float, float]]:
        out: list[tuple[float, float]] = []
        for ei in edge_ids:
            pts = self.edges[ei].path
            if not out:
                out.extend(pts)
            else:
                out.extend(pts[1:])
        return out


__all__ = ['OpenDriveGraph', 'LaneEdge']
