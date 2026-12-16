#!/usr/bin/env python3
"""CPU-only WAMderer paper-only + repo-placeholder metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/wamderer")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "WAMderer" and d["arxiv"] == "2612.04359"
    assert "v1" in d["version"] and "2026-12-02" in d["version"] and "cs.CV" in d["version"]
    assert "36 pages" in d["version"] and "CC BY 4.0" in d["version"]
    assert d["license"]["paper"] == "CC BY 4.0"
    assert "NO root LICENSE" in d["license"]["repo"] and "placeholder only" in d["license"]["repo"]
    assert "Code Coming Soon" in d["license"]["repo"] and "5.47MB" in d["license"]["repo"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Siyoon Jin" and d["authors"][-1] == "Somi Jeong"
    assert any("KAIST AI" in a for a in d["affiliations"]) and any("NAVER LABS" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] == "https://github.com/cvlab-kaist/WAMderer"
    assert d["code"]["commit"] == "e6080c8088bbd4fcad4231133b7508538e76c"
    assert "placeholder" in d["code"]["release_scope"] and "no LICENSE" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["commit"] == "e6080c8088bbd4fcad4231133b7508538e76c"
    assert "NO root LICENSE" in audit["repo_license"] and "placeholder" in audit["repo_license"]
    assert audit["paper_pages"] == 36 and audit["paper_tables"] == 9 and audit["paper_figures"] == 23
    assert "2612.04359v1" in source and "placeholder" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "WAMderer FVD16 261.2/328.0" in mr["table1_main_comparison"]
    assert "FVDall 209.9/387.4" in mr["table1_main_comparison"] and "SR 0.708/0.567" in mr["table1_main_comparison"]
    assert "MEt3R 0.047/0.058" in mr["table1_main_comparison"]
    assert "Aether FVD16 333.9/340.5" in mr["table1_main_comparison"] and "MEt3R 0.038/0.035" in mr["table1_main_comparison"]
    assert "GT videos MEt3R 0.039/0.045" in mr["table1_main_comparison"]
    assert "AbsRel 0.175/0.190" in mr["table2_depth_coherence"]
    assert "RotErr 1.864/1.862" in mr["table2_depth_coherence"] and "Aether AbsRel 0.506/0.502" in mr["table2_depth_coherence"]
    assert "FVD16 329.74/289.62/246.31/261.90/261.17" in mr["table3_ablation"]
    assert "SR 0.467/0.542/0.633/0.667/0.708" in mr["table3_ablation"]
    assert "LPIPS 0.495/0.457/0.416/0.416/0.401" in mr["table3_ablation"]
    assert "Fixed-length" in mr["limits"] and "depth and camera poses" in mr["limits"]
    assert "Code Coming Soon" in mr["limits"]
    assert d["compatibility"]["code_available"] is False
    assert d["compatibility"]["carla_traversal_dataset"] is True and d["compatibility"]["world_action_model"] is True
    assert "watchlist" in d["compatibility"]["s7_role"] and "does not change" in d["compatibility"]["s7_role"]
    assert "no S5" in d["compatibility"]["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: WAMderer paper-only + repo-placeholder metadata/license contract check (CPU only).")
    print("  arXiv 2612.04359v1 (2026-12-02, cs.CV, 36 pages/9 tables/23 figures; CC BY 4.0; KAIST AI/NAVER LABS; no venue; project page)")
    print("  repo cvlab-kaist/WAMderer commit e6080c8088bbd4fcad4231133b7508538e76c (2026-12-03) placeholder only: tree 4 entries/3 blobs README.md+architecture.png+rollout.gif (~5.47MB), NO root LICENSE, README Code Coming Soon/release plan unchecked inference code/checkpoint/interactive demo/CARLA dataset/training code; snapshot 4 metadata files; no code/weights/data; no GPU/CARLA")
    print("  method: Cosmos-Predict2.5-2B DiT + frozen Wan2.1 VAE; separate camera-ray Plucker raymap/visual tokens shared 3D RoPE rho=2 + shared attention; joint flow matching; goal direction/distance MLP; appearance-robust goal augmentation (matched cross-weather 587 seq + Qwen-Image-Edit-2509 4-step Lightning LoRA five transforms 17,973 variants/2,363 seq); depth branch after 18th block ten copy-init transformer+DPT; latent residual consistency loss with GT depth/poses; CARLA traversal dataset ~17.1K trajectories/4.78M frames (three subsets/five towns/12 weather/Town05 held out)+DL3DV selected real; eval CARLA validation+LookOut 77 frames512x512")
    print("  results (paper): Table1 WAMderer FVD16 261.2/328.0, FVDall 209.9/387.4, SR0.708/0.567, ActionFaith CamMC0.278/0.353/Trans0.170/0.145/ATE-Len0.032/0.041, VideoMotion0.331/0.355/0.243/0.169/0.044/0.041, MEt3R0.047/0.058 vs Aether333.9/340.5/262.2/414.6/SR0.592/0.375/MEt3R0.038/0.035; Table2 depth AbsRel0.175/0.190 delta10.801/0.707 coherence RotErr1.864/1.862 vs Aether0.506/0.502,0.571/0.582,4.134/4.054; Table3 ablation I→V FVD16261.17 FVDall209.88 SR0.708 coherence1.86 MEt3R0.047")
    print("  caveats world-action traversal generation on CARLA validation+LookOut, not AD planner/CARLA closed-loop/fixed-rig6V/6x2/B2D0.0.4/S5 work-zone; GT depth/pose training dependency/fixed-length/close-goal; repo no LICENSE placeholder no code/weights/dataset; watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
