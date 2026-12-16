#!/usr/bin/env python3
"""CPU-only SpikeFuser paper-only metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/spikefuser")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "SpikeFuser" and d["arxiv"] == "2612.00943"
    assert "v1" in d["version"] and "2026-12-01" in d["version"] and "cs.CV" in d["version"]
    assert "23 pages" in d["version"] and "CC BY 4.0" in d["version"]
    assert d["license"]["paper"] == "CC BY 4.0"
    assert "GitHub API" in d["license"]["repo"] and "HTTP 404" in d["license"]["repo"]
    assert "search" in d["license"]["repo"] and "0" in d["license"]["repo"]
    assert len(d["authors"]) == 4 and d["authors"][0] == "Aref Ghoreishee" and d["authors"][-1] == "Nagarajan Kandasamy"
    assert any("Drexel University" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False and d["code"]["commit"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] == "https://github.com/Aref7792/Spikefuser"
    assert "HTTP 404" in audit["repo_license"] and "search 0" in audit["repo_license"]
    assert audit["paper_pages"] == 23 and audit["paper_tables"] == 20 and audit["paper_figures"] == 7
    assert "16 supplementary tables" in audit["paper_tables_note"]
    assert "2612.00943v1" in source and "CC BY 4.0" in source and "HTTP 404" in source

    mr = d["metrics_results"]
    assert "44.8±5.1" in mr["main_results_table1"] and "80.5±5.6" in mr["main_results_table1"]
    assert "42.0±4.4" in mr["main_results_table1"] and "42.51±2.49" in mr["main_results_table1"]
    assert "44.1±2.7" in mr["main_results_table1"] and "83.3±4.9" in mr["main_results_table1"]
    assert "28.4 mJ" in mr["main_results_table1"] and "20.6 mJ" in mr["main_results_table1"]
    assert "2.76" in mr["main_results_table1"] and "23.6 mJ" in mr["main_results_table1"]
    assert "157.7 mJ" in mr["energy_table2"] and "24.7G AC" in mr["energy_table2"]
    assert "25.4 mJ" in mr["energy_table2"] and "5.5" in mr["energy_table2"] and "3.3" in mr["energy_table2"]
    assert "3.9 mJ" in mr["energy_table2"] and "14%" in mr["energy_table2"]
    assert "0.6113" in mr["exact_bit_shift"] and "0.6116" in mr["exact_bit_shift"]
    assert "44.5 DS" in mr["exact_bit_shift"] and "44.8" in mr["exact_bit_shift"]
    assert "97.9%" in mr["adaptive_rule_analysis"] and "48,797" in mr["adaptive_rule_analysis"]
    assert "47.3 DS" in mr["adaptive_rule_analysis"] and "14.8 mJ" in mr["adaptive_rule_analysis"]
    assert "not neuromorphic hardware measurements" in mr["limitations"]
    assert "no stop-sign" in mr["limitations"]
    assert "GitHub" in mr["limitations"] or "code URL 404" in mr["limitations"]
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "does not change" in source and "未实测" in source

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["s7_candidate"] is False
    assert comp["spiking_model"] is True and comp["carla_longest6"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: SpikeFuser paper-only metadata/license contract check (CPU only).")
    print("  arXiv 2612.00943v1 (2026-12-01, cs.CV, PDF 23 pages: 4 main+16 supp tables, 3 main+4 supp figures; CC BY 4.0; Drexel ECE; no venue)")
    print("  linked code GitHub Aref7792/Spikefuser returns HTTP 404 / repository search 0 (2026-12-16); paper-only snapshot 4 files; no code/weights/dataset; no GPU/CARLA")
    print("  model: spiking camera-LiDAR fusion TransFuser-style (front160x704 + LiDAR BEV256x256 0.125m two height bins + target point; RegNet; 174 tokens; 4 spiking fusion transformers; I-LIF/ternary/binary; base-2/bit-shift attention; 4 waypoints + auxiliary detection/BEV/depth/seg; PID10Hz; adaptive T=4 K=2 exit head + path-tube rule)")
    print("  results (paper): Longest6 36 routes x3 traffic seeds SpikeFuser T=4 DS44.8±5.1/RC80.5±5.6/IS0.56±0.06 at 28.4mJ compute (32.7mJ compute+memory); adaptive ticks DS44.1±2.7/RC83.3±4.9/IS0.55±0.03 at 20.6mJ(-27%)/23.6mJ, avg ticks2.76; released TransFuser same pipeline42.0±4.4/81.2±4.2/0.55±0.07; dense RegNetX counterpart157.7mJ compute (~5.5x less), no-reuse advantage3.3x; energy estimates operation-count/memory-model not hardware; integer estimate25.4mJ not profiled on trained checkpoint; adaptive catches97.9% critical brake frames, 6/213 impact events early-exit caveat")
    print("  caveats CARLA0.9.10/0.9.10.1 Longest6 camera+LiDAR only, no radar/6V/B2D/fixed-rig/S5; no public code/weights; no formal safety guarantee/stop-sign head; energy-aware inference/Longest6 watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
