#!/usr/bin/env python3
"""CPU-only GWMDriveVLA framework/B2D contract check.

GWMDriveVLA (arXiv 2611.40897, Apache-2.0 framework) is a unified harness for
multiple driving VLA families. This test checks the facts that matter for S7:

  * B2D closed loop is UniDriveVLA 2B Stage-3 on CARLA 0.9.15 and the old
    bench2drive220.xml with 220 expected routes;
  * MindDrive is offline inference only, not closed loop;
  * no weights are bundled;
  * component licenses are mixed (NVIDIA noncommercial, CC BY-NC);
  * the paper's corruption claims are recorded, not measured here.

No CARLA, GPU, weights, or downloads.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/gwmdrivevla"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    b2d = yaml.safe_load((REPO / "bench2drive_closed_loop.yaml").read_text())
    mind = yaml.safe_load((REPO / "minddrive_bench2drive_inference.yaml").read_text())
    mind_raw = (REPO / "minddrive_bench2drive_inference.yaml").read_text()
    weights = (REPO / "WEIGHTS_README.md").read_text()
    notices = (REPO / "THIRD_PARTY_NOTICES.md").read_text()
    model_zoo = (REPO / "MODEL_ZOO.md").read_text()
    lic = (REPO / "LICENSE").read_text()

    assert d["arxiv"] == "2611.40897"
    assert d["license"].startswith("Apache-2.0")
    assert lic.lstrip().startswith("Apache License")
    assert "Version 2.0" in lic

    assert b2d["DATA"]["NAME"] == "bench2drive"
    assert b2d["MODEL"]["NAME"] == "UniDriveVLA"
    assert b2d["MODEL"]["CHECKPOINT"] == "UniDriveVLA_Stage3_Bench2drive_2B.pt"
    assert b2d["MODEL"]["INTERVAL_SECONDS"] == 0.5
    assert b2d["EVALUATION"]["RUNTIME"] == "simulation"
    assert b2d["EVALUATION"]["SIMULATOR"] == "bench2drive"
    assert b2d["EVALUATION"]["MODE"] == "closed_loop"
    proto = b2d["EVALUATION"]["TASKS"][0]["PROTOCOLS"][0]
    assert proto["NAME"] == "official" and proto["EXPECTED_ROUTE_COUNT"] == 220
    assert b2d["SIMULATOR"]["NAME"] == "carla"
    assert b2d["SIMULATOR"]["VERSION"] == "0.9.15"
    assert b2d["CLOSED_LOOP"]["ROUTES"].endswith("bench2drive220.xml")
    assert b2d["CLOSED_LOOP"]["REPETITIONS"] == 1
    assert b2d["DATA"]["TASKS"]["planning"] == {
        "FUTURE_STEPS": 6,
        "INTERVAL_SECONDS": 0.5,
    }

    assert "Prediction export only; not an official MindDrive closed-loop reproduction." in mind_raw
    assert mind["RUN"]["MODE"] == "eval"
    assert mind["MODEL"]["NAME"] == "MindDrive"
    assert mind["MODEL"]["TRUST_CHECKPOINT"] is False
    assert "EVALUATION" not in mind
    assert "images" in mind["DATA"]["INPUTS"] and "calibration" in mind["DATA"]["INPUTS"]

    assert "Python 3.8" in model_zoo and "Python 3.10+" in model_zoo
    assert "No checkpoint" in weights
    assert "NVIDIA noncommercial" in notices
    assert "CC BY-NC 4.0" in notices

    assert len(d["integrations"]) == 9
    assert "ten VLA families" in d["paper_claim"]
    assert d["bench2drive"]["expected_route_count"] == 220
    assert d["bench2drive"]["routes"].startswith("bench2drive220.xml")
    assert d["weights"].startswith("none bundled")
    assert len(d["corruption_benchmark"]["conditions"]) == 4

    print("OK: GWMDriveVLA framework/B2D contract (CPU only).")
    print("  arXiv 2611.40897; framework Apache-2.0; 9 integrations in repo table")
    print("  B2D closed loop: UniDriveVLA 2B Stage-3, CARLA 0.9.15, old bench2drive220.xml, 220 routes")
    print("  MindDrive: offline inference only; Python 3.8 upstream vs 3.10+ framework")
    print("  no weights bundled; MindDrive NVIDIA NC + WAM-Flow CC BY-NC components")
    print("  corruption claims recorded, not measured")


if __name__ == "__main__":
    main()
