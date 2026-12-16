#!/usr/bin/env python3
"""CPU-only NavHumans paper-only metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/navhumans")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "NavHumans" and d["arxiv"] == "2612.24126"
    assert "v1" in d["version"] and "2026-12-15" in d["version"] and "cs.CV" in d["version"]
    assert "7 tables" in d["version"] and "10 figures" in d["version"]
    assert "CC BY 4.0" in d["version"] and "26,716,844" in d["version"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "paper-only" in d["license"]["repo"] and "returns 0" in d["license"]["repo"]
    assert "PhysicalAI-WorldModel-Synthetic-Autonomous-Driving-Scenarios" in d["license"]["repo"]
    assert "WorldEngine" in d["license"]["deps"] and "LHM++" in d["license"]["deps"] and "GENMO" in d["license"]["deps"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Mariia Gladkova" and d["authors"][-1] == "Amirhossein Habibian"
    assert any("Qualcomm AI Research" in a for a in d["affiliations"])
    assert any("Technical University of Munich" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only metadata snapshot (4 files)" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] is None and audit["paper_tables"] == 7 and audit["paper_figures"] == 10
    assert audit["paper_license"] == "CC BY 4.0"
    assert "2612.24126v1" in source and "WorldEngine" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "277 scenes / 24 hard scenes" in mr["table2_main_closed_loop"]
    assert "VADv2 28.88/33.99/61.01/15.15 -> +data 7.22/53.92/90.97/12.45" in mr["table2_main_closed_loop"]
    assert "hard 50.00/29.89/41.67/15.89 -> 20.83/48.33/75.00/15.17" in mr["table2_main_closed_loop"]
    assert "DriveVLA-W0 47.29/12.29/36.75/10.38 -> 20.14/41.56/71.55/19.01" in mr["table2_main_closed_loop"]
    assert "AutoVLA 58.19/10.84/30.25/8.93 -> 43.83/18.38/43.10/11.20" in mr["table2_main_closed_loop"]
    assert "hard 79.17/8.59/15.83/9.27 -> 41.67/29.63/50.00/14.62" in mr["table2_main_closed_loop"]
    assert "baseline no post-train 28.88/33.99/61.01/15.15" in mr["table3_data_generation_ablation"]
    assert "ChatSim-style 14.80/48.69/75.81/13.60" in mr["table3_data_generation_ablation"]
    assert "Ours 7.22/53.92/90.97/12.45" in mr["table3_data_generation_ablation"]
    assert "VADv2 65.59/5.42/90.61/54.23 -> +data 65.54/3.61/92.78/39.10" in mr["table4_without_inserted_pedestrians"]
    assert "DriveVLA-W0 45.57/14.44/83.39/42.57 -> 68.42/2.53/95.31/56.33" in mr["table4_without_inserted_pedestrians"]
    assert "interpolated 277 scenes 41.16/15.81 -> +data 40.07/16.76" in mr["table5_10hz_alpamayo"]
    assert "native verified 240 scenes 51.25/14.70 -> 49.17/18.60" in mr["table5_10hz_alpamayo"]
    assert "Qwen2.5-VL-3B 277/277" in mr["table6_pedestrian_detection"]
    assert "AutoVLA base 190/277; AutoVLA finetuned 192/277" in mr["table6_pedestrian_detection"]
    assert "EC-CL" in mr["table7_protocol"] and "[-1.5,+4.5]s" in mr["table7_protocol"]
    assert "single pedestrian" in mr["limits"] and "no public code/data/weights" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["s7_candidate"] is False
    assert comp["vru_pedestrian_conflict_benchmark"] is True and comp["closed_loop_3dgs"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: NavHumans paper-only metadata/license contract check (CPU only).")
    print("  arXiv 2612.24126v1 (2026-12-15, cs.CV; HTML 7 tables/10 figures; CC BY 4.0; Qualcomm AI Research/TUM; no venue; PDF 26.7MB not downloaded)")
    print("  paper-only: no code/data/project URL; GitHub search 0 on 2026-12-16; HF link is external PhysicalAI-Synth reference; snapshot 4 metadata files; no weights/data; no 3DGS/WorldEngine/NAVSIM/GPU/CARLA")
    print("  method: procedure inserts animated LHM++/GENMO humans into 3DGS navtest/WorldEngine scenes (288->277 valid, 24 hard <3s); kinematic feasibility/braking checks + contrast/shadows; event-centered closed-loop EC-CL window [-1.5,+4.5]s, t_e displacement>=0.25m; H-Collisions/PDMS/TTC/Progress; post-train VADv2/DriveVLA-W0/AutoVLA; 10Hz Alpamayo1.5")
    print("  results (paper): Table2 VADv2 28.88->7.22 H-Coll/PDMS 33.99->53.92 (hard 50.00->20.83/29.89->48.33); DriveVLA-W0 47.29->20.14/12.29->41.56 (hard 62.50->42.50); AutoVLA 58.19->43.83/10.84->18.38 (hard 79.17->41.67); Table3 ours 7.22 vs random13.36/no-feasibility8.30/ChatSim14.80; Table4 no-inserted PDMS 65.59->65.54/45.57->68.42/51.77->58.38; Table5 10Hz interp41.16->40.07 native51.25->49.17; Table6 detection Qwen 277/277 AutoVLA190->192/277")
    print("  caveats single predefined non-reactive pedestrian; 3DGS/NAVSIM not CARLA; 10Hz domain gap; no public code/data/weights; not CARLA0.9.16/B2D/fixed-rig6V/S5; VRU safety-critical scenario generation/eval watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
