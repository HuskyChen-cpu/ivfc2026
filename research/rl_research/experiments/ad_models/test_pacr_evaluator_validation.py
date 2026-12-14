#!/usr/bin/env python3
"""CPU-only PACR evaluator sensor-validation path check.

Confirms tools/evaluate.py -> queue -> runner -> leaderboard_evaluator.py calls
validate_sensor_configuration, and the default track is SENSORS. S7's 5 radar
therefore exceeds the 4-radar SENSORS limit. No CARLA/GPU.
"""
from __future__ import annotations

from pathlib import Path

SNAP = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/pacr/bench2drive_pacr")
ROOT = Path("/home/husky/IdeaProjects/ivfc2026/research/rl_research")


def main() -> None:
    evaluator = (SNAP / "leaderboard_evaluator.py").read_text()
    runner = (SNAP / "runner.py").read_text()
    wrapper = (SNAP / "agent_wrapper.py").read_text()
    agent = (SNAP / "diffad_agent.py").read_text()
    tools = (SNAP / "tools_evaluate.py").read_text()

    # Entry: tools/evaluate.py runs the queue, queue/runner launches evaluator.
    assert "from b2d_pacr.queue import execute" in tools
    assert 'EVALUATOR = B2D / "leaderboard/leaderboard/leaderboard_evaluator.py"' in runner
    assert '"--routes"' in runner and '"--agent"' in runner
    assert '"--track"' not in runner, "runner unexpectedly overrides track"
    assert 'CHALLENGE_TRACK_CODENAME="SENSORS"' in runner
    assert '"--checkpoint"' in runner

    # Evaluator: imports validation and calls it with agent/selected track.
    assert "from leaderboard.autoagents.agent_wrapper import" in evaluator
    assert "validate_sensor_configuration" in evaluator
    assert "validate_sensor_configuration(self.sensors, track, args.track)" in evaluator
    assert 'default=\'SENSORS\'' in evaluator
    assert "SensorConfigurationInvalid" in evaluator

    # Agent: DiffAD reports Track.SENSORS.
    assert "self.track = Track.SENSORS" in agent

    # Limits: SENSORS allows 8 cam / 2 lidar / 4 radar.
    assert "'sensor.camera.rgb': 8" in wrapper
    assert "'sensor.lidar.ray_cast': 2" in wrapper
    assert "'sensor.other.radar': 4" in wrapper
    assert "'sensor.other.radar': 2" in wrapper  # qualifier
    assert "Too many {} used!" in wrapper
    assert "Maximum number allowed is {}, but {} were requested." in wrapper

    # S7 fixed-rig counts.
    s7 = {"camera": 6, "lidar": 1, "radar": 5}
    assert s7["radar"] > 4
    assert s7["camera"] <= 8 and s7["lidar"] <= 2
    # Even MAP track uses SENSORS_LIMITS, so 5 radar still fails; only qualifier
    # tracks would be stricter (4 cameras / 1 lidar / 2 radar).
    assert "if agent_track in (Track.SENSORS_QUALIFIER, Track.MAP_QUALIFIER):" in wrapper
    assert "sensor_limits = SENSORS_LIMITS" in wrapper

    print("OK: PACR evaluator sensor-validation path (CPU only).")
    print("  tools/evaluate.py -> queue -> runner -> leaderboard_evaluator.py")
    print("  runner does not pass --track; evaluator default is SENSORS")
    print("  DiffAD track = Track.SENSORS; SENSORS max radar=4")
    print("  S7 6V+1L+5R -> 5 radar > 4 => SensorConfigurationInvalid")
    print("  no CARLA/GPU")


if __name__ == "__main__":
    main()
