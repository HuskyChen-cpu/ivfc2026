#!/usr/bin/env python3
"""CPU-only ChassisHarness paper/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/chassisharness")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "ChassisHarness" and d["arxiv"] == "2612.19520"
    assert "v1" in d["version"] and "2026-12-12" in d["version"] and "14 pages" in d["version"]
    assert "9 figures" in d["version"] and "7 tables" in d["version"] and "cs.RO" in d["version"]
    assert "PREPRINT" in d["version"] and "submitted to IEEE" in d["version"]
    assert len(d["authors"]) == 4 and d["authors"][0] == "Yuan Ji" and d["authors"][-1] == "Chen Lv"
    assert any("Nanyang Technological University" in a for a in d["affiliations"])
    assert any("Tsinghua University" in a for a in d["affiliations"])
    assert "nonexclusive" in d["license"]["paper"]
    assert "no public repo/code/weights" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "paper-only" in audit["notes"].lower()
    assert "0/60" in abstract and "40.0%–70.0%" in abstract and "CarSim" in abstract
    assert "CarSim 2019.0" in source and "27-DOF" in source and "CARLA/S7" in source
    assert "S5" in source and ("no S5" in source or "not S5" in source or "planner/S5" in source or "CARLA/S7 6V+radar/LiDAR/S5" in source)
    assert "arXiv nonexclusive-distrib 1.0" in source

    m = d["metrics"]
    pa = m["paired_ablations_table4"]
    assert "clr +1.15" in pa["S2_Latency"]["ChassisHarness"] and "|beta|2.03" in pa["S2_Latency"]["ChassisHarness"]
    assert "clr-0.13" in pa["S2_Latency"]["DirectAgent"] and "30.27" in pa["S2_Latency"]["DirectAgent"]
    assert "clr +0.97" in pa["S3_Hallucination_Fault"]["ChassisHarness"]
    assert "6/7 (85.7%)" in m["speed_curve_sweep_table5_S2"]["ChassisHarness"]
    assert "0/7 (0.0%)" in m["speed_curve_sweep_table5_S2"]["ReactiveCBFQP"]
    mc = m["monte_carlo_latency"]
    assert "0/60" in mc["ChassisHarness"] and "5.96%" in mc["ChassisHarness"]
    assert "40.0%–70.0%" in mc["direct_agent"]
    llm = m["live_llm_closed_loop_table7"]
    assert "97/97" in llm["schema_valid"] and "291.4–368.5 ms" in llm["Gemma4_E4B"]
    assert "848.7–1221.5 ms" in llm["Qwen3_8B"] and "4110 ms" in llm["Gemma4_E4B"]
    assert "4.09°" in llm["Gemma4_E4B"] and "79.71°" in llm["Gemma4_E4B"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["safety_harness"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: ChassisHarness paper/license/contract check (CPU only).")
    print("  arXiv 2612.19520v1 (2026-12-12, 14 pages/9 figures/7 tables, cs.RO; arXiv nonexclusive-distrib 1.0; PREPRINT submitted IEEE; NTU/Tsinghua)")
    print("  paper-only: no repo/code/weights/URL (GitHub search 0); CarSim 2019.0 27-DOF/Ollama/Gemma 4 E4B/Qwen3-8B not downloaded/run")
    print("  Agent=Model(M)+Harness(H 100Hz four pillars)+Skills(S1 VMC)+Veto(S0 1kHz ABS); S2 async 1-10Hz proposals only")
    print("  paired S1-S3: ChassisHarness no collision/no lane-out; S2 clr+1.15m/|beta|2.03° vs direct clr-0.13/30.27°/reactive off-lane CBF72%")
    print("  speed/curve sweep S2 safe pass 6/7 vs reactive 0/7/direct 1/7; Monte Carlo latency 100-1100ms/25% stalls: 0/60 spin-outs vs 40-70%")
    print("  live Gemma4 E4B/Qwen3-8B 97/97 JSON valid; 291-1221ms latencies/4.11s cold start bridged; Gemma S3 stability 4.09° vs direct 79.71° but lane excursion")
    print("  CarSim chassis not CARLA/S7 6V+radar/LiDAR; injected friction priors; n=1 paired/live episodes; no S5; safety-harness watchlist; 未实测")


if __name__ == "__main__":
    main()
