#!/usr/bin/env python3
"""CPU-only Seoul Drive Model paper + repo-placeholder metadata/license check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/seoul_drive_model")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Seoul Drive Model (SDM)" and d["arxiv"] == "2612.11222"
    assert "v1" in d["version"] and "2026-12-07" in d["version"] and "cs.CV" in d["version"]
    assert "16 table captions" in d["version"] and "18 figure captions" in d["version"]
    assert "CC BY-NC-SA 4.0" in d["version"] and "31.2MB" in d["version"]
    assert "CC BY-NC-SA 4.0" in d["license"]["paper"]
    assert "Apache-2.0" in d["license"]["repo"] and "Coming soon" in d["license"]["repo"]
    assert len(d["authors"]) == 9 and d["authors"][0] == "Hyunwook Choi" and d["authors"][-1] == "Sangdoo Yun"
    assert any("KAIST AI" in a for a in d["affiliations"]) and any("NAVER AI Lab" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/naver-ai/seoul-drive-model"
    assert d["code"]["commit"] == "c3960c3f899ca1abd4d56d4bce9fb680a6691cb3"
    assert "5 blobs/57.47MB" in d["code"]["release_scope"] and "placeholder only" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["commit"] == "c3960c3f899ca1abd4d56d4bce9fb680a6691cb3"
    assert audit["paper_pages"] is None and audit["paper_tables"] == 16 and audit["paper_figures"] == 18
    assert audit["paper_license"] == "CC BY-NC-SA 4.0"
    assert "2612.11222v1" in source and "Coming soon" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "SDM 19.38/132.9/20.90/0.659/0.285/1.39/3.9/0.144/0.232/0.202/0.683/0.853/0.381/0.728/0.630" in mr["table1_nuscenes_ref"]
    assert "MagicDrive-V2 33.55/261.4" in mr["table1_nuscenes_ref"] and "HorizonDrive 30.36/205.9" in mr["table1_nuscenes_ref"]
    assert "full 19.38/132.9/20.90/0.659/0.285/1.39/3.9/0.144/0.232/0.202" in mr["table2_ablation"]
    assert "w/o abstract state 24.25/170.6" in mr["table2_ablation"] and "w/o cache 31.10/251.2" in mr["table2_ablation"]
    assert "SDM 0.781/0.762/0.633" in mr["table3_seoul_request"]
    assert "Cosmos3-Nano 0.529/0.594/0.383" in mr["table3_seoul_request"] and "CogVideoX1.5-5B-I2V 0.422/0.389/0.175" in mr["table3_seoul_request"]
    assert "Centralized LLM 0.656/0.660/0.509" in mr["table4_ablations_request"]
    assert "SDM 0.909/0.846/0.890" in mr["table5_scenario_levels"] and "0.752/0.604/0.637" in mr["table5_scenario_levels"]
    assert "mPSNR17.00/mSSIM0.502/mLPIPS0.432" in mr["table6_object_warp"]
    assert "5 .781/.762/.633" in mr["table7_self_feedback"] and "0 .647/.644/.517" in mr["table7_self_feedback"]
    assert "Requires city-specific" in mr["limits"] and "no code/models released" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["s7_candidate"] is False
    assert comp["programmable_world_model"] is True and comp["city_traffic_simulation"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: Seoul Drive Model paper + repo-placeholder metadata/license contract check (CPU only).")
    print("  arXiv 2612.11222v1 (2026-12-07, cs.CV; HTML 16 table captions/18 figure captions; paper CC BY-NC-SA 4.0; PDF 31.2MB not downloaded; KAIST AI/NAVER AI Lab/SNU AIIS; no venue; project page)")
    print("  repo naver-ai/seoul-drive-model commit c3960c3f899ca1abd4d56d4bce9fb680a6691cb3 (2026-12-08) root Apache-2.0 placeholder only: tree 5 blobs/57.47MB LICENSE+README+assets sdm_demo.mp4(48MB)+sdm_preview.webp(9.3MB)+sdm_demo_thumb.jpg; README Code and models Coming soon; snapshot 4 metadata files; no code/weights/data/video downloaded")
    print("  method: programmable real-city Seoul traffic simulation + LLM server agent Claude Opus executable what-if programs with self-feedback(5 rounds) + client agents Gemma-4-31B local-observation reactions; Cosmos3-Nano DiT generator conditioned on OmniDreams-style abstract state + SAM3-masked depth-warped street-view video + references/history; Wan2.2 VAE 77 frames 10fps 1280x720; Consensus Cache box-guided object warping + scene frame K; 29,222 videos; 20K iters batch32 16xH100")
    print("  results (paper/HTML): nuScenes-Ref-Bench SDM FID19.38/FVD132.9/PSNR20.90/SSIM.659/LPIPS.285/RotErr1.39/TransErr3.9/LET-APL.144/F1.683/CatAcc.853 vs MagicDrive-V2 33.55/261.4, HorizonDrive30.36/205.9; ablations w/o abstract state FID24.25, w/o cache31.10, w/o scene frame31.05; Seoul-Request-Bench D1/D2/D3 SDM .781/.762/.633 vs Cosmos3-Nano .529/.594/.383, Wan2.2 .506/.489/.352; centralized LLM .656/.660/.509, w/o self-feedback .647/.644/.517, rule-based .425/.473/.305; feedback0->5 .647/.644/.517->.781/.762/.633")
    print("  caveats requires Seoul lane-level maps/signals/traffic measurements/street-view data; missed WildDet3D boxes can cause abrupt vehicle appearance; realistic synthetic-video misuse risk; repo placeholder code/models coming soon; paper CC BY-NC-SA noncommercial; 16 H100; not planner/CARLA0.9.16/B2D/fixed-rig6V/S5; programmable world-model watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
