#!/usr/bin/env python3
"""CPU-only MOVER paper/code/license/contract check.

Reads local snapshot of arXiv 2611.30022v1 facts.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/mover")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    # Paper / license.
    assert d["model"] == "MOVER"
    assert d["title"] == "MOVER: Planning Beyond Motion"
    assert d["arxiv"] == "2611.30022" and d["version"].startswith("v1 (submitted 2026-11-23")
    assert "no venue" in d["venue"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Xiangyu Li"
    assert "University of Texas at Austin" in d["affiliations"] and "ETH Zurich" in d["affiliations"]
    assert d["license"]["paper"] == "arXiv nonexclusive-distrib 1.0"
    assert "no official code" in d["license"]["repo"]
    assert "0.55" in abstract and "96.52" in abstract and "4.1 ms" in abstract

    # No code/weights.
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert "total_count 0" in d["code"]["github_search"]
    assert d["weights"]["available"] == "none released"
    assert audit["repo"] is None and audit["code_available"] is False
    assert audit["release_scope"]["code"] is False and audit["release_scope"]["weights"] is False
    assert "no official code/weights found" in audit["notes"]

    # Method contract.
    m = d["method"]
    assert "ResWorld" in m["base_model"] and "BridgeDrive-LEAD" in m["base_model"]
    assert "N=8" in m["event_routing"] and "F>=2" in m["event_routing"]
    assert "removes one sampled past frame" in m["teacher"]
    assert "c_j = z_j(v) - beta*z_j(d)" in m["teacher"] and "beta=1" in m["teacher"]
    assert "unperturbed history" in m["student_router"] and "lambda_KL=1e-3" in m["student_router"]
    assert "rho=0.25" in m["allocation"] and "Fixed total routing mass" in m["allocation"]
    assert "0.2-m" in m["losses"] or "0.2-m margin" in m["losses"]
    assert "no direct ego status" in m["input_output_nuscenes"]
    assert "CARLA 0.9.15" in m["b2d_adaptation"] and "220-route" in m["b2d_adaptation"]
    assert "lr 1e-5" in m["training"]

    # Results / profiles.
    met = d["metrics"]
    p = met["nuscenes_primary_without_direct_planner_ego_status"]
    assert p["VAD_style_L2_m"] == 0.2845 and p["VAD_style_CR_pct"] == 0.0445
    assert p["UniAD_style_L2_m"] == 0.5528 and p["UniAD_style_CR_pct"] == 0.1172
    assert p["ResWorld_baseline"]["UniAD_style_L2_m"] == 0.65
    dia = met["nuscenes_with_direct_planner_ego_status_diamond"]
    assert (dia["VAD_style_L2_m"], dia["VAD_style_CR_pct"]) == (0.24, 0.03)
    assert (dia["UniAD_style_L2_m"], dia["UniAD_style_CR_pct"]) == (0.50, 0.09)
    b = met["bench2drive_220_closed_loop"]
    assert "CARLA 0.9.15" in b["protocol"] and "BridgeDrive-LEAD" in b["protocol"]
    assert b["MOVER_seed0"]["DS"] == 96.61 and b["MOVER_seed0"]["SR_pct"] == 90.00
    assert b["MOVER_seed0"]["successful_routes"] == "198/220"
    assert b["MOVER_3seed_mean"]["DS"] == 96.52 and b["MOVER_3seed_mean"]["DS_sd"] == 0.65
    assert b["MOVER_3seed_mean"]["SR_pct"] == 89.85 and b["MOVER_3seed_mean"]["SR_sd"] == 1.14
    assert b["uniform_routing_3seed"]["DS"] == 95.92 and b["uniform_routing_3seed"]["SR_pct"] == 88.64
    assert b["matched_finetuning_3seed"]["DS"] == 95.58 and b["matched_finetuning_3seed"]["SR_pct"] == 88.18
    assert b["BridgeDrive_LEAD_published"]["DS"] == 96.34
    pd = b["paired_differences_MOVER_minus_control"]
    assert pd["vs_uniform_DS"]["mean"] == 0.60 and pd["vs_uniform_DS"]["ci95"] == [-0.47, 1.67]
    assert pd["vs_uniform_DS"]["ci95"][0] < 0 < pd["vs_uniform_DS"]["ci95"][1]
    assert pd["vs_matched_finetuning_DS"]["ci95"] == [-0.15, 2.02]
    assert pd["vs_matched_finetuning_SR_pp"]["ci95"] == [0.37, 2.97]
    assert b["failure_counts_MOVER_seed0_220_routes"]["unsuccessful_routes"] == 22
    assert "not statistically significant" in b["note"] or "not statistically resolved" in b["note"]
    ab = met["ablations_nuscenes"]
    assert ab["routing_strategy"]["B2_learned_learned"]["L2"] == [0.2845, 0.5528]
    assert ab["teacher_target"]["S1_residual_only"]["L2"] == [0.3238, 0.6314]
    assert ab["teacher_target"]["S2_sensitivity_only"]["L2"] == [0.3021, 0.5864]
    prof = met["inference_latency_profile_nuscenes"]
    assert prof["ResWorld"]["RTX3090_ms"] == 38.4 and prof["MOVER"]["RTX3090_ms"] == 42.5
    assert prof["MOVER"]["GFLOPs"] == 296.3 and prof["MOVER"]["OrinX_ms"] == 70.5
    assert prof["MOVER"]["FPS"] == {"RTX3090": 23.5, "RTX4090": 36.8, "OrinX": 14.2}

    # Audit nuances / compatibility.
    f = d["code_audit_findings"]
    assert "No official" in f["no_code_found"]
    assert "model-relative" in f["method_nuances"]
    assert "0.131 and 0.117" in f["method_nuances"] and "0.125" in f["method_nuances"]
    assert "8.2 mm" in f["method_nuances"] and "1.6 mm" in f["method_nuances"]
    assert "not statistically resolved" in f["statistical_caveats"]
    assert "nonzero" in f["statistical_caveats"] or "closed-loop safety gain" in f["statistical_caveats"]
    assert "no S7 fixed-rig" in f["sensor_scope"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False
    assert any("no official MOVER code" in x for x in comp["blockers"])
    assert "not S7 deployable" in comp["s7_role"]
    assert "does not selectively prioritize static actors" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]
    assert "method watchlist" in source.lower()

    print("OK: MOVER paper/code/license/contract check (CPU only).")
    print("  arXiv 2611.30022v1 (arXiv nonexclusive; UT Austin + ETH Zurich; no venue stated); no code/weights repo found (GitHub search 0)")
    print("  Complementary event routing: history-occlusion teacher v_j vs pooled residual d_j; student router; fixed-mass BEV write + trajectory read")
    print("  nuScenes non-diamond UniAD L2 0.5528m/CR 0.1172%; B2D 220 BridgeDrive-LEAD 96.52±0.65 DS/SR 89.85±1.14% vs uniform 95.92±0.40 (DS CI crosses 0)")
    print("  RTX3090 42.5ms (+4.1ms, 23.5 FPS) 296.3 GFLOPs; static actors near-uniform 0.131/0.117; route swap <=8.2mm; no 6V/CARLA agent/work-zone; watchlist")


if __name__ == "__main__":
    main()
