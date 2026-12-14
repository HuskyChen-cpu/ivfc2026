#!/usr/bin/env python3
"""CPU-only runtime check of LEAD `ActiveScenario` / `CarlaDataProvider`.

Imports the downloaded LEAD `carla_data_provider.py` with tiny stubs for CARLA,
beartype, and the route planner (no CARLA server, no GPU). Then verifies:
  * `InvadingTurn` extra_meta fields (first_cone/last_cone/offset/obstacles)
  * `ConstructionObstacle` extra_meta fields (first_actor/last_actor/direction/...)
  * `active_scenarios` / `get_current_scenario_memory` / `clean_current_active_scenario`
"""
from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

import numpy as np

SRC = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/lead_scenario_runner_src/carla_data_provider.py")


# --- stubs -----------------------------------------------------------------
class _Actor:
    def __init__(self, name="actor"):
        self.name = name
        self.is_alive = True

    def get_location(self):
        return _Location()


class _Location:
    x = y = z = 0.0


class _Transform:
    location = _Location()


class _Dummy:
    pass


def _beartype(fn=None, **kwargs):
    return fn if fn is not None else (lambda f: f)


def _install_stubs():
    carla = types.ModuleType("carla")
    for name in ["Actor", "Vehicle", "Location", "Transform", "Vector", "WeatherParameters", "VehicleLightState", "ActorAttributeType"]:
        setattr(carla, name, _Dummy if name not in ("Actor",) else _Actor)
    carla.command = types.SimpleNamespace()
    sys.modules["carla"] = carla

    agents = types.ModuleType("agents")
    nav = types.ModuleType("agents.navigation")
    grp = types.ModuleType("agents.navigation.global_route_planner")
    grp.GlobalRoutePlanner = _Dummy
    sys.modules["agents"] = agents
    sys.modules["agents.navigation"] = nav
    sys.modules["agents.navigation.global_route_planner"] = grp

    beartype = types.ModuleType("beartype")
    beartype.beartype = _beartype
    sys.modules["beartype"] = beartype


def load():
    _install_stubs()
    spec = importlib.util.spec_from_file_location("lead_cdp", SRC)
    module = importlib.util.module_from_spec(spec)
    sys.modules["lead_cdp"] = module
    spec.loader.exec_module(module)
    return module


def main() -> None:
    m = load()
    ActiveScenario = m.ActiveScenario
    CDP = m.CarlaDataProvider

    a = _Actor("first_cone")
    b = _Actor("last_cone")
    inv = ActiveScenario(
        "InvadingTurn",
        first_actor=a,
        last_actor=b,
        metadata=2.0,
        scenario_id=1,
        extra_meta={
            "obstacles": [a, b],
            "first_cone": a,
            "last_cone": b,
            "offset": 2.0,
        },
    )
    assert inv.meta["first_cone"] is a and inv.meta["last_cone"] is b
    assert inv.meta["offset"] == 2.0 and inv.meta["obstacles"] == [a, b]
    CDP.active_scenarios.append(inv)
    assert CDP.current_active_scenario_type() == "InvadingTurn"
    assert CDP.get_current_scenario_memory() is inv.meta
    CDP.clean_current_active_scenario()
    assert CDP.previous_active_scenario is inv and not CDP.active_scenarios

    c = _Actor("debris")
    d = _Actor("last_cone_obstacle")
    con = ActiveScenario(
        "ConstructionObstacle",
        first_actor=c,
        last_actor=d,
        metadata="right",
        scenario_id=2,
        extra_meta={
            "obstacles": [c, d],
            "first_actor": c,
            "last_actor": d,
            "direction": "right",
            "changed_route": False,
        },
    )
    assert con.meta["first_actor"] is c and con.meta["last_actor"] is d
    assert con.meta["direction"] == "right" and con.meta["changed_route"] is False
    CDP.active_scenarios.append(con)
    assert CDP.current_active_scenario_type() == "ConstructionObstacle"
    CDP.clean_current_active_scenario()
    assert not CDP.active_scenarios

    print("OK: LEAD ActiveScenario InvadingTurn/ConstructionObstacle meta + queue runtime check.")
    print("InvadingTurn meta keys:", sorted(inv.meta))
    print("ConstructionObstacle meta keys:", sorted(con.meta))


if __name__ == "__main__":
    main()
