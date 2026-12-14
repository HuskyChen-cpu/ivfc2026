#!/usr/bin/env python3
"""CPU-only S7 6V readiness scorecard.

Consolidates the prior rounds into a decision table:

  * AlignDrive: primary (MIT, full wheels, preprocess/output done; checkpoint size/VRAM unknown);
  * SparseDriveV2: conditional (code MIT, full wheels, but weight license undeclared);
  * HiP-AD: hold (FA2.7 has no torch1.13 wheel and is an import-time hard dependency).

This test reads the recorded facts/metadata; it does not run models/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")


def main() -> None:
    score = json.loads((ROOT / "experiments/ad_models/s7_6v_readiness.json").read_text())
    wheel = json.loads((ROOT / "experiments/ad_models/s7_6v_wheel_metadata.json").read_text())
    ckpt = json.loads((ROOT / "experiments/ad_models/s7_6v_checkpoint_metadata.json").read_text())

    models = score["models"]
    assert models["aligndrive"]["tier"] == "primary"
    assert models["sparsedrivev2"]["tier"] == "conditional"
    assert models["hipad"]["tier"] == "hold"
    assert "AlignDrive primary" in score["recommendation"]

    # AlignDrive: MIT + full wheel stack + unknown Drive size.
    ad_readme = (ROOT / "repos/ad_models/aligndrive/README.md").read_text()
    assert "MIT" in ad_readme
    assert "Google Drive" in ad_readme
    ad_env = (ROOT / "notes/ad_models/ALIGNDRIVE_ENV.md").read_text()
    assert "flash-attn 2.3.2" in ad_env
    assert "cu116/torch1.13" in ad_env
    assert wheel["flash_attn"]["2.3.2-cu116-torch1.13-abiFALSE-cp38"]["size_bytes"] == 30617190

    # SparseDriveV2: code MIT, weights exist, weight license undeclared.
    sd_audit = (ROOT / "notes/ad_models/SPARSEDRIVEV2_LICENSE_AUDIT.md").read_text()
    assert "weight license is undeclared" in sd_audit.lower()
    assert ckpt["sparsedrivev2"]["stage2"]["size_bytes"] == 887103732
    sd_req = (ROOT / "repos/ad_models/sparsedrivev2/requirement.txt").read_text().lower()
    assert "flash" not in sd_req

    # HiP-AD: FA hard dependency + no torch1.13 wheel + checkpoint exists.
    hipad_req = (ROOT / "repos/ad_models/hipad/requirements.txt").read_text()
    assert "flash-attn==2.7.0.post2" in hipad_req
    assert wheel["flash_attn"]["2.7.0.post2"]["torch1_13_asset"] is False
    hipad_fa = (ROOT / "notes/ad_models/HIPAD_FLASH_DEPENDENCY.md").read_text().lower()
    assert "import-time" in hipad_fa
    assert "fa2.3.2" in models["hipad"]["env"].lower()
    assert "FA2.3.2 fallback smoke" in models["hipad"]["blockers"]
    assert ckpt["hipad"]["size_bytes"] == 1173535966

    # All three have the same completed input/output work.
    for name in ("aligndrive", "sparsedrivev2", "hipad"):
        assert "preprocess" in models[name]["input"]
        assert "controller" in models[name]["output"]
        assert "CARLA" in models[name]["blockers"]

    print("OK: S7 6V readiness scorecard (CPU only).")
    print("  tier          model            blockers")
    for name in ("aligndrive", "sparsedrivev2", "hipad"):
        m = models[name]
        print(f"  {m['tier']:12s} {name:15s} {', '.join(m['blockers'])}")
    print("  => AlignDrive primary; SparseDriveV2 conditional on weight license; HiP-AD hold")


if __name__ == "__main__":
    main()
