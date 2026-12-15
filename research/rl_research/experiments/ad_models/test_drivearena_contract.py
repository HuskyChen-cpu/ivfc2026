#!/usr/bin/env python3
"""CPU-only DriveArena paper/code/license/environment contract check.

Reads local snapshot of PJLab-ADG/DriveArena commit bab94c5.
No CARLA/SUMO/GPU/model run, no weights.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/drivearena")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    root_license = (REPO / "LICENSE.txt").read_text()
    run_doc = (REPO / "docs/RUN_SIMULATION.md").read_text()
    tm_config = yaml.safe_load((REPO / "TrafficManager/config.yaml").read_text())
    tm_req = (REPO / "TrafficManager/requirements.txt").read_text()
    tm_quick = (REPO / "TrafficManager/docs/quickstart.md").read_text()
    sim_manager = (REPO / "TrafficManager/sim_manager.py").read_text()
    score_calc = (REPO / "TrafficManager/score_calculator.py").read_text()
    limsim_license = (REPO / "TrafficManager/LimSim/LICENSE").read_text()
    wd_readme = (REPO / "WorldDreamer/README.md").read_text()
    wd_req = (REPO / "WorldDreamer/requirements.txt").read_text()
    wd_install = (REPO / "WorldDreamer/docs/INSTALL.md").read_text()
    wd_start = (REPO / "WorldDreamer/docs/GETTING_STARTED.md").read_text()
    wd_api = (REPO / "WorldDreamer/tools/dreamer_fast_api.py").read_text()
    wd_cfg = (REPO / "WorldDreamer/configs/exp/mv_12hz_single_ref.yaml").read_text()
    wd_test_cfg = (REPO / "WorldDreamer/configs/test_config_nus.yaml").read_text()
    uniad_api = (REPO / "DrivingAgents/UniAD/demo/uniad_fast_api.py").read_text()
    vad_api = (REPO / "DrivingAgents/VAD/demo/vad_fast_api.py").read_text()

    assert d["model"] == "DriveArena" and d["type"].startswith("closed-loop generative simulation")
    assert d["arxiv"] == "2408.00415" and "v1 (2024-08-01" in d["version"]
    assert d["venue"] == "ICCV 2025 (GitHub About and ICCV Open Access)"
    assert "Closed-loop" in d["title"] and "Controllable" in d["title_note"]
    assert len(d["authors"]) == 14 and d["authors"][0] == "Xuemeng Yang"
    assert any("Shanghai Artificial Intelligence" in a for a in d["affiliations"])
    assert d["license"]["paper"] == "arXiv nonexclusive-distrib 1.0"
    assert d["license"]["repo_root"] == "Apache-2.0 (LICENSE.txt)"
    assert root_license.lstrip().startswith("Apache License")
    assert "GNU GENERAL PUBLIC LICENSE" in limsim_license and "Version 3" in limsim_license
    assert "GPL-3.0" in d["license"]["nested_conflict"]
    assert "CC BY" not in d["license"]["paper"]
    assert audit["github_license"] == "Apache-2.0"
    assert audit["commit"].startswith("bab94c5")
    assert d["code"]["commit"].startswith("bab94c5")
    assert audit["repo_size_kb"] == 686885 and audit["stargazers"] == 476

    # Weights/artifacts.
    w = d["weights"]
    assert w["available"] is True and w["not_downloaded"] is True and w["hf_metadata_verified"] is False
    assert "jokester-yxm/DriveArena" in w["huggingface"]
    assert "jokester-yxm/DriveArena" in readme or "jokester-yxm/DriveArena" in wd_start
    assert "SDv1.5_mv_single_ref_nus" in wd_readme and "SDv1.5_mv_single_ref_nus_nup" in wd_readme
    assert "stable-diffusion-v1-5" in wd_start and "CLIP-ViT-B-32" in wd_start
    assert "Apache 2.0" in readme
    assert "not downloaded" in source and "downloaded" in d["notes"][-1].lower()

    # TrafficManager config + architecture.
    assert tm_config["servers"]["diffusion"] == "http://127.0.0.1:11002/"
    assert tm_config["servers"]["driver"] == "http://127.0.0.1:11003/"
    assert tm_config["simulation"]["use_agent_path"] is False
    assert tm_config["simulation"]["step_length"] == 0.1
    assert tm_config["simulation"]["max_sim_time"] == 100.0
    assert tm_config["simulation"]["gui_display"] is True
    assert tm_config["image"]["target_size"] == [560, 315]
    assert tm_config["map"]["name"] == "boston-seaport"
    assert d["ports_and_config"]["repo_config"]["diffusion"] == "http://127.0.0.1:11002/"
    assert d["ports_and_config"]["dreamer_defaults"] == {"port": 11000, "agent_port": 11001}
    assert d["ports_and_config"]["agent_defaults"] == {"UniAD_port": 11001, "VAD_port": 11001}
    assert "does not match" in d["ports_and_config"]["mismatch_note"]
    assert "11002" in d["ports_and_config"]["mismatch_note"]

    assert "if self.model.timeStep % 5 == 0:" in sim_manager
    assert "self.timestamp += 0.5" in sim_manager
    assert 'requests.post(\n                self.DIFFUSION_SERVER + "dreamer-api/", json=serialized_data)' in sim_manager
    assert 'requests.get(self.DRIVER_SERVER + "driver-get/")' in sim_manager
    assert 'driver_output["bbox_results"][0]["planning_traj"][0]' in sim_manager
    assert "interpolate_traj" in sim_manager and "Scorer(" in sim_manager
    assert "dearpygui" in sim_manager
    assert "self.timestamp > 1.0" in sim_manager
    assert "self.model.imageQueue.put(ci)" in sim_manager
    assert "CameraImages" in sim_manager and "PRED_BEV" in sim_manager
    assert "limsim" in sim_manager.lower() or "LimSim" in sim_manager
    assert "carla" not in tm_req.lower()

    # WorldDreamer API/config.
    assert '@app.post("/dreamer-api/")' in wd_api
    assert '@app.get("/dreamer-clean/")' in wd_api
    assert 'parser.add_argument("--port", type=int, default=11000)' in wd_api
    assert 'parser.add_argument("--agent_port", type=int, default=11001)' in wd_api
    assert 'requests.post("http://localhost:{}/driver-api".format(args.agent_port)' in wd_api
    assert "timestamp = timestamp + 0.5" in wd_api
    assert "for cam_i in range(6):" in wd_api
    assert "combined_image = Image.new(\"RGB\"" in wd_api
    assert "task_id: 224x400_mv_single_ref" in wd_cfg
    assert "task_id: \"224x400\"" in (REPO / "WorldDreamer/configs/config_nus.yaml").read_text()
    assert "start_on_keyframe: True" in wd_test_cfg and "fps: 2" in wd_test_cfg
    assert d["metrics"]["world_dreamer_uniscenes_fidelity_pdms"]["world_dreamer_generated_nuscenes"] == 0.902
    assert d["metrics"]["closed_loop_4_routes_uniad"]["avg_pdms"] == 0.667
    assert d["metrics"]["closed_loop_4_routes_uniad"]["avg_rc"] == 0.137
    assert d["metrics"]["closed_loop_4_routes_uniad"]["avg_ads"] == 0.086
    assert d["metrics"]["closed_loop_4_routes_uniad"]["sing_route_1"]["ads_paper"] == 0.1282
    assert d["metrics"]["closed_loop_4_routes_uniad"]["sing_route_1"]["ads_readme"] == 0.1684
    assert d["metrics"]["train_world_dreamer"]["gpus"] == "8x A100 80GB"
    assert d["metrics"]["frequencies"] == {"traffic_manager_hz": 10, "control_hz": 2, "control_dt_s": 0.5}

    # Agent APIs.
    assert 'parser.add_argument("--port", type=int, default=11001)' in uniad_api
    assert 'parser.add_argument("--port", type=int, default=11001)' in vad_api
    assert '@app.post("/driver-api/")' in uniad_api and '@app.get("/driver-get/")' in uniad_api
    assert '@app.post("/driver-api/")' in vad_api and '@app.get("/driver-get/")' in vad_api
    assert "base64.b64decode(base64_image)" in uniad_api and "split_image(img, 224)" in uniad_api
    assert "CAMixerSR" in uniad_api and "uniad_img = uniad_img[[1,2,0,4,5,3], ...]" in uniad_api
    assert "uniad_img = uniad_img[[1,2,0,4,5,3], ...]" in uniad_api
    assert "bev_pred_img" in uniad_api and "bbox_results" in uniad_api
    assert "bev_pred_img" in vad_api and "planning_traj" in vad_api

    # Docs/code mismatches captured in FACTS and visible in source files.
    assert "demo/fast_api_uniad.py" in run_doc and "demo/fast_api_vad.py" in run_doc
    assert (REPO / "DrivingAgents/UniAD/demo/uniad_fast_api.py").is_file()
    assert (REPO / "DrivingAgents/VAD/demo/vad_fast_api.py").is_file()
    assert "sim_manage_vad.py" in tm_quick
    assert "11000:localhost" in tm_quick and "11001:localhost" in tm_quick
    assert "config.yaml" in tm_quick and "11000" in tm_quick
    assert d["doc_discrepancies"]["run_simulation_commands"].startswith("docs/RUN_SIMULATION.md names")
    assert "sim_manager_vad.py" in d["doc_discrepancies"]["vad_quickstart_command"]
    assert "11002" in d["doc_discrepancies"]["port_docs"] and "11003" in d["doc_discrepancies"]["port_docs"]
    assert "0.1282" in d["doc_discrepancies"]["readme_leaderboard_ads"]

    # Scoring implementation.
    assert "'max_abs_lat_accel': 4.89" in score_calc
    assert "'max_lon_accel': 2.40" in score_calc and "'min_lon_accel': -4.05" in score_calc
    assert "'max_abs_yaw_accel': 1.93" in score_calc and "'max_abs_lon_jerk': 8.37" in score_calc
    assert "'max_abs_yaw_rate': 0.95" in score_calc
    assert "'ttc': 5," in score_calc and "'c': 2," in score_calc and "'ep': 5," in score_calc
    assert "score_nc*score_dac*" in score_calc
    assert "driving_score = mean_score*route_completion" in score_calc
    assert "route_completion = self.data['drive_length'] /" in score_calc

    # Environment stack quirks.
    assert "conda create --name drivearena_tf python=3.8" in tm_quick
    assert "python=3.8" in tm_quick and "with a display" in tm_quick.lower()
    assert "torch==1.9.1" in tm_req and "mmcv_full==1.4.0" in tm_req
    assert "sumolib==1.19.0" in tm_req and "traci==1.19.0" in tm_req
    assert "conda create -n dreamer python=3.9" in wd_install
    assert "torch==1.10.2+cu113" in wd_install and "xformers" in wd_install and "0.0.19" in wd_install
    assert "diffusers -> based on v0.17.1" in wd_install
    assert "transformers==4.27.4" in wd_req and "mmdet==2.20.0" in wd_req
    assert "mmcv-full==1.4.5" in wd_req and "nuscenes-devkit" in wd_req
    assert "UniAD" in readme and "VAD" in readme

    c = d["s7_compatibility"]
    assert c["fixed_rig_6v"] is False and c["carla_runtime"] is False
    assert c["work_zone"] is False and c["b2d_benchmark"] is False
    assert any("Not CARLA/B2D" in x for x in c["blockers"])
    assert any("GPL-3.0" in x for x in c["blockers"])
    assert "no work-zone/occlusion construction" in c["s5_relation"]
    assert "ICCV 2025" in abstract and "World Dreamer" in abstract
    assert "GPL-3.0" in source and "Apache-2.0" in source
    assert "DriveArena" in d["notes"][0] and "SUMO/LimSim" in d["notes"][0]

    print("OK: DriveArena paper/code/license/environment check (CPU only).")
    print("  ICCV 2025; arXiv 2408.00415v1; repo Apache-2.0 commit bab94c5 (LimSim nested GPL-3.0)")
    print("  SUMO/LimSim TrafficManager 10Hz/2Hz + SD1.5 WorldDreamer 224x400 -> 900x1600 6 views")
    print("  FastAPI ports/config mismatch (11002/11003 vs 11000/11001); docs command/file typos; GUI display")
    print("  TrafficManager py3.8/torch1.9.1; WorldDreamer py3.9/torch1.10.2+cu113; weights HF unverified")
    print("  4 closed-loop routes UniAD avg PDMS 0.667/RC 0.137/ADS 0.086; no CARLA/B2D/work-zone/fixed-rig")


if __name__ == "__main__":
    main()
