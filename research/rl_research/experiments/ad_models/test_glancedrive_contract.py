#!/usr/bin/env python3
"""CPU-only GlanceDrive paper/project-page/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/glancedrive")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "GlanceDrive" and d["arxiv"] == "2612.12009"
    assert "v1" in d["version"] and "20 pages" in d["version"] and "cs.RO" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 7 and d["authors"][0] == "Arash Akbari"
    assert "Honda Research Institute USA" in d["affiliations"][0]
    assert "Northeastern University" in d["affiliations"][1]
    assert "Honda Motor Co., Ltd." in d["affiliations"][2]
    assert "nonexclusive" in d["license"]["paper"]
    assert "Code coming soon" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert "GlanceDrive/..." in d["code"]["repo_link_placeholder"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "glancedrive.github.io" in d["code"]["project_page"]
    assert "Code coming soon" in audit["notes"] or "no CARLA" in audit["notes"].lower() or "Code coming soon" in source
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "nonexclusive" in audit["paper_license"]
    assert "glancedrive.github.io" in audit["project_page"]
    assert "Code coming soon" in source and "github.com/GlanceDrive/..." in source
    assert "Alpamayo 1.5" in abstract and "9.3" in abstract and "4.5" in abstract
    assert "77M" in source and "One-Pass Decide" in source and "Gaze Policy" in source
    assert "PhysicalAI-AV" in source and "nuReasoning" in source and "AlpaSim" in source
    assert "not CARLA" in source or "no CARLA" in source.lower() or "Not a planner / not CARLA" in source
    assert "arXiv nonexclusive-distrib 1.0" in source

    m = d["metrics"]
    pa = m["physicalai_av_open_loop_h100"]
    assert pa["Alpamayo_1.5"]["latency_ms"] == "1,284±113"
    assert pa["Alpamayo_GlanceDrive_dynamic"]["latency_ms"] == "137±27"
    assert pa["Alpamayo_GlanceDrive_dynamic"]["speedup"] == "9.34x"
    assert pa["Alpamayo_GlanceDrive_dynamic"]["minADE1"] == "1.458±0.217"
    assert pa["Alpamayo_GlanceDrive_dynamic"]["minADE6"] == "0.848±0.111"
    assert pa["Qwen_GlanceDrive_dynamic"]["speedup"] == "6.06x"
    nr = m["nureasoning_open_loop_h100"]
    assert nr["Alpamayo_1.5"]["NPS"] == 68.55
    assert nr["Alpamayo_GlanceDrive_dynamic"]["NPS"] == 70.68
    assert nr["Alpamayo_GlanceDrive_dynamic"]["latency_ms"] == 160
    assert nr["Alpamayo_GlanceDrive_dynamic"]["speedup"] == "10.10x"
    assert nr["Qwen_GlanceDrive_dynamic"]["speedup"] == "8.63x"
    al = m["alpasim_closed_loop_offline_h100_913scenes"]
    assert al["Alpamayo_1.5"]["latency_ms"] == 1320
    assert al["Alpamayo_GlanceDrive_dynamic"]["latency_ms"] == 294
    assert al["Alpamayo_GlanceDrive_dynamic"]["speedup"] == "4.49x"
    assert al["Alpamayo_GlanceDrive_dynamic"]["score_at_fault"] == 1.52
    rt = m["alpasim_realtime_rtxpro6000_913scenes"]
    assert rt["Alpamayo_1.5"]["off_road"].startswith("0.350")
    assert rt["Alpamayo_GlanceDrive_dynamic"]["collision_all"].startswith("0.081")
    assert rt["Alpamayo_GlanceDrive_dynamic"]["score_at_fault"].startswith("1.55")
    assert rt["drives_per_at_fault_incident_km"]["GlanceDrive_dynamic"] == 1.55
    edge = m["edge_latency_dynamic_ms_per_timestep_100clips_first_draw"]
    assert edge["RTX_PRO_6000"] == 91 and edge["RTX_4090"] == 155 and edge["Jetson_Thor"] == 399
    assert edge["speedup_vs_original"]["Jetson_Thor"] == "7.8x"
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["planner_replacement"] is False and comp["vla_acceleration"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: GlanceDrive paper/project-page/license/contract check (CPU only).")
    print("  arXiv 2612.12009v1 (2026-12-07, 20 pages, cs.RO; arXiv nonexclusive-distrib 1.0; no venue; Honda HRI/Northeastern/Honda)")
    print("  project page glancedrive.github.io says Code coming soon; Code link placeholder github.com/GlanceDrive/...; no repo/weights")
    print("  Glance encoder 77M + 64 delta tokens, Gaze Policy Look/Glance/Hold, One-Pass Decide 82/56 phrases; frozen Alpamayo1.5-10B/Qwen-Drive-1.0")
    print("  open-loop H100 PhysicalAI-AV 1,284->137 ms (9.34x), minADE1 1.784->1.458; nuReasoning NPS 68.55->70.68, 1,615->160 ms (10.10x)")
    print("  AlpaSim offline 913 scenes 1,320->294 ms (4.49x) score@fault 1.31->1.52; real-time RTX PRO 6000 dynamic collision 0.081 vs original 0.188")
    print("  Jetson Thor 399 ms/timestep (7.8x); 16-bit fits 24GB RTX4090; AlpaSim-only/no CARLA/6V/S5; VLA-latency watchlist")


if __name__ == "__main__":
    main()
