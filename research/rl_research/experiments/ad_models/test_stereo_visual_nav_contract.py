#!/usr/bin/env python3
"""CPU-only Stereo Visual Navigation paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/stereo_visual_nav")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("Stereo Visual Navigation for Global Displacement Prediction of Autonomous Vehicles in GNSS-Compromised Environments")
    assert d["title"] == "Stereo Visual Navigation for Global Displacement Prediction of Autonomous Vehicles in GNSS-Compromised Environments"
    assert d["arxiv"] == "2612.25559"
    ver = d["version"]
    assert "v1" in ver and "2026-12-15" in ver and "cs.RO" in ver
    assert "14 pages, 15 figures, 10 tables" in ver and "IEEE Transactions on Vehicular Technology" in ver
    assert "no journal ref" in ver and "HTML 10 tables/15 figures" in ver and "Tables I-X; Figures 1-15" in ver
    assert "paper arXiv nonexclusive-distrib 1.0" in ver and "GitHub exact-title/phrase searches total_count 0" in ver
    assert "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Ahmad Mohammadi", "Vahid Hemmati", "Parham Kebria", "Frederick Owusu-Ambrose", "Ali Karimoddini", "Abdollah Homaifar", "Edward Tunstel"]
    aff = " ".join(d["affiliations"])
    assert "North Carolina A&T State University" in aff and "Edmonds College" in aff and "Southwest Research Institute" in aff
    assert "homaifar@ncat.edu" in aff and "HTML does not print other emails" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights/data URL" in pp and "no external repo/dataset/project link" in pp
    assert "custom indoor miniature-city dataset" in pp and "total_count 0" in pp
    assert "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public code/weights/data repo or LICENSE found" in lic
    assert "SIFT/KLT/OpenCV" in lic and "MAC-VO/DROID-VO/DROID-SLAM" in lic
    deps = d["license"]["deps"]
    assert "No code/requirements/weights/dataset released" in deps
    assert "Raspberry Pi 4 + Arduino Uno" in deps and "CPU-only execution" in deps
    assert "local host lacks stereo rig/VICON/miniature city/XGBoost dataset/CARLA" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public Stereo Visual Navigation weights/models/dataset or code found" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public stereo visual navigation code/weights/data repo found" in rs
    assert "no external repo link" in rs and "total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code available to run" in cc
    assert "no stereo rig/VICON/miniature city/XGBoost dataset/Quadro RTX 6000/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.25559v1" and audit["paper_date"] == "2026-12-15"
    assert audit["paper_tables"] == 10 and audit["paper_figures"] == 15
    assert audit["paper_html_tables"] == 10 and audit["paper_html_figures"] == 15
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "14 pages, 15 figures, 10 tables" in audit["paper_comments"]
    assert "IEEE Transactions on Vehicular Technology" in audit["paper_comments"]
    assert "cs.RO" in audit["paper_venue"] and "submitted to IEEE TVT" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "North Carolina A&T" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public stereo visual navigation code/weights/data repo or project page found" in audit["repo_status"]
    assert "no external repo link" in audit["repo_status"] and "total_count 0" in audit["repo_status"]
    assert "snapshot 4 metadata files only" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"] and "XGBoost" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no caches" in lc and "test_stereo_visual_nav_contract.py passes" in lc
    assert "2612.25559v1" in source and "2612.25559" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "Stereo visual navigation framework for short-horizon planar global displacement prediction" in pipe
    assert "60 mm baseline OmniVision OV9281" in pipe and "225 mm differential-drive vehicle" in pipe
    assert "SIFT establishes left-right stereo correspondences" in pipe
    assert "40x40 window" in pipe and "30*sqrt(n) px" in pipe
    assert "10 stereo-temporal quadruples" in pipe and "101-d vector F" in pipe
    assert "72,125 samples" in pipe and "70/15/15 stratified split" in pipe
    assert "XGBoost classifiers" in pipe and "positive/negative XGBoost regressors" in pipe
    ev = d["method"]["evaluation"]
    assert "Indoor miniature city" in ev and "0.154+/-0.064 m/s" in ev
    assert "Kabsch-RANSAC" in ev and "MAC-VO, DROID-VO, DROID-SLAM, TartanVO, DPVO, ORB-SLAM3" in ev

    mr = d["metrics_results"]
    assert "Custom indoor miniature city with VICON ground truth" in mr["dataset"] and "未实测" in mr["dataset"]
    assert "inverse disparity terms 20" in mr["table1_features"] and "total 101" in mr["table1_features"]
    assert "retained quadruples 10" in mr["table2_selection"]
    assert "depth scale factor 0.25" in mr["table3_kabsch"]
    t5 = mr["table5_classification"]
    assert "dx_g test 88.50/88.06/88.92/88.22/95.50" in t5
    assert "dy_g test 88.00/87.56/88.46/88.21/95.29" in t5
    t7 = mr["table7_prediction"]
    assert "neg dx val 4.8115/6.7080/.8370, test 4.7914/6.6537/.8393" in t7
    assert "pos dx val 4.4658/6.3387/.8671, test 4.4592/6.3640/.8619" in t7
    assert "neg dy val 5.0378/6.9205/.7436, test 4.9193/6.8539/.7455" in t7
    assert "pos dy val 4.7655/6.6353/.7597, test 4.5599/6.3929/.7746" in t7
    de = mr["displacement_errors"]
    assert "dx_g 19.54 mm" in de and "72.12 mm" in de and "dy_g 19.86 mm" in de and "62.49 mm" in de
    t8 = mr["table8_trajectory"]
    assert "210.92 mm/RPE RMSE 7.12 mm" in t8 and "899.40 mm/38.77 mm" in t8
    t9 = mr["table9_baselines"]
    assert "proposed 100.00/210.92/7.12" in t9
    assert "ORB-SLAM3 19.54/842.78/33.19" in t9
    t10 = mr["table10_timing"]
    assert "214.8+/-5.8 ms" in t10 and "~216.8 ms" in t10 and "4.6 updates/s" in t10
    lim = mr["limitations"]
    assert "indoor miniature city" in lim and "short-horizon planar global displacement only" in lim
    assert "4.6 updates/s" in lim and "YOLO" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public stereo visual navigation code/weights/data repo or project page found" in ca["repo_check"]
    assert "no external repo link" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no stereo rig/VICON/miniature city/XGBoost dataset/Quadro RTX 6000/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "no code/weights/dataset LICENSE" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public code/weights/data repo or LICENSE" in comp["blockers"][0]
    assert "Indoor miniature-city stereo rig with VICON ground truth" in comp["blockers"][1]
    assert "Requires stereo camera + SIFT/KLT/XGBoost dataset" in comp["blockers"][2]
    assert "4.6 updates/s CPU-only" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: Stereo Visual Navigation paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.25559v1 (2026-12-15, cs.RO, comments 14 pages/15 figures/10 tables, IEEE TVT submission 2026-11-23, HTML 10 tables/15 figures, paper arXiv nonexclusive-distrib 1.0; 7 authors NC A&T/Edmonds College/SwRI; no own code/weights/data URL, GitHub searches total_count 0; snapshot 4 metadata files only)")
    print("  method: 20 Hz 60 mm stereo + SIFT/KLT -> 10 stereo-temporal quadruples -> 101-d geometric features -> XGBoost sign classifiers + conditional positive/negative XGBoost displacement predictors; indoor miniature city with 100 Hz VICON; 72,125 samples; CPU-only ~216.8 ms")
    print("  results (未实测): classifier test acc dx 88.50%/dy 88.00% (AUC 95.50/95.29); predictor test RMSE dx 6.36/6.65 mm, dy 6.39/6.85 mm; 3-sigma bounds 19.54/19.86 mm; trajectory ATE 210.92 mm/RPE 7.12 mm vs Kabsch-RANSAC 899.40/38.77 and six VO/SLAM baselines; 4.6 updates/s ~ one update per 32.6 mm")
    print("  caveats: indoor miniature city, slow 0.154 m/s, planar short-horizon only, no yaw/3D, 4.6 Hz, dynamic-object sensitivity; no code/weights/data; S7/S5 GNSS-denied stereo displacement fallback watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
