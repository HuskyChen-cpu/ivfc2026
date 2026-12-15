#!/usr/bin/env python3
"""CPU-only Wander paper/license/contract check.

Paper + repo-metadata snapshot only (no public code/weights).
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/wander")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    repo_readme = (REPO / "repo_README.md").read_text()

    assert d["model"] == "Wander"
    assert d["title"] == "Learn to Drive, Then Drive to Learn: Re-Querying World-Model Experts for One Closed-Loop Policy"
    assert d["arxiv"] == "2612.11204" and "v1 (2026-12-07" in d["version"]
    assert "AAAI 2027" in d["venue"] and "accepted" in d["venue"]
    assert len(d["authors"]) == 7 and d["authors"][0] == "Yuhang Zhang"
    assert any("Tongji" in a for a in d["affiliations"])
    assert any("UNC Chapel Hill" in a for a in d["affiliations"])
    assert d["license"]["paper"] == "arXiv nonexclusive-distrib 1.0"
    assert "no LICENSE" in d["license"]["repo"]
    assert d["license"]["weights"] == "no public weights"
    assert "AAAI 2027" in abstract and "90.4%" in abstract

    assert audit["github_license"] is None
    assert audit["commit"].startswith("86495e2f")
    assert d["code"]["commit"].startswith("86495e2f")
    assert audit["repo_size_kb"] == 3768 and audit["stargazers"] == 0
    assert audit["code_available"] is False and audit["weights_available"] is False
    assert len(audit["tree_files"]) == 7
    assert "README.md" in audit["tree_files"] and "paper/Wander.pdf" in audit["tree_files"]
    assert not any(f.endswith(".py") for f in audit["tree_files"])
    assert d["code"]["available"] is False
    assert "coming soon" in d["code"]["status"]
    assert d["weights"]["available"] is False and d["weights"]["downloaded"] is False

    # Paper/repo statements visible in snapshot.
    assert "Code: coming soon" in repo_readme
    assert "Trust me, very SOOOOON." in repo_readme
    assert "90.4%" in repo_readme
    assert "no public code/weights" in source.lower()
    assert "no LICENSE" in source
    assert "privileged semantic BEV" in source
    assert "discrete acceleration/steering" in source

    m = d["method"]
    assert m["tasks"]["benchmark"] == "CarDreamer (CARLA)"
    assert m["tasks"]["five_tasks"] == ["Left Turn", "Right Turn", "Lane Merge", "Roundabout", "Overtake"]
    assert "privileged semantic BEV" in m["tasks"]["observation"]
    assert "discrete" in m["tasks"]["action"]
    assert "road-to-agent" in m["stage1_experts"]
    assert "Transformer-MoE" in m["stage2_student"]
    assert "RSSM" in m["stage3_opd"] and "soft action distribution" in m["stage3_opd"]

    met = d["metrics"]
    assert met["experts_mean_success_pct"] == 97.9
    assert met["offline_student_mean_success_pct"] == 76.8
    assert met["hard_bc_mean_pct"] == 71.3
    assert met["denseffn_mean_pct"] == 72.3
    assert met["continued_offline_mean_pct"] == 68.5
    assert met["fresh_expert_mean_pct"] == 60.1
    assert met["dart_mean_pct"] == 64.0
    assert met["opd_mean_success_pct"] == 90.4
    assert met["opd_rounds"] == 9 and met["opd_simulator_steps_m"] == 0.88
    assert met["opd_fraction_of_expert_training_pct"] == 15
    assert met["opd_per_task_pct"] == {
        "Right Turn": 95.3, "Overtake": 98.7, "Lane Merge": 86.3,
        "Roundabout": 87.7, "Left Turn": 84.0,
    }
    assert met["offline_per_task_pct"] == {
        "Right Turn": 91.0, "Overtake": 85.0, "Lane Merge": 56.3,
        "Roundabout": 81.7, "Left Turn": 70.0,
    }
    assert met["expert_takeover_rescue"] == "97 of 102 triggered episodes"
    assert met["student_ablations_pct"]["Full"] == 76.8
    assert met["student_ablations_pct"]["-Road routing"] == 70.6

    c = d["compatibility"]
    assert c["s7_direct_dropin"] is False and c["fixed_rig_6v"] is False
    assert c["carla_b2d_220"] is False and c["work_zone"] is False
    assert any("no public code or weights" in x for x in c["blockers"])
    assert any("privileged semantic BEV" in x for x in c["blockers"])
    assert any("not B2D 220" in x for x in c["blockers"])
    assert "no work-zone/S5" in c["s5_relation"]
    assert "not deployable on S7" in c["s7_role"]

    assert "Wander" in source and "AAAI 2027" in source
    assert "no public code/weights/license" in source or "no LICENSE" in source
    assert "no work-zone/S5" in d["notes"][-1] or "no work-zone/S5" in d["notes"][1]
    assert "carDreamer" in source.lower() or "CarDreamer" in source
    assert "distillation caps" in source.lower()

    print("OK: Wander paper/license/contract check (CPU only).")
    print("  arXiv 2612.11204v1 (AAAI 2027 accepted, paper arXiv nonexclusive); repo 86495e2f has no code/weights/LICENSE")
    print("  5 privileged-BEV CarDreamer CARLA tasks (Left/Right/Lane Merge/Roundabout/Overtake), discrete actions")
    print("  experts 97.9% -> offline student 76.8% -> OPD 90.4% (9 rounds, 0.88M steps); continue offline 68.5%")
    print("  not sensor-based/continuous/S7 fixed-rig 6V; no CARLA/B2D code; method watchlist")


if __name__ == "__main__":
    main()
