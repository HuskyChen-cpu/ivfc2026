#!/usr/bin/env python3
"""CPU-only CoVa paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/cova")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("CoVa (Counterfactual Value-Guided Adversarial Training in Self-Play for Robust Autonomous Driving")
    assert d["title"] == "Counterfactual Value-Guided Adversarial Training in Self-Play for Robust Autonomous Driving"
    assert d["arxiv"] == "2612.28405"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.LG" in ver and "Preprint, under review" in ver
    assert "no journal ref" in ver and "HTML 3 tables/5 figures" in ver and "arXiv nonexclusive-distrib 1.0" in ver
    assert "IEEE submission notice" in ver and "no project page/code/weights URL" in ver
    assert "GitHub exact-title/CoVa searches total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Daniel Jost", "Luca Paparusso", "Jörg Wagner", "Anna Rothenhäusler", "Raghu Rajan", "Joschka Bödecker"]
    aff = " ".join(d["affiliations"])
    assert "University of Freiburg" in aff and "jostd@informatik.uni-freiburg.de" in aff
    assert "Bosch Center for Artificial Intelligence" in aff and "luca.paparusso, joerg.wagner3" in aff
    assert "without separate HTML footnote" in aff
    pp = d["project_page"]
    assert "No project page or code/weights URL" in pp and "no external repo links" in pp and "no code-release statement" in pp
    assert "total_count 0 on 2026-12-18" in pp and "unrelated CoVAPSy-rl-autonomous-driving/COVACIEL" in pp
    assert "snapshot 4 metadata files only" in pp
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"] and "IEEE" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public CoVa code/weights repo or LICENSE found" in lic and "no code-release statement" in lic
    assert "PufferDrive/WOMD/BehaviorBench/interPlan/nuPlan" in lic and "PPO" in lic and "RARL" in lic
    deps = d["license"]["deps"]
    assert "No CoVa code/requirements/weights released" in deps and "PufferDrive GPU-batched simulator" in deps
    assert "80,000 training scenes" in deps and "2x10^9 PPO steps/variant" in deps and "3 seeds" in deps
    assert "no GPU model/count/training hours stated" in deps and "local host lacks GPU/CUDA/CARLA" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No CoVa policy weights/checkpoints released" in w and "not downloaded" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public CoVa code/weights repo or commit found" in rs
    assert "no project page/external repo link/code-release statement" in rs
    assert "total_count 0 on 2026-12-18" in rs and "snapshot 4 metadata files only" in rs
    assert "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code execution possible" in cc
    assert "no CoVa/PufferDrive/WOMD/BehaviorBench/interPlan/GPU/CUDA/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28405v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 3 and audit["paper_figures"] == 5
    assert audit["paper_html_tables"] == 3 and audit["paper_html_figures"] == 5
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "Preprint, under review" in audit["paper_comments"] and "cs.LG preprint under review" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "Bosch Center for Artificial Intelligence" in " ".join(audit["affiliations"])
    assert "No project page or code/weights URL" in audit["project_page"]
    assert "total_count 0 on 2026-12-18" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public CoVa code/weights repo found" in audit["repo_status"]
    assert "arXiv nonexclusive-distrib 1.0" in audit["repo_license"] and "IEEE submission notice" in audit["repo_license"]
    assert "PufferDrive/WOMD/BehaviorBench/interPlan/nuPlan" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no CoVa/PufferDrive/WOMD/BehaviorBench/interPlan/GPU/CUDA/CARLA run" in lc and "no caches" in lc
    assert "2612.28405v1" in source and "2612.28405" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "self-play" in pipe and "overfit to their own learned traffic conventions" in pipe and "comfort-constrained" in pipe
    assert "protagonist pi_P" in pipe and "adversary pi_A" in pipe and "PPO critic" in pipe and "target encoder" in pipe
    assert "DeltaV" in pipe and "V_{pi_P}(o_{t,j}^{(-i)}) - V_{pi_P}(o_{t,j})" in pipe
    assert "no differentiable simulator" in pipe and "RND" in pipe and "no collision bonus" in pipe
    assert "keeps its collision penalty" in pipe and "10% of training scenes" in pipe and "probe scenes" in pipe
    assert "PufferDrive" in pipe and "WOMD" in pipe and "80,000 training scenes" in pipe
    assert "2x10^9 agent steps" in pipe and "3 seeds" in pipe
    assert "[-5.1,3.1] m/s^2" in pipe and "5.6 m/s^2" in pipe and "[-3.7,2.2] m/s^2" in pipe and "4.0 m/s^2" in pipe
    ev = d["method"]["evaluation"]
    assert "BehaviorBench Interactive1k and Random1k" in ev and "1,000 scenes each" in ev
    assert "Self, IDM, pretrained PPO, non-reactive Expert log replay and style-conditioned PPO" in ev
    assert "interPlan 80 reactive scenarios" in ev and "Goal (G), Off-road (O), Collision (C), At-fault collision (AF" in ev
    assert "12 sub-scores" in ev and "SAGE/CAT/SEAL" in ev and "CounterPlay" in ev and "PDM-Closed/PDM+PPO" in ev

    mr = d["metrics_results"]
    ds = mr["dataset"]
    assert "PufferDrive GPU-batched simulator + WOMD scenes" in ds and "80,000 training scenes" in ds
    assert "2x10^9 PPO agent steps/variant" in ds and "3 seeds" in ds and "no CARLA/camera/LiDAR/radar" in ds
    assert "no GPU model/count/hours stated" in ds and "未实测" in ds
    hl = mr["headline"]
    assert "34.5% -> 9.5%" in hl and "51.1% -> 67.5%" in hl and "43.9±1.6 -> 58.3±1.0" in hl
    assert "50.8±0.5 -> 55.1±0.5" in hl and "59.0% -> 64.1%" in hl and "31.0/21.1 -> 19.7/9.9" in hl
    t1 = mr["table1_behaviorbench"]
    assert "50.8±0.5/59.0%/31.0/21.1 -> 55.1±0.5/64.1%/19.7/9.9" in t1
    assert "76.9±0.2/88.7%/4.2/1.9 -> 75.0±0.6/86.7%/3.9/1.6" in t1
    assert "43.9±1.6/51.1%/39.1/34.5 -> 58.3±1.0/67.5%/12.0/9.5" in t1
    assert "45.8±0.6/76.3%/17.0/10.4/S_cmf 16.0 -> 47.3±0.8/80.3%/14.1/7.9/16.3" in t1
    assert "PDM+PPO+CoVa 57.7±0.3/78.0/10.8/4.7" in t1
    assert "SAGE avg 52.9±0.3/61.8/19.5/9.8" in t1 and "69.4±0.1 vs CoVa full 71.5±0.7" in t1
    t2 = mr["table2_interplan"]
    assert "37.1±4.4/70.2±2.0 -> Comfort PPO+CoVa 47.8±2.3/87.9±2.9" in t2
    assert "42.1±0.9/85.0±2.3" in t2 and "42.6±0.7/97.9±1.4" in t2
    t3 = mr["table3_ablation"]
    assert "Self-play 50.8±0.5/69.4±0.1" in t3
    assert "DeltaV without collision penalty 51.7±1.0/69.6±0.2" in t3
    assert "DeltaV + collision penalty 54.4±0.4/70.9±0.2" in t3
    assert "RND 55.1±0.5/71.5±0.7" in t3 and "collision penalty critical, RND small gain" in t3
    lim = mr["limitations"]
    assert "attribution surrogate not causal" in lim and "off-distribution" in lim and "critic blind spots" in lim
    assert "slightly lower performance" in lim and "adversary realism not evaluated" in lim
    assert "no code/weights/License" in lim and "no GPU model/count/training hours stated" in lim
    assert "bicycle model" in lim and "no CARLA/camera/LiDAR/radar/real-world" in lim and "未实测" in lim

    ca = d["code_audit"]
    assert "No public CoVa code/weights/policy checkpoint repo or project page found" in ca["repo_check"]
    assert "no external repo link/code-release statement" in ca["repo_check"]
    assert "total_count 0 on 2026-12-18" in ca["repo_check"] and "CoVAPSy-rl-autonomous-driving/COVACIEL" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no CoVa/PufferDrive/WOMD/BehaviorBench/interPlan/GPU/CUDA/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "arXiv nonexclusive-distrib 1.0" in ln and "IEEE submission notice" in ln
    assert "no CoVa code/weights repo or LICENSE" in ln and "PufferDrive/WOMD/BehaviorBench/interPlan/nuPlan" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public CoVa code/weights/policy checkpoint repo or LICENSE" in comp["blockers"][0]
    assert "no project page/external repo link/code-release statement" in comp["blockers"][0]
    assert "PufferDrive GPU-batched + WOMD/BehaviorBench/interPlan bicycle-model simulation only" in comp["blockers"][1]
    assert "no CARLA/CARLA 0.9.15/0.9.16/Bench2Drive/fixed-rig 6V/S5/LEAD" in comp["blockers"][1]
    assert "no camera/LiDAR/radar/real-world" in comp["blockers"][1]
    assert "PufferDrive/WOMD/BehaviorBench/interPlan data" in comp["blockers"][2]
    assert "2x10^9 PPO steps/variant x 3 seeds over 80,000 scenes" in comp["blockers"][2]
    assert "no GPU model/count/training hours stated" in comp["blockers"][2]
    assert "attribution surrogate not causal" in comp["blockers"][3] and "off-distribution" in comp["blockers"][3]
    assert "critic blind spots/RND small gain" in comp["blockers"][3]
    assert "slight drop vs self-convention PPO traffic" in comp["blockers"][3]
    assert "adversary realism not evaluated" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"] and "SafeDriveVLA fallback" in comp["s7_role"]
    assert "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: CoVa paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.28405v1 (2026-12-17, cs.LG, Preprint under review, no journal ref, HTML 3 tables/5 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0 + IEEE submission notice; 6 authors University of Freiburg/Bosch Center for AI; no project page/code/weights URL, no external repo link, GitHub searches 0; snapshot 4 metadata files only)")
    print("  method: PufferDrive GPU-batched + WOMD; protagonist pi_P/adversary pi_A PPO co-training with separate critics/target encoder; mask adversary i in protagonist j observation -> DeltaV=V(o^-i)-V(o) dense pair-specific pressure; adversary reward r_drive + beta*DeltaV + lambda*RND (no collision bonus, keeps collision penalty); beta adapted to EMA collision rate vs 10% non-adversary probe scenes; 80,000 scenes/2x10^9 PPO steps/variant/3 seeds; BehaviorBench Interactive1k/Random1k + interPlan 80 scenarios")
    print("  results (paper HTML v1, 未实测): constrained IDM at-fault collision 34.5% -> 9.5% (goal 51.1% -> 67.5%, score 43.9±1.6 -> 58.3±1.0); all-traffic avg 50.8±0.5 -> 55.1±0.5, goal 59.0% -> 64.1%, C/AF 31.0/21.1 -> 19.7/9.9; self-PPO score 76.9 -> 75.0; classic avg 45.8 -> 47.3; interPlan constrained 37.1±4.4/70.2±2.0 -> 47.8±2.3/87.9±2.9; ablation DeltaV+CP 54.4/70.9 vs no CP 51.7/69.6, RND 55.1/71.5")
    print("  caveats: DeltaV attribution surrogate not causal/off-distribution, critic blind spots, RND small gain, slight drop vs self-convention PPO traffic, adversary realism not evaluated; PufferDrive+WOMD/BehaviorBench/interPlan bicycle-model simulation only (no CARLA/camera/LiDAR/radar/real-world); no GPU model/count/training hours; no code/weights/License; S7/S5 self-play overfitting/adversarial-training watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
