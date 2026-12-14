#!/usr/bin/env python3
"""CPU-only SparseDriveV2 license surface audit (not legal advice).

Checks:
  * bench2drive LICENSE is MIT and byte-identical to upstream SparseDrive MIT;
  * main branch LICENSE is Apache-2.0;
  * HF model card/API has no license metadata;
  * READMEs have no license section.

No network, no weights, no CARLA/GPU.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/sparsedrivev2")


def main() -> None:
    b2d = (ROOT / "LICENSE").read_text()
    b2d_copy = (ROOT / "LICENSE_bench2drive.txt").read_text()
    main_lic = (ROOT / "LICENSE_main_apache.txt").read_text()
    upstream = (ROOT / "upstream_sparsedrive_LICENSE.txt").read_text()

    assert b2d.startswith("MIT License")
    assert "Copyright (c) 2024 swc-17" in b2d
    assert b2d == b2d_copy
    assert b2d == upstream
    assert "Apache License" in main_lic[:200]

    meta = json.loads((ROOT / "hf_model_metadata.json").read_text())
    card = meta.get("cardData") or {}
    assert "license" not in card, card
    assert all("license" not in str(t).lower() for t in (meta.get("tags") or []))
    assert meta.get("pipeline_tag") == "robotics"

    for name in ("hf_readme.md", "readme_bench2drive.md", "readme_main.md"):
        text = (ROOT / name).read_text().lower()
        assert "license" not in text, name

    source = (ROOT / "SOURCE.md").read_text()
    assert "byte-identical" in source
    assert "no license metadata" in source.lower()

    print("OK: SparseDriveV2 license surface (CPU only).")
    print("  B2D LICENSE: MIT (c) 2024 swc-17")
    print("  B2D LICENSE == upstream SparseDrive LICENSE (byte-identical)")
    print("  main LICENSE: Apache-2.0")
    print("  HF cardData: no license field")
    print("  HF tags: no license tag")
    print("  READMEs: no license section")
    print("  => code MIT is plausible; weight license is undeclared")


if __name__ == "__main__":
    main()
