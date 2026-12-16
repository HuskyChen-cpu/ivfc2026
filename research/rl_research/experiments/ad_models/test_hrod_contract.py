#!/usr/bin/env python3
"""CPU-only HROD paper/project-page metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/hrod")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "HROD (Hazard-Relevant Out-of-Distribution Detection)" and d["arxiv"] == "2612.24829"
    assert "v1" in d["version"] and "2026-12-15" in d["version"] and "cs.RO" in d["version"]
    assert "15 pages" in d["version"] and "8 figures" in d["version"] and "6 tables" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "project-page only" in d["license"]["repo"] and "Code (coming soon)" in d["license"]["repo"]
    assert "returns 0" in d["license"]["repo"]
    assert len(d["authors"]) == 2 and d["authors"][0] == "Ryota Ozaki" and d["authors"][-1] == "Shreyas Kousik"
    assert any("Georgia Institute of Technology" in a for a in d["affiliations"])
    assert any("Komatsu" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper/project-page metadata snapshot (4 files)" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] == 15 and audit["paper_tables"] == 6 and audit["paper_figures"] == 8
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["project_page"] == "https://hazard-relevant-ood-detection.github.io/"
    assert "2612.24829v1" in source and "Code coming soon" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "HROD detects every hazard onset" in mr["table1_bulldozer"]
    assert "All-kNN missed hazard onsets in both bulldozer scenarios" in mr["table1_bulldozer"]
    assert "All-kNN raised alarms at most or all time steps on hazard-irrelevant OOD" in mr["table2_excavator"]
    assert "Bxz-kNN raised alarms for all pre-hazard OOD and all hazard onsets" in mr["table3_wheel_loader"]
    assert "69.16%" in mr["table3_wheel_loader"] and "16.50%" in mr["table3_wheel_loader"]
    assert "cliff_departure -> position_x,z" in mr["table4_vlm_hazards_selected_vars"]
    assert "bucket_roof_collision -> bucket_position_x,z" in mr["table4_vlm_hazards_selected_vars"]
    assert "HROD 33.397/33.988/75.088" in mr["table5_computation_time_ms"]
    assert "All-kNN 35.899/71.412/28.891" in mr["table5_computation_time_ms"]
    assert "0.208" in mr["table6_calibrated_thresholds"] and "1.30e-2" in mr["table6_calibrated_thresholds"]
    assert "51.45deg" in mr["vlm_constraint_failures"] and "2.960m" in mr["vlm_constraint_failures"]
    assert "0.20-0.90m" in mr["vlm_constraint_failures"]
    assert "Depends strongly on VLM" in mr["limits"] and "three simulated tasks" in mr["limits"]
    assert "code coming soon/no repo/weights/data" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["s7_candidate"] is False
    assert comp["safety_monitor"] is True and comp["hazard_relevant_ood"] is True
    assert comp["offline_vlm_variable_selection"] is True and comp["conformal_knn"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: HROD paper/project-page metadata/license contract check (CPU only).")
    print("  arXiv 2612.24829v1 (2026-12-15, cs.RO/cs.AI/cs.LG; 15 pages/8 figures/6 tables per abs comments; arXiv nonexclusive-distrib 1.0; Preprint; Georgia Tech/Komatsu Ltd.; project page)")
    print("  paper/project-page only: https://hazard-relevant-ood-detection.github.io/ says Preprint / Code (coming soon); no code repo URL; GitHub exact-title search 0; snapshot 4 metadata files; no code/weights/data/simulator/GPT API/GPU/CARLA")
    print("  method: offline VLM (GPT-6.1 Sol) reads task description + safe expert demo video, identifies hazards and selects small observation-variable subsets; per-hazard kNN detector in normalized selected subspace + conformal thresholds (alpha_step .05/alpha_traj .01/k=1); online logical OR; VLM offline only; tasks simulated bulldozer bulk-pushing/excavator loading/wheel-loader load-carrying")
    print("  results (paper): HROD detects every hazard onset all 3 tasks; All-kNN misses onsets in both bulldozer scenarios and alarms most/all steps on hazard-irrelevant OOD in excavator/wheel loader; HROD reduces but does not eliminate hazard-irrelevant false alarms; bucket_roof_collision Bxz-kNN all pre-hazard OOD/onsets vs Bz-Tilt-kNN 69.16% pre-hazard/missed16.50% onsets; VLM-Constraint missed all onsets (pitch<=60deg vs traction loss51.45deg; vector>=0.75m while contact at2.960m; wheel-loader bucket 0.20-0.90m from roof footprint vs assumed); TableV time ms per step VLM-Constraint .002/.003/.038, All-kNN35.899/71.412/28.891, merged22.697/22.597/21.600, HROD33.397/33.988/75.088; TableIV hazards/selected variable subsets; TableVI conformal thresholds")
    print("  caveats VLM hazard coverage/prompting; kNN not for high-dim images/terrain; only 3 simulated construction-machine tasks; indirect coupling false alarms remain; HROD wheel-loader 75.088ms/step; GPT-6.1 Sol proprietary offline; Code coming soon no code/weights/data repo; not automotive/AD planner/CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone/VRU; safety-monitor/hazard-relevant OOD watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
