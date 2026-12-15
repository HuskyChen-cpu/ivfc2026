#!/usr/bin/env python3
"""CPU-only Out of Nowhere / OoN-Bench paper/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/out_of_nowhere")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Out of Nowhere / OoN-Bench" and d["arxiv"] == "2612.14180"
    assert "v1" in d["version"] and "2026-12-09" in d["version"] and "36 pages" in d["version"]
    assert "3 main tables" in d["version"] and "3 main figures" in d["version"] and "cs.CV" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert d["authors"] == ["Nima Sedaghat"]
    assert any("Volkswagen Group of America" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "no public repo/code" in d["license"]["repo"] and "0 relevant matches" in d["license"]["repo"]
    assert "public subset" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "paper-only" in audit["notes"].lower()
    assert "1164 scored clips" in abstract and "507 verified windows" in abstract and "35" in abstract and "84%" in abstract
    assert "no code" in abstract.lower() and "does not change" in abstract
    assert "nonexclusive-distrib 1.0" in source and "1164 scored clips" in source
    assert "no CARLA" in source or "Not a driving model/CARLA" in source or "no CARLA" in source.lower()
    assert "does not change" in source

    mr = d["metrics_results"]
    st = mr["stress_test_table2_verified_windows_all_n507"]
    assert st["Alpamayo_1.5_Nano_10B_VLA"]["Perceive_1.0s"] == "0.35 [0.31,0.39]"
    assert st["OpenEMMA_Qwen2_VL"]["Perceive_1.0s"] == "0.71 [0.67,0.75]"
    assert st["LightEMMA_Qwen2.5_VL_7B"]["Perceive_1.0s"] == "0.39 [0.35,0.43]"
    assert st["RT_DETR_reference_detector"]["Perceive_1.0s"] == "0.84 [0.80,0.87]"
    assert st["OneVL_NAVSIM_Qwen3_VL_4B"]["Perceive"] == "n/a (cannot answer perception question)"
    assert st["Alpamayo_1.5_Nano_10B_VLA"]["NNS"] == "4.15"
    att = mr["attribution_table3_all_n507"]
    assert "Alpamayo65" in att["Did_not_perceive_pct"] and "LightEMMA61" in att["Did_not_perceive_pct"]
    assert "Alpamayo18 vs17" in att["Plan_hits_path_child_vs_ctrl_pct"]
    assert "OneVL15 vs15" in att["Plan_hits_path_child_vs_ctrl_pct"]
    assert "Alpamayo13 (24/179)" in att["Hits_path_among_perceived_pct"]
    ins = mr["insertion_table1_40_clips"]
    assert ins["Ours_hint_guided"]["Pres"] == "0.58" and ins["Ours_hint_guided"]["Det_R"] == "0.63"
    assert ins["Ours_hint_guided"]["PSNR_out"] == "infinity"
    assert ins["Planner_plus_VACE_14B"]["Pres"] == "0.17"
    assert ins["DynVFX_reimpl"]["Pres"] == "0.02"
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["safety_stress_test"] is True and comp["real_video_benchmark"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: Out of Nowhere / OoN-Bench paper/license/contract check (CPU only).")
    print("  arXiv 2612.14180v1 (2026-12-09, 36 pages incl. appendix; cs.CV/cs.AI/cs.RO; arXiv nonexclusive-distrib 1.0; no venue; Volkswagen Group of America ICC)")
    print("  paper-only: no repo/code/project URL (GitHub search 0); OoN-Bench protocol/public subset on cleared footage not released; no own weights; not downloaded")
    print("  training-free geometry-grounded VRU insertion into real monocular video (SAM2 occluder mask+latent pinning, hint paste, Wan2.1 SDEdit wrapper, GT boxes/3D/masks/reveal/TTC)")
    print("  OoN-Bench 1164 clips seed0 (343 PhysicalAI/645 internal/176 ZOD), 507 verified windows@1.0s; matched threat/control + perception controls")
    print("  Table2 Perceive@1.0s Alpamayo0.35/OpenEMMA0.71/LightEMMA0.39 vs RT-DETR0.84; OneVL n/a; plans hit child path vs control 18/17,10/9,14/15,15/15")
    print("  limitations 2AFC20/5, artifacts, open-loop, Qwen judge, protocol-not-videos, front cam 832x480, no CARLA/fixed-rig6V+LiDAR/radar/S5; safety stress-test watchlist; 未实测")


if __name__ == "__main__":
    main()
