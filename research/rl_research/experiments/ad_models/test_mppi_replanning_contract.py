#!/usr/bin/env python3
"""CPU-only Sampling-Based Motion Replanning paper/HTML v1/GitHub-search metadata contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/mppi_replanning")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("Sampling-Based Motion Replanning")
    assert d["title"] == "Sampling-Based Motion Replanning for End-to-End Autonomous Driving"
    assert d["arxiv"] == "2612.26754"
    assert "v1" in d["version"] and "2026-12-16" in d["version"] and "cs.RO" in d["version"] and "eess.SY" in d["version"]
    assert "6 pages, 2 figures, 5 tables" in d["version"] and "HTML 2 figures/5 tables" in d["version"]
    assert "no journal ref" in d["version"] and "PDF not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"] and "no code/data/weights link" in d["version"]
    assert "GitHub exact-title search 0" in d["version"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Yuhong Jiang" and d["authors"][-1] == "Ruihai Ma"
    aff = " ".join(d["affiliations"])
    assert "Tsinghua University" in aff and "School of Vehicle and Mobility" in aff
    assert "State Key Laboratory of Intelligent Green Vehicle and Mobility" in aff
    assert d["project_page"].startswith("none")
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "No code/weights/data repo found" in d["license"]["repo"] and "total_count 0" in d["license"]["repo"]
    assert "NAVSIM-v1 navtest 12,146 scenes" in d["license"]["deps"] and "frozen DrivoR" in d["license"]["deps"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No weights/checkpoints/code/data released" in d["weights"]["available"]
    assert "12 external planners" in d["weights"]["available"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] == "none found"
    assert "snapshot 4 metadata files only" in d["code"]["release_scope"]
    assert "no code/ or cpu_check_output.txt" in d["code"]["release_scope"]
    assert "4 metadata files only" in d["code"]["cpu_check"] and "no GPU/CUDA/CARLA" in d["code"]["cpu_check"]

    assert audit["arxiv"] == "2612.26754v1" and audit["paper_date"] == "2026-12-16"
    assert audit["paper_pages"] == 6 and audit["paper_tables"] == 5 and audit["paper_figures"] == 2
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["authors"] == d["authors"] and audit["project_page"] == "none" and audit["repo_link"] == "none"
    assert audit["repo_verified"] is False and audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "total_count 0" in audit["repo_status"]
    assert "Snapshot 4 metadata files only" in audit["local_code_check"]
    assert "2612.26754v1" in source and "2612.26754" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()

    pipe = d["method"]["pipeline"]
    assert "training-free" in pipe.lower() and "kinematic bicycle" in pipe and "MPPI" in pipe
    assert "N=256" in pipe and "K=3" in pipe and "rho=0.55" in pipe and "T=0.016" in pipe
    assert "tau*=argmin" in pipe or "tau_0 preferred on ties" in pipe

    mr = d["metrics_results"]
    assert "12,146" in mr["dataset"] and "136" in mr["dataset"] and "RTX 3090" in mr["dataset"]
    assert "no CARLA0.9.16/Bench2Drive0.0.4/fixed-rig6V/S5/LEAD" in mr["dataset"]
    assert "L=3.089 m" in mr["table1_params"] and "delta_max=0.5 rad" in mr["table1_params"] and "N=256" in mr["table1_params"]
    t2 = mr["table2_pdms"]
    assert "TransFuser 83.41 / 91.40 / 92.11 / +8.70" in t2
    assert "DiffusionDrive 90.41 / 92.19 / 92.46 / +2.05" in t2
    assert "DrivoR 94.65 / 94.92 / 95.27 / +0.62" in t2
    assert "12 planners" in t2 and "0.64" in t2
    t3 = mr["table3_sampling_space"]
    assert "94.35 / 7.38%" in t3 and "94.90 / 6.91%" in t3 and "95.27 / 0.00%" in t3
    t4 = mr["table4_sources"]
    assert "45.6%" in t4 and "15.4%" in t4 and "10.3%" in t4 and "28.7%" in t4
    t5 = mr["table5_budget"]
    assert "256x3 (768): 92.11, 1.94 / 95.27, 2.66" in t5
    assert "1024x3 (3,072): 91.94, 2.67 / 95.16, 4.43" in t5
    assert "RTX 3090" in t5 and "backbone feature extraction excluded" in t5
    lim = mr["limitations"]
    assert "No dedicated Limitations section" in lim and "NAVSIM-v1 navtest" in lim
    assert "overfit" in lim and "no closed-loop/reactive/CARLA/real-vehicle validation" in lim
    assert "no code/weights/checkpoints/data released" in lim and "no LiDAR/radar/sensor-fusion/6V/S5" in lim

    ca = d["code_audit"]
    assert "No official repository found" in ca["repo_check"] and "total_count 0" in ca["repo_check"]
    assert ca["contents"].startswith("Snapshot 4 metadata files only")
    assert "no weights/data/PDF downloaded" in ca["contents"]
    assert "no code/weights/data license found" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No public code/weights/checkpoints/scorer/NAVSIM data" in comp["blockers"][0]
    assert "NAVSIM-v1 navtest" in comp["blockers"][1] and "DrivoR scorer" in comp["blockers"][1]
    assert "no closed-loop/CARLA0.9.16/Bench2Drive0.0.4" in comp["blockers"][2]
    assert "frozen-scorer optimization/overfitting risk" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists()

    print("OK: Sampling-Based Motion Replanning paper/HTML v1/GitHub-search metadata contract check (CPU only).")
    print("  arXiv 2612.26754v1 (2026-12-16, cs.RO+eess.SY, 6 pages/2 figures/5 tables, no journal ref, HTML 2 figures/5 tables, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 6 authors Yuhong Jiang/Junzhi Zhang/Shijie Zhao/Xinhan Li/Chengkun He/Ruihai Ma, Tsinghua University; no code/GitHub/project link, GitHub exact-title search 0; snapshot 4 metadata files only, no code/ or cpu_check_output.txt)")
    print("  method: training-free MPPI post-processing for E2E planners — warm start from predicted 8x0.5s=4s trajectory; kinematic bicycle L=3.089m, a in [-4,2.4], delta +/-0.5 rad, K=3 rounds, N=256 paired AR(1) perturbations rho=.55, sigma_a=.65, sigma_r=.035, delta init atan(L*r/v) with v_min=3; frozen DrivoR scorer with cached features S=log[pNC*pDAC*(5pTTC+5pEP+2pC)], J=S(tau0)-S(tau), softmax T=.016, update U+=sum w_i dU_i; pool tau0+round rollouts, re-evaluate and argmin with tau0 tie preference")
    print("  results (paper HTML v1, 未实测): NAVSIM-v1 navtest 12,146 scenes/136 logs, RTX 3090, 12 planners all improved: TransFuser 83.41->92.11 (+8.70), LTF 84.15->92.04 (+7.89), MeanFuser 89.03->93.06, GoalFlow 90.13->93.22, DiffusionDrive 90.41->92.46, ManeuverFlow 90.51->93.47, WoTE 88.22->92.55, PDM-Closed 89.99->92.66, Hydra-MDP 90.84->93.42, iPad 91.79->94.03, RAP-DINO 93.81->94.73, DrivoR 94.65->95.27 (+0.62); sampling space DrivoR (a,delta) 95.27/0% CVR vs (a,r) 94.90/6.91% vs (X,Y,psi) 94.35/7.38%; source original 45.6%/R1 15.4%/R2 10.3%/R3 28.7%; 256x3 1.94ms TransFuser/2.66ms DrivoR (cached features, backbone excluded)")
    print("  caveats: no dedicated Limitations; only open-loop non-reactive NAVSIM-v1 with frozen DrivoR/PDM proxy scorer; no closed-loop/reactive/CARLA0.9.16/B2D0.0.4/real vehicle; may overfit scorer; fixed hyperparams/kinematic bicycle; no code/weights/data/checkpoints; no LiDAR/radar/6V/S5/LEAD; S7/S5 trajectory post-processing watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
