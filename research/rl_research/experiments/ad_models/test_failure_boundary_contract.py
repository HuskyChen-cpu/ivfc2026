#!/usr/bin/env python3
"""CPU-only Failure-Boundary Profiles paper/repo/measurement-chain contract check."""
from __future__ import annotations
import json
import sys
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/failure_boundary")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Failure-Boundary Profiles" and d["arxiv"] == "2611.06453"
    assert "v1" in d["version"] and "2026-11-04" in d["version"] and "16 pages" in d["version"]
    assert "12 figures" in d["version"] and "3 tables" in d["version"] and "cs.RO" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 3 and d["authors"][0] == "Milan Bulat" and d["authors"][-1] == "Ellington Kirby"
    assert "Social Chaos Lab" in d["affiliations"] and "valeo.ai" in d["affiliations"]
    assert "CC BY 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "CC BY 4.0" in lic and "MIT" in lic and "Fail2Drive" in lic and "NOASSERTION" in lic
    code = d["code"]
    assert code["available"] is True and code["repo"] == "https://github.com/speedym/failure-boundary-profiles"
    assert code["tag"] == "v1.0-paper" and code["commit"] == audit["commit"] == "1e1f6cb2814fa5b59bf082208aeea8269acba145"
    assert code["files"] == 2893 and code["bytes"] == 643464688 and code["verified"] is True
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "Failure-Boundary" in abstract and "0.74" in abstract and "0.60" in abstract and "decision accuracy" in abstract
    assert "CC BY 4.0" in source and "MIT" in source and "CARLA 0.9.15" in source and "Isaac Sim 5.1" in source
    assert "no S7 fixed-rig" in source and "no S5 work-zone" in source and "does not change" in source

    mr = d["metrics_results"]
    t1 = mr["charger_gauntlet_table1_driving_score_overall_passable_blocked_and_blocked_outcomes"]
    assert t1["Expert_PDM_Lite"]["all"] == 59.2 and t1["Expert_PDM_Lite"]["stop"] == 12
    assert t1["TFv6"]["all"] == 64.3 and t1["TFv6"]["blocked"] == 39.1 and t1["TFv6"]["stop"] == 12
    assert t1["TFpp"]["blocked"] == 40.6 and t1["TFpp"]["stop"] == 12
    assert t1["SimLingo"]["blocked"] == 52.2 and t1["SimLingo"]["stop"] == 0 and t1["SimLingo"]["contact"] == 12
    assert t1["BridgeDrive"]["all"] == 62.7 and t1["BridgeDrive"]["stop"] == 0
    assert t1["HiP_AD"]["stop"] == 11 and t1["HiP_AD"]["contact"] == 1
    assert "PlanT_2.0_star_table1" in t1 and t1["PlanT_2.0_star_table1"]["all"] == 72.5
    t2 = mr["decision_accuracy_table2_avg_DS_and_DA_95CI"]["Driving_CARLA"]
    assert t2["Expert_PDM_Lite"]["DA"] == 0.74 and t2["Expert_PDM_Lite"]["CI"] == [0.67, 0.81]
    assert t2["TFv6"]["DA"] == 0.60 and t2["TFv6"]["CI"] == [0.53, 0.68]
    assert t2["BridgeDrive"]["DA"] == 0.26 and t2["SimLingo"]["DA"] == 0.28 and t2["TFpp"]["DA"] == 0.49
    assert t2["PlanT_2.0_ckpt3"]["DA"] == 0.50 and t2["PlanT_2.0_ckpt3"]["CI"] == [0.50, 0.50]
    assert t2["HiP_AD"]["DA"] == 0.44
    assert mr["decision_accuracy_table2_avg_DS_and_DA_95CI"]["Warehouse_Isaac"]["X_Mobility"]["DA"] == 0.34
    b = mr["gauntlet_boundaries_commitment_and_competence_m"]
    assert "2.82 [2.59,3.06]" in b["TFv6"] and "2.84 [2.59,3.14]" in b["TFv6"]
    assert "3.14 [3.02,3.26]" in b["Expert_PDM_Lite"] and "flat 1.00" in b["BridgeDrive"]
    assert any("TFv6 waits 6/29" in x for x in mr["key_findings"])
    assert any("53.7 vs 32.2" in x for x in mr["key_findings"])

    ca = d["code_audit"]
    assert "358 files" in ca["cpu_check"] and "116 accepted/11 refused" in ca["cpu_check"]
    assert "17 campaigns" in ca["cpu_check"] and "RE-STAMP" in ca["cpu_check"]
    assert "synthetic decision accuracy 0.75" in ca["cpu_check"]
    assert "Publication tag" not in ca["snapshot"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is True and comp["carla_version"].startswith("0.9.15")
    assert comp["work_zone"] is False and comp["code_available"] is True and comp["evaluation_protocol"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]
    assert audit["repo_verified"] is True and audit["repo_files"] == 2893 and audit["repo_bytes"] == 643464688
    assert "composite root LICENSE" in audit["license_file"]

    # Snapshot evidence
    proof = json.loads((REPO / "code/scl/PUBLIC_PROOF.json").read_text())
    export = json.loads((REPO / "code/scl/PUBLIC_EXPORT.json").read_text())
    assert len(proof["campaigns"]) == 17
    assert sum(k.startswith("campaign_carla") for k in proof["campaigns"]) == 9
    assert sum(k.startswith("campaign_isaac") for k in proof["campaigns"]) == 8
    assert all(v["proven"] is True for v in proof["campaigns"].values())
    assert all(v["verdict"] == "verdict: RE-STAMP" for v in proof["campaigns"].values())
    assert all(v["score_rc"] == 0 and v["freeze_rc"] == 0 for v in proof["campaigns"].values())
    assert export["n_files"] == 358 and len(export["families"]) == 10
    assert sum(f["accepted"] for f in export["families"]) == 116
    assert sum(f["refused"] for f in export["families"]) == 11
    assert len(export["scl_families"]) == 97
    assert (REPO / "code/LICENSE").is_file() and "Creative Commons Attribution 4.0" in (REPO / "code/LICENSE").read_text()
    assert (REPO / "code/scl/scl_core/stats/decision.py").is_file()
    assert (REPO / "code/scl/scl_core/stats/boundary.py").is_file()
    assert "Failure-Boundary measurement-chain CPU check OK" in (REPO / "cpu_check_output.txt").read_text()

    # Run released measurement chain functions on snapshot (pure CPU/numpy)
    sys.path.insert(0, str(REPO / "code/scl"))
    from scl_core.stats.decision import accuracy, BOOTSTRAP_SEED
    from scl_core.stats.boundary import analyze, wilson
    r = accuracy([{"family": "synthetic", "pass": {"n": 20, "k": 10}, "wait": {"n": 10, "k": 10}}], B=500, seed=BOOTSTRAP_SEED)
    assert abs(r["value"] - 0.75) < 1e-9 and r["case"] == "measured"
    r2 = accuracy([{"family": "deg", "pass": {"n": 10, "k": 10}, "wait": {"n": 10, "k": 0}}], B=200, seed=BOOTSTRAP_SEED)
    assert r2["value"] == 0.5 and r2["interval"] == [0.5, 0.5] and r2["case"].startswith("degenerate")
    b1 = analyze([(1.0, 3, 0), (2.0, 3, 0), (3.0, 3, 3), (4.0, 3, 3)])
    assert b1["method"] == "bracket" and b1["reason"] == "separated" and abs(b1["boundary"] - 2.5) < 1e-9
    b2 = analyze([(1.0, 3, 3), (2.0, 3, 3)])
    assert b2["method"] == "flat" and b2["reason"] == "all_success" and b2["boundary"] is None
    w = wilson(5, 10)
    assert w[0] < 0.5 < w[1]

    print("OK: Failure-Boundary Profiles paper/repo/measurement-chain contract check (CPU only).")
    print("  arXiv 2611.06453v1 (2026-11-04, 16 pages/12 figures/3 tables, cs.RO/cs.CV/cs.SE; CC BY 4.0; no venue; Social Chaos Lab/valeo.ai)")
    print("  repo tag v1.0-paper commit 1e1f6cb (2893 files/643464688 bytes): composite LICENSE CC BY4.0 scenarios/docs + MIT scl/ chain + MIT vendored Fail2Drive")
    print("  PUBLIC_EXPORT: 358 files/10 families/116 accepted/11 refused/97 scl_families; PUBLIC_PROOF: 17 campaigns (9 CARLA+8 Isaac) all proven/RE-STAMP/rc0")
    print("  CPU import released decision.py/boundary.py: synthetic DA0.75[0.65,0.85], degenerate0.5[0.5,0.5], missing-side named; bracket2.5(2.0,3.0), flat None")
    print("  Table2 DA: Expert0.74[0.67,0.81], TFv6 0.60[0.53,0.68], BridgeDrive0.26[0.18,0.35]; Charger gauntlet blocked DS SimLingo52.2(0/12 stop) vs TF++/TFv640.6/39.1(12/12 stop)")
    print("  CARLA0.9.15 Town13/Town03 + 3 Isaac; CARLA0.9.16/S7 fixed-rig6V+radar/LiDAR/S5 work-zone absent; eval/failure-boundary watchlist; 未实测")


if __name__ == "__main__":
    main()
