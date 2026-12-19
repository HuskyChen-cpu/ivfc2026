#!/usr/bin/env python3
"""CPU-only StreamOcc paper/HTML v3/project-page/curated GitHub code snapshot contract check."""
from __future__ import annotations

import ast
import collections
import json
import os
import subprocess
import sys
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/streamocc")
COMMIT = "067df1c69e13408ee588841adb7936393b42cc92"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("StreamOcc")
    assert d["title"] == "StreamOcc: 4D Gaussian Splatting for Stream Occupancy Forecasting"
    assert d["arxiv"] == "2612.05243"
    assert "v3" in d["version"] and "2026-12-03" in d["version"] and "2026-12-11" in d["version"]
    assert "AAAI-27" in d["version"] and "cs.CV" in d["version"] and "cs.AI" in d["version"]
    assert "HTML 6 tables/4 figures" in d["version"] and "PDF not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"] and "no LICENSE file" in d["version"]
    assert "setup.py metadata declares Apache-2.0" in d["version"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Ye Wu" and d["authors"][-1] == "Yunfeng Ai"
    aff = " ".join(d["affiliations"])
    assert "University of Chinese Academy of Sciences" in aff and "Institute of Automation" in aff and "Waytous" in aff
    assert d["project_page"].startswith("https://jupwalker.github.io/StreamOcc/") and "HTTP 200" in d["project_page"]
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "NO LICENSE file" in lic and "license None" in lic and "Apache License 2.0" in lic and "OpenMMLab" in lic
    deps = d["license"]["deps"]
    assert "CUDA 11.8" in deps and "torch==2.0.1+cu118" in deps and "mmcv-full 1.7.0" in deps
    assert "8 NVIDIA L20 GPUs 48 epochs" in deps and "8.0 FPS on RTX 4090" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No weights/checkpoints/data in repo" in d["weights"]["available"]
    assert "ckpts/checkpoint.pth" in d["weights"]["available"] and "AD-MLP" in d["weights"]["available"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/jupwalker/StreamOcc" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-12-11T06:15:59Z" in rs and "2026-12-03T08:08:45Z" in rs
    assert "API size 100,082KB" in rs and "6 stars/0 forks" in rs and "license None" in rs
    assert "8 commits" in rs and "0 releases" in rs and "tree 298 entries/237 blobs/1,730,587B raw" in rs
    assert "6 root files + code/ 237 files/1,730,587B" in rs and "192 Python/40,385 lines" in rs
    assert "all 237 blobs retained" in rs
    cc = d["code"]["cpu_check"]
    assert "192 Python AST (40,385 lines) pass" in cc and "7 JSON parse pass" in cc and "4 shell scripts bash -n pass" in cc
    assert "no unit tests" in cc and "not run" in cc and "no GPU/CUDA/CARLA" in cc

    assert audit["arxiv"] == "2612.05243v3" and audit["paper_date"] == "2026-12-03" and audit["paper_revision_date"] == "2026-12-11"
    assert audit["paper_tables"] == 6 and audit["paper_figures"] == 4
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["authors"] == d["authors"] and audit["project_page"] == "https://jupwalker.github.io/StreamOcc/"
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert "license None" in audit["repo_license"] and "no LICENSE file" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "237 files/1,730,587B" in lc and "192 Python/40,385 lines" in lc and "no LICENSE file" in lc
    assert "no tests suite" in lc and "no caches" in lc
    assert "2612.05243v3" in source and "2612.05243" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "2026-12-11T06:15:59Z" in commits and "8 commits total" in commits

    pipe = d["method"]["pipeline"]
    assert "5 multi-view frames" in pipe and "2s" in pipe and "1,000 learnable Gaussian queries" in pipe
    assert "1,4,16,24,32,48" in pipe and "7 learnable parameters" in pipe and "μ_i(t0)=μ_i+v_i(t0-μ_t,i)" in pipe
    assert "d_4D" in pipe and "L_total=λ_CE L_CE + L_Lovász + λ_traj L_ego-traj" in pipe
    assert "visibility masks not used" in pipe and "6 future ego trajectory points" in pipe

    mr = d["metrics_results"]
    ds = mr["dataset"]
    assert "Occ3D-nuScenes" in ds and "700 training" in ds and "150 validation" in ds and "200x200x16" in ds
    assert "8.0 FPS on single RTX 4090" in ds and "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in ds
    t1 = mr["table1_occupancy_forecasting"]
    assert "StreamOcc (Ours) 15.28/13.76/12.10/13.71, 23.76/22.67/21.23/22.55, 8.0 FPS" in t1
    assert "SparseWorld 14.93/13.15/11.51/13.20, 22.96/22.10/21.05/22.03, 8.0" in t1
    assert "Discrete 3D Gaussian 14.43/13.02/11.70/13.05" in t1 and "GaussianAD 6.29/5.36/4.58/5.41" in t1
    t2 = mr["table2_motion_planning"]
    assert "StreamOcc† 0.16/0.20/0.25/0.20, 0.07/0.15/0.19/0.14" in t2
    assert "SparseWorld† 0.19/0.25/0.36/0.27, 0.11/0.29/0.46/0.29" in t2
    assert "UniAD 0.48/0.96/1.65/1.03, 0.05/0.17/0.71/0.31" in t2
    t345 = mr["table3_4_5_ablations"]
    assert "1000/48 13.71/22.55/0.20/0.14" in t345 and "2000/48 13.82/22.74/0.20/0.17" in t345
    assert "Planar/Planar 13.71/22.55/0.20/0.14" in t345
    assert "w/o Ego State 11.41/20.90/0.88/0.80" in t345 and "Full 13.71/22.55/0.20/0.14" in t345
    t6 = mr["table6_intermediate_timestamps"]
    assert "15.10/23.39" in t6 and "14.66/23.30" in t6 and "11.92/21.23" in t6 and "10.90/20.08" in t6
    lim = mr["limitations"]
    assert "fixed primitive budget" in lim and "Gaussian-to-voxel sampling" in lim and "discretely annotated frames" in lim
    assert "no LICENSE file" in lim and "8 L20 GPUs/48 epochs" in lim and "closed-loop/CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in lim

    ca = d["code_audit"]
    assert "GitHub jupwalker/StreamOcc" in ca["repo_check"] and COMMIT in ca["repo_check"]
    assert "API size 100,082KB" in ca["repo_check"] and "6 stars/0 forks" in ca["repo_check"] and "license None" in ca["repo_check"]
    assert "tree 298 entries/237 blobs/1,730,587B raw" in ca["repo_check"]
    assert "Snapshot 6 root files + code/ 237 files/1,730,587B" in ca["contents"]
    assert "streamocc_base_traj.py" in ca["contents"] and "no LICENSE" in ca["contents"] and "no tests/ suite" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "192 Python AST (40,385 lines) pass" in tr and "7 JSON parse pass" in tr and "4 shell scripts bash -n pass" in tr
    assert "11 .cu/8 .h/7 .cpp not compiled" in tr and "no unit test suite" in tr and "no __pycache__/.pyc" in tr
    ln = ca["license_note"]
    assert "No LICENSE file" in ln and "setup.py metadata declares license='Apache License 2.0'" in ln and "OpenMMLab" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "No weights/checkpoints/data in repo" in comp["blockers"][0] and "CUDA11.8" in comp["blockers"][0]
    assert "nuScenes multi-view camera occupancy" in comp["blockers"][1] and "S7 fixed-rig 6V" in comp["blockers"][1]
    assert "open-loop AD-MLP trajectory planning" in comp["blockers"][2] and "8 FPS on RTX 4090" in comp["blockers"][2]
    assert "no LICENSE file/GitHub API license None" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    sh = sorted(p for p in files if p.suffix == ".sh")
    assert len(files) == 237 and len(py) == 192 and len(sh) == 4
    assert sum(p.stat().st_size for p in files) == 1730587
    assert sum(len(p.read_text(encoding="utf-8", errors="ignore").splitlines()) for p in py) == 40385
    ext = collections.Counter(p.suffix.lower() if p.suffix else p.name for p in files)
    assert ext[".py"] == 192 and ext[".cu"] == 11 and ext[".h"] == 8 and ext[".cpp"] == 7
    assert ext[".json"] == 7 and ext[".md"] == 4 and ext[".sh"] == 4 and ext[".txt"] == 2 and ext[".cfg"] == 1 and ext[".gitignore"] == 1
    forbidden = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf", ".mp4", ".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pkl", ".pickle", ".whl", ".pyc", ".bin", ".zip", ".bag", ".xz", ".gz", ".so"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p) and ".git" not in p.parts, p
    assert not (code / "LICENSE").exists()
    assert not (code / "tests").exists()
    for p in py:
        ast.parse(p.read_text(encoding="utf-8", errors="ignore"))
    for p in sorted(p for p in files if p.suffix == ".json"):
        json.loads(p.read_text(encoding="utf-8", errors="ignore"))
    for p in sh:
        r = subprocess.run(["bash", "-n", str(p)], capture_output=True, text=True)
        assert r.returncode == 0, (p, r.stderr)
    readme = (code / "README.md").read_text()
    assert "StreamOcc" in readme and "AAAI 2027" in readme and "jupwalker.github.io/StreamOcc" in readme
    assert "2612.05243" in readme and "SparseWorld" in readme
    setup_py = (code / "setup.py").read_text()
    assert "Apache License 2.0" in setup_py and "Apache Software License" in setup_py
    req = (code / "requirements.txt").read_text()
    assert "torch==2.0.1+cu118" in req and "mmcv-full==1.7.0" in req and "mmdet==2.28.0" in req
    assert "mmsegmentation==0.30.0" in req and "nuscenes-devkit==1.2.0" in req
    docs_install = (code / "docs" / "install.md").read_text()
    assert "CUDA 11.8" in docs_install and "torch==2.0.1" in docs_install and "cu118" in docs_install
    docs_prep = (code / "docs" / "prepare_datasets.md").read_text()
    assert "ckpts/checkpoint.pth" in docs_prep and "Occ3D-nuScenes" in docs_prep and "AD-MLP" in docs_prep
    cfg = (code / "configs" / "streamocc" / "nuscenes-temporal" / "streamocc_base_traj.py").read_text()
    assert "type='StreamOcc4DTraj'" in cfg and "type='OPUSHead'" in cfg and "type='OPUSTransformer'" in cfg
    assert "num_query = 1000" in cfg and "num_layers = 6" in cfg and "num_frames = 5" in cfg and "num_fu_frames = 6" in cfg
    assert "frame_interval = 0.5" in cfg and "empty_idx = 17" in cfg
    det = (code / "mmdet3d" / "models" / "streamoccdetectors")
    assert "class StreamOcc4DTraj(OPUS)" in (det / "streamocc_4d_traj.py").read_text()
    assert "class OPUSHead" in (det / "opus_head.py").read_text()
    assert "class OPUSTransformer" in (det / "opus_transformer.py").read_text()
    assert "def sampling_4d" in (det / "opus_sampling.py").read_text()

    lines = [
        "OK: StreamOcc paper/HTML v3/project-page/curated GitHub code snapshot contract check (CPU only).",
        "  arXiv 2612.05243v3 (v1 2026-12-03/v3 2026-12-11, Accepted AAAI-27, cs.CV+cs.AI, HTML 6 tables/4 figures, PDF not downloaded, paper arXiv nonexclusive-distrib 1.0; 6 authors Ye Wu/Ruiqi Song/Nanxin Zeng/Junjie Cheng/Ximiao Li/Yunfeng Ai, UCAS School of AI/Institute of Automation CAS/Waytous; project page https://jupwalker.github.io/StreamOcc/ HTTP 200)",
        "  repo jupwalker/StreamOcc main commit 067df1c69e13408ee588841adb7936393b42cc92 (2026-12-11T06:15:59Z; created 2026-12-03T08:08:45Z; pushed 2026-12-15T07:28:56Z; API 100,082KB; 6 stars/0 forks; license None / NO LICENSE file; 8 commits; 0 releases; tree 298 entries/237 blobs/1,730,587B raw; snapshot 6 root + code/ 237 files/1,730,587B (192 Python/40,385 lines; 11 CU; 8 H; 7 CPP; 7 JSON; 4 MD; 4 SH; 2 TXT; 1 .cfg; .gitignore); all 237 blobs retained; no weights/data/PDF/images); setup.py metadata declares Apache-2.0, mmdet3d OpenMMLab headers/MIT notices",
        "  method: direct continuous 4D Gaussian field — 7 params/primitive (mu_i, mu_t,i, s_i, planar v_i, scale S_i, yaw R_i, opacity o_i), moving ego-centric frame, center mu_i+v_i(t0-mu_t,i), spatial/temporal Gaussian responses, weight o G sigma, alpha accumulation; 5 multi-view frames/2s + ego state, 1000 queries, 6-layer 4D Gaussian optimization with 1/4/16/24/32/48 Gaussians/query, attention <q_i,q_j>-lambda d_4D, loss lambda_CE L_CE+L_Lovasz+lambda_traj L_ego-traj (6 future points at 2Hz/3s), no visible masks",
        "  results (paper HTML v3, 未实测): Occ3D-nuScenes 700 train/150 val scenes at 2Hz, voxel 200x200x16 at 0.4m, 18 classes; Table 1 StreamOcc mIoU 15.28/13.76/12.10/13.71, IoU 23.76/22.67/21.23/22.55, 8.0 FPS (best mIoU all horizons/avg, second avg IoU) vs SparseWorld 14.93/13.15/11.51/13.20 & 22.96/22.10/21.05/22.03, Discrete 3DGS 14.43/13.02/11.70/13.05, OccWorld-D 11.55/8.10/6.22/8.62; Table 2 planning L2/collision: StreamOcc† 0.16/0.20/0.25/0.20 & 0.07/0.15/0.19/0.14 (lowest avg) vs SparseWorld† 0.19/0.25/0.36/0.27 & 0.11/0.29/0.46/0.29, GaussianAD 0.40/0.64/0.88/0.64 & 0.09/0.38/0.81/0.42; Table 6 intermediate timestamps Ours 0.5s 14.66/23.30, 1.5s 13.10/22.38, 2.5s 11.92/21.23 vs D3G 10.40/20.17, 10.29/19.31, 8.74/17.79",
        "  CPU checks: 192 Python AST (40,385 lines), 7 JSON parse, 4 shell bash -n pass; 11 CU/8 H/7 CPP not compiled; no LICENSE file; no tests suite; local missing torch==2.0.1+cu118/mmcv-full 1.7.0/mmdet/mmseg/mmengine/nuscenes-devkit/pyquaternion/torch-scatter/CUDA and data/checkpoints (nuScenes/Occ3D/OccWorld/AD-MLP/StreamOcc ckpt) not downloaded; training/inference/eval not run; no GPU/CUDA/CARLA; no __pycache__/.pyc",
        "  caveats: fixed primitive budget/Gaussian-to-voxel cost/discrete annotated frames; Occ3D-nuScenes only (open-loop AD-MLP planning metrics); no LICENSE file/GitHub API license None despite setup.py Apache-2.0 metadata; external nuScenes/Occ3D/OccWorld/AD-MLP data and weights not downloaded; 8 L20 GPUs/48 epochs; 8 FPS RTX 4090; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; S7/S5 4D Gaussian occupancy/trajectory world-model watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测",
    ]
    expected_out = "\n".join(lines) + "\n"
    print("\n".join(lines))
    assert cpu_out == expected_out, "cpu_check_output.txt must exactly match captured test stdout"


if __name__ == "__main__":
    main()
