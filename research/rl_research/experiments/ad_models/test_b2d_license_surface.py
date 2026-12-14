#!/usr/bin/env python3
"""CPU-only Bench2Drive license-surface audit.

There is a real conflict:

  * the official GitHub repo LICENSE is CC BY-NC-ND 4.0;
  * the Hugging Face dataset cards for the Base and 0.0.4 sets declare
    Apache-2.0 and say "All assets and code are under the Apache 2.0
    license unless specified otherwise";
  * Bench2Drive-Speed is separately tagged CC BY-NC-ND 4.0.

Safety decision: treat Base/0.0.4 data as CC BY-NC-ND until upstream
clarifies in writing. Do not redistribute, derive, or mix into training.
This test checks the recorded evidence only; it is not legal advice.

No CARLA, GPU, weights, or downloads.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/bench2drive_license"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    lic = (REPO / d["official_repo"]["license_file"]).read_text()
    base = (REPO / d["hf_datasets"]["rethinklab/Bench2Drive"]["readme"]).read_text()
    new = (REPO / d["hf_datasets"]["rethinklab/Bench2Drive-V0.0.4"]["readme"]).read_text()

    assert d["conflict"] is True
    assert d["official_repo"]["license_family"] == "CC BY-NC-ND 4.0"
    assert d["official_repo"]["github_license_api_spdx"] == "NOASSERTION"
    assert lic.startswith("Attribution-NonCommercial-NoDerivatives 4.0 International")
    assert "NonCommercial" in lic and "NoDerivatives" in lic

    for key, readme in [
        ("rethinklab/Bench2Drive", base),
        ("rethinklab/Bench2Drive-V0.0.4", new),
    ]:
        meta = d["hf_datasets"][key]
        assert meta["card_license"] == "apache-2.0"
        assert "license: apache-2.0" in readme
        assert "Apache 2.0 license unless specified otherwise" in readme

    assert d["hf_datasets"]["rethinklab/Bench2Drive-Speed"]["card_license"] == "cc-by-nc-nd-4.0"
    assert d["decision"].startswith("Treat base/0.0.4 data as CC BY-NC-ND")

    print("OK: Bench2Drive license-surface audit (CPU only).")
    print("  GitHub LICENSE: CC BY-NC-ND 4.0 (API says NOASSERTION)")
    print("  HF Base card:   apache-2.0")
    print("  HF 0.0.4 card:  apache-2.0")
    print("  HF Speed card:  cc-by-nc-nd-4.0")
    print("  conflict=True -> keep Base/0.0.4 restrictive until written clarification")
    print("  no redistribution/derivation/mixing into IVFC training")


if __name__ == "__main__":
    main()
