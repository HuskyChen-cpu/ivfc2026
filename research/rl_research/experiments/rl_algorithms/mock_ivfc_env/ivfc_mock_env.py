"""Mock IVFC Gymnasium env (CPU-only).

This is NOT CARLA and NOT the official fixed-rig. It only mirrors the control
interface used by the IVFC agent: 3-D continuous action (throttle, brake,
steer) and a compact ego/route observation. The purpose is to unit-test RL
wiring, action post-processing and reward shaping before touching CARLA.

Observation (10,):
    [speed, lateral_error, heading_error, target_speed,
     target_x, target_y, prev_steer, prev_throttle, prev_brake, progress]

Action (3,):
    [throttle, brake, steer] in [0,1] x [0,1] x [-1,1]
    throttle/brake are made mutually exclusive by post-processing.

Dynamics: simple kinematic point-mass / lane-keeping toy. Not physically
faithful; do not tune real controllers on it.
"""
from __future__ import annotations

from typing import Any

import gymnasium as gym
import numpy as np


class IVFCConfig:
    dt: float = 0.1            # 10 Hz RL decision rate
    max_steps: int = 300       # 30 s
    target_speed: float = 6.0  # m/s
    max_speed: float = 12.0
    max_accel: float = 3.0
    max_decel: float = 5.0
    drag: float = 0.15
    lane_half_width: float = 2.0
    arrival_progress: float = 100.0
    steer_rate_limit: float = 0.2   # per step
    throttle_rate_limit: float = 0.25


class IVFCBellEnv(gym.Env):
    """Toy lane-keeping env with IVFC-like 3-D control."""

    metadata = {"render_modes": []}

    def __init__(self, config: IVFCConfig | None = None, seed: int | None = None):
        super().__init__()
        self.cfg = config or IVFCConfig()
        self._rng = np.random.default_rng(seed)
        self.observation_space = gym.spaces.Box(
            low=-np.inf, high=np.inf, shape=(10,), dtype=np.float32
        )
        self.action_space = gym.spaces.Box(
            low=np.array([0.0, 0.0, -1.0], dtype=np.float32),
            high=np.array([1.0, 1.0, 1.0], dtype=np.float32),
            dtype=np.float32,
        )
        self._state = None
        self._step = 0
        self._prev_action = np.zeros(3, dtype=np.float32)

    # ------------------------------------------------------------------
    def _obs(self) -> np.ndarray:
        s = self._state
        return np.array(
            [
                s["speed"],
                s["lateral"],
                s["heading"],
                self.cfg.target_speed,
                10.0,                      # target_x (lookahead)
                0.0,                       # target_y (straight toy road)
                self._prev_action[2],
                self._prev_action[0],
                self._prev_action[1],
                s["progress"],
            ],
            dtype=np.float32,
        )

    def _postprocess_action(self, action: np.ndarray) -> np.ndarray:
        a = np.asarray(action, dtype=np.float32).reshape(3)
        throttle = float(np.clip(a[0], 0.0, 1.0))
        brake = float(np.clip(a[1], 0.0, 1.0))
        steer = float(np.clip(a[2], -1.0, 1.0))
        # Mutual exclusion: whichever is larger wins.
        if throttle >= brake:
            brake = 0.0
        else:
            throttle = 0.0
        # Rate limits.
        throttle = float(
            np.clip(
                throttle,
                self._prev_action[0] - self.cfg.throttle_rate_limit,
                self._prev_action[0] + self.cfg.throttle_rate_limit,
            )
        )
        brake = float(
            np.clip(
                brake,
                self._prev_action[1] - self.cfg.throttle_rate_limit,
                self._prev_action[1] + self.cfg.throttle_rate_limit,
            )
        )
        steer = float(
            np.clip(
                steer,
                self._prev_action[2] - self.cfg.steer_rate_limit,
                self._prev_action[2] + self.cfg.steer_rate_limit,
            )
        )
        self._prev_action = np.array([throttle, brake, steer], dtype=np.float32)
        return self._prev_action

    # ------------------------------------------------------------------
    def reset(
        self, *, seed: int | None = None, options: dict[str, Any] | None = None
    ) -> tuple[np.ndarray, dict[str, Any]]:
        super().reset(seed=seed)
        if seed is not None:
            self._rng = np.random.default_rng(seed)
        self._step = 0
        self._prev_action = np.zeros(3, dtype=np.float32)
        self._state = {
            "speed": 3.0 + float(self._rng.uniform(-0.5, 0.5)),
            "lateral": float(self._rng.uniform(-0.3, 0.3)),
            "heading": float(self._rng.uniform(-0.05, 0.05)),
            "progress": 0.0,
        }
        return self._obs(), {"step": 0}

    def step(self, action: np.ndarray) -> tuple[np.ndarray, float, bool, bool, dict[str, Any]]:
        if self._state is None:
            raise RuntimeError("reset() must be called before step()")
        self._step += 1
        prev_action = self._prev_action.copy()
        a = self._postprocess_action(action)
        throttle, brake, steer = a
        s = self._state
        cfg = self.cfg

        accel = throttle * cfg.max_accel - brake * cfg.max_decel - cfg.drag * s["speed"]
        s["speed"] = float(np.clip(s["speed"] + accel * cfg.dt, 0.0, cfg.max_speed))
        s["heading"] = float(np.clip(s["heading"] + 0.6 * steer * cfg.dt, -0.8, 0.8))
        s["lateral"] = float(s["lateral"] + s["speed"] * np.sin(s["heading"]) * cfg.dt)
        prev_progress = s["progress"]
        s["progress"] = float(s["progress"] + s["speed"] * cfg.dt)

        off_road = abs(s["lateral"]) > cfg.lane_half_width
        arrival = s["progress"] >= cfg.arrival_progress
        terminated = bool(off_road or arrival)
        truncated = bool(self._step >= cfg.max_steps and not terminated)
        # Safety cost for constrained-RL experiments: entering the shoulder
        # band (|lateral| > 1.0 m) before the hard off-road threshold (2.0 m).
        # Kept separate from the reward so a cost-penalty/Lagrangian wrapper can
        # consume it without changing the base task.
        safety_cost = float(abs(s["lateral"]) > 1.0)

        progress_delta = s["progress"] - prev_progress
        speed_err = abs(s["speed"] - cfg.target_speed)
        reward = (
            1.0 * progress_delta
            - 0.2 * speed_err
            - 0.2 * abs(s["lateral"])
            - 0.05 * abs(steer)
            - 0.05 * abs(a[2] - prev_action[2])
            - 0.02 * abs(a[0] - prev_action[0])
            - 0.01
        )
        if off_road:
            reward -= 1.0
        if arrival:
            reward += 1.0

        info = {
            "step": self._step,
            "speed": s["speed"],
            "lateral": s["lateral"],
            "heading": s["heading"],
            "progress": s["progress"],
            "off_road": off_road,
            "arrival": arrival,
            "cost": safety_cost,
            "throttle": float(throttle),
            "brake": float(brake),
            "steer": float(steer),
        }
        return self._obs(), float(reward), terminated, truncated, info


def make_env(seed: int | None = None) -> IVFCBellEnv:
    return IVFCBellEnv(seed=seed)


if __name__ == "__main__":
    env = make_env(seed=0)
    obs, info = env.reset(seed=0)
    print("obs", obs.shape, obs.dtype, "info", info)
    total = 0.0
    for i in range(5):
        obs, r, term, trunc, info = env.step(env.action_space.sample())
        total += r
        print(i, "r", round(r, 3), "term", term, "trunc", trunc, "speed", round(info["speed"], 2))
    print("total", round(total, 3))
