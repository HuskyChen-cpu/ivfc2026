#!/usr/bin/env python3
"""CPU-only FIRE-Drive paper/HTML/code metadata/license/static contract check."""
from __future__ import annotations
import ast
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path
import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/firedrive")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()

    assert d["model"] == "FIRE-Drive" and d["arxiv"] == "2611.22297"
    assert "v1" in d["version"] and "2026-11-17" in d["version"] and "cs.RO" in d["version"]
    assert "12 pages/8 figures" in d["version"] and "5 numbered tables I-V" in d["version"]
    assert "PDF 17,278KB not downloaded" in d["version"] and "CC BY 4.0" in d["version"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "root LICENSE MIT" in d["license"]["repo"] and "HUST Vision Lab" in d["license"]["repo"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Qifeng Xie" and d["authors"][-1] == "Kai Sheng"
    assert any("Xidian University" in a for a in d["affiliations"])
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/Latte00/FIRE-drive"
    assert d["code"]["commit"] == "af730e23739bef01eac6ca4ec786aca56ae1298a"
    assert "252 entries/207 blobs/9,363,620" in d["code"]["release_scope"]
    assert "38 selected text/code files" in d["code"]["release_scope"] and "854,141 bytes" in d["code"]["release_scope"]
    assert "24 Python/18,637 lines" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "257,014,380B" in d["weights"]["available"] and "257,059,798B" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["commit"] == "af730e23739bef01eac6ca4ec786aca56ae1298a"
    assert audit["paper_tables"] == 5 and audit["paper_figures"] == 8
    assert audit["paper_license"] == "CC BY 4.0" and "root LICENSE MIT" in audit["repo_license"]
    assert audit["repo_link"] == "https://github.com/Latte00/FIRE-drive"
    assert "2611.22297v1" in source and "af730e23739bef01eac6ca4ec786aca56ae1298a" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "未实测" in source
    assert "af730e23739bef01eac6ca4ec786aca56ae1298a" in commits and "aab375f89af2" in commits
    assert "c00179e9cfeb" in commits and "257,059,798B" in commits

    mr = d["metrics_results"]
    assert "FIRE-Drive ResNet34 98.9/97.5/87.6/95.8/100/91.5" in mr["navsim_v1_table1"]
    assert "DiffusionDriveV2 98.3/97.9/87.5/94.8/99.9/91.2" in mr["navsim_v1_table1"]
    assert "FIRE-Drive 71.43 DS / 42.73% SR" in mr["bench2drive_table2"]
    assert "SoAD 70.47/41.36" in mr["bench2drive_table2"] and "DIVER 68.90/36.75" in mr["bench2drive_table2"]
    assert "DiffusionDrive literature 88.1 -> feasible anchors 89.0" in mr["ablations_table3_4_5"]
    assert "w/o Mode Risk Context 98.5/97.4/87.6/94.2/99.8/90.7" in mr["ablations_table3_4_5"]
    assert "103,288 training scenes" in mr["candidate_stats"] and "48.98%" in mr["candidate_stats"]
    assert "51.02%" in mr["candidate_stats"]
    assert "train+val" in mr["limits"] and "3-camera" in mr["limits"] and "Git LFS pointers" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is True and comp["b2d_004_eval"] is False
    assert comp["carla_closed_loop_claimed"] is True and comp["local_carla_run"] is False
    assert comp["work_zone"] is False and comp["code_available"] is True
    assert comp["diffusion_planner"] is True and comp["risk_aware_scorer"] is True
    assert comp["candidate_supervision"] is True and comp["s7_candidate"] is False
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    # Snapshot root files + code tree
    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    assert code.is_dir()
    assert not (code / "checkpoints").exists() and not (code / "assets").exists()
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    total_bytes = sum(p.stat().st_size for p in files)
    py_lines = sum(len(p.read_text(errors="ignore").splitlines()) for p in py)
    assert len(files) == 38, len(files)
    assert len(py) == 24, len(py)
    assert total_bytes == 854141, total_bytes
    assert py_lines == 18637, py_lines
    for p in files:
        assert p.suffix.lower() not in {".png", ".jpg", ".jpeg", ".gif", ".webp", ".mp4", ".pdf", ".npy", ".npz", ".ckpt", ".pth", ".pt", ".bin", ".safetensors"}, p
        assert "__pycache__" not in str(p) and p.suffix != ".pyc"
    # AST parse all Python
    failed = []
    for p in py:
        try:
            ast.parse(p.read_text(errors="ignore"))
        except SyntaxError as e:
            failed.append((str(p), str(e)))
    assert not failed, failed

    # YAML config checks
    cfg = yaml.safe_load((code / "configs/b2d/training.yaml").read_text())
    hydra = yaml.safe_load((code / "configs/training_run/hydra.yaml").read_text())
    overrides = yaml.safe_load((code / "configs/training_run/overrides.yaml").read_text())
    assert isinstance(cfg, dict) and isinstance(hydra, dict) and isinstance(overrides, list)
    assert len(overrides) == 81
    sf = cfg["train_test_split"]["scene_filter"]
    assert sf["num_history_frames"] == 4
    assert sf["num_future_frames"] == 10
    assert sf["has_route"] is True
    agent = cfg["agent"]
    acfg = agent["config"]
    assert acfg["trajectory_sampling"]["time_horizon"] == 3
    assert acfg["trajectory_sampling"]["interval_length"] == 0.5
    assert acfg["ego_fut_mode"] == 64
    assert acfg["diff_decoder_layers"] == 2
    assert acfg["refine_enable"] is True and acfg["refine_steps"] == 1
    assert acfg["refine_hidden_dim"] == 256
    assert acfg["refine_delta_clip_xy"] == 1.0 and acfg["refine_delta_clip_heading"] == 0.1
    assert acfg["pdm_score_weight"] == 1.5 and acfg["pdm_score_use_head"] is True
    assert acfg["pdm_score_use_for_selection"] is True
    assert acfg["b2d_pdm_score_enable"] is True and acfg["b2d_pdm_wrong_lane_allowed_floor"] == 0.85
    assert acfg["b2d_navigation_enable"] is True and acfg["b2d_navigation_require_features"] is True
    assert acfg["b2d_navigation_near_scale_m"] == 30.0 and acfg["b2d_navigation_far_scale_m"] == 80.0
    assert acfg["b2d_navigation_clip"] == 2.0 and acfg["b2d_navigation_gate_bias"] == 1.0
    assert acfg["b2d_navigation_fuse_scale"] == 1.0
    assert acfg["b2d_navigation_near_behind_tolerance_m"] == 1.0
    assert acfg["b2d_navigation_far_behind_tolerance_m"] == 3.0
    assert acfg["checkpoint_monitor"] == "val/b2d_pseudo_selected_score_epoch"
    assert acfg["checkpoint_filename"] == "best_b2d_firedrive_navigation"
    assert cfg["split"] == "trainval"
    assert cfg["dataloader"]["params"]["batch_size"] == 32
    assert cfg["trainer"]["params"]["max_epochs"] == 60
    assert cfg["trainer"]["params"]["accelerator"] == "gpu"
    assert cfg["trainer"]["params"]["devices"] == 1
    assert cfg["trainer"]["params"]["precision"] == "32-true"
    assert cfg["trainer"]["params"]["accumulate_grad_batches"] == 2
    assert agent["lr"] == 0.0002

    # Static code contract checks
    nav = (code / "navsim/agents/diffusiondrive/b2d_navigation.py").read_text()
    assert "nn.Linear(6, dim)" in nav and "b2d_navigation_require_features" in nav
    assert "cached feature" in nav and "clamp(-clip, clip)" in nav
    assert "torch.sigmoid" in nav and "validity[0] | validity[1]" in nav
    agent_b2d = (code / "navsim/agents/diffusiondrive/firedrive_b2d_agent.py").read_text()
    assert "downsample_route(global_plan_world_coord, 2)" in agent_b2d
    assert "downsample_route(global_plan_world_coord, 50)" in agent_b2d
    assert "tp_near" in agent_b2d and "tp_far" in agent_b2d
    assert "tp_near_valid" in agent_b2d and "tp_far_valid" in agent_b2d
    assert "strict=True" in agent_b2d and "b2d_navigation_enable" in agent_b2d
    assert "RoutePlanner" in agent_b2d and "route_point_to_local" in agent_b2d
    motion = (code / "navsim/agents/diffusiondrive/b2d/motion_agent.py").read_text()
    assert "b2d_mid" in motion and "histogram" in motion and "front_left" in motion
    assert "lidar_accum_frames != 2" in motion and "motion_compensated" in motion
    base = (code / "navsim/agents/diffusiondrive/b2d/base_agent.py").read_text()
    assert 'DIFFUSIONDRIVE_B2D_CAMERA_SCALE", 0.64' in base
    assert 'DIFFUSIONDRIVE_B2D_STITCH_MODE", "b2d_mid"' in base
    assert 'DIFFUSIONDRIVE_B2D_SIDE_CROP_RATIO", 0.30' in base
    assert 'DIFFUSIONDRIVE_B2D_SIDE_OVERLAP_RATIO", 0.17' in base
    assert 'DIFFUSIONDRIVE_B2D_JPEG_QUALITY", 20' in base
    assert '"CAM_FRONT"' in base and '"CAM_FRONT_LEFT"' in base and '"CAM_FRONT_RIGHT"' in base
    assert 'yaw": -55.0' in base and 'yaw": 55.0' in base and 'fov": 70' in base
    assert 'x": 0.80' in base and 'y": -0.55' in base and 'y": 0.55' in base and 'z": 1.60' in base
    assert 'x": -1.4' in base and '"IMU"' in base and '"GPS"' in base and '"SPEED"' in base
    assert '"LIDAR_TOP"' in base and '"range": 64' in base and '"points_per_second"' in base
    assert 'self.lidar_z_offset = _env_float("DIFFUSIONDRIVE_B2D_LIDAR_Z_OFFSET", 2.0)' in base
    assert 'self.lidar_min_z = _env_float("DIFFUSIONDRIVE_B2D_LIDAR_MIN_Z", 0.2)' in base
    assert 'self.lidar_max_z = _env_float("DIFFUSIONDRIVE_B2D_LIDAR_MAX_Z", 100.0)' in base
    assert 'self.history_frames = _env_int("DIFFUSIONDRIVE_B2D_HISTORY_FRAMES", 4)' in base
    assert "cv2.resize(stitched, (1024, 256)" in base
    ctrl = (code / "navsim/agents/diffusiondrive/b2d/controller.py").read_text()
    assert "AutoMoTTrajectoryController" in ctrl and "trajectory-derived steering" in ctrl
    assert "waypoint_frame" in ctrl and "front_left" in ctrl and "pad" in ctrl
    assert 'self.steer_sign = _env_float(' in ctrl and '"DIFFUSIONDRIVE_B2D_AUTOMOT_STEER_SIGN", -1.0' in ctrl
    model = (code / "navsim/agents/diffusiondrive/transfuser_model_v2.py").read_text()
    assert "initialize_navigation(self, config)" in model and "encode_navigation(self, features, status_encoding)" in model
    assert "status_encoding + self._config.b2d_navigation_fuse_scale * navigation" in model
    tcfg = (code / "navsim/agents/diffusiondrive/transfuser_config.py").read_text()
    assert "b2d_navigation_enable: bool = False" in tcfg
    assert "b2d_navigation_near_scale_m: float = 30.0" in tcfg
    assert "b2d_navigation_far_scale_m: float = 80.0" in tcfg
    assert "b2d_navigation_clip: float = 2.0" in tcfg
    ev = (code / "scripts/b2d/evaluate.sh").read_text()
    assert "CARLA 0.9.15" in ev and "bench2drive220.xml" in ev and "CARLA_QUALITY_LEVEL=Epic" in ev
    assert "DIFFUSIONDRIVE_B2D_CAMERA_SCALE=0.64" in ev
    assert "DIFFUSIONDRIVE_B2D_STITCH_MODE=b2d_mid" in ev
    assert "DIFFUSIONDRIVE_B2D_SIDE_CROP_RATIO=0.30" in ev and "DIFFUSIONDRIVE_B2D_SIDE_OVERLAP_RATIO=0.17" in ev
    assert "DIFFUSIONDRIVE_B2D_JPEG_QUALITY=20" in ev
    assert "DIFFUSIONDRIVE_B2D_LIDAR_MODE=histogram" in ev and "DIFFUSIONDRIVE_B2D_LIDAR_COORDINATE_MODE=front_left" in ev
    assert "DIFFUSIONDRIVE_B2D_LIDAR_ACCUM_FRAMES=2" in ev and "DIFFUSIONDRIVE_B2D_LIDAR_MOTION_COMPENSATION=1" in ev
    assert "DIFFUSIONDRIVE_B2D_LIDAR_ROTATION_FREQUENCY=10" in ev and "DIFFUSIONDRIVE_B2D_LIDAR_POINTS_PER_SECOND=600000" in ev
    assert "DIFFUSIONDRIVE_B2D_LIDAR_SENSOR_TICK=0.05" in ev and "DIFFUSIONDRIVE_B2D_LIDAR_Z_OFFSET=2.0" in ev
    assert "DIFFUSIONDRIVE_B2D_CONTROLLER=automot" in ev and "DIFFUSIONDRIVE_B2D_PID_FRAME=pad" in ev
    assert "firedrive_b2d_agent.py" in ev and "--track=SENSORS" in ev
    doc = (code / "docs/b2d.md").read_text()
    doc_flat = " ".join(doc.split())
    assert "CARLA 0.9.15" in doc_flat and "three-camera panorama" in doc_flat and "b2d_mid" in doc_flat
    assert "AutoMoT" in doc_flat and "train + val" in doc_flat and "not a held-out validation protocol" in doc_flat
    assert "weights-only export" in doc_flat and "ROUTES_SUBSET=24211" in doc_flat and "front-left LiDAR" in doc_flat
    readme = (code / "README.md").read_text()
    readme_flat = " ".join(readme.split())
    assert "FireDrive_riskattn64_single_gpu-915.ckpt" in readme_flat and "71.43" in readme_flat and "42.73" in readme_flat
    assert "DiffusionDrive" in readme_flat and "Bench2Drive" in readme_flat and "Git LFS" in readme_flat
    attrs = (code / ".gitattributes").read_text()
    assert "filter=lfs" in attrs and "*.npy binary" in attrs and "*.png binary" in attrs
    assert "MIT License" in (code / "LICENSE").read_text()
    assert "Copyright (c) 2024 HUST Vision Lab" in (code / "LICENSE").read_text()

    print("OK: FIRE-Drive paper/HTML/code metadata/license/static contract check (CPU only).")
    print("  arXiv 2611.22297v1 (2026-11-17, cs.RO/cs.AI, comments 12 pages/8 figures; HTML 5 tables I-V; PDF 17,278KB not downloaded; paper CC BY 4.0; no venue/journal ref; Xidian University/Key Laboratory of Collaborative Intelligence Systems)")
    print("  repo Latte00/FIRE-drive commit af730e23739bef01eac6ca4ec786aca56ae1298a (2026-10-23; main; root MIT LICENSE Copyright 2024 HUST Vision Lab + 2026 Anonymous Authors); tree 252 entries/207 blobs/9,363,620B raw; snapshot code/ 38 selected text/code files/854,141B (24 Python/18,637 lines) + 6 root files; checkpoints are 134B Git-LFS pointers (257,014,380B/257,059,798B) not downloaded; no datasets/weights/images")
    print("  method: DiffusionDrive-based E2E diffusion planner (ResNet34; 64 ego modes; 2-layer decoder; 1 refinement; T_c=3): feasible dynamic anchor initialization (semantic drivability + ego reachability), mode-conditioned BEV risk context/scorer risk bias/supervision, cached high-quality candidate supervision (103,288 scenes; 48.98% effective/51.02% skip; validity+geometry+>GT filters) and lightweight refinement")
    print("  results (paper HTML/README, 未实测): NAVSIM-v1 navtest NC98.9/DAC97.5/EP87.6/TTC95.8/C100/PDMS91.5 vs DiffusionDriveV2 91.2/DriveSuprim89.9/DiffusionDrive88.1; Bench2Drive 220 routes DS71.43/SR42.73% vs SoAD70.47/41.36/DIVER68.90/36.75/Diffusion-Phy67.49/36.51/SafeDrive66.77/42.40; Table3 ablation 88.1->89.0->90.3->91.3->91.5; Table4 w/o anchor91.1/w/o risk90.7; Table5 matched scorer91.0 vs90.4/90.3")
    print("  B2D code contract: CARLA0.9.15+Bench2Drive+Bench2DriveZoo; default bench2drive220.xml; Epic; 3 cams CAM_FRONT(0.80,0,1.60,yaw0)/CAM_FRONT_LEFT(0.27,-0.55,1.60,yaw-55)/CAM_FRONT_RIGHT(0.27,+0.55,1.60,yaw+55) FOV70 scale0.64=1024x576; b2d_mid stitch side crop/overlap .30/.17 JPEG20->1024x256; IMU(-1.4,0,0,tick.05)/GPS(-1.4,0,0,tick.01)/SPEED20Hz; LiDAR_TOP(0,0,2.0,range64,rot10,600k pts/s,tick.05) 2 motion-compensated half-scans front_left histogram zoff2/minz.2/maxz100; near/far route points 30m/80m clip2.0 gateBias1.0; AutoMoT-style trajectory-only controller; train+val recipe/val monitor not held-out")
    print("  CPU checks: 24 Python/18,637 lines AST-pass; 3 YAML safe_load pass (b2d training + hydra + 81 overrides); config/static B2D navigation/model/sensor/controller/eval-script/docs/README/LFS-attribute checks pass; no torch/CUDA/NAVSIM/Bench2Drive/CARLA/datasets/weights")
    print("  caveats: 3-camera b2d_mid not S7 fixed-rig 6V+5radar; B2D 220 not 0.0.4; LFS weights not downloaded; train+val recipe; single-frame/short-horizon T_c=3/candidate subset limits; planner risk/supervision watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
