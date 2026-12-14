#!/usr/bin/env python3
"""CPU-only HUGSIM paper/code/interface compatibility check.

Reads local snapshot of hyzhou404/HUGSIM commit 62c690d + FACTS.
No simulator run, no CUDA, no scenes, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/hugsim")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    readme = (REPO / "README.md").read_text()
    pixi = (REPO / "pixi.toml").read_text()
    closed = (REPO / "closed_loop.py").read_text()
    env_py = (REPO / "sim/hugsim_env/envs/hug_sim.py").read_text()
    score_py = (REPO / "sim/utils/score_calculator.py").read_text()
    sim_utils = (REPO / "sim/utils/sim_utils.py").read_text()
    kin = yaml.safe_load((REPO / "configs/sim/kinematic.yaml").read_text())
    base = yaml.safe_load((REPO / "configs/sim/nuscenes_base.yaml").read_text())
    data_readme = (REPO / "data/README.md").read_text()

    assert d["name"] == "HUGSIM" and d["arxiv"] == "2412.01718"
    assert "v1 (2024-12-02)" in d["version"]
    assert "nonexclusive" in d["paper_license"]
    assert d["repo_license"] == "MIT"
    assert license_text.startswith("MIT License")
    assert "X-Dimensional Representations Lab" in license_text
    assert audit["github_license"] == "MIT"
    assert audit["commit"].startswith("62c690d")
    assert d["repo_commit"].startswith("62c690d")
    assert "Zhejiang University" in str(d["affiliations"])
    assert any("Huawei" in a for a in d["affiliations"])

    assert d["type"].startswith("3DGS closed-loop simulator")
    assert d["carla_dependency"] is False
    # No CARLA import in snapshot python files.
    for pyf in REPO.rglob("*.py"):
        txt = pyf.read_text(errors="ignore")
        assert "import carla" not in txt and "from carla" not in txt, pyf

    # pixi/dependency facts.
    assert 'python = "==3.11.10"' in pixi
    assert 'torch = { version = "==2.4.1", index = "https://download.pytorch.org/whl/cu118" }' in pixi
    assert 'gymnasium = "==1.1.1"' in pixi
    assert "gsplat = { git = \"https://github.com/hyzhou404/HUGSIM_splat.git\"" in pixi
    assert "tinycudann" in pixi and "pytorch3d" in pixi and "simple-knn" in pixi
    assert "apex" in pixi and "install-apex" in pixi
    assert "install [pixi]" in readme
    assert "CUDA" in readme and "install-apex" in readme

    # Camera configs: 6 cameras, 800x450, nuScenes FOV close to fixed-rig but not equal.
    cams = {}
    for name in ("nuscenes", "kitti360", "waymo", "pandaset"):
        cfg = yaml.safe_load((REPO / f"configs/sim/{name}_camera.yaml").read_text())
        cams[name] = cfg["cams"]
        assert len(cfg["cams"]) == 6
        for cname, c in cfg["cams"].items():
            assert c["intrinsics"]["W"] == 800 and c["intrinsics"]["H"] == 450
    assert list(cams["nuscenes"].keys()) == ["CAM_BACK", "CAM_BACK_LEFT", "CAM_BACK_RIGHT", "CAM_FRONT", "CAM_FRONT_LEFT", "CAM_FRONT_RIGHT"]
    nus = {k: v["intrinsics"]["fovx"] for k, v in cams["nuscenes"].items()}
    assert round(nus["CAM_FRONT"], 2) == 65.12
    assert round(nus["CAM_BACK"], 2) == 90.22
    assert 64.9 <= nus["CAM_FRONT_LEFT"] <= 65.0 and 64.9 <= nus["CAM_FRONT_RIGHT"] <= 65.0
    s7 = d["s7_compatibility"]
    assert s7["camera_count_matches"] is True and s7["camera_names_match"] is True
    assert s7["front_fov_hugsim_deg"] == 65.12 and s7["front_fov_fixed_rig_deg"] == 64.56
    assert s7["back_fov_hugsim_deg"] == 90.22 and s7["back_fov_fixed_rig_deg"] == 89.34
    assert round(nus["CAM_FRONT"] - 64.56, 2) == 0.56
    assert s7["lidar_radar_available"] is False
    assert s7["direct_dropin"] is False

    # Environment API.
    assert kin["dt"] == 0.25 and kin["min_acc"] == -2.0 and kin["max_acc"] == 2.0
    assert d["action_space"]["keys"] == ["steer_rate", "acc"]
    assert "action_space = spaces.Dict(" in env_py
    assert '"steer_rate": spaces.Box' in env_py and '"acc": spaces.Box' in env_py
    assert "self.observation_space = spaces.Dict(" in env_py
    for mod in ("'rgb'", "'semantic'", "'depth'"):
        assert mod in env_py
    assert "'lidar'" not in env_py and "'radar'" not in env_py
    assert "def reset(" in env_py and "def step(" in env_py
    assert "self.dt = self.kinematic['dt']" in env_py
    assert "info['collision']" in env_py and "info['rc']" in env_py
    assert "steer_rate, acc = action['steer_rate'], action['acc']" in env_py
    assert "self.velo += acc * self.dt" in env_py and "self.steer += steer_rate * self.dt" in env_py

    # closed_loop protocol and evaluator.
    assert "gymnasium.make('hugsim_env/HUGSim-v0'" in closed
    assert "obs_pipe = os.path.join(output, 'obs_pipe')" in closed
    assert "plan_pipe = os.path.join(output, 'plan_pipe')" in closed
    assert "os.mkfifo(obs_pipe)" in closed and "os.mkfifo(plan_pipe)" in closed
    assert "pickle.dumps((obs, info))" in closed
    assert "pickle.loads(pipe.read())" in closed
    assert "traj2control(plan_traj, info)" in closed
    assert "cnt > 400" in closed
    assert "hugsim_evaluate([save_data], ground_xyz, scene_xyz)" in closed
    for ad in ('uniad', 'vad', 'ltf'):
        assert f"args.ad == '{ad}'" in closed
    assert "NotImplementedError" in closed
    assert "def traj2control" in sim_utils
    assert "def hugsim_evaluate" in score_py
    assert "score_weight = {" in score_py and "'ttc': 5" in score_py and "'c': 2" in score_py
    assert "route_completion" in score_py and "hdscore" in score_py
    assert "NC×DAC" in d["benchmark"]["metric"] or "NC*DAC" in d["benchmark"]["metric"]

    # Config paths hardcoded internal /nas, benchmark samples.
    assert "/nas/users/hyzhou/" in base["uniad_path"]
    assert "/nas/datasets/nuScenes/raw/Trainval" in base["HD_map"]["path"]
    bench_files = list((REPO / "configs/benchmark/nuscenes").glob("*.yaml"))
    assert len(bench_files) == 5
    assert audit["config_samples"]["benchmark_yaml_count"] == 5
    scene = yaml.safe_load((REPO / "configs/benchmark/nuscenes/scene-0013-easy-00.yaml").read_text())
    assert scene["scene_name"] == "scene-0013" and scene["mode"] == "easy_00"
    assert "KITTI-360" in data_readme and "Waymo" in data_readme and "NuScenes" in data_readme and "PandaSet" in data_readme
    assert "interp_12Hz_trainval" in data_readme
    assert "hyzhou404/HUGSIM" in readme and "XDimLab/HUGSIM" in readme
    assert "closed_loop.py" in readme

    assert d["benchmark"]["table13_avg_hdscore_easy_medium_hard_extreme"]["UniAD"] == [0.487, 0.295, 0.273, 0.143]
    assert d["benchmark"]["table13_avg_hdscore_easy_medium_hard_extreme"]["LTF"] == [0.528, 0.246, 0.198, 0.081]
    assert d["benchmark"]["difficulty_levels"] == ["easy", "medium", "hard", "extreme"]
    assert s7["work_zone_scenarios"] is False
    assert "ExploreVLA" not in closed  # closed_loop.py itself has no ExploreVLA CLI option
    assert "ExploreVLA" in source
    assert "3D Gaussian Splatting" in abstract
    assert "over 400" in abstract or "400" in abstract
    assert any("no LiDAR/radar" in x for x in s7["blockers"])
    assert any("no work-zone" in x for x in s7["blockers"])
    assert "no GPU/CARLA runtime" in source.lower() or "not runtime-tested" in source

    print("OK: HUGSIM code/interface/compatibility check (CPU only).")
    print("  MIT commit 62c690d; arXiv 2412.01718v1; 3DGS Gymnasium env, not CARLA")
    print("  6 cameras 800x450; nuScenes front FOV 65.12 (S7 64.56), back 90.22 (S7 89.34)")
    print("  observation rgb/semantic/depth only (no LiDAR/radar); action steer_rate/acc dt=0.25")
    print("  FIFO obs_pipe/plan_pipe; closed_loop CLI only uniad/vad/ltf; max 400 steps")
    print("  CUDA source builds gsplat/pytorch3d/tinycudann/apex; scenes not downloaded")
    print("  not a work-zone/CARLA simulator; no runtime/GPU/CARLA")


if __name__ == "__main__":
    main()
