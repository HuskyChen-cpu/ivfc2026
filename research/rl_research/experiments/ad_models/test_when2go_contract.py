#!/usr/bin/env python3
"""CPU-only When2Go paper/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/when2go")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "When2Go" and d["arxiv"] == "2611.13494"
    assert "v1" in d["version"] and "2026-11-10" in d["version"] and "29 pages" in d["version"]
    assert "14 figures" in d["version"] and "17 tables" in d["version"] and "cs.RO" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 6 and d["authors"][0] == "Haohua Que" and d["authors"][-1] == "Handong Yao"
    assert d["affiliations"] == ["University of Georgia"]
    assert "CC BY-NC-SA 4.0" in d["license"]["paper"] and "non-commercial" in d["license"]["paper"]
    assert "no public repo/code/weights" in d["license"]["repo"]
    assert "no relevant official repo" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "paper-only" in audit["notes"].lower()
    assert "97.8" in abstract and "90.7" in abstract and "70.0" in abstract and "88.2" in abstract
    assert "18.0 M-parameter" in abstract and "LiDAR-only" in abstract
    assert "no lane changes" in abstract and "CC BY-NC-SA" in abstract
    assert "does not change" in abstract and "未实测" in abstract
    assert "CC BY-NC-SA 4.0" in source and "CARLA0.9.10.1" in source and "CARLA0.9.12" in source
    assert "no S7 fixed-rig" in source or "Not S7/S5 deployable" in source
    assert "24/138" in source

    m = d["metrics_results"]
    assert "18.0M" in d["method"]["architecture"] and "Class B" in d["method"]["category"]
    assert "S=60" in d["method"]["route_time_conflict_map"] and "64 candidate speed profiles" in d["method"]["route_time_conflict_map"]
    assert "0.27M" in d["method"]["order_gate"] and "+4.1" in d["method"]["order_gate"]
    assert "31,755" in d["method"]["training"]
    t1 = m["table1_main_closed_loop"]["When2Go"]
    assert t1["V2Xverse_DS"] == 70.0 and t1["V2Xverse_SR"] == 0.42
    assert t1["InterDrive_no_traffic_DS"] == 97.79 and t1["InterDrive_no_traffic_SR"] == 0.89
    assert t1["InterDrive_with_traffic_DS"] == 90.70 and t1["InterDrive_with_traffic_SR"] == 0.75 and t1["MDrive_DS"] == 88.16
    assert t1["MDrive_no_collision_share"] == 0.95
    assert "59.1" in m["table1_main_closed_loop"]["published_best_comparisons"]
    ab = m["ablations_table2_change_in_DS_on_seeds_of_repetition3"]
    assert ab["no_map_tokens_only"]["V2X"] == "-6.4" and ab["no_map_tokens_only"]["InterDrive_no_traffic"] == "-4.6"
    assert ab["no_partner_plans_in_map"]["InterDrive_no_traffic"] == "-6.0"
    assert ab["no_box_test_in_risk_labels"]["InterDrive_no_traffic"] == "-10.9"
    ch = m["imperfect_channel_table6_InterDrive_no_traffic"]
    assert ch["200ms_latency"] == "DS94.63 (-3.2)"
    assert ch["400ms"] == "DS91.35 (-6.4)" and ch["800ms"] == "DS90.22 (-7.6)"
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is True and "0.9.10.1" in comp["carla_version"] and "0.9.12" in comp["carla_version"]
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["cooperative_v2x"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: When2Go paper/license/contract check (CPU only).")
    print("  arXiv 2611.13494v1 (2026-11-10, 29 pages/14 figures/17 tables, cs.RO; CC BY-NC-SA 4.0; no venue; University of Georgia)")
    print("  paper-only: no official repo/code/weights/project URL (GitHub search 0); baseline checkpoints external; no CARLA/GPU/weights run")
    print("  cooperative end-to-end LiDAR-only 18.0M model: Class B intent broadcast + route-time conflict map 4xTx60 + 64 speed profiles + antisymmetric order gate 0.27M")
    print("  trained on released V2Xverse Town01-04/06 31,755 samples (Town05 held out), ~3h RTX PRO 6000, ~0.1s/vehicle forward; CARLA0.9.10.1 (V2Xverse/InterDrive), 0.9.12 (MDrive)")
    print("  results: V2Xverse70.00/0.42, InterDrive97.79/0.89 and90.70/0.75, MDrive95.0% collision-free/DS88.16; ablations map/plans/risk/box-test/order gate; 200-800ms channels")
    print("  no lane changes/traffic lights/stop signs, LiDAR-only, pairs stall24/138, simulation-only; CC BY-NC-SA, no S7 fixed-rig6V/CARLA0.9.16/S5; cooperative V2X watchlist; 未实测")


if __name__ == "__main__":
    main()
