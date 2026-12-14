#!/usr/bin/env python3
"""CPU-only check of the LEAD S5 CONSTRUCTION_MESHES patch.

`constants.CONSTRUCTION_MESHES` originally contains only:
  * static.prop.constructioncone
  * static.prop.trafficwarning

S5 uses `trafficcone01/02` + `streetbarrier`, which therefore miss the
`ConeAndTrafficWarning` semantic segmentation enhancement. The patch adds the
S5 types while keeping the native types and other mesh sets unchanged.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import ast
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
SRC = Path("/home/husky/IdeaProjects/ivfc2026/PCLA/pcla_agents/transfuserv6/lead/common/constants.py")
PATCH = ROOT / "experiments/ad_models/lead_construction_meshes.patch"
EXPERT_DATA = Path("/home/husky/IdeaProjects/ivfc2026/PCLA/pcla_agents/transfuserv6/lead/expert/expert_data.py")


def _set_assignment(source: str, name: str) -> set[str]:
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == name:
                    return set(ast.literal_eval(node.value))
    raise AssertionError(f"{name} assignment not found")


def main() -> None:
    original = SRC.read_text()
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        rel = Path("pcla_agents/transfuserv6/lead/common/constants.py")
        (tmp / rel).parent.mkdir(parents=True)
        shutil.copy2(SRC, tmp / rel)
        proc = subprocess.run(["patch", "-p1", "-i", str(PATCH)], cwd=tmp, capture_output=True, text=True)
        assert proc.returncode == 0, proc.stdout + proc.stderr
        patched = (tmp / rel).read_text()

    assert len(patched.splitlines()) == len(original.splitlines()) + 6
    construction = _set_assignment(patched, "CONSTRUCTION_MESHES")
    expected = {
        "static.prop.constructioncone",
        "static.prop.trafficwarning",
        "static.prop.trafficcone01",
        "static.prop.trafficcone02",
        "static.prop.streetbarrier",
    }
    assert construction == expected, construction

    # Other mesh sets must be unchanged.
    assert _set_assignment(patched, "EMERGENCY_MESHES") == _set_assignment(original, "EMERGENCY_MESHES")
    assert _set_assignment(patched, "BIKER_MESHES") == _set_assignment(original, "BIKER_MESHES")

    # The semantic segmentation path still consumes constants.CONSTRUCTION_MESHES.
    assert "constants.CONSTRUCTION_MESHES" in EXPERT_DATA.read_text()

    print("OK: LEAD S5 CONSTRUCTION_MESHES patch (CPU only).")
    print("  patch applies cleanly to common/constants.py; +6 lines")
    print("  CONSTRUCTION_MESHES = native + trafficcone01/02 + streetbarrier")
    print("  EMERGENCY_MESHES / BIKER_MESHES unchanged")
    print("  expert_data.py still uses constants.CONSTRUCTION_MESHES")
    print("  => S5 props can enter ConeAndTrafficWarning semantics; CARLA runtime still needed")


if __name__ == "__main__":
    main()
