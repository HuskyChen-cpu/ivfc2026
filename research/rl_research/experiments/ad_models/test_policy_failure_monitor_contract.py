#!/usr/bin/env python3
"""CPU-only Policy-Conditioned Future-Failure Monitoring paper-only metadata/license check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/policy_failure_monitor")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Policy-Conditioned Future-Failure Monitoring" and d["arxiv"] == "2612.24487"
    assert "v1" in d["version"] and "2026-12-15" in d["version"] and "cs.RO" in d["version"]
    assert "11 pages" in d["version"] and "6 tables" in d["version"] and "5 figures" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["version"] and "CC BY 4.0" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"] and "IEEE" in d["license"]["paper"]
    assert "paper-only" in d["license"]["repo"] and "returns 0" in d["license"]["repo"]
    assert "ScenarioNet" in d["license"]["repo"] and "MetaDrive" in d["license"]["repo"]
    assert len(d["authors"]) == 3 and d["authors"][0] == "Willams de Lima Costa" and d["authors"][-1] == "Veronica Teichrieb"
    assert any("Federal University of Pernambuco" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only metadata snapshot (4 files)" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] == 11 and audit["paper_tables"] == 6 and audit["paper_figures"] == 5
    assert "2612.24487v1" in source and "ScenarioNet" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "Tracking controller 500/0.866/0.034/0.030/0.679" in mr["table2_rollout_policies"]
    assert "BC-Ref 500/0.866/0.030/0.026/0.687" in mr["table2_rollout_policies"]
    assert "BC-Default 200/0.650/0.295/0.100/0.652" in mr["table2_rollout_policies"]
    assert "Future failure-30 Full context 0.498/0.831/0.487/0.055/0.433/0.556/0.100/0.929/11.308" in mr["table3_monitor_performance"]
    assert "Distance/TTC 0.244/0.608/0.206/0.070/0.139/0.400/0.224/0.929/19.077" in mr["table3_monitor_performance"]
    assert "Future crash-30 Full context 0.485/0.832/0.507/0.055/0.496/0.519/0.081/1.000/6.692" in mr["table3_monitor_performance"]
    assert "Composite VRU-risk-30 Full context 0.782/0.835/0.692" in mr["table3_monitor_performance"]
    assert "Future failure-30 ΔAUPRC 0.255" in mr["table4_deltas"] and "+0.2545 failure/+0.2407 crash" in mr["table4_deltas"]
    assert "Future failure-30 Full context Prec0.348/Rec0.627/F1 0.448" in mr["table5_alert_budget"]
    assert "Future crash-30 Full 0.351/0.637/0.452" in mr["table5_alert_budget"]
    assert "BC-Ref vs BC-Default 200/0.240/0.575/0.465/0.273/0.199" in mr["table6_policy_conditioned"]
    assert "Tracking vs BC-Ref 500/0.190/0.198/0.020/0.902/0.940" in mr["table6_policy_conditioned"]
    assert "0.860" in mr["braking_diagnostic"] and "0.350" in mr["braking_diagnostic"] and "0.625" in mr["braking_diagnostic"]
    assert "Offline monitoring only" in mr["limits"] and "500" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["s7_candidate"] is False
    assert comp["vru_failure_monitoring"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: Policy-Conditioned Future-Failure Monitoring paper-only metadata/license contract check (CPU only).")
    print("  arXiv 2612.24487v1 (2026-12-15, cs.RO/cs.LG, 11 pages/6 tables/5 figures; arXiv nonexclusive-distrib 1.0 + PDF IEEE submission/CC BY 4.0 notices; Voxar Labs/UFPE; no venue)")
    print("  paper-only: no code/data/project URL in abs/HTML/PDF; GitHub search 0 on 2026-12-16; snapshot 4 metadata files; no weights/data; no GPU/CARLA")
    print("  method: offline policy-conditioned short-horizon failure monitoring in ScenarioNet VRU interactions executed in MetaDrive; 500 scenarios (491 Waymo Open Motion+9 nuScenes mini); policies Tracking/BC-Ref/BC-Default/SAC-250k/CrossQ-250k; H=30 steps (~3s) labels Future failure-30/Future crash-30/Composite VRU-risk-30; Distance/TTC, surrogate kinematics, context-only, full-context gradient-boosted tree monitors")
    print("  results (paper): Table2 episodes Tracking500 .866/.034/.030/.679, BC-Ref500 .866/.030/.026/.687, BC-Default200 .650/.295/.100/.652; Table3 Future failure-30 full AUPRC.498/AUROC.831/F1.487/Brier.055/Prec.433/Rec.556/alert.100/event.929/lead11.308 vs Distance/TTC .244/.608/.206/.070/.139/.400/.224/.929/19.077; Future crash-30 full .485/.832/.507/.055/.496/.519/.081/1.000/6.692 vs .244/.605/.204/.069/.136/.404/.230/1.000/18.538; composite full .782/.835/.692 vs .755/.797/.667; Table4 ΔAUPRC .255/.241; Table5 20% budget full recall .627/.637 vs .373/.356; Table6 BC-Ref vs BC-Default label change .465/.305, Jaccard .273/.358, Spearman .199/.379; Tracking vs BC-Ref .020/.018; braking diagnostic arrival .860->.350 route .753->.625")
    print("  caveats offline monitoring only/no actions, sparse labels/non-uniform bootstrap intervals, context-only route-progress cues, weaker RL transfer diagnostics, ScenarioNet/MetaDrive only, no code/weights/data, not CARLA0.9.16/B2D/fixed-rig6V/S5; VRU safety-monitoring/policy-conditioned evaluation watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
