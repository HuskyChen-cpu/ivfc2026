#!/usr/bin/env python3
"""CPU-only checkpoint inventory / load-policy audit for the 6V candidates.

No weights are downloaded. Sizes/hashes come from the Hugging Face mirror API
and the GitHub Releases API (checked 2026-12-13); AlignDrive's Google Drive size
was not retrievable from this network and is marked unknown.

Also checks the agents' checkpoint loading policy:
  * SparseDriveV2: strict=True (hard failure on key mismatch);
  * AlignDrive: inference config sets strict_checkpoint=True, but the agent
    fallback is False;
  * HiP-AD: wraps FP16 before load_checkpoint, which uses default strict=False.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker")
REPOS = ROOT / "rl_research/repos/ad_models"
META = HERE / "s7_6v_checkpoint_metadata.json"
GIB = 1024 ** 3
MIB = 1024 ** 2


def main() -> None:
    meta = json.loads(META.read_text())

    sd = meta["sparsedrivev2"]
    hipad = meta["hipad"]
    ad = meta["aligndrive"]

    for key in ("stage1", "stage2"):
        item = sd[key]
        assert item["size_bytes"] > 0
        assert len(item["sha256"]) == 64 and all(c in "0123456789abcdef" for c in item["sha256"])
    assert len(hipad["sha256"]) == 64
    assert hipad["http_status"] == 200
    assert ad["size_bytes"] is None

    # Source-level load policy.
    sd_src = (REPOS / "sparsedrivev2/team_code/sparsedrive_b2d_agent.py").read_text()
    ad_agent = (REPOS / "aligndrive/b2d_agent.py").read_text()
    ad_infer = (REPOS / "aligndrive/inference_config.py").read_text()
    hipad_src = (REPOS / "hipad/b2d_agent.py").read_text()

    assert "load_checkpoint(model, self.ckpt_path, map_location='cpu', strict=True)" in sd_src
    assert "strict_checkpoint = True" in ad_infer
    assert "cfg.get('strict_checkpoint', False)" in ad_agent
    assert "wrap_fp16_model(self.model)" in hipad_src
    assert "load_checkpoint(self.model, self.ckpt_path, map_location='cpu')" in hipad_src
    assert hipad_src.index("wrap_fp16_model(self.model)") < hipad_src.index(
        "load_checkpoint(self.model")
    assert "strict=True" not in hipad_src.split("load_checkpoint(self.model", 1)[1][:120]

    # Rough parameter estimates assuming fp32 weights only (not exact).
    sd_params = sd["stage2"]["size_bytes"] / 4 / 1e6
    hipad_params = hipad["size_bytes"] / 4 / 1e6
    assert 200 < sd_params < 230
    assert 280 < hipad_params < 310

    # 24 GB only proves the weight file fits; activations/latency are unmeasured.
    assert sd["stage2"]["size_bytes"] < 24 * GIB
    assert hipad["size_bytes"] < 24 * GIB

    print("OK: S7 6V checkpoint inventory / load policy (CPU only).")
    print("  model          file                          size          ~params  load policy")
    print(f"  SparseDriveV2  {sd['stage2']['file']:28s} {sd['stage2']['size_bytes']/MIB:7.1f} MiB  {sd_params:6.1f}M  strict=True")
    print(f"  HiP-AD         {hipad['file']:28s} {hipad['size_bytes']/MIB:7.1f} MiB  {hipad_params:6.1f}M  fp16 + default non-strict")
    print("  AlignDrive     Google Drive (id 1Z91nz...)", "unknown       -       inference strict=True")
    print(f"  SparseDriveV2 sha256 {sd['stage2']['sha256']}")
    print(f"  HiP-AD       sha256 {hipad['sha256']}")
    print("  => weight files fit 24 GB, but 3090 VRAM/latency still unmeasured")


if __name__ == "__main__":
    main()
