#!/usr/bin/env python3
"""CPU-only InteractVLA paper/contract check.

InteractVLA (arXiv 2612.14504) reports B2D DS 91.13 / SR 76.27 via imagined
interaction, but code/weights are not released and training uses 32xA100.
No code, weights, CARLA, or GPU is used.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/interactvla"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())

    assert d["arxiv"] == "2612.14504"
    assert d["venue"].startswith("arXiv preprint")
    assert d["code"] is None and d["weights"] is None
    assert "code/weights license not declared" in d["license"]
    assert "Asymmetric Action-Transition Dual Transformer" in d["method"]
    assert "GRPO" in d["method"]

    b = d["bench2drive"]
    assert "does not pin" in b["protocol"]
    assert b["runs"] == 3
    assert b["ds"] == 91.13 and b["ds_std"] == 0.14
    assert b["sr_pct"] == 76.27 and b["sr_std"] == 0.67
    assert b["efficiency"] == 254.6
    assert b["comfort"] == 37.02

    n = d["navsim"]
    assert n["v1_pdms"] == 93.2
    assert n["v2_navtest_epdms"] == 91.7
    assert n["navhard_epdms"] == 41.2
    assert n["continued_5s_pdms"] == 88.3

    c = d["comparisons_in_paper"]
    assert c["LinkVLA"] == {"ds": 91.01, "sr_pct": 74.55}
    assert c["BLUE"] == {"ds": 90.58, "sr_pct": 76.18}
    assert "32x NVIDIA A100 40GB" in d["training"]

    notes = " ".join(d["notes"])
    assert "+0.12 over LinkVLA" in notes
    assert "no public code/weights" in notes
    assert "paper-only watchlist" in notes

    print("OK: InteractVLA paper contract (CPU only).")
    print("  arXiv 2612.14504; imagined interaction + GRPO; no code/weights")
    print("  B2D official 220 (unpinned): DS 91.13 +/-0.14, SR 76.27 +/-0.67%")
    print("  LinkVLA 91.01/74.55, BLUE 90.58/76.18; not a decisive SR lead")
    print("  NAVSIM 93.2 PDMS; 5s 88.3; Stage III 32xA100")
    print("  watchlist only; not S7-deployable")


if __name__ == "__main__":
    main()
