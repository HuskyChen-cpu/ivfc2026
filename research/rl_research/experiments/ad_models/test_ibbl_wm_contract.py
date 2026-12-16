#!/usr/bin/env python3
"""CPU-only IBBL-WM paper/HTML metadata/license contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/ibbl_wm")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "IBBL-WM (Information Bottleneck Encoded Bidirectional Latent World Model)"
    assert d["title"] == "Information Bottleneck Encoded Bidirectional Latent World Model for Predictive Control"
    assert d["arxiv"] == "2612.08855"
    assert "v1" in d["version"] and "2026-12-05" in d["version"] and "cs.LG only" in d["version"]
    assert "no comments/journal reference" in d["version"]
    assert "8 numbered tables I-VIII/6 figures" in d["version"]
    assert "PDF not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"] and "paper-only no code/weights/data" in d["version"]
    assert "no venue/journal reference/acceptance" in d["venue"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Xuemin Hu" and d["authors"][-1] == "Long Chen"
    assert any("Hubei University" in a for a in d["affiliations"])
    assert any("Worcester Polytechnic Institute" in a for a in d["affiliations"])
    assert any("Chinese Academy of Sciences" in a for a in d["affiliations"])
    assert any("Xi'an Jiaotong University" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "no public repo/project/code/weights/data URL found" in d["license"]["repo"]
    assert "GitHub exact-title search 0" in d["license"]["repo"]
    assert "no root LICENSE verified" in d["license"]["repo"]
    assert "TD-MPC-based model-based RL" in d["license"]["deps"]
    assert "beta_IBE=0.5" in d["license"]["deps"]
    assert "no CARLA version specified" in d["license"]["deps"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only HTML/abs metadata audit" in d["code"]["release_scope"]
    assert "snapshot 4 metadata files" in d["code"]["release_scope"]
    assert "no code to execute" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "no public code/weights/checkpoints found" in d["weights"]["available"]
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["project_page"] is None and audit["repo_license"].startswith("no public repo/code/weights/data found")
    assert audit["paper_tables"] == 8 and audit["paper_figures"] == 6
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2612.08855v1" in source and "8 numbered tables I–VIII/6 figures" in source
    assert "未实测" in source and "未实测" in abstract
    assert "does not change" in abstract and "does not change" in source
    assert "watchlist" in abstract.lower() and "watchlist" in source.lower()
    assert "??" not in json.dumps(d, ensure_ascii=False)

    mr = d["metrics_results"]
    assert "IBBL-WM 851.8/854.4" in mr["dmcontrol_table2"]
    assert "TD-MPC 749.9/748.9" in mr["dmcontrol_table2"]
    assert "TD-MPC2 814.1/823.7" in mr["dmcontrol_table2"]
    assert "+14.1% mean-comEva over TD-MPC, +3.7% over TD-MPC2" in mr["dmcontrol_table2"]
    assert "IBBL-WM 97.9+/-1.9 / 0.0 / 0.0 / 1.1+/-1.9 / 143.2+/-19.9 / 3134.8+/-398.8" in mr["carla_table3"]
    assert "SEM2 96.7+/-1.7 / 3.3+/-1.7 / 0.0 / 0.0 / 70.8+/-0.3 / 2719.1+/-158.4" in mr["carla_table3"]
    assert "Dreamer V2 71.0+/-5.7 / 29.2+/-5.7 / 0.0 / 0.0 / 55.5+/-2.7 / 1655.9+/-314.8" in mr["carla_table3"]
    assert "TD-MPC 94.3+/-2.3 / 0.0 / 0.0 / 1.9+/-1.7 / 110.2+/-12.6 / 2680.2+/-24.8" in mr["carla_table3"]
    assert "Gaussian input noise sigma_g" in mr["noise_tables4_5"]
    assert "0.1 1449.4+/-178.4/86.3+/-2.2 vs 2339.9+/-318.5/95.2+/-2.8" in mr["noise_tables4_5"]
    assert "0.3 -6491.6+/-1912.6/0.3+/-0.2 vs -669.2+/-1267.4/17.3+/-8.1" in mr["noise_tables4_5"]
    assert "0.15 1361.7+/-443.2/67.3+/-16.8 vs 2247.7+/-412.6/84.7+/-13.5" in mr["noise_tables4_5"]
    assert "TD-MPC 4.61 / 3.6 / 2.39 / 1.54" in mr["complexity_table6"]
    assert "bidirectional model (IBBL-WM) 4.80 / 5.2 / 5.92 / 3.17" in mr["complexity_table6"]
    assert "Table VII rollout depth k=1/2/3 mean DMControl reward 807.5/859.6/806.6" in mr["rollout_prediction_tables7_8"]
    assert "Table VIII one-step forward/backward error mean 0.32569/0.43993" in mr["rollout_prediction_tables7_8"]
    assert "CARLA version not specified" in mr["limits"]
    assert "Town03/Clear Noon only" in mr["limits"]
    assert "no code/weights/data" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is False and comp["carla_eval"] is True
    assert comp["carla_version_specified"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["world_model_mbrl"] is True
    assert comp["information_bottleneck"] is True and comp["bidirectional_latent_dynamics"] is True
    assert comp["noise_robustness"] is True and comp["s7_candidate"] is False
    assert "Paper-only MBRL latent world model" in comp["blockers"][0]
    assert "No public code/weights/checkpoints/data found" in comp["blockers"][1]
    assert "CARLA version not specified" in comp["blockers"][2]
    assert "IBE needs informative value supervision" in comp["blockers"][3]
    assert "model-based RL / latent world-model / noise-robust representation watchlist" in comp["s7_role"]
    assert "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: IBBL-WM paper/HTML metadata/license contract check (CPU only).")
    print("  arXiv 2612.08855v1 (2026-12-05, cs.LG, no comments/journal ref; HTML 8 numbered tables I-VIII/6 figures; PDF not downloaded; paper arXiv nonexclusive-distrib 1.0; Hubei University/WPI/CAS/WAYTOUS/SZ lab/XJTU/OpenSpace Lab; 6 authors)")
    print("  paper-only: no repo/project/code/weights/checkpoints/data found; GitHub exact-title search 0; snapshot 4 metadata files; no GPU/DMControl/CARLA")
    print("  method: TD-MPC-based model-based RL; Information Bottleneck Encoder (IBE) with value-guided KL compression + state-value feature retention (beta_IBE=0.5); Bidirectional Latent World Model (BLWM) forward/backward latent state+reward prediction k_f=k_b=2 with forward/backward policy networks and TVD rollout-error analysis; backward model training-only; 3 trials; RTX4090+i9-13900KF")
    print("  results (paper HTML, 未实测): DMControl 16 tasks mean-allEva/mean-comEva IBBL-WM 851.8/854.4 best vs TD-MPC 749.9/748.9, TD-MPC2 814.1/823.7, EfficientZero V2 708.6/708.6, Dreamer V3 670.7/669.5, EADreamer 740.7/740.7; CARLA 10Hz Town03 Clear Noon max1000 steps low/high traffic averaged: IBBL-WM SR97.9±1.9/CR0/OR0/IR1.1±1.9/ADD143.2±19.9/AR3134.8±398.8 vs SEM2 96.7±1.7/3.3±1.7/0/0/70.8±0.3/2719.1±158.4, TD-MPC 94.3±2.3/0/0/1.9±1.7/110.2±12.6/2680.2±24.8, Dreamer V2 71.0±5.7/29.2±5.7/0/0/55.5±2.7/1655.9±314.8; Gaussian noise sigma=.1 SR95.2 vs w/o IBE86.3, sigma=.2 58.0 vs22.6; salt-pepper p=.15 84.7 vs67.3; complexity IT4.80ms/TT5.2h/GM5.92GB/PN3.17M vs TD-MPC4.61/3.6/2.39/1.54; rollout k=1/2/3 mean807.5/859.6/806.6; forward/backward error .32569/.43993")
    print("  caveats: IBE relies on informative value supervision (sparse rewards degrade); CARLA version not specified; Town03/Clear Noon only/max1000 steps/3 trials; baselines from original papers; privileged continuous-state MBRL setup; no code/weights/data; no S7/S5/CARLA0.9.16/B2D0.0.4/LEAD; MBRL world-model/control-robustness watchlist; 未实测")


if __name__ == "__main__":
    main()
