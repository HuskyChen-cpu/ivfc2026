#!/usr/bin/env python3
"""CPU-only EMCoP paper/HTML v1 + official GitHub code snapshot contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/emcop")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("EMCoP (Efficient Multi-Task Cooperative Perception")
    assert d["title"] == "EMCoP: Efficient Multi-Task Cooperative Perception"
    assert d["arxiv"] == "2612.29142"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.CV primary + cs.LG + cs.RO" in ver
    assert "no comments field" in ver and "no journal ref" in ver
    assert "HTML 19 tables/8 figures" in ver and "paper CC BY 4.0" in ver
    assert "UCR-Vision-and-Learning-Group/EMCoP" in ver and "Apache-2.0" in ver
    assert "d637ec0e907338cf34e895021195b602ee7f7aa7" in ver
    assert "snapshot root 6 + code/ 74 files/1,177,931B" in ver and "HF weights not downloaded/unverified" in ver
    assert d["authors"] == ["Advait Gupta", "Hasin Us Sami", "Basak Guler", "Hang Qiu", "Srikanth Krishnamurthy", "Amit Roy-Chowdhury"]
    assert d["affiliations"] == ["University of California, Riverside"]
    pp = d["project_page"]
    assert "https://ucr-vision-and-learning-group.github.io/EMCoP" in pp and "HTTP 200" in pp
    assert "https://github.com/UCR-Vision-and-Learning-Group/EMCoP" in pp
    assert "https://huggingface.co/UCR-VLG/EMCoP" in pp and "unreachable" in pp
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "Apache-2.0" in d["license"]["repo"] and "Apache-2.0" in d["license"]["repo"]
    assert "no separate weight license verified" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "Python 3.10/PyTorch 2.7.1/torchvision 0.22.1/CUDA 12.8" in deps
    assert "requirements.txt 21 entries (17 exact pins + 4 bounded ranges" in deps
    assert "coperception/coperception commit 7513a795" in deps and "tasl-lab/CMP commit de0f8390" in deps
    assert "local host lacks GPU/CUDA/torch/shapely/nuscenes" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No weight files in repo tree" in w and "huggingface.co/UCR-VLG/EMCoP" in w
    assert "checkpoints/SHA256SUMS 7 entries" in w and "rules.json f24ec27f" in w
    assert "HF API unreachable/timeout" in w and "weight license unverified" in w
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/UCR-Vision-and-Learning-Group/EMCoP"
    assert d["code"]["commit"] == "d637ec0e907338cf34e895021195b602ee7f7aa7"
    rs = d["code"]["release_scope"]
    assert "10 commits; 0 releases/0 tags" in rs and "7 stars/0 forks" in rs
    assert "snapshot root 6 files" in rs and "code/ 74 files/1,177,931B" in rs
    assert "45 Python/5,992 lines" in rs and "full tracked tree without .git metadata" in rs
    cc = d["code"]["cpu_check"]
    assert "45/45 Python AST OK" in cc and "bash -n scripts/setup_dependencies.sh OK" in cc
    assert "4 JSON parsed" in cc and "requirements 21 entries" in cc
    assert "rules.json SHA-256 matches" in cc and "pure module import smoke 9/10" in cc
    assert "tests test_release/test_training AST OK but not run" in cc
    assert "no torch/GPU/CUDA/CARLA/V2X-Sim/weights run" in cc and "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.29142v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 19 and audit["paper_figures"] == 8
    assert audit["paper_html_tables"] == 19 and audit["paper_html_figures"] == 8
    assert audit["paper_license"] == "CC BY 4.0"
    assert "No comments field" in audit["paper_comments"] and "cs.RO" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and audit["affiliations"] == d["affiliations"]
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True
    assert audit["commit"] == d["code"]["commit"]
    assert "Apache-2.0" in audit["repo_license"] and "CC BY 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "45/45 Python AST pass" in lc and "splits 79/10/10 disjoint" in lc
    assert "rules.json 2 rules + SHA-256 match" in lc and "test_emcop_contract.py passes" in lc
    assert "2612.29142v1" in source and "2612.29142" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "V2X-Sim vehicle-only" in pipe and "up to 5 vehicles/scene, no camera images" in pipe
    assert "DiscoNet detection/segmentation + CMP motion predictor" in pipe
    assert "3 s horizon, 15 positions at 0.2 s" in pipe
    assert "single recurrent PPO policy" in pipe or "One recurrent PPO policy (EMCoP-RL)" in pipe
    assert "26-d scene vector" in pipe and "GRU 26->128" in pipe
    assert "rate in {0,.25,.5,.75,1}" in pipe and "k=G_s*rho groups" in pipe
    assert "280,338 params" in pipe and "critic 218,883" in pipe
    assert "alpha=.90" in pipe and "delta_C=.01" in pipe
    assert "120 trials" in pipe and "2 rules in checkpoints/rules.json" in pipe and "action [6,3]" in pipe
    assert "GPT-6 Astra" in pipe and "not needed for released evaluation" in pipe
    ev = d["method"]["evaluation"]
    assert "79 train/10 val/10 test scenes" in ev and "10 scenes and 850 valid 3 s planning windows" in ev
    assert "simulated task-message delivery delays U[0,300) ms" in ev
    assert "retained gain (% of local-only->all-on ADE improvement)" in ev and "communication volume (% of all-on bytes)" in ev
    assert "Closed-loop CARLA subset: 18 scenarios in Town01/Town03/Town04/Town05" in ev
    assert "CARLA version not stated in HTML" in ev

    mr = d["metrics_results"]
    assert "V2X-Sim vehicle-only (79 train/10 val/10 test scenes" in mr["dataset"]
    assert "18 CARLA closed-loop scenarios" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_task_sharing"]
    assert "Det 125.84/33.30/16.30/0.6883/11.06" in t1
    assert "Seg 251.67/66.60/38.63/0.6658/11.06" in t1
    assert "Motion 0.33/0.09/-6.37/0.7111/11.06" in t1
    assert "All three 377.90/100.00/100.00/0.6039/6.47" in t1
    t2 = mr["table2_main"]
    assert "Local-only 0.00/0.00/0.7047/11.41" in t2 and "All-on 100.00/100.00/0.6039/6.47" in t2
    assert "Where2comm 49.84/86.13/0.6179/9.18" in t2 and "CooperTrim 86.83/92.39/0.6116/7.88" in t2
    assert "Independent PPO 33.47/29.17/0.6753/11.06" in t2
    assert "EMCoP-RL 32.88/93.12/0.6109/8.59" in t2 and "EMCoP 26.61/92.44/0.6116/8.35" in t2
    t3 = mr["table3_closed_loop_carla"]
    assert "EMCoP-RL 1.65/1/18/83.16" in t3 and "Where2comm 1.72/1/18/273.50" in t3
    assert "CooperTrim 2.10/1/18/223.57" in t3 and "When2com 1.85/3/18/733.62" in t3
    assert "Who2com 2.04/3/18/366.92" in t3 and "CARLA version not stated" in t3
    t4 = mr["table4_ablations"]
    assert "EMCoP 26.61/92.44/8.35" in t4 and "EMCoP-RL 32.88/93.12/8.59" in t4
    assert "Spatial groups 12.94/22.96/10.71" in t4 and "Whole messages 41.64/33.31/11.29" in t4
    assert "w/o ADE reward 50.70/89.69/8.71" in t4 and "w/o collision reward 32.67/90.63/8.71" in t4
    t5 = mr["table5_causal_speed"]
    assert "Local-only 0.00/0.00/12.12" in t5 and "EMCoP 26.62/91.97/9.41" in t5
    t6 = mr["table6_task_quality"]
    assert "Local task outputs 44.25/34.35/3.91/2.105/3.112" in t6
    assert "EMCoP-RL 58.67/41.11/14.69/3.122/5.221" in t6 and "All-on 60.17/41.49/19.48/3.158/5.364" in t6
    t7 = mr["table7_rate_ade"]
    assert "CoDriving 391.27 Mbps/1.1474 m" in t7 and "EMCoP 100.54/0.6116" in t7
    t8 = mr["table8_frozen_planner"]
    assert "CoDriving 103.28/0.6334/70.75/9.18" in t8 and "EMCoP-RL 32.88/0.6109/93.12/8.59" in t8
    t10 = mr["table10_planner_transfer"]
    assert "93.12%/94.62%/92.87%" in t10 and "32.88% volume" in t10
    lim = mr["limitations"]
    assert "No dedicated limitations section in HTML" in lim and "vehicle-only V2X-Sim (no camera images)" in lim
    assert "same-frame controller input/decision assumption" in lim
    assert "CARLA closed-loop only 18 scenarios/route tracking, version not stated" in lim
    assert "no CARLA0.9.15/0.9.16/Bench2Drive/fixed-rig6V/S5/LEAD" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "Official GitHub https://github.com/UCR-Vision-and-Learning-Group/EMCoP verified Apache-2.0" in ca["repo_check"]
    assert "d637ec0e907338cf34e895021195b602ee7f7aa7" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot root 6 files")
    assert "code/ 74 files/1,177,931B" in ca["contents"] and "no weights/data/third_party deps" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "45/45 Python AST pass" in tr and "tests/test_release.py + tests/test_training.py AST pass but not run" in tr
    assert "no GPU/CUDA/CARLA/V2X-Sim/weights/data run" in tr and "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Repo Apache-2.0 LICENSE 11,357B" in ln and "paper CC BY 4.0" in ln
    assert "weight license unverified" in ln and "V2X-Sim 2.0/CoPerception/DiscoNet/CMP/AB3DMOT" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is True and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "V2X-Sim vehicle-only cooperative perception" in comp["blockers"][0]
    assert "Closed-loop CARLA only 18 scenarios" in comp["blockers"][1]
    assert "HF weights not downloaded/verified" in comp["blockers"][2] and "未实测" in comp["blockers"][2]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code_files = [p for p in (REPO / "code").rglob("*") if p.is_file()]
    assert len(code_files) == 74 and sum(p.stat().st_size for p in code_files) == 1177931
    py_files = [p for p in code_files if p.suffix == ".py"]
    assert len(py_files) == 45 and sum(len(p.read_text().splitlines()) for p in py_files) == 5992
    assert not any(p.suffix in {".pt", ".pth", ".ckpt", ".safetensors", ".bin", ".onnx"} for p in code_files)
    assert not any(p.suffix in {".zip", ".tar", ".gz"} for p in code_files)
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))
    assert "d637ec0e907338cf34e895021195b602ee7f7aa7" in commits and "commits (latest first; 10 total)" in commits
    assert "Snapshot code/" in cpu or "snapshot code/" in cpu
    assert "45/45 OK" in cpu and "rules.json sha256=f24ec27f7f1bc571b8e294197aa5e8763c0ab3c41ffb4b46fe4c823e745a82bc matches=True" in cpu
    assert "import FAIL: emcop.layouts ModuleNotFoundError No module named 'torch'" in cpu
    assert "no __pycache__/.pyc/.pytest_cache" in cpu

    print("OK: EMCoP paper/HTML v1 + official GitHub code snapshot contract check (CPU only).")
    print("  arXiv 2612.29142v1 (2026-12-17, cs.CV+cs.LG+cs.RO, HTML 19 tables/8 figures, paper CC BY 4.0; 6 authors UC Riverside; project page HTTP 200; repo UCR-Vision-and-Learning-Group/EMCoP Apache-2.0 commit d637ec0e..., 10 commits/0 releases/0 tags, 7 stars/0 forks; snapshot root 6 + code/ 74 files/1,177,931B)")
    print("  method: V2X-Sim vehicle-only cooperative perception (detection/segmentation/motion) + single PPO policy EMCoP-RL (rate/group selection per peer/task, 280,338 actor params, byte+ADE+collision rewards, alpha=.90/delta_C=.01) + 2 update-skipping rules; frozen DiscoNet/CMP/AB3DMOT/planner 3 s@0.2 s; 18 CARLA closed-loop scenarios route-tracking subset")
    print("  results (未实测): EMCoP 26.61% volume/92.44% retained gain/0.6116 m ADE/8.35% collision; EMCoP-RL 32.88%/93.12%/0.6109 m/8.59%; Local 0/0/.7047/11.41, All-on 100/100/.6039/6.47, CooperTrim 86.83/92.39/.6116/7.88, Independent PPO 33.47/29.17/.6753/11.06; 18 CARLA EMCoP-RL 1.65 m/1/18/83.16 Mbps; HF weights not downloaded/unverified")
    print("  caveats: vehicle-only V2X-Sim (no camera), same-frame controller assumption, frozen models/planner, CARLA 18 scenarios/version unstated; local deps missing/tests not run; no B2D/fixed-rig6V/S5/LEAD; S7/S5 multi-task cooperative perception/planning-feedback sharing/update-skipping/CARLA route-tracking watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
