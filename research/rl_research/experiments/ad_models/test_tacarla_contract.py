#!/usr/bin/env python3
"""CPU-only TaCarla paper/dataset/visualization-repo contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/tacarla")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "TaCarla" and d["arxiv"] == "2602.23499"
    assert "v4" in d["version"] and "2026-06-09" in d["version"] and "v1 2026-02-26" in d["version"]
    assert "14 pages" in d["version"] and "9 tables" in d["version"] and "6 figures" in d["version"]
    assert "cs.RO" in d["version"]
    assert "SAD" in d["venue"] and "CVPR 2026" in d["venue"]
    assert len(d["authors"]) == 7 and d["authors"][0] == "Tuğrul Görgülü" and d["authors"][-1] == "Özsel Kılınç"
    assert any("Trutek AI" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "atg93/TaCarla-Visualization" in d["license"]["repo"]
    assert "no LICENSE file" in d["license"]["repo"] and "timed out" in d["license"]["repo"]
    assert "tugrul93/TaCarla" in d["license"]["repo"]
    assert d["code"]["repo"].startswith("https://github.com/atg93/TaCarla-Visualization")
    assert d["code"]["commit"] == audit["commit"] == "d3e8c7b89761e22bd84204efe69fb39ee8b4c116"
    assert d["code"]["files"] == 8 and "none" in d["code"]["license"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "2,850,000" in abstract and "6 RGB cameras + 5 radars + 1 LiDAR" in abstract
    assert "S7 official evaluator radar limit" in abstract or "5 radars" in abstract
    assert "does not change" in abstract and "未实测" in abstract
    assert "CARLA 0.9.15" in source and "CC BY 4.0" not in source
    assert "S7 evaluator radar max 4" in source and "no S5 work-zone" in source

    m = d["metrics_results"]
    assert "2.85M+" in m["dataset"] and "6 RGB + 5 radars + 1 LiDAR" in m["dataset"]
    ann = d["method"]["annotations"]
    assert "67,985" in ann and "7,939,572" in ann and "427,622" in ann
    op = m["planning_open_loop_unseen_Town13_2Hz_Table7"]
    assert op["DiffusionDrive"]["4s"].startswith("ADE2.69/FDE5.58")
    assert op["Transfuser"]["4s"].startswith("ADE2.29/FDE4.97")
    assert op["PlanT"]["2s"].startswith("ADE1.03/FDE1.71") and op["PlanT"]["4s"] == "-"
    cl = m["closed_loop_unseen_Town13_36_scenarios_LB2_Table8"]
    assert cl["DiffusionDrive"]["DS"] == 22.35 and cl["DiffusionDrive"]["Route"] == 62.06
    assert cl["Transfuser"]["DS"] == 17.18 and cl["PlanT"]["DS"] == 52.95
    assert cl["PlanT_star_rarity_gt0"]["DS"] == 59.25 and cl["PlanT_star_rarity_gt0"]["Route"] == 81.59
    assert "36" in cl["training"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is True and comp["carla_version"].startswith("0.9.15")
    assert comp["work_zone"] is False and comp["dataset"] is True
    assert "5 radars exceeds S7" in " ".join(comp["blockers"])
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    ca = d["code_audit"]
    assert "no LICENSE file" in ca["visualization_repo"] and "8 files" in ca["visualization_repo"]
    assert "timed out" in ca["dataset_hosting"]
    assert audit["repo_verified"] is True and audit["repo_files"] == 8
    assert "no LICENSE file" in audit["license_file"]

    code = REPO / "code"
    need = ["README.md", "requirements.txt", "Visualize_Data_in_the_environment.sh",
            "Visualize_Data_using_sing.sh", "_UI.py", "run_multiprocess.py", "run_pyspark.py", "utils.py"]
    for f in need:
        assert (code / f).is_file(), f
    assert len([p for p in code.iterdir() if p.is_file()]) == 8
    assert not (code / "LICENSE").exists()
    readme = (code / "README.md").read_text()
    assert "No license file is currently included in this repository." in readme
    assert "visualization toolkit" in readme
    req = (code / "requirements.txt").read_text().splitlines()
    for pin in ["carla==0.9.15", "pyspark==4.0.1", "streamlit==1.50.0", "laspy==2.5.4",
                "lazrs==0.8.0", "numpy==1.26.4", "torch==2.1.0a0+b5021ba"]:
        assert pin in req, pin
    assert "TaCarla visualization snapshot static check OK" in (REPO / "cpu_check_output.txt").read_text()
    assert len((REPO / "repo_tree.txt").read_text().splitlines()) == 8

    print("OK: TaCarla paper/dataset/visualization-repo contract check (CPU only).")
    print("  arXiv 2602.23499v4 (v4 2026-06-09/v1 2026-02-26, 14 pages/9 tables/6 figures, cs.RO/cs.AI; arXiv nonexclusive-distrib 1.0; SAD CVPR 2026)")
    print("  TaCarla 2.85M+ frames @10Hz CARLA0.9.15 LB2.0 PDM/PDM-Lite expert; 6 RGB+5 radars+1 LiDAR nuScenes positions + BEV/depth/seg/text/rarity")
    print("  5 radars > S7 <=4 evaluator limit; nuScenes camera rig not fixed-rig 6V; CARLA0.9.15 not 0.9.16; no S5 work-zone")
    print("  visualization repo atg93/TaCarla-Visualization commit d3e8c7b: 8 files, no LICENSE, requirements pin carla==0.9.15/pyspark4.0.1/streamlit1.50.0 etc")
    print("  HF tugrul93/TaCarla + TaCarla_labels metadata timed out 2026-12-16; no dataset/weights downloaded or run")
    print("  closed-loop only 36 random Town13 LB2.0 scenarios: PlanT*59.25/81.59, PlanT52.95/81.67, DiffusionDrive22.35, Transfuser17.18")
    print("  dataset/benchmark watchlist; 未实测")


if __name__ == "__main__":
    main()
