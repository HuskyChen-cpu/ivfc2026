#!/usr/bin/env python3
"""CPU-only LidarCity paper/HTML v1/project-URL/GitHub release metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/lidarcity")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("LidarCity")
    assert d["title"] == "LidarCity: LiDAR Simulation in a Procedurally Generated World"
    assert d["arxiv"] == "2612.27206"
    assert "v1" in d["version"] and "2026-12-16" in d["version"] and "cs.CV" in d["version"]
    assert "no comments/journal ref" in d["version"] and "HTML 8 figures/2 tables" in d["version"]
    assert "PDF not downloaded" in d["version"] and "CC BY 4.0" in d["version"]
    assert len(d["authors"]) == 7
    assert d["authors"][0] == "Anastasiia Lelekova" and d["authors"][-1] == "Vlas Zyrianov"
    aff = " ".join(d["affiliations"])
    assert "Higher School of Economics" in aff and "Yandex" in aff
    assert d["project_page"].startswith("https://zyrianov.org/lidarcity") and "HTTP 404" in d["project_page"]
    assert "CC BY 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No official code/weights/data repo found" in lic and "HTTP 404" in lic and "total 3 unrelated" in lic
    assert "hleong75/LidarCity" in lic and "urban geospatial CLI" in lic
    deps = d["license"]["deps"]
    assert "Claude Opus 5.5" in deps and "Blender" in deps and "Open3D" in deps and "GET3D" in deps
    assert "AvatarCLIP" in deps and "KITTI-360" in deps and "Waymo Open" in deps and "no code/requirements/data/weights" in deps.lower()
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No public code, weights, checkpoints or datasets found/downloaded" in w
    assert "https://zyrianov.org/lidarcity (HTTP 404 2026-12-18)" in w and "hleong75/LidarCity" in w

    assert audit["arxiv"] == "2612.27206v1" and audit["paper_date"] == "2026-12-16"
    assert audit["paper_tables"] == 2 and audit["paper_figures"] == 8
    assert audit["paper_html_tables"] == 2 and audit["paper_html_figures"] == 8
    assert audit["paper_license"] == "CC BY 4.0"
    assert audit["authors"] == d["authors"] and audit["project_page"].startswith("https://zyrianov.org/lidarcity")
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No official public implementation code/weights/data repo found" in audit["repo_status"]
    assert "HTTP 404" in audit["repo_status"] and "total_count 3 unrelated" in audit["repo_status"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "No code/ or cpu_check_output.txt" in audit["local_code_check"]
    assert "2612.27206v1" in source and "2612.27206" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "inverse procedural modeling" in pipe and "LLM agents" in pipe and "Blender" in pipe
    assert "Claude" in pipe or "LLM prompts" in pipe
    assert "Open3D" in pipe and "GET3D" in pipe and "AvatarCLIP" in pipe and "Mixamo" in pipe
    assert "KITTI-360" in pipe and "Waymo Open Perception" in pipe and "3.3% KITTI-360 and 1.7% Waymo" in pipe
    assert "$19.02" in pipe and "$106.54" in pipe and "no neural network or LLM agent" in pipe

    mr = d["metrics_results"]
    assert "KITTI-360" in mr["dataset"] and "Waymo Open Perception" in mr["dataset"]
    assert "202 validation sequences" in mr["dataset"] and "no planner/closed-loop evaluation" in mr["dataset"]
    assert "LidarCity **35.4/20.9/18.6/.108/2.57/.079/.75**" in mr["table1_kitti360"]
    assert "LiDARGen 22.9/77.8/67.2/.112/3.03/.123/2.64" in mr["table1_kitti360"]
    assert "LidarDM 61.7/42.3/37.1/.159/2.44/.119/1.67" in mr["table1_kitti360"]
    assert "LidarCity N/A/.0577/9.87/.0062/22" in mr["table2_waymo"]
    assert "LidarVerse 4/.046/4.390/.068/11.18" in mr["table2_waymo"]
    assert "third-best JSD/MMD" in mr["table2_waymo"] and "22 FPS" in mr["table2_waymo"]
    lim = mr["limitations"]
    assert "No dedicated Limitations section" in lim and "Waymo 'other'" in lim
    assert "stochastic" in lim and "$19.02" in lim and "HTTP 404" in lim
    assert "no official repo" in lim and "not a CARLA0.9.16/B2D0.0.4" in lim

    ca = d["code_audit"]
    assert "No official public implementation code/weights/data repository found" in ca["repo_check"]
    assert "https://zyrianov.org/lidarcity" in ca["repo_check"] and "HTTP 404" in ca["repo_check"]
    assert "total_count 3" in ca["repo_check"] and "hleong75/LidarCity" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/ or cpu_check_output.txt" in ca["contents"]
    assert "CC BY 4.0" in ca["license_note"] and "no code/weights/data released" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public code/weights/data" in comp["blockers"][0] and "HTTP 404" in comp["blockers"][0]
    assert "Claude Opus 5.5" in comp["blockers"][1] and "KITTI-360/Waymo" in comp["blockers"][1]
    assert "LiDAR scans only" in comp["blockers"][2] and "not a planner/policy/teacher" in comp["blockers"][2]
    assert "KITTI-360 Karlsruhe" in comp["blockers"][3] and "independent Limitations" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()
    assert d["notes"][1].find("HTTP 404") >= 0 and "no official repo" in d["notes"][1]

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists()

    print("OK: LidarCity paper/HTML v1/project-URL/GitHub release metadata contract check (CPU only).")
    print("  arXiv 2612.27206v1 (2026-12-16, cs.CV, no comments/journal ref, HTML 8 figures/2 tables, PDF not downloaded, paper CC BY 4.0; 7 authors Anastasiia Lelekova/Alexandra Ovsyannikova/Anastasiia Leskova/Daniil Baryshev/Maksim Petukhov/Boris Kovalenko/Vlas Zyrianov; HSE/HSE Saint Petersburg/Yandex; first four equal contribution/order randomly selected)")
    print("  release: no official public code/weights/data repo; paper source/video URL https://zyrianov.org/lidarcity HTTP 404 on 2026-12-18 (GitHub Pages page not found); GitHub repository search LidarCity total_count 3 unrelated repos (hleong75/LidarCity MIT urban geospatial CLI created 2026-01-25, MyMusicalMind/Lidarc, MPKaronde/MILO...); snapshot 4 metadata files only (no code/ or cpu_check_output.txt); no weights/data/PDF downloaded")
    print("  method: LLM agents (Claude Opus 5.5 High effort) inverse procedural city tuning once per region; reconstruct driving sequences in Blender/extract assets; tune parcel generation/asset placement; static scene from map + animated GET3D vehicles/AvatarCLIP-Mixamo pedestrians + Open3D raycast + learned ego-mask raydrop; inference no neural net/LLM; KITTI-360 Karlsruhe + Waymo SF/Phoenix; 10 seq/region (4 assets/2 tuning/4 validation), 3.3% KITTI-360/1.7% Waymo; 12 reconstructions avg 60.5M tokens/seq, $19.02/seq, $106.54/region")
    print("  results (paper HTML v1, 未实测): Table I KITTI-360 unconditional LidarCity FRD35.4/FSVD20.9/FPVD18.6/JSD.108/MMD2.57 (LiDM protocol), LidarDM-protocol JSD.079/MMD.75 (best FPVD and LidarDM JSD/MMD among listed; LiDARGen .112/3.03/.123/2.64; LiDM .199/3.22/.190/4.66; R2Flow .104/2.32/.147/3.32; LidarDM .159/2.44/.119/1.67); Table II Waymo conditional LidarCity .0577/9.87/.0062/22 (third JSD/MMD after LidarVerse/Sensor2Sensor, best ICP and fastest 22 FPS vs LiDARCrafter .065/14.13/.120/.127, LaGen .075/19.19/.071/.402); abstract claims competitive/2x faster/<4% data/no LLM inference")
    print("  caveats: no dedicated Limitations section; 3 regions only/excludes Waymo 'other'/10 sequences per region; LLM stochastic/results improve with prompting/API costs; LiDAR-only output no camera/radar/planner/closed-loop; not best on all metrics; source code/video URL 404 and no official GitHub repo; no code/weights/data/PDF downloaded; no runtime; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD; S7/S5 procedural LiDAR simulation/synthetic sensor asset-generation watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
