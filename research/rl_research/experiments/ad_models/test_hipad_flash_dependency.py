#!/usr/bin/env python3
"""CPU-only HiP-AD flash-attn hard-dependency audit.

HiP-AD `attention.py` imports flash_attn at module top (both try/except
branches still require flash_attn); `sparse_onedecoder.py` imports
`gen_sineembed_for_position` from that module, so any model import pulls
flash_attn. The config uses 6 `MultiheadFlashAttention` modules. Combined with
the missing FA2.7 torch1.13 wheel, HiP-AD cannot run on its stated stack
without a source build or a code patch.

No imports of flash_attn/torch/model; no CARLA/GPU.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research/repos/ad_models/hipad")


def main() -> None:
    attn = (ROOT / "attention.py").read_text()
    dec = (ROOT / "sparse_onedecoder.py").read_text()
    cfg = (ROOT / "stage2_config.py").read_text()
    req = (ROOT / "requirements.txt").read_text()

    assert "from flash_attn.flash_attn_interface import" in attn
    assert "from flash_attn.bert_padding import" in attn
    # Both try/except branches still import flash_attn.
    assert attn.count("from flash_attn.flash_attn_interface import") >= 2
    assert "from .attention import gen_sineembed_for_position" in dec
    assert "MultiheadFlashAttention" in attn

    flash_cfg = cfg.count('type="MultiheadFlashAttention"')
    assert flash_cfg == 6, flash_cfg
    assert 'type="MultiheadAttention"' not in cfg

    assert "flash-attn==2.7.0.post2" in req
    assert "mmcv-full==1.7.1" in req
    assert "torch==" not in req.lower()  # torch installed separately, no pin here

    print("OK: HiP-AD flash-attn hard dependency (CPU only).")
    print("  attention.py imports flash_attn at module top (both branches)")
    print("  sparse_onedecoder.py imports from .attention -> import-time dependency")
    print(f"  config uses {flash_cfg}x MultiheadFlashAttention; no MultiheadAttention fallback")
    print("  requirements pin flash-attn==2.7.0.post2")
    print("  + no torch1.13 FA2.7 wheel => source build or code patch required")


if __name__ == "__main__":
    main()
