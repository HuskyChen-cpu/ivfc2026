#!/usr/bin/env python3
"""CPU-only RigiTree paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/rigitree")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("RigiTree / Pose-Free 4D Reconstruction of Dynamic Urban Scenes from a Moving Camera Rig")
    assert d["title"] == "RigiTree: Pose-Free 4D Reconstruction of Dynamic Urban Scenes from a Moving Camera Rig"
    assert d["arxiv"] == "2612.27727"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.CV" in ver and "cs.GR" in ver
    assert "15 pages, 7 figures, 11 tables, including supplementary material" in ver
    assert "no journal ref" in ver and "HTML 11 tables/7 figures" in ver
    assert "arXiv nonexclusive-distrib 1.0" in ver and "github.com/Irautak/Panoramic_rec4D" in ver
    assert "HTTP 404" in ver and "GitHub exact-title searches total_count 0" in ver
    assert "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Vladislav Lomtev", "Denys Nartsev", "Marc Pollefeys", "Xi Wang"]
    aff = " ".join(d["affiliations"])
    assert "ETH Zurich" in aff and "University of Ulm" in aff and "Microsoft Research" in aff
    assert "TUM & MCML" in aff and "does not print emails" in aff
    pp = d["project_page"]
    assert "Code is available at https://github.com/Irautak/Panoramic_rec4D" in pp
    assert "HTTP 404" in pp and "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "Panoramic_rec4D" in lic and "HTTP 404" in lic and "CARLA" in lic
    deps = d["license"]["deps"]
    assert "No code/weights/data downloaded" in deps and "COLMAP/GLOMAP" in deps
    assert "no local GPU/CUDA/CARLA/Argoverse2/ReplayDrive run" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No accessible RigiTree code/weights/ReplayDrive dataset found" in w and "404" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert "Panoramic_rec4D" in d["code"]["repo"] and "HTTP 404" in d["code"]["repo"]
    assert d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "HTTP 404" in rs and "total_count 0" in rs and "snapshot 4 metadata files only" in rs
    assert "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "declared code repo 404" in cc
    assert "no CARLA/ReplayDrive/Argoverse2/COLMAP/GPU/CUDA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.27727v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 11 and audit["paper_figures"] == 7
    assert audit["paper_html_tables"] == 11 and audit["paper_html_figures"] == 7
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "15 pages, 7 figures, 11 tables" in audit["paper_comments"]
    assert "cs.CV" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "ETH Zurich" in " ".join(audit["affiliations"])
    assert "HTTP 404" in audit["project_page"]
    assert audit["repo_link"] == "https://github.com/Irautak/Panoramic_rec4D" and audit["repo_verified"] is False
    assert audit["commit"] is None
    assert "HTTP 404" in audit["repo_status"] and "total_count 0" in audit["repo_status"]
    assert "snapshot 4 metadata files only" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "declared code repo 404" in lc
    assert "no caches" in lc and "test_rigitree_contract.py passes" in lc
    assert "2612.27727v1" in source and "2612.27727" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "explicit 4D Gaussians" in pipe and "calibrated moving camera rig" in pipe
    assert "rig-aware structure-from-motion" in pipe
    assert "training-free cross-camera association" in pipe
    assert "ego-motion-compensated scene-flow test" in pipe
    assert "seeding mask" in pipe and "fit mask" in pipe
    ev = d["method"]["evaluation"]
    assert "ReplayDrive" in ev and "5 sequences of 200 frames" in ev and "199 vehicle actors" in ev
    assert "775 training/25 test views" in ev and "1.2 m" in ev
    assert "Argoverse 2" in ev and "ten sequences selected by NeuRAD" in ev
    assert "OmniRe" in ev and "Street Gaussians" in ev and "Metric3D v2" in ev

    mr = d["metrics_results"]
    assert "ReplayDrive (CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_replaydrive"]
    assert "Ours 21.35/0.831/25.83/18.68" in t1 and "OmniRe 20.83/0.781/24.51/17.27" in t1
    assert "Ours 21.90/0.856/26.83/19.85" in t1
    t2 = mr["table2_offpath"]
    assert "Ours 21.90/19.85, 20.59/17.31" in t2 and "OmniRe 21.59/18.11, 20.43/16.97" in t2
    t3 = mr["table3_argoverse"]
    assert "Ours 26.77/20.68, 18.51/16.58" in t3 and "OmniRe 25.62/21.09, 18.77/17.40" in t3
    t4 = mr["table4_poses"]
    assert "full rig 2.11/0.055" in t4 and "5.19/0.156" in t4 and "DROID-SLAM 36.88/0.556" in t4
    t5 = mr["table5_moving"]
    assert "10.9->38.7" in t5 and "25.2->82.2" in t5
    lim = mr["limitations"]
    assert "360-degree setting tested only in simulation" in lim
    assert "optimisation-based" in lim and "declared repo 404" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "HTTP 404" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "declared code repo 404" in tr
    assert "no CARLA/ReplayDrive/Argoverse2/COLMAP/Metric3D/GPU/CUDA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "HTTP 404" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Panoramic_rec4D" in comp["blockers"][0] and "HTTP 404" in comp["blockers"][0]
    assert "4D Gaussian reconstruction on ReplayDrive" in comp["blockers"][1]
    assert "Requires CARLA/ReplayDrive or Argoverse 2" in comp["blockers"][2]
    assert "360-degree setting simulation-only" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: RigiTree paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.27727v1 (2026-12-17, cs.CV+cs.GR, comments 15 pages/7 figures/11 tables incl supplementary, HTML 11 tables/7 figures, paper arXiv nonexclusive-distrib 1.0; 4 authors ETH Zurich/Ulm/Microsoft Research/TUM; declared code repo 404, GitHub searches total_count 0; snapshot 4 metadata files only)")
    print("  method: pose-free 4D Gaussians from moving camera rig images; rig-aware SfM shared body pose + cross-camera track association + ego-motion-compensated scene-flow moving-traffic masks; ReplayDrive CARLA benchmark (5 seq x200 frames, 2 towns, 199 actors, off-path 1.2m) + Argoverse 2")
    print("  results (未实测): ReplayDrive matched PSNR 21.35/Valid 25.83/Dyn 18.68 vs OmniRe 20.83/24.51/17.27; native 21.90/26.83/19.85; off-path 20.59/17.31; Argoverse2 held-out frames 26.77/20.68 vs 25.62/21.09; pose 2.11cm/0.055deg vs monocular 29.72cm; moving fit-mask IoU 25.2->82.2")
    print("  caveats: 360-degree simulation-only, optimisation memory scales with frames, real panoramic capture untested; declared code repo 404; no code/weights/data; S7/S5 rig-aware 4D reconstruction/ReplayDrive watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
