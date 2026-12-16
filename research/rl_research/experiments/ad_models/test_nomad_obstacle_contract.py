#!/usr/bin/env python3
"""CPU-only NoMaD obstacle-avoidance paper-only metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/nomad_obstacle")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("NoMaD obstacle-avoidance tuning") and d["arxiv"] == "2612.14329"
    assert "v1" in d["version"] and "2026-12-09" in d["version"] and "cs.RO" in d["version"]
    assert "CC BY 4.0" in d["version"] and "HTML full text parsed" in d["version"]
    assert d["license"]["paper"] == "CC BY 4.0"
    assert "paper-only" in d["license"]["repo"] and "0 matches" in d["license"]["repo"]
    assert len(d["authors"]) == 3 and d["authors"][0] == "Tzuhsuan Huang" and d["authors"][-1] == "Zihao Wang"
    assert d["affiliations"] == ["University of Waterloo"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False and d["code"]["repo"] is None and d["code"]["commit"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] is None and audit["paper_tables"] == 6 and audit["paper_figures"] == 5
    assert audit["paper_license"] == "CC BY 4.0"
    assert "2612.14329v1" in source and "GitHub" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "29.46m" in mr["table1_encoder_analysis"] and "19.70m" in mr["table1_encoder_analysis"]
    assert "85.19%" in mr["table1_encoder_analysis"] and "78.52%" in mr["table1_encoder_analysis"]
    assert "0/9" in mr["table2_obstacle_region_amplification"]
    assert "16/81 (19.8%)" in mr["table4_training_free_towns"] and "34/81 (42.0%)" in mr["table4_training_free_towns"]
    assert "66.7%" in mr["table4_training_free_towns"] and "40.7%" in mr["table4_training_free_towns"]
    assert "6/60 (10.0%)" in mr["table5_fine_tuning_town10hd"]
    assert "44/60 (73.3%)" in mr["table5_fine_tuning_town10hd"] and "47/60 (78.3%)" in mr["table5_fine_tuning_town10hd"]
    assert "80.0%" in mr["table5_fine_tuning_town10hd"] and "95.0%" in mr["table5_fine_tuning_town10hd"]
    assert "15.0%" in mr["table6_town04_town05"] and "40.0%" in mr["table6_town04_town05"]
    assert "58.3%" in mr["table6_town04_town05"] and "83.3%" in mr["table6_town04_town05"]
    assert "wider FOV" in mr["limitations"] and "depth estimation mistakes" in mr["limitations"]
    assert "two CARLA towns" in mr["limitations"] and "CARLA version not stated" in mr["limitations"]
    assert d["compatibility"]["code_available"] is False
    assert d["compatibility"]["carla_closed_loop_research"] is True
    assert d["compatibility"]["visual_navigation_obstacle_avoidance"] is True
    assert "watchlist" in d["compatibility"]["s7_role"] and "does not change" in d["compatibility"]["s7_role"]
    assert "no S5" in d["compatibility"]["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: NoMaD obstacle-avoidance paper-only metadata/license contract check (CPU only).")
    print("  arXiv 2612.14329v1 (2026-12-09, cs.RO/cs.CV, CC BY 4.0, no venue; University of Waterloo; HTML full parsed 6 tables I-VI/5 figures; PDF partial/timeout)")
    print("  paper-only: no code/data/project URL on abs/HTML; GitHub title/author search 0 (2026-12-16); snapshot 4 files; no code/weights/demos; no GPU/CARLA")
    print("  method: NoMaD goal-conditioned visual navigation diffusion policy; baseline context z=1/5(sum4 obs tokens+goal fusion token), 8 sampled traj; training-free goal-fusion double weight z=1/6(sum4+2goal); analysis onset early CNN29.46m→observation token19.70m, obstacle-region amplification0/9; expert-guided encoder-only fine-tuning15.18M lr1e-6 (diffusion-only3.85M lr1e-5) from hybrid expert NoMaD+Depth Anything V2+Hybrid A*+MPPI Town10HD_Opt 176 episodes/66,279 windows; train57,912/153ep val8,367/23ep; test time only NoMaD+PD")
    print("  results (paper): Town03/04/05 training-free16/81(19.8%)→34/81(42.0%) (Town03 29.6→66.7%, Town04 14.8→18.5%, Town05 14.8→40.7%); Town10HD_Opt 60 trials original6/60(10.0%), diffusion-only44/60(73.3%), encoder-only47/60(78.3%); Town04/Town05 60 trials original15.0%, training-free40.0%, encoder fine-tune58.3%, hybrid expert83.3%; limitations FOV/obstacle-size tradeoff, medium obstacles, depth errors, defined obstacle positions in two towns")
    print("  caveats visual navigation obstacle-avoidance in CARLA towns not fixed-rig6V/radar/6×2/B2D/S5 work-zone/LEAD; no code/weights/demos, CARLA version not stated; obstacle-avoidance/navigation-policy watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
