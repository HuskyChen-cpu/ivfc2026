#!/usr/bin/env python3
"""CPU-only DhakaSense paper/HTML v1 contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/dhakasense")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("DhakaSense / A Multimodal Driving Dataset and Benchmark")
    assert d["title"] == "DhakaSense: A Multimodal Driving Dataset and Benchmark for Dense, Heterogeneous Traffic in Dhaka"
    assert d["arxiv"] == "2611.35184"
    ver = d["version"]
    assert "v1" in ver and "2026-11-25T20:16:38Z" in ver and "cs.CV primary + cs.RO" in ver
    assert "21 pages, 6 figures, 24 tables" in ver and "no journal ref" in ver
    assert "6 figures/26 numbered table captions (Tables I–XXVI)" in ver
    assert "paper CC BY-NC-SA 4.0" in ver and "data CC BY-NC-SA 4.0" in ver and "GPL-3.0" in ver and "CC BY-NC 4.0" in ver
    assert "anonymous.4open.science/r/so_sleepy-C186" in ver and "snapshot root 4 metadata files only" in ver
    assert d["authors"] == ["Mollah Md Saif", "Hironmoy Roy Rudra", "Zamiul Rashid", "Debjoty Bhowmik", "MD Rafid Khan", "Md Golam Rabiul Alam", "Md. Khalilur Rhaman"]
    aff = " ".join(d["affiliations"])
    assert "BRAC University" in aff and "@bracu.ac.bd printed" in aff
    pp = d["project_page"]
    assert "anonymous.4open.science/r/so_sleepy-C186" in pp and "not audited/downloaded" in pp and "no GitHub repo found" in pp
    assert "CC BY-NC-SA 4.0" in d["license"]["paper"]
    assert "CC BY-NC-SA 4.0" in d["license"]["repo"] and "GPL-3.0" in d["license"]["repo"] and "CC BY-NC 4.0" in d["license"]["repo"]
    assert "175 scenes/14h35m/7.49B LiDAR returns" in d["license"]["deps"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No model weights in paper/snapshot" in d["weights"]["available"] and "not downloaded/verified" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is False and c["verified"] is False and c["commit"] is None
    assert "No official GitHub/HF repo found" in c["repo"] and "anonymous.4open.science/r/so_sleepy-C186" in c["repo"]
    assert "paper-only; snapshot root 4 metadata files only" in c["release_scope"]
    cc = c["cpu_check"]
    assert "No code to execute" in cc and "6 figures/26 numbered table captions" in cc
    assert "no public repo found" in cc and "no data/weights download" in cc and "no caches" in cc
    assert "test_dhakasense_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "14 h 35 min driving across 175 scenes" in pipe and "Livox Mid-360 5Hz LiDAR" in pipe
    assert "2x ZED 2i stereo depth cameras" in pipe and "six RGB cameras total" in pipe
    assert "8-class taxonomy" in pipe and "CNG auto-rickshaw" in pipe and "Cycle rickshaw" in pipe
    assert "7.49B LiDAR returns" in pipe and "813K 3D boxes" in pipe and "225M road-labelled points" in pipe
    assert "813K admitted 47.7% of gated boxes" in pipe and "893K withheld 52.3%" in pipe
    assert "nuScenes table format" in pipe and "YOLO11x COCO Arm A" in pipe and "RSUD20K Arm B" in pipe
    assert "SAM 3.1" in pipe and "38.6 GPU-hours over five released scenes" in pipe
    assert "road-user density within 30m" in pipe and "Low/Medium/High/Extreme" in pipe
    assert "Matched-class degradation" in pipe.replace("matched-class", "Matched-class") or "matched-class degradation" in pipe.lower()
    assert "Robustness Score" in pipe and "dbench" in pipe and "1e-6" in pipe
    ev = d["method"]["evaluation"]
    assert "29,379 instances/109,813 boxes" in ev
    assert "Pedestrian 14,557 inst/50,759 boxes/49.5%" in ev and "Car 7,357/29,776/25.0%" in ev
    assert "CNG auto-rickshaw 1,220/6,807/4.2%" in ev and "Cycle rickshaw 1,129/5,861/3.8%" in ev
    assert "CenterPoint mAP 37.5/33.1/38.2/46.1, NDS 35.9/33.5/35.9/41.5, mIoU 20.1/14.2/17.9/18.7" in ev
    assert "BEVFusion mAP 29.5/28.6/31.0/36.1, NDS 28.7/27.4/28.4/33.4, mIoU 10.7/8.4/9.9/9.4" in ev
    assert "PointPillars mAP 13.7/NDS 21.0" in ev and "BEVFusion L+C 21.7/25.3 (train seq 1)" in ev
    assert "held-out B/C BEVFusion mAP 5.4/8.8, NDS 16.3/17.4" in ev
    assert "CenterPoint 30.2†/36.2/35.6/36.5" in ev and "Delta rho raw 6.3/matched 4.1" in ev
    assert "BEVFusion 23.4†/29.2/29.3/29.8 (6.4/6.3)" in ev
    assert "PointPillars 21.9†/25.8/26.1/26.0 (4.1/1.8)" in ev and "TransFusion-L 19.7†/23.4/24.5/26.0 (6.3/5.6)" in ev
    assert "CenterPoint 35.2/35.3/37.2†" in ev and "BEVFusion 30.0/28.8/27.8†" in ev
    assert "KISS-ICP LiDAR ATE F/G/H/I 4.93/6.00/2.93/5.71m, ATE+PPK fusion 1.41/1.50/1.93/2.62m" in ev
    en = d["method"]["evaluation_note"]
    assert "Real-world dense heterogeneous traffic multimodal AD dataset" in en
    assert "not an autonomous-driving policy/planner" in en and "未实测" in en
    mr = d["metrics_results"]
    assert "14 h 35 min / 175 scenes / 14.6h raw sensor data / 7.49B LiDAR returns" in mr["dataset"]
    assert "all numbers 未实测" in mr["dataset"]
    assert "CenterPoint mAP 37.5/33.1/38.2/46.1, NDS 35.9/33.5/35.9/41.5, mIoU 20.1/14.2/17.9/18.7" in mr["results"]
    assert "KISS-ICP LiDAR odometry ATE 2.93–6.00m, +PPK 1.41–2.62m" in mr["results"]
    lim = mr["limitations"]
    assert "human pass not completed" in lim and "no route-disjoint split exists" in lim
    assert "conflicts with Appendix G" in lim and "tracking withheld" in lim
    assert "all numbers 未实测" in lim
    ca = d["code_audit"]
    assert "No public GitHub/HF repo found" in ca["repo_check"] and "anonymous.4open.science/r/so_sleepy-C186" in ca["repo_check"]
    assert "paper-only snapshot root 4 metadata files only" in ca["repo_check"]
    assert "root 4 metadata files" in ca["contents"] and "no code/" in ca["contents"] and "no data/weights" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "no code to execute" in tr and "26 numbered table captions I–XXVI vs comments 24 tables" in tr
    assert "no GPU/CUDA/CARLA/data/weights download" in tr and "no caches" in tr
    ln = ca["license_note"]
    assert "Paper CC BY-NC-SA 4.0" in ln and "data CC BY-NC-SA 4.0" in ln and "GPL-3.0" in ln and "CC BY-NC 4.0" in ln
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Real-world multimodal AD dataset/benchmark for dense heterogeneous Dhaka traffic" in comp["blockers"][0]
    assert "only anonymous.4open.science artifact link" in comp["blockers"][1]
    assert "Restrictive licenses" in comp["blockers"][2] and "CC BY-NC-SA 4.0" in comp["blockers"][2]
    assert "Roadmap lists incomplete human pass" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "dense heterogeneous South Asian traffic dataset/density-stratified evaluation protocol" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2611.35184v1" and audit["paper_date"] == "2026-11-25"
    assert audit["paper_tables"] == 24 and audit["paper_html_tables"] == 26
    assert audit["paper_figures"] == 6 and audit["paper_html_figures"] == 6
    assert audit["paper_license"] == "CC BY-NC-SA 4.0"
    assert "21 pages, 6 figures, 24 tables" in audit["paper_comments"] and "no journal ref" in audit["paper_comments"]
    assert "cs.CV primary + cs.RO" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "BRAC University" in aa and "@bracu.ac.bd printed" in aa
    assert "https://anonymous.4open.science/r/so_sleepy-C186" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    rs2 = audit["repo_status"]
    assert "No public GitHub/HF repo found" in rs2 and "total_count 0" in rs2 and "root 4 metadata files only" in rs2
    assert "data CC BY-NC-SA 4.0" in audit["repo_license"] and "GPL-3.0" in audit["repo_license"] and "CC BY-NC 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "No code released/executable" in lc and "6 figures, 26 numbered table captions" in lc
    assert "test_dhakasense_contract.py passes" in lc
    assert "2611.35184v1" in abstract and "2611.35184v1" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "root 4 metadata files only" in abstract and "root 4 metadata files only" in source

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"]
    assert not (REPO / "code").exists()
    assert not (REPO / "commits.txt").exists() and not (REPO / "cpu_check_output.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: DhakaSense paper/HTML v1 contract check (CPU only).")
    print("  arXiv 2611.35184v1 (2026-11-25, cs.CV+cs.RO, comments 21 pages/6 figures/24 tables, HTML 6 figures/26 numbered tables I–XXVI, paper CC BY-NC-SA 4.0; BRAC University); data CC BY-NC-SA 4.0 + toolkit GPL-3.0 + detector-arm labels CC BY-NC 4.0; anonymous.4open.science artifact, no public repo; snapshot root 4 metadata files only")
    print("  study (未实测): 14h35m/175 scenes/7.49B LiDAR returns; labels 5h/813K boxes/225M road-labelled points; 8 classes incl CNG/cycle rickshaws; six RGB cameras + Livox Mid-360 + stereo depth + GNSS/INS; nuScenes table format; density/illumination-stratified benchmark; CenterPoint NDS 35.9/33.5/35.9/41.5 on F–I; BEVFusion NDS 28.7/27.4/28.4/33.4; density/extreme NDS CenterPoint 36.5/BEVFusion 29.8; KISS-ICP ATE 2.93–6.00m +PPK 1.41–2.62m; Roadmap incomplete human pass/partial scenes/no route-disjoint split")
    print("  CPU-only audit: no code to execute; artifact link not audited; no GPU/CUDA/CARLA/data/weights download; no caches; no CARLA/AD/fixed-rig6V/S5/LEAD; watchlist only for dense heterogeneous traffic dataset/evaluation protocol; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
