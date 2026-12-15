#!/usr/bin/env python3
"""CPU-only DriveZip paper/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/drivezip")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "DriveZip" and d["arxiv"] == "2612.06007"
    assert "v1" in d["version"] and "14 pages" in d["version"] and "cs.CV" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 7 and d["authors"][0] == "Lin Sha"
    assert any("Chinese Academy of Sciences" in a for a in d["affiliations"])
    assert any("Nanjing University" in a for a in d["affiliations"])
    assert "nonexclusive" in d["license"]["paper"]
    assert "no public repo/code/weights" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "paper-only" in audit["notes"].lower()
    assert "87.55" in abstract and "2.22" in abstract and "1.32" in abstract
    assert "paper-only" in source.lower() and "RTX PRO 6000" in source and "VGGT" in source
    assert "no S5" in source or "not S5" in source
    assert "arXiv nonexclusive-distrib 1.0" in source

    m = d["metrics"]["headline"]
    assert m["NAVSIM_Qwen_Drive_1.0_4B_SFT"]["PDMS"] == 87.55
    assert m["NAVSIM_Qwen_Drive_1.0_4B_SFT"]["strongest_compression_baseline_gap"] == "+3.28 PDMS"
    assert "95.2%" in m["NAVSIM_Qwen_Drive_1.0_4B_SFT"]["fraction_of_uncompressed_score"]
    nn = m["NeuroNCAP_reactive_closed_loop_ImpromptuVLA_3view"]
    assert nn["DriveZip_mean"] == 2.22 and nn["DriveZip_macro"] == 2.07
    assert nn["Dense_mean"] == 2.14 and nn["Dense_macro"] == 2.02
    assert nn["VisionZip_mean"] == 2.16
    sp = m["speedups_10pct_retention"]
    assert sp["ImpromptuVLA_HF_FA2"]["speedup"] == "1.32x"
    assert sp["OmniDrive_L_HF_FA2"]["speedup"] == "1.64x"
    assert sp["ImpromptuVLA_SGLang"]["speedup"] == "1.40x"
    assert sp["Qwen_Drive_FA2"]["speedup"] == "1.33x"
    assert "10%" in m["retention"] and "NeuroNCAP_reactive_closed_loop_ImpromptuVLA_3view" in m
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["vla_efficiency"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: DriveZip paper/license/contract check (CPU only).")
    print("  arXiv 2612.06007v1 (2026-12-03, 14 pages incl supp, cs.CV; arXiv nonexclusive-distrib 1.0; no venue; UCAS/Nanjing Univ/CASIA)")
    print("  paper-only: no code/weights/project URL found; single RTX PRO 6000 training/inference; VGGT depth teacher; hosts ImpromptuVLA/OmniDrive-L/Qwen-Drive")
    print("  ViT visual token compression: actor/road/depth evidence heads Stage1 -> content encoder+scorer Stage2 planning objective; block8/block16; no aux annotations at inference")
    print("  10% retention: NAVSIM Qwen-Drive PDMS 87.55/NC97.15/DAC93.19 (+3.28 over strongest baseline, 95.2% of dense 92.01)")
    print("  NeuroNCAP 3-view ImpromptuVLA mean/macro 2.22/2.07 vs dense2.14/2.02 (only compressor above dense); C@0-3s 64/61/60/61 vs 66/64/65/65")
    print("  speedups 1.32x/1.64x/1.40x/1.33x (ImpromptuVLA HF/OmniDrive HF/ImpromptuVLA SGLang/Qwen-Drive FA2); no CARLA/6V/S5; VLA efficiency watchlist")


if __name__ == "__main__":
    main()
