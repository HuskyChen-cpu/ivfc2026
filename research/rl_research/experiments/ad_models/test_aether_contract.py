#!/usr/bin/env python3
"""CPU-only AETHER paper/HTML v1/curated GitHub code contract check."""
from __future__ import annotations

import ast
import collections
import json
import subprocess
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/aether")
COMMIT = "7ae745c2bbd5d24dc6d6ceec5c6dcc6d43ffb575"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("AETHER")
    assert d["title"] == "AETHER: An Autonomous-driving Evaluation Testbed with High-fidelity Environment Reconstruction"
    assert d["arxiv"] == "2611.37062"
    assert "v1" in d["version"] and "2026-11-27" in d["version"] and "cs.CV" in d["version"]
    assert "no comments/journal ref" in d["version"] and "HTML 18 figures/21 tables/4 algorithms" in d["version"]
    assert "PDF not downloaded" in d["version"] and "CC BY 4.0" in d["version"]
    assert "research-only non-commercial" in d["version"]
    assert len(d["authors"]) == 9 and d["authors"][0] == "Siying Li" and d["authors"][-1] == "Haotian Shi"
    assert "Ying Ni" in d["authors"] and "Haotian Shi" in d["authors"]
    assert any("Tongji University" in a and "corresponding" in a for a in d["affiliations"])
    assert d["project_page"] is None
    assert "CC BY 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "AETHER RESEARCH-ONLY LICENSE" in lic and "2,304B" in lic and "non-commercial" in lic
    assert "DriveStudio" in lic and "SplatAD" in lic and "UniAD" in lic and "Difix3D" in lic and "NVIDIA" in lic
    assert "nuScenes CC BY-NC-SA 4.0" in lic and "LimSim GPL-3.0" in lic
    deps = d["license"]["deps"]
    assert "Python 3.10" in deps and "torch==2.7.0+cu128" in deps and "torchvision==0.22.0+cu128" in deps
    assert "numpy==1.26.4" in deps and "diffusers==0.25.1" in deps and "gsplat v1.3.0" in deps
    assert "missing torch/shapely/gsplat/nvdiffrast" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    w = d["weights"]["available"]
    assert "No weights/checkpoints/data in repo" in w and "mikkochi/AETHER_Demo" in w and "~700 MB" in w
    assert "DriveStudio reconstruction checkpoint" in w and "SMPL_NEUTRAL.pkl" in w
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/siyingli99/Aether" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-11-30T14:10:21Z" in rs and "created 2026-08-11T10:14:49Z" in rs
    assert "pushed 2026-11-30T14:10:24Z" in rs and "API size 3,380KB" in rs and "8 stars/0 forks" in rs
    assert "13 commits" in rs and "0 releases" in rs and "tree 1330 entries/1168 blobs/9,321,802B raw" in rs
    assert "curated snapshot 6 root files + code/ 291 files/1,643,400B" in rs
    assert "230 Python/31,633 lines" in rs and "49 YAML + 1 YML" in rs and "5 SH" in rs
    assert "excluded 877 files/7,678,402B" in rs and "third_party/ 845 files/6,317,446B" in rs
    assert "assets/ 6 files/616,887B" in rs and "web/ 26 files/744,069B" in rs
    cc = d["code"]["cpu_check"]
    assert "230 Python AST, 50 YAML safe_load, 5 SH bash -n pass" in cc
    assert "unittest tests.test_boundary + tests.test_sumo_export 6 tests OK" in cc
    assert "selected pytest 13 passed/2 failed (missing shapely)" in cc
    assert "local torch/shapely/gsplat/nvdiffrast" in cc and "no GPU/CUDA/CARLA" in cc

    assert audit["arxiv"] == "2611.37062v1" and audit["paper_date"] == "2026-11-27"
    assert audit["paper_tables"] == 21 and audit["paper_figures"] == 18 and audit["paper_algorithms"] == 4
    assert audit["paper_html_tables"] == 21 and audit["paper_html_figures"] == 18
    assert audit["paper_license"] == "CC BY 4.0"
    assert audit["authors"] == d["authors"] and audit["project_page"] is None
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert "AETHER RESEARCH-ONLY LICENSE" in audit["repo_license"] and "Other/NOASSERTION" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "291 files/1,643,400B" in lc and "230 Python/31,633 lines" in lc
    assert "877 files/7,678,402B" in lc and "no GPU/CUDA/CARLA" in lc
    assert "2611.37062v1" in source and "2611.37062" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "AETHER RESEARCH-ONLY LICENSE 2,304B" in commits
    assert "1330 entries / 1168 blobs / 9,321,802 bytes raw" in commits
    assert "291 selected text/code files / 1,643,400 bytes" in commits
    assert "7ae745c2bbd5d24dc6d6ceec5c6dcc6d43ffb575 2026-11-30T14:10:21Z Add AETHER paper header to README" in commits
    assert "193f16f235b4a91345ed92204ae1fa7054e630d8 2026-08-11T10:20:45Z" in commits

    pipe = d["method"]["pipeline"]
    assert "3D Gaussians" in pipe and "shared geometry" in pipe and "planar" in pipe
    assert "Novel-view restorer" in pipe and "fidelity flag" in pipe and "delta*" in pipe
    assert "route-anchored" in pipe or "Ground:" in pipe
    assert "7,147 nuScenes" in pipe and "1,138 crossings" in pipe and "motion matching" in pipe
    assert "kinematic bicycle" in pipe and "FIFO" in pipe and "pure_pursuit" in pipe
    assert "trajectories.csv" in pipe and "metrics.json" in pipe

    mr = d["metrics_results"]
    assert "nuScenes reconstructed scenes" in mr["dataset"] and "PandaSet" in mr["dataset"]
    assert "UniAD, VAD, TransFuser" in mr["dataset"] and "GaussianFusion" in mr["dataset"]
    assert "No CARLA/Bench2Drive/fixed-rig6V/S5" in mr["dataset"]
    assert "AETHER 16.9/25.5" in mr["table2_camera"] and "HUGSIM 37.4/60.7" in mr["table2_camera"]
    assert "AETHER .314/.474/2.85/.0066/.0626/.966" in mr["table3_lidar"]
    assert "SplatAD .337/.470/3.75/.0082/.0588/.967" in mr["table3_lidar"]
    assert "AETHER .267/6.9/.083/.015" in mr["table4_vru"]
    assert "sparse IDM traffic .52/.45, score .590" in mr["table5_ablation"]
    assert "w/o NVR .10/.15, score .372" in mr["table5_ablation"]
    assert "113/139, 195/9, 78%, 64%" in mr["table6_collisions"]
    assert "All: 113/139" in mr["table6_collisions"] or "All 113/139" in mr["table6_collisions"]
    assert "Table S11" in mr["table3_lidar"] and "AETHER 24.37/.746/.232" in mr["extra_tables"]
    lim = mr["limitations"]
    assert "not real-world fidelity" in lim and "traffic lights and weather not modeled" in lim
    assert "64% at-fault collisions" in lim
    assert "No CARLA0.9.16/B2D0.0.4" in lim

    ca = d["code_audit"]
    assert "GitHub siyingli99/Aether main commit" in ca["repo_check"] and "7ae745c2" in ca["repo_check"]
    assert "Snapshot 6 root files + code/ 291 files/1,643,400B" in ca["contents"]
    assert "excluded 877 files/7,678,402B" in ca["contents"] and "third_party/" in ca["contents"]
    assert "aether/config.py" in ca["code_structure"] or "config.py" in ca["code_structure"]
    assert "LidarV2Head" in ca["code_structure"] and "ReactiveTraffic" in ca["code_structure"]
    assert "HazardModel" in ca["code_structure"] and "Difix daemon/bridge" in ca["code_structure"]
    assert "230 Python AST/50 YAML/5 SH" in ca["tests_runtime"]
    assert "13 passed/2 failed" in ca["tests_runtime"] and "shapely" in ca["tests_runtime"]
    assert "RESEARCH-ONLY LICENSE 2,304B" in ca["license_note"]
    assert "THIRD_PARTY_NOTICES" in ca["license_note"] and "GPL-3.0" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Research-only non-commercial" in comp["blockers"][0]
    assert "No weights/checkpoints/data" in comp["blockers"][1] and "mikkochi/AETHER_Demo" in d["weights"]["available"]
    assert "not CARLA0.9.16/Bench2Drive0.0.4" in comp["blockers"][2]
    assert "Fidelity decays" in comp["blockers"][3] and "78% trusted" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 291 and len(py) == 230
    assert sum(p.stat().st_size for p in files) == 1643400
    assert sum(len(p.read_text(encoding="utf-8", errors="ignore").splitlines()) for p in py) == 31633
    ext = collections.Counter(p.suffix.lower() if p.suffix else p.name for p in files)
    assert ext[".py"] == 230 and ext[".yaml"] == 49 and ext[".yml"] == 1 and ext[".sh"] == 5
    assert ext[".md"] == 3 and ext[".txt"] == 1 and ext[".gitignore"] == 1 and ext["LICENSE"] == 1
    forbidden = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf", ".mp4", ".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pkl", ".pickle", ".whl", ".pyc", ".so", ".bin", ".zip", ".npz"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
        assert p.relative_to(code).parts[0] not in {"third_party", "assets", "web"}, p
    for p in py:
        ast.parse(p.read_text(encoding="utf-8", errors="ignore"))
    ys = sorted(p for p in files if p.suffix in {".yaml", ".yml"})
    assert len(ys) == 50
    for p in ys:
        yaml.safe_load(p.read_text(encoding="utf-8", errors="ignore"))
    shs = sorted(p for p in files if p.suffix == ".sh")
    assert len(shs) == 5
    for p in shs:
        subprocess.run(["bash", "-n", str(p)], check=True)
    readme = (code / "README.md").read_text(encoding="utf-8")
    assert "# AETHER" in readme or "AETHER: An Autonomous-driving Evaluation Testbed" in readme
    assert "UniAD, VAD, LTF, a VLA model" in readme and "3D Gaussians" in readme
    assert "mikkochi/AETHER_Demo" in readme and "AETHER_Demo" in readme
    assert "mikkochi/AETHER_Demo" in (code / "scripts" / "download_demo.py").read_text()
    assert "python -m aether run configs/scenarios/nuscenes-0383.yaml --agent uniad" in readme
    assert "AETHER RESEARCH-ONLY LICENSE" in (code / "LICENSE").read_text()
    notices = (code / "THIRD_PARTY_NOTICES.md").read_text()
    assert "DriveStudio" in notices and "SplatAD" in notices and "UniAD" in notices and "Difix3D" in notices
    assert "LimSim" in notices and "GPL-3.0" in notices and "nuScenes" in notices
    cfg = (code / "aether" / "config.py").read_text()
    assert "class SimConfig" in cfg and "dt: float = Field(0.25" in cfg and "max_steps: int = Field(40" in cfg
    assert 'tracker: Literal["pure_pursuit", "ilqr"]' in cfg
    assert "class RefineConfig" in cfg and 'model: str = "nvidia/difix"' in cfg and "max_side: int = Field(1024" in cfg and "timestep: int = Field(199" in cfg
    assert 'stop_on: list[str] = Field(default_factory=lambda: [' in cfg
    assert 'navigation: Literal["aligned", "logged_frames"]' in cfg or 'lookahead_s: float = Field(3.0' in cfg
    assert 'required_source: Literal["auto", "depth", "splatad", "v2"]' in cfg
    assert 'extrinsics: Literal["rig", "scene"]' in cfg
    cli = (code / "aether" / "cli.py").read_text()
    for cmd in ["run", "bench", "eval", "scenes", "agents", "import", "map", "doctor", "studio"]:
        assert f'"{cmd}"' in cli, cmd
    scen = (code / "configs" / "scenarios" / "nuscenes-0383.yaml").read_text()
    assert "scene: nuscenes-0383" in scen and "dt: 0.25" in scen and "max_steps: 39" in scen
    assert "type: limsim" in scen and "port: 8766" in scen and "required: true" in scen
    uniad = (code / "configs" / "agents" / "uniad.yaml").read_text()
    assert "protocol: tuple" in uniad and "CAM_FRONT, CAM_FRONT_RIGHT, CAM_FRONT_LEFT, CAM_BACK, CAM_BACK_LEFT, CAM_BACK_RIGHT" in uniad
    assert "output: {dt: 0.5, frame: lidar, axes: rfu}" in uniad
    metrics = (code / "aether" / "eval" / "metrics.py").read_text()
    assert "score = nc * dac * (5 * ttc + 2 * comfort + 5 * ep) / 12.0" in metrics
    assert "driving_score = rc * factor" in metrics and 'PENALTY = {"pedestrian": 0.50, "vehicle": 0.60, "static": 0.65, "off_road": 0.70, "wrong_route": 0.70}' in metrics
    assert "TTC_HORIZON = 0.9" in metrics
    traffic = (code / "aether" / "rl" / "traffic.py").read_text()
    assert "class ReactiveTraffic" in traffic and "IDM car-follower" in traffic
    vru = (code / "aether" / "vru" / "behavior.py").read_text()
    assert "class HazardModel" in vru and "b_gap: float = 0.197" in vru and "b_yield: float = 2.0" in vru
    assert "7147 decision samples, 1138 crossings" in vru and "class PedestrianBehavior" in vru
    lidar = (code / "aether" / "render" / "lidar_v2.py").read_text()
    assert "class LidarV2Head" in lidar and "blended_plane_range" in lidar and "fuse_return_range" in lidar
    assert "class GroundModel" in (code / "aether" / "scene" / "ground.py").read_text()
    refine = (code / "aether" / "refine" / "__init__.py").read_text()
    assert "class DifixDaemon" in refine and 'model_name: str = "nvidia/difix"' in refine
    env = (code / "environment.yml").read_text()
    assert "python=3.10" in env and "torch==2.7.0+cu128" in env and "torchvision==0.22.0+cu128" in env
    assert "numpy==1.26.4" in env and "diffusers==0.25.1" in env and "gsplat" in env and "nvdiffrast" in env
    req = (code / "requirements.txt").read_text()
    assert "xformers==0.0.30" in req and "timm==0.9.5" in req and "numpy==1.26.4" in req
    assert "gymnasium>=0.29" in req and "shapely>=2.0" in req and "PyYAML>=6.0" in req
    # Pure-Python boundary check from snapshot.
    sys.path.insert(0, str(code))
    from aether.eval.boundary import summarise

    rows = [
        {"value": 3.0, "metrics": {"pedestrian_collisions": 0, "at_fault_collisions": 0, "driving_score": 1.0, "min_pedestrian_distance_m": 3.0, "terminated_by": "time_limit"}},
        {"value": 1.0, "metrics": {"pedestrian_collisions": 1, "at_fault_collisions": 0, "driving_score": 0.5, "min_pedestrian_distance_m": 0.0, "terminated_by": "time_limit"}},
        {"value": 2.0, "metrics": {"pedestrian_collisions": 0, "at_fault_collisions": 0, "driving_score": 1.0, "min_pedestrian_distance_m": 3.0, "terminated_by": "time_limit"}},
        {"value": 4.0, "metrics": {"pedestrian_collisions": 0, "at_fault_collisions": 0, "driving_score": 1.0, "min_pedestrian_distance_m": 5.0, "terminated_by": "time_limit"}},
    ]
    s = summarise(rows)
    assert s["boundary"] == 2.0 and s["safe_auc"] == 0.8333 and s["min_gap"] == 3.0

    lines = [
        "OK: AETHER paper/HTML v1/curated GitHub code contract check (CPU only).",
        "  arXiv 2611.37062v1 (2026-11-27, cs.CV, no comments/journal ref, HTML 18 figures/21 tables/4 algorithms, PDF not downloaded, paper CC BY 4.0; 9 authors Siying Li/Yujia Zhao/Yuanbiao Cao/An Xie/Yuhang Chen/Jie Sun/Jian Sun/Ying Ni*/Haotian Shi*; College of Transportation, Tongji University; no project page, code link https://github.com/siyingli99/Aether)",
        "  repo siyingli99/Aether main commit 7ae745c2bbd5d24dc6d6ceec5c6dcc6d43ffb575 (2026-11-30T14:10:21Z; created 2026-08-11T10:14:49Z; pushed 2026-11-30T14:10:24Z; API 3,380KB; 8 stars/0 forks; 13 commits; 0 releases; AETHER RESEARCH-ONLY LICENSE 2,304B non-commercial; tree 1330 entries/1168 blobs/9,321,802B raw; curated snapshot 6 root + code/ 291 files/1,643,400B (230 Python/31,633 lines; 49 YAML+1 YML; 5 SH; 3 MD; 1 TXT; .gitignore+LICENSE); excluded 877 files/7,678,402B = third_party 845/6,317,446 + assets 6/616,887 + web 26/744,069; no weights/data/checkpoints/images/PDF)",
        "  method: closed-loop camera+LiDAR evaluation testbed on reconstructed 3D Gaussian driving logs: shared-geometry RGB+LiDAR (local-plane range, intensity/ray-drop MLP), NVR off-log restoration, detection-retention fidelity flag/trusted steps, route-anchored ground+suspension, reactive traffic (logged path/speed then IDM), interactive pedestrians/riders (hazard 7,147 decisions/1,138 crossings + motion matching/IK + bicycle lean), adapters UniAD/VAD/LTF/GaussianFusion/VLA/FIFO, CLI run/bench/eval/import/map/doctor/studio",
        "  results (paper HTML v1, 未实测): Table1 simulator features; Table2 camera FID 0/3m AETHER 16.9/25.5 vs HUGSIM37.4/60.7/OmniRe47.2/65.3; UniAD mAP .265/.242 VAD .170/.149 ADE .41/.38; Table3 LiDAR CD .314/RMSE 2.85/MedSE .0066 vs SplatAD .337/3.75/.0082; Table4 VRU root ADE .267/facing 6.9/body skate 10.3/interaction coll .008/rider contact .3; Table5 ablation sparse IDM .52/.45 score .590 vs w/o NVR .10/.15 .372; Table6 55 held-out at-fault replay/reactive 113/139, not-at-fault 195/9, trusted 78%, at-fault trusted 64%",
        "  CPU checks: 230 Python AST, 50 YAML safe_load, 5 SH bash -n pass; unittest tests.test_boundary+test_sumo_export 6 tests OK; selected pytest 13 passed/2 failed missing shapely; pure boundary summarise check pass; missing torch/shapely/gsplat/nvdiffrast/moviepy/omegaconf/huggingface_hub/gymnasium/trimesh/pyquaternion so no model/render/closed-loop; no GPU/CUDA/CARLA; no __pycache__/.pyc",
        "  caveats: AETHER research-only non-commercial license + Difix3D NVIDIA NC + nuScenes CC BY-NC-SA/BEDLAM/AMASS restrictions; no weights/data/checkpoints; requires external DriveStudio checkpoints/planner checkpoints/Difix/HF ~700MB demo/nuScenes/PandaSet + CUDA12.8/torch2.7/gsplat/nvdiffrast; fidelity decays >few m and is detection-retention diagnostic not real-world fidelity; reactive traffic no lane changes/untested realism; pedestrian fitted/conditions on crossing/yield prior; rider priors; no traffic lights/weather; 78% trusted steps; not CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD; S7/S5 Gaussian evaluation testbed/simulator watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测",
    ]
    expected_out = "\n".join(lines) + "\n"
    print("\n".join(lines))
    assert cpu_out == expected_out, "cpu_check_output.txt must exactly match captured test stdout"


if __name__ == "__main__":
    main()
