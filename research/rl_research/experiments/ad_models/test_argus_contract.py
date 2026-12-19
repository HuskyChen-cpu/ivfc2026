#!/usr/bin/env python3
"""CPU-only Argus paper/HTML/GitHub code contract check."""
from __future__ import annotations

import ast
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/argus")
COMMIT = "b85aed614e9731565ae64a8fe02f80a39b9bbb5b"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"] == "Argus / Argus+ (Argus-Raster aligned camera policy)"
    assert d["title"] == "Argus: From Rasterized-Camera Self-Play to Real-Camera Driving"
    assert d["arxiv"] == "2611.37876"
    assert "v1" in d["version"] and "2026-11-27" in d["version"] and "cs.CV primary + cs.LG + cs.RO" in d["version"]
    assert "no comments/journal reference" in d["version"]
    assert "17 numbered tables/9 figures" in d["version"]
    assert "PDF not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"] and "code repo Apache-2.0 available" in d["version"]
    assert "no venue/journal reference/acceptance" in d["venue"]
    assert len(d["authors"]) == 9 and d["authors"][0] == "Yuan Yin" and d["authors"][-1] == "Matthieu Cord"
    assert any("valeo.ai" in a for a in d["affiliations"])
    assert any("Sorbonne" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "Apache License 2.0" in d["license"]["repo"] and "Copyright 2026 Valeo" in d["license"]["repo"]
    assert COMMIT in d["license"]["repo"] and "argus_dinov2_vits14.pth" in d["license"]["repo"]
    assert "PhysicaI" not in d["license"]["repo"]
    assert "NVIDIA PhysicalAI-Autonomous-Vehicles" in d["license"]["repo"]
    assert "not for vehicle use" in d["license"]["repo"]
    assert "Argus-Raster" in d["license"]["deps"] and "DINOv3" in d["license"]["deps"]
    assert "torch MISSING" in d["license"]["deps"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/valeoai/Argus"
    assert d["code"]["commit"] == COMMIT
    assert "latest commit b85aed614e9731565ae64a8fe02f80a39b9bbb5b" in d["code"]["release_scope"]
    assert "tree 42 entries/33 blobs/159,877B raw" in d["code"]["release_scope"]
    assert "snapshot code/ all 33 selected text/code files/159,877B" in d["code"]["release_scope"]
    assert "16 Python/2,381 lines" in d["code"]["release_scope"]
    assert "16 Python/2,381 lines AST-parse pass" in d["code"]["cpu_check"]
    assert "1 YAML safe_load pass" in d["code"]["cpu_check"]
    assert "pytest tests/test_hosts.py and tests/test_release.py collection failed at import torch" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "argus_dinov2_vits14.pth 77MB" in d["weights"]["available"]
    assert "argus_dinov2_vitb14.pth 93MB" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert audit["paper_tables"] == 17 and audit["paper_figures"] == 9
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Apache License 2.0" in audit["repo_license"] and "not for vehicle use" in audit["repo_license"]
    assert audit["project_page"] == "https://valeoai.github.io/Argus"
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2611.37876v1" in source and COMMIT in source
    assert "17 numbered tables/9 figures" in source and "arXiv nonexclusive-distrib 1.0" in abstract
    assert "未实测" in source and "未实测" in abstract
    assert "does not change" in abstract and "does not change" in source
    assert "watchlist" in abstract.lower() and "watchlist" in source.lower()
    assert COMMIT in commits and "2026-12-10T10:18:13Z" in commits
    assert "8d43cdc5ebd43488e6108bf8d133a143cfaa2a34" in commits and "33 blobs / 159,877" in commits
    assert "??" not in json.dumps(d, ensure_ascii=False)

    mr = d["metrics_results"]
    assert "Argus 31.7M params PAI 84.2 (prog 90.6, km/inf 1.90) / nuPlan 95.9 (94.9, 1.72)" in mr["alpasim_table2"]
    assert "Argus+ 98.5M PAI 87.3 (91.9, 2.84) / nuPlan 96.1 (95.0, 2.00)" in mr["alpasim_table2"]
    assert "TransFuser-K1 67.7M PAI 78.4 / nuPlan 90.3" in mr["alpasim_table2"]
    assert "Argus 31.7M 53.6 / 57.4" in mr["hugsim_table3"]
    assert "Argus+ 98.5M 52.2 / 55.6" in mr["hugsim_table3"]
    assert "Best camera planner 78.4/91.0/51.3" in mr["argus_raster_table4"]
    assert "Self-play w/ action 61.1/83.9/75.7" in mr["argus_raster_table4"]
    assert "+ traj head Argus-Raster 88.8/95.8/71.8" in mr["argus_raster_table4"]
    assert "DINOv3 ViT-S/16 21.6M / 86 A100-h" in mr["training_cost_table12"]
    assert "DINOv2 ViT-B/14 86.6M / 328" in mr["training_cost_table12"]
    assert "released weights README scores Argus+ PAI 87.8/nuPlan 96.0/NavSafe DS79.3 SR73.6/Odyssey NR49.4 R53.6" in mr["training_cost_table12"]
    assert "Raster twins need a few hours of 3D boxes/maps/traffic-light states" in mr["limits"]
    assert "deployed camera data remains open" in mr["limits"]
    assert "repo code is inference/torch.hub/drivers only" in mr["limits"]
    assert "no LiDAR/radar/fusion" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is False and comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["sim_self_play_rl"] is True
    assert comp["raster_to_camera_alignment"] is True and comp["camera_policy"] is True
    assert comp["torch_hub_weights"] is True and comp["s7_candidate"] is False
    assert "Simulation-to-camera driving policy" in comp["blockers"][0]
    assert "inference/torch.hub/benchmark-driver code only" in comp["blockers"][1]
    assert "NVIDIA PhysicalAI-Autonomous-Vehicles/NuRec" in comp["blockers"][2]
    assert "Host torch/timm/safetensors missing" in comp["blockers"][3]
    assert "simulation-to-camera RL/alignment watchlist" in comp["s7_role"]
    assert "does not change" in comp["s7_role"] and "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]
    assert cpu_out.strip()

    # Snapshot structure and code hygiene
    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    assert code.is_dir()
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 33, len(files)
    assert len(py) == 16, len(py)
    assert sum(p.stat().st_size for p in files) == 159877
    py_lines = sum(len(p.read_text(errors="ignore").splitlines()) for p in py)
    assert py_lines == 2381, py_lines
    forbidden = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".pdf", ".npy", ".npz", ".ckpt", ".pth", ".pt", ".bin", ".safetensors", ".pyc"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
        assert p.stat().st_size < 40_000, p
    for p in py:
        ast.parse(p.read_text(errors="ignore"))
    cfg = yaml.safe_load((code / "odyssey/argus.yaml").read_text())
    assert cfg["model"]["name"] == "argus" and cfg["model"]["adapter"] == "argus_odyssey.py:ArgusPlanner"
    assert cfg["camera_times_s"] == {"CAM_F0": [0.0], "CAM_B0": [0.0], "CAM_L0": [0.0], "CAM_R0": [0.0]}
    assert cfg["output"]["plan_dt"] == 0.3 and cfg["output"]["shape"] == [10, 3]
    assert "Apache License" in (code / "LICENSE").read_text() and "Copyright 2026 Valeo" in (code / "LICENSE").read_text()
    notice = (code / "NOTICE").read_text()
    assert "DINOv2" in notice and "Apache License, Version 2.0" in notice
    hubconf = (code / "hubconf.py").read_text()
    assert "argus_dinov2_vitb14" in hubconf and "argus_dinov2_vits14" in hubconf and "torch.hub" in hubconf
    hub = (code / "argus/hub.py").read_text()
    assert "sha256" in hub.lower() and "download" in hub.lower()
    geo = (code / "argus/geometry.py").read_text()
    assert "def command_route" in geo and "def rear_axle_plan" in geo
    model = (code / "argus/model.py").read_text()
    assert "class Argus" in model or "class ArgusPolicy" in model or "rig" in model
    for name in ["alpasim/argus_alpasim/driver.py", "hugsim/argus_hugsim.py", "navsafe/argus_navsafe.py", "odyssey/argus_odyssey.py"]:
        assert (code / name).stat().st_size > 1000, name
    assert sorted(p.name for p in (code / "tests").glob("*.py")) == ["test_hosts.py", "test_release.py"]
    readme = (code / "README.md").read_text()
    assert "argus_dinov2_vits14" in readme and "argus_dinov2_vitb14" in readme
    assert "77 MB" in readme and "93 MB" in readme
    assert "Not for vehicle use" in readme

    print("OK: Argus paper/HTML/GitHub code contract check (CPU only).")
    print("  arXiv 2611.37876v1 (2026-11-27, cs.CV/cs.LG/cs.RO, no comments/journal ref; HTML 17 numbered tables/9 figures; PDF not downloaded; paper arXiv nonexclusive-distrib 1.0; valeo.ai/Sorbonne/CNRS/ISIR; 9 authors)")
    print("  repo valeoai/Argus main commit b85aed614e9731565ae64a8fe02f80a39b9bbb5b (2026-12-10T10:18:13Z; Apache-2.0 LICENSE Copyright 2026 Valeo; tree 42 entries/33 blobs/159,877B raw; snapshot code/ 33 files/159,877B (16 Python/2,381 lines) + 6 root files; no weights/data/images; weights GitHub release 77MB/93MB + DINOv2 HF/timm not downloaded)")
    print("  method: Argus-Raster self-play RL on rasterized camera views (5M hours compute) + single-agent PPO logged scenes; raster encoder E + shared head H actions/value/trajectory; online self-distillation trajectory head; Argus replaces image encoder with DINOv3/DINOv2+LoRA+adapter aligned to E summary/H actions+value on raster twins from 2.2/25h reconstructed NuRec camera views; inference 5 PAI or 4 nuPlan cameras -> (B,10,3) plan 0.3s ego frame")
    print("  results (paper HTML/README, 未实测): Table2 AlpaSim Argus PAI84.2/nuPlan95.9, Argus+87.3/96.1 vs best camera planner TransFuser-K1 78.4/90.3, DrivoR 50.4/91.0; Table3 HUGSIM HD/realized Argus53.6/57.4, Argus+52.2/55.6 vs TOAD36.1/41.8, LTFv6 34.9/41.3; Table4 self-play to Argus-Raster best planner78.4/91.0/51.3, self-play w/action61.1/83.9/75.7, +logged traffic89.3/96.2/71.2, +traj head88.8/95.8/71.8; Table12 A100-h DINOv3 ViT-S/16 86h, DINOv2 ViT-B/14 328h; README released Argus+ PAI87.8/nuPlan96.0/NavSafe79.3/73.6/Odyssey49.4/53.6")
    print("  CPU checks: 16 Python/2,381 lines AST-pass; 1 YAML safe_load pass; static hub/torch.hub/download SHA-256/geometry/drivers/README/LICENSE/NOTICE checks pass; pytest tests/test_hosts.py & test_release.py failed collection on import torch (torch missing; not run); no GPU/weights/data/CARLA")
    print("  caveats: raster twins noisy 3D boxes/maps/traffic lights; reconstructed NuRec views/deployed cameras open; Argus+ improves PAI not HUGSIM; simplified actors; repo inference/torch.hub/drivers only no training code/weights; weights trained on NVIDIA PhysicalAI/NuRec/nuPlan data with possible restrictions, not for vehicle use; no LiDAR/radar/fusion; no CARLA0.9.16/B2D0.0.4/S7 fixed-rig6V/S5/LEAD; simulation-to-camera RL/alignment watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
