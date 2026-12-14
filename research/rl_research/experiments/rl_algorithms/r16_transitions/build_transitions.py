"""Synthetic r16-like transition builder (CPU, no real data).

The real r16 JSONL/features are on the remote workstation; this module only
defines and tests the transition/action/reward logic on synthetic rows. It does
NOT read or modify real r16 data.

Assumptions (explicit):
  - state: flattened 6x2 traj (12) + flattened 20x2 route (40) + optional token id
  - action: 3-D control derived from the first traj point (proxy, not logged)
  - reward: progress + speed proxy - steer smoothing (proxy, no collision labels)
  - done: last frame in a case or a frame gap > max_gap
"""
from __future__ import annotations

import argparse
import json
import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable

import numpy as np


@dataclass
class Transition:
    case_id: str
    frame_id: int
    state: np.ndarray
    action: np.ndarray
    reward: float
    next_state: np.ndarray
    done: bool
    info: dict[str, Any]


def _as_points(value: Any, n: int) -> np.ndarray:
    arr = np.asarray(value, dtype=np.float32)
    if arr.shape != (n, 2):
        raise ValueError(f"expected ({n},2), got {arr.shape}")
    if not np.isfinite(arr).all():
        raise ValueError("non-finite points")
    return arr


def derive_control(traj: np.ndarray, prev_steer: float = 0.0) -> np.ndarray:
    """Proxy 3-D action from the first waypoint (ego frame [x forward, y left])."""
    forward = float(traj[0, 0])
    lateral = float(traj[0, 1])
    # Aim at the first waypoint; scale to [-1,1] with a soft gain.
    steer = float(np.clip(-1.5 * lateral / max(abs(forward), 1.0), -1.0, 1.0))
    throttle = float(np.clip(forward / 3.0, 0.0, 1.0))
    brake = 0.0
    return np.array([throttle, brake, steer], dtype=np.float32)


def proxy_reward(prev_traj: np.ndarray, traj: np.ndarray,
                 action: np.ndarray, prev_steer: float) -> float:
    # Progress proxy: distance to the first waypoint; larger forward = faster.
    progress = float(traj[0, 0]) - float(prev_traj[0, 0])
    speed_proxy = float(np.clip(traj[0, 0] / 3.0, -1.0, 1.0))
    smooth = -abs(float(action[2]) - prev_steer)
    return float(0.1 * progress + 0.1 * speed_proxy + 0.05 * smooth)


def _token_id(token: Any) -> int:
    if isinstance(token, str):
        return sum(ord(c) for c in token) % 5
    if isinstance(token, (list, tuple)):
        return sum(_token_id(t) for t in token) % 5
    return 0


def build_episodes(rows: Iterable[dict[str, Any]], max_gap: int = 5):
    """Yield list[Transition] per case; skips malformed rows."""
    by_case: dict[str, list[dict[str, Any]]] = {}
    skipped = 0
    for row in rows:
        try:
            case = str(row["case_id"])
            frame = int(row["frame_id"])
            traj = _as_points(row["traj"], 6)
            route = _as_points(row["spatial_route_points"], 20)
        except (KeyError, ValueError, TypeError):
            skipped += 1
            continue
        by_case.setdefault(case, []).append(
            {"frame_id": frame, "traj": traj, "route": route,
             "token": row.get("decision_token", "")}
        )
    for case, frames in by_case.items():
        frames.sort(key=lambda r: r["frame_id"])
        ep: list[Transition] = []
        prev_steer = 0.0
        for i in range(len(frames) - 1):
            cur, nxt = frames[i], frames[i + 1]
            if nxt["frame_id"] - cur["frame_id"] > max_gap:
                if ep:
                    ep[-1].done = True
                    yield ep
                ep = []
                prev_steer = 0.0
                continue
            action = derive_control(cur["traj"], prev_steer)
            reward = proxy_reward(cur["traj"], nxt["traj"], action, prev_steer)
            state = np.concatenate([cur["traj"].reshape(-1), cur["route"].reshape(-1),
                                    np.array([_token_id(cur["token"])], dtype=np.float32)])
            next_state = np.concatenate([nxt["traj"].reshape(-1), nxt["route"].reshape(-1),
                                         np.array([_token_id(nxt["token"])], dtype=np.float32)])
            ep.append(Transition(case, cur["frame_id"], state, action, reward,
                                 next_state, False, {"gap": nxt["frame_id"] - cur["frame_id"]}))
            prev_steer = float(action[2])
        if ep:
            ep[-1].done = True
            yield ep
    # skipped count is attached via function attribute for the CLI
    build_episodes.skipped = skipped


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--jsonl", type=Path, default=None)
    parser.add_argument("--synthetic-cases", type=int, default=3)
    parser.add_argument("--synthetic-frames", type=int, default=12)
    parser.add_argument("--max-gap", type=int, default=5)
    args = parser.parse_args()

    if args.jsonl:
        rows = [json.loads(line) for line in args.jsonl.read_text().splitlines() if line.strip()]
        source = str(args.jsonl)
    else:
        rng = np.random.default_rng(0)
        rows = []
        for c in range(args.synthetic_cases):
            for f in range(args.synthetic_frames):
                traj = np.zeros((6, 2), dtype=np.float32)
                traj[:, 0] = np.arange(1, 7) * (1.0 + 0.05 * f)
                traj[:, 1] = np.linspace(0.0, 0.2 * np.sin(f / 3), 6)
                route = np.zeros((20, 2), dtype=np.float32)
                route[:, 0] = np.arange(1, 21) * 2.0
                route[:, 1] = np.linspace(0.0, 0.5 * np.sin(f / 5), 20)
                rows.append({"case_id": f"S{c}", "frame_id": f,
                             "decision_token": "constant+straight", "traj": traj.tolist(),
                             "spatial_route_points": route.tolist()})
        source = f"synthetic({args.synthetic_cases}x{args.synthetic_frames})"

    episodes = list(build_episodes(rows, max_gap=args.max_gap))
    transitions = [t for ep in episodes for t in ep]
    if not transitions:
        raise SystemExit("no transitions built")
    actions = np.stack([t.action for t in transitions])
    rewards = np.array([t.reward for t in transitions])
    print(f"source={source} episodes={len(episodes)} transitions={len(transitions)} "
          f"skipped={getattr(build_episodes, 'skipped', 0)} state_dim={transitions[0].state.shape[0]}")
    print(f"action_min={actions.min(axis=0).round(3)} action_max={actions.max(axis=0).round(3)}")
    print(f"reward_mean={rewards.mean():.4f} reward_min={rewards.min():.4f} reward_max={rewards.max():.4f} "
          f"done={sum(t.done for t in transitions)}")
    print("OK")


if __name__ == "__main__":
    main()
