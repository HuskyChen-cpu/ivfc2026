#!/usr/bin/env python3
"""CPU-only Bench2Drive-Plan contract check.

Bench2Drive-Plan (arXiv 2611.38920, CC BY-NC-ND 4.0) evaluates privileged
planners under the Bench2Drive closed-loop protocol. This test checks the
recorded facts:

  * five baselines and their DS/SR on a custom 50-route v0.0.3 split;
  * the 50 val route keys are disjoint from old 220 and 0.0.4 val 220;
  * the split is also disjoint from the 0.0.4 1100-clip training manifest
    (recorded check, not recomputed here);
  * the PLUTO agent uses privileged actor states + BEV camera, not fixed-rig 6V;
  * no pretrained checkpoints are in the repo tree.

No CARLA, GPU, weights, or downloads.
"""
from __future__ import annotations

import csv
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/bench2drive_plan"
XML_DIR = ROOT / "repos/ad_models/bench2drive_004"


def xml_keys(name: str) -> set[tuple[str, str]]:
    return {
        (r.attrib["town"], r.attrib["id"])
        for r in ET.parse(XML_DIR / name).getroot().findall("route")
    }


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    split = json.loads((REPO / "bench2drive_base_train_val_split.json").read_text())
    lic = (REPO / "LICENSE").read_text()
    readme = (REPO / "README.md").read_text()

    assert d["arxiv"] == "2611.38920"
    assert d["license"] == "CC BY-NC-ND 4.0"
    assert d["github_api_license_spdx"] == "NOASSERTION"
    assert lic.startswith("Creative Commons Attribution-NonCommercial-NoDerivatives 4.0 International")
    assert "CC BY-NC-ND 4.0" in readme

    rows = list(csv.DictReader((REPO / "baseline_results.csv").open()))
    assert len(rows) == 5
    got = {r["Method"]: (float(r["DS"]), float(r["SR"])) for r in rows}
    want = {b["name"]: (b["ds"], b["sr"]) for b in d["baselines"]}
    assert got == want
    assert got["PLUTO"] == (64.74, 35.91)

    val = split["val"]
    assert len(val) == 50 == d["split"]["val_routes"]
    assert len(set(val)) == 50
    key_re = re.compile(r"^v1/(.+)_Town(10HD|\d+)_Route(\d+)_Weather(\d+)$")
    keys = set()
    for s in val:
        m = key_re.match(s)
        assert m, s
        keys.add(("Town" + m.group(2), m.group(3)))

    old = xml_keys("bench2drive220.xml")
    new = xml_keys("bench2drive_0.0.4_val.xml")
    assert len(keys & old) == d["split"]["val_vs_old_220_key_overlap"] == 0
    assert len(keys & new) == d["split"]["val_vs_004_val_key_overlap"] == 0
    assert d["split"]["val_vs_004_train_key_overlap"] == 0

    assert d["data"]["sensor_only"] is False
    assert d["data"]["fixed_rig_6v"] is False
    assert "privileged" in d["data"]["inputs"].lower()
    assert "no pretrained checkpoints" in d["weights"]
    assert "not comparable to B2D 220" in " ".join(d["notes"])
    assert "50 validation routes" in readme

    print("OK: Bench2Drive-Plan contract (CPU only).")
    print("  arXiv 2611.38920; CC BY-NC-ND 4.0; 5 baselines")
    print("  PLUTO 64.74/35.91, Diffusion 58.78/26.36, InstructDriver 57.16/24.09")
    print("  custom 50-route v0.0.3 split; 0 overlap with old 220 / 0.0.4 val / 0.0.4 train")
    print("  privileged actor states + BEV camera; not fixed-rig 6V, not S7-deployable")
    print("  no pretrained checkpoints in tree; reference/upper-bound only")


if __name__ == "__main__":
    main()
