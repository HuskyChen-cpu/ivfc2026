#!/usr/bin/env python3
"""CPU-only check: Bench2Drive Dev10 belongs to the old 220, not 0.0.4.

B2D README: Dev10 is 10 clips selected from the official 220 routes for quick
development/ablation. This test checks whether those 10 route IDs are in the
old `bench2drive220.xml` or the new `bench2drive_0.0.4_val.xml`.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

BASE = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/bench2drive_004")
OLD = BASE / "bench2drive220.xml"
NEW = BASE / "bench2drive_0.0.4_val.xml"
DEV = BASE / "drivetransformer_bench2drive_dev10.xml"


def ids(path: Path) -> set[str]:
    return {r.get("id") for r in ET.parse(path).getroot().findall("route")}


def main() -> None:
    old = ids(OLD)
    new = ids(NEW)
    dev = ids(DEV)

    assert len(old) == 220
    assert len(new) == 220
    assert len(dev) == 10

    old_overlap = dev & old
    new_overlap = dev & new
    assert len(old_overlap) == 10
    assert len(new_overlap) == 0

    assert dev == {"17569", "2091", "25378", "25381", "25424",
                   "26405", "27494", "28198", "3255", "3514"}

    print("OK: Bench2Drive Dev10 overlap (CPU only).")
    print("  Dev10 routes: 10")
    print("  in old bench2drive220.xml: 10/10")
    print("  in 0.0.4 val: 0/10")
    print("  => Dev10 is an old-220 quick-dev subset; it cannot substitute 0.0.4 val")


if __name__ == "__main__":
    main()
