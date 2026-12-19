#!/usr/bin/env python3
"""CPU-only WAMology world action modeling study paper/HTML v1 audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/wamology")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("WAMology: What Matters in World Action Modeling")
    assert d["title"] == "WAMology: What Matters in World Action Modeling"
    assert d["arxiv"] == "2612.29375"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.RO primary + cs.AI + cs.CV + cs.LG" in ver
    assert "no comments/journal ref" in ver and "HTML 23 tables/30 figures" in ver
    assert "CC BY-SA 4.0" in ver and "no own project/code/weights/data URL" in ver
    assert "bfl.ai/blog/flux-3" in ver and "robodojo-benchmark.com/report/simulation-lessons" in ver
    assert "total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Elie Aljalbout", "Moritz Reuss", "Alperen Degirmenci", "Jenai Xuning Yang", "Yashraj Narang", "Fabio Ramos"]
    aff = " ".join(d["affiliations"])
    assert "not printed in the arXiv abs/HTML" in aff and "Corresponding author: X" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights/data URL" in pp
    assert "bfl.ai/blog/flux-3" in pp and "robodojo-benchmark.com/report/simulation-lessons" in pp
    assert "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "CC BY-SA 4.0" in d["license"]["paper"]
    assert "No public code/weights/data repo or LICENSE found" in d["license"]["repo"]
    assert "RynnBrain 1.1 (2B)" in d["license"]["repo"] and "DROID" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "8/16 GPUs" in deps and "AdamW lr 1e-4" in deps and "2k warmup" in deps
    assert "EMA .999" in deps and "no GPU/datasets/code run locally" in deps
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
    assert "no LIBERO/RoboDojo/RoboLab/MolmoSpaces/DROID/Wan/RynnBrain/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.29375v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 23 and audit["paper_figures"] == 30
    assert audit["paper_html_tables"] == 23 and audit["paper_html_figures"] == 30
    assert audit["paper_license"] == "CC BY-SA 4.0 (share-alike)"
    assert "No comments field" in audit["paper_comments"]
    assert "cs.RO primary + cs.AI + cs.CV + cs.LG" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "not printed in arXiv abs/HTML" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights/data URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public repo found" in audit["repo_status"] and "snapshot 4 metadata files only" in audit["repo_status"]
    assert "No public code/weights/data repo or LICENSE" in audit["repo_license"] and "CC BY-SA 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Paper/HTML v1 audit only (23 tables/30 figures)" in lc
    assert "no LIBERO/RoboDojo/RoboLab/MolmoSpaces/DROID/Wan/RynnBrain/GPU/CUDA/CARLA run" in lc
    assert "no caches" in lc and "test_wamology_contract.py passes" in lc
    assert "2612.29375v1" in source and "2612.29375" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "CC BY-SA 4.0" in abstract and "CC BY-SA 4.0" in source

    pipe = d["method"]["pipeline"]
    assert "over 200 policies" in pipe and "3 million closed-loop trials" in pipe
    assert "LIBERO-based suites" in pipe and "RoboDojo" in pipe and "RoboLab" in pipe and "MolmoSpaces" in pipe
    assert "Wan 2.1 (1.3B)" in pipe and "RynnBrain 1.1 (2B)" in pipe
    assert "AdamW lr 1e-4" in pipe and "2,000-step linear warm-up" in pipe and "EMA decay 0.999" in pipe
    assert "Action Image" in pipe and "Fused Token" in pipe and "Token Sequence" in pipe and "MoT" in pipe and "Intermediate" in pipe and "SimpleWAM" in pipe
    assert "8x8 spatial VAE" in pipe and "16x16 VAE" in pipe and "DINOv2" in pipe
    assert "first frame + eight past frames 1 s apart" in pipe and "3 future latents at stride 3" in pipe
    assert "WAMology-1 recipe" in pipe and "frozen RynnBrain 1.1 2B" in pipe
    ev = d["method"]["evaluation"]
    assert "LIBERO-Plus" in ev and "LIBERO-PRO" in ev and "LIBERO-MAX" in ev and "RoboDojo" in ev and "RoboLab-120" in ev
    assert "MolmoSpaces" in ev and "real Franka" in ev and "160 trials" in ev and "80% beans" in ev
    en = d["method"]["evaluation_note"]
    assert "Robotics manipulation/WAM design study, not AD/CARLA" in en and "affiliation/emails not printed in HTML" in en

    mr = d["metrics_results"]
    assert "LIBERO family + RoboDojo + RoboLab + MolmoSpaces/CommonSense + real Franka" in mr["dataset"]
    assert "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    kf = mr["key_findings"]
    assert "RoboLab success from 38% to 3%" in kf and "21.5-32.7 points" in kf and "57-65 ms" in kf
    assert "7 s observation history" in kf and "~2.4 s" in kf
    t1 = mr["table1_data"]
    assert "LIBERO 2,000" in t1 and "LIBERO-Plus 10,030" in t1 and "LIBERO-PRO 24,000" in t1 and "LIBERO-MAX 8,000" in t1
    assert "RoboDojo demonstrations (ARX-X5 bimanual; eval 2,100)" in t1 and "RoboLab-40 800" in t1 and "RoboLab-120 1,200" in t1 and "MolmoSpaces 8,915" in t1 and "MolmoSpaces-CommonSense 6,500" in t1
    t2 = mr["table2_coupling"]
    assert "Action Image 40.8" in t2 and "MoT 40.7" in t2 and "SimpleWAM 23.0" in t2 and "RoboLab-120 1.3%" in t2
    assert "within 2.1 points" in t2
    t3 = mr["table3_vlm"]
    assert "Action Image LIBERO-Plus 85.0/83.9" in t3 and "RL-120 30.7/38.4" in t3
    assert "VLA baseline 76.2/56.8/6.0/17.6/28.6/10.8" in t3
    assert "+9.3 RL-120, +6.9 MolmoSpaces, +3.8 Molmo-CS" in t3 and "57-65 ms" in t3
    t4 = mr["table4_real_robot"]
    assert "pi0.5 46.3/17" in t4 and "DreamZero 71.3/1974" in t4 and "WAMology-1 (MoT, with history) 80.0/237" in t4
    assert "stirring 80 vs 60" in t4 and "pouring 85 vs 55" in t4 and "15 actions/chunk" in t4
    rec = mr["recipe_wamology1"]
    assert "RoboLab-120 49.9%" in rec and "MolmoSpaces 9-task mean 53.6%" in rec and "RoboDojo 23.8%" in rec
    assert "2.5 ZFLOPs" in rec and "~38 ZFLOPs" in rec and "~15x less" in rec and "0.41 ZFLOPs" in rec and ">=42x" in rec
    assert "35.0% RoboLab-120" in rec
    lim = mr["limitations"]
    assert "robot manipulation only" in lim and "not autonomous driving/CARLA" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public code/weights/data repo found" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files" in ca["contents"] and "no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "23 tables/30 figures" in tr and "no code available to execute" in tr
    assert "no LIBERO/RoboDojo/RoboLab/MolmoSpaces/DROID/Wan/RynnBrain/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper CC BY-SA 4.0 (share-alike)" in ln and "no code/weights/data repo or LICENSE" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Robot manipulation WAM design study" in comp["blockers"][0]
    assert "Requires LIBERO/RoboDojo/DROID/MolmoSpaces data" in comp["blockers"][1]
    assert "CC BY-SA 4.0 (share-alike)" in comp["blockers"][2]
    assert "7-D robot manipulation" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: WAMology paper/HTML v1 audit contract check (CPU only).")
    print("  arXiv 2612.29375v1 (2026-12-17, cs.RO+cs.AI+cs.CV+cs.LG, HTML 23 tables/30 figures (Tables 1-23; Figures 1-30), paper CC BY-SA 4.0; Elie Aljalbout/Moritz Reuss/Alperen Degirmenci/Jenai Xuning Yang/Yashraj Narang/Fabio Ramos; affiliations/emails not printed in arXiv HTML; no public code/weights/data repo or LICENSE; GitHub searches 0; snapshot 4 metadata files only)")
    print("  method: >200 policies and >3M closed-loop trials on LIBERO family/RoboDojo/RoboLab/MolmoSpaces + real Franka; Wan 2.1 1.3B video-pretrained DiT + separate action DiT intermediate cross-attn + frozen RynnBrain 1.1 2B; six coupling architectures (Action Image/Fused Token/Token Sequence/MoT/Intermediate/SimpleWAM); axes role of video pretraining/video loss/future conditioning, coupling, frozen VLM, backbone vs VAE compression, DINOv2 semantic targets, sparse 7s history/2.4s future horizon; WAMology-1 1.3B recipe (8x8 VAE, frozen VLM, 3-latent history, 3 future latents stride 3, MoT)")
    print("  results (未实测): removing video loss drops RoboLab 38%->3% on DROID; removing any component costs 21.5-32.7 points on RoboLab-40; coupling architectures average Action Image 40.8/MoT 40.7/Token Sequence 39.9/Intermediate 39.5/Fused Token 38.7 vs SimpleWAM 23.0 (RoboLab-120 1.3%); frozen VLM +9.3 RL-120/+6.9 MolmoSpaces/+3.8 Molmo-CS, no gain on LIBERO-Plus/PRO/RoboDojo, +5-6% FLOPs/+57-65 ms; real Franka 80.0% with history vs 60.6% no history, DreamZero 71.3, Cosmos3-Nano 61.9, pi0.5 46.3, WAMology-1-DINO 45.0; WAMology-1 RoboLab-120 49.9%, MolmoSpaces 53.6%, Molmo-CS 26.2%, RoboDojo 23.8%, 2.5 ZFLOPs vs ~38 Praxis-1 (~15x less), RoboDojo 0.41 vs >=17.3 ZFLOPs InternW0-Delta (>=42x)")
    print("  caveats: robot manipulation only; no code/weights/data; affiliation/emails not printed; paper CC BY-SA 4.0; 8-16 GPUs/run; no LIBERO/RoboDojo/DROID/Wan/RynnBrain/GPU/CARLA run; S7/S5 WAM design evidence watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
