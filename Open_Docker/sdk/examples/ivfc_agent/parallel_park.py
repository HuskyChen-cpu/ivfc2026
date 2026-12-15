"""Low-speed parallel-parking motion planner (Hybrid A* seed).

Inspired by Apollo's OpenSpace Hybrid A* + gear-partitioned execution, but
implemented as a small pure-Python module for the IVFC agent.  Coordinates
are a flat local frame (x forward along the road, y left of the road, metres
and radians).  The planner only outputs a kinematic path; execution and
tracking are handled by the runtime.
"""

from __future__ import annotations

import heapq
import math
from dataclasses import dataclass, field
from typing import Iterable, Sequence


def wrap_angle(a: float) -> float:
    return (float(a) + math.pi) % (2.0 * math.pi) - math.pi


@dataclass(frozen=True)
class VehicleSpec:
    length: float = 4.90
    width: float = 2.13
    wheelbase: float = 2.85
    max_steer_rad: float = 0.55
    reference_to_center: float = 1.3936  # GNSS/ego origin -> actor centre


@dataclass(frozen=True)
class Box2D:
    cx: float
    cy: float
    yaw: float
    hx: float
    hy: float

    def corners(self, margin: float = 0.0) -> list[tuple[float, float]]:
        hx = self.hx + margin
        hy = self.hy + margin
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        return [
            (self.cx + c * hx - s * hy, self.cy + s * hx + c * hy),
            (self.cx - c * hx - s * hy, self.cy - s * hx + c * hy),
            (self.cx - c * hx + s * hy, self.cy - s * hx - c * hy),
            (self.cx + c * hx + s * hy, self.cy + s * hx - c * hy),
        ]


def _axes(corners: Sequence[tuple[float, float]]) -> list[tuple[float, float]]:
    axes = []
    for i in range(2):
        x1, y1 = corners[i]
        x2, y2 = corners[(i + 1) % 4]
        ex, ey = x2 - x1, y2 - y1
        n = math.hypot(ex, ey)
        if n > 1e-9:
            axes.append((-ey / n, ex / n))
    return axes


def obb_overlap(corners_a: Sequence[tuple[float, float]],
                corners_b: Sequence[tuple[float, float]]) -> bool:
    """SAT overlap test for two convex quads."""
    for ax, ay in _axes(corners_a) + _axes(corners_b):
        pa = [x * ax + y * ay for x, y in corners_a]
        pb = [x * ax + y * ay for x, y in corners_b]
        if max(pa) < min(pb) or max(pb) < min(pa):
            return False
    return True


def vehicle_corners(x: float, y: float, yaw: float,
                    spec: VehicleSpec) -> list[tuple[float, float]]:
    # EgoStateEstimator x/y is the GNSS antenna origin, which sits behind
    # the actor centre; shift the box forward to the actor centre.
    shift = spec.reference_to_center
    c, s = math.cos(yaw), math.sin(yaw)
    cx = x + c * shift
    cy = y + s * shift
    return Box2D(cx, cy, yaw, spec.length * 0.5, spec.width * 0.5).corners()


def path_collides(x: float, y: float, yaw: float, spec: VehicleSpec,
                  obstacles: Sequence[Box2D], margin: float = 0.12) -> bool:
    corners = vehicle_corners(x, y, yaw, spec)
    for obs in obstacles:
        if obb_overlap(corners, obs.corners(margin)):
            return True
    return False


@dataclass
class PathPoint:
    x: float
    y: float
    yaw: float
    gear: int = 1
    steer: float = 0.0


@dataclass
class PlannerConfig:
    xy_resolution: float = 0.25
    yaw_resolution: float = math.radians(12.0)
    step_size: float = 0.6
    motion_steers: tuple[float, ...] = (0.0, 0.28, -0.28, 0.52, -0.52)
    obstacle_margin: float = 0.15
    gear_switch_penalty: float = 4.0
    reverse_penalty: float = 0.4
    steer_penalty: float = 0.4
    steer_change_penalty: float = 0.3
    heuristic_weight: float = 1.35
    max_expansions: int = 80000
    goal_xy_tolerance: float = 0.25
    goal_yaw_tolerance: float = math.radians(10.0)
    bounds_x: tuple[float, float] | None = None
    bounds_y: tuple[float, float] | None = None
    # Optional lateral bounds on every vehicle corner (not just the rear-axle
    # reference).  Used by S9 to keep the whole body off the sidewalk while
    # turning into/out of the shoulder bay.
    corner_y_bounds: tuple[float, float] | None = None


@dataclass
class _Node:
    x: float
    y: float
    yaw: float
    gear: int
    steer: float
    g: float
    parent: int
    gx: int = 0
    gy: int = 0
    gyaw: int = 0
    kg: int = 0


def _grid_key(x: float, y: float, yaw: float, gear: int,
              cfg: PlannerConfig) -> tuple[int, int, int, int]:
    return (
        int(math.floor(x / cfg.xy_resolution)),
        int(math.floor(y / cfg.xy_resolution)),
        int(round(wrap_angle(yaw) / cfg.yaw_resolution)),
        int(gear),
    )


def _kinematic_step(x: float, y: float, yaw: float, gear: int,
                    steer: float, ds: float, spec: VehicleSpec
                    ) -> tuple[float, float, float, float, float]:
    dist = ds * gear
    yaw_mid = yaw + 0.5 * dist * math.tan(steer) / spec.wheelbase
    x_new = x + dist * math.cos(yaw_mid)
    y_new = y + dist * math.sin(yaw_mid)
    yaw_new = yaw + dist * math.tan(steer) / spec.wheelbase
    return x_new, y_new, wrap_angle(yaw_new), math.cos(yaw_mid), math.sin(yaw_mid)


def plan_parallel_park(
    start: tuple[float, float, float],
    goal: tuple[float, float, float],
    obstacles: Sequence[Box2D],
    spec: VehicleSpec | None = None,
    cfg: PlannerConfig | None = None,
) -> list[PathPoint] | None:
    """Run Hybrid A* from start pose (rear-axle reference) to goal pose."""
    spec = spec or VehicleSpec()
    cfg = cfg or PlannerConfig()
    gx, gy, gyaw = goal
    gx = float(gx)
    gy = float(gy)
    gyaw = wrap_angle(float(gyaw))
    sx, sy, syaw = (float(start[0]), float(start[1]),
                    wrap_angle(float(start[2])))
    if cfg.bounds_x is None:
        cfg.bounds_x = (min(sx, gx) - 6.0, max(sx, gx) + 14.0)
    if cfg.bounds_y is None:
        cfg.bounds_y = (min(sy, gy) - 3.0, max(sy, gy) + 3.0)

    corner_bounds = cfg.corner_y_bounds
    if corner_bounds is not None:
        corner_bounds = (float(corner_bounds[0]), float(corner_bounds[1]))

    def corners_ok(x: float, y: float, yaw: float) -> bool:
        if corner_bounds is None:
            return True
        ys = [p[1] for p in vehicle_corners(x, y, yaw, spec)]
        return min(ys) >= corner_bounds[0] and max(ys) <= corner_bounds[1]

    if not corners_ok(sx, sy, syaw) or not corners_ok(gx, gy, gyaw):
        plan_parallel_park.last_stats = {  # type: ignore[attr-defined]
            'expansions': 0, 'nodes': 0, 'open': 0, 'found': False,
            'corner_bounds_infeasible': True,
        }
        return None

    def heuristic(x: float, y: float, yaw: float) -> float:
        return (math.hypot(gx - x, gy - y)
                + 0.6 * abs(wrap_angle(gyaw - yaw)))

    nodes: list[_Node] = [_Node(sx, sy, syaw, 1, 0.0, 0.0, -1,
                                *_grid_key(sx, sy, syaw, 1, cfg))]
    open_heap: list[tuple[float, float, int]] = [
        (cfg.heuristic_weight * heuristic(sx, sy, syaw), 0.0, 0)]
    best_g: dict[tuple[int, int, int, int], float] = {
        _grid_key(sx, sy, syaw, 1, cfg): 0.0}
    goal_idx: int | None = None
    expansions = 0
    while open_heap and expansions < cfg.max_expansions:
        f, _, idx = heapq.heappop(open_heap)
        node = nodes[idx]
        if node.g > best_g.get(
                _grid_key(node.x, node.y, node.yaw, node.gear, cfg),
                float('inf')) + 1e-9:
            continue
        expansions += 1
        if (math.hypot(node.x - gx, node.y - gy)
                <= cfg.goal_xy_tolerance
                and abs(wrap_angle(gyaw - node.yaw))
                <= cfg.goal_yaw_tolerance):
            goal_idx = idx
            break
        for gear in (1, -1):
            for steer in cfg.motion_steers:
                nx, ny, nyaw, _, _ = _kinematic_step(
                    node.x, node.y, node.yaw, gear, steer,
                    cfg.step_size, spec)
                if not (cfg.bounds_x[0] <= nx <= cfg.bounds_x[1]
                        and cfg.bounds_y[0] <= ny <= cfg.bounds_y[1]):
                    continue
                # check midpoint and endpoint for collisions
                if path_collides(nx, ny, nyaw, spec, obstacles,
                                 cfg.obstacle_margin):
                    continue
                mx, my, myaw, _, _ = _kinematic_step(
                    node.x, node.y, node.yaw, gear, steer,
                    cfg.step_size * 0.5, spec)
                if path_collides(mx, my, myaw, spec, obstacles,
                                 cfg.obstacle_margin):
                    continue
                if not corners_ok(nx, ny, nyaw) or not corners_ok(
                        mx, my, myaw):
                    continue
                cost = cfg.step_size
                if gear == -1:
                    cost += cfg.reverse_penalty
                if gear != node.gear:
                    cost += cfg.gear_switch_penalty
                cost += cfg.steer_penalty * abs(steer)
                cost += cfg.steer_change_penalty * abs(steer - node.steer)
                ng = node.g + cost
                key = _grid_key(nx, ny, nyaw, gear, cfg)
                if ng >= best_g.get(key, float('inf')) - 1e-9:
                    continue
                best_g[key] = ng
                new_node = _Node(nx, ny, nyaw, gear, steer, ng, idx,
                                 *key)
                nodes.append(new_node)
                nidx = len(nodes) - 1
                heapq.heappush(open_heap, (
                    ng + cfg.heuristic_weight * heuristic(nx, ny, nyaw),
                    ng, nidx))
    plan_parallel_park.last_stats = {  # type: ignore[attr-defined]
        'expansions': expansions, 'nodes': len(nodes),
        'open': len(open_heap), 'found': goal_idx is not None,
    }
    if goal_idx is None:
        return None

    # Reconstruct path with sub-step interpolation.
    chain: list[_Node] = []
    cur = goal_idx
    while cur >= 0:
        chain.append(nodes[cur])
        cur = nodes[cur].parent
    chain.reverse()
    first_gear = chain[1].gear if len(chain) > 1 else chain[0].gear
    first_steer = chain[1].steer if len(chain) > 1 else chain[0].steer
    path: list[PathPoint] = [PathPoint(chain[0].x, chain[0].y,
                                       chain[0].yaw, first_gear,
                                       first_steer)]
    for prev, nxt in zip(chain, chain[1:]):
        # Insert quarter-step interpolated points for smooth tracking.
        for k in range(1, 5):
            ds = cfg.step_size * (k / 4.0)
            x, y, yaw, _, _ = _kinematic_step(
                prev.x, prev.y, prev.yaw, nxt.gear, nxt.steer, ds, spec)
            path.append(PathPoint(x, y, yaw, nxt.gear, nxt.steer))
    path[-1] = PathPoint(chain[-1].x, chain[-1].y, chain[-1].yaw,
                         chain[-1].gear, chain[-1].steer)
    return path


__all__ = [
    'VehicleSpec', 'Box2D', 'PathPoint', 'PlannerConfig',
    'plan_parallel_park', 'path_collides', 'obb_overlap',
    'vehicle_corners', 'wrap_angle',
]
