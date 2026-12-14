# -*- coding: utf-8 -*-
"""AutoMoT 官方 prompt 与 target-point 张量构造。

字符串格式严格复制自
``leaderboard/team_code/automot_utils.py::build_cleaned_prompt_and_modes``，
改动任何一个空格或小数位都会让 checkpoint 的 token 分布漂移。
"""
from __future__ import annotations

from typing import Any

import numpy as np


def _values(speed, target_point, next_target_point) -> tuple[float, float, float, float, float]:
    def _xy(value) -> tuple[float, float]:
        arr = np.asarray(value, dtype=np.float64).reshape(-1)
        if arr.size < 2:
            return 0.0, 0.0
        return float(arr[0]), float(arr[1])

    cur_x, cur_y = _xy(target_point)
    next_x, next_y = _xy(next_target_point)
    return float(speed), cur_x, cur_y, next_x, next_y


def build_prompt(
    speed: float,
    target_point: np.ndarray,
    next_target_point: np.ndarray,
) -> str:
    """生成官方文本 prompt。"""
    speed, cur_x, cur_y, next_x, next_y = _values(speed, target_point, next_target_point)
    return (
        f"Your current and next target point is ({cur_x:.6f}, {cur_y:.6f}), "
        f"({next_x:.6f}, {next_y:.6f}), and your current velocity is {speed:.2f} m/s. "
        "Predict the driving actions ( now, +1s, +2s) and plan the trajectory "
        "for the next 3 seconds."
    )


def target_point_tensor_values(
    speed: float, target_point: Any, next_target_point: Any
) -> list[float]:
    """返回 ``[speed, cur_x, cur_y, next_x, next_y]``，顺序与官方一致。"""
    return list(_values(speed, target_point, next_target_point))


__all__ = ['build_prompt', 'target_point_tensor_values']
