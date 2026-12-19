#!/usr/bin/env python3
"""CPU-only Used Is Not READ/READ+Unboxed paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/used_is_not_read")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("READ + Unboxed / Used Is Not READ: Testing LiDAR and Radar Grounding in Driving VLMs")
    assert d["title"] == "Used Is Not READ: Testing LiDAR and Radar Grounding in Driving VLMs"
    assert d["arxiv"] == "2612.01612"
    ver = d["version"]
    assert "v1" in ver and "2026-12-01" in ver and "cs.CV" in ver and "cs.RO" in ver
    assert "no comments" in ver and "no journal ref" in ver
    assert "HTML 22 tables/23 figures" in ver and "Tables 1-22; Figures 1-23" in ver
    assert "paper arXiv nonexclusive-distrib 1.0" in ver and "Appendix F" in ver
    assert "GitHub exact-title/phrase searches total_count 0" in ver
    assert "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Finn Rasmus Schäfer", "Kaan Becker", "Yuan Gao", "Dingrui Wang", "Mattia Piccinini", "Stephan Günnemann", "Sebastian Schmidt", "Johannes Betz"]
    aff = " ".join(d["affiliations"])
    assert "Professorship of Autonomous Vehicle Systems, TU Munich" in aff
    assert "Data Analytics and Machine Learning Group, TU Munich" in aff
    assert "finn.schaefer@tum.de" in aff and "other emails not printed" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights/data URL" in pp and "OpenPCDet" in pp
    assert "Appendix F" in pp and "unavailable during review" in pp
    assert "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public READ/Unboxed code/weights/data repo or LICENSE found" in lic
    assert "nuScenes" in lic and "Qwen3-VL 2B/8B" in lic and "InternVL3.5-2B" in lic
    deps = d["license"]["deps"]
    assert "No public code/requirements/weights released" in deps and "supplementary code package" in deps
    assert "RTX PRO 6000/H100/RTX 5090/A100" in deps
    assert "local host lacks GPU/CUDA/nuScenes/Qwen3-VL/InternVL" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public READ/Unboxed weights/checkpoints or code found" in w and "unavailable during review" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public READ/Unboxed code/weights/data repo found" in rs
    assert "Appendix F describes supplementary code package" in rs and "not available during review" in rs
    assert "total_count 0" in rs and "snapshot 4 metadata files only" in rs
    assert "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code available to run" in cc
    assert "no nuScenes/Qwen3-VL/InternVL3.5/OpenPCDet/RTX PRO 6000/H100/RTX 5090/A100/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.01612v1" and audit["paper_date"] == "2026-12-01"
    assert audit["paper_tables"] == 22 and audit["paper_figures"] == 23
    assert audit["paper_html_tables"] == 22 and audit["paper_html_figures"] == 23
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "No comments" in audit["paper_comments"]
    assert "cs.CV" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "TU Munich" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public READ/Unboxed code/weights/data repo or project page found" in audit["repo_status"]
    assert "Appendix F" in audit["repo_status"] and "total_count 0" in audit["repo_status"]
    assert "snapshot 4 metadata files only" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"] and "nuScenes" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no caches" in lc and "test_used_is_not_read_contract.py passes" in lc
    assert "2612.01612v1" in source and "2612.01612" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "READ (Replace, Erase, Anchor, Degrade) is an evaluation protocol" in pipe
    assert "Replace substitutes" in pipe and "Erase removes" in pipe
    assert "Anchor compares" in pipe and "Degrade corrupts" in pipe
    assert "Unboxed is a benchmark" in pipe and "top-down LiDAR grid" in pipe
    assert "Qwen3-VL 2B" in pipe and "InternVL3.5-2B" in pipe and "LLaVA-style" in pipe
    ev = d["method"]["evaluation"]
    assert "149 nuScenes-val scenes, 2,096 questions" in ev
    assert "3,960 development questions" in ev
    assert "1,895 objects >=15 m" in ev and "2,231 radar-supported objects" in ev

    mr = d["metrics_results"]
    assert "nuScenes-val/dev" in mr["dataset"] and "未实测" in mr["dataset"]
    t2 = mr["table2_answerability"]
    assert "Occupied annotation box n=1,315 prior 0.53 boxes 0.99 LiDAR 0.98" in t2
    assert "Occupied no annotation box n=719 prior 0.46 boxes 0.03 LiDAR 0.97" in t2
    assert "Free n=2,034 prior 0.49 boxes 0.98 LiDAR 0.65" in t2
    t3 = mr["table3_occupancy"]
    assert "map probe 94.0/94.0/94.0/93.9/-/100/-" in t3
    assert "grid text 70.9/69.1/70.6/66.6/17.2/43/84.3" in t3
    assert "unaligned tokens 70.3/68.8/60.6/66.8/16.7/43/83.9" in t3
    assert "aligned tokens 57.0/56.5/57.3/51.1/-/15/77.1" in t3
    t4 = mr["table4_camera"]
    assert "unaligned tokens swap loss 0.38 [-0.47,1.16], removal loss 9.67 [4.65,16.28], answer-change rate 4.74%" in t4
    t5 = mr["table5_supplied_object"]
    assert "LiDAR only 0.805/0.479/0.530; Radar only 0.076/0.861/0.905; LiDAR+radar 0.809/0.836/0.866; Joint LiDAR dropout 0.807/0.824/0.854" in t5
    assert "32.9%->89.3%" in t5
    t12 = mr["table12_object_qa"]
    assert "Motion single velocity 89.3/87.8/58.1/52.3" in t12
    ab = mr["abstract_claims"]
    assert "69.1% balanced accuracy" in ab and "17.2 points" in ab
    assert "51.7%" in ab and "84.9->60.8" in ab
    lim = mr["limitations"]
    assert "not traversability or closed-loop driving" in lim and "2B and 8B" in lim
    assert "supplementary package only" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public READ/Unboxed code/weights/data repo or project page found" in ca["repo_check"]
    assert "Appendix F" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no nuScenes/Qwen3-VL/InternVL3.5/OpenPCDet/RTX PRO 6000/H100/RTX 5090/A100/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "no READ/Unboxed code/weights LICENSE" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public READ/Unboxed code/weights/data repo or LICENSE" in comp["blockers"][0]
    assert "Offline nuScenes VQA/occupancy probing" in comp["blockers"][1]
    assert "Requires nuScenes, Qwen3-VL 2B/8B, InternVL3.5-2B" in comp["blockers"][2]
    assert "Results concern LiDAR-supported occupancy/measurement reporting" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: Used Is Not READ/READ+Unboxed paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.01612v1 (2026-12-01, cs.CV+cs.RO, no comments, HTML 22 tables/23 figures, paper arXiv nonexclusive-distrib 1.0; 8 authors TU Munich; no own code/weights/data URL, supplementary package only + release committed, GitHub searches total_count 0; snapshot 4 metadata files only)")
    print("  method: READ (Replace/Erase/Anchor/Degrade) + reference readers; Unboxed LiDAR occupancy beyond supplied detections; Qwen3-VL 2B/8B + InternVL3.5-2B; nuScenes-val 149 scenes/2,096 questions, 3,960 object QA, supplied-object 1,895 far/2,231 radar objects")
    print("  results (未实测): grid text 69.1% dark (+14.1 vs 55.0 no-grid, below map probe 94.0; map swap loss 17.2, 63% donor-follow); reconstruction training hurts aligned tokens (58.9 vs 69.1; skip +9.9); cameras+LiDAR fog 51.7%; removal loss 9.67 vs swap 0.38; supplied 8B joint .809 distance/.866 velocity/.836 motion; missing-LiDAR training 32.9->89.3")
    print("  caveats: not traversability/closed-loop driving, 2B vs 8B cause open, supplementary package only; no code/weights/data; S7/S5 VLM sensor-grounding/LiDAR occupancy/missing-sensor training watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
