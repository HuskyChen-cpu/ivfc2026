# -*- coding: utf-8 -*-
"""路线投影与轨迹点生成。

官方 Reset 里 ``navigation['routes']['dense']`` 同时给出世界坐标折线
``world``（x/y/z/yaw/degree/command）和一一对应的 GPS 折线 ``gps``
（lat/lon/z/command）。本模块：

* 用 world 折线做精确的弧长投影；
* GPS 投影先转到局部米制，再在 GPS 折线上插值回 world，避免依赖地图
  经纬度的具体原点与旋转；
* 把路线点变换到 ego 系供控制器 / 规则后端使用；
* 兼容只有 3 个点的 check-only 合成路线以及真实场景的长路线。
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np

from .contracts import EgoState
from .geometry import project_point_to_polyline, sample_polyline, wrap_angle, world_to_ego


@dataclass
class RouteProjection:
    x: float
    y: float
    index: int
    s: float
    distance: float
    command: str
    tangent_yaw: float
    # 真实测量位置（GPS/世界坐标），与吸附到路线的 x/y 区分。
    # 缺省时回退到 x/y，保证旧调用方行为不变。
    raw_x: float | None = None
    raw_y: float | None = None


class RouteTracker:
    """官方 dense 路线的轻量跟踪器。"""

    def __init__(self, navigation: dict | None = None):
        self.world: np.ndarray = np.zeros((0, 2), dtype=np.float64)
        self.world_yaw: np.ndarray = np.zeros((0,), dtype=np.float64)
        self.commands: list[str] = []
        self.gps: np.ndarray = np.zeros((0, 2), dtype=np.float64)  # (lon, lat) 原始度
        self.gps_local: np.ndarray = np.zeros((0, 2), dtype=np.float64)
        self.arc: np.ndarray = np.zeros((0,), dtype=np.float64)
        self.gps_arc: np.ndarray = np.zeros((0,), dtype=np.float64)
        self._scale: float = 1.0
        self._last_index: int | None = None
        self._load(navigation or {})

    # ------------------------------------------------------------------
    # 初始化
    # ------------------------------------------------------------------
    def _load(self, navigation: dict) -> None:
        routes = navigation.get('routes') or {}
        dense = routes.get('dense') or {}
        world_pts = dense.get('world') or navigation.get('world') or []
        gps_pts = dense.get('gps') or navigation.get('gps') or []
        if not world_pts and not gps_pts:
            return

        world_xy, yaws, commands = [], [], []
        for point in world_pts:
            if not isinstance(point, dict):
                continue
            try:
                wx, wy = float(point['x']), float(point['y'])
            except (KeyError, TypeError, ValueError):
                continue
            yaw = point.get('yaw', 0.0)
            try:
                yaws.append(math.radians(float(yaw)))
            except (TypeError, ValueError):
                yaws.append(0.0)
            commands.append(str(point.get('command', 'LANEFOLLOW')))
            world_xy.append((wx, wy))
        self.world = np.asarray(world_xy, dtype=np.float64).reshape(-1, 2)
        self.world_yaw = np.asarray(yaws, dtype=np.float64)
        self.commands = commands or ['LANEFOLLOW'] * len(self.world)

        gps_xy = []
        for point in gps_pts:
            if not isinstance(point, dict):
                continue
            try:
                # 统一为 (lon, lat)，方便米制换算。
                gps_xy.append((float(point['lon']), float(point['lat'])))
            except (KeyError, TypeError, ValueError):
                continue
        self.gps = np.asarray(gps_xy, dtype=np.float64).reshape(-1, 2)
        if self.world.shape[0] >= 2:
            seg = np.linalg.norm(np.diff(self.world, axis=0), axis=1)
            self.arc = np.concatenate(([0.0], np.cumsum(seg)))
        elif self.world.shape[0] == 1:
            self.arc = np.zeros((1,), dtype=np.float64)

        if self.gps.shape[0] >= 2:
            gseg = np.linalg.norm(np.diff(self.gps, axis=0), axis=1)
            self.gps_arc = np.concatenate(([0.0], np.cumsum(gseg)))
            gps_len = float(self.gps_arc[-1])
            world_len = float(self.arc[-1]) if self.arc.size else 0.0
            self._scale = world_len / gps_len if gps_len > 1e-12 else 1.0
            self.gps_local = (self.gps - self.gps[0]) * self._scale
        elif self.gps.shape[0] == 1:
            self.gps_local = self.gps.copy()

    def reset(self) -> None:
        self._last_index = None

    # ------------------------------------------------------------------
    # 属性
    # ------------------------------------------------------------------
    @property
    def route_length(self) -> float:
        return float(self.arc[-1]) if self.arc.size else 0.0

    @property
    def start_xy(self) -> tuple[float, float]:
        if self.world.shape[0] == 0:
            return 0.0, 0.0
        return float(self.world[0, 0]), float(self.world[0, 1])

    # ------------------------------------------------------------------
    # 投影
    # ------------------------------------------------------------------
    def project_world(
        self, x: float, y: float, hint_index: int | None = None
    ) -> RouteProjection | None:
        if self.world.shape[0] == 0:
            return None
        point = np.array([float(x), float(y)], dtype=np.float64)
        if self.world.shape[0] == 1:
            return RouteProjection(
                x=float(self.world[0, 0]), y=float(self.world[0, 1]),
                index=0, s=0.0,
                distance=float(np.linalg.norm(point - self.world[0])),
                command=self.commands[0],
                tangent_yaw=float(self.world_yaw[0]) if self.world_yaw.size else 0.0,
            )
        hint = self._last_index if hint_index is None else int(hint_index)
        seg, t, dist, closest = project_point_to_polyline(
            point, self.world, hint=hint, window=80)
        s = float(self.arc[seg] + t * (self.arc[seg + 1] - self.arc[seg]))
        self._last_index = seg
        command = self.commands[min(seg, len(self.commands) - 1)]
        yaw = wrap_angle(self.world_yaw[min(seg, len(self.world_yaw) - 1)])
        return RouteProjection(
            x=float(closest[0]), y=float(closest[1]),
            index=int(seg), s=s, distance=float(dist),
            command=command, tangent_yaw=yaw,
        )

    def project_gps(
        self, gps: np.ndarray, hint_index: int | None = None
    ) -> RouteProjection | None:
        """把 GPS 点投影到路线；失败时返回 ``None``。"""
        arr = np.asarray(gps, dtype=np.float64).reshape(-1)
        if arr.size < 2 or self.gps.shape[0] == 0:
            return None
        if not np.all(np.isfinite(arr[:2])):
            return None
        if self.gps.shape[0] == 1:
            return self.project_world(self.world[0, 0], self.world[0, 1], hint_index)

        local = (np.array([arr[1], arr[0]], dtype=np.float64) - self.gps[0]) * self._scale
        hint = self._last_index if hint_index is None else int(hint_index)
        seg, t, dist, _ = project_point_to_polyline(
            local, self.gps_local, hint=hint, window=80)
        # 在对应的 GPS 线段上插值出世界坐标（吸附到路线的点，仅用于 s/index/command）。
        world_pt = (self.world[seg] + t * (self.world[seg + 1] - self.world[seg]))
        s = float(self.arc[seg] + t * (self.arc[seg + 1] - self.arc[seg]))
        self._last_index = seg
        command = self.commands[min(seg, len(self.commands) - 1)]
        yaw = wrap_angle(self.world_yaw[min(seg, len(self.world_yaw) - 1)])
        # 真实 GPS 位置的世界坐标 = 路线起点 + 局部米制偏移。
        # gps_local 与 world 折线同尺度同方向（_load 用两者弧长比定 _scale），
        # 因此 world[0] + local 即为测量位置，保留横向偏差供位姿估计使用。
        # 注意：obs.gps 是 (lat, lon, alt)，而 local 用 (arr[1], arr[0]) 转成
        # (lon, lat) 局部米制；world 是 (x≈lon方向, y≈lat方向)，故需还原顺序。
        raw_x = float(self.world[0, 0] + local[0])  # local[0] = lon 方向偏移
        raw_y = float(self.world[0, 1] + local[1])  # local[1] = lat 方向偏移
        return RouteProjection(
            x=float(world_pt[0]), y=float(world_pt[1]),
            index=int(seg), s=s, distance=float(dist),
            command=command, tangent_yaw=yaw,
            raw_x=raw_x, raw_y=raw_y,
        )

    # ------------------------------------------------------------------
    # ego 系路线点
    # ------------------------------------------------------------------
    def ego_route(
        self, state: EgoState, horizon_m: float = 35.0, step_m: float = 1.0,
        pose_alpha: float = 1.0,
    ) -> np.ndarray:
        """从当前投影位置开始，沿路线采样到 ``horizon_m`` 并转到 ego 系。

        ``pose_alpha`` 与 ``target_points`` 一致：1.0=原始 GPS 位姿，
        0.0=路线吸附点，0.5=折中。仅影响转 ego 系所用的位姿。
        """
        empty = np.zeros((0, 2), dtype=np.float32)
        if self.world.shape[0] == 0:
            return empty
        proj = self.project_world(state.x, state.y)
        if proj is None:
            return empty
        alpha = float(pose_alpha)
        if not np.isfinite(alpha):
            alpha = 1.0
        alpha = float(np.clip(alpha, 0.0, 1.0))
        x = float(proj.x) + alpha * (float(state.x) - float(proj.x))
        y = float(proj.y) + alpha * (float(state.y) - float(proj.y))
        horizon = max(1.0, float(horizon_m))
        step = max(0.2, float(step_m))
        count = max(2, int(horizon / step) + 1)
        s0 = proj.s
        queries = np.clip(
            s0 + np.arange(count, dtype=np.float64) * step, 0.0, self.route_length)
        world_pts = sample_polyline(self.world, queries)
        ego_pts = world_to_ego(world_pts, x, y, state.yaw)
        # 强制首点接近原点，便于控制器把 (0,0) 补成轨迹起点。
        if ego_pts.shape[0] > 0:
            ego_pts[0] = [0.0, 0.0]
        return np.asarray(ego_pts, dtype=np.float32)

    def target_points(
        self, state: EgoState, near_m: float = 10.0, far_m: float = 20.0,
        pose_alpha: float = 1.0,
    ) -> tuple[np.ndarray, np.ndarray]:
        """返回 AutoMoT 格式的 ``[cur_x, cur_y]`` / ``[next_x, next_y]``。

        ``pose_alpha`` 控制目标点使用的位姿：1.0=原始 GPS 位姿（默认，
        与旧行为一致）；0.0=路线吸附点（忽略定位漂移）；0.5=折中。
        仅影响 target_point，不改变 ego 位姿本身。
        """
        zero = np.zeros(2, dtype=np.float32)
        if self.world.shape[0] == 0:
            return zero.copy(), zero.copy()
        proj = self.project_world(state.x, state.y)
        if proj is None:
            return zero.copy(), zero.copy()
        alpha = float(pose_alpha)
        if not np.isfinite(alpha):
            alpha = 1.0
        alpha = float(np.clip(alpha, 0.0, 1.0))
        x = float(proj.x) + alpha * (float(state.x) - float(proj.x))
        y = float(proj.y) + alpha * (float(state.y) - float(proj.y))
        s0 = proj.s
        p_near = sample_polyline(self.world, min(s0 + float(near_m), self.route_length))
        p_far = sample_polyline(self.world, min(s0 + float(far_m), self.route_length))
        near = world_to_ego(p_near, x, y, state.yaw)
        far = world_to_ego(p_far, x, y, state.yaw)
        return np.asarray(near, dtype=np.float32), np.asarray(far, dtype=np.float32)

    def extended_to_parking_point(
        self,
        dest_x: float,
        dest_y: float,
        dest_z: float,
        ego_x: float,
        ego_y: float,
        stop_margin_m: float = 0.0,
        straight_overshoot_m: float = 2.5,
        gps_offset_m: float = 0.0,
        step_m: float = 0.5,
        origin_xy: tuple[float, float] | None = None,
        origin_yaw: float | None = None,
    ) -> 'RouteTracker | None':
        """Extend/rebuild the route from the current ego projection to a
        parking destination that lies beyond the nominal route end.

        Scene 6 can redirect from an occupied P0 to a later parallel bay
        (e.g. P1) while the published nominal route still ends at P0 in the
        parking strip.  The rebuilt polyline keeps the current driving lane
        until clear of the bay's rear boundary vehicle, then performs a
        smooth lateral merge and stops within the evaluator's 0.8 m
        destination radius.  GPS is regenerated with the tracker's existing
        metre/degree scale so projection keeps working.

        ``origin_xy``/``origin_yaw`` let the autonomous Scene6 search rebuild
        from the live ego pose after it has driven straight past the nominal
        route end in the driving lane (where route projection would otherwise
        snap back to the parked P0 endpoint).
        """
        try:
            if self.world.shape[0] < 2:
                return None
            if origin_xy is not None:
                proj_x, proj_y = float(origin_xy[0]), float(origin_xy[1])
                if origin_yaw is not None and math.isfinite(float(origin_yaw)):
                    yaw = float(origin_yaw)
                else:
                    yaw = float(self.world_yaw[-1]) if self.world_yaw.size else 0.0
                proj_index = -1
            else:
                proj = self.project_world(float(ego_x), float(ego_y))
                if proj is None:
                    return None
                proj_x, proj_y = float(proj.x), float(proj.y)
                yaw = float(proj.tangent_yaw)
                proj_index = int(proj.index)
            fx, fy = math.cos(yaw), math.sin(yaw)
            dx, dy = float(dest_x) - proj_x, float(dest_y) - proj_y
            along_raw = dx * fx + dy * fy
            if not math.isfinite(along_raw) or along_raw < 0.5:
                return None
            lat_x, lat_y = dx - along_raw * fx, dy - along_raw * fy
            along = along_raw - max(0.0, float(gps_offset_m))
            if along < 0.5:
                return None
            lateral = math.hypot(lat_x, lat_y)
            if lateral > 1e-6:
                ux, uy = lat_x / lateral, lat_y / lateral
            else:
                ux, uy = 0.0, 0.0
            # Stop slightly toward the driving lane from the bay centre:
            # still inside the 0.8 m completion radius, with margin.
            stop_shift = min(float(stop_margin_m), lateral * 0.5)
            alpha_stop = ((lateral - stop_shift) / lateral
                          if lateral > 1e-6 else 0.0)
            # Keep the early pre-shift small: shifting toward the parked
            # row by ~0.5 m while yaw-angled can clip a wider boundary
            # vehicle (S6-0169 collision at p1_rear_boundary).
            pre_frac = min(0.12, alpha_stop * 0.5)
            if along <= 8.0:
                pre_start = pre_end = 0.0
                pre_frac = 0.0
                # Short redirect: keep a short straight lead-in then a
                # continuous merge; the old zero-span branch jumped the
                # full lateral offset on the first 0.5 m step.
                merge_start = max(0.0, along * 0.15)
                merge_end = max(merge_start + 0.5, along - 1.0)
            else:
                pre_end = max(2.0, along - 14.5)
                pre_start = max(0.0, pre_end - 6.0)
                merge_start = max(pre_end + 0.5, along - 5.4)
                merge_end = max(merge_start + 0.5, along - 1.0)
            merge_len = max(0.5, merge_end - merge_start)

            def _smooth(t: float) -> float:
                t = max(0.0, min(1.0, t))
                return t * t * (3.0 - 2.0 * t)

            def _alpha(s: float) -> float:
                if lateral <= 1e-6:
                    return 0.0
                if s <= pre_start:
                    return 0.0
                if s <= pre_end:
                    return pre_frac * _smooth(
                        (s - pre_start) / max(1e-6, pre_end - pre_start))
                if s <= merge_start:
                    return pre_frac
                if merge_len <= 0.5:
                    return alpha_stop
                return pre_frac + (alpha_stop - pre_frac) * _smooth(
                    (s - merge_start) / merge_len)

            # Prefix of the existing route up to the current projection.
            if proj_index < 0:
                new_world = []
            else:
                idx = max(1, min(proj_index + 1,
                                 int(self.world.shape[0]) - 1))
                prefix = self.world[:idx].copy()
                new_world = [tuple(map(float, p)) for p in prefix]
            total_len = along + max(0.0, float(straight_overshoot_m))
            n_steps = max(1, int(math.ceil(total_len / max(0.1, float(step_m)))))
            path_xy = []
            for k in range(n_steps + 1):
                s = total_len * k / n_steps
                s_path = min(s, along)
                a = _alpha(s_path)
                px = proj_x + fx * s + lat_x * a
                py = proj_y + fy * s + lat_y * a
                if abs(s_path - along) < 1e-6:
                    # Exact abeam point for numerical determinism, then
                    # continue straight along the bay heading so short
                    # look-ahead controllers settle parallel to the bay.
                    extra = max(0.0, s - along)
                    gps_off = max(0.0, float(gps_offset_m))
                    px = (dest_x - ux * stop_shift - fx * gps_off
                          + fx * extra)
                    py = (dest_y - uy * stop_shift - fy * gps_off
                          + fy * extra)
                path_xy.append((px, py))
            # Avoid zero-length segment between prefix end and path start.
            for px, py in path_xy:
                if new_world:
                    lx, ly = new_world[-1]
                    if math.hypot(px - lx, py - ly) < 1e-4:
                        continue
                new_world.append((px, py))
            if len(new_world) < 2:
                return None
            yaws_deg = []
            for i in range(len(new_world)):
                if i + 1 < len(new_world):
                    ax, ay = new_world[i]
                    bx, by = new_world[i + 1]
                    seg_yaw = math.atan2(by - ay, bx - ax)
                else:
                    seg_yaw = yaw
                # Preserve curvature-free terminal heading for bay alignment.
                if i == len(new_world) - 1:
                    seg_yaw = yaw
                yaws_deg.append(math.degrees(seg_yaw))
            world_dicts = [
                {'x': float(x), 'y': float(y), 'z': 0.0,
                 'yaw': float(yaw_deg), 'command': 'LANEFOLLOW'}
                for (x, y), yaw_deg in zip(new_world, yaws_deg)
            ]
            gps_dicts = []
            if self.gps.shape[0] >= 2 and math.isfinite(float(self._scale)):
                scale = float(self._scale)
                if scale > 1e-6:
                    lon0, lat0 = float(self.gps[0, 0]), float(self.gps[0, 1])
                    wx0, wy0 = float(self.world[0, 0]), float(self.world[0, 1])
                    for x, y in new_world:
                        gps_dicts.append({
                            'lon': lon0 + (x - wx0) / scale,
                            'lat': lat0 + (y - wy0) / scale,
                            'z': float(dest_z) if math.isfinite(float(dest_z)) else 0.0,
                            'command': 'LANEFOLLOW',
                        })
            navigation = {'routes': {'dense': {
                'kind': 'dense', 'point_count': len(world_dicts),
                'world': world_dicts, 'gps': gps_dicts,
            }}, 'default_route': 'dense'}
            new_route = RouteTracker(navigation)
            if new_route.world.shape[0] < 2:
                return None
            return new_route
        except Exception:
            return None

    def remaining_distance(self, s: float) -> float:
        return max(0.0, self.route_length - float(s))

    def command_at(self, s: float) -> str:
        if not self.commands:
            return 'LANEFOLLOW'
        if self.arc.size < 2:
            return self.commands[0]
        idx = int(np.searchsorted(self.arc, float(s), side='right') - 1)
        idx = max(0, min(idx, len(self.commands) - 1))
        return self.commands[idx]


__all__ = ['RouteTracker', 'RouteProjection']
