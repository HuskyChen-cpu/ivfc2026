#!/usr/bin/env python3
"""CPU-only RAPID paper/HTML v1/project-page/curated GitHub code contract check."""
from __future__ import annotations

import ast
import collections
import json
import sys
import tomllib
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/rapid")
COMMIT = "21c057c86ae87ca580dbe60c6db40c1ff7488440"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("RAPID")
    assert d["title"] == "RAPID: Route-Conditioned Diffusion for Controllable Motion Generation"
    assert d["arxiv"] == "2612.12293"
    assert "v1" in d["version"] and "2026-12-08" in d["version"] and "cs.RO" in d["version"]
    assert "HTML 14 figures/16 tables" in d["version"] and "PDF not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"] and "repo Apache-2.0" in d["version"]
    assert "AAAI 2027" in d["version"] and "AAAI 2027" in d["venue"]
    assert len(d["authors"]) == 6
    assert d["authors"] == ["Wenxing Lan", "Qingquan Zhang", "Jialin Liu", "Bo Yuan", "Huanhuan Chen", "Xin Yao"]
    aff = " ".join(d["affiliations"])
    assert "Southern University of Science and Technology" in aff and "Lingnan University" in aff
    assert "University of Science and Technology of China" in aff and "Bo Yuan corresponding" in aff
    assert d["project_page"] is None
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "Apache-2.0" in lic and "LICENSE 11,358B" in lic and "LICENSES/Apache-2.0.txt 11,358B" in lic
    assert "NOTICE.md 906B" in lic and "OptTrajDiff" in lic and "QCNet" in lic and "Zikang Zhou 2023" in lic
    deps = d["license"]["deps"]
    assert "torch>=2.0" in deps and "numpy>=1.21" in deps and "pytorch-lightning>=2.3,<2.6" in deps
    assert "torch-geometric>=2.3,<2.7" in deps and "av2>=0.3,<0.4" in deps
    assert "missing torch/torch_geometric/pytorch_lightning/av2" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No weights/checkpoints/datasets in repo" in d["weights"]["available"]
    assert "s_mean_D.npy" in d["weights"]["available"] and "none downloaded/verified" in d["weights"]["available"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/Joe12138/RAPID-Codebase" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-12-07T05:14:43Z" in rs and "created 2026-12-07T05:11:29Z" in rs
    assert "pushed 2026-12-07T05:14:50Z" in rs and "API size 90KB" in rs and "1 star/0 forks" in rs
    assert "Apache-2.0" in rs and "2 commits" in rs and "tree 60 entries/48 blobs/330,769B raw" in rs
    assert "curated snapshot 6 root files + code/ 48 files/330,769B" in rs and "42 Python/6,777 lines" in rs
    assert "2 MD; 1 TXT; 1 TOML; 2 no-ext=LICENSE+.gitignore" in rs and "all repo blobs retained" in rs
    cc = d["code"]["cpu_check"]
    assert "42 Python AST pass (6,777 lines)" in cc and "pyproject.toml toml parse pass" in cc
    assert "7 longitudinal profiles x 9 lateral offsets=63 candidates" in cc
    assert "local torch/torch_geometric/pytorch_lightning/av2" in cc and "no runtime import/training/inference" in cc

    assert audit["arxiv"] == "2612.12293v1" and audit["paper_date"] == "2026-12-08"
    assert audit["paper_tables"] == 16 and audit["paper_figures"] == 14
    assert audit["paper_html_tables"] == 16 and audit["paper_html_figures"] == 14
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["authors"] == d["authors"] and audit["project_page"] is None
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert "Apache-2.0" in audit["repo_license"] and "LICENSE 11,358B" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "48 files/330,769B" in audit["local_code_check"] and "42 Python/6,777 lines" in audit["local_code_check"]
    assert "runtime import/training/inference not run" in audit["local_code_check"]
    assert "2612.12293v1" in source and "2612.12293" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "Apache-2.0 (root LICENSE 11,358B" in commits
    assert "60 entries / 48 blobs / 330,769 bytes raw" in commits
    commit_lines = commits.split("commits (latest first):\n", 1)[1].strip().splitlines()
    assert len(commit_lines) == 2
    assert commit_lines[0].startswith(COMMIT + " 2026-12-07T05:14:43Z")
    assert commit_lines[-1].startswith("d20a65ec4f57aa45ad190ced2e65936654de6804 2026-12-07T04:25:44Z")
    assert "Initial RAPID codebase under Apache-2.0" in commit_lines[-1]

    mr = d["metrics_results"]
    assert "Argoverse 2 validation set" in mr["dataset"] and "WOMD validation set" in mr["dataset"]
    assert "SMART, OptTrajDiff, VBD, CMG-DMC" in mr["dataset"] and "10-step" in mr["dataset"]
    t1 = mr["table1_main"]
    assert "SMART 0.408/4.224/7.229/1.434/97.569" in t1
    assert "RAPID 0.507/2.492/6.452/0.169/99.775" in t1
    assert "SMART 0.428/6.629/8.278/14.948/83.491" in t1
    assert "RAPID 0.477/1.714/3.362/0.815/99.144" in t1 and "reduced 88%/94%" in t1
    t2 = mr["table2_control"]
    assert "OptTrajDiff Goal 0.895/1.681/1.833, Route 0.868/4.995/2.582" in t2
    assert "CMG-DMC Semantic 0.812/8.594/0.439; RAPID Route 0.998/0.523/1.407" in t2
    assert "0.998 control success rate at 1.4s" in t2
    t3 = mr["table3_ablation"]
    assert "AC SG 0.423/1.358/3.496/16.684/81.185" in t3
    assert "AF RI 0.417/2.194/5.428/0.764/99.083" in t3
    assert "IF RI (full RAPID) 0.507/2.492/6.452/0.169/99.775" in t3
    assert "23.629->0.764%" in t3 and "74.280->99.083%" in t3
    t4 = mr["table4_closed_loop"]
    assert "SMART 0.626/0.382/0.709/0.864" in t4 and "RAPID 0.673/0.449/0.766/0.874" in t4
    assert "+4.0% overall realism" in t4 and "+5.4%" in t4 and "+2.5%" in t4 and "+1.2%" in t4
    assert "RAPID 1.866/5.055" in mr["table7_diversity"] and "2.620/6.241" in mr["table7_diversity"]
    assert "RAPID 67.6/74.0" in mr["table8_feasibility"] and "GT reference 86.4/86.4" in mr["table8_feasibility"]
    t13 = mr["table13_route_selection"]
    assert "RAPID 2.064 (delta -0.318)" in t13 and "2.780 (+0.579)" in t13
    assert "oracle route 2.283 vs 2.026 (-0.257)" in t13 and "40.23%" in t13
    assert "rounD 0.535/2.224/2.865/0.000/98.72" in mr["table15_extra"] and "LC 0.446/4.426/9.834/0.000/100.00" in mr["table15_extra"]
    t16 = mr["table16_seeds"]
    assert "RAPID 0.502±0.000/2.720±0.039/7.063±0.282/0.056±0.010/99.922±0.016" in t16
    assert "RAPID 0.480±0.003/1.613±0.088/3.234±0.114/0.460±0.307/99.550±0.352" in t16
    lim = mr["limitations"]
    assert "Reference-route dependence" in lim and "40.23%" in lim and "matched 2.064 vs mismatched 2.780" in lim
    assert "fixed variance trade-off" in lim and "vehicles only" in lim
    assert "open-loop feasibility 67.6% vs GT 86.4%" in lim and "CARLA0.9.16/B2D0.0.4/fixed-rig6V" in lim
    pipe = d["method"]["pipeline"]
    assert "incremental Frenét latent representation" in pipe and "63 candidates per agent" in pipe
    assert "positive d points left of route" in pipe and "route encoder attention fusion" in pipe
    assert "unguided OPD DDPM/DDIM" in pipe
    assert "rapid-train" in pipe and "load_baked_scene" in pipe and "sample_futures" in pipe

    ca = d["code_audit"]
    assert "GitHub Joe12138/RAPID-Codebase main commit" in ca["repo_check"] and "Apache-2.0" in ca["repo_check"]
    assert "Snapshot 6 root files + code/ 48 files/330,769B" in ca["contents"]
    assert "LICENSE 11,358B" in ca["contents"] and "NOTICE.md 906B" in ca["contents"]
    assert "FrenetPrototypePrior" in ca["code_structure"] and "route_encoder.py" in ca["code_structure"]
    assert "Zikang Zhou" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "no QCNet checkpoint" in comp["blockers"][0] and "torch/torch_geometric" in comp["blockers"][0]
    assert "vehicle-only in AV2/WOMD" in comp["blockers"][1] and "CARLA0.9.16" in comp["blockers"][1]
    assert "reference routes" in comp["blockers"][2] and "pedestrian/cyclist" in comp["blockers"][2]
    assert "67.6% vs GT 86.4%" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 48, len(files)
    assert len(py) == 42, len(py)
    assert sum(p.stat().st_size for p in files) == 330769
    assert sum(len(p.read_text(encoding="utf-8-sig", errors="ignore").splitlines()) for p in py) == 6777
    ext = collections.Counter(p.suffix.lower() for p in files)
    assert ext[".py"] == 42 and ext[".md"] == 2 and ext[".txt"] == 1 and ext[".toml"] == 1 and ext[""] == 2
    forbidden = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf", ".mp4", ".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pkl", ".pickle", ".whl", ".pyc"}
    for p in files:
        assert p.suffix.lower() not in forbidden and p.suffix not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
    assert not (code / "tests").exists() and not (code / "LICENSES" / "Apache-2.0.txt").is_symlink()
    for p in py:
        ast.parse(p.read_text(encoding="utf-8-sig"))
    project = tomllib.loads((code / "pyproject.toml").read_text())
    assert project["project"]["requires-python"] == ">=3.9"
    assert "torch>=2.0" in project["project"]["dependencies"] and "numpy>=1.21" in project["project"]["dependencies"]
    assert project["project"]["scripts"]["rapid-train"] == "rapid.train:main"
    training = project["project"]["optional-dependencies"]["training"]
    assert "torch-cluster>=1.6" in training and "torch-scatter>=2.1" in training and "av2>=0.3,<0.4" in training
    readme = (code / "README.md").read_text()
    assert "# RAPID" in readme and "Route-Conditioned Diffusion for Controllable Motion Generation" in readme
    assert "AAAI 2027" in readme and "seven longitudinal profiles with nine lateral offsets to produce 63 candidates per agent" in readme
    assert "[1, 63, 60, 2]" in readme and "Positive `d` points to the left of the route" in readme
    assert "--qcnet-checkpoint" in readme and "s_mean_D.npy" in readme and "VT_k_D.npy" in readme
    assert "load_checkpoint" in readme and "sample_futures" in readme and "OptTrajDiff" in readme and "QCNet" in readme
    lic_txt = (code / "LICENSE").read_text()
    assert "Apache License" in lic_txt and "Version 2.0" in lic_txt
    assert "Apache License" in (code / "LICENSES" / "Apache-2.0.txt").read_text()
    notice = (code / "NOTICE.md").read_text()
    assert "OptTrajDiff" in notice and "QCNet" in notice and "Apache-2.0" in notice
    proto = (code / "src" / "rapid" / "prototypes.py").read_text()
    assert "class PrototypeConfig" in proto and "steps: int = 60" in proto and "dt: float = 0.1" in proto
    assert "accel_cap: float = 2.5" in proto and "accel_samples: int = 3" in proto
    assert "lateral_amplitude: float = 2.0" in proto and "lateral_step: float = 0.5" in proto
    assert "class FrenetPrototypePrior" in proto and "DEFAULT_LON_MODES" in proto
    sampling = (code / "src" / "rapid" / "sampling.py").read_text()
    assert "Run DDPM or DDIM with the same route priors used at training time" in sampling
    assert "OPD sampling requires a mean and standard deviation" in sampling and "def sample_opd(" in sampling
    frenet = (code / "src" / "rapid" / "frenet.py").read_text()
    assert "def project_xy_to_route_frenet_torch(" in frenet and "def route_frenet_to_xy_torch(" in frenet
    route_enc = (code / "src" / "rapid" / "route_encoder.py").read_text()
    assert "class RouteEncoder(" in route_enc and "class BasicConv1d(" in route_enc
    inf = (code / "src" / "rapid" / "inference.py").read_text()
    assert "def load_baked_scene(path: str | Path, *, history_steps: int = 50, future_steps: int = 60):" in inf
    assert "weights_only=False" in inf and "def load_checkpoint(" in inf and "def sample_futures(" in inf
    train = (code / "src" / "rapid" / "train.py").read_text()
    assert 'parser.add_argument("--qcnet-checkpoint", dest="qcnet_ckpt_path", type=Path)' in train
    assert "RAPID training requires the route prototype prior and OPD" in train
    assert "max_future_progress_m=170.0" in train and "test_batch_size=96" in train
    adapted = (code / "src" / "rapid" / "_runtime" / "modules" / "joint_diffusion_frenet.py").read_text()
    assert "Copyright (c) 2023, Zikang Zhou" in adapted and "Apache License, Version 2.0" in adapted

    lines = [
        "OK: RAPID paper/HTML v1/curated GitHub code contract check (CPU only).",
        "  arXiv 2612.12293v1 (2026-12-08, cs.RO, no comments/journal ref, HTML 14 figures/16 tables, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 6 authors Wenxing Lan/Qingquan Zhang/Jialin Liu/Bo Yuan/Huanhuan Chen/Xin Yao; Southern University of Science and Technology Dept CSE/Lingnan University School of Data Science/University of Science and Technology of China School of Computer Science; Bo Yuan corresponding; repo README states AAAI 2027)",
        "  repo Joe12138/RAPID-Codebase main commit 21c057c86ae87ca580dbe60c6db40c1ff7488440 (2026-12-07T05:14:43Z; created 2026-12-07T05:11:29Z; pushed 2026-12-07T05:14:50Z; API size 90KB; 1 star/0 forks; Apache-2.0 LICENSE 11,358B + LICENSES/Apache-2.0.txt 11,358B + NOTICE.md 906B; 2 commits; tree 60 entries/48 blobs/330,769B raw; curated snapshot 6 root files + code/ 48 files/330,769B (42 Python/6,777 lines; 2 MD; 1 TXT; 1 TOML; 2 no-ext=LICENSE+.gitignore); all 48 blobs retained, no weights/data/checkpoints/pdf/images/tests)",
        "  method: route-conditioned diffusion for topology-consistent controllable multi-vehicle motion generation; incremental Frenet latent representation (default D=10, history50/future60, dt0.1s); route-informed Gaussian prior from 7 longitudinal profiles x9 lateral offsets=63 candidates/agent, 60 steps, (delta_s,d) meters positive d left, validity mask remaining route; scene+route encoder attention fusion + joint denoising conditioned on vehicle-specific reference routes; unguided OPD DDPM/DDIM; rapid-train requires route prior+OPD, QCNet checkpoint, Frenet PCA arrays, baked AV2 graphs; inference load_baked_scene/load_checkpoint/sample_futures",
        "  results (paper HTML v1, 未实测): Table1 Realism/minADE/minFDE/ORR%/RCR% AV2 SMART .408/4.224/7.229/1.434/97.569, OptTrajDiff .442/2.283/5.907/1.507/97.533, VBD .404/3.720/8.903/5.230/94.014, CMG-DMC .367/5.269/14.486/17.856/80.345, RAPID .507/2.492/6.452/.169/99.775; WOMD RAPID .477/1.714/3.362/.815/99.144; off-road -88%/-94%, >99% RCR; Table2 control CSR/ORR%/GLs RAPID .998/.523/1.407; Table3 10-step IF RI .507/2.492/6.452/.169/99.775; Table4 closed-loop Meta Realism/Kinematic/Interactive/Map RAPID .673/.449/.766/.874; Table7 diversity PD/ED AV2 1.866/5.055 WOMD 2.620/6.241; Table8 kinematic feasibility open/closed RAPID67.6/74.0 vs GT86.4/86.4; Table13 route-selection matched2.064 mismatched2.780 oracle2.026 history route-ID agreement40.23%; Table15 rounD/LC; Table16 3-seed RAPID AV2/Kinematic .502/minADE 2.720; WOMD .480/1.613",
        "  CPU checks: 42 Python AST pass (6,777 lines), pyproject.toml tomllib parse pass; static README/NOTICE/license/source checks (PrototypeConfig steps60/dt.1/accel_cap2.5/accel_samples3/lateral_amplitude2.0/step.5, FrenetPrototypePrior, sample_opd DDPM/DDIM, RouteEncoder, load_baked_scene hist50/future60, load_checkpoint weights_only=False, sample_futures, train requires route prior+OPD and --qcnet-checkpoint, Zikang Zhou Apache-2.0 headers); local torch/torch_geometric/pytorch_lightning/av2/torch_cluster/torch_scatter/tensorboard missing so no runtime import/training/inference; no GPU/CUDA/CARLA; no __pycache__/.pyc",
        "  caveats: no weights/checkpoints/data/QCNet checkpoint/Frenet arrays/baked AV2 graphs/tests; local torch ecosystem missing; reference-route dependence/degraded map/history route-selection uncertainty (40.23% route-ID agreement, matched2.064 vs mismatched2.780); fixed prior variance tradeoff; vehicles only no pedestrians/cyclists; no hard kinematic/dynamic constraints (67.6% open-loop feasibility vs GT86.4%); predictor-targeted hard cases qualitative; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD; S7/S5 traffic simulation/controllable route-conditioned multi-vehicle motion generation watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测",
    ]
    expected_out = "\n".join(lines) + "\n"
    print("\n".join(lines))
    assert cpu_out == expected_out, "cpu_check_output.txt must exactly match captured test stdout"


if __name__ == "__main__":
    main()
