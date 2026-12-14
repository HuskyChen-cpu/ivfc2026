#!/usr/bin/env python3
"""CPU-only check of the LEAD S5 construction-type proxy patch.

The patch extends `distance_to_construction_site()` to count S5 props:
  * `static.prop.trafficcone01/02` as cones;
  * `static.prop.streetbarrier` as warning signs.

It keeps the native LEAD types and the "both classes present" rule. The test
applies the patch to a temporary copy, extracts the method via AST, and runs it
against stub actors.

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
SRC = Path("/home/husky/IdeaProjects/ivfc2026/PCLA/pcla_agents/transfuserv6/lead/expert/expert_base.py")
PATCH = ROOT / "experiments/ad_models/lead_construction_proxy.patch"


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
    def __init__(self, types: list[str], dists: list[float], scenario: str = "ConstructionObstacle") -> None:
        self.current_active_scenario_type = scenario
        self.previous_active_scenario_type = None
        self.static_inside_bev = [_Static(t, d) for t, d in zip(types, dists)]
        self.ego_location = _Ego()


def _extract_func(source: str):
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


def main() -> None:
    original = SRC.read_text()
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        rel = Path("pcla_agents/transfuserv6/lead/expert/expert_base.py")
        (tmp / rel).parent.mkdir(parents=True)
        shutil.copy2(SRC, tmp / rel)
        proc = subprocess.run(["patch", "-p1", "-i", str(PATCH)], cwd=tmp, capture_output=True, text=True)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        patched = (tmp / rel).read_text()

    assert len(patched.splitlines()) == len(original.splitlines()) + 7
    assert '"static.prop.trafficcone01"' in patched
    assert '"static.prop.trafficcone02"' in patched
    assert '"static.prop.streetbarrier"' in patched
    assert '"static.prop.constructioncone"' in patched
    assert '"static.prop.trafficwarning"' in patched
    assert "if num_cones > 0 and num_warning_traffic_signs > 0:" in patched

    fn = _extract_func(patched)

    assert fn(_Stub(["static.prop.trafficcone01", "static.prop.streetbarrier"], [30.0, 40.0])) == 35.0
    assert fn(_Stub(["static.prop.trafficcone02", "static.prop.streetbarrier"], [20.0, 30.0])) == 25.0
    assert fn(_Stub(["static.prop.constructioncone", "static.prop.trafficwarning"], [30.0, 40.0])) == 35.0
    assert fn(_Stub(["static.prop.trafficcone01"], [35.0])) == math.inf
    assert fn(_Stub(["static.prop.streetbarrier"], [35.0])) == math.inf
    assert fn(_Stub(["static.prop.trafficcone01", "static.prop.streetbarrier"], [30.0, 40.0], "InvadingTurn")) == math.inf

    print("OK: LEAD S5 construction-type proxy patch (CPU only).")
    print("  patch applies cleanly to expert_base.py; +7 lines")
    print("  S5: trafficcone01/02 -> cone; streetbarrier -> warning")
    print("  native constructioncone/trafficwarning preserved")
    print("  both classes required; only cone or only warning -> inf")
    print("  non-ConstructionObstacle scenario -> inf")
    print("  => teacher fork can trigger 25-50m slowdown; CARLA runtime still needed")


if __name__ == "__main__":
    main()
