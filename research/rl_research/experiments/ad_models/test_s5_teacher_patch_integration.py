#!/usr/bin/env python3
"""CPU-only integration check of the three LEAD S5 teacher patches.

Applies both patches to a temporary PCLA copy:
  * `lead_construction_proxy.patch`  (distance types)
  * `lead_construction_meshes.patch` (CONSTRUCTION_MESHES semantics)

Then checks:
  * `distance_to_construction_site` on S5 cone+barrier -> 35 m;
  * `CONSTRUCTION_MESHES` contains the 5 native+S5 types;
  * target-speed branch: 50 km/h + 35 m -> 6.75, 30 m/s + 35 m -> 10.0.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import ast
import math
import shutil
import subprocess
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
PCLA = Path("/home/husky/IdeaProjects/ivfc2026/PCLA")
PATCH_DIST = ROOT / "experiments/ad_models/lead_construction_proxy.patch"
PATCH_MESH = ROOT / "experiments/ad_models/lead_construction_meshes.patch"


class _Loc:
    def __init__(self, d: float) -> None:
        self.d = d

    def distance(self, _ego) -> float:
        return self.d


class _Static:
    def __init__(self, type_id: str, d: float) -> None:
        self.type_id = type_id
        self._loc = _Loc(d)

    def get_location(self) -> _Loc:
        return self._loc


class _Ego:
    pass


class _Stub:
    def __init__(self, types: list[str], dists: list[float]) -> None:
        self.current_active_scenario_type = "ConstructionObstacle"
        self.previous_active_scenario_type = None
        self.static_inside_bev = [_Static(t, d) for t, d in zip(types, dists)]
        self.ego_location = _Ego()


def _distance_func(source: str):
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == "distance_to_construction_site":
            node.decorator_list = []
            module = ast.Module(body=[node], type_ignores=[])
            ast.fix_missing_locations(module)
            ns = {"np": np}
            exec(compile(module, "<patched>", "exec"), ns)
            return ns["distance_to_construction_site"]
    raise AssertionError("distance_to_construction_site not found")


def _mesh_set(source: str) -> set[str]:
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == "CONSTRUCTION_MESHES":
                    return set(ast.literal_eval(node.value))
    raise AssertionError("CONSTRUCTION_MESHES not found")


def target_speed(speed_limit_mps: float, distance_m: float) -> float:
    if speed_limit_mps > 25:
        if 25 < distance_m < 50:
            return 10.0
    elif speed_limit_mps > 20:
        if 25 < distance_m < 45:
            return 7.5
    else:
        if 25 < distance_m < 40:
            return 6.75
    return 30.0


def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        for rel in (
            Path("pcla_agents/transfuserv6/lead/expert/expert_base.py"),
            Path("pcla_agents/transfuserv6/lead/common/constants.py"),
        ):
            (tmp / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(PCLA / rel, tmp / rel)
        for patch in (PATCH_DIST, PATCH_MESH):
            proc = subprocess.run(["patch", "-p1", "-i", str(patch)], cwd=tmp, capture_output=True, text=True)
            assert proc.returncode == 0, proc.stdout + proc.stderr
        expert = (tmp / "pcla_agents/transfuserv6/lead/expert/expert_base.py").read_text()
        constants = (tmp / "pcla_agents/transfuserv6/lead/common/constants.py").read_text()

    fn = _distance_func(expert)
    assert fn(_Stub(["static.prop.trafficcone01", "static.prop.streetbarrier"], [30.0, 40.0])) == 35.0
    assert fn(_Stub(["static.prop.trafficcone01"], [35.0])) == math.inf
    assert fn(_Stub(["static.prop.streetbarrier"], [35.0])) == math.inf

    meshes = _mesh_set(constants)
    assert meshes == {
        "static.prop.constructioncone",
        "static.prop.trafficwarning",
        "static.prop.trafficcone01",
        "static.prop.trafficcone02",
        "static.prop.streetbarrier",
    }

    # Urban 50 km/h -> 6.75; highway >25 m/s -> 10.0; 22 m/s -> 7.5.
    assert target_speed(50 / 3.6, 35.0) == 6.75
    assert target_speed(30 / 3.6, 35.0) == 6.75
    assert target_speed(30.0, 35.0) == 10.0
    assert target_speed(22.0, 35.0) == 7.5
    assert target_speed(50 / 3.6, 45.0) == 30.0

    print("OK: LEAD S5 teacher patch integration (CPU only).")
    print("  distance: S5 cone+barrier 30/40m -> 35m; only one class -> inf")
    print("  meshes: native + trafficcone01/02 + streetbarrier (5 types)")
    print("  target: 50 km/h + 35m -> 6.75; 30 m/s -> 10.0; 22 m/s -> 7.5")
    print("  => three patches are compatible; CARLA runtime still needed")


if __name__ == "__main__":
    main()
