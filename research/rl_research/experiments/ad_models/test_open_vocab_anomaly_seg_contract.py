#!/usr/bin/env python3
"""CPU-only open-vocabulary anomaly segmentation paper/HTML v1 contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/open_vocab_anomaly_seg")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("Robust Open Vocabulary Anomaly Segmentation Across Domain and Semantic Shifts")
    assert d["title"] == "Robust Open Vocabulary Anomaly Segmentation Across Domain and Semantic Shifts"
    assert d["arxiv"] == "2612.15289"
    ver = d["version"]
    assert "v1" in ver and "2026-12-09T16:51:45Z" in ver and "cs.CV" in ver and "no comments/journal ref/DOI" in ver
    assert "4 main numbered tables (Tables 1–4) + 17 supplement tables (Tables S1–S17) =21 numbered tables" in ver
    assert "3 main figures (Figures 1–3) +1 supplement (Figure S1) =4 numbered figures" in ver
    assert "CC BY-SA 4.0" in ver and "no project page/code/data/weights URL" in ver
    assert d["authors"] == ["Klara Reichard", "Nikolas Brasch", "Nassir Navab", "Federico Tombari"]
    aff = " ".join(d["affiliations"])
    assert "Technical University of Munich" in aff and "Munich Center for Machine Learning" in aff
    assert "BMW Group" in aff and "Google" in aff
    assert "N/A" in d["project_page"] and "total_count 0" in d["project_page"]
    assert "CC BY-SA 4.0" in d["license"]["paper"] and "No public repo/LICENSE" in d["license"]["repo"]
    assert "CAT-Seg/CLIP ViT-B/16" in d["license"]["deps"] and "COCO-Stuff" in d["license"]["deps"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    c = d["code"]
    assert c["available"] is False and c["verified"] is False and c["commit"] is None
    assert "No public repo found" in c["repo"] and "total_count 0" in c["repo"]
    assert "paper-only; snapshot root 4 metadata files only" in c["release_scope"]
    cc = c["cpu_check"]
    assert "No code to execute" in cc and "21 numbered tables/4 numbered figures" in cc
    assert "no public repo/data/weights" in cc and "no caches" in cc and "test_open_vocab_anomaly_seg_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "CAT-Seg" in pipe and "CLIP ViT-B/16" in pipe and "384×384 inputs" in pipe and "only q/k/v layers" in pipe
    assert "E(z_i) = -log sum_{c=1}^C exp(z_i,c)" in pipe
    assert "L_energy = mean_{i in D_in} max(0, E(z_i)-τ_id) + λ_ood/|D_ood| sum_{j in D_ood} max(0, τ_ood-E(z_j))" in pipe
    assert "total L = L_ce + λ_energy L_energy" in pipe and "CLIP detached" in pipe
    assert "COCO-Stuff 171 classes" in pipe and "natural unannotated void" in pipe and "LVIS" in pipe
    assert "AdamW base lr 2e-4" in pipe and "λ_ood=0.27" in pipe and "τ_id=0, τ_ood=1" in pipe
    assert "Mapillary-POC" in pipe and "Stable Diffusion" in pipe and "KITTI-POC" in pipe
    ev = d["method"]["evaluation"]
    assert "Table 1 ADE-OOD: Ours (no ADE inlier) AUPR 67.42, FPR95 28.71" in ev
    assert "Clipomaly 60.03/41.22" in ev and "Diffusion 63.03/36.50" in ev
    assert "Table 2 road/Mapillary-POC: Ours (no Cityscapes inlier) RoadAnomaly19 AUPR 93.58/FPR95 2.01" in ev
    assert "SMIYC Anomaly 86.27/24.13" in ev and "SMIYC Obstacle 74.8/0.08" in ev
    assert "Mapillary-POC Seen AUPRC 89.8/FPR95 0.8/AUROC 99.8" in ev
    assert "Mapillary-POC Unseen AUPRC 81.7/FPR95 2.4/AUROC 99.5" in ev
    assert "Table 3 ACDC-POC: Ours AP 71.20/FPR95 3.00" in ev
    assert "+λ_ood=0.27 Ours 70.8/4.3/99.10" in ev
    assert "Table S10 open-vocab semantic mIoU ADE20K/PC-59/VOC-20: CAT-Seg 31.8/57.5/94.6 vs Ours 31.7/57.6/94.6" in ev
    assert "Ours (COCO-Stuff) 771.8±5.1ms mean" in ev and "4.64GiB peak" in ev
    assert "All numbers 未实测." in ev
    en = d["method"]["evaluation_note"]
    assert "Computer-vision open-vocabulary anomaly segmentation" in en and "not an AD policy/planner" in en
    assert "未实测" in en

    mr = d["metrics_results"]
    assert "ADE-OOD" in mr["dataset"] and "Mapillary-POC Seen/Unseen" in mr["dataset"] and "all numbers 未实测" in mr["dataset"]
    assert "Table 1 ADE-OOD AUPR 67.42/FPR95 28.71" in mr["results"]
    assert "Unseen 81.7/2.4/99.5" in mr["results"] and "all numbers 未实测" in mr["results"]
    lim = mr["limitations"]
    assert "No dedicated Limitations section" in lim and "SMIYC Anomaly/Obstacle AUPR lower than Cityscapes-trained" in lim
    assert "no public code/weights/data" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public repo/project page found" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "Root 4 metadata files only" in ca["contents"] and "no code/" in ca["contents"] and "weights/datasets" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "no code to execute" in tr and "21 numbered tables/4 numbered figures" in tr and "no caches" in tr
    assert "Paper CC BY-SA 4.0" in ca["license_note"] and "no public repo/LICENSE" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Open-vocabulary anomaly segmentation/OOD benchmark" in comp["blockers"][0]
    assert "No public repo/code/data/weights" in comp["blockers"][1]
    assert "Road benchmarks are 2D image/camera anomaly segmentation" in comp["blockers"][2]
    assert "No S5 work-zone" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "camera OOD/anomaly segmentation robustness" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.15289v1" and audit["paper_date"] == "2026-12-09"
    assert audit["paper_tables"] == 21 and audit["paper_figures"] == 4
    assert audit["paper_html_tables"] == 21 and audit["paper_html_figures"] == 4
    assert audit["paper_main_tables"] == 4 and audit["paper_supp_tables"] == 17
    assert audit["paper_main_figures"] == 3 and audit["paper_supp_figures"] == 1
    assert audit["paper_license"] == "CC BY-SA 4.0"
    assert "no comments/journal ref/DOI" in audit["paper_comments"]
    assert "cs.CV" in audit["paper_venue"] and "no journal ref/DOI" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Technical University of Munich" in aa and "Munich Center for Machine Learning" in aa and "BMW Group" in aa and "Google" in aa
    assert "total_count 0" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    rs2 = audit["repo_status"]
    assert "No public repo/code/data/weights" in rs2 and "total_count 0" in rs2 and "root 4 metadata files only" in rs2
    assert "CC BY-SA 4.0" in audit["repo_license"] and "No public repo/LICENSE" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "No code released/executable" in lc and "21 numbered tables/4 numbered figures" in lc
    assert "test_open_vocab_anomaly_seg_contract.py passes" in lc
    assert "2612.15289v1" in abstract and "2612.15289v1" in source
    assert "CC BY-SA 4.0" in abstract and "CC BY-SA 4.0" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "root 4 metadata files only" in abstract and "root 4 metadata files only" in source

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"]
    assert not (REPO / "code").exists()
    assert not (REPO / "commits.txt").exists() and not (REPO / "cpu_check_output.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: Open-vocabulary anomaly segmentation paper/HTML v1 contract check (CPU only).")
    print("  arXiv 2612.15289v1 (2026-12-09, cs.CV, no comments/journal ref/DOI, HTML 21 numbered tables (4 main+17 supp)/4 numbered figures (3 main+1 supp), paper CC BY-SA 4.0; TUM/Munich Center for Machine Learning/BMW Group/Google); no public repo/code/data/weights; snapshot root 4 metadata files only")
    print("  study (未实测): CAT-Seg + CLIP ViT-B/16; free-energy anomaly score; class-balanced inlier/OOD energy loss + CLIP detached gradient routing; COCO-Stuff 171+void; ADE-OOD 67.42/28.71; RoadAnomaly19 93.58/2.01; Mapillary-POC Seen 89.8/0.8/99.8 & Unseen 81.7/2.4/99.5; ACDC-POC 71.20/3.00; ablation 14.8->70.8 AP")
    print("  CPU-only audit: no code to execute; no GPU/CUDA/CARLA/data/weights; no caches; no S7 fixed-rig6V/B2D/S5/LEAD; watchlist only for camera OOD anomaly segmentation under domain/semantic shifts; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
