#!/usr/bin/env python3
"""CPU-only PlanChange / AARI paper/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/planchange")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "PlanChange / AARI" and d["arxiv"] == "2612.05887"
    assert "v1" in d["version"] and "2026-12-03" in d["version"]
    assert "19 pages" in d["version"] and "9 figures" in d["version"] and "cs.CV" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 5 and d["authors"][0] == "Changjie Liu" and d["authors"][3] == "Nan Li"
    assert all("Tongji University" in a for a in d["affiliations"])
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "will be released" in d["license"]["repo"] and "no public repo" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert "will be released" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "paper-only" in audit["notes"].lower() and "CC BY 4.0" in audit["license_file"]
    assert "Code, protocol, and data will be released" in abstract
    assert "57.6%" in abstract and "0.950" in abstract and "43.5%" in abstract
    assert "CARLA 0.9.16" in source and "0.05 s" in source and "10 Hz" in source
    assert "no S5" in source or "not S5" in source
    assert "CC BY 4.0" in source

    mt = d["method"]
    assert "CARLA 0.9.16" in mt["matched_intervention_protocol"]
    assert "Town10HD" in mt["dataset"] and "393" in mt["dataset"] and "68 groups" in mt["dataset"]
    assert "84 groups" in mt["dataset"] and "131 responsive" in mt["dataset"]
    assert "0.52M" in mt["model"] and "65.8M" in mt["model"]
    assert "RTX 4090" in mt["training"] and "77-107 min" in mt["training"]
    assert "respons" in mt["labels"].lower()

    m = d["metrics"]
    t2 = m["carla_test_set2_table1"]
    assert t2["AARI_paired"]["RE"] == 1.111 and t2["AARI_paired"]["skill_pct"] == 57.6
    assert t2["AARI_paired"]["top_pct"] == 40.2 and t2["AARI_paired"]["AUROC"] == 0.950
    assert t2["AARI_paired"]["coverage_pct"] == 66.9 and t2["AARI_paired"]["test1_skill_pct"] == 43.2
    assert t2["AARI_paired"]["nuplan_minADE6"] == 0.787
    assert t2["AARI_mean_wo_paired"]["RE"] == 2.535 and t2["AARI_mean_wo_paired"]["skill_pct"] == 3.3
    assert t2["AARI_wo_paired"]["RE"] == 2.540 and t2["AARI_wo_paired"]["skill_pct"] == 3.1
    assert t2["IDM"]["RE"] == 1.760 and t2["IDM"]["skill_pct"] == 32.8 and t2["IDM"]["AUROC"] == 0.688
    assert t2["MTR_null"]["RE"] == 2.622 and t2["MTR_null"]["AUROC"] == 0.500
    assert "42%" in m["headline"] and "56%" in m["headline"] and "43.2%/57.6%" in m["headline"]
    alt = m["alternatives_table2"]
    assert alt["random_plans_2.5x_executions"]["skill_pct"] == 35.1
    assert alt["re_predict_closed_loop_MTR"]["skill_pct"] == 30.5
    assert alt["re_predict_closed_loop_AARI_mean_wo_paired"]["skill_pct"] == 28.1
    assert "43.5%" in m["unseen_plans"] and "115 admitted" in m["unseen_plans"]
    assert "-34.6%" in m["controller_transfer"] and "23.2%" in m["controller_transfer"]
    assert "16.2%" in m["nuplan_idm_matched_interventions"] and "0.835" in m["nuplan_idm_matched_interventions"]
    assert "0.01 m" in m["label_noise_and_repeat_gate"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is True and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["forecasting_protocol"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: PlanChange / AARI paper/license/contract check (CPU only).")
    print("  arXiv 2612.05887v1 (2026-12-03, 19 pages/9 figures, cs.CV/cs.LG/cs.RO; CC BY 4.0; no venue; Tongji University)")
    print("  paper-only: code/protocol/data 'will be released' but no repo/URL found (GitHub search 0); no MTR/AARI weights/CARLA/nuPlan downloads")
    print("  CARLA 0.9.16 matched interventions: sync 0.05s/0.01s substeps/no rendering; 1.1s history+8s future @10Hz; A/A_rep/B/B_rep repeat gate")
    print("  393 train/65 val groups; test1 Town03/05 84 groups (131 responsive), test2 Town06/07 68 groups (159 responsive); unseen towns")
    print("  AARI 0.52M on frozen 65.8M ReactSim-Bench MTR; L_fact+L_resp+L_anc+L_low+L_prior; one RTX 4090; 3000 updates 77-107 min")
    print("  test2: RE 1.111m/skill 57.6%/top 40.2%/AUROC 0.950/LFC 0.100/cov 66.9%; controls <=14%, IDM 32.8%; paired error -56%/-42%")
    print("  unseen plans 43.5% vs 1.5%; controller transfer magnitudes fail (skill -34.6%/23.2%); nuPlan IDM recovers 16.2%")
    print("  reactive-agent counterfactual evaluation watchlist; CARLA oracle no rendering, not S7 6V+radar/S5; 未实测")


if __name__ == "__main__":
    main()
