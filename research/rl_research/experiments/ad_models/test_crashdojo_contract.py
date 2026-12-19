#!/usr/bin/env python3
"""CPU-only CrashDojo paper/HTML/curated GitHub code contract check."""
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

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/crashdojo")
COMMIT = "e9dc83b79dd17d941d49208ae84c78db52eece49"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("CrashDojo")
    assert d["title"] == "CrashDojo: Accident-Grounded World Models as Closed-Loop Safety Examiners for Autonomous Driving Planners"
    assert d["arxiv"] == "2611.35682"
    assert "v1" in d["version"] and "2026-11-26" in d["version"] and "cs.RO" in d["version"]
    assert "24 pages, 5 figures, 12 tables" in d["version"] and "12 numbered tables/5 figures" in d["version"]
    assert "PDF not downloaded" in d["version"] and "CC BY 4.0" in d["version"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Bowen Jing" and d["authors"][-1] == "Haibao Yu"
    assert "Tuojing AI" in d["affiliations"] and "Xi'an Jiaotong University" in d["affiliations"]
    assert "King's College London" in d["affiliations"] and "The University of Hong Kong" in d["affiliations"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "Root Apache-2.0" in d["license"]["repo"] and "SAFE-SIM CC BY-NC 4.0" in d["license"]["repo"]
    assert "CCFM CC BY-NC 4.0" in d["license"]["repo"] and "NVIDIA Source Code License-NC" in d["license"]["repo"]
    assert "torch 1.13.1" in d["license"]["deps"] and "CUDA11.7" in d["license"]["deps"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/HaoyunT/CrashDojo" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-11-22T06:44:21Z" in rs and "870 entries/754 blobs/9,342,114B raw" in rs
    assert "752 selected text/code files/7,416,086B" in rs and "684 Python/155,393 lines" in rs
    assert "2 asset images blobs/1,926,028B" in rs and "framework_dark.png 1,076,949B" in rs and "teaser.gif 849,079B" in rs
    assert "684 Python AST pass" in d["code"]["cpu_check"] and "25 YAML safe_load pass" in d["code"]["cpu_check"]
    assert "test_request_loader_compat 8 tests OK" in d["code"]["cpu_check"]
    assert "test_train_cli 2 tests OK" in d["code"]["cpu_check"] and "torch missing" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No model weights/checkpoints/datasets" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert audit["paper_tables"] == 12 and audit["paper_figures"] == 5
    assert audit["paper_html_tables"] == 12 and audit["paper_html_figures"] == 5
    assert audit["paper_date"] == "2026-11-26" and audit["paper_license"] == "CC BY 4.0"
    assert "Apache-2.0" in audit["repo_license"] and "CC BY-NC 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "2611.35682v1" in source and COMMIT in source
    assert "12 numbered tables/5 figures" in source and "未实测" in source and "未实测" in abstract
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "2026-11-22T06:44:21Z" in commits
    assert "754 blobs / 9,342,114" in commits and "752 selected text/code files / 7,416,086" in commits
    assert "Apache-2.0" in commits and "HaoyunT/CrashDojo" in commits

    mr = d["metrics_results"]
    assert "57.50/34.50/10.50/1.11/.03799" in mr["nuplan_table2"]
    assert "55.50/34.50/20.00/3.97/.04138" in mr["nuplan_table2"]
    assert "59.00/9.67/18.67/1.79/.03672" in mr["nuplan_table2"]
    assert "CrashDojo Ego CR 32.50/Target CR 20.50/Target-BG 12.00/Body OR 23.68" in mr["nuscenes_table3"]
    assert "SAFE-SIM 23.00/11.50/16.00/30.54" in mr["nuscenes_table3"]
    assert "14.7+-2.9 / 8.31+-0.43" in mr["component_table4"]
    assert "Diffusion Planner A0 23.0+-1.0/5.26+-.89" in mr["component_table4"]
    assert "3 of 4" in mr["headline"] and "all 4" in mr["headline"]
    assert "48 cases" in mr["headline"] and "no independent human labels" in mr["headline"]
    assert "82%" in mr["limits"] and "no C5 merge" in mr["limits"]
    assert "CARLA0.9.16/Bench2Drive0.0.4" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "CCDiff/tbsim/trajdata" in comp["blockers"][0] and "not CARLA0.9.16" in comp["blockers"][0]
    assert "No datasets/weights/checkpoints" in comp["blockers"][1] and "CC BY-NC 4.0" in comp["blockers"][1]
    assert "Not a driving policy or S5 teacher" in comp["blockers"][2] and "82% longitudinal" in comp["blockers"][2]
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1] and cpu_out.startswith("OK:")

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 752, len(files)
    assert len(py) == 684, len(py)
    assert sum(p.stat().st_size for p in files) == 7416086
    assert sum(len(p.read_text(encoding="utf-8", errors="ignore").splitlines()) for p in py) == 155393
    ext = collections.Counter(p.suffix.lower() for p in files)
    assert ext[".py"] == 684 and ext[".yaml"] == 23 and ext[".yml"] == 2 and ext[".md"] == 21
    assert ext[".txt"] == 7 and ext[""] == 7 and ext[".json"] == 3 and ext[".sh"] == 3 and ext[".tex"] == 2
    forbidden = {".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".mp4", ".whl", ".pyc", ".pkl", ".h5", ".bin"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
    assert not (code / "assets").exists()
    for p in py:
        ast.parse(p.read_text(encoding="utf-8-sig"))
    yml = sorted(p for p in files if p.suffix.lower() in {".yaml", ".yml"})
    assert len(yml) == 25
    for p in yml:
        yaml.safe_load(p.read_text())
    jss = sorted(p for p in files if p.suffix.lower() == ".json")
    assert len(jss) == 3
    for p in jss:
        json.loads(p.read_text())
    shs = sorted(p for p in files if p.suffix.lower() == ".sh")
    assert len(shs) == 3
    for p in shs:
        subprocess.run(["bash", "-n", str(p)], check=True)
    assert "Apache License" in (code / "LICENSE").read_text()
    assert "CC BY-NC 4.0" in (code / "NOTICE").read_text() and "NVIDIA" in (code / "NOTICE").read_text()
    assert "CCDiff" in (code / "THIRD_PARTY_NOTICES.md").read_text() and "SAFE-SIM" in (code / "THIRD_PARTY_NOTICES.md").read_text()
    assert "Creative Commons Attribution-NonCommercial 4.0" in (code / "LICENSES/CC-BY-NC-4.0-CCFM.txt").read_text()
    assert "Creative Commons Attribution-NonCommercial 4.0" in (code / "LICENSES/CC-BY-NC-4.0-SAFE-SIM.txt").read_text()
    assert "Nvidia Source Code License-NC" in (code / "LICENSES/NVIDIA-TBSIM.txt").read_text()
    assert "Apache License" in (code / "LICENSES/Apache-2.0-CCDiff.txt").read_text()
    assert "Apache License" in (code / "LICENSES/tuplan_garage.txt").read_text()
    readme = (code / "README.md").read_text()
    assert "mixed-license repository" in readme and "CPU-only execution has not been validated" in readme
    assert "PyTorch 1.13.1" in readme and "CUDA 11.7" in readme and "All tests should pass" in readme
    assert "seed_summary_bounds.py" in readme and "contact_count_ranges.py" in readme
    assert "nuScenes" in readme and "nuPlan" in readme and "SAFE-SIM" in readme
    env = yaml.safe_load((code / "environment.yml").read_text())
    deps = " ".join(str(x) for x in env["dependencies"])
    assert "python=3.8" in deps and "pytorch=1.13.1" in deps and "pytorch-cuda=11.7" in deps and "numpy=1.23.4" in deps
    setup = (code / "setup.py").read_text()
    assert 'name="crashdojo"' in setup and 'version="0.1.0"' in setup and "torch==1.13.1" in setup
    runtime = json.loads((code / "configs/paper_runtime.json").read_text())
    assert runtime["revision"] == "paper_runtime_v1"
    assert runtime["generation"] == {"dt": 0.1, "history_frames": 30, "future_frames": 52, "flow_steps": 20, "candidates": 5, "replan_frames": 5}
    assert runtime["request_controls"]["trajectory_solver"] == "lbfgs"
    assert runtime["request_controls"]["last_flow_steps"] == 10 and runtime["request_controls"]["gradient_steps"] == 30
    legacy = json.loads((code / "configs/legacy/metric_contract.json").read_text())
    assert legacy["schema"] == "crashdojo_metric_contract_v1" and legacy["frozen"] is True
    assert "paper_runtime_v1" in (code / "ccdiff/evaluation/paper_contract.py").read_text() or "prepare_paper_request" in (code / "ccdiff/evaluation/paper_contract.py").read_text()
    assert "prepare_paper_request" in (code / "ccdiff/evaluation/paper_contract.py").read_text()
    assert "def install" in (code / "experiments/support/request_loader_compat.py").read_text()
    assert "Persistent request" in (code / "docs/PAPER_IMPLEMENTATION.md").read_text() or "persistent request" in (code / "docs/PAPER_IMPLEMENTATION.md").read_text().lower()
    experiments = json.loads((code / "configs/experiments.json").read_text())
    assert set(experiments) == {"main_nuscenes", "main_nuplan", "baselines_part1", "baselines_part2", "ablation_seed1", "ablation_seeds23"}
    assert all(v["status"] == "source_snapshot" for v in experiments.values())

    env_sub = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
    for module, n_tests in [("tests.test_request_loader_compat", 8), ("tests.test_train_cli", 2)]:
        r = subprocess.run([sys.executable, "-B", "-m", "unittest", module, "-v"], cwd=code, env=env_sub, capture_output=True, text=True)
        assert r.returncode == 0, (module, r.stderr[-1000:])
        assert f"Ran {n_tests} tests" in r.stderr and "OK" in r.stderr, (module, r.stderr[-500:])
    summaries = code / "paper_summaries"
    r1 = subprocess.run([sys.executable, "-B", "analysis/seed_summary_bounds.py"], cwd=summaries, env=env_sub, capture_output=True, text=True)
    assert r1.returncode == 0, r1.stderr
    seed = json.loads(r1.stdout)
    assert seed["n_seeds"] == 3 and len(seed["rows"]) == 8
    assert seed["source"] == "Table 4 rounded mean and sample SD"
    assert "not confidence intervals" in seed["interpretation"]
    r2 = subprocess.run([sys.executable, "-B", "analysis/contact_count_ranges.py"], cwd=summaries, env=env_sub, capture_output=True, text=True)
    assert r2.returncode == 0, r2.stderr
    contact = json.loads(r2.stdout)
    assert len(contact["rows"]) == 20 and contact["source"] == "Per-planner marginal contact counts"
    assert contact["rows"][0]["dataset"] == "nuPlan" and contact["rows"][0]["planner"] == "Diffusion Planner"
    assert contact["rows"][0]["CrashDojo"] == 55 and contact["rows"][0]["SAFE-SIM"] == 60
    assert contact["rows"][0]["both_contact_range"] == [15, 55] and contact["rows"][0]["net_difference"] == -5

    print("OK: CrashDojo paper/HTML/curated GitHub code contract check (CPU only).")
    print("  arXiv 2611.35682v1 (2026-11-26, cs.RO, comments 24 pages/5 figures/12 tables + Project page + Code, no journal ref, HTML 12 numbered tables/5 figures, PDF not downloaded, paper CC BY 4.0; 6 authors Bowen Jing/Haoyun Tang/Ruiyang Hao/Chenchen Ge/Weitao Zhou/Haibao Yu; Tuojing AI/Xi'an Jiaotong/KCL/Southeast University/Beijing Simple AI Technology/HKU; project page crashdojo.github.io)")
    print("  repo HaoyunT/CrashDojo main commit e9dc83b79dd17d941d49208ae84c78db52eece49 (2026-11-22T06:44:21Z; created 2026-11-14; API size 4,127KB; 4 stars/0 forks; root Apache-2.0 mixed with CC BY-NC 4.0 SAFE-SIM/CCFM + NVIDIA TBSIM NC notices; tree 870 entries/754 blobs/9,342,114B raw; curated snapshot 6 root files + code/ 752 files/7,416,086B (684 Python/155,393 lines; 23 YAML/2 YML/21 MD/7 TXT/7 no-ext/3 JSON/3 SH/2 TEX) excluding 2 asset images/1,926,028B; no weights/datasets)")
    print("  method: accident-grounded actor-mechanism request selection + persistent request-guided control of frozen Scene Transformer + flow-matching world model (nuScenes-trained frozen checkpoint SHA256 aef9b308..., 30 history/52 future frames@10Hz, unicycle, 20 flow steps, 5 candidates, L-BFGS last 10 steps, replan 0.5s); 100 nuScenes + 100 nuPlan scenes, 5 planners, 4 generators, 4,000 rollouts seed1; 100-scene dev cohort 5 arms x2 planners x3 seeds=3,000 rollouts; 82% longitudinal/no C5 merge main cohort")
    print("  results (paper, 未实测): Table2 nuPlan learning CrashDojo CR 57.50/Target 34.50/Target-BG 10.50/Body OR 1.11/ADE .750 vs SAFE-SIM 55.50/34.50/20.00/3.97/.791; rule 59.00/9.67/18.67/1.79 vs 54.33/9.67/26.00/5.22; Table3 nuScenes learning 32.50/20.50/12.00/23.68 vs 23.00/11.50/16.00/30.54; Table4 Diffusion Planner Full CR 23.0+-1.0 vs A1 7.7/A2 11.0/A3 17.3/A4 9.0; IDM Full 14.7 vs 12.3/13.3/14.0/4.3; matches/exceeds SAFE-SIM target contact 3/4 dataset-planner groups, cuts Target-BG/Body OR all 4; 48-case VLM screen all reasonable but no human labels/one numeric slip/18 unsupported interpretations")
    print("  CPU checks: 684 Python AST pass; 25 YAML safe_load pass; 3 JSON parse pass; 3 SH bash -n pass; unittest tests.test_request_loader_compat 8 tests OK + tests.test_train_cli 2 tests OK; paper_summaries seed_summary_bounds JSON n_seeds=3/8 rows and contact_count_ranges JSON 20 rows pass; torch missing so test_ablation_alignment/test_paper_runtime_contract and ccdiff/tbsim/trajdata imports not run; no datasets/weights/GPU/CUDA/CARLA; no __pycache__/.pyc")
    print("  caveats: 82% longitudinal/no merge main cohort; nuScenes 42/100 fallback geometry; nuPlan frozen nuScenes generator + target-domain adapter/calibration; external nuScenes/nuPlan/trajdata/planner checkpoints/request manifests not included; CPU-only not validated, needs GPU/CUDA11.7/Python3.8/torch1.13.1/numpy1.23.4; mixed CC BY-NC 4.0 SAFE-SIM/CCFM + NVIDIA NC notices; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5 runtime/LEAD; S7/S5 safety-evaluation watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测")


if __name__ == "__main__":
    main()
