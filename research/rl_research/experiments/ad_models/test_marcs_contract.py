#!/usr/bin/env python3
"""CPU-only MARCS paper/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/marcs")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "MARCS" and d["arxiv"] == "2612.22690"
    assert "v1" in d["version"] and "24 pages" in d["version"]
    assert "Undergraduate Research Journal at UC Merced" in d["venue"]
    assert len(d["authors"]) == 3 and d["authors"][0] == "Nitya Narahari"
    assert "University of California, Merced" in d["affiliations"][0]
    assert "CC BY-NC-ND 4.0" in d["license"]["paper"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert audit["code_available"] is False and audit["repo"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "46" in abstract and "97.8" in abstract and "96.2" in abstract
    assert "26" in abstract or "25 of the 26" in abstract
    assert "GPT 6 Luna" in source and "Scenic 2.1.0b4" in source and "CARLA 0.9.13" in source
    assert "51,854" in source and "5,246" in source and "46" in source
    assert "no public repo" in source.lower() or "no code/data release" in source.lower()
    assert "Town05" in source and "Lincoln MKZ 2017" in source

    m = d["metrics"]
    assert m["dataset"]["local_womd_reasoning_files"] == 51854
    assert m["dataset"]["four_way_1to3_agents"] == 5246
    assert m["dataset"]["selected"] == 50 and m["dataset"]["converted_evaluated"] == 46
    assert m["dataset"]["skipped"] == 4
    assert m["marcs_main_window_70m_20s"]["ran"] == "46/46"
    assert m["marcs_main_window_70m_20s"]["collisions"] == "0/46"
    assert m["marcs_main_window_70m_20s"]["ego_maneuver"] == "45/46 (97.8%)"
    assert m["marcs_main_window_70m_20s"]["yielding_slowed"] == "25/26 (96.2%)"
    assert m["marcs_long_window_150m_40s"]["collisions"] == "2/46"
    assert m["baseline_A_zero_shot_gpt61"]["accepted_without_repair"] == "0/50"
    assert m["baseline_B_few_shot_gpt61"]["accepted_without_repair"] == "23/50"
    assert m["baseline_B_few_shot_gpt61"]["collisions"] == "6/23 runs"
    assert m["settings"]["scenic"] == "2.1.0b4" and m["settings"]["carla"] == "0.9.13"
    assert m["settings"]["map"] == "Town05" and m["settings"]["agents_model"] == "GPT 6 Luna"
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["work_zone"] is False and comp["scenario_generation_only"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: MARCS paper/license/contract check (CPU only).")
    print("  arXiv 2612.22690v1 (2026-12-14, 24 pages, CC BY-NC-ND 4.0; UC Merced undergrad research journal note)")
    print("  no public repo/code/data/weights links; paper-only audit")
    print("  4 GPT 6 Luna agents fill YAML (environment/ego/surrounding/interactions) -> rule-based spec -> 5th GPT 6 Luna writes Scenic 2.1.0b4")
    print("  CARLA 0.9.13 Town05 Lincoln MKZ 2017 dt0.02s; 51,854 files -> 5,246 four-way -> 50 selected -> 46 evaluated")
    print("  MARCS 46/46 ran, 0/46 collisions (70m/20s), 45/46 maneuver (97.8%), 25/26 yields (96.2%); long window 2/46 collisions")
    print("  baselines GPT-6.1 zero-shot 0/50 accepted, few-shot 23/50 accepted (6/23 collisions); Town05-only/no S7/S5; environment watchlist")


if __name__ == "__main__":
    main()
