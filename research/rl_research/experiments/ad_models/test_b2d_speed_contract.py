#!/usr/bin/env python3
"""CPU-only Bench2Drive-Speed interface/license check.

Bench2Drive-Speed adds:
  * target-speed conditioning (km/h) and overtake/follow commands;
  * 2,100 CARLA scenarios;
  * `get_planned_speed()` (km/h or None) and `set_overtake(bool)`;
  * route-level speed_config segments normalized to route length;
  * TCP-Speed baseline: km/h -> m/s (/3.6), /12 normalization, overtake one-hot.

License: CC-BY-NC-ND -> evaluation/research only; no derivatives, no
redistribution, no training mix.

S7 `ModelInput` has current speed (m/s) but no target_speed/overtake fields,
so using this benchmark needs an interface extension.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
REPO = ROOT / "rl_research/repos/ad_models/bench2drive_speed"
CONTRACTS = ROOT / "sdk/examples/ivfc_agent/contracts.py"


def main() -> None:
    readme = (REPO / "README.md").read_text()
    agent = (REPO / "autonomous_agent.py").read_text()
    route = (REPO / "route_speed.py").read_text()
    tcp = (REPO / "tcp_b2d_speed_agent.py").read_text()
    metric = (REPO / "speed_metric_new.py").read_text()
    contracts = CONTRACTS.read_text()

    assert "2,100 CARLA driving scenarios" in readme
    assert "CC-BY-NC-ND" in readme
    assert "target speed" in readme and "overtake" in readme
    assert "get_planned_speed()" in readme
    assert "do_overtake" in readme

    assert "def get_planned_speed" in agent
    assert "def set_speed_plan" in agent
    assert "def set_overtake" in agent
    assert "self.do_overtake = False" in agent
    assert "nearest_speed" in agent and "min_dist" in agent

    assert "def build_speed_plan_from_xml" in route
    assert "start_d = seg[\"start\"] * total_length" in route
    assert "target_speeds[i] = 30.0" in route
    assert "SpeedPlanNode" in route

    assert "planned_speed = self.get_planned_speed()" in tcp
    assert "planned_speed = planned_speed / 3.6" in tcp
    assert "planned_speed = planned_speed / 12." in tcp
    assert "self.do_overtake = int(self.do_overtake)" in tcp
    assert "assert self.do_overtake in [0, 1]" in tcp

    assert "FPS = 10.0" in metric
    assert "FOLLOW_TOLERANCE = 0.75" in metric
    assert "speed_config" in metric
    assert "target_speed" in metric

    assert "class ModelInput" in contracts
    assert "speed: float = 0.0" in contracts
    assert "target_speed" not in contracts
    assert "overtake" not in contracts

    print("OK: Bench2Drive-Speed contract (CPU only).")
    print("  2,100 scenarios; target speed km/h + overtake/follow; CC-BY-NC-ND")
    print("  get_planned_speed() -> km/h or None; set_overtake(bool)")
    print("  route_speed: normalized segments * route length; default 30 km/h")
    print("  TCP: km/h -> m/s (/3.6), /12 normalization, overtake one-hot")
    print("  S7 ModelInput has current speed only; no target_speed/overtake -> extension needed")


if __name__ == "__main__":
    main()
