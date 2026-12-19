#!/usr/bin/env python3
"""CPU-only K-Radar+ paper/HTML v1 + empty placeholder repo metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/kradar_plus")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("K-Radar+ / 4DRAIN")
    assert d["title"] == "K-Radar+: 4D Radar Raw ADC Dataset and Array-Informed Network for Autonomous Driving"
    assert d["arxiv"] == "2612.25174"
    assert "v1" in d["version"] and "2026-10-13" in d["version"] and "eess.SP" in d["version"] and "cs.CV" in d["version"]
    assert "no comments/journal ref" in d["version"] and "HTML 11 tables/9 figures" in d["version"]
    assert "PDF not downloaded" in d["version"] and "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert "CC BY-NC-ND" in d["version"] and "Apache 2.0" in d["version"] and "empty placeholder" in d["version"]
    assert len(d["authors"]) == 4 and d["authors"][0] == "Dong-Hee Paek" and d["authors"][-1] == "Seung-Hyun Kong"
    aff = " ".join(d["affiliations"])
    assert "Korea University" in aff and "KAIST" in aff
    assert "kaist-avelab/K-Radar-Plus" in d["project_page"] and "placeholder" in d["project_page"]
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "EMPTY" in lic and "size 0" in lic and "created 2026-12-15T09:00:34Z" in lic
    assert "CC BY-NC-ND" in lic and "Apache License 2.0" in lic and "research agreement" in lic
    assert "kaist-avelab/K-Radar" in lic and "630 stars" in lic
    deps = d["license"]["deps"]
    assert "2048,64,4x16" in deps and "RTX 3090" in deps and "PyTorch 1.9.0" in deps and "no code/requirements/data released" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No weights/checkpoints/code/dataset accessible" in d["weights"]["available"]
    assert "1.18 TB" in d["weights"]["available"] and "research agreement" in d["weights"]["available"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert "kaist-avelab/K-Radar-Plus" in d["code"]["repo"] and "empty placeholder" in d["code"]["repo"]
    assert "snapshot 4 metadata files only" in d["code"]["release_scope"]
    assert "no code/ or cpu_check_output.txt" in d["code"]["release_scope"]
    assert "4 metadata files only" in d["code"]["cpu_check"] and "no GPU/CUDA/CARLA" in d["code"]["cpu_check"]

    assert audit["arxiv"] == "2612.25174v1" and audit["paper_date"] == "2026-10-13"
    assert audit["paper_tables"] == 11 and audit["paper_figures"] == 9
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["authors"] == d["authors"] and audit["repo_link"] == "https://github.com/kaist-avelab/K-Radar-Plus"
    assert audit["repo_verified"] is False and "EMPTY placeholder" in audit["repo_status"]
    assert "contents API 404" in audit["repo_status"] and "commits API 409" in audit["repo_status"]
    assert audit["commit"] == "none (empty repo)" and "no LICENSE file" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "Snapshot 4 metadata files only" in audit["local_code_check"]
    assert "2612.25174v1" in source and "2612.25174" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "96 sequences" in pipe and "35,122" in pipe and "58.5 min" in pipe
    assert "session A 87" in pipe and "session B 9" in pipe and "rolled 180" in pipe
    assert "AFI921" in pipe and "192 virtual channels" in pipe and "39.5x43.5" in pipe and "2048,64,4x16" in pipe
    assert "1.5 GHz" in pipe and "102.3 m" in pipe and "375 MHz" in pipe and "409.2 m" in pipe
    assert "AINB" in pipe and "989,184" in pipe and "zero-initialized" in pipe and "57,600 anchors" in pipe
    assert "133,373" in pipe and "83,393" in pipe and "39,481" in pipe and "10,499" in pipe

    mr = d["metrics_results"]
    ds = mr["dataset"]
    assert "96 sequences/35,122 labeled frames/58.5 min" in ds and "133,373 labels" in ds
    assert "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in ds
    assert "4D radar raw ADC 16.8MB/frame (~1.18TB total)" in ds
    t2 = mr["table2_radar_camera_lidar_comparison"]
    assert "4DRAIN ADC 47.72/52.38" in t2 and "Normal 57.63/60.64" in t2
    assert "Overcast 44.61/50.40" in t2 and "Rain 27.98/36.39" in t2 and "Snow 53.47/61.93" in t2
    assert "ADCNet" in t2 and "35.84/40.73" in t2 and "PV-RCNN 45.55/49.05" in t2 and "CaDDN 27.96/31.14" in t2
    assert "+7.0% mAP3D" in t2
    t3 = mr["table3_antenna_awareness"]
    assert "1.24/1.24" in t3 and "40.69/40.76" in t3 and "24.09/24.12" in t3 and "43.26/43.26" in t3
    t4 = mr["table4_ablation"]
    assert "35.84/40.73" in t4 and "45.20/50.00" in t4 and "47.72/52.38" in t4
    assert "47.63±0.08 / 52.43±0.62" in t4 and "RS +3.14, AINB +7.81" in t4
    assert "Sedan 58.01/62.28, Bus-or-Truck 37.43/42.47" in mr["table8_9_11_details"]
    assert "1.5GHz/59.584us/0.1m/102.3m" in mr["table5_6_7_dataset_specs"]
    lim = mr["limitations"]
    assert "antenna-agnostic" in lim and "hardware-agnostic" in lim and "empty" in lim
    assert "1.18TB" in lim and "Google Drive" in lim and "research agreement" in lim
    assert "CC BY-NC-ND" in lim and "96 sequences/35,122 frames/58.5 min" in lim
    assert "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in lim

    ca = d["code_audit"]
    assert "kaist-avelab/K-Radar-Plus" in ca["repo_check"] and "This repository is empty" in ca["repo_check"]
    assert "Git Repository is empty" in ca["repo_check"] and "kaist-avelab/K-Radar" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no weights/data/PDF downloaded" in ca["contents"]
    assert "empty placeholder repo" in ca["license_note"] and "CC BY-NC-ND" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "empty placeholder repo" in comp["blockers"][0] and "AFI921 4D radar raw ADC" in comp["blockers"][1]
    assert "detection-only 4D radar perception" in comp["blockers"][2]
    assert "CC BY-NC-ND" in comp["blockers"][3] and "research agreement" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists()

    print("OK: K-Radar+ paper/HTML v1 + empty placeholder repo metadata contract check (CPU only).")
    print("  arXiv 2612.25174v1 (2026-10-13, eess.SP+cs.CV, no comments/journal ref, HTML 11 tables/9 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 4 authors Dong-Hee Paek/Seung-Hyun Song/Woong-Chan Byun/Seung-Hyun Kong, Korea University/KAIST; dataset CC BY-NC-ND/code Apache 2.0 promised; GitHub kaist-avelab/K-Radar-Plus created 2026-12-15T09:00:34Z EMPTY placeholder: size 0, license None, contents 404 'This repository is empty.', commits 409 'Git Repository is empty.'; old kaist-avelab/K-Radar V1 not this release; snapshot 4 metadata files only, no code/ or cpu_check_output.txt)")
    print("  method/results (paper HTML v1, 未实测): 96 sequences/35,122 frames/58.5min, session A 87 standard/session B 9 rolled 180deg, 133,373 labels (83,393 Sedan/39,481 Bus-or-Truck/10,499 Pedestrian); AFI921 79GHz 4D radar 12TXx16RX=192 virtual channels, 39.5x43.5 lambda, raw int16 ADC (2048,64,4x16), SR 1.5GHz/0.1m/102.3m/-60..60deg and LR 375MHz/0.4m/409.2m/-30..30deg + OS2-64/OS1-128 LiDAR + 6 cameras + event camera + RTK-GPS/IMU; 4DRAIN LSP+AINB parameter-free TDMA/DDMA demux/phase calibration/Bartlett beamforming from explicit (Yv,Zv) + zero-init RS (989,184 ΔW+2,370 MLP+gate) + P2C/57,600 anchors; Table 2 mAP3D/mAP_BEV total: 4DRAIN 47.72/52.38 (Normal 57.63/60.64, Overcast 44.61/50.40, Rain 27.98/36.39, Snow 53.47/61.93) best radar (+7.0% over RadarPillars 40.72/44.36) and above LiDAR PV-RCNN 45.55/49.05 / camera CaDDN 27.96/31.14; Table 3 rolled mount 43.26 vs mismatched 1.24; Table 4 ablation 35.84/40.73 -> 45.20/50.00 -> 47.72/52.38 (5 seeds 47.63±0.08/52.43±0.62)")
    print("  caveats: dataset ~1.18TB raw ADC via Google Drive + exact antenna coordinates/phase calibration via research agreement, CC BY-NC-ND (no derivatives); code Apache-2.0 promised but placeholder repo empty on 2026-12-18; antenna-agnostic not hardware-agnostic; main tables single-run/single RTX 3090, 9 session-B sequences (3 test); no planner/control/closed-loop/CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; S7/S5 raw-ADC 4D radar/array-physics watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
