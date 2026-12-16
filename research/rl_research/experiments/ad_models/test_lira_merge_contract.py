#!/usr/bin/env python3
"""CPU-only LiRA-Merge paper/repo-placeholder contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/lira_merge")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "LiRA-Merge" and d["arxiv"] == "2612.21097"
    assert "v1" in d["version"] and "2026-12-13" in d["version"] and "21 pages" in d["version"]
    assert "AAAI 2027 accepted" in d["version"] and "cs.CV" in d["version"]
    assert d["authors"] == ["Wooseong Jeong", "Yujeong Chae", "Kuk-Jin Yoon"]
    assert any("KAIST" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"] and "AAAI 2027" in d["license"]["paper"]
    assert "NO LICENSE" in d["license"]["repo"] and "README.md" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/wooseong97/LiRA-Merge"
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["repo_link"] == "https://github.com/wooseong97/LiRA-Merge"
    assert audit["commit"] == "08c5bdd6a1c9c6636f0445f8145f93d1370727db"
    assert "NO LICENSE" in audit["repo_license"] and "README.md" in audit["repo_license"]
    assert "placeholder" in audit["notes"].lower()

    mr = d["metrics_results"]
    assert "70.19/55.92" in mr["K_RADAR_weather_Table1"] and "63.68/36.17" in mr["K_RADAR_weather_Table1"]
    assert "62.72/50.31" in mr["K_RADAR_weather_Table1"]
    assert "63.62/53.33" in mr["K_RADAR_missing_modality_Table2"] and "53.55/40.52" in mr["K_RADAR_missing_modality_Table2"]
    assert "1.67/0.35" in mr["K_RADAR_missing_modality_Table2"]
    assert "372.00 s" in mr["efficiency_Table3"] and "1.99" in mr["efficiency_Table3"]
    assert "58.59/46.93" in mr["ablation_Table4"] and "57.79/42.09" in mr["ablation_Table4"]
    assert "31.74" in mr["cross_dataset"] and "40.08" in mr["cross_dataset"]

    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "2612.21097v1" in source and "08c5bdd6a1c9c6636f0445f8145f93d1370727db" in source and "does not change" in source

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False
    assert comp["lidar_radar_tta"] is True and comp["license_declared"] is False
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()
    assert audit["paper_pages"] == 21

    print("OK: LiRA-Merge paper/repo-placeholder contract check (CPU only).")
    print("  arXiv 2612.21097v1 (2026-12-13, 21 pages extended+appendix, cs.CV/cs.LG; AAAI 2027 accepted; arXiv nonexclusive-distrib 1.0 + AAAI ©2027; KAIST)")
    print("  repo wooseong97/LiRA-Merge placeholder README.md 2545B + docs/overview.png only, NO LICENSE (GitHub API null), commit 08c5bdd6a1c9c6636f0445f8145f93d1370727db; 'Code will be released'; no code/weights/data; no GPU/CARLA")
    print("  method online TTA/model merging of source-derived modality-reliance task vectors (Full/LiDAR-only/RADAR-only) restricted to cross-modal interaction + detection-head layers; entropy-min merge-weight updates; sensor-availability router/BN stats")
    print("  results K-RADAR weather avg 70.19/55.92 APBEV/AP3D vs BEVFusion 62.90/52.40, Tent 62.72/50.31, CodeMerge 63.68/36.17; missing modality -R 63.62/53.33, -L 53.55/40.52 vs source -L 1.67/0.35; Fog stream 372s vs CoTTA 740s (1.99x); ablation 58.59/46.93")
    print("  caveats perception-only LiDAR-RADAR TTA not planner/CARLA closed-loop/fixed-rig6V/S5 work-zone; no code/weights/LICENSE; K-RADAR 4D radar+LiDAR not S7 6V+5radar; LiDAR-RADAR perception watchlist; 未实测")


if __name__ == "__main__":
    main()
