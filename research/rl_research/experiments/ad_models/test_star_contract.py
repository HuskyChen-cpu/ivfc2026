#!/usr/bin/env python3
"""CPU-only STAR paper/HTML v2/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/star")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("STAR (Seeing Through Any Rig for Camera-to-LiDAR Rectification")
    assert d["title"] == "STAR: Seeing Through Any Rig for Camera-to-LiDAR Rectification"
    assert d["arxiv"] == "2612.03675"
    ver = d["version"]
    assert "v2" in ver and "v1 2026-12-02" in ver and "v2 2026-12-05" in ver and "cs.CV" in ver
    assert "23 pages, 14 figures, including supplementary material" in ver
    assert "HTML 25 tables/13 figure captions" in ver and "Tables 1-4 + S1-S21" in ver
    assert "paper CC BY 4.0" in ver and "no own code/project/weights URL" in ver
    assert "GitHub searches total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Zishen Wang", "Runyi Huang", "Lei He"]
    aff = " ".join(d["affiliations"])
    assert "School of Vehicle and Mobility, Tsinghua University" in aff
    assert "State Key Laboratory of Intelligent Green Vehicle and Mobility, Tsinghua University" in aff
    assert "Beihang University" in aff and "College of AI, Tsinghua University" in aff
    assert "helei2023@tsinghua.edu.cn" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights URL" in pp
    assert "https://huggingface.co/datasets/nvidia/PhysicalAI-Autonomous-Vehicles" in pp
    assert "total_count 0; snapshot 4 metadata files only" in pp
    assert "CC BY 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public STAR code/weights repo or LICENSE found" in lic
    assert "PAI/PhysicalAI-Autonomous-Vehicles" in lic and "Depth Anything V2" in lic
    deps = d["license"]["deps"]
    assert "No STAR code/requirements/weights released" in deps
    assert "77.3 s/frame rectification, 0.8 GiB peak" in deps and "50.3 GPU-hours" in deps
    assert "local host lacks GPU/CUDA and datasets" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No STAR weights/checkpoints/code released" in w and "not downloaded" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public STAR code/weights repo or project page" in rs
    assert "https://huggingface.co/datasets/nvidia/PhysicalAI-Autonomous-Vehicles" in rs
    assert "2026-12-18 GitHub" in rs and "total_count 0; snapshot 4 metadata files only" in rs
    assert "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code execution possible" in cc
    assert "no STAR/generator/CUDA/GPU run" in cc and "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.03675v2"
    assert audit["paper_date"] == "2026-12-02" and audit["paper_updated"] == "2026-12-05"
    assert audit["paper_tables"] == 25 and audit["paper_figures"] == 13
    assert audit["paper_html_tables"] == 25 and audit["paper_html_figures"] == 13
    assert audit["paper_license"] == "CC BY 4.0"
    assert "23 pages, 14 figures, including supplementary material" in audit["paper_comments"]
    assert "CS.CV" in audit["paper_venue"].upper() or "cs.CV" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "Tsinghua" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights URL" in audit["project_page"]
    assert "2026-12-18 GitHub" in audit["project_page"] and "total_count 0" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public STAR code/weights repo/product page" in audit["repo_status"]
    assert "CC BY 4.0" in audit["repo_license"] and "PAI/nuScenes/KITTI-360/T2LDM++" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no STAR/generator/CUDA/GPU run" in lc and "no caches" in lc
    assert "2612.03675v2" in source and "2612.03675" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "post-generation rectifier for frozen camera-to-LiDAR generators" in pipe
    assert "preserving the original return mask and ray directions" in pipe
    assert "MSR Proposer (Multi-Source Range)" in pipe and "CAE Verifier (Camera-Adaptive Evidence Verifier)" in pipe
    assert "RAR Selector (Risk-Aware Range Selector)" in pipe
    assert "6.37M trainable parameters" in pipe and "50.3 GPU-hours" in pipe
    assert "6.37M trainable parameters" in pipe and "50.3 GPU-hours total" in pipe
    ev = d["method"]["evaluation"]
    assert "PAI (PhysicalAI-Autonomous-Vehicles)" in ev and "f-theta fisheye cameras 30-120 deg FoV" in ev
    assert "PAI-Confirm 40 clips/80 frames" in ev and "PAI-500 500 clips/500 frames" in ev
    assert "103 scenes (87 train/16 selection)" in ev and "238 frames" in ev
    assert "T2LDM++ frozen 400k-iter checkpoint" in ev and "KITTI-360" in ev
    assert "77.3 s/frame" in ev and "0.8 GiB peak" in ev
    assert "Chamfer distance (CD)" in ev and "bootstrap CIs" in ev

    mr = d["metrics_results"]
    ds = mr["dataset"]
    assert "PAI-Confirm 40 clips/80 frames" in ds and "6.37M trainable parameters" in ds
    assert "77.3 s/frame/0.8 GiB rectification" in ds and "未实测" in ds
    t1 = mr["table1_pai"]
    assert "PAI-Confirm CD/F1/Recall/RMSE: STAR 0.739/80.71/41.09/8.93" in t1
    assert "N10 0.897/75.60/35.58/9.74" in t1 and "Kmed4 0.779/79.90/40.48/7.98" in t1
    assert "MVS+R 0.846/77.47/37.84/9.61" in t1 and "range regression 0.816/78.72/37.32/7.76" in t1
    assert "STAR CD -17.6% vs single-sample generation" in t1
    assert "PAI-500: STAR 0.838/77.71/39.26/9.81" in t1
    assert "N10 0.992/73.23/34.56/10.31" in t1 and "MVS+R 0.941/75.21/36.80/10.20" in t1
    assert "range regression 0.912/76.74/36.83/8.46" in t1 and "CD -15.5% on PAI-500" in t1
    t2 = mr["table2_ablation"]
    assert "w/o S +0.092/-2.87/-2.49/+0.25/+0.04" in t2
    assert "w/o I +0.010/-0.50/-1.10/+0.12/-0.03" in t2
    assert "w/o B +0.026/-1.15/-0.49/+0.37/-1.82" in t2
    assert "w/o V2 +0.078/-2.96/-4.10/+0.28/-0.39" in t2
    assert "fixed evidence rule +0.144/-4.72/-5.32/+0.76/-0.01" in t2
    assert "argmax only +0.004/-0.22/-0.12/-0.30/+1.65" in t2
    assert "w/o far-range +0.022/-0.66/-0.19/+0.01/+0.06" in t2
    t3 = mr["table3_generalization"]
    assert "nuScenes held-out 1.455/62.44/36.29/9.44 -> +STAR 1.304/67.47/39.26/8.42" in t3
    assert "CD -10.4%, recall +2.97 pp" in t3
    assert "LiDM camera FoV 0.603/83.86/55.46/5.19 -> +CAE 0.489/87.05/60.40/5.02" in t3
    assert "35-step Cosmos 0.943/74.94/37.02/9.69 -> +STAR 0.753/80.63/41.96/8.85" in t3
    assert "Germany 0.919->0.772 CD" in t3 and "Spain 0.886->0.747" in t3
    t4 = mr["table4_camera_count"]
    assert "unrectified 0.897/75.60/35.58/9.74" in t4 and "3 cameras 0.781/79.15/39.46/9.30" in t4
    assert "6 cameras 0.747/80.47/41.17/9.06" in t4
    oc = mr["oracle_cost"]
    assert "61.99% of rays with both returns" in oc and "R correct 41.39%, STAR 48.21%" in oc
    assert "realizes 33.1% of net oracle gain" in oc and "return mask covers 85.60% of reference returns" in oc
    lim = mr["limitations"]
    assert "fixed return mask covers 85.60% of reference returns, cannot correct empty rays" in lim
    assert "stationary frames 4.6% of rays" in lim and "low-parallax rays still +4.26 pp" in lim
    assert "moving objects ~2% of rays" in lim and "77 s and 0.8 GiB/frame" in lim
    assert "no public code/weights/project page" in lim and "no STAR/generator/CUDA/GPU run" in lim
    assert "未实测" in lim

    ca = d["code_audit"]
    assert "No public STAR code/weights repo or project page" in ca["repo_check"]
    assert "https://huggingface.co/datasets/nvidia/PhysicalAI-Autonomous-Vehicles" in ca["repo_check"]
    assert "total_count 0 on 2026-12-18" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no STAR/generator/CUDA/GPU run" in tr and "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper CC BY 4.0" in ln and "no STAR repo/weights/LICENSE" in ln
    assert "PAI/nuScenes/KITTI-360/T2LDM++" in ln and "DA3/MVS/range-regression" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public STAR code/weights/data repo or LICENSE" in comp["blockers"][0]
    assert "Offline camera-to-LiDAR post-generation range rectification" in comp["blockers"][1]
    assert "not a CARLA0.9.15/0.9.16/Bench2Drive/fixed-rig6V+5radar/S5/LEAD" in comp["blockers"][1]
    assert "Requires frozen camera-to-LiDAR generator scans" in comp["blockers"][2]
    assert "77.3 s/frame and 0.8 GiB on GPU" in comp["blockers"][2]
    assert "static-scene/ego-motion assumption" in comp["blockers"][2]
    assert "No code/weights/data locally" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: STAR paper/HTML v2/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.03675v2 (v1 2026-12-02/v2 2026-12-05, cs.CV, comments 23 pages/14 figures incl supplementary, HTML 25 tables/13 figure captions, PDF not downloaded, paper CC BY 4.0; 3 authors Tsinghua University/Beihang University; no own project/code/weights URL except external PAI dataset, GitHub searches total_count 0; snapshot 4 metadata files only)")
    print("  method: frozen camera-to-LiDAR generator post-generation per-ray range rectification preserving return mask/ray directions; MSR Proposer multi-source candidates (samples/residual B/image depth I/temporal S); CAE Verifier calibrated multi-frame camera evidence reliability (sampling disagreement V1/temporal V2/geometric support); RAR Selector risk-aware discrete per-ray selection + refinement; 6.37M trainable params; 50.3 GPU-hours; 77.3 s/frame/0.8 GiB peak")
    print("  results (未实测): PAI-Confirm STAR CD/F1/Recall/RMSE 0.739/80.71/41.09/8.93 vs N10 0.897/75.60/35.58/9.74, MVS+R 0.846/77.47/37.84/9.61, range regression 0.816/78.72/37.32/7.76; PAI-500 0.838/77.71/39.26/9.81; CD -17.6%/-15.5%; nuScenes 1.455->1.304 (-10.4%); 3-6 camera generalization")
    print("  caveats: cannot fix empty return rays (mask covers 85.60% refs); static-scene/ego-motion assumption; moving/stationary/low-parallax caveats; rectification 77 s/0.8 GiB/frame; no code/weights/data/License; no CARLA/S5/LEAD; S7/S5 post-generation rectification/range consistency watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
