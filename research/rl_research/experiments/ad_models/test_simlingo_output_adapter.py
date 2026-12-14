#!/usr/bin/env python3
"""CPU-only SimLingo output adapter check.

SimLingo's CARLA agent returns:
  * `pred_speed_wps`: 10x2 ego-frame positions at 0.25 s (2.5 s);
  * `pred_route`: 20x2 route points for steering;
  * `language`.

AutoMoT needs 6x2 at 0.5 s. The speed waypoints are already a 0.25 s
trajectory, so sample indices [1,3,5,7,9] for 0.5..2.5 s and extrapolate the
3.0 s point. Do not use the 20 route points as the 6x2 trajectory; the route
is a steering reference and may have a different spacing.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/PCLA/pcla_agents/simlingo")
AGENT = ROOT / "agent_simlingo.py"
ADAPTOR = ROOT / "simlingo_training/models/adaptors/adaptors.py"
CONFIG = ROOT / "config_simlingo_base.py"


def speed_wps_to_6x2(speed_wps: np.ndarray) -> np.ndarray:
    """10x2 @0.25 s -> 6x2 @0.5 s, with a linear 3.0 s extrapolation."""
    speed_wps = np.asarray(speed_wps, dtype=np.float64)
    assert speed_wps.shape == (10, 2), speed_wps.shape
    base = speed_wps[[1, 3, 5, 7, 9]]
    extra = base[-1] + (base[-1] - base[-2])
    return np.vstack([base, extra])


def main() -> None:
    agent = AGENT.read_text()
    adaptor = ADAPTOR.read_text()
    config = CONFIG.read_text()

    assert "pred_speed_wps, pred_route, language = self.model(model_input)" in agent
    assert "speed_waypoints = speed_waypoints[0].data.cpu().numpy()" in agent
    assert "desired_speed = np.linalg.norm(speed_waypoints[half_second - 2] - speed_waypoints[one_second - 2]) * 2.0" in agent
    assert "one_second = int(self.config.carla_fps // (self.config.wp_dilation * self.config.data_save_freq))" in agent
    assert "route_interp = self.interpolate_waypoints(route_waypoints.squeeze())" in agent

    assert "self.future_speed_waypoints = 10" in adaptor
    assert "self.future_waypoints = 20" in adaptor
    assert "speed_wps_mode" in adaptor and "2d" in adaptor

    assert "self.carla_fps = 20" in config
    assert "self.wp_dilation = 1" in config
    assert "self.data_save_freq = 5" in config

    # 20 // (1 * 5) = 4 -> one second is index 4; half second is 2.
    one_second = 20 // (1 * 5)
    half_second = one_second // 2
    assert (one_second, half_second) == (4, 2)

    # Constant 8 m/s: 2 m per 0.25 s step. 0.5 s samples are 4,8,...,20;
    # the 3.0 s extrapolation is 24.
    x = np.arange(2.0, 21.0, 2.0)
    speed_wps = np.stack([x, np.zeros_like(x)], axis=1)
    traj = speed_wps_to_6x2(speed_wps)
    assert traj.shape == (6, 2)
    assert np.allclose(np.diff(traj[:, 0]), 4.0)
    assert np.isclose(traj[-1, 0], 24.0)

    # Curved path: shape/continuity only; sign is preserved.
    y = 0.05 * x**2
    curved = np.stack([x, y], axis=1)
    curved_traj = speed_wps_to_6x2(curved)
    assert curved_traj.shape == (6, 2)
    assert np.all(np.isfinite(curved_traj))
    assert np.allclose(curved_traj[:5], curved[[1, 3, 5, 7, 9]])
    assert np.allclose(curved_traj[5], curved_traj[4] + (curved_traj[4] - curved_traj[3]))
    assert curved_traj[0, 0] == 4.0 and curved_traj[-1, 0] == 24.0

    print("OK: SimLingo output adapter (CPU only).")
    print("  speed_wps 10x2 @0.25s -> 6x2 @0.5s (indices 1,3,5,7,9 + 3.0s extrapolation)")
    print("  route 20x2 is for steering, not the 6x2 trajectory")
    print("  control_pid uses speed_wps[0]/[2] -> desired speed")
    print("  preserve raw y; sign smoke required before CARLA")


if __name__ == "__main__":
    main()
