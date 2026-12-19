#!/usr/bin/env python3
"""CPU-only RoadSplat paper/HTML/project-page metadata contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/roadsplat")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("RoadSplat")
    assert d["title"] == "RoadSplat: Feed-forward Road Surface Reconstruction with Meshgrid Gaussian"
    assert d["arxiv"] == "2612.10383"
    assert "v1" in d["version"] and "2026-12-07" in d["version"] and "cs.CV" in d["version"]
    assert "8 pages, 6 figures, 2 tables" in d["version"]
    assert "HTML 2 tables/6 figures" in d["version"] and "PDF not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"] and "no public code/weights/data" in d["version"]
    assert len(d["authors"]) == 9 and d["authors"][0] == "Dahang Huang" and d["authors"][-1] == "Ji Tao"
    assert any("Chongqing University" in a for a in d["affiliations"])
    assert any("Chongqing Chang'an Technology" in a for a in d["affiliations"])
    assert "project leader" in d["affiliations"][1] and "corresponding author" in d["affiliations"][1]
    assert d["project_page"] == "https://zackh2002.github.io/RoadSplat_HomePage/"
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    repo = d["license"]["repo"]
    assert "No public code/model/dataset repository" in repo
    assert "static academic-project-page template" in repo and "YOUR_DOMAIN" in repo
    assert "CONFERENCE_OR_JOURNAL_NAME" in repo and "YOUR_GITHUB_USERNAME" in repo
    assert "GitHub API repository search 'RoadSplat' total_count 0" in repo
    assert "4 metadata files" in repo and "no code/ or cpu_check_output.txt" in repo
    deps = d["license"]["deps"]
    assert "VGGT" in deps and "Mask2Former SwinL" in deps and "518x280" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No public RoadSplat code/weights/checkpoints" in d["weights"]["available"]
    ca = d["code_audit"]
    assert "No public code repository found" in ca["repo_check"]
    assert "static academic-project-page template" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files only" in ca["contents"] and "no code/ or cpu_check_output.txt" in ca["contents"]
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert audit["paper_tables"] == 2 and audit["paper_figures"] == 6
    assert audit["paper_html_tables"] == 2 and audit["paper_html_figures"] == 6
    assert audit["paper_date"] == "2026-12-07" and audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "static academic-project-page template" in audit["repo_status"]
    assert "total_count 0" in audit["repo_status"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "no code/ or cpu_check_output.txt" in audit["local_code_check"]
    assert "2612.10383v1" in source and "RoadSplat: Feed-forward Road Surface Reconstruction with Meshgrid Gaussian" in source
    assert "2 tables/6 figures" in source and "未实测" in source and "未实测" in abstract
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "2026-12-07" in abstract and "arXiv nonexclusive-distrib 1.0" in abstract
    assert "YOUR_DOMAIN" in source and "YOUR_GITHUB_USERNAME" in source

    mr = d["metrics_results"]
    setup = mr["setup_dataset"]
    assert "nuScenes 850" in setup and "700 train/150 val" in setup and "Mask2Former SwinL" in setup
    assert "518x280" in setup and "10 diverse nuScenes validation scenes" in setup and "40 frames at 2Hz" in setup
    t1 = mr["table1_main"]
    assert "2Hz 2 epochs 8.61s" in t1 and "PSNR17.61" in t1 and "mIoU0.56" in t1
    assert "12Hz 2 epochs 22.61s" in t1 and "PSNR21.78" in t1 and "mIoU0.55" in t1
    assert "RoadSplat feed-forward 2Hz 9.36s" in t1 and "PSNR22.25" in t1 and "mIoU0.56" in t1
    assert "~0.23s/frame" in t1 and "~4.3 FPS" in t1 and "8.61s is slightly faster" in t1
    assert ">2.4x slower" in t1 and "extended 2Hz 12ep row not extracted" in t1
    t2 = mr["table2_ablation"]
    assert "w/o Depth Supervision PSNR21.87/mIoU0.55" in t2
    assert "w/o Temporal Fusion 19.19/0.51" in t2 and "w/o Pillar Sampling 22.00/0.55" in t2
    assert "full RoadSplat 22.25/0.56" in t2
    assert "1pt ±0.4m 21.29/0.55" in t2 and "11pts ±0.2m 22.00/0.55" in t2
    assert "21pts ±0.2m 21.96/0.55" in t2 and "Full 11pts ±0.4m 22.25/0.56" in t2
    assert "Mask2Former pseudo-label noise ceiling" in mr["baselines_qual"]
    lim = mr["limits"]
    assert "No public code/weights/data" in lim and "project page static academic template" in lim
    assert "10-scene quantitative subset" in lim and "no surround-view multi-camera 360° native support" in lim
    assert "no radar/sparse LiDAR fusion" in lim and "no joint pose-geometry optimization" in lim
    assert "CARLA0.9.16/Bench2Drive0.0.4/fixed-rig6V/S5 runtime/LEAD" in lim

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public code/weights/dataset" in comp["blockers"][0]
    assert "Only nuScenes" in comp["blockers"][1] and "no native surround-view" in comp["blockers"][1]
    assert "No radar/LiDAR fusion" in comp["blockers"][2] and "Mask2Former" in comp["blockers"][2]
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1] and "未实测" in audit["notes"]

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"]
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists()
    assert "RoadSplat" in source and "RoadSplat" in abstract

    print("OK: RoadSplat paper/HTML/project-page metadata contract check (CPU only).")
    print("  arXiv 2612.10383v1 (2026-12-07, cs.CV, comments 8 pages/6 figures/2 tables, no journal ref, HTML 2 tables/6 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 9 authors Dahang Huang/Kangwei Liu/Bo Zheng/Jianbin Chen/Shaohua Qian/Wang Chengliang/Fan Ren/Yifeng Pan/Ji Tao; Chongqing University/Chongqing Chang'an Technology Co., Ltd.)")
    print("  release: no public code/weights/dataset; project page https://zackh2002.github.io/RoadSplat_HomePage/ static academic-project-page template with placeholders YOUR_DOMAIN/CONFERENCE_OR_JOURNAL_NAME/YOUR_GITHUB_USERNAME and no code/GitHub/weights/data links; GitHub API repository search RoadSplat total_count 0 (2026-12-17); snapshot 4 metadata files only (no code/ or cpu_check_output.txt); nuScenes/VGGT/Mask2Former/RoGS/AnySplat external not downloaded")
    print("  method: optimization-free feed-forward 3DGS road-surface reconstruction; VGGT backbone (DINO ViT + alternating attention + DPT head) -> PV features + depth prior; dynamic BEV alignment; trajectory-guided reference meshgrid + ground-height prior (0.05m BEV grid); height-adaptive pillar sampling (default 11pts ±0.4m) + temporal fusion; parallel MLP heads decode surfel-like Gaussian attributes + semantics; differentiable rendering multi-task supervision; Mask2Former SwinL semantic pseudo-labels; 518x280 nuScenes 700 train/150 val, quant on 10 diverse val scenes")
    print("  results (paper HTML, 未实测): Table I RoGS 2Hz 2ep 8.61s/PSNR17.61/mIoU0.56; RoGS 12Hz 2ep 22.61s/21.78/0.55; RoadSplat feed-forward 2Hz 9.36s/PSNR22.25/mIoU0.56 (~0.23s/frame/~4.3 FPS; 2Hz 2ep RoGS slightly faster but PSNR collapses, 12Hz RoGS >2.4x slower and lower PSNR; extended 2Hz 12ep row not in HTML Table I); Table II ablation w/o depth 21.87/.55, w/o temporal 19.19/.51, w/o pillar 22.00/.55, full 22.25/.56; pillar 1pt ±.4 21.29/.55, 11pts ±.2 22.00/.55, 21pts ±.2 21.96/.55, full 11pts ±.4 22.25/.56")
    print("  caveats: no public code/weights/data; project page static template with placeholders; only nuScenes 10-scene quant subset at 518x280/2Hz; road-surface reconstruction only, no planner/control/CARLA0.9.16/B2D0.0.4; no native surround-view multi-V 360° BEV; no radar/sparse LiDAR/adverse-weather robustness; no joint pose-geometry/noisy-odometry optimization; Mask2Former pseudo-label noise ceiling; no fixed-rig6V/S5 runtime/LEAD; S7/S5 road-surface/meshgrid-Gaussian/BEV semantic simulation-asset watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
