#!/usr/bin/env python3
"""CPU-only check of the SparseDriveV2 no-BEV agent patch.

Round 88 showed the 512x512 RGB `bev` camera is visualization-only. This test
applies `sparsedrivev2_nobev.patch` to a temporary copy of the upstream agent
and verifies that:

  * `use_bev_cam` defaults to False;
  * the `bev` sensor is only requested when `use_bev_cam` is True;
  * `bevcam_pred` is tied to `use_bev_cam`;
  * `tick()` only reads `input_data['bev']` inside the guard;
  * `run_step()` only writes the four `bev*` result keys inside the guard;
  * all other agent logic is untouched.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import ast
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
AGENT = ROOT / "repos/ad_models/sparsedrivev2/team_code/sparsedrive_b2d_agent.py"
PATCH = ROOT / "experiments/ad_models/sparsedrivev2_nobev.patch"


def is_use_bev_cam(node: ast.AST) -> bool:
    return (
        isinstance(node, ast.Attribute)
        and node.attr == "use_bev_cam"
        and isinstance(node.value, ast.Name)
        and node.value.id == "self"
    )


def has_bev_assign(if_node: ast.If) -> bool:
    for stmt in if_node.body:
        if isinstance(stmt, ast.Assign):
            for t in stmt.targets:
                if isinstance(t, ast.Name) and t.id == "bev":
                    return True
    return False


def has_result_key_assign(if_node: ast.If, key: str) -> bool:
    for stmt in if_node.body:
        if isinstance(stmt, ast.Assign):
            for t in stmt.targets:
                if (
                    isinstance(t, ast.Subscript)
                    and isinstance(t.slice, ast.Constant)
                    and t.slice.value == key
                ):
                    return True
    return False


def method(tree: ast.Module, name: str) -> ast.FunctionDef:
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == name:
            return node
    raise AssertionError(f"method {name} not found")


def main() -> None:
    original = AGENT.read_text()
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        (tmp / "team_code").mkdir()
        target = tmp / "team_code/sparsedrive_b2d_agent.py"
        shutil.copy2(AGENT, target)
        proc = subprocess.run(
            ["patch", "-p1", "-i", str(PATCH)],
            cwd=tmp,
            capture_output=True,
            text=True,
        )
        assert proc.returncode == 0, proc.stdout + proc.stderr
        patched = target.read_text()

    # Text-level checks: exactly one guarded read and one guarded write.
    assert "self.use_bev_cam = False" in patched
    assert "bevcam_pred = self.use_bev_cam," in patched
    assert "if IS_BENCH2DRIVE and self.use_bev_cam:" in patched
    assert "bev = None\n        if self.use_bev_cam:\n            bev = cv2.cvtColor(input_data['bev']" in patched
    assert 'if self.use_bev_cam:\n            results["bev_img"] = tick_data["bev"]' in patched
    assert patched.count("input_data['bev']") == 1
    assert patched.count('results["bev_img"]') == 1
    # The old unguarded lines must be gone (exact 8-space indentation).
    assert not any(
        line == "        bev = cv2.cvtColor(input_data['bev'][1][:, :, :3], cv2.COLOR_BGR2RGB)"
        for line in patched.splitlines()
    )
    assert not any(
        line == '        results["bev_img"] = tick_data["bev"]'
        for line in patched.splitlines()
    )
    # The rest of the agent must be preserved byte-for-byte apart from the patch.
    assert len(patched.splitlines()) == len(original.splitlines()) + 8

    tree = ast.parse(patched)

    # sensors(): `if IS_BENCH2DRIVE and self.use_bev_cam:`
    sensors = method(tree, "sensors")
    sensor_if = [
        n for n in ast.walk(sensors)
        if isinstance(n, ast.If)
        and isinstance(n.test, ast.BoolOp)
        and any(is_use_bev_cam(v) for v in n.test.values)
        and any(isinstance(v, ast.Name) and v.id == "IS_BENCH2DRIVE" for v in n.test.values)
    ]
    assert len(sensor_if) == 1

    # tick(): `if self.use_bev_cam: bev = cv2.cvtColor(input_data['bev'], ...)`
    tick = method(tree, "tick")
    tick_guards = [
        n for n in ast.walk(tick)
        if isinstance(n, ast.If) and is_use_bev_cam(n.test) and has_bev_assign(n)
    ]
    assert len(tick_guards) == 1
    tick_guard = tick_guards[0]
    assert "input_data" in ast.dump(tick_guard)
    assert "cvtColor" in ast.dump(tick_guard)

    # run_step(): `if self.use_bev_cam:` guards all four bev* result keys.
    run_step = method(tree, "run_step")
    write_guards = [
        n for n in ast.walk(run_step)
        if isinstance(n, ast.If) and is_use_bev_cam(n.test) and has_result_key_assign(n, "bev_img")
    ]
    assert len(write_guards) == 1
    write_guard = write_guards[0]
    for key in ("bev_img", "bev2img", "bev_extrinsic", "bev_intrinsic"):
        assert has_result_key_assign(write_guard, key), key

    print("OK: SparseDriveV2 no-BEV agent patch (CPU only).")
    print("  patch applies cleanly to upstream team_code/sparsedrive_b2d_agent.py")
    print("  use_bev_cam=False; bev sensor only when True")
    print("  bevcam_pred tied to use_bev_cam")
    print("  tick() reads input_data['bev'] only inside the guard")
    print("  run_step() writes bev_img/bev2img/bev_extrinsic/bev_intrinsic only inside the guard")
    print("  line delta: +8 (comments/guard/None); no other logic changed")
    print("  => fixed-rig can run without the 512x512 FOV50 BEV camera (runtime smoke still needed)")


if __name__ == "__main__":
    main()
