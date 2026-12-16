#!/usr/bin/env python3
"""CPU-only LOGIC+ paper-only metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/logicplus")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "LOGIC+" and d["arxiv"] == "2612.24727"
    assert "v1" in d["version"] and "2026-12-15" in d["version"] and "cs.RO" in d["version"]
    assert "19 pages" in d["version"] and "6 tables" in d["version"] and "32 figures" in d["version"]
    assert "10.1109/OJITS.2026.3670457" in d["version"] and "CC BY 4.0" in d["version"]
    assert "IEEE Open Journal of Intelligent Transportation Systems" in d["venue"]
    assert "vol. 7, pp. 728-745, 2026" in d["venue"]
    assert d["license"]["paper"].startswith("CC BY 4.0")
    assert "paper-only" in d["license"]["repo"] and "return 0" in d["license"]["repo"]
    assert "single-threaded C++11" in d["license"]["repo"] and "not released" in d["license"]["repo"]
    assert len(d["authors"]) == 3 and d["authors"][0] == "Juan Luis Hortelano" and d["authors"][-1] == "Jorge Villagra"
    assert any("Universidad Politecnica de Madrid" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only metadata snapshot (4 files)" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] == 19 and audit["paper_tables"] == 6 and audit["paper_figures"] == 32
    assert audit["paper_license"] == "CC BY 4.0"
    assert "10.1109/OJITS.2026.3670457" in audit["paper_venue"]
    assert "2612.24727v1" in source and "10.1109/OJITS.2026.3670457" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "Rangenet++ 0.767/0.768/0.749/0.795" in mr["table2_general"]
    assert "LOGIC 0.893/0.708/0.777/0.817" in mr["table2_general"]
    assert "LOGIC+ 0.851/0.762/0.794/0.829" in mr["table2_general"]
    assert "Rangenet++ 0.763/0.807/0.771/0.771" in mr["table3_observed"]
    assert "LOGIC+ 0.881/0.833/0.851/0.845" in mr["table3_observed"]
    assert "CHAN 0.791/0.772/0.766/0.802" in mr["table4_isolated_ablation"]
    assert "ANG 0.825/0.712/0.747/0.783" in mr["table4_isolated_ablation"]
    assert "INT 0.772/0.756/0.750/0.793" in mr["table4_isolated_ablation"]
    assert "w/o CHAN 0.759/0.800/0.767/0.803" in mr["table5_subtractive_ablation"]
    assert "w/o INT 0.820/0.781/0.788/0.822" in mr["table5_subtractive_ablation"]
    assert "454.730/500.380/0.794" in mr["table6_processing_time"]
    assert "353.221/380.511/0.760" in mr["table6_processing_time"]
    assert "AUC spread ~3%" in mr["parameter_sensitivity"] and "1,000" in mr["parameter_sensitivity"]
    assert "always on a road" in mr["limits"] and "380-500ms/frame" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["s7_candidate"] is False
    assert comp["lidar_drivable_area_perception"] is True and comp["lidar_only_nonlearning"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: LOGIC+ paper-only metadata/license contract check (CPU only).")
    print("  arXiv 2612.24727v1 (2026-12-15, cs.RO/cs.CV, 19 pages/6 tables/32 figures; CC BY 4.0; published IEEE OJITS vol.7 pp.728-745 2026, DOI 10.1109/OJITS.2026.3670457, published 4 March 2026; UPM-CSIC CAR, Madrid; arXiv formatting-only differs)")
    print("  paper-only: no code/data/project URL in arXiv abs/HTML/PDF; GitHub searches 0 on 2026-12-16; single-threaded C++11 implementation not released; snapshot 4 metadata files; no weights/data; no GPU/CARLA")
    print("  method: LiDAR-only non-learning drivable area; channel-based ground segmentation; Channel/Layer/Angular/Intensity drivability with confidence maps; Linear Opinion Pool fusion + Dempster-Shafer occupancy + Dynamic Drivable Occupancy Grid particle temporal filtering; assumed ego always on road; Waymo validation 202 seq x 200=40,400 frames; fixed Table 1 params; 1,000-sample sensitivity AUC spread ~3%")
    print("  results (paper): Table2 all cells Rangenet++0.767/0.768/0.749/0.795, LOGIC0.893/0.708/0.777/0.817, LOGIC+0.851/0.762/0.794/0.829; Table3 observed LOGIC+0.881/0.833/0.851/0.845; Table4 isolated CHAN F1 0.766/ANG 0.747/INT 0.750 vs LOGIC+0.794; Table5 subtractive w/o CHAN 0.767/w/o INT 0.788; Table6 0.1m/5 LiDAR GS2.066 DC43.582 DDOG454.730 All500.380ms F1 0.794, top-only All411.080ms F1 0.770 on i9-14900 CPU no GPU 4M particles")
    print("  caveats assumes ego on road/50x50m local grid/non-learning/single-thread C++11 380-500ms not real-time; no code/weights; Waymo quantitative+nuScenes qualitative; not AD planner/CARLA0.9.16 closed-loop/S7 fixed-rig6V/S5 work-zone/LEAD; LiDAR drivable-area/free-space perception watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
