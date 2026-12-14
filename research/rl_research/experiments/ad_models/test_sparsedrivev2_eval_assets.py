#!/usr/bin/env python3
"""CPU-only SparseDriveV2 B2D inference asset-subset check.

The SparseDriveV2 HF repo is 5.85 GiB, but the CARLA closed-loop agent only
needs the B2D stage-2 checkpoint and six B2D anchors (~0.86 GiB). The large
b2d_infos_train/val.pkl and NAVSIM checkpoints are for training/offline scoring
or other benchmarks, not for CARLA inference.

This test verifies:

  * the agent loads config + detector + checkpoint (strict=True) only;
  * it does not reference build_dataset / ann_file / b2d_infos;
  * the stage-2 config anchors match the selected files;
  * the eval subset and full repo sizes from the HF API.

Metadata only; no weights downloaded, no CARLA/GPU.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
REPO = ROOT / "repos/ad_models/sparsedrivev2"
META = ROOT / "experiments/ad_models/sparsedrivev2_eval_assets.json"
GIB = 1024 ** 3


def main() -> None:
    d = json.loads(META.read_text())
    agent = (REPO / "team_code/sparsedrive_b2d_agent.py").read_text()
    cfg = (REPO / "projects/configs/sparsedrive_stage2.py").read_text()

    assert d["repo"] == "wenchaosun/SparseDriveV2"
    assert d["total_bytes"] == 6279914505
    assert abs(d["total_gib"] - 5.8486) < 0.001

    subset = d["b2d_closed_loop_eval_subset"]
    assert subset["total_bytes"] == 925228268
    assert abs(subset["gib"] - 0.8617) < 0.001
    assert sum(subset["files"].values()) == subset["total_bytes"]
    assert subset["files"]["sparsedrive_small_b2d_stage2.pth"] == 887103732

    for key in (
        "b2d_infos_train.pkl",
        "b2d_infos_val.pkl",
        "kmeans_det_900.npy",
        "kmeans_map_100.npy",
        "kmeans_motion_6.npy",
        "path_1m_pts_15_1024_b2d_new_ego.npy",
        "trajectory_1024_256_b2d.npz",
        "vel_seq_K256_t30.npy",
    ):
        assert key in d["files"]

    assert "Config.fromfile" in agent
    assert "build_detector" in agent
    assert "load_checkpoint(model, self.ckpt_path" in agent
    assert "strict=True" in agent
    assert "build_dataset" not in agent
    assert "ann_file" not in agent
    assert "b2d_infos" not in agent

    for anchor in (
        "path_1m_pts_15_1024_b2d_new_ego.npy",
        "vel_seq_K256_t30.npy",
        "kmeans_det_900.npy",
        "kmeans_map_100.npy",
    ):
        assert anchor in cfg
    assert "kmeans_motion_{fut_mode}.npy" in cfg
    assert "trajectory_{lat_fut_mode}_{lon_fut_mode}_b2d.npz" in cfg
    assert "b2d_infos_train.pkl" in cfg
    assert "b2d_infos_val.pkl" in cfg

    assert d["not_needed_for_carla_inference"]["b2d_infos_train.pkl"] == 3113168056
    assert d["not_needed_for_carla_inference"]["navsim_ckpts"] == 1079098096

    print("OK: SparseDriveV2 B2D inference asset subset (CPU only).")
    print("  full HF repo: 6,279,914,505 B / 5.85 GiB")
    print("  CARLA eval subset: 925,228,268 B / 0.862 GiB")
    print("  checkpoint 887,103,732 B + 6 B2D anchors")
    print("  agent: Config + build_detector + strict load_checkpoint; no ann_file/build_dataset")
    print("  training/offline scoring may still need b2d_infos_*.pkl")


if __name__ == "__main__":
    main()
