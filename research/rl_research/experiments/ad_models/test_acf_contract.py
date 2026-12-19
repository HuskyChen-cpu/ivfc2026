#!/usr/bin/env python3
"""CPU-only ACF+FR paper/HTML v1/GitHub search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/acf")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("ACF + FR (Agent-Centric Flow scene initializer + Future-Replacement credit")
    assert d["title"] == "Agent-Centric Scene Initialization and Future-Replacement Policy Optimization for Realistic Traffic Simulation"
    assert d["arxiv"] == "2612.28604"
    ver = d["version"]
    assert "v1" in ver and "submitted 2026-12-17" in ver and "cs.RO" in ver
    assert "no comments field" in ver and "no journal ref" in ver
    assert "HTML 5 tables/9 figures" in ver and "Tables I-V; Figs. 1-9" in ver
    assert "paper CC BY 4.0" in ver and "no own project/code/weights URL" in ver
    assert "GitHub searches total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert d["authors"] == ["Ke Guo", "Chen Lv"]
    aff = " ".join(d["affiliations"])
    assert "Nanyang Technological University, Singapore" in aff and "HTML does not print emails" in aff
    pp = d["project_page"]
    assert "No project page or own code/weights URL" in pp
    assert "Waymo Open Dataset sim-agents metrics GitHub" in pp and "Muon optimizer blog" in pp
    assert "2026-12-18 GitHub" in pp and "total_count 0; snapshot 4 metadata files only" in pp
    assert "CC BY 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "No public ACF/FR code/weights repo or LICENSE found" in lic
    assert "WOMD/Waymo Sim Agents/Scenario Generation 2025" in lic and "SMART/CAT-K/smart tokenizer" in lic
    deps = d["license"]["deps"]
    assert "No ACF/FR code/requirements/weights released" in deps
    assert "RTX 5090" in deps and "~25 GPU-hours BC, 9+14 GPU-hours FR fine-tuning" in deps
    assert "local host lacks GPU/CUDA/WOMD/JAX/CARLA" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No ACF/FR weights/checkpoints released" in w and "not downloaded" in w
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    rs = d["code"]["release_scope"]
    assert "No public ACF/FR code/weights repo or project page" in rs
    assert "Waymo Open Dataset sim_agents_metrics GitHub and a Muon blog" in rs
    assert "2026-12-18 GitHub" in rs and "total_count 0; snapshot 4 metadata files only" in rs
    assert "no cpu_check_output.txt" in rs
    cc = d["code"]["cpu_check"]
    assert "4 metadata files only" in cc and "no code execution possible" in cc
    assert "no ACF/FR/WOMD/JAX/GPU/CARLA run" in cc and "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.28604v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 5 and audit["paper_figures"] == 9
    assert audit["paper_html_tables"] == 5 and audit["paper_html_figures"] == 9
    assert audit["paper_license"] == "CC BY 4.0"
    assert "No comments field" in audit["paper_comments"] and "cs.RO" in audit["paper_venue"]
    assert audit["authors"] == d["authors"] and "Nanyang Technological University" in " ".join(audit["affiliations"])
    assert "No project page or own code/weights URL" in audit["project_page"]
    assert "2026-12-18 GitHub" in audit["project_page"] and "total_count 0" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public ACF/FR code/weights repo or project page" in audit["repo_status"]
    assert "CC BY 4.0" in audit["repo_license"] and "WOMD/Waymo Sim Agents/Scenario Generation 2025" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Snapshot 4 metadata files only" in lc and "no code/ or cpu_check_output.txt/commits.txt" in lc
    assert "no ACF/FR/WOMD/JAX/GPU/CARLA run" in lc and "no caches" in lc
    assert "2612.28604v1" in source and "2612.28604" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "Agent-Centric Flow (ACF) for scene initialization plus Future-Replacement (FR) credit" in pipe
    assert "flow matching on physical states directly (no latent code)" in pipe
    assert "6 layers, width 256, 14.7M trainable parameters, 16 NFE" in pipe
    assert "Hungarian algorithm" in pipe and "collision guidance on physical states" in pipe
    assert "PufferDrive" not in pipe  # this is the ACF+FR paper, not PufferDrive/CoVa
    assert "replace the acting agent's future statistics" in pipe
    assert "No critic or additional resimulation" in pipe
    assert "SMART-FR fine-tuned 40K updates" in pipe and "ACF-SMART-FR starts from SMART-FR" in pipe
    assert "one RTX 5090" in pipe and "~25 GPU-hours" in pipe
    ev = d["method"]["evaluation"]
    assert "WOMD: 486,995 training scenes" in ev and "44K validation and 44K test scenes" in ev
    assert "SD2048: 2,048 scenes" in ev and "Random8192: 8,192 random scenes" in ev
    assert "Chamfer" not in ev
    assert "RMM uses separate histograms per feature/evaluated agent over G=32 rollouts/scene" in ev
    assert "2025 Waymo Sim Agents test leaderboard" in ev and "2025 Waymo Scenario Generation test set" in ev

    mr = d["metrics_results"]
    ds = mr["dataset"]
    assert "WOMD 486,995 train scenes, ~44K val/test" in ds and "SD2048" in ds and "Random8192" in ds
    assert "RTX 5090 BC ~25 GPU-hours, FR 9+14 GPU-hours, ~11 ms/scene rollout" in ds
    assert "no ACF/FR/WOMD/GPU run locally; all numbers 未实测" in ds
    t1 = mr["table1_sd2048"]
    assert "ACF (14.7M params, NFE 16): initial collision 0.02%, off-road 1.20%" in t1
    assert "Kin 0.4891, Int 0.7755, Map 0.8311, SG-RMM 0.7377" in t1
    assert "Path Diffuser (0.9M, NFE10) 27.12%/2.32%/0.4758/0.6579/0.8100/0.6747" in t1
    assert "VectorWorld mean-flow (648M,6) 12.15/5.46/0.4794/0.7109/0.8036/0.6970" in t1
    assert "VectorWorld diffusion (667M,200) 4.66/2.62/0.4783/0.7560/0.8178/0.7221" in t1
    assert "Scenario Dreamer (647M,200) 5.55/2.53/0.4806/0.7574/0.8188/0.7236" in t1
    assert "45x fewer parameters and 12.5x fewer NFEs" in t1
    t2 = mr["table2_ablation"]
    assert "w/o agent-centric edges 0.04/8.08/0.7166" in t2
    assert "w/o ego edges 0.02/3.47/0.7298" in t2
    assert "w/o noise matching 0.03/1.44/0.7362" in t2
    assert "w/o collision guidance 5.03/0.97/0.7311" in t2
    assert "ACF 0.02/1.20/0.7377" in t2
    t3 = mr["table3_sim_agents"]
    assert "SMART-FR 0.7890 (highest at submission)" in t3 and "Flow-ERD 0.7880" in t3
    assert "SMART-tiny-DecompGAIL 0.7864" in t3 and "TrajTok 0.7852" in t3
    assert "SMART-FR gains 0.0079 collision likelihood over Flow-ERD" in t3
    assert "minADE 1.3405 m" in t3
    t4 = mr["table4_scenario_generation"]
    assert "ACF-SMART-FR 0.5271/0.7443/0.6120/0.6546" in t4
    assert "UniTSG 0.5415/0.7378/0.6288/0.6604" in t4
    assert "SimFormer 0.5416/0.7417/0.6293/0.6623" in t4
    assert "third overall behind UniTSG and SimFormer" in t4
    t5 = mr["table5_random8192"]
    assert "logged initial scenes BC 0.6739/0.5376/0.7630/0.6373" in t5
    assert "SMART-FR 0.6753/0.5377/0.7650/0.6385" in t5
    assert "ACF-generated initial scenes: BC 0.6519/0.5250/0.7406/0.6104" in t5
    assert "FR improves RMM +0.00497 over BC (3 seeds)" in t5
    assert "MLOO recovers 81% and Per-agent FR 92%" in t5
    lim = mr["limitations"]
    assert "raw FR gradient estimate can be biased" in lim and "only selected traffic features" in lim
    assert "one dataset (WOMD)" in lim and "remain untested" in lim
    assert "no public ACF/FR code/weights/project page" in lim and "no ACF/FR/WOMD/JAX/GPU/CARLA run" in lim
    assert "未实测" in lim

    ca = d["code_audit"]
    assert "No public ACF/FR code/weights repo or project page" in ca["repo_check"]
    assert "Waymo Open Dataset sim_agents_metrics GitHub and a Muon optimizer blog" in ca["repo_check"]
    assert "2026-12-18 GitHub" in ca["repo_check"] and "total_count 0; snapshot" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no code/, no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "4 metadata files only" in tr and "no code available to run" in tr
    assert "no ACF/FR/WOMD/JAX/GPU/CARLA run" in tr and "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper CC BY 4.0" in ln and "no ACF/FR repo/weights/LICENSE" in ln
    assert "WOMD/Waymo benchmarks/SMART/CAT-K/VectorWorld" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public ACF/FR code/weights/data repo or LICENSE" in comp["blockers"][0]
    assert "Offline WOMD traffic simulation" in comp["blockers"][1]
    assert "not a CARLA0.9.15/0.9.16/Bench2Drive/fixed-rig6V+5radar/S5/LEAD ego sensor policy" in comp["blockers"][1]
    assert "Requires WOMD data, SMART-family policy/tokenizer" in comp["blockers"][2]
    assert "RTX5090 ~25 GPU-hours BC + 9/14 GPU-hours FR" in comp["blockers"][2]
    assert "FR raw gradient can be biased" in comp["blockers"][3] and "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: ACF+FR paper/HTML v1/GitHub search metadata contract check (CPU only).")
    print("  arXiv 2612.28604v1 (2026-12-17, cs.RO, no comments/journal ref, HTML 5 tables/9 figures, PDF not downloaded, paper CC BY 4.0; 2 authors Nanyang Technological University; no own project/code/weights URL, external links only Waymo sim-agents metrics GitHub + Muon blog, GitHub searches total_count 0; snapshot 4 metadata files only)")
    print("  method: ACF agent-centric flow matching on physical states (no latent code; own-frame clean pose; neighbors <=60m/map <=30m/ego edge; 6 layers/256/14.7M/16 NFE; Hungarian matching; collision guidance; 16 epochs Muon); FR per-action credit replaces acting agent future stats with mean over G-1 rollouts, closed-form RMM/SG-RMM, no critic/resimulation; SMART-FR/ACF-SMART-FR policy fine-tuning")
    print("  results (未实测): SD2048 ACF initial collision 0.02%/off-road 1.20%/closed-loop SG-RMM 0.7377 vs Path Diffuser 27.12%/2.32%/.6747, Scenario Dreamer 5.55%/2.53%/.7236; Waymo Sim Agents test SMART-FR RMM 0.7890 highest vs Flow-ERD 0.7880; Scenario Generation ACF-SMART-FR SG-RMM 0.6546 (step-by-step first, third overall); Random8192 FR +0.00497 over BC (3 seeds)")
    print("  caveats: FR raw gradient biased; selected realism features only; single dataset WOMD/short scenarios/given maps+agent counts; no code/weights/data/License; no CARLA/S5/LEAD; S7/S5 traffic simulation initialization/FR credit/RMM evaluation watchlist; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
