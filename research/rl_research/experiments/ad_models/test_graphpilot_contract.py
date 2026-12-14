#!/usr/bin/env python3
"""CPU-only GraphPilot × SimLingo contract check.

GraphPilot (WACV 2027, Apache-2.0) injects ego-centric CARLA scene graphs into
the SimLingo prompt during fine-tuning (SG10), then evaluates with the
unmodified SimLingo agent (graph-free test time).

Reported B2D: DS 87.4 -> 88.9, SR 0.72 -> 0.73.
No pre-trained SG10 checkpoint is advertised in the README; training requires
CARLA scene graphs + SimLingo fine-tuning.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/graphpilot")


def main() -> None:
    readme = (ROOT / "README.md").read_text()
    license_text = (ROOT / "LICENSE").read_text()
    simlingo = (ROOT / "SimLingo_README.md").read_text()
    patch = (ROOT / "SimLingo_training.patch").read_text()
    init = (ROOT / "graphpilot/__init__.py").read_text()

    assert "Apache License" in license_text
    assert "WACV 2027" in readme
    assert "2511.11266" in readme
    assert "SimLingo" in readme
    assert "Training-only conditioning" in readme
    assert "zero test-time latency or perception overhead" in readme
    assert "DS ↑: `87.4` → **`88.9`**" in readme
    assert "SR ↑: `0.72` → **`0.73`**" in readme

    assert "training-time scene-graph conditioning" in simlingo
    assert "graph-free test-time deployment" in simlingo
    assert "training.patch" in simlingo
    assert "scene_graph_fine_tuning.yaml" in simlingo
    assert "unmodified upstream `team_code/agent_simlingo.py`" in simlingo

    assert "scene_text_version" in patch
    assert "scene_graph_fine_tuning.yaml" in patch
    assert "scene_graph_paths" in patch

    assert "abstract_structural_object_nodes" in init
    assert "format_simlingo_driving_prompt" in init
    assert "scene_graph_to_prompt_short" in init
    assert "get_scene_graph_path" in init

    # The README describes trained checkpoints but does not link a pre-trained SG10 checkpoint.
    assert "trained checkpoints plug directly" in readme
    assert "huggingface" not in readme.lower()

    print("OK: GraphPilot x SimLingo contract (CPU only).")
    print("  Apache-2.0, WACV 2027, arXiv 2511.11266")
    print("  SG10: scene graph only during training; test-time uses unmodified SimLingo agent")
    print("  B2D: DS 87.4 -> 88.9, SR 0.72 -> 0.73")
    print("  requires SimLingo fine-tune + CARLA scene graphs; no pre-trained SG10 checkpoint")
    print("  FOV remains SimLingo 110 deg; fixed-rig 64.56 deg risk remains")


if __name__ == "__main__":
    main()
