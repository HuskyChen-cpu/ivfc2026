#!/usr/bin/env python3
"""CPU-only VectorReLoc paper/HTML v1 contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/vectorreloc_sd_map")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("VectorReLoc: Reliable Vectorized SD Map Visual Re-localization")
    assert d["title"] == "VectorReLoc: Reliable Vectorized SD Map Visual Re-localization with Contrastive Feature Alignment"
    assert d["arxiv"] == "2612.12930"
    ver = d["version"]
    assert "v1" in ver and "2026-12-08T11:01:20Z" in ver and "cs.CV" in ver
    assert "This paper has been published at ECCV2026" in ver and "European Conference on Computer Vision" in ver
    assert "11 numbered tables" in ver and "4 numbered figures" in ver and "CC BY-NC-ND 4.0" in ver
    assert d["authors"] == ["Ziming Liu", "Quanjie Xiang", "Yun Wang", "Yiting Wang", "Wen Chao", "Zhuanjian Xu", "Leichen Wang", "Hao Sun", "Guangyu Gao"]
    aff = " ".join(d["affiliations"])
    assert "Bosch Research, Shanghai" in aff and "Beijing Institute of Technology" in aff and "Bosch Cross-domain Computing Solutions" in aff
    assert "liuziming.email@gmail.com" in aff and "guangyugao@bit.edu.cn" in aff
    assert "N/A" in d["project_page"] and "total_count 0" in d["project_page"]
    assert "CC BY-NC-ND 4.0" in d["license"]["paper"] and "No public repo/LICENSE" in d["license"]["repo"]
    assert "nuScenes" in d["license"]["deps"] and "MapTR/MapQR/LaneSegNet" in d["license"]["deps"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    c = d["code"]
    assert c["available"] is False and c["verified"] is False and c["commit"] is None
    assert "No public repo found" in c["repo"] and "total_count 0" in c["repo"]
    assert "paper-only; snapshot root 4 metadata files only" in c["release_scope"]
    cc = c["cpu_check"]
    assert "No code to execute" in cc and "11 numbered tables/4 numbered figures" in cc
    assert "no public repo/data/weights" in cc and "no caches" in cc and "test_vectorreloc_sd_map_contract.py passes" in cc

    pipe = d["method"]["pipeline"]
    assert "Sparse vectorized SD-map visual re-localization" in pipe
    assert "MapTR, MapQR, or LaneSegNet" in pipe and "fixed 3 m lane width" in pipe
    assert "weight-tied encoder" in pipe and "d=256, 8 attention heads, 10 Transformer layers" in pipe
    assert "200×100 m" in pipe and "bidirectional InfoNCE" in pipe and "push loss" in pipe and "τ=0.07" in pipe
    assert "MLP -> 3-DoF offset (Δx,Δy,Δθ)" in pipe and "smooth-L1" in pipe
    assert "Reliability prediction" in pipe and "pseudo-labels from GT offset magnitude" in pipe
    assert "AdamW lr 1e-4" in pipe and "100 epochs" in pipe
    ev = d["method"]["evaluation"]
    assert "6,534 scenes/170,533 frames at 1 Hz" in ev and "135,735 train samples/5,228 scenes" in ev
    assert "GNSS 2D position mean 3.45 m" in ev and "2.00/5.21/7.07/13.80 m" in ev
    assert "PR@1/2/5/10m 65.79/83.77/95.02/98.77%" in ev
    assert "OR@1/2/5/10° 87.64/93.55/97.84/99.20%" in ev and "Epos 1.36 m/Eori 0.62°" in ev
    assert "Argoverse2 (±30m/±30°): Ours PR 58.05/81.80/95.47/99.12%" in ev
    assert "Epos 1.42/Eori 1.06" in ev
    assert "from scratch 49.86/76.83/93.26/97.87" in ev and "39.09/65.48/90.85/98.09" in ev
    assert "GNSS Offset Distribution Hypothesis" in ev and "≤0.01 m Epos and ≤0.07 pp 5m recall" in ev
    assert "reduces absolute position error 3.06→1.37 m (−55.1%) and 1 m recall 22.96→57.09% (+34.1 pp)" in ev
    assert "τ=.9 retains 22,528/96.8%" in ev
    assert "45.42M params/1197.71 GFLOPs" in ev and "A100 65.45ms/15.3FPS" in ev
    assert "J6M chip re-localization head 5ms Int16 (lossless) / 2ms Int8" in ev
    assert "all numbers 未实测." in ev
    en = d["method"]["evaluation_note"]
    assert "SD-map visual re-localization (GNSS offset correction)" in en and "not an AD policy/planner" in en
    assert "未实测" in en

    mr = d["metrics_results"]
    assert "new VectorReLoc dataset" in mr["dataset"] and "proprietary data/maps not downloaded" in mr["dataset"]
    assert "all numbers 未实测" in mr["dataset"]
    assert "nuScenes 1m/2m/5m/10m PR 65.79/83.77/95.02/98.77%" in mr["results"]
    assert "Argoverse2 58.05/81.80/95.47/99.12% PR" in mr["results"]
    assert "all numbers 未实测" in mr["results"]
    lim = mr["limitations"]
    assert "No dedicated Limitations section" in lim and "proprietary VectorReLoc dataset" in lim
    assert "no code/dataset/weights publicly released" in lim and "CC BY-NC-ND 4.0" in lim
    assert "all numbers 未实测" in lim

    ca = d["code_audit"]
    assert "No public repo/project page found" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "Root 4 metadata files only" in ca["contents"] and "no code/" in ca["contents"] and "weights/datasets" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "no code to execute" in tr and "11 numbered tables/4 numbered figures" in tr and "no caches" in tr
    assert "Paper CC BY-NC-ND 4.0" in ca["license_note"] and "no public repo/LICENSE" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "SD-map visual re-localization (GNSS offset correction) method/benchmark" in comp["blockers"][0]
    assert "No public repo/code/data/weights" in comp["blockers"][1]
    assert "Requires 8 surround-view 1024×768 cameras" in comp["blockers"][2]
    assert "No CARLA/closed-loop/planning-control evaluation" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "map-based vehicle localization" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower() and "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])

    assert audit["arxiv"] == "2612.12930v1" and audit["paper_date"] == "2026-12-08"
    assert audit["paper_tables"] == 11 and audit["paper_figures"] == 4
    assert audit["paper_html_tables"] == 11 and audit["paper_html_figures"] == 4
    assert audit["paper_main_tables"] == 11 and audit["paper_supp_tables"] == 0
    assert audit["paper_main_figures"] == 4 and audit["paper_supp_figures"] == 0
    assert audit["paper_license"] == "CC BY-NC-ND 4.0"
    assert "ECCV2026" in audit["paper_comments"] and "11 numbered tables" in audit["paper_comments"]
    assert "European Conference on Computer Vision" in audit["paper_venue"] and "Springer" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Bosch Research" in aa and "Beijing Institute of Technology" in aa and "Bosch Cross-domain Computing Solutions" in aa
    assert "total_count 0" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    rs2 = audit["repo_status"]
    assert "No public repo/code/data/weights" in rs2 and "total_count 0" in rs2 and "root 4 metadata files only" in rs2
    assert "CC BY-NC-ND 4.0" in audit["repo_license"] and "No public repo/LICENSE" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "No code released/executable" in lc and "11 numbered tables/4 numbered figures" in lc
    assert "test_vectorreloc_sd_map_contract.py passes" in lc
    assert "2612.12930v1" in abstract and "2612.12930v1" in source
    assert "CC BY-NC-ND 4.0" in abstract and "CC BY-NC-ND 4.0" in source
    assert "未实测" in abstract and "未实测" in source and "未实测" in audit["notes"]
    assert "does not change" in abstract.lower() and "does not change" in source.lower()
    assert "root 4 metadata files only" in abstract and "root 4 metadata files only" in source

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"]
    assert not (REPO / "code").exists()
    assert not (REPO / "commits.txt").exists() and not (REPO / "cpu_check_output.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: VectorReLoc paper/HTML v1 contract check (CPU only).")
    print("  arXiv 2612.12930v1 (2026-12-08, cs.CV, ECCV 2026 Springer, HTML 11 numbered tables/4 numbered figures, paper CC BY-NC-ND 4.0; Bosch Research Shanghai/Bosch XC/BIT); no public repo/code/data/weights; snapshot root 4 metadata files only")
    print("  study (未实测): sparse vectorized SD-map re-localization: frozen MapTR/MapQR/LaneSegNet + weight-tied SD map encoder + bidirectional InfoNCE/push + MLP 3-DoF offset + reliability; VectorReLoc dataset 6,534 scenes/170,533 frames; nuScenes 1m recall 65.79/Epos 1.36m/Eori 0.62°; Argoverse2 58.05/1.42m/1.06°; pretraining +8.19/+26.70pp 1m recall; J6M head 5ms Int16/2ms Int8")
    print("  CPU-only audit: no code to execute; no GPU/CUDA/CARLA/data/weights; no caches; no S7 fixed-rig6V/B2D/S5/LEAD; watchlist only for map-based localization/SD-map re-localization; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
