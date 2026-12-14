#!/usr/bin/env python3
"""CPU-only check of S7 route-command -> ORION/MindDrive one-hot mapping.

Sources (read-only):
  * CARLA `RoadOption` values:
    scenario_runner_0916/srunner/tests/carla_mocks/agents/navigation/local_planner.py
      VOID=-1, LEFT=1, RIGHT=2, STRAIGHT=3, LANEFOLLOW=4,
      CHANGELANELEFT=5, CHANGELANERIGHT=6
  * ORION/MindDrive `command2hot()`:
      if command < 0: command = 4
      command -= 1
      one_hot[command] = 1

AutoMoT `ModelInput.command` is a **string** (`'LANEFOLLOW'`, `'LEFT'`, ...),
so it must be converted to the integer RoadOption value before being passed to
`command2hot()`. Passing the string directly raises TypeError; passing the
wrong map (e.g. LANEFOLLOW->1) silently produces a LEFT one-hot.

No CARLA, no torch, no model weights.
"""
from __future__ import annotations

import ast
from pathlib import Path

import numpy as np

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
ROAD_OPTION_SRC = (
    ROOT
    / "rl_research/repos/ad_models/scenario_runner_0916"
    / "srunner/tests/carla_mocks/agents/navigation/local_planner.py"
)

# Fallback if the mock file is unavailable; values match CARLA RoadOption.
EXPECTED = {
    "VOID": -1,
    "LEFT": 1,
    "RIGHT": 2,
    "STRAIGHT": 3,
    "LANEFOLLOW": 4,
    "CHANGELANELEFT": 5,
    "CHANGELANERIGHT": 6,
}


def read_road_option(path: Path) -> dict[str, int]:
    """Extract integer assignments from the local `class RoadOption(Enum)`."""
    tree = ast.parse(path.read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef) and node.name == "RoadOption":
            values: dict[str, int] = {}
            for item in node.body:
                if not (
                    isinstance(item, ast.Assign)
                    and len(item.targets) == 1
                    and isinstance(item.targets[0], ast.Name)
                ):
                    continue
                value_node = item.value
                sign = 1
                if (
                    isinstance(value_node, ast.UnaryOp)
                    and isinstance(value_node.op, ast.USub)
                    and isinstance(value_node.operand, ast.Constant)
                    and isinstance(value_node.operand.value, int)
                ):
                    sign = -1
                    value_node = value_node.operand
                if isinstance(value_node, ast.Constant) and isinstance(value_node.value, int):
                    values[item.targets[0].id] = sign * int(value_node.value)
            return values
    raise AssertionError(f"RoadOption class not found in {path}")


def command2hot(command: int, max_dim: int = 6) -> np.ndarray:
    """Exact ORION/MindDrive `command2hot()` semantics."""
    if command < 0:
        command = 4
    command -= 1
    one_hot = np.zeros(max_dim, dtype=np.float64)
    one_hot[command] = 1.0
    return one_hot


def main() -> None:
    if ROAD_OPTION_SRC.exists():
        road_option = read_road_option(ROAD_OPTION_SRC)
    else:
        road_option = dict(EXPECTED)
    assert road_option == EXPECTED, road_option

    # String -> int mapping used by the S7 adapter.
    command_map = {name: value for name, value in road_option.items() if value > 0}
    assert command_map["LEFT"] == 1
    assert command_map["RIGHT"] == 2
    assert command_map["STRAIGHT"] == 3
    assert command_map["LANEFOLLOW"] == 4

    # Every CARLA command 1..6 must produce a distinct one-hot index value-1.
    seen = {}
    for name, value in command_map.items():
        one_hot = command2hot(value)
        idx = int(np.argmax(one_hot))
        assert one_hot.sum() == 1.0
        assert idx == value - 1, (name, value, idx)
        seen[idx] = name
    assert seen == {
        0: "LEFT",
        1: "RIGHT",
        2: "STRAIGHT",
        3: "LANEFOLLOW",
        4: "CHANGELANELEFT",
        5: "CHANGELANERIGHT",
    }, seen

    # The old wrong map LANEFOLLOW->1 silently becomes LEFT (index 0).
    wrong = command2hot(1)
    assert int(np.argmax(wrong)) == 0
    assert seen[int(np.argmax(wrong))] == "LEFT"

    # The real ModelInput.command is a string; direct use raises TypeError.
    try:
        command2hot("LANEFOLLOW")  # type: ignore[arg-type]
    except TypeError:
        string_fails = True
    else:
        string_fails = False
    assert string_fails

    print("OK: S7 command mapping (CPU only).")
    print("  RoadOption:", road_option)
    print("  string->int:", command_map)
    for value in range(1, 7):
        print(f"  {value} -> one-hot index {value - 1}")
    print("  wrong LANEFOLLOW->1 would silently mean LEFT (index 0)")
    print("  direct command2hot('LANEFOLLOW') raises TypeError")


if __name__ == "__main__":
    main()
