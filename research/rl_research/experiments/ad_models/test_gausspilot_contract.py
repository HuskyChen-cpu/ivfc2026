#!/usr/bin/env python3
"""CPU-only GaussPilot paper/project-page/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/gausspilot")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "GaussPilot" and d["arxiv"] == "2612.05215"
    assert "v1" in d["version"] and "35 pages" in d["version"] and "cs.RO" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 11 and d["authors"][0] == "Rui Song"
    assert any("Los Angeles" in a for a in d["affiliations"])
    assert any("NVIDIA Research" in a for a in d["affiliations"])
    assert any("Stanford University" in a for a in d["affiliations"])
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "no public repo/code/weights link" in d["license"]["repo"]
    assert "no GitHub/HF/checkpoint link" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["code"]["project_page"] == "https://gausspilot.github.io"
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert audit["project_page"] == "https://gausspilot.github.io"
    assert "CC BY 4.0" in audit["paper_license"]
    assert "Gaussian Scene Forecaster" in abstract and "NavSafe" in abstract and "93.9" in abstract
    assert "No code/weights" in source and "551.7M" in source and "3 front cameras" in source
    assert "99,513" in source and "12,146" in source and "not CARLA" in source
    assert "not CARLA/Bench2Drive" in source or "no CARLA" in source.lower()

    m = d["metrics"]
    assert m["navsim_v1_navtest_PDMS"] == 93.9
    assert m["navsim_v2_navtest_EPDMS"] == 91.3
    assert m["navsim_v1_components"]["DAC"] == 98.8
    assert m["navsim_v2_components"]["EC"] == 80.6
    assert m["inputs"].startswith("C+L (3 front cameras + LiDAR)")
    ns = m["navsafe_inf_closed_loop_3seeds"]
    assert ns["GaussPilot"]["DS"] == "71.92±1.18"
    assert ns["GaussPilot"]["SR"] == "57.71±1.79%"
    assert ns["SparseDriveV2_C"]["DS"] == "65.26±1.72"
    assert ns["DrivoR_C"]["DS"] == "64.74±1.60"
    assert ns["SimWAM_C"]["DS"] == "57.53±2.72"
    assert m["robustness"]["controlled_perturbations"].find("94.82") >= 0
    assert "95.24" in m["robustness"]["controlled_perturbations"]
    ab = m["ablation_table3"]
    assert ab["Full_Model"] == 93.9 and ab["w_o_prediction_guided_training_no_LSP"] == 87.0
    assert ab["w_o_GSF_no_Gaussian_futures"] == 92.3 and ab["GaussianFusion_Proposal"] == 91.0
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_closed_loop"] is False and comp["work_zone"] is False
    assert comp["front_camera_only"] is False
    assert "3 front cameras + LiDAR" in comp["sensor_input"]
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: GaussPilot paper/project-page/license/contract check (CPU only).")
    print("  arXiv 2612.05215v1 (2026-12-03, 35 pages, cs.RO; paper CC BY 4.0; no venue; UCLA/NVIDIA/Stanford)")
    print("  project page gausspilot.github.io; no GitHub/HF/code/weights link; paper/project-page only")
    print("  GSF 12-block predicts 8 future Gaussian frames over 4s from 3 front cameras+LiDAR (4 history obs/1.5s); PTG 64 candidates; LSP scorer; 551.7M")
    print("  NAVSIM v1 navtest PDMS 93.9 (NC97.9/DAC98.8/EP93.4); v2 EPDMS 91.3 (EC80.6); C+L input; 99,513 train scenes/12,146 navtest")
    print("  NavSafe-inf closed-loop 3 seeds: DS71.92+/-1.18, SR57.71+/-1.79% (best vs SparseDriveV2 65.26/48.81, DrivoR 64.74/50.71, SimWAM 57.53/37.50)")
    print("  perturb robustness 94.82 vs 89.60 future-only / 95.24 vs 92.13 BEV @75% missed detection; ablation w/o LSP 87.0, w/o GSF 92.3")
    print("  3C+LiDAR not fixed-rig 6V/radar; NAVSIM 2Hz+NavSafe-inf (not CARLA); no code/weights/latency/3090; no S5; planner watchlist")


if __name__ == "__main__":
    main()
