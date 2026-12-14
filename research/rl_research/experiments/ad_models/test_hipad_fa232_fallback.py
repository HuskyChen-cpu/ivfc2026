#!/usr/bin/env python3
"""CPU-only HiP-AD x flash-attn 2.3.2 API compatibility check.

HiP-AD pins flash-attn 2.7.0.post2, which has no torch1.13 wheel. But FA2.3.2
has a cu117/torch1.13/cp38 wheel, and HiP-AD only uses four FA symbols. This
test checks that those symbols/signature exist in the FA2.3.2 source.

This is an API-level candidate only: no wheel installed, no CUDA/GPU, no model
inference, no numerical/performance validation.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
HIPAD = ROOT / "repos/ad_models/hipad"
META = ROOT / "experiments/ad_models/hipad_fa232_fallback.json"


def main() -> None:
    d = json.loads(META.read_text())
    attention = (HIPAD / "attention.py").read_text()
    fa_if = (HIPAD / "fa232/flash_attn_interface.py").read_text()
    bert = (HIPAD / "fa232/bert_padding.py").read_text()

    assert d["hipad"]["requirements_pin"] == "flash-attn==2.7.0.post2"
    assert "flash_attn_varlen_kvpacked_func" in attention
    assert "from flash_attn.bert_padding import unpad_input, pad_input, index_first_axis" in attention
    assert attention.count("flash_attn_unpadded_kvpacked_func(") == 2
    assert "flash_attn_unpadded_kvpacked_func" not in fa_if  # old name gone in 2.3.2

    assert "def flash_attn_varlen_kvpacked_func(" in fa_if
    for arg in (
        "q,",
        "kv,",
        "cu_seqlens_q,",
        "cu_seqlens_k,",
        "max_seqlen_q,",
        "max_seqlen_k,",
        "dropout_p=0.0,",
        "softmax_scale=None,",
        "causal=False,",
    ):
        assert arg in fa_if
    assert "def unpad_input(" in bert
    assert "def pad_input(" in bert
    assert "index_first_axis = IndexFirstAxis.apply" in bert

    f = d["fallback"]
    assert f["version"] == "flash-attn 2.3.2"
    assert f["wheel"] == "flash_attn-2.3.2+cu117torch1.13cxx11abiFALSE-cp38-cp38-linux_x86_64.whl"
    assert f["size_bytes"] == 30408788
    assert "v2.3.2" in f["url"]
    assert f["has_varlen_kvpacked"] and f["has_unpad_input"]
    assert f["has_pad_input"] and f["has_index_first_axis"]

    assert "plausible fallback" in d["decision"]
    assert "NOT verified" in d["decision"]
    assert "try/except falls back" in " ".join(d["notes"])

    print("OK: HiP-AD x FA2.3.2 API compatibility (CPU only).")
    print("  HiP-AD pins FA2.7.0.post2 (no torch1.13 wheel)")
    print("  FA2.3.2 cu117/torch1.13/cp38 wheel: 30,408,788 B")
    print("  varlen_kvpacked + unpad_input/pad_input/index_first_axis all present")
    print("  signature matches HiP-AD call style")
    print("  candidate only: no install/GPU/numerical validation")


if __name__ == "__main__":
    main()
