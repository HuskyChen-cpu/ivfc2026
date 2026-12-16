#!/usr/bin/env python3
"""CPU-only Graph-Based MARL Roundabout Driving Behavior paper-only metadata check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/graph_marl_roundabout")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Graph-Based MARL Roundabout Driving Behavior" and d["arxiv"] == "2612.25046"
    assert "v1" in d["version"] and "2026-12-15" in d["version"] and "cs.RO" in d["version"]
    assert "9 pages" in d["version"] and "1 table" in d["version"] and "3 figures" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["version"]
    assert "ITSC 2023" in d["version"] and "10.1109/ITSC57777.2023.10422230" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "paper-only" in d["license"]["repo"] and "0" in d["license"]["repo"] and "INTERACTION" in d["license"]["repo"]
    assert len(d["authors"]) == 4 and d["authors"][0] == "Fabian Konstantinidis" and d["authors"][-1] == "Christoph Stiller"
    assert any("CARIAD SE" in a for a in d["affiliations"])
    assert any("Karlsruhe Institute of Technology" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only metadata snapshot (4 files)" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] == 9 and audit["paper_tables"] == 1 and audit["paper_figures"] == 3
    assert "nonexclusive-distrib 1.0" in audit["paper_license"]
    assert "2612.25046v1" in source and "INTERACTION" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "BC 2.022 / 87.291 / 0.289" in mr["table1_quantitative"]
    assert "MARL_5e-5 0.982 / 0.347 / 0.0" in mr["table1_quantitative"]
    assert "MARL_1e-5 0.347 / 0.231 / 0.0" in mr["table1_quantitative"]
    assert "both RL models 0.0% timeout" in mr["table1_quantitative"]
    assert "covariate shift" in mr["qualitative"] and "aggressive merges" in mr["qualitative"]
    assert "DR_DEU_Roundabout_OF" in mr["dataset_training"] and "1083 vehicles" in mr["dataset_training"]
    assert "10 train/1 val/1 test" in mr["dataset_training"] and "577 agents" in mr["dataset_training"]
    assert "Homogeneous-agent" in mr["limits"] and "pedestrians/bicycles omitted" in mr["limits"]
    assert "no code/data/weights release" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["s7_candidate"] is False
    assert comp["traffic_behavior_modeling"] is True and comp["graph_marl"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"] and "pedestrians/bicycles omitted" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: Graph-Based MARL Roundabout Driving Behavior paper-only metadata/license contract check (CPU only).")
    print("  arXiv 2612.25046v1 (2026-12-15, cs.RO; PDF 9 pages/1 table/3 figures; arXiv nonexclusive-distrib 1.0; revised ITSC 2023 author version DOI 10.1109/ITSC57777.2023.10422230; CARIAD SE/KIT)")
    print("  paper-only: no code/data/project URL; GitHub exact-title search 0 on 2026-12-16; snapshot 4 metadata files; no INTERACTION/code/weights/GPU/CARLA")
    print("  method: POMG homogeneous shared policy PPO parameter sharing; local 30m agent-centric obs; VectorNet polyline static map encoder + agent encoder + interaction module + action decoder; steering[-pi/6,pi/6]/accel[-7,3] m/s2; reward v_target9m/s/offtrack-10/crash(-5-1.5v)/accel penalties a_max5m/s2; INTERACTION DR_DEU_Roundabout_OF map+12 recordings55min/1083 vehicles 10train/1val/1test; BC300epochs lr5e-5 vs MARL10,000epochs×50situations lr2e-4 + covariance lr5e-5/1e-5")
    print("  results (paper): Table I 200 test situations/577 agents/3 seeds collision%/off-track%/timeout%: BC 2.022/87.291/0.289; MARL_5e-5 0.982/0.347/0.0; MARL_1e-5 0.347/0.231/0.0; BC covariate shift drifts to road sides/overshoots off-track; MARL anticipates consequences but aggressive merges/tailgating")
    print("  caveats homogeneous shared policy; one roundabout scene; pedestrians/bicycles omitted (no VRU); hand-designed reward/no IRL; MARL aggressive merges/tailgating; only collision/off-track/timeout metrics; 3 seeds/200 situations; no code/data/weights; not planner/CARLA0.9.16 closed-loop/B2D/fixed-rig6V/S5/LEAD; interactive traffic-agent behavior modeling watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
