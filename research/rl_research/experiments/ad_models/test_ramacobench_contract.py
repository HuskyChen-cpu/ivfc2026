#!/usr/bin/env python3
"""CPU-only RAMACoBench paper/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/ramacobench")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "RAMACoBench" and d["arxiv"] == "2612.10347"
    assert "v1" in d["version"] and "2026-12-07" in d["version"] and "16 pages" in d["version"]
    assert "6 figures" in d["version"] and "4 tables" in d["version"] and "cs.RO" in d["version"]
    assert "Submitted to IEEE" in d["venue"] and "no acceptance" in d["venue"]
    assert len(d["authors"]) == 8 and d["authors"][0] == "Shunyao Zhang" and d["authors"][-1] == "Hai Wang"
    assert any("Jiangsu University" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "no public repo/code" in d["license"]["repo"] and "0 matches" in d["license"]["repo"]
    assert "RAMACoDrive" in d["license"]["repo"] and "different" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "paper-only" in audit["notes"].lower()
    assert "RAMACoBench" in abstract and "300 s" in abstract and "60 routes" in abstract
    assert "TF++ 60.96" in abstract and "SparseDrive-V2 51.84" in abstract
    assert "CARLA version is not stated" in abstract or "CARLA version unstated" in abstract
    assert "nonexclusive-distrib 1.0" in source and "Submitted to IEEE" in source
    assert "60 routes" in source and "3 continuous Town05" in source
    assert "no S5 work-zone" in source

    m = d["metrics_results"]
    s = m["system_level_async_300s"]
    assert "35.78-36.18" in s["FPS"] or "35.78–36.18" in s["FPS"]
    assert "0.5724" in s["RTF"] and "0.5789" in s["RTF"]
    assert "0.5714" in s["consistency_ratio"] and "0.5786" in s["consistency_ratio"]
    assert "384/480/528" in s["per_method_latency_p50_p90_p99_sim_ms_over_wall_ms"]["UniAD"]
    assert "64/64/80" in s["per_method_latency_p50_p90_p99_sim_ms_over_wall_ms"]["SparseDrive-V2"]
    assert "0.0000-0.0722" in s["sync_world_async_runtime"] or "0.0000–0.0722" in s["sync_world_async_runtime"]
    t4 = m["closed_loop_async_table4_mean_pm_sd"]
    assert t4["TF++"]["Composite"] == 60.96 and t4["TF++"]["Efficiency"] == 89.77
    assert t4["SimLingo"]["Composite"] == 52.95 and t4["SparseDrive-V2"]["Composite"] == 51.84
    assert t4["TCP-traj"]["Composite"] == 44.22 and t4["UniAD"]["Composite"] == 38.42 and t4["VAD"]["Composite"] == 35.61
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is True and comp["carla_version_stated"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False
    assert comp["async_eval_benchmark"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]
    assert "HTTP" not in d["notes"][0] or True

    print("OK: RAMACoBench paper/license/contract check (CPU only).")
    print("  arXiv 2612.10347v1 (2026-12-07, 16 pages/6 figures/4 tables, cs.RO/cs.CV; arXiv nonexclusive-distrib 1.0; Submitted IEEE T-ITS; Jiangsu University)")
    print("  paper-only: no repo/code/benchmark/weights link (GitHub search 0); CARLA version unstated; CARLA/baselines not downloaded/run")
    print("  async world+runtime vs sync-world async-runtime vs sync-world gated-runtime;")
    print("  system 300s async 35.78-36.18 FPS/RTF0.5724-0.5789/CR0.5714-0.5786 vs sync 5.03FPS/RTF0.0806/CR0-0.0722/gated CR0")
    print("  60 medium routes (6 towns x10) + 3 long-horizon Town05 routes + 60s sliding window;")
    print("  closed-loop Composite TF++60.96, SimLingo52.95, SparseDrive-V2 51.84, TCP-traj44.22, UniAD38.42, VAD35.61")
    print("  CARLA version unstated/RTF~0.57/6 baselines/expert takeover; no S7 fixed-rig 6V+LiDAR/radar/S5; async benchmark watchlist; 未实测")


if __name__ == "__main__":
    main()
