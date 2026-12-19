#!/usr/bin/env python3
"""CPU-only DangerWorld paper/HTML v1/project-page/project-site repo metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/dangerworld")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("DangerWorld for Safer Policy (controllable safety-critical driving world model")
    assert d["title"] == "DangerWorld for Safer Policy: Learning Safety-critical World Models for Safer Autonomous Driving Policies"
    assert d["arxiv"] == "2612.29367"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.RO" in ver and "cs.AI" in ver
    assert "32 pages/17 figures/Project Page: this https URL" in ver and "no journal ref" in ver
    assert "HTML 6 tables/17 figures" in ver and "PDF not downloaded" in ver
    assert "CC BY 4.0" in ver and "license None" in ver
    assert len(d["authors"]) == 11 and d["authors"][0] == "Shuhong Zheng" and d["authors"][-1] == "Xinshuo Weng"
    aff = " ".join(d["affiliations"])
    assert "NVIDIA" in aff and "University of Toronto / Vector Institute" in aff and "Harvard University" in aff
    assert "Johns Hopkins University" in aff and "Stanford University" in aff
    assert "internship at NVIDIA" in aff and "joint advising" in aff
    assert d["project_page"].startswith("https://zsh2000.github.io/dangerworld/") and "HTTP 200" in d["project_page"]
    assert "zsh2000/dangerworld" in d["project_page"] and "data CSVs" in d["project_page"]
    assert "CC BY 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "license None" in lic and "default branch main" in lic and "static website" not in lic
    assert "project website + data only" in lic and "43,491,450B" in lic
    assert "data/open_loop.csv 1,265B" in lic and "data/closed_loop.csv 419B" in lic
    deps = d["license"]["deps"]
    assert "Cosmos 3" in deps and "PAI" in deps and "Nexar" in deps and "Grounding DINO" in deps
    assert "UniDepthV2" in deps and "GPT-5.6 Sol" in deps and "AlpaSim" in deps and "48 NVIDIA H100" in deps
    assert "8.4 s clips at 5 FPS" in deps and "not downloaded" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No code/weights/checkpoints in repo" in w and "data/open_loop.csv 1,265B" in w
    assert "data/closed_loop.csv 419B" in w and "closed-loop stress test benchmark is internal" in w
    assert "not downloaded" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] == "https://github.com/zsh2000/dangerworld"
    assert d["code"]["commit"] == "e8e4801f91950e761b7296ccf6ca58dbc2fa0b2f"
    rs = d["code"]["release_scope"]
    assert "default branch main" in rs and "43 entries/39 blobs/43,491,450B" in rs
    assert "static project site and 2 CSV result tables only" in rs and "snapshot 4 metadata files only" in rs
    cc = d["code"]["cpu_check"]
    assert "6 tables/17 figures" in cc and "4 metadata files only" in cc and "no GPU/CUDA/CARLA" in cc

    assert audit["arxiv"] == "2612.29367v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_pages"] == 32 and audit["paper_tables"] == 6 and audit["paper_figures"] == 17
    assert audit["paper_html_tables"] == 6 and audit["paper_html_figures"] == 17
    assert audit["paper_license"] == "CC BY 4.0"
    assert audit["authors"] == d["authors"] and audit["project_page"].startswith("https://zsh2000.github.io/dangerworld/")
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True
    assert audit["commit"] == d["code"]["commit"] and "license None" in audit["repo_license"]
    assert "CC BY 4.0" in audit["repo_license"] and "Cosmos 3" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "No code/ or cpu_check_output.txt" in lc and "snapshot 4 metadata files only" in lc
    assert "not run" in lc and "no GPU/CUDA/CARLA" in lc and "no caches" in lc
    assert "2612.29367v1" in source and "2612.29367" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "Cosmos 3" in pipe and "8.4 s" in pipe and "5 FPS" in pipe and "9 history context frames + 33 future frames" in pipe
    assert "Stage I NominalWorld" in pipe and "Stage II DemonWorld" in pipe and "Stage III DangerWorld" in pipe
    assert "Nexar" in pipe and "DangerJudge" in pipe and "S:U=1:1" in pipe and "P:N=2:1" in pipe
    assert "122 generated clips" in pipe and "delta" in pipe and "Grounding DINO" in pipe and "UniDepthV2" in pipe
    assert "minGap@delta" in pipe and "TTC@delta" in pipe and "Overlap@delta" in pipe
    assert "b_t=2m+1s*c_t" in pipe and "lowest-risk 5%" in pipe and "292 scenes" in pipe
    assert "2.1s logged driving" in pipe and "safety score" in pipe and "reasoning tower" in pipe
    assert "GPT-5.6 Sol" in pipe and "collision-prerequisite" in pipe

    mr = d["metrics_results"]
    ds = mr["dataset"]
    assert "48 NVIDIA H100" in ds and "9 history + 33 future" in ds and "122 generated clips" in ds
    assert "292-scene" in ds and "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in ds
    t1 = mr["table1_generation_quality"]
    assert "DangerWorld (Ours) 4.97/51.4/52.23/4.378/0.940/0.950/0.968/95.2/4.45/6.66" in t1
    assert "Vista 7.53/93.7/43.10" in t1 and "Cosmos 3 Text Control 5.57/67.9/48.86" in t1
    assert "Cosmos 3 Action Control 6.06/66.3/48.34" in t1 and "Ctrl-Crash 23.15/155.2/43.21" in t1
    assert "AVD2 57.72/238.8/42.89" in t1 and "Ctrl-Crash has much lower Dyn 71.7" in t1
    t2 = mr["table2_open_loop"]
    assert "Epona before 0.814/2.044" in t2 and "after 0.721/1.897" in t2
    assert "6.098/1.716/3%" in t2 and "6.836/2.159/2%" in t2
    assert "DriveVLA-W0 before 0.548/1.589" in t2 and "after 0.540/1.552" in t2
    assert "WorldDrive before 0.876/2.082" in t2 and "after 0.700/1.833" in t2
    assert "DriveWAM before 0.412/1.248" in t2 and "after 0.395/1.155" in t2
    assert "Qwen-Drive-1.0 before 0.411/1.257" in t2 and "after 0.380/1.149" in t2
    assert "Alpamayo 1.5 10B before 0.358/1.069" in t2 and "after 0.386/1.142" in t2
    assert "overlap@20 40->18%" in t2
    t3 = mr["table3_closed_loop"]
    assert "Epona 34.9/0.764 -> 52.4/0.747" in t3 and "DriveVLA-W0 60.3/0.765 -> 72.3/0.751" in t3
    assert "WorldDrive 49.0/0.632 -> 65.4/0.590" in t3 and "DriveWAM 40.8/0.747 -> 61.0/0.675" in t3
    assert "Qwen-Drive-1.0 63.0/0.534 -> 65.8/0.543" in t3 and "Alpamayo 1.5 10B 89.4/0.745 -> 90.1/0.727" in t3
    assert "data/closed_loop.csv" in t3 and "safety scores all improve" in t3
    t4 = mr["table4_demonworld_ablation"]
    assert "w/o DemonWorld 2.34/6.11/5.34/56.8/51.61/4.386/0.966" in t4 and "with DemonWorld 4.45/6.66/4.97/51.4/52.23/4.378/0.968" in t4
    t5 = mr["table5_data_composition"]
    assert "1:1 1:1 4.05/6.64/51.29" in t5 and "1:1 2:1 4.45/6.66/52.23/0.940/0.950" in t5
    ta = mr["tableA_reasoner"]
    assert "single-task 82.8" in ta and "multi-task 84.0" in ta and "76.0/95.5/84.7" in ta
    lim = mr["limitations"]
    assert "No dedicated Limitations section" in lim and "internal, planned to open-source separately" in lim
    assert "122 generated clips" in lim and "progress" in lim and "48 H100" in lim
    assert "no model code/weights/checkpoints released" in lim and "CARLA/Bench2Drive/fixed-rig6V/S5/LEAD" in lim

    ca = d["code_audit"]
    assert "GitHub zsh2000/dangerworld" in ca["repo_check"] and "43 entries/39 blobs/43,491,450B" in ca["repo_check"]
    assert "data/open_loop.csv 1,265B" in ca["repo_check"] and "data/closed_loop.csv 419B" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no model/training/evaluation code" in ca["contents"] and "matches Table 2" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr and "H100" in tr
    ln = ca["license_note"]
    assert "CC BY 4.0" in ln and "license None" in ln and "Cosmos 3" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No code/weights/checkpoints released" in comp["blockers"][0] and "Cosmos 3" in comp["blockers"][0]
    assert "8.4s@5FPS" in comp["blockers"][1] and "CARLA0.9.16" in comp["blockers"][1]
    assert "122 generated clips" in comp["blockers"][2] and "progress" in comp["blockers"][2]
    assert "Repo license None" in comp["blockers"][3] and "CC BY 4.0" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists()

    print("OK: DangerWorld paper/HTML v1/project-page/project-site repo metadata contract check (CPU only).")
    print("  arXiv 2612.29367v1 (2026-12-17, cs.RO+cs.AI/cs.CV/cs.LG, 32 pages/17 figures/Project Page: this https URL, no journal ref, HTML 6 tables/17 figures, PDF not downloaded, paper CC BY 4.0; 11 authors Shuhong Zheng*/Sushant Veer/Thomas Tian/Han Qi*/Yulong Cao/Chaowei Xiao/Yan Wang/Igor Gilitschenski†/Boris Ivanovic†/Marco Pavone†/Xinshuo Weng†; NVIDIA/University of Toronto/Vector Institute/Harvard/JHU/Stanford; project page https://zsh2000.github.io/dangerworld/ HTTP 200)")
    print("  repo zsh2000/dangerworld default main commit e8e4801f91950e761b7296ccf6ca58dbc2fa0b2f (2026-12-17T03:17:56Z; created 2026-12-17T03:45:27Z; pushed 2026-12-17T14:50:38Z; API 41,365KB; 0 stars/0 forks; license None; 2 branches main/gh-pages; 1 commit main; 0 releases; tree 43 entries/39 blobs/43,491,450B raw; dist/ static site + DangerWorld.pdf 17,605,159B + 12 MP4 + images/fonts, README 1,907B, data/open_loop.csv 1,265B, data/closed_loop.csv 419B matching Tables 2-3; no model code/weights/checkpoints/LICENSE); snapshot 4 metadata files only, no code/ or cpu_check_output.txt")
    print("  method/results (paper HTML v1, 未实测): Cosmos 3 base; 8.4s@5FPS 9 history+33 future frames, meta-action text + safety label; NominalWorld (PAI fine-tune) -> DemonWorld (Nexar unsafe fine-tune + rollouts, DangerJudge GPT-6 Sol filter) -> DangerWorld (safe+filtered unsafe, S:U=1:1 P:N=2:1); batch 96 on 48 H100; 122 generated clips delta {10,15,20} (10/15 122 each, 20 100), 80 judge clips, 2,000 PAI clips; Grounding DINO/UniDepthV2/inverse dynamics BEV; risk-ranked propose-then-select recovery trajectories; internal 292-scene 3DGS closed-loop (2.1s logged+10Hz 6s); reasoning extension GPT-5.6 Sol multi-task CoT")
    print("  Table 1 DangerWorld FID 4.97/FVD 51.4/MUSIQ 52.23/Danger 4.45/Plausibility 6.66 best FID/FVD/MUSIQ/Dyn vs Cosmos3 text 5.57/67.9/48.86/1.85/5.86, action 6.06/66.3/48.34/1.45/5.63, Ctrl-Crash 23.15/155.2/43.21/2.78/6.10, AVD2 57.72/238.8/42.89/3.21/3.88; Table 2 open-loop overlap@20 40->18%,43->9%,42->10%,42->34%,42->13%,11->5% with minGap/TTC improve and ADE/FDE comparable; Table 3 closed-loop safety/progress Epona 34.9/0.764->52.4/0.747, DriveVLA-W0 60.3/0.765->72.3/0.751, WorldDrive 49.0/0.632->65.4/0.590, DriveWAM 40.8/0.747->61.0/0.675, Qwen-Drive 63.0/0.534->65.8/0.543, Alpamayo 89.4/0.745->90.1/0.727; Table 4 DemonWorld ablation 2.34/6.11 vs 4.45/6.66; Table 5 adopted 1:1/2:1 4.45/6.66; Table A reasoner single 82.8 vs multi 84.0")
    print("  caveats: no dedicated Limitations section; closed-loop 292-scene 3DGS benchmark internal/planned separate open-source; small manually curated benchmark; progress drops for most policies; no code/weights/checkpoints (repo static site+2 CSV only, license None); external Cosmos 3/PAI/Nexar/Grounding DINO/UniDepthV2/DangerJudge/GPT-5.6 Sol/AlpaSim/NuRec/3DGS/policies not downloaded; paper CC BY 4.0; potential digital forgery/copyright/ethics; 48 H100; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; S7/S5 safety-critical world model/safety-fine-tuning watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
