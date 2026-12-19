#!/usr/bin/env python3
"""CPU-only DriveOddsBench paper/HTML v2/project-page/curated GitHub code contract check."""
from __future__ import annotations

import ast
import collections
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import warnings

sys.dont_write_bytecode = True
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/driveoddsbench")
COMMIT = "fa1b50d1518ccb5578bf701655c5141785be2729"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("DriveOddsBench")
    assert d["title"] == "DriveOddsBench: Are Driving Video World Models Aligned with Real-World Odds?"
    assert d["arxiv"] == "2611.29275"
    assert "v2" in d["version"] and "2026-11-22" in d["version"] and "2026-11-28" in d["version"]
    assert "cs.CV" in d["version"] and "cs.AI" in d["version"] and "cs.LG" in d["version"] and "cs.RO" in d["version"]
    assert "22 pages, 16 figures, 8 tables" in d["version"] and "HTML 8 numbered tables/15 figures" in d["version"]
    assert "PDF not downloaded" in d["version"] and "paper CC BY 4.0" in d["version"] and "repo MIT" in d["version"]
    assert len(d["authors"]) == 4
    assert d["authors"] == ["Jiaxi Liu", "Keshu Wu", "Bin Ran", "Xiaopeng Li"]
    aff = " ".join(d["affiliations"])
    assert "Department of Civil and Environmental Engineering" in aff and "University of Wisconsin–Madison" in aff
    assert "corresponding author" in aff
    assert d["project_page"] == "https://hhjj233.github.io/DriveOddsBench-page/"
    assert "CC BY 4.0" in d["license"]["paper"] and "creativecommons.org/licenses/by/4.0/" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "MIT" in lic and "LICENSE 1,083B" in lic and "The DriveOddsBench authors" in lic
    assert "Argoverse 2 Sensor dataset CC BY-NC-SA 4.0" in lic and "torchvision BSD-3-Clause" in lic and "av2 devkit MIT" in lic
    assert "Orbis 2 MIT" in lic and "LTX-2.5 LTX-2.x Community License Agreement" in lic and "Wan2.1-VACE Apache-2.0" in lic
    assert "VaViM code MIT + weights RESEARCH-ONLY RAIL-M" in lic and "Vista Apache-2.0" in lic
    deps = d["license"]["deps"]
    assert "numpy/scipy/pandas/pyarrow/opencv-python/torch/torchvision/av2/shapely/matplotlib" in deps
    assert "COCO Faster R-CNN v2" in deps and "RAFT-large" in deps and "not downloaded" in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No weights are shipped in the repo" in d["weights"]["available"]
    assert "35,200 test futures" in d["weights"]["available"] and "not released" in d["weights"]["available"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/hhjj233/DriveOddsBench" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-11-28T01:47:59Z" in rs and "created 2026-11-22T02:47:58Z" in rs
    assert "pushed 2026-11-28T01:48:01Z" in rs and "API size 19,065KB" in rs and "23 stars/0 forks" in rs
    assert "MIT LICENSE 1,083B" in rs and "6 commits" in rs and "tree 261 entries/237 blobs/11,097,057B raw" in rs
    assert "curated snapshot 6 root files + code/ 232 files/3,342,781B" in rs and "120 Python/31,242 lines" in rs
    assert "21 SH; 20 MD; 19 JSON; 17 TXT; 10 no-ext; 10 .in; 8 .example; 3 YAML; 2 CSV; 2 TOML" in rs
    assert "excluded 5 docs/assets images/gif 7,754,276B" in rs and "motivation.gif 6,169,833B" in rs
    assert "skew_profile.png 258,722B" in rs and "rank_histograms.png 101,947B" in rs
    cc = d["code"]["cpu_check"]
    assert "120 Python AST pass (31,242 lines)" in cc and "19 JSON parse pass" in cc
    assert "3 YAML safe_load pass" in cc and "2 TOML parse pass" in cc and "2 CSV parse pass" in cc and "21 SH bash -n pass" in cc
    assert "0.0455/0.0415/0.0480" in cc and "0.0455/0.0455/0.0590" in cc and "1.0000/1.0000/1.0000" in cc
    assert "torch/av2/weights/AV2 Sensor unavailable" in cc

    assert audit["arxiv"] == "2611.29275v2" and audit["paper_date"] == "2026-11-28" and audit["paper_v1_date"] == "2026-11-22"
    assert audit["paper_tables"] == 8 and audit["paper_figures"] == 16
    assert audit["paper_html_tables"] == 8 and audit["paper_html_figures"] == 15
    assert audit["paper_license"] == "CC BY 4.0" and audit["authors"] == d["authors"]
    assert audit["project_page"] == d["project_page"] and audit["repo_link"] == d["code"]["repo"]
    assert audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert "MIT LICENSE 1,083B" in audit["repo_license"] and "AV2 Sensor CC BY-NC-SA 4.0" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    assert "232 files/3,342,781B" in audit["local_code_check"] and "excluded 5 docs/assets images/gif 7,754,276B" in audit["local_code_check"]
    assert "120 Python/31,242 lines" in audit["local_code_check"] and "torch/av2/weights/AV2 Sensor unavailable" in audit["local_code_check"]
    assert "未实测" in audit["notes"] and "未实测" in source and "未实测" in abstract
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "2611.29275v2" in source and "2611.29275" in abstract
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "MIT (LICENSE 1,083B" in commits and "23 stars/0 forks" in commits
    commit_lines = commits.split("commits (latest first):\n", 1)[1].strip().splitlines()
    assert len(commit_lines) == 6
    assert commit_lines[0].startswith(COMMIT + " 2026-11-28T01:47:59Z")
    assert commit_lines[-1].startswith("5ce7e784dfcfdd698037decaaacc59a0c4287dc0 2026-11-22T02:51:38Z")
    assert "DriveOddsBench: benchmark code, frozen instrument and analyses, generation kits and splits" in commit_lines[-1]

    mr = d["metrics_results"]
    assert "DEV 60 histories from 60 logs, TEST 200 histories from 200 other logs" in mr["dataset"]
    assert "data/dev_families.csv 113 rows (lead 23, lead_stop 22, cutin 19, oncoming 17, ego_inter 32)" in mr["dataset"]
    assert "data/test_families.csv 359 rows (lead 65, lead_stop 65, cutin 59, oncoming 69, ego_inter 101)" in mr["dataset"]
    assert "11 models x K=16 = 35,200 generated futures" in mr["dataset"] and "2/17=11.8%" in mr["dataset"]
    t3 = mr["table3_results"]
    for expected in (
        "Orbis 2 28.0/.76/+0.056/56",
        "Cosmos3-Nano 29.5/.70/-0.008/45",
        "ReWorld-Video 30.2/.79/+0.051/37",
        "Wan2.1-VACE 40.6/.66/+0.177/34",
        "DrivingWorld 42.4/.63/-0.169/18",
        "Cosmos3-Edge 43.8/.67/-0.066/6",
        "Epona 49.5/.57/-0.238/26",
        "LTX-2.5 50.2/.50/-0.039/30",
        "Vista 51.2/.49/+0.120/-17",
        "VaViM 54.5/.36/+0.249/-30",
        "DriveLaW-Video 61.2/.42/+0.072/12",
    ):
        assert expected in t3, expected
    h = mr["h1_h2"]
    assert "None of 11 models aligned" in h and "all underestimate uncertainty" in h
    assert "H2 confirmed for all 11 (Holm p<=2e-5 per paper summary)" in h
    assert "outside-all 28-61% vs 11.8% expected (2.4-5.2x)" in h and "rho 0.36-0.79" in h
    assert "Epona -0.238 and DrivingWorld -0.169 place lead too far ahead" in h
    assert "VaViM +0.249, Wan2.1-VACE +0.177, Vista +0.120 too close" in h
    assert "least-central share 16.9-51.6% vs 5.9% expected (1/17)" in h
    tv = mr["table_validation"]
    assert "normal calibrated rejection 0.0455/0.0415/0.0480" in tv
    assert "Bernoulli randomized ties 0.0455/0.0455/0.0590" in tv and "naive strict 1.0000 all N" in tv
    lim = mr["limitations"]
    assert "median 1.3m for lead gap" in lim and "conclusions apply only to measured scalar quantities" in lim
    assert "non-rejection certifies nothing" in lim and "histories at most 2s long from US cities" in lim
    assert "mean-PIT shifts about 0.10" in lim and "README Release TODO still unchecked" in lim
    assert "per-reading records on Hugging Face" in lim and "35,200 generated test futures" in lim
    assert "CARLA0.9.16/Bench2Drive0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD" in lim
    assert "window-level exchangeability permutation test B=100,000" in d["method"]["pipeline"]
    assert "H1 lead x_4s one-sided Jolliffe-Primo slope" in d["method"]["pipeline"]
    assert "Eleven general/driving video models x K=16 = 35,200 generated futures" in d["method"]["pipeline"]
    assert "H2 (coverage, confirmatory)" in source and "H1 (skew, confirmatory)" in source
    assert "Release TODO" in abstract and "Did not" not in abstract

    ca = d["code_audit"]
    assert "GitHub hhjj233/DriveOddsBench main commit" in ca["repo_check"] and "license MIT" in ca["repo_check"]
    assert "no weights, AV2 videos, generated futures, per-reading records" in ca["repo_check"]
    assert "Snapshot 6 root files" in ca["contents"] and "232 files/3,342,781B" in ca["contents"]
    assert "excluded 5 docs/assets images/gif 7,754,276B" in ca["contents"]
    todo = ca["release_todo"]
    assert "[ ] Released records: one record per reading" in todo and "on Hugging Face" in todo
    assert "[ ] The 35,200 generated test futures" in todo
    assert "[ ] The frozen protocols and their amendments, edited for release" in todo
    assert "[ ] Generation kits without the cluster-specific launchers" in todo
    assert "MIT LICENSE 1,083B" in ca["license_note"] and "AV2 Sensor CC BY-NC-SA 4.0" in ca["license_note"]
    assert "VaViM research-only RAIL-M weights" in ca["license_note"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "Benchmark/audit code only" in comp["blockers"][0] and "AV2 Sensor" in comp["blockers"][0]
    assert "open-loop offline video calibration" in comp["blockers"][1] and "CARLA0.9.16/Bench2Drive0.0.4" in comp["blockers"][1]
    assert "Release TODO still unchecked" in comp["blockers"][2]
    assert "AV2 data CC BY-NC-SA 4.0" in comp["blockers"][3] and "no S5 work-zone" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"]
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    assert len(files) == 232, len(files)
    assert len(py) == 120, len(py)
    assert sum(p.stat().st_size for p in files) == 3342781
    assert sum(len(p.read_text(encoding="utf-8-sig", errors="ignore").splitlines()) for p in py) == 31242
    ext = collections.Counter(p.suffix.lower() for p in files)
    assert ext[".py"] == 120 and ext[".sh"] == 21 and ext[".md"] == 20 and ext[".json"] == 19
    assert ext[".txt"] == 17 and ext[""] == 10 and ext[".in"] == 10 and ext[".example"] == 8
    assert ext[".yaml"] == 3 and ext[".csv"] == 2 and ext[".toml"] == 2
    forbidden = {".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pdf", ".png", ".jpg", ".jpeg", ".gif", ".mp4", ".webp", ".whl", ".pyc"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p), p
    assert not (code / "docs" / "assets").exists()
    for p in py:
        ast.parse(p.read_text(encoding="utf-8-sig"))
    jss = sorted(p for p in files if p.suffix.lower() == ".json")
    assert len(jss) == 19
    for p in jss:
        json.loads(p.read_text())
    ymls = sorted(p for p in files if p.suffix.lower() in {".yaml", ".yml"})
    assert len(ymls) == 3
    for p in ymls:
        yaml.safe_load(p.read_text())
    tomls = sorted(p for p in files if p.suffix.lower() == ".toml")
    assert len(tomls) == 2
    for p in tomls:
        tomllib.loads(p.read_text())
    shs = sorted(p for p in files if p.suffix.lower() == ".sh")
    assert len(shs) == 21
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    for p in shs:
        r = subprocess.run(["bash", "-n", str(p)], capture_output=True, text=True, env=env)
        assert r.returncode == 0, (p, r.stderr)

    dev_h = [x.strip() for x in (code / "data" / "dev_histories.txt").read_text().splitlines() if x.strip()]
    test_h = [x.strip() for x in (code / "data" / "test_histories.txt").read_text().splitlines() if x.strip()]
    assert len(dev_h) == 60 and len(set(dev_h)) == 60
    assert len(test_h) == 200 and len(set(test_h)) == 200
    assert not (set(dev_h) & set(test_h))
    for split, nrows, expected_counts in (
        ("dev", 113, {"lead": 23, "lead_stop": 22, "cutin": 19, "oncoming": 17, "ego_inter": 32}),
        ("test", 359, {"lead": 65, "lead_stop": 65, "cutin": 59, "oncoming": 69, "ego_inter": 101}),
    ):
        with (code / "data" / f"{split}_families.csv").open() as f:
            rows = list(csv.DictReader(f))
        assert len(rows) == nrows, (split, len(rows))
        counts = collections.Counter(r["family"] for r in rows)
        assert counts == expected_counts, (split, counts)
        assert all(r["split"] == split.upper() for r in rows)
    fig1 = json.loads((code / "data" / "figure1_case.json").read_text())
    assert fig1["model"] == "Orbis 2" and "512x288 canvas" in fig1["note"] and "81 frames" in fig1["note"]
    assert fig1["window"] == "9947fb6e-t6.5" and fig1["split"] == "TEST"

    readme = (code / "README.md").read_text()
    assert "# DriveOddsBench: Are Driving Video World Models Aligned with Real-World Odds?" in readme
    assert "Jiaxi Liu · Keshu Wu · Bin Ran · Xiaopeng Li" in readme and "University of Wisconsin–Madison" in readme
    assert "one record per reading (history, model, sample, quantity, horizon, value, validity), on Hugging Face" in readme
    assert "The 35,200 generated test futures" in readme and "The frozen protocols and their amendments, edited for release" in readme
    assert "Generation kits without the cluster-specific launchers" in readme
    assert readme.count("- [ ] ") == 4 and readme.count("- [x] ") == 6
    for m in ("Orbis 2", "Cosmos3-Nano", "Cosmos3-Edge", "LTX-2.5", "Wan2.1-VACE", "Epona", "DrivingWorld", "ReWorld-Video", "DriveLaW-Video", "VaViM", "Vista"):
        assert m in readme, m
    assert "| Orbis 2 | driving | 28.0 | 0.76 | +0.056 | 56 |" in readme
    assert "| DriveLaW-Video | driving | 61.2 | 0.42 | +0.072 | 12 |" in readme
    assert "35,200 generated futures" in readme and "11.8" in readme and "Release TODO" in readme
    lic_txt = (code / "LICENSE").read_text()
    assert "MIT License" in lic_txt and "Copyright (c) 2026 The DriveOddsBench authors" in lic_txt
    third = (code / "THIRD_PARTY_NOTICES.md").read_text()
    assert "Argoverse 2 Sensor dataset" in third and "CC BY-NC-SA 4.0" in third
    assert "torchvision" in third and "BSD-3-Clause" in third and "av2 devkit" in third and "MIT" in third
    assert "Orbis 2" in third and "LTX-2.x Community License Agreement" in third and "VaViM" in third and "MIT (code)" in third
    frozen = (code / "FROZEN_MANIFEST.md").read_text()
    assert sum(1 for line in frozen.splitlines() if line.startswith("| `")) == 19
    for sha in ("8b8aff62b2bb58aed47ebf5a39b7cf1154f09ac4f13ecd8e090f25c06faf6ca3",
                "064180cdd357b0f3a21e533edb23de9d18a4777f1e0361ea13a271461be3f21d",
                "a250a407dbc21881671540588ea7d3f19b4f40a0f16836542e91b81a1c50c2ac",
                "c59f30fd39821fd40459c93c239e26ac94be142eae375a5a84cd9a1ad07bdddd",
                "ea9bc6d3f03a0392269d03596821de3af48c9352010337ac301fa34c79ae4d84"):
        assert sha in frozen, sha
    assert "three files marked *paths*" in frozen and "differ only in the lines that held absolute paths" in frozen
    codemap = (code / "CODEMAP.md").read_text()
    assert "Not yet released" in codemap and "per-reading records" in codemap and "generated futures" in codemap
    assert "frozen protocols" in codemap and "Not in this repository" in codemap
    impl = (code / "IMPLEMENTATION.md").read_text()
    for token in ("## 2. Histories and scenario families", "512 × 288 canvas", "DEV: 60 histories from 60 logs",
                  "TEST: 200 histories from 200 other logs", "**H1 (skew).**", "**H2 (coverage).**", "B = 100,000",
                  "least central of the 17 with probability 1/17 = 5.9 %"):
        assert token in impl, token
    cfg = json.loads((code / "instrument_config" / "config-v2.json").read_text())
    assert cfg["version"].startswith("bench-v1 instrument v2")
    assert cfg["pixel_scale_canvas_per_pilot_px"] == 2.1815 and cfg["ground_below_ego_m"] == 0.33 and cfg["dv"] == 0.0
    assert sorted(cfg["trackers"]) == ["v3", "v5", "v8"] and cfg["history"]["frames"] == 20
    assert cfg["common"]["edge_x"] == [4.0, 508.0] and cfg["common"]["edge_bottom"] == 284.0
    assert cfg["family_overrides"] == {}
    rules = json.loads((code / "instrument_config" / "scorability-rules.json").read_text())
    assert rules["family_not_reliable"] == ["ped", "crossing", "rider"]
    assert rules["history_not_reliable"] == ["oncoming", "rider"]
    assert rules["labels"]["lead|x_4s"]["kind"] == "primary" and rules["labels"]["lead|x_4s"]["reliable"] is True
    assert rules["labels"]["ped|absy_2s"]["reliable"] is False
    assert rules["ego"]["gate_passed"] is True

    analyze = (code / "scripts" / "analyze_bench_v1.py").read_text()
    assert "H1 (confirmatory): lead x_4s" in analyze and "H2 (confirmatory): window-level exchangeability permutation test, B = 100,000" in analyze
    assert "SCORED = ['lead', 'lead_stop', 'cutin', 'oncoming', 'ego_inter']" in analyze
    assert "DESCRIPTIVE = ['ped', 'startup', 'crossing', 'rider']" in analyze
    spread = (code / "scripts" / "spread_ratio.py").read_text()
    assert "spread ratio = E|X - X'| / E|X - Y|" in spread and "oracle" not in spread.lower()
    assert len(list((code / "scripts" / "trajectory-calibration-v1").glob("PLAN*.md"))) == 2
    assert "least central" in (code / "scripts" / "trajectory-calibration-v1" / "PLAN.md").read_text()
    derive = (code / "scripts" / "derive_bench_quantities.py").read_text()
    assert "headway" in derive.lower() or "pet" in derive.lower()
    pins = sorted((code / "generation").glob("*/*_pins.json"))
    assert len(pins) == 9
    pins_by_name = {p.name: json.loads(p.read_text()) for p in pins}
    assert pins_by_name["orbis2_pins.json"]["code"]["commit"] == "f8a0d6898689a20df10e9f71bcc0fa2abfdb7a8c"
    assert pins_by_name["orbis2_pins.json"]["code"]["license"] == "MIT"
    assert pins_by_name["vavim_pins.json"]["weights"]["license_name"].startswith("VideoActionModel RESEARCH-ONLY RAIL-M")
    assert pins_by_name["ltx25_pins.json"]["weights"]["license"] == "ltx-2.x-community-license-agreement"
    assert pins_by_name["vace_pins.json"]["code"]["license"].startswith("Apache-2.0")
    assert pins_by_name["vista_pins.json"]["code"]["commit"] == "cc9821b4253ca7987c32757613d2fc2448fa9f5d"
    assert pins_by_name["drivingworld_pins.json"]["code"]["commit"] == "faceb9861582c2ecad0d82c1f97699a1a314cb62"
    assert pins_by_name["epona_pins.json"]["code"]["commit"] == "69b24c55f5ab8b3ffde8fa55e9f833bfe64d2c68"
    assert pins_by_name["reworld_pins.json"]["code"]["commit"] == "7dfacf354ac13c41ab5f3f3059beb1b02b1b1d59"
    assert pins_by_name["drivelaw_pins.json"]["code"]["commit"] == "243e0e41148bdb1ae39ce1adf17d026e7cbd4348"

    # Pure-Python scalar rank-test validation runs in an isolated temp tree; snapshot untouched.
    validate = (code / "scripts" / "validate_rank_test.py").read_text()
    assert "default=20261110" in validate and "default=2000" in validate and "default=50000" in validate
    assert "k,alpha=16,0.05" in validate and "ROOT = Path(__file__).resolve().parents[1]" in validate
    with tempfile.TemporaryDirectory(prefix="dob_val_") as td:
        tmp = Path(td)
        (tmp / "scripts").mkdir()
        (tmp / "data").mkdir()
        (tmp / "tables").mkdir()
        shutil.copyfile(code / "scripts" / "validate_rank_test.py", tmp / "scripts" / "validate_rank_test.py")
        r = subprocess.run([sys.executable, "-B", str(tmp / "scripts" / "validate_rank_test.py")],
                           cwd=tmp, capture_output=True, text=True, env=env, timeout=120)
        assert r.returncode == 0, r.stderr
        out_lines = r.stdout.splitlines()
        for expected in (
            "normal_calibrated 64 0.0455 [0.0372,0.0555]",
            "normal_calibrated 256 0.0415 [0.0336,0.0512]",
            "normal_calibrated 1024 0.0480 [0.0395,0.0583]",
            "bernoulli_randomized 64 0.0455 [0.0372,0.0555]",
            "bernoulli_randomized 256 0.0455 [0.0372,0.0555]",
            "bernoulli_randomized 1024 0.0590 [0.0495,0.0702]",
            "bernoulli_naive_strict 64 1.0000 [0.9981,1.0000]",
            "bernoulli_naive_strict 256 1.0000 [0.9981,1.0000]",
            "bernoulli_naive_strict 1024 1.0000 [0.9981,1.0000]",
        ):
            assert expected in out_lines, expected
        assert "Completed n=64" in out_lines and "Completed n=256" in out_lines and "Completed n=1024" in out_lines
        val = json.loads((tmp / "data" / "statistical_validation.json").read_text())
        assert val["settings"]["kind"] == "controlled_scalar_simulation_not_driving_experiment"
        assert val["settings"]["seed"] == 20261110 and val["settings"]["K"] == 16
        assert val["settings"]["replicates"] == 2000 and val["settings"]["null_draws"] == 50000
        assert val["settings"]["alpha"] == 0.05 and val["settings"]["evaluation_cases"] == [64, 256, 1024]
        assert len(val["results"]) == 18 and len(val["null_banks"]) == 3
        assert (tmp / "data" / "statistical_validation.csv").is_file()
        assert "\\label{tab:statistical_validation}" in (tmp / "tables" / "statistical_validation.tex").read_text()
        assert not list(tmp.rglob("__pycache__")) and not list(tmp.rglob("*.pyc"))

    lines = [
        "OK: DriveOddsBench paper/HTML v2/project-page/curated GitHub code contract check (CPU only).",
        "  arXiv 2611.29275v2 (v1 2026-11-22 / v2 2026-11-28, cs.CV+cs.AI/cs.LG/cs.RO, comments 22 pages/16 figures/8 tables + Project page + Code, no journal ref, HTML 8 numbered tables/15 figures, PDF not downloaded, paper CC BY 4.0; 4 authors Jiaxi Liu/Keshu Wu/Bin Ran/Xiaopeng Li; Department of Civil and Environmental Engineering, University of Wisconsin–Madison; corresponding Xiaopeng Li)",
        "  repo hhjj233/DriveOddsBench main commit fa1b50d1518ccb5578bf701655c5141785be2729 (2026-11-28T01:47:59Z; created 2026-11-22T02:47:58Z; pushed 2026-11-28T01:48:01Z; API size 19,065KB; 23 stars/0 forks; MIT LICENSE 1,083B; 6 commits; tree 261 entries/237 blobs/11,097,057B raw; curated snapshot 6 root files + code/ 232 files/3,342,781B (120 Python/31,242 lines; 21 SH; 20 MD; 19 JSON; 17 TXT; 10 no-ext; 10 .in; 8 .example; 3 YAML; 2 CSV; 2 TOML) excluding 5 docs/assets images/gif 7,754,276B; no weights/data/PDF downloaded; README Release TODO unchecked for per-reading records on HF, 35,200 generated test futures, frozen protocols/amendments, cluster-free kits)",
        "  method: pre-registered rank test without probability labels (real outcome rank among K=16 generated futures Uniform{0..16} under alignment); Argoverse 2 Sensor 2s history + 6s real future @10Hz 512x288 canvas; DEV 60 histories/60 logs, TEST 200 histories/200 logs; five scored families (Lead 65/Brake-stop 65/Cut-in 59/Oncoming 69/Ego 101; overlaps) + four descriptive; frozen instrument (Faster R-CNN v2 + 3 trackers median ensemble, ground-contact geometry ground_below_ego_m .33/dv 0, RAFT band VO, pixel_scale 2.1815; DEV reliability labels); 11 models x K=16 = 35,200 futures (Orbis 2, Cosmos3-Nano, Cosmos3-Edge, LTX-2.5, Wan2.1-VACE, Epona, DrivingWorld, ReWorld-Video, DriveLaW-Video, VaViM, Vista), 9 generation kits + Cosmos3 specs/runners, real future via model autoencoder; H2 permutation B=100,000 over lead/lead_stop/cutin/oncoming/ego_inter, H1 lead x_4s JP slope Holm + bootstrap CI, secondary BH q=.10, whole-trajectory band depth, scalar validation N=64/256/1024 2,000 reps/50,000 nulls",
        "  results (README/Table 3, paper HTML v2, 未实测): outside-all%/rho/skew/CRPS skill: Orbis 2 28.0/.76/+0.056/56; Cosmos3-Nano 29.5/.70/-0.008/45; ReWorld-Video 30.2/.79/+0.051/37; Wan2.1-VACE 40.6/.66/+0.177/34; DrivingWorld 42.4/.63/-0.169/18; Cosmos3-Edge 43.8/.67/-0.066/6; Epona 49.5/.57/-0.238/26; LTX-2.5 50.2/.50/-0.039/30; Vista 51.2/.49/+0.120/-17; VaViM 54.5/.36/+0.249/-30; DriveLaW-Video 61.2/.42/+0.072/12; none aligned, all underestimate uncertainty, H2 all 11 (Holm p<=2e-5), outside 28-61% (2.4-5.2x 11.8%), rho 0.36-0.79 CI<1, five skewed, whole-trajectory least-central 16.9-51.6% vs 5.9%, nine beat climatology; scalar validation CPU normal calibrated 0.0455/0.0415/0.0480, Bernoulli randomized 0.0455/0.0455/0.0590, naive strict 1.0",
        "  CPU checks: 120 Python AST pass (31,242 lines), 19 JSON parse pass, 3 YAML safe_load pass, 2 TOML parse pass, 2 CSV parse pass, 21 SH bash -n pass; pure-Python scripts/validate_rank_test.py in isolated temp pass (~2s, CPU fixed seed 20261110 K=16 2,000 reps 50,000 null draws alpha=.05); static README/Release TODO/FROZEN_MANIFEST/CODEMAP/IMPLEMENTATION/instrument_config/scorability/data/pins/analysis headers checks; torch/av2/weights/AV2 Sensor unavailable so model/inference/instrument/scoring not run; no GPU/CUDA/CARLA; no __pycache__/.pyc",
        "  caveats: instrument median 1.3m lead-gap error; scalar readouts only, non-rejection certifies nothing; histories <=2s US cities/AV2 domain; ~0.10 mean-PIT shift detectability; README Release TODO unchecked (per-reading records HF, 35,200 generated futures, frozen protocols/amendments, cluster-free kits); AV2 CC BY-NC-SA 4.0 and 11 model code/weights/licenses (incl. research-only/Open RAIL-M) external/not downloaded; no CARLA0.9.16/B2D0.0.4/fixed-rig6V/LiDAR/radar/S5 runtime/LEAD; S7/S5 video world-model rank-calibration/uncertainty evaluation methodology watchlist; not deployable policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测",
    ]
    expected_out = "\n".join(lines) + "\n"
    print("\n".join(lines))
    assert cpu_out == expected_out, "cpu_check_output.txt must exactly match captured test stdout"


if __name__ == "__main__":
    main()
