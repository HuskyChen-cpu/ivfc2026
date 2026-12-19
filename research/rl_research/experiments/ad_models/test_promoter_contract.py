#!/usr/bin/env python3
"""CPU-only PROMOTER unsupervised LiDAR registration paper/HTML v1 audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/promoter")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("PROMOTER / Cross-Modal Prior-Guided Training with Visual Foundation Models for Unsupervised LiDAR Point Cloud Registration")
    assert d["title"] == "Cross-Modal Prior-Guided Training with Visual Foundation Models for Unsupervised LiDAR Point Cloud Registration"
    assert d["arxiv"] == "2612.26093"
    ver = d["version"]
    assert "v1" in ver and "2026-12-16" in ver and "cs.CV" in ver
    assert "Accepted to NeurIPS 2026" in ver and "no journal ref" in ver
    assert "HTML 11 tables/9 figures" in ver and "CC BY-NC-ND 4.0" in ver
    assert "no own code/weights/data URL" in ver and "total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Kezheng Xiong", "Shiyun Xu", "Sheng Ao", "Mingming Wang", "Siqi Shen", "Chenglu Wen", "Cheng Wang"]
    aff = " ".join(d["affiliations"])
    assert "Xiamen University" in aff and "Tsinghua University" in aff and "Guangzhou Automobile Group" in aff
    assert "equal contribution" in aff and "Chenglu Wen corresponding" in aff and "xiongkezheng@stu.xmu.edu.cn" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights/data URL" in pp
    assert "we will release code and training details" in pp and "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "CC BY-NC-ND 4.0" in d["license"]["paper"]
    assert "No public code/weights/data repo or LICENSE found" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "FCGF" in deps and "D3Feat" in deps and "Predator" in deps and "DAMv2-S" in deps and "VGGT" in deps
    assert "no PyTorch/VFM/GPU/CUDA/CARLA run" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No public weights/checkpoints/code found" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is False and c["verified"] is False
    assert c["repo"] is None and c["commit"] is None
    rs = c["release_scope"]
    assert "No public code/weights/data repo found" in rs and "will be released" in rs
    assert "total_count 0" in rs and "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = c["cpu_check"]
    assert "Snapshot 4 metadata files only" in cc and "no code available to run" in cc
    assert "no KITTI/nuScenes/PyTorch/VFM/GPU/CUDA/CARLA run" in cc and "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.26093v1" and audit["paper_date"] == "2026-12-16"
    assert audit["paper_tables"] == 11 and audit["paper_figures"] == 9
    assert audit["paper_html_tables"] == 11 and audit["paper_html_figures"] == 9
    assert audit["paper_license"] == "CC BY-NC-ND 4.0 (non-commercial, no derivatives)"
    assert "Accepted to NeurIPS 2026" in audit["paper_comments"]
    assert "NeurIPS 2026" in audit["paper_venue"] and "cs.CV" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "Xiamen University" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public repo found" in audit["repo_status"] and "snapshot 4 metadata files only" in audit["repo_status"]
    assert "No public code/weights/data repo or LICENSE" in audit["repo_license"] and "CC BY-NC-ND 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Paper/HTML v1 audit only (11 tables/9 figures)" in lc
    assert "no KITTI/nuScenes/PyTorch/VFM/GPU/CUDA/CARLA run" in lc
    assert "no caches" in lc and "test_promoter_contract.py passes" in lc
    assert "2612.26093v1" in source and "2612.26093" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "CC BY-NC-ND 4.0" in abstract and "CC BY-NC-ND 4.0" in source

    pipe = d["method"]["pipeline"]
    assert "teacher-student framework" in pipe and "AdaPI (Adaptive Prior Integrator)" in pipe
    assert "mixture of staged experts" in pipe and "visual input embedding" in pipe
    assert "PGL (Perceptual-Geometric Labeler)" in pipe and "Perceptual-Geometric Labeler" in pipe
    assert "MAT (Matchability-Anchored Training)" in pipe and "lambda_R=0.2" in pipe and "lambda_MAT=0.005" in pipe
    assert "I in [1,I_max]" in pipe and "EMA of student (decay 0.4 per epoch)" in pipe
    assert "AdamW lr 1e-5" in pipe and "210 epochs" in pipe and "batch 4 (KITTI) / 6 (nuScenes)" in pipe
    assert "image_2" in pipe and "CAM_FRONT" in pipe
    ev = d["method"]["evaluation"]
    assert "KITTI and nuScenes" in ev and "RR requires RRE<5 deg and RTE<2 m" in ev
    assert "RR@[d1,d2)" in ev and "mean RR (mRR)" in ev and "tIR@1st Epoch" in ev
    assert "registration models" in ev.lower() and "FCGF 8.76M" in ev and "Predator 22.77M" in ev
    assert "dual-view" in ev and "SC2/FastMAC/PointDSC" in ev

    mr = d["metrics_results"]
    assert "KITTI and nuScenes" in mr["dataset"] and "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_main"]
    assert "KITTI unsup PROMOTER 86.5/99.5/97.5/90.6/81.6/63.3" in t1
    assert "INTEGER 84.0/99.5/97.1/89.6/79.6/54.2" in t1 and "EYOC 83.2/99.5/96.6/89.1/78.6/52.3" in t1
    assert "nuScenes unsup PROMOTER 72.0/98.9/88.4/72.5/54.6/45.5" in t1 and "INTEGER 63.2/97.1/86.9/62.9/39.6/29.4" in t1
    assert "KITTI->nuScenes PROMOTER 66.1/99.5/87.6/68.2/40.5/34.5" in t1 and "INTEGER 62.5/97.5/84.6/62.6/37.8/30.2" in t1
    t2 = mr["table2_efficiency"]
    assert "PROMOTER 86.5/63.3/60.6 h" in t2 and "+2.5% mRR, +9.1% RR@[40,50), -20% training time" in t2
    assert "EYOC 83.2 mRR / 52.3 RR@[40,50) / 44.9 h training / ~0.16 s per pair testing" in t2
    t3 = mr["table3_vfm_scaling"]
    assert "DAMv2-S 24.8M 86.5 mRR / 63.3 RR@[40,50)" in t3 and "VGGT 0.94B 87.5/67.3" in t3
    assert "DINOv2-B* 86.1M 86.2/62.8" in t3 and "EfficientNet-B7* 66.0M failed to converge" in t3
    t4 = mr["table4_registration_adaptability"]
    assert "Predator 22.77M 84.3/55.8" in t4 and "EYOC Predator 61.1/31.2" in t4 and "INTEGER Predator 61.6/32.7" in t4
    t5 = mr["table5_ablation"]
    assert "full PROMOTER 82.8/86.5/63.3/1.03/0.56" in t5 and "w/o PGL 79.5/84.9/59.8/1.12/0.58" in t5
    t6 = mr["table6_fov"]
    assert "both cameras 16.52%" in t6 and "0.49%" in t6
    assert "FCGF 8.76M" in mr["table7_models"] and "Predator 22.77M" in mr["table7_models"]
    assert "SC2 82.8 tIR@1st / 0.63 s" in mr["table8_pgl_sc"]
    assert "D3Feat 76.9/51.4" in mr["table9_nuscenes_models"]
    assert "nuScenes single view 72.0/45.5 -> dual view 77.1/59.5" in mr["table10_dualview"]
    assert "PROMOTER 66.1/99.5/87.6/68.2/40.5/34.5" in mr["table11_transfer"]
    lim = mr["limitations"]
    assert "performance gap remains" in lim and "Predator" in lim
    assert "temporal consistency" in lim and "will be released" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public code/weights/data repo found" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files" in ca["contents"] and "no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "11 tables/9 figures" in tr and "no code available to execute" in tr
    assert "no KITTI/nuScenes/PyTorch/VFM/GPU/CUDA/CARLA run" in tr and "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper CC BY-NC-ND 4.0" in ln and "no code/weights/data repo or LICENSE" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Unsupervised outdoor LiDAR point-cloud registration research" in comp["blockers"][0]
    assert "Requires KITTI/nuScenes LiDAR+camera data" in comp["blockers"][1]
    assert "CC BY-NC-ND 4.0" in comp["blockers"][2]
    assert "Predator gap" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: PROMOTER unsupervised LiDAR registration paper/HTML v1 audit contract check (CPU only).")
    print("  arXiv 2612.26093v1 (2026-12-16, NeurIPS 2026 accepted, cs.CV, HTML 11 tables/9 figures (Tables 1-11; Figures 1-9), paper CC BY-NC-ND 4.0; Kezheng Xiong/Shiyun Xu/Sheng Ao/Mingming Wang/Siqi Shen/Chenglu Wen/Cheng Wang, Xiamen University/Tsinghua/GAC; no public code/weights/data repo or LICENSE; paper promises code/training details; GitHub searches 0; snapshot 4 metadata files only)")
    print("  method: teacher-student unsupervised outdoor LiDAR registration; train-only AdaPI adaptive prior integrator (visual input embedding + staged experts routing) discarded at inference; PGL perceptual-geometric labeler using VFM external validation for pseudo-labels; MAT matchability-anchored student training; EMA teacher after warm-up; progressive frame interval I; AdaPI AdamW lr 1e-5/wd 1e-3/warm-up 5/cosine/grad clip 2.0; 210 epochs; batch 4 KITTI/6 nuScenes; single forward camera default")
    print("  results (未实测): Table 1 KITTI unsupervised PROMOTER 86.5 mRR/63.3 RR@[40,50) vs INTEGER 84.0/54.2, EYOC 83.2/52.3; nuScenes 72.0/45.5 vs INTEGER 63.2/29.4; KITTI->nuScenes 66.1/34.5 vs INTEGER 62.5/30.2; Table 2 training 60.6 h vs INTEGER 76.0 h (-20%), +2.5% mRR/+9.1% RR@[40,50); Table 3 VFM scaling DAMv2-S 86.5 -> DAMv2-B 87.2 -> VGGT 87.5 mRR; Table 4 Predator 84.3/55.8 vs EYOC 61.1/31.2/INTEGER 61.6/32.7; Table 5 full 86.5/63.3 vs w/o PGL 84.9/59.8/w/o routing 84.5/58.8/w/o MAT 83.9/58.3; Table 9 nuScenes D3Feat 76.9/51.4; Table 10 dual-view nuScenes 72.0->77.1 mRR; Table 11 transfer vs supervised FCGF 60.1/PROMOTER 66.1")
    print("  caveats: paper CC BY-NC-ND 4.0 (non-commercial, no derivatives); no code/weights/data; Predator gap/residual pseudo-label noise; single-camera default; VFM dependence; no KITTI/nuScenes/GPU run; S7/S5 LiDAR registration/VFM priors/pseudo-label quality watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
