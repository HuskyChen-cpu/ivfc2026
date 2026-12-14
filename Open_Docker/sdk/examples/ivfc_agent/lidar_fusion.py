# -*- coding: utf-8 -*-
"""双帧 LiDAR 时间对齐/融合（P0-2 回补件，opt-in，默认不启用）。

官方 MOTAgent 的逻辑：每个 CARLA tick 只拿到半帧 LiDAR；把上一帧点云用
UKF/ego 位姿算出的相对变换转到当前帧，再与本帧拼接得到稠密点云。
本模块只依赖 numpy，坐标约定为 ego/CARLA：x 向前、y 向左、z 向上。
"""
from __future__ import annotations

import math
from typing import Any

import numpy as np


def normalize_angle(x: float) -> float:
    """与官方 automot_utils.normalize_angle 同语义，映射到 (-π, π]。"""
    value = float(x) % (2.0 * math.pi)
    return value - 2.0 * math.pi if value > math.pi else value


def _rotation_matrix(yaw: float) -> np.ndarray:
    c, s = math.cos(float(yaw)), math.sin(float(yaw))
    return np.array([[c, -s, 0.0], [s, c, 0.0], [0.0, 0.0, 1.0]], dtype=np.float64)


def relative_transform(prev_pose: Any, curr_pose: Any) -> tuple[np.ndarray, float]:
    """计算上一帧 ego → 当前帧 ego 的平移与转角。

    平移先在全局系相减，再用当前朝向的转置转到当前局部系；
    转角取两帧朝向之差并归一化。
    """
    px, py, pyaw = (float(v) for v in prev_pose[:3])
    cx, cy, cyaw = (float(v) for v in curr_pose[:3])
    delta = np.array([cx - px, cy - py, 0.0], dtype=np.float64)
    local_delta = _rotation_matrix(cyaw).T @ delta
    return local_delta, normalize_angle(cyaw - pyaw)


def align_lidar(points: np.ndarray, translation: Any, rot_diff: float) -> np.ndarray:
    """把点云从上一帧局部系转到当前帧局部系：R(Δθ)ᵀ(P - t)。"""
    pts = np.asarray(points, dtype=np.float64)
    if pts.ndim == 1:
        pts = pts.reshape(1, -1)
    if pts.size == 0:
        return pts
    trans = np.asarray(translation, dtype=np.float64).reshape(3)
    # SDK 点云是 (N, 4) = xyz + intensity；只旋转平移前 3 列，保留强度列。
    xyz = pts[:, :3]
    # p_curr = R(rot_diff)^T * p_prev - local_delta；平移不能再被旋转。
    aligned = (_rotation_matrix(rot_diff).T @ xyz.T).T - trans
    if pts.shape[1] > 3:
        return np.concatenate((aligned, pts[:, 3:]), axis=1)
    return aligned


def fuse_lidar(
    prev_points: np.ndarray | None,
    prev_pose: Any | None,
    curr_points: np.ndarray,
    curr_pose: Any,
) -> np.ndarray:
    """融合两帧；首帧或历史缺失时直接返回本帧点云。"""
    current = np.asarray(curr_points, dtype=np.float64)
    if current.ndim == 1:
        current = current.reshape(1, -1)
    if prev_points is None or prev_pose is None or np.asarray(prev_points).size == 0:
        return current
    translation, rot_diff = relative_transform(prev_pose, curr_pose)
    aligned = align_lidar(prev_points, translation, rot_diff)
    return np.concatenate((current, aligned), axis=0)


__all__ = ['normalize_angle', 'relative_transform', 'align_lidar', 'fuse_lidar']
