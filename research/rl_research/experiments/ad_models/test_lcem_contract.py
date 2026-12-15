#!/usr/bin/env python3
"""CPU-only LCEM paper/code-availability/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/lcem")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "LCEM" and d["arxiv"] == "2612.02001"
    assert "v1" in d["version"] and "2026-12-01" in d["version"] and "23 pages" in d["version"]
    assert "15 figures" in d["version"] and "17 tables" in d["version"] and "cs.RO" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 2 and d["authors"][0] == "Simon Idoko" and d["authors"][-1] == "Arun Kumar Singh"
    assert d["affiliations"] == ["University of Tartu, Estonia"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "github.com/cisimon7/LCEM-Autonomous-Driving" in d["license"]["repo"]
    assert "HTTP 404" in d["license"]["repo"] and "no accessible repo" in d["license"]["repo"]
    assert d["code"]["available"] is False and "404" in d["code"]["repo"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and "404" in audit["repo_link"]
    assert "HTTP 404" in audit["notes"] and "paper audit" in audit["notes"].lower()
    assert "Longest6 v2" in abstract and "61" in abstract and "68" in abstract
    assert "128" not in abstract  # watch out: no stale number claims
    assert "60.19%" in abstract and "90.74%" in abstract
    assert "code URL 404" in source or "HTTP 404" in source
    assert "CARLA 0.9.15" in source and "0.9.16" in source
    assert "no S5 work-zone" in source
    assert "no S7 6V" in source or "no S7 6V+LiDAR/radar" in source or "no S7 6V+radar" in source

    m = d["metrics_results"]
    l6 = m["longest6_v2_carla_0_9_15_36_routes_x3"]
    assert l6["LCEM_ensemble"]["DS"] == "61±2" and l6["LCEM_ensemble"]["RC"] == "91±2"
    assert l6["LCEM_ensemble"]["Time_ms"] == 28 and l6["LCEM_smoothed_references"]["DS"] == "68±4"
    assert l6["PDM-Lite"]["DS"] == 73 and l6["CaRL_v1_1"]["DS"] == 73 and l6["PlanT"]["DS"] == "62±2"
    dyn = m["custom_dynamic_slow_traffic_18_routes_x6"]
    assert dyn["LCEM_ensemble"]["DS"] == "77±5" and dyn["LCEM_ensemble"]["Clean"] == "60.19%"
    assert dyn["LCEM_ensemble"]["Time_ms"] == 21.41 and dyn["PDM-Lite"]["DS"] == "61±7"
    assert dyn["PlanT"]["DS"] == "48±4" and dyn["CaRL"]["DS"] == "57±3"
    assert "0.19 per km" in dyn["lane_departures"]["LCEM"] and "1.05" in dyn["lane_departures"]["CaRL"]
    stat = m["custom_static_parked_vehicles_18_routes_x3"]
    assert stat["LCEM_ensemble"]["DS"] == "99±1" and stat["LCEM_ensemble"]["Clean"] == "90.74%"
    assert stat["PDM-Lite"]["DS"] == "74±3" and stat["CaRL"]["DS"] == "26±5"
    ab = m["ablations"]
    assert "DS8±0/RC14±0" in ab["unstructured_no_CEM_conservative"]
    assert "DS60±4/RC89±1" in ab["unstructured_no_CEM_conservative"]
    assert "428,000" in m["simulator_throughput"] and "512" in m["simulator_throughput"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is True and comp["carla_version"] == "0.9.15 (Leaderboard 2.0/Longest6 v2)"
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["privileged_planner"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: LCEM paper/code-availability/contract check (CPU only).")
    print("  arXiv 2612.02001v1 (2026-12-01, 23 pages/15 figures/17 tables, cs.RO; arXiv nonexclusive-distrib 1.0; no venue; University of Tartu)")
    print("  paper claims code github.com/cisimon7/LCEM-Autonomous-Driving but 2026-12-16 HTTP 404; GitHub API/search 0; no code/weights/LICENSE")
    print("  privileged LCEM learned trajectory optimizer (JAX/Equinox; K=5 x N=64 x H=60@10Hz; 8 cost terms; context encoder/cost/decoder+residuals/ensemble)")
    print("  trained only in straight-road lightweight sim (3,740 episodes/1.18M samples; IDM/MOBIL); IL 2-stage + ARS RL 24,116 residual params; RTX5090 428k env steps/s")
    print("  CARLA0.9.15 Leaderboard2.0 Longest6 v2 108 runs: ensemble DS61±2/RC91±2; smoothed refs 68±4/98±1; no-CEM ablation DS8/RC14")
    print("  dynamic slow traffic 108 runs: 77±5/86±3 clean60.19%; static parked 54 runs: 99±1/99±1 clean90.74%; privileged inputs/no perception")
    print("  code URL 404/no weights; no S7 fixed-rig 6V+LiDAR/radar, no S5 work-zone; CARLA0.9.15 not 0.9.16/B2D; privileged trajectory-optimizer watchlist; 未实测")


if __name__ == "__main__":
    main()
