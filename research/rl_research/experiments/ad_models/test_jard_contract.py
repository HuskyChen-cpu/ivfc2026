#!/usr/bin/env python3
"""CPU-only JARD paper/HTML metadata/license contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/jard")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "JARD (Joint Adversarial-Reactive Diffusion)"
    assert d["title"] == "Joint Adversarial-Reactive Diffusion for Safety-Critical Scenario Generation"
    assert d["arxiv"] == "2612.01195"
    assert "v3" in d["version"] and "v1 2026-12-01" in d["version"] and "v3 2026-12-07" in d["version"]
    assert "cs.RO primary + cs.LG" in d["version"]
    assert "32 pages including appendices, 8 figures, 25 tables" in d["version"]
    assert "no journal ref" in d["version"] and "25 numbered tables/8 figures" in d["version"]
    assert "PDF not downloaded" in d["version"] and "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert "paper-only no implementation code/project page/weights/data" in d["version"]
    assert "no comments/journal reference/acceptance" in d["venue"]
    assert len(d["authors"]) == 5 and d["authors"][0] == "Sung-Hyun Kim" and d["authors"][-1] == "Kyung-Joong Kim"
    assert any("Gwangju Institute" in a for a in d["affiliations"])
    assert any("P&S BigData" in a for a in d["affiliations"])
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "no implementation code/project-site repo found" in d["license"]["repo"]
    assert "exact-title GitHub repository search 0" in d["license"]["repo"]
    assert "Safety-critical traffic scenario generation on nuPlan" in d["license"]["deps"]
    assert "384 held-out scenes" in d["license"]["deps"] and "20k real" in d["license"]["deps"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only" in d["code"]["release_scope"] and "metadata-only 4 files" in d["code"]["release_scope"]
    assert "no implementation code to execute" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "no public implementation code/weights/checkpoints/data found" in d["weights"]["available"]
    assert audit["paper_tables"] == 25 and audit["paper_figures"] == 8 and audit["paper_pages"] == 32
    assert audit["paper_date"] == "2026-12-07" and audit["paper_v1_date"] == "2026-12-01"
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["repo_link"] is None and audit["commit"] is None and audit["repo_verified"] is False
    assert "NO implementation code/repository/project page found" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2612.01195v3" in source and "25 numbered tables/8 figures" in source
    assert "arXiv nonexclusive-distrib 1.0" in abstract
    assert "未实测" in source and "未实测" in abstract
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "watchlist" in abstract.lower() and "watchlist" in source.lower()
    assert "??" not in json.dumps(d, ensure_ascii=False)

    mr = d["metrics_results"]
    assert "JARD conflict 63.9±2.8% (invalid 3.3), evaded 49.6±1.5%, preventable 2.0±0.4%, unpreventable 7.3±1.3%, collision 3.43±0.20%, off-road 5.56±0.22%" in mr["generation_table1"]
    assert "Evaded/conflict=49.6/63.9≈77.6%" in mr["generation_table1"]
    assert "same A-R random onset conflict 45.6±3.3" in mr["structured_table2_and_appendix"]
    assert "w/o J_adv conflict 13.2±1.2" in mr["structured_table2_and_appendix"]
    assert "w/o J_react conflict 60.9±0.9 (A-R collision 29.9)" in mr["structured_table2_and_appendix"]
    assert "refinement stages conflict 36.3→37.2→59.1→63.9 and evaded 19.9→19.2→43.0→49.6" in mr["structured_table2_and_appendix"]
    assert "IDM 20.3%, Diffusion Planner 19.0%" in mr["planner_stress"]
    assert "32.4% (IDM)/32.9% (DP)" in mr["planner_stress"]
    assert "safety-critical collision 23.2±0.2%, off-road 5.2±0.2%" in mr["planner_finetune_table3"]
    assert "safety-critical collision 23.0±1.1/21.6±0.2/21.0±0.8" in mr["planner_finetune_table3"]
    assert "Paired sign-flip tests: +1500 JARD vs baseline p=0.021, vs +1500 real p=0.007" in mr["planner_finetune_table3"]
    assert "Only nuPlan open-loop scenes and 3 predefined interaction types" in mr["limits"]
    assert "no public implementation code/weights/data/project URL" in mr["limits"]
    assert "未实测" in d["notes"][-1]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is False and comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["scenario_generation"] is True
    assert comp["adversarial_reactive_joint"] is True and comp["diffusion"] is True
    assert comp["planner_stress_test"] is True and comp["planner_finetune"] is True and comp["s7_candidate"] is False
    assert "Safety-critical scenario generator on nuPlan" in comp["blockers"][0]
    assert "Paper-only: no implementation code/weights/data/project page found" in comp["blockers"][1]
    assert "Only nuPlan open-loop 384 scenes" in comp["blockers"][2]
    assert "No CARLA0.9.16/B2D0.0.4/fixed-rig6V+LiDAR/radar/S5/LEAD" in comp["blockers"][3]
    assert "S7/S5 safety-critical scenario generation / planner stress-testing and fine-tuning watchlist" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "No S5" in comp["s5_relation"]
    assert "no s5" in comp["s5_relation"].lower()

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()
    assert not any(p.name in ("__pycache__", ".pytest_cache") or p.suffix == ".pyc" for p in REPO.rglob("*"))

    print("OK: JARD paper/HTML metadata/license contract check (CPU only).")
    print("  arXiv 2612.01195v3 (v1 2026-12-01/v2 2026-12-04/v3 2026-12-07; cs.RO/cs.LG; comments 32 pages incl appendices, 8 figures, 25 tables; no journal ref; HTML 25 numbered tables/8 figures; PDF not downloaded; paper arXiv nonexclusive-distrib 1.0; GIST + P&S BigData Science Institute; 5 authors)")
    print("  paper-only: no implementation/project URL in abs/HTML; exact-title GitHub repository search 0; snapshot 4 metadata files; no code/weights/data; no GPU/model/closed-loop/CARLA run")
    print("  method: temporal chunk joint adversarial-reactive diffusion on nuPlan; role-aware guidance J_adv (A only)/J_react (R only), scene guidance J_avoid+J_phys+J_lane; violating chunks/agents regeneration + kinematic correction (128 base denoising calls, ~208 avg); Nexus DiT 4 blocks hidden256 + Perceiver map encoder; 384 held-out scenes (128 each sudden brake/cut-in/crossing) x3 seeds")
    print("  results (paper HTML, 未实测): Table1 JARD conflict 63.9±2.8% (invalid3.3), evaded49.6±1.5%, preventable2.0±0.4%, unpreventable7.3±1.3%, collision3.43±0.20%, off-road5.56±0.22%, W1 accel.05/jerk.14 vs Nexus-CAT conflict16.4/evaded1.8/collision14.13, CTG++98.4/0.0/14.52, CCFM28.0/4.7/16.70; evaded/conflict≈77.6%; Table2 ablation; IDM/DP first at-fault feasible-A collisions20.3%/19.0% (matched onset32.4%/32.9%); DP fine-tune +1500 JARD safety-critical collision23.2→21.0% vs23.6% +1500 real (p=.021/.007; nominal no significant change)")
    print("  caveats: nuPlan-only 3 interaction types/single A-R pair; no code/weights/data; CCD models approximate; off-road rate higher than CTG++/CCFM; no CARLA0.9.16/B2D0.0.4/fixed-rig6V+LiDAR/radar/S5/LEAD; safety-critical scenario generation/planner stress-testing/fine-tuning watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
