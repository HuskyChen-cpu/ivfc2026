#!/usr/bin/env python3
"""CPU-only DriveFuture paper/repo/license/contract check.

Reads local snapshot of damonxzhou/DriveFuture commit c41dbafe.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/drivefuture")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()

    # Paper / metadata.
    assert d["model"] == "DriveFuture"
    assert d["title"].startswith("DriveFuture: Future-Aware Latent World Models")
    assert d["arxiv"] == "2605.09701" and d["version"].startswith("v1 (submitted 2026-05-10")
    assert "no venue" in d["venue"] and "NeurIPS 2026 Poster" in d["venue"]
    assert len(d["authors"]) == 9 and d["authors"][0] == "Yufeng Hong"
    assert any("Beijing Institute of Technology" in a for a in d["affiliations"])
    assert d["license"]["paper"] == "CC BY 4.0"
    assert "no LICENSE" in d["license"]["repo"]
    assert "55.5" in abstract and "89.9" in abstract and "90.7" in abstract

    # Repo is an empty placeholder with no license/code/weights.
    assert audit["repo"] == "damonxzhou/DriveFuture"
    assert audit["commit"] == "c41dbafe480a7ceb6ebc71ae3154604b97ca7547"
    assert d["code"]["commit"] == audit["commit"]
    assert audit["github_license"] is None
    assert audit["repo_size_kb"] == 2205 and audit["stargazers"] == 0 and audit["forks"] == 0
    assert audit["tree_file_count"] == 3
    assert audit["code_available"] is False
    assert audit["release_scope"]["weights_in_repo"] is False
    assert d["weights"]["available"] == "none released"
    assert not (REPO / "LICENSE").exists()
    assert not list(REPO.rglob("*.py"))
    assert sorted(str(p.relative_to(REPO)) for p in REPO.rglob("*") if p.is_file() and p.name not in {"FACTS.json", "repo_audit.json", "ABSTRACT.md", "SOURCE.md"}) == [
        "DriveFuture.png",
        "README.md",
        "assets/submission.pkl",
    ]
    sub = (REPO / "assets/submission.pkl").read_bytes()
    assert sub == b"\r\n" and len(sub) == 2
    assert "Code and checkpoints will be released soon" in readme
    assert "ing started from NAVSIM environment preparation]" in readme
    assert "## Getting Started" not in readme
    assert "55.5" in readme and "89.9" in readme and "90.7" in readme
    assert "2048" not in readme  # paper-only details not in README
    assert "NeurIPS" not in readme

    # Method / results.
    m = d["method"]
    assert "TransFuser" in m["framework"] and "GTRS-Dense" in m["framework"]
    assert "front panorama" in m["backbone_input"] and "rear panorama" in m["backbone_input"]
    assert "2048x512" in m["backbone_input"] and "no LiDAR" in m["backbone_input"]
    assert "65 x 256" in m["scene_latent"] or "65×256" in m["scene_latent"]
    assert "K=16" in m["latent_dynamics_predictor"]
    assert "stop-gradient" in m["future_alignment_adapter"] and "LatentAlign" in m["future_alignment_adapter"]
    assert "5 transformer layers" in m["planner"] and "100 trajectory proposals" in m["planner"]
    assert "Progressive Foresight Guidance" in m["inference_pfg"] and "Tweedie" in m["inference_pfg"]
    assert "8x NVIDIA 5090" in m["training"] and "100-130 epochs" in m["training"]
    assert m["parameters_latency_vram"].startswith("not reported")
    met = d["metrics"]
    assert met["navsim_v2_navhard_epdms"] == 55.5
    assert met["navsim_v2_navhard_submetrics"] == {"NC": 90.6, "DAC": 87.5, "DDC": 94.1, "TL": 99.1, "EP": 84.6, "TTC": 88.8, "LK": 58.3, "HC": 93.5, "EC": 45.6}
    assert "GTRS-Dense" in met["navsim_v2_navhard_note"]
    nt = met["navsim_v2_navtest"]
    assert nt["EPDMS_corrected"] == 89.9 and nt["EPDMS_star_legacy"] == 86.4
    assert met["navsim_v1_navtest_pdms"] == 90.7
    ab = met["ablation_navhard_without_gtrs"]
    assert ab["implicit_future_plus_KS_GT_full"] == 34.6
    assert ab["no_future_condition_baseline_KS_GT"] == 30.9
    assert ab["sensitivity_tf"] == {"0.5": 30.2, "1.0": 31.2, "1.5": 34.6}
    assert ab["sensitivity_qs"] == {"4": 28.2, "16": 34.6, "64": 33.7}
    assert ab["sensitivity_e0"] == {"0.75": 29.2, "0.83": 34.6, "0.95": 28.9}

    f = d["code_audit_findings"]
    assert "No LICENSE" in f["repo_empty_no_license"]
    assert "submission.pkl" in f["submission_pkl_empty"]
    assert "2 bytes" in f["submission_pkl_empty"] or "2-byte" in f["submission_pkl_empty"]
    assert "cannot verify" in f["unverifiable_claims"]
    assert "2048x512" in f["sensor_contract_paper"]
    assert "GTRS-Dense" in f["evaluation_protocol"]
    assert "8x NVIDIA 5090" in f["training_recipe"]
    assert "No repo LICENSE" in f["license_missing"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False
    assert any("no code/checkpoints" in x for x in comp["blockers"])
    assert any("no LICENSE" in x for x in comp["blockers"])
    assert "not S7 deployable" in comp["s7_role"]
    assert "method watchlist" in source.lower()
    assert "未实测" in d["notes"][-1]

    print("OK: DriveFuture paper/repo/license/contract check (CPU only).")
    print("  arXiv 2605.09701v1 CC BY 4.0 (NeurIPS 2026 poster listing; arXiv metadata no venue); repo no LICENSE, 3 blobs only")
    print("  Future-conditioned latent world model + Future Alignment Adapter/LatentAlign + PFG diffusion planner + GTRS-Dense scorer")
    print("  NAVSIM-v2 navhard 55.5 (with GTRS-Dense; no-scorer full 34.6) / navtest 89.9 corrected (86.4 EPDMS*) / v1 90.7; 8x5090")
    print("  Repo only README + PNG + 2-byte CRLF assets/submission.pkl placeholder; no code/weights/configs/LICENSE; method watchlist")


if __name__ == "__main__":
    main()
