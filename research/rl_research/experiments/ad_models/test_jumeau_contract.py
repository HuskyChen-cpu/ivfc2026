#!/usr/bin/env python3
"""CPU-only JUMEAU paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/jumeau")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("JUMEAU / Joint Diffusion for Map-Ego Alignment in Urban Scene Generation")
    assert d["title"] == "JUMEAU: Joint Diffusion for Map-Ego Alignment in Urban Scene Generation"
    assert d["arxiv"] == "2612.29057"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.CV" in ver
    assert "no comments" in ver and "no journal ref" in ver
    assert "HTML 10 tables/11 figures" in ver and "Tables 1-10; Figures 1-11" in ver
    assert "paper CC BY-NC-SA 4.0" in ver and "GitHub exact-title/phrase searches total_count 0" in ver
    assert "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Thang-Anh-Quan Nguyen", "Fusang Wang", "Nathan Piasco", "Luis Roldão", "Moussab Bennehar", "Dzmitry Tsishkou", "Laurent Caraffa", "Fabien Moutarde", "Jean-Philippe Tarel", "Roland Brémond"]
    aff = " ".join(d["affiliations"])
    assert "Noah's Ark, Huawei Paris Research Center" in aff and "Gustave Eiffel University" in aff
    assert "Mines Paris - PSL" in aff and "HTML does not print emails" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights/data URL" in pp and "DriveDreamer2 and X-Scene" in pp
    assert "no own code release statement found" in pp and "total_count 0" in pp
    assert "snapshot 4 metadata files only" in pp
    assert "CC BY-NC-SA 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public JUMEAU code/weights/data repo or LICENSE found" in lic
    assert "nuPlan/nuScenes/Waymo" in lic and "Wan 2.1" in lic
    deps = d["license"]["deps"]
    assert "No JUMEAU code/requirements/weights released" in deps
    assert "4xH200" in deps and "local host lacks GPU/CUDA/nuPlan/nuScenes/Waymo/Wan" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public JUMEAU weights/checkpoints or code found" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public JUMEAU code/weights/data repo found" in rs
    assert "DriveDreamer2 and X-Scene" in rs and "total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code available to run" in cc
    assert "no nuPlan/nuScenes/Waymo/Wan 2.1/H200/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.29057v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 10 and audit["paper_figures"] == 11
    assert audit["paper_html_tables"] == 10 and audit["paper_html_figures"] == 11
    assert audit["paper_license"] == "CC BY-NC-SA 4.0"
    assert "No comments" in audit["paper_comments"]
    assert "cs.CV" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "Huawei" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public JUMEAU code/weights/data repo or project page found" in audit["repo_status"]
    assert "DriveDreamer2 and X-Scene" in audit["repo_status"] and "total_count 0" in audit["repo_status"]
    assert "snapshot 4 metadata files only" in audit["repo_status"]
    assert "CC BY-NC-SA 4.0" in audit["repo_license"] and "Wan 2.1" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no caches" in lc and "test_jumeau_contract.py passes" in lc
    assert "2612.29057v1" in source and "2612.29057" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "jointly generates BEV map layouts" in pipe and "C_M=24 channels" in pipe
    assert "64m x 64m BEV map at 256x256" in pipe and "0.25 m/px" in pipe
    assert "Wan 2.1 VAE adapted to 24-channel input/output" in pipe
    assert "compression factor 384 = 4x temporal, 8^2 spatial, 1.5x channel" in pipe
    assert "BCE on mask channels (1), L1 on agent property channels (10), KL (1e-6)" in pipe
    assert "200k iterations batch 16" in pipe
    assert "Wan 2.1 T2V-1.3B" in pipe and "inter-modal attention between map and image tokens" in pipe
    assert "3D RoPE" in pipe and "rectified flow" in pipe and "300k iterations batch 32" in pipe
    assert "25 sampling steps, guidance 4.5" in pipe
    ev = d["method"]["evaluation"]
    assert "nuPlan train/val" in ev and "nuScenes and Waymo validation" in ev
    assert "MonoCoP" in ev and "BEVFusion" in ev

    mr = d["metrics_results"]
    assert "nuPlan train/val; nuScenes/Waymo validation" in mr["dataset"] and "未实测" in mr["dataset"]
    t2 = mr["table2_map_vae"]
    assert "Our map VAE 99.57/95.04/96.95/92.72/52.97/87.45/0.1249/0.2994" in t2
    assert "SLEDGE 92.57/-/-/55.67/31.92/60.05/1.2486/0.8836" in t2
    t3 = mr["table3_generation"]
    assert "UMGen 53.26/453.82/62.59/236.05/60.55/24.78" in t3
    assert "Ours 33.35/314.93/40.04/207.98/60.66/58.40" in t3
    t4 = mr["table4_vehicle_boxes"]
    assert "Ours 0.12/0.65/0.88/0.67/4.17/12.57" in t4 and "off-road 12.57%" in t4
    t5 = mr["table5_alignment"]
    assert "Ours 19.00/31.12/34.98/88.81/48.86" in t5
    assert "w/o multi-modal attn 0.20/2.33/3.03/60.79/3.46" in t5
    t8 = mr["table8_generalization"]
    assert "Ours 98.71/91.87/88.66/60.41/84.91/0.1598/0.2954" in t8
    assert "Ours 97.79/89.15/95.28/85.90/59.40/85.50/0.1611/0.1833" in t8
    t9 = mr["table9_attributes"]
    assert "position 1.57/heading 0.01/extent 0.44" in t9 and "72.90/heading 1.73/extent 54.86" in t9
    t10 = mr["table10_conditional"]
    assert "Ours image FID 26.62/FVD 242.91" in t10 and "vehicle F1 73.94/BEV IoU 43.70/road IoU 86.78/crosswalk IoU 53.83" in t10
    lim = mr["limitations"]
    assert "difficulty capturing pedestrians" in lim and "single latent variable encodes road layout and agents" in lim
    assert "未实测" in lim

    ca = d["code_audit"]
    assert "No public JUMEAU code/weights/data repo or project page found" in ca["repo_check"]
    assert "DriveDreamer2 and X-Scene" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no nuPlan/nuScenes/Waymo/Wan 2.1/H200/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper CC BY-NC-SA 4.0" in ln and "no JUMEAU code/weights LICENSE" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public JUMEAU code/weights/data repo or LICENSE" in comp["blockers"][0]
    assert "Offline nuPlan/nuScenes/Waymo joint map-video generation" in comp["blockers"][1]
    assert "Requires nuPlan/nuScenes/Waymo, Wan 2.1" in comp["blockers"][2]
    assert "Paper CC BY-NC-SA 4.0 non-commercial/share-alike" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: JUMEAU paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.29057v1 (2026-12-17, cs.CV, no comments, HTML 10 tables/11 figures, paper CC BY-NC-SA 4.0; 10 authors Huawei Noah's Ark/Gustave Eiffel/Mines Paris; no own code/weights/data URL, only external DriveDreamer2/X-Scene links, GitHub searches total_count 0; snapshot 4 metadata files only)")
    print("  method: 24-channel 64m x 64m/256x256 BEV map + perspective video joint diffusion; Wan 2.1 VAE-initialized map VAE (4xT/8^2/1.5xC = 384 compression); Wan 2.1 T2V-1.3B DiT with inter-modal attention/3D RoPE/rectified flow; masked map-to-image and image-to-map")
    print("  results (未实测): map VAE mIoU 87.45 vs SLEDGE 60.05; image FID 33.35/FVD 314.93 vs UMGen 53.26/453.82; map FID 40.04/FVD 207.98/Rec 58.40; alignment mAP 19.00/BEV IoU 31.12 vs UMGen 12.29/15.07; no-finetune Waymo/nuScenes mIoU 84.91/85.50 vs 54.19/53.70")
    print("  caveats: CC BY-NC-SA 4.0 non-commercial/share-alike; pedestrians poorly captured, single latent blocks independent road/agent control; no code/weights/data; S7/S5 joint map-video generation watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
