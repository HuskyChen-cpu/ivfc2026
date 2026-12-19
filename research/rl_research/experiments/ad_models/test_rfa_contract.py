#!/usr/bin/env python3
"""CPU-only RFA paper/HTML v2/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/rfa")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("RFA / Scorer-Constrained Residual Feature Adaptation for LiDAR Out-of-Distribution Detection")
    assert d["title"] == "Scorer-Constrained Residual Feature Adaptation for LiDAR Out-of-Distribution Detection"
    assert d["arxiv"] == "2612.15134"
    ver = d["version"]
    assert "v2" in ver and "v1 2026-12-09" in ver and "v2 2026-12-10" in ver and "cs.LG" in ver
    assert "comments 18 pages, 8 figure;" in ver and "no journal ref" in ver
    assert "HTML 11 tables/8 figures" in ver and "Tables 1-7 + C.1-C.4" in ver
    assert "paper CC BY 4.0" in ver and "GitHub searches total_count 0" in ver
    assert "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Yuxing Liu", "Yong Liu"]
    assert "Beijing University of Chemical Technology" in d["affiliations"][0]
    assert "HTML does not print emails" in d["affiliations"][0]
    pp = d["project_page"]
    assert "No project page or own code/weights/data URL" in pp
    assert "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "CC BY 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public RFA code/weights/data repo or LICENSE found" in lic
    assert "STU/SemanticKITTI-OOD/NDP/LIDO" in lic
    deps = d["license"]["deps"]
    assert "No RFA code/requirements/weights released" in deps
    assert "RTX 4090" in deps and "local host lacks GPU/CUDA/STU/SemanticKITTI-OOD/NDP/LIDO" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public RFA weights/checkpoints or code found" in w and "NDP/LIDO" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public RFA code/weights/data repo found" in rs and "total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code available to run" in cc
    assert "no STU/SemanticKITTI-OOD/NDP/LIDO/RTX4090/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.15134v2"
    assert audit["paper_date"] == "2026-12-09" and audit["paper_updated"] == "2026-12-10"
    assert audit["paper_tables"] == 11 and audit["paper_figures"] == 8
    assert audit["paper_html_tables"] == 11 and audit["paper_html_figures"] == 8
    assert audit["paper_license"] == "CC BY 4.0"
    assert "18 pages, 8 figure;" in audit["paper_comments"]
    assert "cs.LG" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "Beijing University of Chemical Technology" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public RFA code/weights/data repo or project page found" in audit["repo_status"]
    assert "total_count 0" in audit["repo_status"] and "snapshot 4 metadata files only" in audit["repo_status"]
    assert "CC BY 4.0" in audit["repo_license"] and "STU/SemanticKITTI-OOD/NDP/LIDO" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no caches" in lc and "test_rfa_contract.py passes" in lc
    assert "2612.15134v2" in source and "2612.15134" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "freezes the pretrained backbone, semantic head, and OOD scorer" in pipe
    assert "Context Adapter: 1x1x1 pointwise branch + three 3x3x3 dilated sparse convolutions" in pipe
    assert "dilations {1,2,4}, 32 channels each" in pipe and "zero-initialized 1x1x1 projection" in pipe
    assert "NDP variant K=4" in pipe and "LIDO variant K=5" in pipe
    assert "Debiased OE" in pipe and "range-aware placement, distance-dependent scaling, and reflectance intensity resampling" in pipe
    assert "0.05 m voxelization, 25 epochs" in pipe and "lambda_ood=0.05, lambda_res=0.01" in pipe
    assert "RFA adds 0.27-0.35M trainable parameters" in pipe
    ev = d["method"]["evaluation"]
    assert "STU dataset" in ev and "SemanticKITTI-OOD under Single and Multi settings" in ev
    assert "Delta mIoU" in ev and "NVIDIA RTX 4090" in ev and "1,960 STU validation scans" in ev

    mr = d["metrics_results"]
    assert "STU (19 sequences; 1,960 validation scans)" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_stu"]
    assert "NDP val 99.53/1.43/74.24, test 99.26/3.30/61.31" in t1
    assert "NDP+RFA val 99.46/0.98/76.41, test 99.30/1.85/58.70" in t1
    assert "FPR@95 -31.5% relative val, -43.9% relative test" in t1
    assert "LIDO val 95.05/34.86/27.54, test 93.67/34.29/14.99" in t1
    assert "LIDO+RFA val 98.70/4.53/33.81, test 95.84/22.87/16.07" in t1
    assert "FPR@95 -33.3% relative test" in t1
    t2 = mr["table2_semantickitti_ood"]
    assert "Single NDP 98.72/4.46/19.52 -> NDP+RFA 98.80/3.46/29.00" in t2
    assert "Multi NDP 98.27/6.27/28.77 -> 98.50/3.18/36.22" in t2
    assert "Single LIDO 93.36/31.19/10.60 -> 96.86/13.61/14.25" in t2
    assert "Multi LIDO 89.89/39.04/9.42 -> 94.26/21.81/11.13" in t2
    t3 = mr["table3_adaptation"]
    assert "Shared FT Geometry-only OE 99.40/1.32/74.91/-0.70" in t3
    assert "Shared FT Debiased OE 99.42/1.18/75.62/-0.64" in t3
    assert "OOD head FT 99.41/1.22/75.26/0.00" in t3
    assert "Context Adapter Debiased OE 99.46/0.98/76.41/0.00" in t3
    t4 = mr["table4_components"]
    assert "Context Adapter Geometry-only OE 99.44/1.11/75.10" in t4
    assert "+Range+Intensity 99.46/0.98/76.41" in t4
    assert "pointwise 99.39/1.22/74.88" in t4 and "full 99.46/0.98/76.41" in t4
    t5 = mr["table5_distance_objective"]
    assert "d<20m FPR@95 0.86->0.70, AP 82.60->83.42" in t5
    assert "d>=40m 2.31->1.48, 58.91->63.72" in t5
    assert "w/o L_ID 99.40/1.21/76.08" in t5 and "full 99.46/0.98/76.41" in t5
    t6 = mr["table6_operating_points"]
    assert "0.48->0.41 / 1.43->0.98 / 2.81->2.19 / 6.85->10.50" in t6
    assert "fixed-threshold recall 93.80->92.90, FPR 1.28->0.84" in t6
    t7 = mr["table7_efficiency"]
    assert "LIDO 21.73M/29.85 ms/0.53 GB -> LIDO+RFA 22.08M/30.31 ms/1.17 GB" in t7
    assert "NDP 39.70M/49.95 ms/0.69 GB -> NDP+RFA 39.97M/68.62 ms/0.77 GB" in t7
    assert "0.27-0.35M parameters" in t7 and "under 100 ms 10 Hz budget" in t7
    ac = mr["appendix_c"]
    assert "point-count <=20 AP 52.43->57.81 (+5.38), FPR@95 2.56->1.63 (-36.3%)" in ac
    assert "15/19 STU val sequences" in ac and "LIDO+RFA lowers FPR@95 on 17/19" in ac
    assert "semantic mIoU 35.14% with Delta IoU 0.00 every class" in ac
    lim = mr["limitations"]
    assert "Debiased OE deforms only valid road points" in lim
    assert "STU test AP drop 61.31->58.70 and FPR@99% recall 6.85->10.50" in lim
    assert "NDP latency 49.95->68.62 ms and LIDO peak memory 0.53->1.17 GB" in lim
    assert "frozen scorer/feature-space capacity ceiling" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public RFA code/weights/data repo or project page found" in ca["repo_check"]
    assert "total_count 0" in ca["repo_check"] and "snapshot 4 metadata files only" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no STU/SemanticKITTI-OOD/NDP/LIDO/RTX4090/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper CC BY 4.0" in ln and "no RFA code/weights LICENSE" in ln
    assert "STU/SemanticKITTI-OOD/NDP/LIDO" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public RFA code/weights/data repo or LICENSE" in comp["blockers"][0]
    assert "Offline point-wise LiDAR OOD detection on STU/SemanticKITTI-OOD" in comp["blockers"][1]
    assert "Requires NDP/LIDO official checkpoints" in comp["blockers"][2]
    assert "Road-surface-only Debiased OE misses overhanging/non-ground objects" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: RFA paper/HTML v2/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.15134v2 (v1 2026-12-09/v2 2026-12-10, cs.LG, comments 18 pages/8 figure;, HTML 11 tables/8 figures, paper CC BY 4.0; 2 authors Beijing University of Chemical Technology; no code/weights/data URL, GitHub searches total_count 0; snapshot 4 metadata files only)")
    print("  method: freeze backbone/semantic head/OOD scorer; Context Adapter 1x1x1 pointwise + three 3x3x3 dilated sparse convs (dilations {1,2,4}, 32ch) + zero-init 1x1x1 projection; Debiased OE range-aware placement/distance scaling/reflectance resampling; NDP K=4 / LIDO K=5; 0.05m voxel/25 epochs; 0.27-0.35M params; Delta mIoU 0.00")
    print("  results (未实测): STU test NDP FPR@95 3.30->1.85 (-43.9%)/AP 61.31->58.70, LIDO 34.29->22.87 (-33.3%); STU val NDP 1.43->0.98/AP 74.24->76.41; SemanticKITTI-OOD Single NDP AP 19.52->29.00, Multi 28.77->36.22; Table7 efficiency LIDO 29.85->30.31 ms/0.53->1.17 GB, NDP 49.95->68.62 ms/0.69->0.77 GB")
    print("  caveats: road-surface-only OE misses overhanging/non-ground objects (test AP drop, FPR@99% recall 6.85->10.50), sparse-conv inference overhead, frozen scorer capacity; no code/weights/data; S7/S5 LiDAR OOD/anomaly adaptation/semantic-preserving watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
