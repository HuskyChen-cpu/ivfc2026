#!/usr/bin/env python3
"""CPU-only HWarp/ROI Warping paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/roi_warping")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("HWarp / HWarp+ (Region-of-Interest Warping for Efficient Semantic Segmentation of Driving Scenes")
    assert d["title"] == "Region-of-Interest Warping for Efficient Semantic Segmentation of Driving Scenes"
    assert d["arxiv"] == "2612.28637"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.CV" in ver
    assert "accepted at UrbanState Workshop at WACV 2027" in ver
    assert "17 pages/12 figures/5 tables" in ver and "no journal ref" in ver
    assert "HTML 5 tables/12 figures" in ver and "paper arXiv nonexclusive-distrib 1.0" in ver
    assert "no own code/weights/data URL" in ver and "GitHub searches total_count 0" in ver
    assert "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Timo Bartels", "Danish Nazir", "Jan Piewek", "Thorsten Bagdonat", "Tim Fingscheidt"]
    aff = " ".join(d["affiliations"])
    assert "Technische Universität Braunschweig" in aff and "Volkswagen AG" in aff
    assert "timo.bartels@tu-bs.de" in aff and "jan.piewek@volkswagen.de" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights/data URL" in pp and "external MMSegmentation" in pp
    assert "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public HWarp/HWarp+ code/weights/data repo or LICENSE found" in lic
    assert "Cityscapes non-commercial custom research license" in lic and "KITTI CC BY-NC-SA 3.0" in lic
    assert "A2D2 CC BY-ND 4.0" in lic and "MMSegmentation Apache-2.0" in lic
    deps = d["license"]["deps"]
    assert "No HWarp code/requirements/weights released" in deps
    assert "NVIDIA A100 and GTX 1080 Ti" in deps and "local host lacks GPU/CUDA/datasets" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public HWarp/HWarp+ weights/checkpoints or code found" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public HWarp/HWarp+ code/weights/data repo found" in rs
    assert "only external MMSegmentation reference" in rs and "total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code available to run" in cc
    assert "no Cityscapes/KITTI/A2D2/A100/GTX1080/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28637v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 5 and audit["paper_figures"] == 12
    assert audit["paper_html_tables"] == 5 and audit["paper_html_figures"] == 12
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Accepted at the UrbanState Workshop at WACV 2027" in audit["paper_comments"]
    assert "cs.CV" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "Volkswagen" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public HWarp/HWarp+ code/weights/data repo or project page found" in audit["repo_status"]
    assert "total_count 0" in audit["repo_status"] and "snapshot 4 metadata files only" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"] and "Cityscapes non-commercial custom" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no caches" in lc and "test_roi_warping_contract.py passes" in lc
    assert "2612.28637v1" in source and "2612.28637" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "horizon-aligned region-of-interest input warping" in pipe
    assert "mapping function M(h)" in pipe and "model-agnostic for CNN and ViT" in pipe
    assert "3 GFLOPs warp + 20 GFLOPs unwarp" in pipe
    assert "19x fewer unwarping FLOPs: 20->1 GFLOPs" in pipe
    assert "K=8" in pipe and "98% overhead reduction" in pipe and "0.5 GFLOPs/image at H*=512" in pipe
    assert "HWarp+ fine-tunes on warped images and nearest-neighbor-like warped masks" in pipe
    assert "20% of initial fine-tuning iterations" in pipe and "baseline <=24 h, HWarp+ <=8 h" in pipe
    ev = d["method"]["evaluation"]
    assert "Cityscapes official train/val" in ev and "KITTI official val" in ev and "A2D2 subset 942 samples" in ev
    assert "Cityscapes detection/panoptic val" in ev and "MMSegmentation" in ev
    assert "FLOPs (G), FPS on NVIDIA A100 and GTX 1080 Ti" in ev

    mr = d["metrics_results"]
    assert "Cityscapes train/val, KITTI val, A2D2 val subset 942 samples" in mr["dataset"]
    assert "no CARLA/B2D" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_cityscapes"]
    assert "SegFormer MiT-B0 None 126/23.6/76.4 -> HWarp(S) 46/35.2/75.0 -> HWarp+(S) 46/35.2/75.4" in t1
    assert "SegFormer MiT-B2 None 717/10.1/81.0 -> HWarp(M) 203/14.2/80.3 -> HWarp+(M) 203/14.2/80.5" in t1
    assert "PSPNet ResNet101 None 2051/12.1/78.7 -> HWarp(L) 1275/18.8/79.0 -> HWarp+(L) 1275/18.8/78.8" in t1
    assert "DeepLabV3 ResNet101 None 2781/11.0/78.8 -> HWarp(L) 1728/17.2/78.8 -> HWarp+(L) 1728/17.2/78.6" in t1
    assert "BiSeNet ResNet18 None 119/93.8/74.4 -> HWarp(L) 74/114.3/73.6 -> HWarp+(L) 74/114.3/73.6" in t1
    assert "up to -71% MiT-B2 (717->203)" in t1 and "up to 29% below structured pruning" in t1
    assert "A100 FPS up to +56% (PSPNet 12.1->18.8)" in t1
    f5 = mr["figure5_sizes"]
    assert "MiT-B1 None 250 GFLOPs vs HWarp+ 119 GFLOPs (-52%)" in f5
    assert "HWarp+ MiT-B3 341 GFLOPs outperforms MiT-B2 None 439 GFLOPs" in f5
    t2 = mr["table2_warping_efficiency"]
    assert "OpenCV 0.0/40/18/76.30" in t2 and "Kornia 0.0/2222/772/76.25" in t2
    assert "HWarp- 45.8/192/188/76.69" in t2 and "HWarp K=8 1.0/2326/1863/76.69" in t2
    assert "HWarp K=1 4.3/1818/1062/70.34" in t2 and "0.5 GFLOPs" in t2
    t4 = mr["table4_gtx1080"]
    assert "speedups x1.40-x2.38 vs None" in t4 and "B0 5.7->13.6 fps, B2 2.4->5.2 fps" in t4
    t5 = mr["table5_mapping"]
    assert "tanh-warp 704x1504 mIoU 74.1" in t5 and "horizon-aligned tanh 74.6" in t5 and "HWarp M(h) 75.0" in t5
    gen = mr["generalization"]
    assert "A2D2 and KITTI" in gen and "Mask R-CNN 460->312; Faster R-CNN 408->260" in gen
    assert "panoptic segmentation H*=768 roughly maintains PQ with ~25% GFLOPs reduction" in gen
    lim = mr["limitations"]
    assert "outdoor scenes, assumes a fixed forward-facing camera and flat-ground assumption" in lim
    assert "sloped roads" in lim and "dynamic horizon estimation" in lim
    assert "no code/weights/data" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public HWarp/HWarp+ code/weights/data repo or project page found" in ca["repo_check"]
    assert "only external MMSegmentation mention" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no Cityscapes/KITTI/A2D2/A100/GTX1080/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "no HWarp code/weights LICENSE" in ln
    assert "Cityscapes non-commercial custom/KITTI CC BY-NC-SA 3.0/A2D2 CC BY-ND 4.0" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public HWarp/HWarp+ code/weights/data repo or LICENSE" in comp["blockers"][0]
    assert "Offline Cityscapes/KITTI/A2D2 camera image semantic segmentation/detection/panoptic preprocessing" in comp["blockers"][1]
    assert "Assumes outdoor fixed forward-facing camera and flat ground" in comp["blockers"][2]
    assert "mIoU slightly lower on several models" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: HWarp/ROI Warping paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.28637v1 (2026-12-17, cs.CV, accepted UrbanState Workshop at WACV 2027, 17 pages/12 figures/5 tables, HTML 5 tables/12 figures, paper arXiv nonexclusive-distrib 1.0; 5 authors TU Braunschweig/Volkswagen AG; no own code/weights/data URL, only external MMSegmentation mention, GitHub searches total_count 0; snapshot 4 metadata files only)")
    print("  method: horizon-aligned ROI input warping M(h) preserving horizon resolution/downsampling low-error rows; HWarp index-mask unwarp (19x fewer FLOPs) + K=8 row-sliced normalized 0/1 matrix warp/unwarp (exact, 98% overhead reduction, 0.5 GFLOPs at H*=512); optional HWarp+ fine-tuning on warped images/nearest-neighbor masks; Cityscapes/KITTI/A2D2")
    print("  results (未实测): Cityscapes val MiT-B0 None 126G/23.6fps/76.4 -> HWarp 46/35.2/75.0 -> HWarp+ 46/35.2/75.4; MiT-B2 717/10.1/81.0 -> 203/14.2/80.3/80.5 (-71% FLOPs); PSPNet 2051/12.1/78.7 -> 1275/18.8/79.0/78.8 (+56% FPS); FLOPs -37% CNNs/up to -71% MiT-B2; detection H*=640 >=32% GFLOPs savings; panoptic H*=768 ~25% FLOPs reduction")
    print("  caveats: only outdoor/fixed forward camera/flat ground, sloped roads may degrade, slight mIoU drops; no code/weights/data; S7/S5 camera segmentation/detection ROI preprocessing watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
