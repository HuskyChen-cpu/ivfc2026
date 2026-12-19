#!/usr/bin/env python3
"""CPU-only KnUT paper/HTML v1/leaderboard/curated GitHub code snapshot contract check."""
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

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/knut")
COMMIT = "952a4d1c7ad36f7d09bdd16a6edf98437473cb8d"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("KnUT (Knowing Unknown Things)")
    assert d["title"] == "A Benchmark for Knowing Unknown Things in Multi-Modal Sensor Streams"
    assert d["arxiv"] == "2612.25570"
    assert "v1" in d["version"] and "2026-12-15" in d["version"] and "cs.CV" in d["version"] and "cs.LG" in d["version"]
    assert "24 pages, 12 figures" in d["version"] and "HTML 12 figures/6 tables" in d["version"]
    assert "no journal ref" in d["version"] and "PDF not downloaded" in d["version"]
    assert "CC BY 4.0" in d["version"] and "MIT" in d["version"] and "CC BY-NC-SA 4.0" in d["version"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Natalie Grabowsky" and d["authors"][-1] == "Hanno Gottschalk"
    aff = " ".join(d["affiliations"])
    assert "Technical University of Berlin" in aff and "University of Zagreb" in aff and "Heinrich-Heine-University" in aff
    assert d["project_page"].startswith("https://knut.math.tu-berlin.de/") and "Under construction" in d["project_page"]
    assert "CC BY 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "MIT LICENSE 1,073B" in lic and "SPADE via SynBoost CC BY-NC-SA 4.0" in lic and "CC BY 4.0" in lic
    deps = d["license"]["deps"]
    assert "torch==2.1.1+cu121" in deps and "mmcv 2.1.0" in deps and "hdf5" not in deps
    assert "not downloaded" in deps and "missing torch" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No weights/checkpoints in repo" in d["weights"]["available"]
    assert "10.5281/zenodo.25238248" in d["weights"]["available"] and "10.5281/zenodo.25235654" in d["weights"]["available"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/NGrabow/Knowing_Unknown_Things" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-12-15T12:41:54Z" in rs and "created 2026-12-09T12:22:49Z" in rs
    assert "API size 228KB" in rs and "0 stars/0 forks" in rs and "MIT LICENSE 1,073B" in rs
    assert "2 commits" in rs and "0 releases" in rs and "tree 235 entries/180 blobs/739,025B raw" in rs
    assert "6 root files + code/ 180 files/739,025B" in rs and "135 Python/18,010 lines" in rs
    assert "all 180 blobs retained" in rs
    cc = d["code"]["cpu_check"]
    assert "135 Python AST (18,010 lines) pass" in cc and "20 YAML safe_load pass" in cc
    assert "5 shell scripts" in cc and "test_baseline.py 13 synthetic checks + _all_pass pass" in cc
    assert "not run" in cc and "no GPU/CUDA/CARLA" in cc

    assert audit["arxiv"] == "2612.25570v1" and audit["paper_date"] == "2026-12-15"
    assert audit["paper_pages"] == 24 and audit["paper_tables"] == 6 and audit["paper_figures"] == 12
    assert audit["paper_html_tables"] == 6 and audit["paper_html_figures"] == 12
    assert audit["paper_license"] == "CC BY 4.0"
    assert audit["authors"] == d["authors"] and audit["project_page"] == "https://knut.math.tu-berlin.de/"
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert "MIT LICENSE 1,073B" in audit["repo_license"] and "SPADE CC BY-NC-SA 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "180 files/739,025B" in lc and "135 Python/18,010 lines" in lc and "13 checks + _all_pass pass" in lc
    assert "no other tests" in lc and "not run" in lc and "no caches" in lc
    assert "2612.25570v1" in source and "2612.25570" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "2026-12-15T12:41:54" in commits and "180 blobs" in commits

    pipe = d["method"]["pipeline"]
    assert "OAK-D LR Luxonis" in pipe and "Blickfeld Cube 1 Outdoor" in pipe and "786x480" in pipe and "48 scan lines" in pipe
    assert "14 sequences/1,799 frames" in pipe and "71 sequences/7,337 frames" in pipe
    assert "27 OoD objects" in pipe and "0.735% pixels" in pipe and "1.598% LiDAR points" in pipe
    assert "FV = 1-(i-N0)/(Nf-N0)" in pipe and "HD = (d-Df)/(D0-Df)" in pipe
    assert "Mask4Former3D" in pipe and "DeepLabV3+" in pipe and "UNO" in pipe

    mr = d["metrics_results"]
    assert "14 sequences/1,799 frames" in mr["dataset"] and "71 sequences/7,337 frames" in mr["dataset"]
    assert "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in mr["dataset"]
    assert "KnUT (ours) 7,337 test / 1,799 val" in mr["table1_comparison"]
    t2 = mr["table2_camera"]
    assert "UNO 3.35/96.30/75.47/47.44/54.02/40.11" in t2 and "2.57/0.21; 3/8/7; FV 0.14" in t2
    assert "UNO 8.02/94.16/80.61/50.87/50.35/48.17" in t2 and "7.11/0.35; 24/47/52; FV 0.03" in t2
    t3 = mr["table3_lidar"]
    assert "RbA 3.55/88.71/60.63" in t3 and "RbA 4.37/82.88/48.90" in t3 and "HD 0.59/0.65/0.65/0.28" in t3
    t4 = mr["table4_condition_breakdown"]
    assert "Aggregate All UNO 80.61/8.02" in t4 and "Snowy All 82.06/77.19" in t4 and "Remote Sensing 86.53/1.17" in t4
    t5 = mr["table5_tracking"]
    assert "UNO 7.11/0.348" in t5 and "MaxSoft 41.67/-23.230" in t5
    t6 = mr["table6_early_recognition"]
    assert "UNO 0.027/0.055/0.091/-0.055" in t6 and "MaxSoft -0.664/-0.387/-0.728/-0.750" in t6
    lim = mr["limitations"]
    assert "staged" in lim and "cargo-bike" in lim and "leaderboard under construction" in lim
    assert "SPADE CC BY-NC-SA 4.0" in lim and "no planner/controller/action policy" in lim and "closed-loop/CARLA0.9.16/B2D0.0.4" in lim

    ca = d["code_audit"]
    assert "GitHub NGrabow/Knowing_Unknown_Things" in ca["repo_check"] and COMMIT in ca["repo_check"]
    assert "2 commits" in ca["repo_check"] and "MIT LICENSE 1,073B" in ca["repo_check"]
    assert "tree 235 entries/180 blobs/739,025B raw" in ca["repo_check"]
    assert "6 root files" in ca["contents"] and "180 files/739,025B" in ca["contents"]
    assert "knut_ood_image_baselines/" in ca["contents"] and "evaluation_protocol_knut/" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "135 Python AST (18,010 lines) pass" in tr and "20 YAML safe_load pass" in tr
    assert "5 shell scripts" in tr and "13 checks + _all_pass all PASS" in tr
    assert "not run" in tr and "no __pycache__/.pyc" in tr
    ln = ca["license_note"]
    assert "MIT LICENSE 1,073B" in ln and "CC BY-NC-SA 4.0" in ln and "dataset CC BY 4.0" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Dataset/weights not downloaded" in comp["blockers"][0] and "Zenodo 10.5281/zenodo.25238248" in comp["blockers"][0]
    assert "cargo-bike rig" in comp["blockers"][1] and "not S7 fixed-rig 6V" in comp["blockers"][1]
    assert "staged OoD objects" in comp["blockers"][2] and "SPADE CC BY-NC-SA 4.0" in comp["blockers"][2]
    assert "Perception OoD benchmark only" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    yml = sorted(p for p in files if p.suffix in (".yaml", ".yml"))
    sh = sorted([p for p in files if p.suffix == ".sh"] + [p for p in files if p.suffix == ".sbatch"])
    assert len(files) == 180 and len(py) == 135 and len(yml) == 20 and len(sh) == 5
    assert sum(p.stat().st_size for p in files) == 739025
    assert sum(len(p.read_text(encoding="utf-8", errors="ignore").splitlines()) for p in py) == 18010
    ext = collections.Counter(p.suffix.lower() if p.suffix else p.name for p in files)
    assert ext[".py"] == 135 and ext[".yaml"] == 20 and ext[".md"] == 9 and ext["LICENSE"] == 8
    assert ext[".sh"] == 3 and ext[".sbatch"] == 2 and ext[".txt"] == 1 and ext[".gitignore"] == 1 and ext[".gitkeep"] == 1
    forbidden = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf", ".mp4", ".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pkl", ".pickle", ".whl", ".pyc", ".bin", ".zip", ".bag", ".nii", ".gz"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p) and ".git" not in p.parts, p
    for p in py:
        ast.parse(p.read_text(encoding="utf-8", errors="ignore"))
    for p in yml:
        yaml.safe_load(p.read_text(encoding="utf-8", errors="ignore"))
    for p in sh:
        r = subprocess.run(["bash", "-n", str(p)], capture_output=True, text=True)
        assert r.returncode == 0, (p, r.stderr)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, "tests/test_baseline.py"], cwd=code / "uno_tracking", env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr + r.stdout
    pass_lines = [l for l in r.stdout.splitlines() if l.strip()]
    assert len(pass_lines) == 14 and all(l.startswith("[PASS]") for l in pass_lines), pass_lines
    assert any("_all_pass" in l for l in pass_lines) and "13 synthetic checks" in cc

    readme = (code / "README.md").read_text()
    assert "KnUT" in readme and "MIT License" in readme and "CC BY-NC-SA 4.0" in readme
    assert "TODO: add download link and licence of the KnUT dataset" in readme
    lic_txt = (code / "LICENSE").read_text()
    assert "MIT License" in lic_txt and "Copyright (c) 2026 The KnUT Authors" in lic_txt
    cfg = yaml.safe_load((code / "knut_ood_lidar_baseline" / "conf" / "config_panoptic_3d_knut.yaml").read_text())
    assert cfg["general"]["mode"] == "test" and cfg["general"]["gpus"] == 1
    assert "59p1pq_ens0.ckpt" in cfg["general"]["ckpt_path"]
    kcfg = yaml.safe_load((code / "knut_ood_lidar_baseline" / "conf" / "data" / "knut_ood.yaml").read_text())
    assert kcfg["num_labels"] == 19 and len(kcfg["class_names"]) == 19 and kcfg["min_points"] == 50
    ereadme = (code / "evaluation_protocol_knut" / "README.md").read_text()
    assert "FPR95" in ereadme and "MOTA" in ereadme and "early recognition" in ereadme.lower()
    req = (code / "requirements.txt").read_text()
    assert "torch==2.1.1+cu121" in req and "mmcv==2.1.0" in req and "connected-components-3d==4.0.0" in req

    lines = [
        "OK: KnUT paper/HTML v1/leaderboard/curated GitHub code snapshot contract check (CPU only).",
        "  arXiv 2612.25570v1 (2026-12-15, cs.CV+cs.LG, 24 pages/12 figures, HTML 12 figures/6 tables, no journal ref, PDF not downloaded, paper CC BY 4.0; 6 authors Natalie Grabowsky/Anja Delic/Robin Chan/Tobias Riedlinger/Kira Maag/Hanno Gottschalk; TU Berlin/University of Zagreb/Heinrich-Heine-University Dusseldorf; leaderboard https://knut.math.tu-berlin.de/ HTTP 200 but under construction, not open for submissions, validation link coming soon)",
        "  repo NGrabow/Knowing_Unknown_Things main commit 952a4d1c7ad36f7d09bdd16a6edf98437473cb8d (2026-12-15T12:41:54Z; created 2026-12-09T12:22:49Z; API 228KB; 0 stars/0 forks; MIT LICENSE 1,073B; 2 commits; 0 releases; tree 235 entries/180 blobs/739,025B raw; snapshot 6 root + code/ 180 files/739,025B (135 Python/18,010 lines; 20 YAML; 9 MD; 8 LICENSE; 3 SH; 2 .sbatch; TXT; .gitignore; .gitkeep); all 180 blobs retained; no weights/data/PDF/images)",
        "  dataset: validation 14 sequences/1,799 frames (Zenodo 10.5281/zenodo.25238248; link coming soon) + private test 71 sequences/7,337 frames; total 85 seq/9,136 frames; OoD 0.735% pixels/1.598% LiDAR points; 27 OoD objects/9 val categories; scenarios Classic/Occlusion/Remote sensing up to 200m; cargo-bike OAK-D LR 786x480@30Hz camera + Blickfeld Cube 1 Outdoor 48-line 11.14Hz LiDAR; tasks pixel/point OoD detection, instance tracking, early-recognition FV/HD; data CC BY 4.0 per paper (repo README download/license TODO); aux depth/RADAR Zenodo 10.5281/zenodo.25235654",
        "  results (paper HTML v1, 未实测): camera val UNO AP 75.47/FPR95 3.35/F1 47.44/sIoU 54.02/PPV 40.11/MOTP 2.57/MOTA 0.21/FV 0.14; test UNO AP 80.61/FPR95 8.02/F1 50.87/sIoU 50.35/PPV 48.17/MOTP 7.11/MOTA 0.35/FV 0.03 vs SynBoost 19.95/39.54, EntrMax 19.15/52.06, MaxSoft 7.77/44.64; LiDAR test RbA tp/pp 4.37/recall 82.88/sIoU 48.90/MOTP 264.74/FV 0.23/HD 0.31; test UNO aggregate large 84.30/2.92, medium 44.97/91.01, small 18.54/94.60, snowy 82.06/77.19, remote 86.53/1.17; tracking test UNO 7.11/0.348 vs SynBoost 22.46/-8.309; early recognition UNO 0.027/0.055/0.091/-0.055",
        "  CPU checks: 135 Python AST (18,010 lines), 20 YAML safe_load, 5 shell bash -n pass; uno_tracking/tests/test_baseline.py 13 synthetic checks + _all_pass pass (14 [PASS]); no other tests; missing torch/torchvision/mmcv/mmseg/mmdet/mmengine/pytorch_lightning/hydra/omegaconf/open3d/connected_components_3d/ood_metrics and data/weights not downloaded, baselines/tracking/evaluation not run; no GPU/CUDA/CARLA; no __pycache__/.pyc",
        "  caveats: staged OoD on real roads, cargo bike <=20km/h, single 786x480 camera + 48-line LiDAR (not fixed-rig 6V+5 radar/LiDAR), validation only 14 sequences/test private, leaderboard under construction/validation link coming soon, repo README dataset link/licence TODO, external weights/SPADE CC BY-NC-SA 4.0 third-party, no planner/action labels/closed-loop/CARLA0.9.16/B2D0.0.4/S5/LEAD; S7/S5 multimodal OOD perception benchmark watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测",
    ]
    expected_out = "\n".join(lines) + "\n"
    print("\n".join(lines))
    assert cpu_out == expected_out, "cpu_check_output.txt must exactly match captured test stdout"


if __name__ == "__main__":
    main()
