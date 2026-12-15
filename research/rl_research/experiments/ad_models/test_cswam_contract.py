#!/usr/bin/env python3
"""CPU-only CS-WAM paper/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/cswam")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "CS-WAM" and d["arxiv"] == "2612.07204"
    assert "v1" in d["version"] and "7 pages" in d["version"] and "cs.RO" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 3 and d["authors"][0] == "Jianxun Cui"
    assert any("Harbin Institute of Technology" in a for a in d["affiliations"])
    assert any("Changan Automobile" in a for a in d["affiliations"])
    assert "nonexclusive" in d["license"]["paper"]
    assert "will be released upon publication" in d["license"]["repo"]
    assert "Tsinghua-MARS-Lab/Occ3D" in d["license"]["repo"] and "metadriverse/metadrive" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert "future release" in d["code"]["release_scope"] and "upon publication" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "nonexclusive" in audit["paper_license"] and "paper-only" in audit["notes"].lower()
    assert "2,400" in abstract and "89.8%" in abstract and "1.59 ms" in abstract
    assert "No code/weights yet" in source or "no code/weights" in source.lower()
    assert "longitudinal" in source.lower() and "MetaDrive" in source and "Occ3D-nuScenes" in source
    assert "not CARLA" in source or "no CARLA" in source.lower()
    assert "arXiv nonexclusive-distrib 1.0" in source
    assert "will be released upon publication" in source

    m = d["metrics"]
    occ = m["occupancy_coverage_90pct_target_5seeds"]
    assert occ["CS_WAM"]["Clean_ID"] == "90.3±0.2% / q=0.81m"
    assert occ["CS_WAM"]["Dropout_Hard"] == "89.8±0.1% / q=4.05m"
    assert occ["CS_WAM"]["Sector_Blindspot"] == "90.2±0.1% / q=4.44m"
    assert occ["Static_CP_q_0.51m"]["Dropout_Hard"] == "42.5±3.3%"
    assert occ["Static_CP_q_0.51m"]["Sector_Blindspot"] == "51.4±3.3%"
    md = m["metadrive_closed_loop_2400episodes_6controllers"]
    assert md["ID_Nominal"]["CS_WAM_collision"] == "0.0%"
    assert md["ID_Nominal"]["CS_WAM_RC"] == "83.6%"
    assert md["OOD_Traffic"]["CS_WAM_collision"] == "0.0%"
    assert md["OOD_Traffic"]["CS_WAM_violations"] == "31.0%"
    assert md["OOD_Traffic"]["Latent_WAM_unshielded_collision"] == "49.0±3.7%"
    assert md["OOD_Traffic"]["Static_CP_coverage"] == "66.3%"
    assert md["OOD_Traffic"]["CBF_QP_coverage"] == "12.1%"
    assert md["OOD_Sensor"]["CS_WAM_violations"] == "12.0%"
    lat = m["latency_single_core_cpu_xeon8358"]
    assert lat["CS_WAM"]["P50_ms"] == 1.593 and lat["CS_WAM"]["P99_ms"] == 1.750
    assert lat["CS_WAM"]["freq_Hz"] == 618
    assert lat["CBF_QP_SLSQP"]["P99_ms"] == 6.232
    assert "3.56" in lat["P99_improvement_vs_CBF_QP"]
    ab = m["ablation_metadrive_ood_traffic_3seeds"]
    assert ab["gamma_0_static"]["collisions"] == "18.3%"
    assert ab["H_5_default"]["violations"] == "30.0%"
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["planner_replacement"] is False and comp["safety_shield_only"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: CS-WAM paper/license/contract check (CPU only).")
    print("  arXiv 2612.07204v1 (2026-12-04, 7 pages, cs.RO; arXiv nonexclusive-distrib 1.0; no venue; HIT/CRIHIT/Changan)")
    print("  paper-only: no repo/code/weights; scripts will be released upon publication via official project repository; Occ3D/MetaDrive upstream links")
    print("  compact latent WAM (19-d ego + 240-d LiDAR -> z64; or 200x200x16 Occ3D) + unclipped online ACI + closed-form longitudinal KKT shield")
    print("  Occ3D/OccStress single-frame 5 seeds: CS-WAM coverage 89.8-90.5% (q 0.81->4.05-4.44m) vs Static-CP 42.5-51.4%; meta 2,400 episodes")
    print("  MetaDrive 0.4.3: 0.0% collisions all 4 suites; OOD-Traffic 49.0%->0.0%, violations 59.0%->31.0%, coverage 91.8% vs Static-CP 66.3%")
    print("  single-core Xeon 8358: P50 1.593ms/P99 1.750ms (618Hz), 3.56x lower P99 than CBF-QP 6.232ms; longitudinal-only/Occ3D+MetaDrive/no CARLA/6V/S5")
    print("  safety-shield/OOD conformal-fallback method watchlist")


if __name__ == "__main__":
    main()
