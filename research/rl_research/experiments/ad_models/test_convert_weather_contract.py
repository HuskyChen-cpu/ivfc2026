#!/usr/bin/env python3
"""CPU-only ConVeRT paper-only metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/convert_weather")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("ConVeRT") and d["arxiv"] == "2612.04460"
    assert "v1" in d["version"] and "2026-12-02" in d["version"] and "cs.RO" in d["version"]
    assert "10 pages" in d["version"] and "6 tables" in d["version"] and "3 figures" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "©2027 IEEE" in d["license"]["paper"] and "personal use" in d["license"]["paper"]
    assert "paper-only" in d["license"]["repo"] and "0 matches" in d["license"]["repo"]
    assert "GitHub repository search" in d["license"]["repo"]
    assert len(d["authors"]) == 4 and d["authors"][0] == "Hao Cheng" and d["authors"][-1] == "Xishun Liao"
    assert any("University of Central Florida" in a for a in d["affiliations"])
    assert any("Loyola Marymount" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False and d["code"]["repo"] is None and d["code"]["commit"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] == 10 and audit["paper_tables"] == 6 and audit["paper_figures"] == 3
    assert "2612.04460v1" in source and "GitHub title search count 0" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "38% Town05" in mr["abstract_headline"]
    assert "0.15/km" in mr["abstract_headline"] and "0.29/km" in mr["abstract_headline"]
    assert "weather inputs to actor" in mr["abstract_headline"]
    assert "B2 cap1/6 0.67/0.73/0.23/0.11/2.9" in mr["table3_cap1_and_cap1_6"]
    assert "M2 cap1/6 0.62/0.74/0.14/0.01/2.7" in mr["table3_cap1_and_cap1_6"]
    assert "B0 reward-only" in mr["table3_cap1_and_cap1_6"] and "0.18/0.38" in mr["table3_cap1_and_cap1_6"]
    assert "0.52" in mr["table4_town05_cap1"] and "PET" in mr["table4_town05_cap1"]
    assert "82.6%/74.5%" in mr["table5_verifier_libraries"]
    assert "88.7%/86.3%" in mr["table5_verifier_libraries"]
    assert "17%" in mr["table5_verifier_libraries"] and "22-25%" in mr["table5_verifier_libraries"]
    assert "Clear .74/.60" in mr["table6_weather_and_weather_input_runs"]
    assert "Rain+night .64/.62" in mr["table6_weather_and_weather_input_runs"]
    assert "12 collisions in 152km" in mr["table6_weather_and_weather_input_runs"]
    assert "18 in 137km" in mr["table6_weather_and_weather_input_runs"]
    assert "47-69 simulator steps" in mr["multiplier_saturation"]
    assert "rate budgets not met" in mr["multiplier_saturation"].lower()
    assert "No statistical test" in mr["limitations"] and "GitHub search0" in mr["limitations"]
    assert "oracle BEV" in mr["limitations"]
    assert d["compatibility"]["code_available"] is False
    assert "watchlist" in d["compatibility"]["s7_role"] and "does not change" in d["compatibility"]["s7_role"]
    assert "no S5" in d["compatibility"]["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: ConVeRT paper-only metadata/license contract check (CPU only).")
    print("  arXiv 2612.04460v1 (2026-12-02, cs.RO/cs.CV, 10 pages/6 tables/3 figures; arXiv nonexclusive-distrib 1.0 + PDF footer ©2027 IEEE personal-use notice; UCF/LMU; no venue)")
    print("  paper-only: no code/data URL on abs/PDF; GitHub title search 0 (2026-12-16); snapshot 4 files; no code/weights/data; no GPU/CARLA")
    print("  method: offline frozen Qwen3.8-27B VLM proposes scene/weather constraints from nuScenes frames (catalog six rate constraints + collision/road-departure/red-light always-on), rule-based verifier (floors/required activation/weather monotonicity/1s check), library 6,858 train/1,468 val; PPO-Lagrangian fine-tune pretrained CaRL actor (10ch privileged BEV+8 measurements) CARLA0.9.16; train Town01/02/03/10HD, eval Town05 held-out-finetuning (but CaRL pretrained Town05)/Town03/32 long routes; rain friction×5/7 night50m cutoff; 3 seeds")
    print("  results (paper): B0 reward-only Town05 red-light38%/Town03 23%/long60% vs CaRL≤2%; cap1 constrained groups≤5% red lights fewer collisions but low success; cap1/6 Town05 B2/M2 succ0.67/0.62 DS0.73/0.74 coll0.23/0.14 red0.11/0.01 speed2.9/2.7; pooled M2 21/141km=0.15/km vs B2 44/150km=0.29/km but disappears with actor weather input (B2 12/152km vs M2 18/137km); verifier pass82.6/74.5% off vs88.7/86.3% thinking; multipliers saturate rate budgets unmet; 3 seeds descriptive/missing controls/Town05 CaRL pretrained/oracle BEV")
    print("  caveats constrained-RL safety/weather recipe around privileged CaRL CARLA0.9.16, not fixed-rig6V/6×2/B2D/S5 work-zone/LEAD; no code/weights/data; safety/weather watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
