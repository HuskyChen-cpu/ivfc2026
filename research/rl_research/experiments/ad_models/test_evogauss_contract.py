#!/usr/bin/env python3
"""CPU-only EvoGauss paper/HTML v1/GitHub code snapshot contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/evogauss")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("EvoGauss (A Multimodal Structured Gaussian Evolution World Model")
    assert d["title"] == "EvoGauss: A Multimodal Structured Gaussian Evolution World Model For Occupancy Forecasting and Planning"
    assert d["arxiv"] == "2612.00716"
    ver = d["version"]
    assert "v1" in ver and "2026-12-01" in ver and "cs.CV" in ver
    assert "Under review in a computer vision conference" in ver and "HTML 20 tables/20 figures" in ver
    assert "Tables 1-4 + S1-S16; Figures 1-5 + S1-S15" in ver and "paper CC BY 4.0" in ver
    assert "PDF not downloaded" in ver and "no LICENSE/API license None" in ver
    assert d["authors"] == ["Kanglin Ning", "Xingtao Wang", "Wenrui Li", "Kaiyuan Dong", "Yu Gong", "Xiaopeng Fan"]
    aff = " ".join(d["affiliations"])
    assert "Harbin Institute of Technology" in aff and "corresponding author" in aff and "prints no email" in aff
    pp = d["project_page"]
    assert "No separate project page" in pp and "https://github.com/EmiyaNing/EvoGauss" in pp and "no weights download" in pp
    assert "CC BY 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "NO LICENSE file in repo (GitHub API license None)" in lic and "GaussianFormer/SparseWorld/SAGFormer" in lic
    deps = d["license"]["deps"]
    assert "requirements.txt 15 pinned package entries" in deps and "torch==2.0.0+cu118" in deps and "spconv-cu118==2.3.6" in deps
    assert "Python 3.8.20/PyTorch 2.0.0+cu118/CUDA 11.8/cuDNN 8.7" in deps
    assert "18 native CUDA/C++ files not built/run" in deps and "no weights/data downloaded" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No weights/checkpoints in repo tree" in w and "img_voxel_react_occ3d_fast_v5_lidar10f_img4f.pth" in w
    assert "f2cf67421965a5276e47c56a48b318cc6094ac0542ceae410ef86135cbe511d7" in w and "not downloaded" in w
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/EmiyaNing/EvoGauss"
    assert d["code"]["commit"] == "9e70fb995ddfc98c247df720e27803fd87375432"
    rs = d["code"]["release_scope"]
    assert "EmiyaNing/EvoGauss main commit 9e70fb995ddfc98c247df720e27803fd87375432" in rs
    assert "7 commits; 0 releases/0 tags" in rs and "NO LICENSE file / API license None" in rs
    assert "code/ 103 files/626,728B" in rs and "80 Python/12,099 lines" in rs
    assert "18 native CUDA/C++ = 8 .cu + 7 .h + 3 .cpp" in rs and "excluded 21 media/docs files/52,694,223B" in rs
    cc = d["code"]["cpu_check"]
    assert "80/80 Python AST OK" in cc and "2/2 shell bash -n OK" in cc and "15 pinned requirements" in cc
    assert "18 native CUDA/C++ files not compiled/run" in cc and "config runpy smoke PASS" in cc
    assert "no GPU/data/weights run" in cc and "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.00716v1" and audit["paper_date"] == "2026-12-01"
    assert audit["paper_tables"] == 20 and audit["paper_figures"] == 20
    assert audit["paper_html_tables"] == 20 and audit["paper_html_figures"] == 20
    assert audit["paper_license"] == "CC BY 4.0"
    assert "Under review in a computer vision conference" in audit["paper_comments"]
    assert audit["authors"] == d["authors"] and "Harbin Institute of Technology" in " ".join(audit["affiliations"])
    assert audit["repo_link"] == "https://github.com/EmiyaNing/EvoGauss" and audit["repo_verified"] is True
    assert audit["commit"] == "9e70fb995ddfc98c247df720e27803fd87375432"
    assert "No LICENSE file / GitHub API license None" in audit["repo_license"] and "paper CC BY 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "80/80 Python AST" in lc and "config runpy smoke PASS" in lc and "103 code files/626,728B" in lc
    assert "test_evogauss_contract.py passes" in lc
    assert "2612.00716v1" in source and "2612.00716" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "A version with pages and revision pages" in commits and "A init version" in commits and "7 total" in commits
    assert "no license" in commits.lower() and "f2cf67421965a5276e47c56a48b318cc6094ac0542ceae410ef86135cbe511d7" in commits
    assert "curated code snapshot: 103 files, 626728 bytes; 80 Python/12099 lines; 18 native CUDA/C++ (8 .cu, 7 .h, 3 .cpp); 2 shell" in cpu
    assert "AST parse: 80/80 OK" in cpu and "bash -n: 2/2 OK" in cpu and "requirements: 15 pinned package entries" in cpu
    assert "config CPU smoke (runpy configs/EvoGauss.py)" in cpu and "PASS" in cpu
    assert "no LICENSE file / GitHub API license None" in cpu and "no __pycache__/.pyc/.pytest_cache" in cpu

    pipe = d["method"]["pipeline"]
    assert "4D semantic occupancy forecasting and open-loop ego planning" in pipe
    assert "SAGFormer" in pipe and "17-d semantic contributions" in pipe and "s_i^0" in pipe
    assert "six surround-view cameras x 4 frames at 704x256" in pipe and "LiDAR current + 9 history scans" in pipe
    assert "Gaussian count, covariances and opacities stay fixed" in pipe
    assert "geometric refinement r_i^k" in pipe and "Occ3D classes 2-10" in pipe and "ego query reads Gaussian features through cross-attention" in pipe
    assert "Training-only local consistency" in pipe and "dbar_ij^0=sg(||mu_i^0-mu_j^0||_2)" in pipe and "Huber penalty" in pipe
    assert "4 GPUs, default 24 epochs" in pipe and "19,730 training origins" in pipe and "4,219 validation origins" in pipe
    ev = d["method"]["evaluation"]
    assert "Occ3D-nuScenes" in ev and "official camera mask (CM=Y)" in ev and "unmasked (CM=N)" in ev
    assert "mean-waypoint L2" in ev and "over 150 source states" in ev and "one RTX 4090" in ev

    mr = d["metrics_results"]
    assert "Occ3D-nuScenes" in mr["dataset"] and "4,219 validation origins" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_occupancy"]
    assert "avg 33.54%" in t1 and "avg 57.38%" in t1 and "FPS 9.21" in t1
    assert "SparseWorld-TC-Large* (Camera, CM=Y) 32.76/29.62/27.28 -> 29.89 mIoU, 55.28/53.56/51.71 -> 53.52 IoU, 2.08 FPS" in t1
    assert "Unmasked CM=N EvoGauss 28.45/25.27/22.74 -> 25.49 mIoU, 46.49/43.04/39.72 -> 43.08 IoU" in t1
    assert "3.65 mIoU and 3.86 IoU" in t1
    t2 = mr["table2_planning"]
    assert "0.17/0.20/0.24 -> 0.21 m" in t2 and "0.06/0.13/0.24 -> 0.14%" in t2
    assert "SparseWorld+ 0.27 m/0.29%" in t2 and "GEM+ 0.27/0.16%" in t2 and "UniAD 1.03/0.31%" in t2
    t3 = mr["table3_branch_ablation"]
    assert "full 28.94/25.63/22.92" in t3 and "none 27.38/24.27/21.72" in t3
    assert "removing reg/vel/cls drops 0.71/1.62/0.65 points" in t3 and "vel-cls interaction +1.09" in t3
    t4 = mr["table4_local_consistency"]
    assert "future avg 25.7300->26.4105 (+0.6805 points)" in t4
    assert "0 s 33.86->34.31" in t4 and "0.5 s 29.72->30.74" in t4 and "3 s 22.31->22.82" in t4
    assert "0.205362->0.205628 m (+0.000266 m)" in t4 and "no planning improvement" in t4
    eff = mr["efficiency"]
    assert "9.21 FPS on one RTX 4090" in eff and "30.089M perception" in eff and "0.437M world-decoder" in eff
    assert "4357 MB" in eff and "24 epochs" in eff
    lim = mr["limitations"]
    assert "does not directly preserve rendered semantic occupancy" in lim
    assert "~19-22% of GT voxels per static class enter from outside" in lim and "GT-to-free 93-96%" in lim
    assert "no CARLA closed-loop/real-world" in lim and "no LICENSE file (API None)" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "Verified paper-linked GitHub repo EmiyaNing/EvoGauss" in ca["repo_check"]
    assert "NO LICENSE file / GitHub API license None" in ca["repo_check"]
    assert "code/ 103 files/626,728B" in ca["contents"] and "excluded 21 media/docs files/52,694,223B" in ca["contents"]
    assert "no LICENSE/weights/data/PDF" in ca["contents"]
    assert "80/80 Python AST OK" in ca["tests_runtime"] and "config runpy smoke PASS" in ca["tests_runtime"]
    assert "no __pycache__/.pyc/.pytest_cache" in ca["tests_runtime"]
    assert "Paper CC BY 4.0; repo NO LICENSE file / API None" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "NO LICENSE file (GitHub API None)" in comp["blockers"][0]
    assert "Python 3.8.20/PyTorch 2.0+cu118/CUDA 11.8" in comp["blockers"][1] and "18 native CUDA/C++ extensions" in comp["blockers"][1]
    assert "Only Occ3D-nuScenes 4D occupancy forecasting + open-loop planning" in comp["blockers"][2]
    assert "no CARLA0.9.15/0.9.16/B2D/fixed-rig6V+5radar/S5/LEAD" in comp["blockers"][2]
    assert "local consistency does not improve planning L2" in comp["blockers"][3] and "all results 未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"] and "SafeDriveVLA fallback" in comp["s7_role"]
    assert "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code = REPO / "code"
    code_files = sorted(p for p in code.rglob("*") if p.is_file())
    assert len(code_files) == 103 and sum(p.stat().st_size for p in code_files) == 626728
    assert not (code / "LICENSE").exists() and not (code / "assets").exists() and not (code / "docs").exists()
    assert (code / "configs" / "EvoGauss.py").exists() and (code / "build_extensions.sh").exists()
    assert len([p for p in code_files if p.suffix == ".py"]) == 80
    assert len([p for p in code_files if p.suffix in (".cu", ".h", ".cpp")]) == 18
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: EvoGauss paper/HTML v1/GitHub code snapshot contract check (CPU only).")
    print("  arXiv 2612.00716v1 (2026-12-01, cs.CV, comments Under review in a computer vision conference, no journal ref, HTML 20 tables/20 figures, PDF not downloaded, paper CC BY 4.0; 6 authors Harbin Institute of Technology; paper links GitHub https://github.com/EmiyaNing/EvoGauss)")
    print("  repo EmiyaNing/EvoGauss main commit 9e70fb995ddfc98c247df720e27803fd87375432 (2026-12-02T06:28:01Z; 7 commits; 0 releases; created 2026-11-19; pushed 2026-12-02; API 38,859KB; 12 stars/0 forks; NO LICENSE/API None); curated snapshot root 6 + code/ 103 files/626,728B (80 Python/12,099 lines; 18 native CUDA/C++ 8 .cu/7 .h/3 .cpp; 2 shell; 2 MD; requirements 1,369B); full checkout 124 files/53,320,951B (excluded 21 media/docs 52,694,223B)")
    print("  method/paper (未实测): SAGFormer camera-LiDAR semantic Gaussians + encoder features initialize 4D occupancy world model; 6 cameras x 4 frames 704x256 + current+9 LiDAR history; fixed count/covariances/opacities; recurrent reg/vel/cls branches + ego cross-attention GRU/waypoints; training-only reliable-neighborhood pairwise-distance consistency (Huber, d_min, stop-gradient, class balancing); 6 future steps@0.5s; grid 0.4m/pc_range [-40,-40,-1,40,40,5.4]; 4 GPUs 24 epochs; matched continuation 19,730 origins; 4,219 val origins")
    print("  results (paper HTML v1, 未实测): Occ3D-nuScenes camera-mask EvoGauss mIoU 37.91/33.25/29.47 -> 33.54%, geometric IoU 62.72/57.30/52.11 -> 57.38%, 9.21 FPS (RTX4090) vs SparseWorld-TC-Large* 29.89/53.52 (+3.65/+3.86); unmasked 25.49/43.08; planning L2 0.17/0.20/0.24 -> 0.21m, collision 0.06/0.13/0.24 -> 0.14%; consistency mIoU 25.7300->26.4105 (+0.6805) but planning L2 0.205362->0.205628 (+0.000266m); 30.089M perception+0.437M world params, peak 4357 MB")
    print("  CPU/dispatch: 80/80 Python AST; 2/2 bash -n; 15 pinned requirements; config runpy smoke PASS; 18 native CUDA/C++ files not built; local missing torch/mmcv/mmdet3d/spconv/timm/pyquaternion/tensorboard/ninja; no GPU/data/weights run; no caches; test_evogauss_contract.py passes")
    print("  caveats: repo no LICENSE; CUDA 11.8/PyTorch 2.0/mmcv/mmdet3d/spconv/native extensions/4 GPUs; weights/data not downloaded; fixed Gaussian support cannot add regions outside source volume (3s static ~19-22% GT voxels outside, GT-to-free 93-96%), static gains limited, planning L2 not improved; Occ3D-nuScenes only, no CARLA/fixed-rig6V/S5/LEAD; S7/S5 camera-LiDAR 4D occupancy/open-loop planning watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
