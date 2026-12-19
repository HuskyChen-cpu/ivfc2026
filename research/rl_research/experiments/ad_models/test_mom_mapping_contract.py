#!/usr/bin/env python3
"""CPU-only MoM metric world mapping paper/HTML v1/project-page audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/mom_mapping")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("MoM: Metric World Mapping on Maps")
    assert d["title"] == "MoM: Metric World Mapping on Maps"
    assert d["arxiv"] == "2612.28885"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.CV primary + cs.RO" in ver
    assert "Project page: this https URL" in ver and "no journal ref" in ver
    assert "HTML 12 tables/9 figures" in ver and "arXiv nonexclusive-distrib 1.0" in ver
    assert "nianticspatial.github.io/mom HTTP 200" in ver and "no own code/weights/data URL" in ver
    assert "total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Hengyi Wang", "Leonard Bruns", "Axel Barroso-Laguna", "Alan Savio Paul", "Shuai Chen", "Tommaso Cavallari", "Victor Adrian Prisacariu", "Eric Brachmann"]
    aff = " ".join(d["affiliations"])
    assert "University College London" in aff and "Niantic Spatial" in aff and "University of Oxford" in aff
    assert "no individual author emails" in aff
    pp = d["project_page"]
    assert "https://nianticspatial.github.io/mom HTTP 200" in pp and "no code/weights/data link" in pp
    assert "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "No public code/weights/data repo or LICENSE found" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "CARLA 0.9.15" in deps and "Mapillary" in deps and "KITTI/LaMAria/Oxford" in deps
    assert "single H100 10-14 FPS" in deps and "no GPU/CUDA/CARLA run" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No public weights/checkpoints/code found" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is False and c["verified"] is False
    assert c["repo"] is None and c["commit"] is None
    rs = c["release_scope"]
    assert "No public code/weights/data repo found" in rs and "total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = c["cpu_check"]
    assert "Snapshot 4 metadata files only" in cc and "no code available to run" in cc
    assert "no KITTI/LaMAria/Oxford/Mapillary/CARLA/PyTorch/GPU/CUDA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28885v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 12 and audit["paper_figures"] == 9
    assert audit["paper_html_tables"] == 12 and audit["paper_html_figures"] == 9
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Project page: this https URL" in audit["paper_comments"]
    assert "cs.CV primary + cs.RO" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "University College London" in " ".join(audit["affiliations"])
    assert "https://nianticspatial.github.io/mom HTTP 200" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public repo found" in audit["repo_status"] and "snapshot 4 metadata files only" in audit["repo_status"]
    assert "No public code/weights/data repo or LICENSE" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Paper/HTML v1/project page audit only (12 tables/9 figures; project page HTTP 200)" in lc
    assert "no KITTI/LaMAria/Oxford/Mapillary/CARLA/PyTorch/GPU/CUDA run" in lc
    assert "no caches" in lc and "test_mom_mapping_contract.py passes" in lc
    assert "2612.28885v1" in source and "2612.28885" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "DINOv3" in pipe and "frame-wise cross-attention" in pipe and "zero-initialized" in pipe
    assert "gravity direction" in pipe and "log metric scale" in pipe and "map localization probability volume" in pipe
    assert "neural map matching head" in pipe and "pseudo-ground-truth pipeline" in pipe
    assert "Mapillary MPSD/MGL" in pipe and "CARLA 0.9.15" in pipe and "3,000 scenes/150k frames" in pipe
    assert "submap-based pose graph optimization" in pipe and "max-mixture" in pipe and "null hypothesis" in pipe
    assert "stereo" in pipe and "IMU" in pipe and "GPS" in pipe
    ev = d["method"]["evaluation"]
    assert "KITTI" in ev and "LaMAria" in ev and "Oxford Day and Night" in ev
    assert "Window-AUC at 100 m/200 m/500 m/1 km/Full" in ev and "AutoCompass" in ev
    assert "Runtime on one H100" in ev
    en = d["method"]["evaluation_note"]
    assert "CARLA 0.9.15 is used only to render synthetic training sequences" in en and "not CARLA closed-loop" in en

    mr = d["metrics_results"]
    assert "KITTI + LaMAria + Oxford Day and Night + synthetic CARLA 0.9.15 training data" in mr["dataset"]
    assert "no CARLA closed-loop evaluation" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_kitti"]
    assert "Ours mono no LC Avg 4.32 (Sim3)" in t1 and "AMB3R-SLAM 13.11" in t1 and "VidMap 31.22" in t1
    assert "Ours + LC Avg 3.32 (SE3 7.62)" in t1 and "stereo + LC Avg 1.59 (SE3 1.71)" in t1
    t2 = mr["table2_lamaria"]
    assert "Ours 88.1/91.1/94.8/96.5/97.2, ATE 2.07/2.08" in t2
    assert "Ours stereo+GPS+IMU 91.1/93.4/96.2/97.6/98.1, 1.43/1.44" in t2
    assert "VidMap 84.2/78.1/67.3/58.8/54.2 ATE 44.13" in t2
    t3 = mr["table3_oxford"]
    assert "avg 0.89/1.03" in t3 and "avg 1.14/1.47" in t3 and "VidMap day avg 1.44, night 3.59" in t3
    t4 = mr["table4_depth"]
    assert "Ours 7.35/45.1/82.9/92.8 and 8.21/36.6/77.7/92.3" in t4
    assert "VGGT-Omega 11.07/11.1/61.4/91.2" in t4 and "DA3 16.44/2.1/26.0/78.2" in t4
    t5 = mr["table5_georef"]
    assert "KITTI Ours 10.75; position 33.4/84.8/92.2; yaw 83.6/98.3/98.5" in t5
    assert "AutoCompass+VGGT-Omega 184.80" in t5 and "LaMAria Ours 1.63" in t5
    t6 = mr["table6_train_ablation"]
    assert "Raw GT 30.1/37.0, 42.7/44.5, 52.1/48.2" in t6
    assert "Ours pseudo-GT 38.4/40.2, 52.7/48.8, 65.0/55.6" in t6
    t7 = mr["table7_map_ablation"]
    assert "Ours 88.1/91.1/94.8/96.5/97.2, 2.07/2.08" in t7
    assert "w/o E_map 85.8/83.8/78.5/73.2/70.1, 22.19/37.57" in t7
    assert "w/o scale head 47.5/39.7/38.3/37.8/33.8, 80.04/146.35" in t7
    assert "w/o max-mixture 79.4/77.9/81.3/83.8/83.6, 19.51/20.48" in t7
    assert "10-14 FPS" in mr["runtime"] and "18 GB" in mr["runtime"]
    lim = mr["limitations"]
    assert "featureless roads" in lim and "vertical drift without loop closure" in lim
    assert "CARLA 0.9.15 only synthetic training data" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public code/weights/data repo found" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files" in ca["contents"] and "no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "12 tables/9 figures" in tr and "project page HTTP 200" in tr and "no code available to execute" in tr
    assert "no KITTI/LaMAria/Oxford/Mapillary/CARLA/PyTorch/GPU/CUDA run" in tr and "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper arXiv nonexclusive-distrib 1.0" in ln and "no code/weights/data repo or LICENSE" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Monocular/visual online SLAM and metric mapping research" in comp["blockers"][0]
    assert "Requires large-scale geo-referenced Mapillary/CARLA synthetic training data" in comp["blockers"][1]
    assert "CARLA 0.9.15 used only for synthetic training data generation" in comp["blockers"][2]
    assert "Vertical drift without loop closure" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: MoM metric world mapping paper/HTML v1/project-page audit contract check (CPU only).")
    print("  arXiv 2612.28885v1 (2026-12-17, cs.CV+cs.RO, comments Project page, HTML 12 tables/9 figures (Tables 1-12; Figures 1-9), paper arXiv nonexclusive-distrib 1.0; Hengyi Wang/Leonard Bruns/Axel Barroso-Laguna/Alan Savio Paul/Shuai Chen/Tommaso Cavallari/Victor Adrian Prisacariu/Eric Brachmann, UCL/Niantic Spatial/University of Oxford; project page HTTP 200 no code link; GitHub searches 0; snapshot 4 metadata files only)")
    print("  method: 2D street-map-grounded monocular online localization/dense 3D reconstruction; frozen multi-view transformer + DINOv3 map tokenizer + frame-wise cross-attention (zero-init linear); gravity/log-metric-scale MLP heads; map decoder alternating attention+DPT head per-pixel position and per-patch/yaw logits; neural map matching head fused at inference; pseudo-GT fuses map matching+SfM to correct GPS; Mapillary MPSD/MGL/Metropolis + CARLA 0.9.15 synthetic (Town01-05/Town10HD, 3,000 scenes/150k frames); submap pose graph with max-mixture/null hypothesis; stereo/IMU/GPS extensions")
    print("  results (未实测): Table 1 KITTI ATE Avg 4.32 m mono no LC vs AMB3R-SLAM 13.11/VidMap 31.22; Ours+LC 3.32; stereo+LC 1.59; Table 2 LaMAria Window-AUC 100m/200m/500m/1km/Full 88.1/91.1/94.8/96.5/97.2, ATE 2.07/2.08; stereo+GPS+IMU 91.1/93.4/96.2/97.6/98.1, ATE 1.43/1.44; Table 3 Oxford Day/Night avg ATE 0.89/1.03 and 1.14/1.47; Table 4 KITTI metric depth delta1.03 45.1 point/36.6 absolute vs VGGT-Omega 11.1/16.1; Table 5 geo-referencing KITTI 2D ATE 10.75 vs AC+VGGT 184.80; Table 6 pseudo-GT map localization R@1m 38.4 vs raw GT 30.1; Table 7 Ours ATE 2.07/2.08 vs w/o E_map 22.19/37.57, w/o scale head 80.04/146.35, w/o max-mixture 19.51/20.48; single H100 10-14 FPS, 18 GB peak")
    print("  caveats: no public code/weights/data; CARLA 0.9.15 only synthetic training data (no closed-loop eval); featureless roads/vertical drift without LC/map ambiguity; no CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD; no GPU/dataset/CARLA run; S7/S5 map-prior localization/mapping watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
