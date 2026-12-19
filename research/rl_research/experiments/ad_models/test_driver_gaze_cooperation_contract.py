#!/usr/bin/env python3
"""CPU-only Driver Gaze Cooperation real-traffic study paper/HTML v1 audit contract check."""
from __future__ import annotations

import json
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/driver_gaze_cooperation")


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("Driver Gaze Cooperative ADAS / Toward Implicit Cooperation Through Driver Gaze")
    assert d["title"] == "Toward Implicit Cooperation Through Driver Gaze: An Exploratory Real-Traffic Study of Gaze-Based Driver Assistance"
    assert d["arxiv"] == "2612.27416"
    ver = d["version"]
    assert "v1" in ver and "2026-12-16" in ver and "eess.SY" in ver and "no comments/journal ref" in ver
    assert "HTML 11 tables (Tables I-IV + S.I-S.VII)/3 figures (Figs. 1-2 + Fig. S1)" in ver
    assert "CC BY-NC-ND 4.0" in ver and "total_count 0" in ver and "snapshot 4 metadata files only" in ver
    assert "[TO BE FILLED]" in ver
    assert d["authors"] == ["Lukas Köning", "Carlotta Mathiske", "Marc Maubach", "Bernhard Dehlink", "Klaus Bogenberger"]
    aff = " ".join(d["affiliations"])
    assert "Technical University of Munich" in aff and "BMW AG" in aff and "Ulm University" in aff
    assert "lukas.koening@tum.de" in aff and "BMW ethics committee" in aff and "Declaration of Helsinki" in aff
    pp = d["project_page"]
    assert "No project/code/data/weights URL" in pp and "total_count 0" in pp and "snapshot 4 metadata files only" in pp
    assert "CC BY-NC-ND 4.0" in d["license"]["paper"]
    assert "No public code/data/weights repo or LICENSE found" in d["license"]["repo"]
    deps = d["license"]["deps"]
    assert "pre-series BMW iX3 50" in deps and "in-mirror driver monitoring system (DMS)" in deps
    assert "64 analyzed participants" in deps and "13.9 km Munich public-road route" in deps
    assert "vehicle data 10 Hz + DMS gaze 67 Hz resampled to 10 Hz" in deps
    assert "no vehicle/DMS/code/data downloaded or run" in deps and "no GPU/CARLA run" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No public weights/checkpoints/code/datasets found" in d["weights"]["available"]
    c = d["code"]
    assert c["available"] is False and c["verified"] is False and c["repo"] is None and c["commit"] is None
    rs = c["release_scope"]
    assert "No public code/data/weights repo found" in rs and "total_count 0" in rs
    assert "snapshot 4 metadata files only" in rs and "no cpu_check_output.txt" in rs
    cc = c["cpu_check"]
    assert "Snapshot 4 metadata files only" in cc and "no code available to run" in cc
    assert "no real vehicle/DMS/BMW iX3/participant data/statistical script/GPU/CARLA run" in cc
    assert "no __pycache__/.pyc/.pytest_cache" in cc

    assert audit["arxiv"] == "2612.27416v1" and audit["paper_date"] == "2026-12-16"
    assert audit["paper_tables"] == 11 and audit["paper_figures"] == 3
    assert audit["paper_html_tables"] == 11 and audit["paper_html_figures"] == 3
    assert audit["paper_license"] == "CC BY-NC-ND 4.0"
    assert "No comments field" in audit["paper_comments"] and "no journal ref" in audit["paper_comments"]
    assert "[TO BE FILLED]" in audit["paper_comments"]
    assert "eess.SY" in audit["paper_venue"] and "no journal ref" in audit["paper_venue"]
    assert audit["authors"] == d["authors"]
    aa = " ".join(audit["affiliations"])
    assert "Technical University of Munich" in aa and "BMW AG" in aa and "Ulm University" in aa
    assert "lukas.koening@tum.de" in aa and "Declaration of Helsinki" in aa
    assert "No project page or own code/data/weights URL" in audit["project_page"]
    assert audit["repo_link"] is None and audit["repo_verified"] is False and audit["commit"] is None
    assert "No public repo found" in audit["repo_status"] and "total_count 0" in audit["repo_status"]
    assert "snapshot 4 metadata files only" in audit["repo_status"]
    assert "No public code/data/weights repo or LICENSE" in audit["repo_license"]
    assert "CC BY-NC-ND 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "Paper/HTML v1 audit only (11 tables/3 figures)" in lc
    assert "no BMW iX3/DMS/human-subjects data/statistical script/GPU/CARLA run" in lc
    assert "no caches" in lc and "test_driver_gaze_cooperation_contract.py passes" in lc
    assert "2612.27416v1" in source and "2612.27416" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert "CC BY-NC-ND 4.0" in abstract and "CC BY-NC-ND 4.0" in source

    pipe = d["method"]["pipeline"]
    assert "gaze-based cooperative Level 2 ADAS (GBC) vs Baseline" in pipe
    assert "adaptive cruise control (ACC) and lane keeping assistance (LKA)" in pipe
    assert "urban lane-change assistant" in pipe and "traffic-light assistant" in pipe
    assert "four gaze-dependent functions" in pipe and "automated lane change with gaze-coupled steering input" in pipe
    assert "right-before-left (RbL) intersections" in pipe and "obstacle reaction suppression" in pipe
    assert "65 recruited, 1 excluded" in pipe and "64 analyzed" in pipe and "13.9 km Munich public-road route" in pipe
    assert "6 RbL intersections, 3 roundabouts, 27 traffic lights, one delineator section" in pipe
    assert "64 analyzed" in pipe and "32 participants Baseline first and 32 GBC first" in pipe
    assert "DMS gaze (interior mirror, accuracy confidential) 67 Hz resampled to 10 Hz" in pipe
    ev = d["method"]["evaluation"]
    assert "lane change directed-torque proportion 28.2 (33.6)% Baseline -> 73.7 (24.1)% GBC" in ev
    assert "d_av=+1.58 large" in ev and "OR 7.1 [4.4,11.5]" in ev
    assert "roundabout p95 exit acceleration 1.564 (0.428)->1.646 (0.447) m/s^2" in ev
    assert "traffic-light p95 launch acceleration 2.159 (0.382)->2.340 (0.395) m/s^2" in ev
    assert "delineator-section speed reduction 11.775 (4.917)->7.508 (4.784) km/h" in ev
    assert "RbL mean deceleration below 20 km/h without driver braking 0.053 (0.127)->0.225 (0.276) m/s^2" in ev
    assert "no significant differences in 14 gaze outcomes after BH-FDR" in ev
    assert "TOST equivalence supported for 10/14 outcomes" in ev
    assert "GBC preferred overall by 47/64=73.4%" in ev and "95% Wilson CI [61.5,82.7]" in ev
    assert "19 events Baseline vs 20 GBC" in ev and "rate ratio 1.055, 95% CI [0.554,2.010]" in ev
    assert "sensitivity rate ratios 0.925-1.672" in ev
    assert "roundabout PET 6.738 (4.578)->7.025 (4.554) s" in ev
    assert "62/64 (96.9%) noticed a difference" in ev and "only 3/64 (4.7%) attributed lane-change function to gaze" in ev
    en = d["method"]["evaluation_note"]
    assert "Real-traffic Level 2 ADAS human-factors/cooperation field study" in en
    assert "not a driving policy, planner, CARLA/fixed-rig 6V/S5/LEAD model/teacher" in en
    assert "no simulation/CARLA" in en and "未实测" in en

    mr = d["metrics_results"]
    assert "64 analyzed drivers" in mr["dataset"] and "no CARLA" in mr["dataset"] and "未实测" in mr["dataset"]
    t1 = mr["table1_intended_effects"]
    assert "lane-change directed torque proportion 28.2 (33.6)->73.7 (24.1)%" in t1
    assert "roundabout p95 exit acceleration 1.564 (0.428)->1.646 (0.447) m/s^2" in t1
    assert "RbL mean deceleration below 20 km/h without driver braking 0.053 (0.127)->0.225 (0.276) m/s^2" in t1
    gd = mr["gaze_and_driver_eval"]
    assert "TOST equivalence 10/14" in gd and "GBC preferred 47/64=73.4%" in gd
    assert "HMII 5 constructs no differences (p>=.470)" in gd
    sf = mr["safety"]
    assert "Hard braking 19 events Baseline vs 20 GBC" in sf and "rate ratio 1.055, 95% CI [0.554,2.010]" in sf
    assert "roundabout ring PET 6.738->7.025 s" in sf and "only 3/64 (4.7%) attributed lane change to gaze" in sf
    lim = mr["limitations"]
    assert "functions bundled including gaze-independent initial deceleration at RbL" in lim
    assert "64 BMW-employee drivers" in lim and "no code/data/weights" in lim and "no CARLA/AD simulation/planning" in lim
    assert "未实测" in lim

    ca = d["code_audit"]
    assert "No public code/data/weights repo or project page" in ca["repo_check"]
    assert "total_count 0" in ca["repo_check"]
    assert "Snapshot 4 metadata files" in ca["contents"] and "no cpu_check_output.txt, no commits.txt" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "11 tables/3 figures" in tr and "no code available to execute" in tr
    assert "no BMW iX3/DMS/human-subjects data/statistical script/GPU/CARLA run" in tr
    assert "no __pycache__/.pyc/.pytest_cache" in tr
    ln = ca["license_note"]
    assert "Paper CC BY-NC-ND 4.0 (non-commercial, no derivatives)" in ln
    assert "no code/data/weights repo or LICENSE" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["weights_downloaded"] is False
    assert comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Real-traffic Level 2 ADAS human-factors/gaze-cooperation study" in comp["blockers"][0]
    assert "not a driving policy" in comp["blockers"][0]
    assert "pre-series BMW iX3 with production ADAS" in comp["blockers"][1]
    assert "No CARLA 0.9.15/0.9.16, Bench2Drive, fixed-rig 6V or S5 work-zone evaluation" in comp["blockers"][2]
    assert "Exploratory bundled four-function design" in comp["blockers"][3] and "CC BY-NC-ND 4.0" in comp["blockers"][3]
    assert "未实测" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "Level 2 ADAS human-machine cooperation" in comp["s7_role"]
    assert "does not change" in comp["s7_role"].lower()
    assert "AlignDrive→SparseDriveV2→HiP-AD order" in comp["s7_role"]
    assert "SafeDriveVLA fallback" in comp["s7_role"] and "S5 LEAD/CaRL teacher route" in comp["s7_role"]
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == root_files
    assert not (REPO / "code").exists() and not (REPO / "cpu_check_output.txt").exists() and not (REPO / "commits.txt").exists()
    assert not any(REPO.rglob("__pycache__")) and not any(REPO.rglob("*.pyc")) and not any(REPO.rglob(".pytest_cache"))

    print("OK: Driver Gaze Cooperation paper/HTML v1 audit contract check (CPU only).")
    print("  arXiv 2612.27416v1 (2026-12-16, eess.SY, no comments/journal ref, HTML 11 tables (I-IV + S.I-S.VII)/3 figures (1-2 + S1), paper CC BY-NC-ND 4.0; TUM/BMW AG/Ulm University; no public code/data repo or LICENSE; GitHub searches 0; snapshot 4 metadata files only)")
    print("  study: real-traffic within-subject crossover, 64 analyzed drivers (from 65), 13.9 km Munich route, pre-series BMW iX3 50 production L2 ADAS; GBC adds 4 gaze-dependent functions (gaze-coupled lane change, RbL decel, acceleration adaptation, delineator reaction suppression); DMS 67->10 Hz")
    print("  results (未实测): all 5 intended endpoints in intended direction (lane-change directed torque 28.2->73.7% d_av+1.58; roundabout exit 1.564->1.646 m/s^2; traffic-light launch 2.159->2.340 m/s^2; delineator speed reduction 11.775->7.508 km/h; RbL decel 0.053->0.225 m/s^2); 14 gaze outcomes no significant differences, 10/14 TOST equivalent; 47/64=73.4% prefer GBC, Trust/acceptance equivalent, all 7 non-inferior; hard braking 19 vs 20 events RR 1.055 [0.554,2.010]; surrogates no disadvantage, no safety-driver intervention; 62/64 noticed difference, only 3/64 attributed lane change to gaze")
    print("  caveats: exploratory bundled function design (gaze-independent RbL initial decel), BMW-employee sample/single route/uncritical traffic, human data not released; no CARLA/AD simulation/planning/fixed-rig6V/S5/LEAD; CC BY-NC-ND 4.0; no real vehicle/DMS/GPU/CARLA run; watchlist only for L2 ADAS human-machine cooperation; not policy/teacher; does not change AlignDrive→SparseDriveV2→HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
