#!/usr/bin/env python3
"""CPU-only LEAD/TFv6 training-feasibility check.

LEAD's CARLA training config uses:
  * batch_size = 64 (debug = 2);
  * epochs = 31 for CARLA leaderboard mode;
  * bf16 mixed precision, torch.compile, channel_last;
  * no ZeRO redundancy, prefetch_factor = 16;
  * lr = 3e-4.

The prior survey records full training on 4xH100. A 3090 has 24 GB vs 80 GB
per H100. Comparing aggregate capacity 4*80=320 GB vs 24 GB gives a rough
memory-only batch proxy of 64*24/320 = 4.8. This is only a rough upper-bound
proxy, not a measured batch size.

No CARLA, no GPU, no weights.
"""
from __future__ import annotations

from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026")
CFG = ROOT / "PCLA/pcla_agents/transfuserv6/lead/training/config_training.py"


def main() -> None:
    cfg = CFG.read_text()

    assert "return 31" in cfg
    assert "return 64" in cfg
    assert "return 2" in cfg
    assert "torch.bfloat16" in cfg
    assert "use_mixed_precision_training = True" in cfg
    assert "use_zero_redundancy = False" in cfg
    assert "prefetch_factor = 16" in cfg
    assert "def compile(self):" in cfg and "return True" in cfg
    assert "def channel_last(self):" in cfg and "return True" in cfg
    assert "lr = 3e-4" in cfg

    h100_count = 4
    h100_gb = 80
    rtx3090_gb = 24
    batch = 64
    epochs = 31
    routes = 8930

    aggregate_h100 = h100_count * h100_gb
    rough_3090_batch = batch * rtx3090_gb / aggregate_h100
    assert aggregate_h100 == 320
    assert 4.0 < rough_3090_batch < 5.0
    route_epochs = epochs * routes
    assert route_epochs == 276830

    print("OK: LEAD/TFv6 training feasibility (CPU only).")
    print(f"  batch={batch}, epochs={epochs}, bf16, compile, channel_last, prefetch=16")
    print(f"  4xH100 80GB = {aggregate_h100} GB; RTX 3090 = {rtx3090_gb} GB")
    print(f"  rough memory-only batch proxy on 3090: {rough_3090_batch:.1f}")
    print(f"  31 epochs x {routes} routes = {route_epochs} route-epochs")
    print("  => 3090 only inference/small subset; full fine-tune needs H100 cluster")


if __name__ == "__main__":
    main()
