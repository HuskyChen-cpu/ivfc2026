#!/usr/bin/env python3
"""CPU-only ODSE paper-only metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/odse")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("ODSE") and d["arxiv"] == "2612.16215"
    assert "v1" in d["version"] and "2026-12-10" in d["version"] and "cs.LG" in d["version"]
    assert "22 pages" in d["version"] and "15 tables" in d["version"] and "11 figures" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert d["license"]["paper"] == "arXiv nonexclusive-distrib 1.0"
    assert "paper-only" in d["license"]["repo"] and "0 matches" in d["license"]["repo"]
    assert len(d["authors"]) == 2 and d["authors"][0] == "Siyuan Chen" and d["authors"][-1] == "Lei Ma"
    assert any("University of Tokyo" in a for a in d["affiliations"])
    assert any("University of Alberta" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False and d["code"]["repo"] is None and d["code"]["commit"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] == 22 and audit["paper_tables"] == 15 and audit["paper_figures"] == 11
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "2612.16215v1" in source and "GitHub searches 0" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "MEM-SAC 17.53±0.18 / 3.41±0.17 / 1369.75±37.60 / 0.84±0.02 / 4.59±0.92 / 0.784±0.021" in mr["main_table6"]
    assert "SAC 18.62±0.50" in mr["main_table6"] and "VLM-RL 18.59±0.63" in mr["main_table6"]
    assert "0.744±0.022" in mr["main_table6"] and "ChatScene 16.60±0.13" in mr["main_table6"]
    assert "REvolve 17.77±0.01" in mr["main_table6"] and "LORD 18.30±1.74" in mr["main_table6"]
    assert "MEM-PPO 18.60±0.13" in mr["main_table6"] and "0.518±0.012" in mr["main_table6"]
    assert "PBRS_ODSE 17.53±0.18" in mr["ablation_pbrs_table7"]
    assert "ODSE direct 19.09±1.79" in mr["ablation_pbrs_table7"]
    assert "Sparse 20.46±0.61" in mr["ablation_pbrs_table7"] and "PBRS_Sparse 19.71±0.52" in mr["ablation_pbrs_table7"]
    assert "ZT-SAC 20.79±0.49" in mr["ablation_parts_table8"] and "TO-SAC 21.80±0.02" in mr["ablation_parts_table8"]
    assert "0.699±0.005" in mr["ablation_parts_table8"] and "0.656±0.028" in mr["ablation_parts_table8"]
    assert "MEM-ChatScene SR0.691±0.103" in mr["ablation_local_rewards_table9"]
    assert "MEM-Sparse collapses" in mr["ablation_local_rewards_table9"]
    assert "SAC-ref SR0.784±0.021" in mr["ablation_reference_agents_table10"]
    assert "PPO-ref SR0.761±0.036" in mr["ablation_reference_agents_table10"]
    assert "VLM-RL-ref SR0.723±0.030" in mr["ablation_reference_agents_table10"]
    assert "Town1 20.56±3.75" in mr["cross_town_table2"] and "Town4 21.00±2.33" in mr["cross_town_table2"]
    assert "0.97±0.01" in mr["cross_town_table2"] and "0.68±0.03" in mr["cross_town_table2"]
    assert "CARLA 0.9.13" in mr["limits"] and "no real-world validation" in mr["limits"]
    assert "not fully understood" in mr["limits"]
    assert d["compatibility"]["code_available"] is False and d["compatibility"]["carla_rl_research"] is True
    assert "watchlist" in d["compatibility"]["s7_role"] and "does not change" in d["compatibility"]["s7_role"]
    assert "no S5" in d["compatibility"]["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: ODSE paper-only metadata/license contract check (CPU only).")
    print("  arXiv 2612.16215v1 (2026-12-10, cs.LG, Preprint 22 pages/15 tables/11 figures; arXiv nonexclusive-distrib 1.0; UTokyo/Alberta; no venue)")
    print("  paper-only: no code/data URL on abs/PDF/HTML; GitHub searches 0 (2026-12-16); snapshot 4 files; no code/weights/data; no GPU/CARLA")
    print("  method: ODSE outcome-derived state evaluator from reference trajectory terminal outcomes (+/-1 per route assigned to every visited state; Transformer+MLP memory) + potential-based reward shaping PBRS epsilon0.5; VLM-RL benchmark Stable-Baselines3+CARLA0.9.13 five towns/20 autopilot vehicles; PPO/SAC 1e6 steps Town2×3 seeds, reference 5e5 steps/memory once")
    print("  results (paper): Table6 MEM-SAC AS17.53/RC3.41/TD1369.75m/CR0.84/CS4.59/SR0.784 vs SAC18.62/2.36/877.40/0.94/3.61/0.685, MEM-PPO SR0.518 vs PPO0.004, VLM-RL18.59/3.15/1183.94/0.79/2.34/0.744, ChatScene16.60/1.86/621.48/0.74/8.81/0.567, REvolve17.77/1.17/343.04/0.73/9.01/0.418, LORD18.30/2.14/766.30/0.92/8.71/0.610; ablation direct ODSE SR0.570 worse vs PBRS_ODSE0.784; ZT-SAC0.699/CR0.70, TO-SAC0.656; MEM-ChatScene0.691; MEM-Sparse collapse; refs PPO/ChatScene/VLM-RL SR0.761/0.741/0.723; cross-town Town1-5 SR0.97/0.79/0.89/0.68/0.81")
    print("  caveats reward-shaping research on single CARLA0.9.13 VLM-RL benchmark, not planner/fixed-rig6V/6x2/B2D0.0.4/S5 work-zone; no real-world validation; dynamics not fully understood; CR tradeoff; no code/weights/data; RL reward-design watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
