#!/usr/bin/env python3
"""CPU-only cross-evaluator sensor-limit check for S7 fixed-rig.

Scans local Leaderboard / Bench2Drive / PACR agent wrappers and compares their
sensor caps with S7's 6 cameras + 1 LiDAR + 5 radar. No CARLA/GPU.
"""
from __future__ import annotations

import re
from pathlib import Path

BASE = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models")
WRAPPERS = {
    "leaderboard_0916": BASE / "leaderboard_0916/leaderboard/autoagents/agent_wrapper.py",
    "carla_garage": BASE / "carla_garage/leaderboard_autopilot/leaderboard/autoagents/agent_wrapper.py",
    "carla_garage_local": BASE / "carla_garage/leaderboard_autopilot/leaderboard/autoagents/agent_wrapper_local.py",
    "safedrive_b2d": BASE / "safedrive_vla/third_party/bench2drive/leaderboard/leaderboard/autoagents/agent_wrapper.py",
    "pacr": BASE / "pacr/bench2drive_pacr/agent_wrapper.py",
    "interfuser": BASE / "interfuser/leaderboard/leaderboard/autoagents/agent_wrapper.py",
}


def limits(text: str, sensor: str) -> list[int]:
    return sorted({int(v) for v in re.findall(
        r"['\"]" + re.escape(sensor) + r"['\"]\s*:\s*(\d+)", text)})


def main() -> None:
    s7 = {"camera": 6, "lidar": 1, "radar": 5}
    rows = []
    for name, path in WRAPPERS.items():
        assert path.exists(), path
        text = path.read_text(errors="ignore")
        cam = limits(text, "sensor.camera.rgb")
        lidar = limits(text, "sensor.lidar.ray_cast")
        radar = limits(text, "sensor.other.radar")
        assert radar, (name, "no radar limits")
        rows.append((name, cam, lidar, radar))

    # All major B2D/Leaderboard/PACR wrappers cap radar at 4 (SENSORS) and
    # 2 (QUALIFIER); InterFuser is older and caps at 2.
    for name, cam, lidar, radar in rows:
        assert max(radar) >= 4 if name != "interfuser" else max(radar) == 2, (name, radar)
        assert max(cam) >= 8 if name != "interfuser" else max(cam) >= 10, (name, cam)
        assert max(lidar) >= 2 if name != "interfuser" else max(lidar) >= 1, (name, lidar)
        assert s7["radar"] > max(radar), (name, radar)
        assert s7["camera"] <= max(cam), (name, cam)
        assert s7["lidar"] <= max(lidar), (name, lidar)

    # Only the radar count is a blocker across the major wrappers.
    assert all(s7["radar"] > max(r[3]) for r in rows)
    assert all(s7["camera"] <= max(r[1]) for r in rows)
    assert all(s7["lidar"] <= max(r[2]) for r in rows)

    print("OK: S7 sensor limits across local evaluators (CPU only).")
    for name, cam, lidar, radar in rows:
        print(f"  {name:18s} camera={cam} lidar={lidar} radar={radar}")
    print("  S7 fixed-rig: 6 cameras / 1 LiDAR / 5 radar")
    print("  blocker: 5 radar > every major wrapper's max 4 (InterFuser max 2)")
    print("  no CARLA/GPU")


if __name__ == "__main__":
    main()
