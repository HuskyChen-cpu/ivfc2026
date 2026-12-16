#!/usr/bin/env python3
"""CPU-only proLearner paper-only metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/prolearner")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "proLearner" and d["arxiv"] == "2612.07925"
    assert "v1" in d["version"] and "2026-12-04" in d["version"] and "cs.RO" in d["version"]
    assert "8 pages" in d["version"] and "10 figures" in d["version"] and "CC BY 4.0" in d["version"]
    assert d["license"]["paper"] == "CC BY 4.0"
    assert "paper-only" in d["license"]["repo"] and "0" in d["license"]["repo"]
    assert len(d["authors"]) == 4 and d["authors"][0] == "Aliasghar Arab" and d["authors"][-1] == "Jingang Yi"
    assert any("New York University" in a for a in d["affiliations"])
    assert any("University of Florida" in a for a in d["affiliations"])
    assert any("Rutgers" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False and d["code"]["repo"] is None and d["code"]["commit"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] == 8 and audit["paper_tables"] == 3 and audit["paper_figures"] == 10
    assert audit["paper_license"] == "CC BY 4.0"
    assert "2612.07925v1" in source and "GitHub searches" in source and "return 0" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "100% success on 50 trials" in mr["abstract_headline"]
    assert "83% across a friction sweep" in mr["abstract_headline"]
    assert "0.28m/2.2deg" in mr["abstract_headline"] and "5.5m slot" in mr["abstract_headline"]
    assert "68% (99% last 100 episodes) vs 92% (100% last 300 episodes)" in mr["table2_end_of_phase"]
    assert "0.47m vs 0.28m" in mr["table2_end_of_phase"]
    assert "3.6deg vs 2.2deg" in mr["table2_end_of_phase"] and "30deg vs 53deg" in mr["table2_end_of_phase"]
    assert "mu=0.96 50%" in mr["table3_friction_sweep"] and "mu=1.00 100%" in mr["table3_friction_sweep"]
    assert "mu=1.04 60%" in mr["table3_friction_sweep"] and "noisy mu 81%" in mr["table3_friction_sweep"]
    assert "mu=0.95 78%" in mr["table3_friction_sweep"] and "mu=1.05 68%" in mr["table3_friction_sweep"]
    assert "0.98,1.02" in mr["table3_friction_sweep"] and "?" not in mr["table3_friction_sweep"]
    assert "15 m/s" in mr["real_vehicle"] and "10 m/s^2" in mr["real_vehicle"]
    assert "83 deg/s" in mr["real_vehicle"] and "G-Mini" in mr["real_vehicle"]
    assert "No published matched baseline" in mr["limitations"]
    assert "simulation-to-reality mismatch" in mr["limitations"]
    assert "coach-authored instructions" in mr["limitations"] and "one platform" in mr["limitations"]
    assert d["compatibility"]["code_available"] is False
    assert d["compatibility"]["carla_closed_loop_research"] is True
    assert d["compatibility"]["safe_rl_agile_control"] is True
    assert "watchlist" in d["compatibility"]["s7_role"] and "does not change" in d["compatibility"]["s7_role"]
    assert "no S5" in d["compatibility"]["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: proLearner paper-only metadata/license contract check (CPU only).")
    print("  arXiv 2612.07925v1 (2026-12-04, cs.RO, 8 pages/10 figures/3 main tables; CC BY 4.0; NYU Tandon ASAS/UF/General Autonomy/Rutgers; no venue; HTML full parsed, PDF partial/timeout)")
    print("  paper-only: no code/data URL on abs/HTML; GitHub search 0 (2026-12-16); snapshot 4 files; no code/weights/data; no GPU/CARLA/real vehicle")
    print("  method: proLearner safe RL CMDP/max-entropy SAC, state pose/velocity/relative env features, control steering/throttle/service brake/gated handbrake at50Hz, single-track bicycle/friction-circle/friction-band uncertainty, SUS envelope, coach-restricted near-optimal WC-safe action bands compiled by LLM, Theorem1 sample efficiency,5 phases E1 free-space drift→E2 slot→E3 tight refine→E4 robustness→E5 sim-real-sim, only model transfers, SAC Lagrangian constraint,50-episode/>=80% level gate, mass±4%; CARLA (version not stated)+real G-Mini Mini Cooper S")
    print("  results (paper): Table II180deg free-space E1 vs tight slot E3 success68%(99 last100) vs92%(100 last300), pos0.47 vs0.28m, heading3.6 vs2.2deg, peak side-slip30 vs53deg; Table III friction sweep180deg mu0.96 50%,0.97 63%,0.98 97%,0.99 97%,1.00 100%,1.01 97%,1.02 100%,1.03 83%,1.04 60%,noisy81%;90deg mu0.95 78%,1.00 100%,1.05 68%; abstract held-out90deg100%50trials nominal, clean180deg~83% sweep, training~92% success0.28m/2.2deg in5.5m slot; real G-Mini90deg ~15m/s peak lat10m/s2 yaw83deg/s; limitations no matched baseline/residual sim2real/coach+LLM bands/curriculum stall/one platform/guarantees only within friction band")
    print("  caveats agile drift-park safe-RL control in CARLA+real Mini test-bed not S7 fixed-rig6V/6x2/radar/B2D/S5 work-zone/LEAD; no code/weights/data; safe-RL/agile-control watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
