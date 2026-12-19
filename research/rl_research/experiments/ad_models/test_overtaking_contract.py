#!/usr/bin/env python3
"""CPU-only Autoware Highway Overtaking paper/HTML v1/curated GitHub code contract check."""
from __future__ import annotations

import collections
import json
import sys
import warnings
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/overtaking")
COMMIT = "1f6472f511b4972060832314f6f4119ef8473636"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("Autoware Highway Overtaking Module")
    assert d["title"] == "Overtaking at Highway Speed: A Maneuver-Aware Decision Layer for Autoware"
    assert d["arxiv"] == "2612.26305"
    assert "v1" in d["version"] and "2026-12-16" in d["version"] and "cs.RO" in d["version"]
    assert "no comments/journal ref" in d["version"] and "HTML 5 figures/4 tables" in d["version"]
    assert "PDF not downloaded" in d["version"] and "arXiv nonexclusive-distrib 1.0" in d["version"] and "Apache-2.0" in d["version"]
    assert d["authors"] == ["Marvin Seegert", "Lukas Lüdemann", "Korbinian Moller", "Johannes Betz"]
    aff = " ".join(d["affiliations"])
    assert "Technical University of Munich" in aff and "MIRMI" in aff
    assert d["project_page"] is None
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "Apache-2.0" in lic and "11,358B" in lic and "Technical University of Munich" in lic
    deps = d["license"]["deps"]
    assert "ROS 2 Jazzy" in deps and "Autoware Universe 0.51" in deps and "Core 1.8" in deps
    assert "lanelet2" in deps and "tier4_external_api_msgs" in deps and "no ROS2/Autoware/colcon/gtest" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No weights/checkpoints/datasets in repo" in d["weights"]["available"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/TUM-AVS/TUM-Autoware-Highway-Overtaking"
    assert d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-11-13T12:42:56Z" in rs and "created 2026-11-13T12:33:55Z" in rs
    assert "pushed 2026-11-13T12:43:57Z" in rs and "API size 52KB" in rs and "0 stars/0 forks" in rs
    assert "tree 24 entries/18 blobs/184,197B raw" in rs and "curated snapshot 6 root files + code/ 18 files/184,197B" in rs
    assert "5 hpp; 5 cpp; 2 xml; 1 yaml; 1 md; 1 txt; 1 LICENSE; .gitignore; .clang-format" in rs
    cc = d["code"]["cpu_check"]
    assert "1 YAML safe_load and 2 XML parse pass" in cc and "12 gtest cases not run" in cc and "no GPU/CUDA/CARLA" in cc

    assert audit["arxiv"] == "2612.26305v1" and audit["paper_date"] == "2026-12-16"
    assert audit["paper_tables"] == 4 and audit["paper_figures"] == 5
    assert audit["paper_html_tables"] == 4 and audit["paper_html_figures"] == 5
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["authors"] == d["authors"] and audit["project_page"] is None
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert "Apache-2.0 LICENSE 11,358B" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "18 files/184,197B" in lc and "1 YAML safe_load and 2 XML parse pass" in lc and "12 gtest cases not run" in lc
    assert "2612.26305v1" in source and "2612.26305" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "Apache-2.0 (root LICENSE 11,358B" in commits
    assert "24 entries / 18 blobs / 184,197 bytes raw" in commits and "6 root files + code/ 18 selected text/code files / 184,197 bytes" in commits

    pipe = d["method"]["pipeline"]
    assert "manual_lane_change_handler" in pipe and "set_preferred_lane" in pipe and "does not plan" in pipe.lower()
    assert "IDLE->REQUEST_PENDING->EXECUTING->IDLE" in pipe and "is_reroute_available" in pipe
    assert "MOBIL+" in pipe and "speed-deficit gate" in pipe and "passing timeout" in pipe and "handover" in pipe
    assert "Autoware Universe 0.51.0 planning simulation" in pipe and "174 runs/42 configurations" in pipe
    assert "real-vehicle" in pipe.lower() or "real-world" in pipe.lower() or "public highway" in pipe.lower()

    mr = d["metrics_results"]
    assert "174 runs across 42 configurations" in mr["dataset"] and "11 scenario families" in mr["dataset"]
    assert "No CARLA/Bench2Drive/fixed-rig6V/S5" in mr["dataset"]
    assert "MOBIL+ 15/15,48.8/36.9/1.82/2.00" in mr["table4_results"]
    assert "MOBIL 15/15,62.0/33.7/4.27/3.87" in mr["table4_results"]
    assert "FSM 15/15,49.6/39.6/1.68/2.00" in mr["table4_results"]
    assert "Stall-120" in mr["table4_results"] and "MOBIL+ 6/9,39.1/83.8" in mr["table4_results"]
    assert "21% less completion time" in mr["table4_results"] and "14/15" in mr["table4_results"]
    assert "Public" in mr["table_real_world"] or "public German" in mr["table_real_world"] or "Real-world" in mr["table_real_world"]
    assert "84km/h" in mr["table_real_world"] and "105km/h" in mr["table_real_world"] and "51m" in mr["table_real_world"]
    lim = mr["limitations"]
    assert "non-reactive actors" in lim and "speed-deficit gate" in lim and "passing timeout" in lim
    assert "Stall-120" in lim and "current pose only" in lim and "no CARLA0.9.16/B2D0.0.4" in lim

    ca = d["code_audit"]
    assert "GitHub TUM-AVS/TUM-Autoware-Highway-Overtaking" in ca["repo_check"] and "1f6472f" in ca["repo_check"]
    assert "Snapshot 6 root files + code/ 18 files/184,197B" in ca["contents"]
    assert "HighwayLaneChangeDecider" in ca["code_structure"] and "DecisionLogic {MOBIL,FSM,HYBRID}" in ca["code_structure"]
    assert "manual_lane_change_handler" in ca["code_structure"] or "set_preferred_lane" in ca["code_structure"]
    assert "12 gtest cases" in ca["code_structure"] and "test/test_maneuver_recovery.cpp" in ca["code_structure"]
    assert "1 YAML safe_load and 2 XML parse pass" in ca["tests_runtime"]
    assert "12 gtest cases not run" in ca["tests_runtime"] and "no GPU/CUDA/CARLA" in ca["tests_runtime"]
    assert "Apache-2.0 root LICENSE" in ca["license_note"] and "arXiv nonexclusive-distrib 1.0" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No CARLA/Bench2Drive dependency" in comp["blockers"][0]
    assert "Decision-only node" in comp["blockers"][1] and "not CARLA0.9.16/B2D0.0.4" in comp["blockers"][1]
    assert "non-reactive preset-speed actors" in comp["blockers"][2] and "Stall-120" in comp["blockers"][2]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    assert len(files) == 18 and sum(p.stat().st_size for p in files) == 184197
    ext = collections.Counter(p.suffix.lower() if p.suffix else p.name for p in files)
    assert ext[".hpp"] == 5 and ext[".cpp"] == 5 and ext[".xml"] == 2 and ext[".yaml"] == 1
    assert ext[".md"] == 1 and ext[".txt"] == 1 and ext["LICENSE"] == 1 and ext[".gitignore"] == 1 and ext[".clang-format"] == 1
    forbidden = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf", ".mp4", ".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pkl", ".pickle", ".whl", ".pyc", ".bin", ".zip"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
    ymls = sorted(p for p in files if p.suffix in {".yaml", ".yml"})
    assert len(ymls) == 1
    cfg = yaml.safe_load(ymls[0].read_text())
    params = cfg["/**"]["ros__parameters"]
    assert params["update_rate"] == 10.0 and params["max_vel"] == 33.33
    assert params["require_autonomous_mode"] is True
    assert params["highway_lane_change"]["decision_logic"] == "hybrid"
    hlc = params["highway_lane_change"]
    assert hlc["lane_change_timeout"] == 25.0
    assert hlc["minimum_speed_limit_for_highway"] == 27.7 and hlc["minimum_remaining_target_lane_length"] == 1000.0
    assert hlc["overtaking_risk_factor"] == 1.2 and hlc["passing_timeout"] == 30.0
    assert hlc["minimum_distance_to_trailing_vehicle"] == 20.0 and hlc["maximum_distance_to_leading_vehicle"] == 80.0
    assert hlc["mobil_parameters"]["min_approval_cycles"] == 7 and hlc["mobil_parameters"]["safe_braking"] == 3.0
    assert hlc["mobil_parameters"]["politeness_factor"] == 0.5 and hlc["mobil_parameters"]["acc_threshold"] == 0.08
    assert hlc["mobil_parameters"]["acc_bias"] == 0.14
    assert hlc["hybrid_parameters"]["minimum_diff_to_speed_limit"] == 2.77
    assert hlc["fsm_parameters"]["approach_range_threshold"] == 150.0
    assert hlc["fsm_parameters"]["approach_headway_threshold"] == 10.0
    assert hlc["idm_parameters"]["max_acceleration"] == 1.5 and hlc["idm_parameters"]["comfortable_deceleration"] == 2.0
    assert hlc["idm_parameters"]["safety_time_gap"] == 1.0 and hlc["idm_parameters"]["minimum_distance"] == 3.0
    xmls = sorted(p for p in files if p.suffix == ".xml")
    assert len(xmls) == 2
    for p in xmls:
        ET.parse(p)
    launch = (code / "launch" / "highway_lane_change.launch.xml").read_text()
    assert "highway_lane_change_node" in launch or "tum_highway_overtaking" in launch
    pkg = (code / "package.xml").read_text()
    assert "<name>tum_highway_overtaking</name>" in pkg and "<license>Apache-2.0</license>" in pkg
    assert "autoware_behavior_path_planner_common" in pkg and "tier4_external_api_msgs" in pkg
    assert "lanelet2_core" in pkg and "lanelet2_routing" in pkg and "rclcpp_components" in pkg
    cmake = (code / "CMakeLists.txt").read_text()
    assert "find_package(autoware_cmake REQUIRED)" in cmake and "ament_add_gtest(test_maneuver_recovery test/test_maneuver_recovery.cpp)" in cmake
    assert "rclcpp_components_register_node" in cmake
    readme = (code / "README.md").read_text()
    assert "Autoware Universe 0.51 / Core 1.8" in readme and "ROS 2 Jazzy" in readme
    assert "It does **not** plan or drive" in readme and "lane change" in readme and "manual_lane_change_handler" in readme
    assert "MOBIL+" in readme and "passing timeout" in readme and "speed-deficit gate" in readme
    assert "Known limitations" in readme and "test_maneuver_recovery" in readme and "Apache License 2.0" in readme
    lic_txt = (code / "LICENSE").read_text()
    assert "Apache License" in lic_txt and "Version 2.0" in lic_txt
    decider_h = (code / "include" / "tum_highway_overtaking" / "data_structs.hpp").read_text()
    assert "enum class DecisionLogic : std::uint8_t { MOBIL = 0, FSM = 1, HYBRID = 2 }" in decider_h
    assert "enum class Direction : std::uint8_t { NONE = 0, LEFT = 1, RIGHT = 2 }" in decider_h
    assert "int min_approval_cycles{7}" in decider_h and "double passing_timeout{25.0}" in decider_h
    decider = (code / "src" / "decider.cpp").read_text()
    assert "isMobilLaneChangeRequested" in decider and "passing_timeout" in decider and "minimum_diff_to_speed_limit" in decider
    assert "overtaken_object" in decider and "HYBRID" in decider
    node = (code / "src" / "highway_lane_change_node.cpp").read_text()
    assert 'create_client<SetPreferredLane>("~/client/set_preferred_lane")' in node
    assert "auto_reroute_availability" in node or "sub_reroute_availability_" in node
    assert "set_preferred_lane" in node and "reroute_availability" in node and "create_subscription" in node
    test_cpp = (code / "test" / "test_maneuver_recovery.cpp").read_text()
    assert test_cpp.count("TEST_F(") == 12
    assert "CompletionBeyondOriginalSearchHorizon" in test_cpp and "TargetRemainsTrackedBeyondFiveHundredMetres" in test_cpp
    assert "AbortDoesNotPretendEgoHasReturned" in test_cpp and "ActivePlannerDefersTimeoutAndCompletion" in test_cpp

    lines = [
        "OK: Autoware Highway Overtaking paper/HTML v1/curated GitHub code contract check (CPU only).",
        "  arXiv 2612.26305v1 (2026-12-16, cs.RO, no comments/journal ref, HTML 5 figures/4 tables, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 4 authors Marvin Seegert/Lukas Lüdemann/Korbinian Moller/Johannes Betz; TUM Professorship of Autonomous Vehicle Systems/TUM School of Engineering and Design/MIRMI; no project page, code link https://github.com/TUM-AVS/TUM-Autoware-Highway-Overtaking)",
        "  repo TUM-AVS/TUM-Autoware-Highway-Overtaking main commit 1f6472f511b4972060832314f6f4119ef8473636 (2026-11-13T12:42:56Z 'Initial release'; created 2026-11-13T12:33:55Z; pushed 12:43:57Z; API 52KB; 0 stars/0 forks; Apache-2.0 LICENSE 11,358B; 1 commit; 0 releases; tree 24 entries/18 blobs/184,197B raw; snapshot 6 root + code/ 18 files/184,197B (5 hpp; 5 cpp; 2 xml; 1 yaml; 1 md; 1 txt; LICENSE; .gitignore; .clang-format); all blobs retained; no weights/data/checkpoints/images/PDF)",
        "  method: Autoware Universe 0.51/Core 1.8 ROS2 Jazzy C++ decision node at 10Hz; subscribes map/route/odometry/PredictedObjects/operation mode/reroute availability/optional shift number, calls manual_lane_change_handler set_preferred_lane; decision-only, leaves path/safety to lane_change_left/right planner; state machine IDLE/REQUEST_PENDING/EXECUTING/IDLE with COOLDOWN/RECOVERING/ABORTING; policies MOBIL/FSM/hybrid MOBIL+ (speed-deficit gate 2.77m/s, target tracking, d_pass20m/d_search80m, passing timeout30s, hold5s, handover); shared motorway/route gates; config timeout25/cooldown3/max_vel33.33",
        "  results (paper HTML v1, 未实测): 174 simulation runs/42 configurations/11 families in Autoware planning simulation (non-reactive actors, 4-lane 120km/h, 180s); Pulse-120 FSM15/15 49.6/39.6/1.68/2.00, MOBIL15/15 62.0/33.7/4.27/3.87, MOBIL+15/15 48.8/36.9/1.82/2.00 (21% less completion time); Recovery MOBIL+3/3 38.6/41.2 vs MOBIL3/3 9.3/12.0; Stall-120 MOBIL+6/9 39.1/83.8 vs MOBIL9/9 11.7/14.3; Target-speed MOBIL+4/5 vs MOBIL5/5; real-world TUM adapted Autoware Universe0.51.0 public German highway 12.5km, truck overtake 84 to >100 km/h without intervention (left request at51m, approval0.2s, complete15s, pass35s, return request41.6s, ~56s)",
        "  CPU checks: 1 YAML safe_load and 2 XML parse pass; static CMake/package/README/config/source/test/license checks pass; 12 gtest cases statically found; no ROS2/Autoware/colcon/gtest/C++ build so package build and 12 gtest cases not run; no GPU/CUDA/CARLA; no Python files; no __pycache__/.pyc",
        "  caveats: decision-only node needs Autoware Universe0.51/Core1.8 ROS2 Jazzy/lanelet2/manual_lane_change_handler/behavior_path_planner; non-reactive actors/shared planner, pulses<30s timeout, timeout/speed-deficit gate/route-distance boundary/handover not isolated, only 3 reps selected, no population/safety guarantee; speed-deficit gate delays/fails Target-speed110; Stall-120 timeout forfeits return (3/9 unexecuted); current-pose object filtering; highway lanelet tags unverified; no concurrent rviz manual lane change; handler success may precede mission planner accept/Route UUID mismatch; return can stay blocked; no weights/data; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD; S7/S5 overtaking/lane-change decision-layer and planner-integration watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测",
    ]
    expected_out = "\n".join(lines) + "\n"
    print("\n".join(lines))
    assert cpu_out == expected_out, "cpu_check_output.txt must exactly match captured test stdout"


if __name__ == "__main__":
    main()
