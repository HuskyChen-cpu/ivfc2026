#!/usr/bin/env python3
"""CPU-only ExtremeDrive paper/HTML v1/project-page/curated GitHub snapshot contract check."""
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

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/extremedrive")
COMMIT = "a564bab677cb384b99dde60b7f2a24d2b428f014"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("ExtremeDrive")
    assert d["title"] == "ExtremeDrive: A Real-World Dataset and Benchmark for Critical Driving"
    assert d["arxiv"] == "2611.20574"
    assert "v1" in d["version"] and "2026-11-16" in d["version"] and "cs.RO" in d["version"] and "eess.SY" in d["version"]
    assert "no comments/journal ref" in d["version"] and "HTML 5 figures/5 tables" in d["version"]
    assert "PDF not downloaded" in d["version"] and "CC BY-NC-ND 4.0" in d["version"]
    assert "CC BY-NC 4.0" in d["version"] and "no public redistribution license" in d["version"]
    assert len(d["authors"]) == 10 and d["authors"][0] == "Xinhan Li" and d["authors"][-1] == "Tao Liu"
    aff = " ".join(d["affiliations"])
    assert "Tsinghua University" in aff and "Xibu Zhiche" in aff and "contributed equally" in aff
    assert d["project_page"].startswith("https://sean-shiyuez.github.io/extreme-driving-dataset-web/") and "HTTP 200" in d["project_page"]
    assert "CC BY-NC-ND 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "LICENSE 986B" in lic and "CC BY-NC 4.0" in lic and "NO public redistribution license" in lic
    assert "NAVSIM_LICENSE 11,346B" in lic and "NUPLAN_LICENSE 549B" in lic and "Other/NOASSERTION" in lic
    deps = d["license"]["deps"]
    assert "extremedrive-toolkit v0.5.2" in deps and "shapely>=2,<3" in deps and "pyquaternion>=0.9.9" in deps
    assert "missing shapely/pyquaternion/huggingface_hub" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No trained neural-network weights/checkpoints in repo" in d["weights"]["available"]
    assert "10.57967/hf/8637" in d["weights"]["available"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/XinhanLi21/ExtremeDrive" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-11-17T05:44:27Z" in rs and "created 2026-11-07T14:22:04Z" in rs
    assert "API 98,336KB" in rs and "2 stars/0 forks" in rs and "42 commits" in rs and "0 tags" in rs and "0 releases" in rs
    assert "tree 5363 entries/5325 blobs/118,678,401B raw" in rs
    assert "6 root files + code/ 108 files/336,756B" in rs and "68 Python/3,771 lines" in rs
    assert "excluded 5,217 blobs/118,341,645B" in rs and "assets/ 5,212 blobs/115,259,229B" in rs and "docs/media/ 5 files/3,082,416B" in rs
    cc = d["code"]["cpu_check"]
    assert "68 Python AST (3,771 lines) pass" in cc and "3 YAML safe_load pass" in cc and "3 shell scripts bash -n pass" in cc
    assert "tests.test_agent_api 2 tests OK" in cc and "8 import errors all ModuleNotFoundError shapely" in cc
    assert "no GPU/CUDA/CARLA" in cc

    assert audit["arxiv"] == "2611.20574v1" and audit["paper_date"] == "2026-11-16"
    assert audit["paper_tables"] == 5 and audit["paper_figures"] == 5
    assert audit["paper_license"] == "CC BY-NC-ND 4.0"
    assert audit["authors"] == d["authors"] and audit["project_page"].startswith("https://sean-shiyuez.github.io/extreme-driving-dataset-web/")
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert "Other/NOASSERTION" in audit["repo_license"] and "no public redistribution license" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "108 files/336,756B" in lc and "68 Python/3,771 lines" in lc and "2 OK" in lc
    assert "9 OK/8 import errors shapely missing" in lc and "no weights/data/PDF" in lc
    assert "2611.20574v1" in source and "2611.20574" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "2026-11-17T05:44:27Z" in commits and "42 total" in commits

    pipe = d["method"]["pipeline"]
    assert "589 driving scenes" in pipe and "420 km" in pipe and "Changan Deepal SL03" in pipe
    assert "1280x720" in pipe and "640x480" in pipe and "120 deg" in pipe and "CAN FD" in pipe
    assert "72.0%" in pipe and "28.0%" in pipe and "9.97 vs routine 1.25" in pipe
    assert "mu=0.30 snow/0.60 wet/0.85 dry" in pipe and "7DOF" in pipe and "S+=100*N*R*(5P+5T+2aC)/(10+2a)" in pipe
    assert "E=N*R*T0.5" in pipe

    mr = d["metrics_results"]
    assert "589 driving scenes" in mr["dataset"] and "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in mr["dataset"]
    assert "ExtremeDrive (420 km/589 scenes" in mr["table1_dataset_comparison"]
    assert "2178 kg" in mr["table2_vehicle_params"] and "1.526 m" in mr["table2_vehicle_params"]
    t3 = mr["table3_planner_comparison"]
    assert "HyperDiffusion (V) 1.17/2.79, 80.57, 2.53, 85.85, 88.88, 92.82, 99.82, 61.70" in t3
    assert "TransFuser (V+L) 1.09/2.71, 74.26, 3.46, 77.95, 88.57, 92.60, 99.93, 56.03" in t3
    t4 = mr["table4_vehicle_model_replay"]
    assert "dry kinematic bicycle 0.697/0.378/0.081 vs calibrated 7DOF 0.688/0.373/0.055" in t4
    assert "wet kinematic 0.717/0.428/0.058 vs 7DOF 0.698/0.415/0.045" in t4
    assert "32.2% dry / 22.7% wet" in t4
    t5 = mr["table5_critical_data_value"]
    assert "MLP routine-only 4.11±0.03/8.06±0.15, ES 42.35±0.26 -> mixed 3.16±0.11/6.06±0.32, ES 59.10±0.54" in t5
    assert "TransFuser routine 3.28±0.09/8.28±0.20, ES 47.43±0.20 -> mixed 2.31±0.16/5.53±0.51, ES 57.45±2.33" in t5
    assert "DiffusionDrive routine 3.53±0.11/8.72±0.22, ES 46.35±1.55 -> mixed 2.36±0.03/5.58±0.04, ES 57.05±0.71" in t5
    assert "29.5% (TransFuser) / 33.0% (DiffusionDrive)" in t5 and "[-3.07,-0.24]m" in t5
    lim = mr["limitations"]
    assert "dataset size limited (589 scenes" in lim and "nonreactive recorded surrounding traffic" in lim
    assert "lack public redistribution license" in lim and "closed-loop CARLA0.9.16/B2D0.0.4" in lim

    ca = d["code_audit"]
    assert "GitHub XinhanLi21/ExtremeDrive" in ca["repo_check"] and COMMIT in ca["repo_check"]
    assert "API 98,336KB" in ca["repo_check"] and "42 commits" in ca["repo_check"] and "0 releases" in ca["repo_check"]
    assert "tree 5363 entries/5325 blobs/118,678,401B raw" in ca["repo_check"]
    assert "Snapshot code/ 108 files/336,756B" in ca["contents"]
    assert "extremebench/" in ca["contents"] and "licenses/NOTICE/manifest" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "68 Python AST (3,771 lines) pass" in tr and "3 YAML safe_load pass" in tr and "3 shell scripts bash -n pass" in tr
    assert "tests.test_agent_api 2 tests OK" in tr and "9 OK, 8 import errors all ModuleNotFoundError shapely" in tr
    assert "no __pycache__/.pyc" in tr
    ln = ca["license_note"]
    assert "CC BY-NC-ND 4.0" in ln and "CC BY-NC 4.0" in ln and "no public redistribution license" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Dataset/annotations/weights not downloaded" in comp["blockers"][0]
    assert "Changan Deepal SL03" in comp["blockers"][1] and "not S7 fixed-rig 6V" in comp["blockers"][1]
    assert "single 4s plan" in comp["blockers"][2] and "nonreactive recorded traffic" in comp["blockers"][2]
    assert "no public redistribution license yet" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    yml = sorted(p for p in files if p.suffix in (".yaml", ".yml"))
    sh = sorted(p for p in files if p.suffix == ".sh")
    assert len(files) == 108 and len(py) == 68 and len(yml) == 3 and len(sh) == 3
    assert sum(p.stat().st_size for p in files) == 336756
    assert sum(len(p.read_text(encoding="utf-8", errors="ignore").splitlines()) for p in py) == 3771
    ext = collections.Counter(p.suffix.lower() if p.suffix else p.name for p in files)
    assert ext[".py"] == 68 and ext[".md"] == 21 and ext[".yml"] == 3 and ext[".json"] == 3 and ext[".sh"] == 3
    assert ext[".toml"] == 1 and ext[".in"] == 1 and ext["LICENSE"] == 1 and ext[".gitignore"] == 1 and ext[".gitattributes"] == 1
    assert ext[".ipynb"] == 1 and ext[".jsonl"] == 1 and ext["NAVSIM_LICENSE"] == 1 and ext["NUPLAN_LICENSE"] == 1 and ext[".txt"] == 1
    forbidden = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf", ".mp4", ".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pkl", ".pickle", ".whl", ".pyc", ".bin", ".zip", ".bag", ".xz", ".gz"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p) and ".git" not in p.parts, p
    assert not (code / "assets").exists()
    assert not (code / "docs" / "media").exists()
    for p in py:
        ast.parse(p.read_text(encoding="utf-8", errors="ignore"))
    for p in yml:
        yaml.safe_load(p.read_text(encoding="utf-8", errors="ignore"))
    for p in sh:
        r = subprocess.run(["bash", "-n", str(p)], capture_output=True, text=True)
        assert r.returncode == 0, (p, r.stderr)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, "-m", "unittest", "tests.test_agent_api", "-v"], cwd=code, env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr + r.stdout
    combined = r.stdout + r.stderr
    assert "Ran 2 tests" in combined and "OK" in combined
    assert not list(code.rglob("__pycache__"))

    readme = (code / "README.md").read_text()
    assert "ExtremeDrive" in readme and "CC BY-NC 4.0" in readme and "Stary108/Extreme_Driving_Conditions_Dataset" in readme
    assert "extremebench" in readme and "data access" in readme.lower()
    lic_txt = (code / "LICENSE").read_text()
    assert "CC BY-NC 4.0" in lic_txt and "No public redistribution license has yet been assigned" in lic_txt
    pyproj = (code / "pyproject.toml").read_text()
    assert "extremedrive-toolkit" in pyproj and "shapely>=2,<3" in pyproj and "pyquaternion>=0.9.9" in pyproj
    protocol = (code / "docs" / "PROTOCOL.md").read_text()
    assert "0.30" in protocol and "0.60" in protocol and "0.85" in protocol and "T_0.5" in protocol and "seven-degree-of-freedom" in protocol
    assert (code / "extremebench" / "_vendor" / "NAVSIM_LICENSE").is_file()
    assert (code / "extremebench" / "_vendor" / "NUPLAN_LICENSE").is_file()
    assert (code / "tests" / "test_agent_api.py").is_file()
    assert len(list((code / "tests").glob("test_*.py"))) == 11
    smoke = (code / "examples" / "smoke_predictions.jsonl").read_text().splitlines()
    assert len(smoke) == 3
    assert "smoke_predictions.jsonl" in (code / "scripts" / "evaluation" / "run_smoke.sh").read_text() and "--subset" in (code / "scripts" / "evaluation" / "run_smoke.sh").read_text()

    lines = [
        "OK: ExtremeDrive paper/HTML v1/project-page/curated GitHub snapshot contract check (CPU only).",
        "  arXiv 2611.20574v1 (2026-11-16, cs.RO+eess.SY, no comments/journal ref, HTML 5 figures/5 tables, PDF not downloaded, paper CC BY-NC-ND 4.0; 10 authors Xinhan Li/Yuhong Jiang/Shiyue Zhao/Junzhi Zhang/Chengkun He/Ruihai Ma/Shijie Zhao/Wenxuan Cheng/Jinbo Lv/Tao Liu, Tsinghua University/Xibu Zhiche; project page https://sean-shiyuez.github.io/extreme-driving-dataset-web/ HTTP 200)",
        "  repo XinhanLi21/ExtremeDrive main commit a564bab677cb384b99dde60b7f2a24d2b428f014 (2026-11-17T05:44:27Z; created 2026-11-07T14:22:04Z; API 98,336KB; 2 stars/0 forks; license Other/NOASSERTION; 42 commits; 0 tags; 0 releases; tree 5363 entries/5325 blobs/118,678,401B raw; snapshot 6 root + code/ 108 files/336,756B (68 Python/3,771 lines; 21 MD; 3 YML; 3 JSON; 3 SH; TOML; .in; LICENSE; .gitignore; .gitattributes; .ipynb; .jsonl; NAVSIM_LICENSE; NUPLAN_LICENSE; NOTICE.txt); excluded assets/ 5,212 blobs/115,259,229B + docs/media/ 5 files/3,082,416B)",
        "  dataset: 589 real-world scenes from ~20h/420km in Chongqing+Mohe; Changan Deepal SL03 with stereo 1280x720 + five 640x480 cameras + 120 deg LiDAR + RTK GNSS/IMU + CAN FD at 4Hz; critical scenes evasive 72%/braking 28%; P90 decel 9.97 vs 1.25 m/s^2; anchor+4s clips at 0.25s; source-scene-disjoint splits; maps/tracks/CoC annotations; HF dataset CC BY-NC 4.0 DOI 10.57967/hf/8637 gated not downloaded; CAN zip separate not downloaded",
        "  benchmark: 8 poses at 0.5s over 4s; shared LQR tracker + calibrated 7DOF vehicle model at 1kHz, friction mu=.30 snow/.60 wet/.85 dry; nonreactive recorded traffic; collision/road(0cm marking,0.15m surface)/TTC 1s/progress/comfort composite S+ and critical success E=N*R*T0.5; results (paper HTML v1, 未实测): HyperDiffusion 1.17/2.79 ADE/FDE, S+ 80.57, Coll 2.53, Road 85.85, ES 61.70; TransFuser 1.09/2.71, S+ 74.26, ES 56.03; SimLingo 1.47/3.44, S+ 77.58, ES 51.77; Latent TransFuser 1.18/2.91, ES 58.16; DiffusionDrive 1.28/3.33, ES 57.45; critical-data equal-size ablations: TransFuser ADE 3.28->2.31, ES 47.43->57.45; DiffusionDrive 3.53->2.36, ES 46.35->57.05; MLP 4.11->3.16, ES 42.35->59.10; 7DOF replay RMSE dry .688/.373/.055 vs kinematic .697/.378/.081, wet .698/.415/.045 vs .717/.428/.058",
        "  CPU checks: 68 Python AST (3,771 lines), 3 YAML safe_load, 3 shell bash -n pass; snapshot tests.test_agent_api 2 tests OK; full clone unittest discover 17 tests: 9 OK, 8 import errors missing shapely; missing shapely/pyquaternion/huggingface_hub and assets data excluded, smoke/evaluation not run; no GPU/CUDA/CARLA; no __pycache__/.pyc",
        "  caveats: 589 scenes limited, single 4s plan/nonreactive recorded traffic, VLM-assisted labels, no sequential replanning/reactive traffic; repo project-specific code/annotation assets no public redistribution license assigned yet; dataset HF CC BY-NC 4.0 gated; paper CC BY-NC-ND 4.0; not fixed-rig 6V+5 radar/LiDAR; no CARLA0.9.16/B2D0.0.4/S5/LEAD; S7/S5 critical/adverse-condition dataset/execution benchmark watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测",
    ]
    expected_out = "\n".join(lines) + "\n"
    print("\n".join(lines))
    assert cpu_out == expected_out, "cpu_check_output.txt must exactly match captured test stdout"


if __name__ == "__main__":
    main()
