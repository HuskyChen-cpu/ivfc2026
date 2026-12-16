#!/usr/bin/env python3
"""CPU-only SIGMO paper/HTML metadata/license contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/sigmo")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "SIGMO (Sigmoid Gated Interaction-Aware Motion Planning)"
    assert d["title"] == "SIGMO: Sigmoid Gated Interaction-Aware Motion Planning"
    assert d["arxiv"] == "2611.14414"
    assert "v1" in d["version"] and "2026-11-10" in d["version"] and "cs.RO" in d["version"]
    assert "Submitted to IEEE" in d["version"] and "no journal reference" in d["version"]
    assert "4 numbered tables/6 figures" in d["version"]
    assert "PDF not downloaded" in d["version"]
    assert "CC BY-NC-ND 4.0" in d["version"] and "paper-only no public code/weights/data" in d["version"]
    assert "Submitted to IEEE; no acceptance/journal reference" in d["venue"]
    assert len(d["authors"]) == 8 and d["authors"][0] == "Avinash Singh" and d["authors"][-1] == "Sangjae Bae"
    assert any("Honda Research Institute" in a for a in d["affiliations"])
    assert any("University of Illinois Urbana-Champaign" in a for a in d["affiliations"])
    assert "CC BY-NC-ND 4.0" in d["license"]["paper"]
    assert "no public repo/project/code/weights/data URL" in d["license"]["repo"]
    assert "external simulation/hardware experiment videos link only" in d["license"]["repo"]
    assert "GitHub exact-title search 0" in d["license"]["repo"]
    assert "no root LICENSE verified" in d["license"]["repo"]
    assert "Polygate polynomial sigmoid functions" in d["license"]["deps"]
    assert "w_Sigma a=.30" in d["license"]["deps"] and "w_TTC=.80" in d["license"]["deps"]
    assert "MPPI 2000 samples/2 iterations/10-step horizon" in d["license"]["deps"]
    assert "F1Tenth 1/10 racecar" in d["license"]["deps"] and "15Hz" in d["license"]["deps"]
    assert "MetaDrive 150 scenarios" in d["license"]["deps"]
    assert "no CARLA/CARLA0.9.16/B2D/fixed-rig6V/S5" in d["license"]["deps"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only HTML/abs metadata audit" in d["code"]["release_scope"]
    assert "external simulation/hardware videos" in d["code"]["release_scope"]
    assert "snapshot 4 metadata files" in d["code"]["release_scope"]
    assert "no code to execute" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "no public code/weights/checkpoints found" in d["weights"]["available"]
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["project_page"] is None and audit["repo_license"].startswith("no public repo/code/weights/data found")
    assert audit["paper_tables"] == 4 and audit["paper_figures"] == 6
    assert audit["paper_license"] == "CC BY-NC-ND 4.0"
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2611.14414v1" in source and "4 numbered tables/6 figures" in source
    assert "Submitted to IEEE" in source and "CC BY-NC-ND 4.0" in abstract
    assert "未实测" in source and "未实测" in abstract
    assert "does not change" in abstract and "does not change" in source
    assert "watchlist" in abstract.lower() and "watchlist" in source.lower()
    assert "??" not in json.dumps(d, ensure_ascii=False)

    mr = d["metrics_results"]
    assert "TTC (s) + mu3.0 tau0.5" in mr["parameters_table1"]
    assert "w_Sigma a .30, w_speed .40, w_TTC .80, w_I .20, w_path .10, w_base .90, P_bar .30" in mr["parameters_table1"]
    assert "lateral goal tracking J_y-goal" in mr["nominal_costs_table2"]
    assert "MPPI 69%/26%/5%/.37m/71.8s/18.1(47); SIGMO 73%/25%/2%/.36m/70.6s/13.7(43)" in mr["monte_carlo_table3"]
    assert "MPPI 26%/2%/72%/.82m/23.1s; SIGMO 38%/2%/60%/.62m/21.6s" in mr["monte_carlo_table3"]
    assert "stall time -24.3% (18.1->13.7s)" in mr["monte_carlo_table3"]
    assert "SIGMO 92.7/7.3/0.0/0.0 vs IANN-MPPI 89.3/10.7/0.0/0.0" in mr["metadrive_table4"]
    assert "average processing frequency 15Hz" in mr["f1tenth_efficiency"]
    assert "Traffic interaction models relatively simple" in mr["limits"]
    assert "built on MPPI which lacks hard collision-avoidance constraints" in mr["limits"]
    assert "CC BY-NC-ND 4.0 non-commercial/no-derivatives" in mr["limits"]
    assert "no public code/weights/data" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is False and comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["interaction_aware_planner"] is True
    assert comp["sigmoid_polygate"] is True and comp["mppi_based"] is True
    assert comp["hardware_f1tenth"] is True and comp["s7_candidate"] is False
    assert "MPPI receding-horizon motion planner" in comp["blockers"][0]
    assert "Paper-only: no public repo/code/weights/data URL" in comp["blockers"][1]
    assert "Traffic interaction models simple" in comp["blockers"][2]
    assert "Paper CC BY-NC-ND 4.0" in comp["blockers"][3]
    assert "interaction-aware planning/safety watchlist" in comp["s7_role"]
    assert "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: SIGMO paper/HTML metadata/license contract check (CPU only).")
    print("  arXiv 2611.14414v1 (2026-11-10, cs.RO, comments Submitted to IEEE; HTML 4 numbered tables/6 figures; PDF not downloaded; paper CC BY-NC-ND 4.0; Honda Research Institute USA/UIUC; 8 authors)")
    print("  paper-only: no repo/project/code/weights/data URL (abstract external simulation/hardware videos only); GitHub exact-title search 0; snapshot 4 metadata files; no GPU/MetaDrive/Waymo/F1Tenth simulation or hardware run")
    print("  method: SIGMO Polygate sigmoid yield-score interaction features (TTC mu3.0/tau0.5 +, accel-sum mu0/tau1.0 -, closing speed mu0/tau1.0 -, path pi mu0/tau3.0 +, body-radius proximity mu4.0/tau0.5 +; weights wSigma a .30/wspeed .40/wTTC .80/wI .20/wpath .10/wbase .90/Pbar .30) integrated into MPPI receding-horizon planner as risk multiplier/gate; nominal costs lateral goal/lateral velocity/speed/control/jerk/steer rate/lane/boundary/terminal; arbitrary/constant trajectory predictions")
    print("  results (paper HTML, 未实测): Table III Monte Carlo N=100 narrow passage SIGMO Succ73%/Coll25%/T.O2%/Min-d.36m/tcomp70.6s/stall13.7(43) vs MPPI 69/26/5/.37/71.8/18.1(47), Oracle-yield70/30/0/.36/69.0/11.3, Oracle-traj93/7/0/.57/66.5/8.2; merge SIGMO38/2/60/.62/21.6 vs MPPI26/2/72/.82/23.1, Oracle-yield49/1/50/.51/20.3, Oracle-traj69/6/25/.26/19.0; stall -24.3%, merge +12% success; Table IV MetaDrive 150 scenarios SIGMO Succ92.7/Coll7.3/OOR0.0/T.O0.0 vs IANN-MPPI89.3/10.7/0/0; F1Tenth 1/10 indoor 15Hz, MPPI fails merge vs SIGMO")
    print("  caveats: simple pedestrian/agent interaction models; MPPI lacks hard collision-avoidance constraints/no formal safety guarantee; simulation scenarios limited; hardware only 1/10 F1Tenth indoor, no full-size/road; paper CC BY-NC-ND 4.0 noncommercial/no-derivatives; no code/weights/data; non-CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; interaction-aware planning/safety watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
