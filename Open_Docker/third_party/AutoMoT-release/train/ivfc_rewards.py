"""IVFC GRPO 奖励函数（纯 Python，不依赖 torch / CARLA）。

设计原则：稀疏事件主导，进度/平滑性/jerk 只作为 shaping，且 shaping 的
幅度被 ``shaping_cap`` 限制，无法偷偷把一次碰撞/闯红灯洗白成正奖励。

事件名常量（与 CARLA rollout 侧上报的 event dict 对齐）：
    "collision"  碰撞
    "red_light"  闯红灯
    "arrival"    到达终点

``events`` 支持两种常见表达：
    {"collision": True, "arrival": False}
    ["collision", {"type": "arrival", "value": 1}]
"""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass, replace
from typing import Any, Mapping, Sequence

COLLISION = "collision"
RED_LIGHT = "red_light"
ARRIVAL = "arrival"


@dataclass(frozen=True)
class RewardConfig:
    """稀疏奖励权重与 shaping 系数。默认值即“稀疏主导”。"""

    collision: float = -1.0
    red_light: float = -1.0
    arrival: float = 1.0

    shaping_weight: float = 0.05  # 进度 shaping 系数，CLI 对应 --shaping-weight
    smoothness_weight: float = 0.01
    jerk_weight: float = 0.01
    step_cost: float = 0.0

    sparse_reward: bool = True
    shaping_cap: float = 0.25
    progress_clip: float = 1.0


def _clamp(x: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, x))


def _mean_sq(vectors: Sequence[Sequence[float]]) -> float:
    return sum(sum(x * x for x in v) for v in vectors) / len(vectors)


def _event_counts(events: Any) -> dict[str, float]:
    """把 dict / list / str 形式的事件归一化为 {事件名: 数值}。"""
    counts: dict[str, float] = {}
    if events is None:
        return counts

    if isinstance(events, Mapping):
        items = list(events.items())
    elif isinstance(events, str):
        items = [(events, 1)]
    elif isinstance(events, Iterable):
        items = []
        for event in events:
            if isinstance(event, str):
                items.append((event, 1))
            elif isinstance(event, Mapping):
                name = event.get("type", event.get("name", event.get("event")))
                if name is not None:
                    items.append((str(name), event.get("value", 1)))
            elif isinstance(event, (tuple, list)) and len(event) == 2:
                items.append((str(event[0]), event[1]))
    else:
        raise TypeError(f"不支持的 events 类型: {type(events)!r}")

    for name, value in items:
        name = str(name)
        try:
            num = float(value)
        except (TypeError, ValueError):
            num = 1.0 if value else 0.0
        counts[name] = counts.get(name, 0.0) + num
    return counts


def _action_vectors(actions: Any) -> list[tuple[float, ...]]:
    """把动作序列归一化为向量序列，支持标量 / 序列 / dict(steer, accel)。"""
    if not actions:
        return []
    vectors: list[tuple[float, ...]] = []
    for action in actions:
        if isinstance(action, Mapping):
            keys = [k for k in ("steer", "accel", "throttle", "brake") if k in action]
            vec = tuple(float(action[k]) for k in keys)
        elif isinstance(action, (int, float)):
            vec = (float(action),)
        elif isinstance(action, (tuple, list)):
            vec = tuple(float(x) for x in action)
        else:
            raise TypeError(f"不支持的 action 类型: {type(action)!r}")
        vectors.append(vec)
    return vectors


def reward_breakdown(
    events: Any,
    progress: float = 0.0,
    *,
    prev_progress: float | None = None,
    actions: Any = None,
    config: RewardConfig | None = None,
    **overrides: Any,
) -> dict[str, Any]:
    """返回奖励各分量，便于监控面板拆分展示。

    total = sparse + shaping
    sparse = w_collision*1[collision] + w_red_light*1[red_light] + w_arrival*1[arrival]
    shaping = w_shaping*(progress - prev_progress)
              - w_smooth*mean((a_t - a_{t-1})^2)
              - w_jerk*mean((a_t - 2a_{t-1} + a_{t-2})^2)
              - step_cost*num_steps
    当 sparse_reward=True 时 shaping 被截断到 [-shaping_cap, shaping_cap]。
    """
    cfg = config or RewardConfig()
    if overrides:
        overrides = dict(overrides)
        if "progress_weight" in overrides:  # 兼容旧命名
            overrides["shaping_weight"] = overrides.pop("progress_weight")
        cfg = replace(cfg, **overrides)

    counts = _event_counts(events)

    def flag(name: str) -> float:
        return 1.0 if counts.get(name, 0.0) > 0.0 else 0.0

    sparse = (
        cfg.collision * flag(COLLISION)
        + cfg.red_light * flag(RED_LIGHT)
        + cfg.arrival * flag(ARRIVAL)
    )

    p = _clamp(float(progress), -abs(cfg.progress_clip), abs(cfg.progress_clip))
    base = float(prev_progress) if prev_progress is not None else 0.0
    progress_r = cfg.shaping_weight * (p - base)

    vecs = _action_vectors(actions)
    smoothness = 0.0
    jerk = 0.0
    if len(vecs) >= 2:
        d1 = [tuple(b - a for a, b in zip(v, w)) for v, w in zip(vecs, vecs[1:])]
        smoothness = -cfg.smoothness_weight * _mean_sq(d1)
    if len(vecs) >= 3:
        d2 = [
            tuple(c - 2.0 * b + a for a, b, c in zip(v, w, z))
            for v, w, z in zip(vecs, vecs[1:], vecs[2:])
        ]
        jerk = -cfg.jerk_weight * _mean_sq(d2)

    step = -cfg.step_cost * len(vecs)
    raw_shaping = progress_r + smoothness + jerk + step
    shaping = (
        _clamp(raw_shaping, -abs(cfg.shaping_cap), abs(cfg.shaping_cap))
        if cfg.sparse_reward
        else raw_shaping
    )
    total = sparse + shaping

    return {
        "total": total,
        "sparse": sparse,
        "shaping": shaping,
        "raw_shaping": raw_shaping,
        "progress": progress_r,
        "smoothness": smoothness,
        "jerk": jerk,
        "step": step,
        "events": dict(counts),
    }


def reward(
    events: Any,
    progress: float = 0.0,
    *,
    prev_progress: float | None = None,
    actions: Any = None,
    config: RewardConfig | None = None,
    **overrides: Any,
) -> float:
    """IVFC GRPO 的单条轨迹奖励；稀疏主导，shaping 仅作引导。"""
    return float(
        reward_breakdown(
            events,
            progress,
            prev_progress=prev_progress,
            actions=actions,
            config=config,
            **overrides,
        )["total"]
    )
