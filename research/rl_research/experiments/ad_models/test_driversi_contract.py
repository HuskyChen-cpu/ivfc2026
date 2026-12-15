#!/usr/bin/env python3
"""CPU-only DriveRSI paper/repo/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/driversi")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    env = (REPO / "environment.yml").read_text()
    cfg = (REPO / "src/configs/navsim_cfg.py").read_text()
    eval_sh = (REPO / "scripts/eval/run_planning_eval.sh").read_text()
    hugsim_sh = (REPO / "hugsim/run_hugsim.sh").read_text()
    hugsim_doc = (REPO / "docs/hugsim.md").read_text()
    wire = (REPO / "hugsim/wire.py").read_text()
    latency = (REPO / "scripts/eval/latency.py").read_text()

    assert d["model"] == "DriveRSI" and d["arxiv"] == "2612.22613"
    assert "v1" in d["version"] and "18 pages" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 6 and d["authors"][0] == "Zhenjie Yang"
    assert "Fudan University" in d["affiliations"] and "Hong Kong" in d["affiliations"][1]
    assert "CC BY-NC-ND 4.0" in d["license"]["paper"] and "Apache-2.0" in d["license"]["repo"]
    assert "92.1" in abstract and "91.8" in abstract and "40.1" in abstract and "45.1" in abstract
    assert audit["repo"] == "DriveRSI/DriveRSI"
    assert audit["commit"] == "833b8999869dc121a0a4b07f77d4ec247c908961"
    assert d["code"]["commit"] == audit["commit"] and audit["tree_files"] == 140
    assert "Apache License" in license_text and "Version 2.0" in license_text
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "DriveRSI/DriveRSI" in readme and "Wan2.2-TI2V-5B-Diffusers" in readme and "DINOv2" in readme
    assert "HUGSIM" in readme and "92.0" in readme and "40.1" in readme
    assert not list(REPO.rglob("*.pt")) and not list(REPO.rglob("*.pth")) and not list(REPO.rglob("*.ckpt")) and not list(REPO.rglob("*.safetensors"))

    assert "height = 256" in cfg and "width = 448" in cfg
    assert "action_dim = 3" in cfg and "future_action_steps = 8" in cfg
    assert "future_image_indices = [1, 3, 5, 7]" in cfg and "history_num_frames = 4" in cfg
    assert "action_num_inference_steps = 10" in cfg and "video_num_inference_steps = 5" in cfg
    assert "wam_ratio = 0.85" in cfg and "stage2_vm_ratio = 0.60" in cfg
    assert "NUM_CANDIDATES=${NUM_CANDIDATES:-1 8}" in eval_sh
    assert "NPROC_PER_NODE=${NPROC_PER_NODE:-8}" in eval_sh
    assert "EVALUATOR_FUTURE" in eval_sh and "src.navsim.eval" in eval_sh
    assert "GPUS=${GPUS:-0 1 2 3 4 5 6 7}" in hugsim_sh and "SLOTS=${SLOTS:-2}" in hugsim_sh
    assert "SET=${SET:-prechallenge345}" in hugsim_sh and "before_fixes" in hugsim_sh
    assert "25 GB" in hugsim_doc or "25GB" in hugsim_doc
    assert "CAM_FRONT" in wire and "CAM_FRONT_LEFT" in wire and "CAM_BACK" in wire
    assert "default=(1080, 1920)" in latency and "best-of" in latency
    assert "python=3.10" in env and "diffusers==0.36.0" in env and "transformers==4.55.2" in env
    assert "Wan2.2" in source and "9.9B" in source and "0.65" in source

    m = d["metrics"]
    assert m["navtest_v1_pdms_single"] == 92.0 and m["navtest_v1_pdms_best_of_8"] == 92.1
    assert m["navtest_v1_scale_pdms_single"] == 92.1 and m["navtest_v1_scale_pdms_best_of_8"] == 92.2
    assert m["navtest_v2_epdms"] == 91.7 and m["navhard_v2_two_stage_epdms"] == 36.4
    assert m["navtest_v2_scale_epdms"] == 91.8 and m["navhard_v2_scale_two_stage_epdms"] == 40.1
    assert m["hugsim_prechallenge345_zero_shot_hd"] == 38.8
    assert m["hugsim_prechallenge345_scale_zero_shot_hd"] == 45.1
    assert m["latency_a100_bf16_single_s"] == 0.65 and m["latency_a100_bf16_best_of_8_s"] == 1.9
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False and comp["navsim_only"] is True
    assert "watchlist" in comp["s7_role"] and "no work-zone" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: DriveRSI paper/repo/license/contract check (CPU only).")
    print("  arXiv 2612.22613v1 (2026-12-14, 18 pages, CC BY-NC-ND 4.0, no venue; Fudan/HKU/USTC)")
    print("  repo DriveRSI/DriveRSI 833b899 Apache-2.0, 140 files, no weights; HF DriveRSI/DriveRSI + Wan2.2 + DINOv2 unverified")
    print("  MoT policy 1.76B / simulator 7.18B / evaluator 0.82B / encoders 0.14B = 9.9B; 30 blocks, 24x128 attention")
    print("  front 256x448 + 4 history frames + command -> 8x3 @2Hz (4s); failure mining + joint post-training; single trajectory no video")
    print("  NAVSIM v1 92.0/92.1 (Scale 92.1/92.2); v2 91.7/91.8; navhard 36.4/40.1; HUGSIM HD 38.8/45.1")
    print("  A100 0.65s single / 1.9s best-of-8; 8x80GB training; HUGSIM 8x2 servers ~25GB; NAVSIM/HUGSIM only, not S7/S5; watchlist")


if __name__ == "__main__":
    main()
