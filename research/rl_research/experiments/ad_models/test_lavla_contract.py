#!/usr/bin/env python3
"""CPU-only LaVLA paper/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/lavla")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "LaVLA" and d["arxiv"] == "2612.21471"
    assert "v1" in d["version"] and "2026-12-14" in d["version"] and "11 pages" in d["version"]
    assert "7 figures" in d["version"] and "7 tables" in d["version"] and "cs.CV" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 8 and d["authors"][0] == "Dongqian Guo" and d["authors"][-1] == "Jianbing Shen"
    assert any("University of Macau" in a for a in d["affiliations"])
    assert any("Shandong University" in a for a in d["affiliations"])
    assert any("Farizon" in a for a in d["affiliations"])
    assert "nonexclusive" in d["license"]["paper"]
    assert "no public repo/code/weights" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "paper-only" in audit["notes"].lower()
    assert "89.6" in abstract and "90.2" in abstract and "1.21" in abstract and "3.88" in abstract
    assert "Qwen-Drive-1.0-4B" in source and "Qwen3.5-0.8B" in source and "AlpaSim" in source
    assert "no S5" in source or "not S5" in source
    assert "arXiv nonexclusive-distrib 1.0" in source

    m = d["metrics"]
    nv = m["navsim_v1_navtest_pdms"]
    assert nv["LaVLA"]["PDMS"] == 89.6 and nv["LaVLA"]["NC"] == 98.7 and nv["LaVLA"]["EP"] == 84.5
    assert nv["LaVLA_plus_Planner"]["PDMS"] == 90.2 and nv["LaVLA_plus_Planner"]["EP"] == 86.2
    pai = m["pai_av_open_loop_700_frames"]
    assert pai["LaVLA"]["ADE_m"] == 2.58 and pai["LaVLA"]["FDE_m"] == 7.49
    assert pai["LaVLA_plus_Planner"]["ADE_m"] == 1.21 and pai["LaVLA_plus_Planner"]["FDE_m"] == 3.88
    al = m["alpasim_closed_loop_300_pai_av_nurec_26_02"]
    assert al["LaVLA_plus_Planner"]["score_all"] == 0.16 and al["LaVLA_plus_Planner"]["score_at_fault"] == 0.25
    assert al["LaVLA_plus_Planner"]["progress_pct"] == 40.0
    assert al["LaVLA_plus_Planner"]["CER_at_fault"] == 17.3
    ab = m["ablations"]
    assert ab["decoder_capacity"]["0.8B_PDMS"] == 83.05 and ab["decoder_capacity"]["4B_PDMS"] == 79.64
    assert ab["decoder_design"]["0.8B_ours_PDMS"] == 89.6
    assert ab["reconstruction_weights"]["uniform_PDMS"] == 88.2
    assert ab["reconstruction_weights"]["combined_p_alpha_mismatch_PDMS"] == 89.6
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["vla_latent_reasoning"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: LaVLA paper/license/contract check (CPU only).")
    print("  arXiv 2612.21471v1 (2026-12-14, 11 pages/7 figures/7 tables, cs.CV; arXiv nonexclusive-distrib 1.0; no venue; Univ Macau/Shandong/Farizon)")
    print("  paper-only: no repo/code/weights/URL (GitHub search 0); Qwen-Drive-1.0-4B + Qwen3.5-0.8B + GPT-6-Astra/NAVSIM/PAI-AV/AlpaSim not downloaded/run")
    print("  evidence-action link supervision (raw26.68 blocks/85.6 -> 5.03/86.8 -> full 5.27/88.2 PDMS); 8 latent tokens; Qwen3.5-0.8B latent-only decoder")
    print("  12 images (3 front cams x current+3 history @2Hz/1.5s)+ego+nav -> 8 waypoints/4s; 3-stage LoRA/decoder/joint; 16xA800; lambda0.1 alpha0.5")
    print("  NAVSIM v1 PDMS 89.6 (LaVLA)/90.2 (+Planner) vs Qwen-Drive-SFT 88.2; PAI-AV ADE/FDE 2.58/7.49 and 1.21/3.88 (+Planner) vs 1.32/3.97")
    print("  AlpaSim 300 closed-loop: +Planner Score0.16/0.25, progress40.0%, CER all37.7/at-fault17.3; at-fault CER worse than QD-SFT13.3/QD-VQA12.0")
    print("  no CARLA/6V fixed-rig+radar/LiDAR, no S5; 3-camera input; no code/weights; VLA latent reasoning watchlist; 未实测")


if __name__ == "__main__":
    main()
