#!/usr/bin/env python3
"""CPU-only Tail2Drive paper/HTML v1/project-page/curated GitHub benchmark snapshot contract check."""
from __future__ import annotations

import ast
import collections
import hashlib
import json
import os
import subprocess
import sys
import warnings
import xml.etree.ElementTree as ET

sys.dont_write_bytecode = True
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/tail2drive")
COMMIT = "18f9a2fa4d93c8ffab31450279c33e4a12141ca2"


def main() -> None:
    warnings.filterwarnings("ignore", category=SyntaxWarning)
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()
    cpu_out = (REPO / "cpu_check_output.txt").read_text()

    assert d["model"].startswith("Tail2Drive (collaborative closed-loop CARLA 1.0 long-tail driving benchmark")
    assert d["title"] == "Tail2Drive: A Collaborative Benchmark for Long-Tail Driving"
    assert d["arxiv"] == "2612.29206"
    ver = d["version"]
    assert "v1" in ver and "2026-12-17" in ver and "cs.CV" in ver and "cs.RO" in ver
    assert "Project page: this https URL" in ver and "no journal ref" in ver
    assert "HTML 7 tables/4 figures" in ver and "PDF not downloaded" in ver
    assert "CC BY-NC-ND 4.0" in ver and "Apache-2.0" in ver
    assert len(d["authors"]) == 8 and d["authors"][0] == "Éloi Zablocki" and d["authors"][-1] == "Matthieu Cord"
    aff = " ".join(d["affiliations"])
    assert "valeo.ai" in aff and "APTIKAL" in aff and "Université Grenoble Alpes" in aff
    assert "Sorbonne Université" in aff and "CNRS" in aff and "ISIR" in aff and "core contributors" in aff
    assert d["project_page"].startswith("https://valeoai.github.io/tail2drive/") and "HTTP 200" in d["project_page"]
    assert "CC BY-NC-ND 4.0" in d["license"]["paper"]
    lic = d["license"]["repo"]
    assert "Apache-2.0 LICENSE 11,358B" in lic and "carla-content-packs.tar.gz" in lic
    assert "not downloaded" in lic and "TF++/TFv6/BridgeDrive/SimLingo/BLUE/MCL-VLA" in lic
    deps = d["license"]["deps"]
    assert "carlasim/carla:1.0" in deps and "torch 2.2.0" in deps and "shapely 1.8.5.post1" in deps
    assert "NVIDIA GPU/Docker" in deps and "failures" not in deps
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "No trained policy weights/checkpoints in repo" in d["weights"]["available"]
    assert "external content packs carla-content-packs.tar.gz" in d["weights"]["available"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/valeoai/tail2drive" and d["code"]["commit"] == COMMIT
    rs = d["code"]["release_scope"]
    assert COMMIT in rs and "2026-12-17T17:42:34Z" in rs and "created 2026-12-15T11:57:46Z" in rs
    assert "pushed 2026-12-17T17:42:38Z" in rs and "API size 138,694KB" in rs and "3 stars/0 forks" in rs
    assert "Apache-2.0" in rs and "3 commits" in rs and "release v1.0.0" in rs and "2026-12-17T13:53:43Z" in rs
    assert "tree 635 entries/599 blobs/146,391,815B raw" in rs
    assert "6 root files + code/ 274 files/2,777,205B" in rs and "98 Python/33,625 lines" in rs
    assert "excluded 325 blobs/143,614,610B" in rs and "website/ 320 blobs/135,887,563B" in rs
    assert "docs/img/ 3 files/5,574,987B" in rs and "expert/*.npy speed limits 2 files/2,152,060B" in rs
    assert "75 routes/route SHA-256 75/75 verified" in rs
    assert "16 town labels (4 *_Opt)" in rs and "category counts 14/3/9/7/5/8/8/10/5/6" in rs
    assert "paper Table 3 13/4/9/7/5/7/8/11/5/6" in rs
    cc = d["code"]["cpu_check"]
    assert "98 Python AST (33,625 lines) pass" in cc and "77 YAML safe_load pass" in cc
    assert "75 XML routes ElementTree parse pass" in cc and "6 JSON parse pass" in cc
    assert "1 shell script bash -n pass" in cc and "manifest 75 route SHA-256 75/75 match" in cc
    assert "no unit test suite" in cc and "gates/compile/run benchmark not executed" in cc and "no GPU/CUDA/CARLA" in cc

    assert audit["arxiv"] == "2612.29206v1" and audit["paper_date"] == "2026-12-17"
    assert audit["paper_tables"] == 7 and audit["paper_figures"] == 4
    assert audit["paper_html_tables"] == 7 and audit["paper_html_figures"] == 4
    assert audit["paper_license"] == "CC BY-NC-ND 4.0"
    assert audit["authors"] == d["authors"] and audit["project_page"].startswith("https://valeoai.github.io/tail2drive/")
    assert audit["repo_link"] == d["code"]["repo"] and audit["repo_verified"] is True and audit["commit"] == COMMIT
    assert "Apache-2.0 LICENSE 11,358B" in audit["repo_license"] and "carla-content-packs.tar.gz" in audit["repo_license"]
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert audit["dataset_verified"] is False and audit["dataset_downloaded"] is False
    lc = audit["local_code_check"]
    assert "274 files/2,777,205B" in lc and "98 Python/33,625 lines" in lc and "75/75 route SHA-256" in lc
    assert "14/3/9/7/5/8/8/10/5/6" in lc and "13/4/9/7/5/7/8/11/5/6" in lc and "no caches" in lc
    assert "2612.29206v1" in source and "2612.29206" in abstract
    assert "未实测" in source and "未实测" in abstract and "未实测" in audit["notes"]
    assert d["unmeasured"] == "未实测" and any("未实测" in n for n in d["notes"])
    assert "does not change" in source.lower() and "does not change" in abstract.lower()
    assert COMMIT in commits and "2026-12-17T17:42:34Z" in commits and "3 total" in commits

    pipe = d["method"]["pipeline"]
    assert "CARLA 1.0" in pipe and "AdditionalMaps 1.0" in pipe and "75 routes" in pipe
    assert "Rare road users 13" in pipe and "Signals, closures and damaged roads 11" in pipe
    assert "12 towns" in pipe and "Town_C 16" in pipe and "38 scenarios" in pipe and "37 it also checks" in pipe
    assert "× 0.50" in pipe and "× 0.60" in pipe and "× 0.65" in pipe and "× 0.70" in pipe
    assert "PDM-Lite" in pipe and "TTC>=1s" in pipe and "twin route" in pipe

    mr = d["metrics_results"]
    assert "75 routes/scenarios" in mr["dataset"] and "no CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD" in mr["dataset"]
    t1 = mr["table1_carla_benchmarks"]
    assert "Bench2Drive 220 routes/44 types" in t1 and "Fail2Drive 200 routes/17 types" in t1
    assert "HiDrive 330 routes/28 types" in t1 and "Tail2Drive 75 routes/75 types" in t1
    t24 = mr["table2_3_scoring_categories"]
    assert "Signals, closures and damaged roads 11" in t24 and "Rare road users 13" in t24
    t4 = mr["table4_policy_results"]
    assert "TF++ (C+L) 1.3/37.9/2.6" in t4 and "MCL-VLA (C) 9.3/43.8/15.4" in t4
    assert "TFv6 (C+L+R) 5.3/42.3/9.5" in t4 and "BridgeDrive (C+L) 8.0/43.6/13.5" in t4
    assert "SimLingo (C) 6.7/42.4/11.5" in t4 and "BLUE (C) 8.0/42.1/13.4" in t4
    assert "46 of 48 runs" in t4 and "9 runs collided" in t4
    t5 = mr["table5_carla_versions"]
    assert "93.9->90.9" in t5 and "87.5->80.7" in t5 and "78.0->68.5" in t5
    lim = mr["limitations"]
    assert "first generation 75 situations in 12 towns" in lim
    assert "CC BY-NC-ND 4.0" in lim and "no CARLA0.9.16/B2D0.0.4" in lim

    ca = d["code_audit"]
    assert "GitHub valeoai/tail2drive" in ca["repo_check"] and COMMIT in ca["repo_check"]
    assert "release manifest 75 routes SHA-256 75/75 verified" in ca["repo_check"]
    assert "category counts 14/3/9/7/5/8/8/10/5/6 differ" in ca["repo_check"]
    assert "274 files/2,777,205B" in ca["contents"] and "scenarios/" in ca["contents"] and "specs/" in ca["contents"]
    assert "release/tail2drive-75/" in ca["contents"] and "expert/" in ca["contents"] and "gates/" in ca["contents"]
    tr = ca["tests_runtime"]
    assert "77 YAML safe_load pass" in tr and "release manifest 75/75 route SHA-256 match" in tr
    assert "not run" in tr and "no __pycache__/.pyc" in tr
    ln = ca["license_note"]
    assert "CC BY-NC-ND 4.0" in ln and "Apache-2.0 LICENSE 11,358B" in ln and "carla-content-packs.tar.gz" in ln

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is True
    assert comp["weights_downloaded"] is False and comp["s5_relevant"] is False and comp["s7_candidate"] is False
    assert "CARLA 1.0 + AdditionalMaps 1.0 + external carla-content-packs.tar.gz" in comp["blockers"][0]
    assert "No trained policy weights/checkpoints included" in comp["blockers"][1]
    assert "not a deployable S7 policy or S5 teacher" in comp["blockers"][2]
    assert "paper CC BY-NC-ND 4.0, repo Apache-2.0" in comp["blockers"][3]
    assert "watchlist only" in comp["s7_role"].lower() and "does not change" in comp["s7_role"].lower()
    assert "watchlist only" in comp["s5_relation"].lower()

    root_files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert root_files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "commits.txt", "cpu_check_output.txt", "repo_audit.json"], root_files
    assert sorted(p.name for p in REPO.iterdir()) == sorted(root_files + ["code"])
    code = REPO / "code"
    files = sorted(p for p in code.rglob("*") if p.is_file())
    py = sorted(p for p in files if p.suffix == ".py")
    yml = sorted(p for p in files if p.suffix in (".yaml", ".yml"))
    xml = sorted(p for p in files if p.suffix == ".xml")
    js = sorted(p for p in files if p.suffix == ".json")
    sh = sorted(p for p in files if p.suffix == ".sh")
    assert len(files) == 274 and len(py) == 98 and len(yml) == 77 and len(xml) == 75 and len(js) == 6 and len(sh) == 1
    assert sum(p.stat().st_size for p in files) == 2777205
    assert sum(len(p.read_text(encoding="utf-8", errors="ignore").splitlines()) for p in py) == 33625
    ext = collections.Counter(p.suffix.lower() if p.suffix else p.name for p in files)
    assert ext[".py"] == 98 and ext[".yaml"] == 76 and ext[".yml"] == 1 and ext[".xml"] == 75
    assert ext[".md"] == 7 and ext[".json"] == 6 and ext[".csv"] == 2 and ext[".sh"] == 1
    assert ext[".patch"] == 1 and ext[".sha256"] == 1 and ext[".txt"] == 1 and ext[".dockerignore"] == 1
    assert ext[".gitignore"] == 1 and ext[".gitattributes"] == 1 and ext["LICENSE"] == 1 and ext["Dockerfile"] == 1
    forbidden = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".pdf", ".mp4", ".pt", ".pth", ".ckpt", ".safetensors", ".npy", ".npz", ".pkl", ".pickle", ".whl", ".pyc", ".bin", ".zip", ".bag", ".gz"}
    for p in files:
        assert p.suffix.lower() not in forbidden, p
        assert "__pycache__" not in str(p) and ".pytest_cache" not in str(p) and ".git" not in p.parts, p
    assert not (code / "website").exists() and not (code / "docs" / "img").exists()
    assert not list((code / "expert").glob("*.npy"))
    assert (code / "expert" / "corner_expert.py").is_file()
    assert (code / "loop" / "compile_spec.py").is_file() and (code / "gates" / "run_gates.py").is_file()
    assert (code / "tools" / "run_tail2drive.py").is_file()
    assert len([p for p in (code / "specs").rglob("*.yaml")]) == 75
    assert len([p for p in (code / "specs").rglob("*") if p.is_file()]) == 76
    for p in py:
        ast.parse(p.read_text(encoding="utf-8", errors="ignore"))
    for p in yml:
        yaml.safe_load(p.read_text(encoding="utf-8", errors="ignore"))
    for p in xml:
        ET.parse(p)
    for p in js:
        json.loads(p.read_text(encoding="utf-8", errors="ignore"))
    for p in sh:
        r = subprocess.run(["bash", "-n", str(p)], capture_output=True, text=True)
        assert r.returncode == 0, (p, r.stderr)

    gates = yaml.safe_load((code / "config" / "gates.yaml").read_text())
    assert set(gates) == {"runs", "solvable", "slick"}
    rel = code / "release" / "tail2drive-75"
    manifest = json.loads((rel / "manifest.json").read_text())
    assert manifest["name"] == "Tail2Drive" and manifest["revision"] == "2026-12-17-75-routes"
    assert manifest["size"] == 75 and manifest["seed"] == 1 and len(manifest["routes"]) == 75
    assert len({r["id"] for r in manifest["routes"]}) == 75
    for rec in manifest["routes"]:
        rp = rel / rec["route"]
        assert rp.is_file(), rp
        assert hashlib.sha256(rp.read_bytes()).hexdigest() == rec["route_sha256"], rp
        ET.parse(rp)
    cats = collections.Counter(r["category"] for r in manifest["routes"])
    assert dict(cats) == {
        "Unusual road users": 14, "Other road users' mistakes": 3, "Objects falling from vehicles": 9,
        "Objects falling from the environment": 7, "Oversize vehicles and loads": 5,
        "Rail and runway crossings": 8, "Police, workers and emergency services": 8,
        "Signals, closures and damaged roads": 10, "Anticipation and courtesy": 5,
        "Local regional rules": 6,
    }, cats
    towns = collections.Counter(r["town"] for r in manifest["routes"])
    assert len(towns) == 16 and sum(v for k, v in towns.items() if k.endswith("_Opt")) == 8
    agg = collections.Counter(r["town"].replace("_Opt", "") for r in manifest["routes"])
    assert len(agg) == 12 and agg["Town_C"] == 16, agg

    readme = (code / "README.md").read_text()
    assert "Tail2Drive" in readme and "75 rare scenarios" in readme and "CARLA 1.0" in readme
    assert "Apache License 2.0" in readme and "Bench2Drive" in readme
    lic_txt = (code / "LICENSE").read_text()
    assert "Apache License" in lic_txt and "Version 2.0" in lic_txt and "Copyright 2026" in lic_txt.lower() or "Copyright" in lic_txt
    results = (rel / "RESULTS.md").read_text()
    assert "SimLingo | 42.40 | 5" in results and "MCL-VLA | 43.83 | 7" in results
    scoring = (code / "docs" / "scoring.md").read_text()
    assert "× 0.50" in scoring and "× 0.60" in scoring and "× 0.65" in scoring and "× 0.70" in scoring
    assert "12 continuous seconds" in scoring and "Hazard only" in scoring
    dockerfile = (rel / "Dockerfile").read_text()
    assert "carlasim/carla" in dockerfile and "shapely" in dockerfile.lower()
    req = (rel / "requirements.txt").read_text()
    assert "torch==2.2.0" in req and "numpy==1.26.4" in req

    lines = [
        "OK: Tail2Drive paper/HTML v1/project-page/curated GitHub benchmark snapshot contract check (CPU only).",
        "  arXiv 2612.29206v1 (2026-12-17, cs.CV+cs.RO, comments 'Project page: this https URL', no journal ref, HTML 7 tables/4 figures, PDF not downloaded, paper CC BY-NC-ND 4.0; 8 authors Éloi Zablocki*/Elias Ramzi*/Ellington Kirby/Amaia Cardiel/Monika Wysoczańska/Alexandre Boulch/Andrei Bursuc/Matthieu Cord, valeo.ai / APTIKAL LIG Université Grenoble Alpes / Sorbonne Université CNRS ISIR; project page https://valeoai.github.io/tail2drive/ HTTP 200)",
        "  repo valeoai/tail2drive main commit 18f9a2fa4d93c8ffab31450279c33e4a12141ca2 (2026-12-17T17:42:34Z; created 2026-12-15T11:57:46Z; pushed 2026-12-17T17:42:38Z; API 138,694KB; 3 stars/0 forks; Apache-2.0 LICENSE 11,358B; 3 commits; release v1.0.0 2026-12-17T13:53:43Z 'Tail2Drive 1.0.0 (75 routes)'; tree 635 entries/599 blobs/146,391,815B raw; snapshot 6 root + code/ 274 files/2,777,205B: 98 Python/33,625 lines, 76 YAML+1 YML, 75 XML routes, 7 MD, 6 JSON, 2 CSV, 1 SH, 1 patch, Dockerfile, .sha256, .txt, LICENSE; excluded 325 blobs/143,614,610B = website/ 320/135,887,563B + docs/img/ 3/5,574,987B + expert/*.npy 2/2,152,060B)",
        "  benchmark: CARLA 1.0 + AdditionalMaps 1.0, 75 rare routes (2026-12-17-75-routes, seed1), paper 10 categories (13/4/9/7/5/7/8/11/5/6) and 12 towns (Town_C 16); 38 contact-only + 37 behavior oracles; DS=completion x Bench2Drive penalties x scenario factor (hit pedestrian x0.50/vehicle x0.60/other x0.65, disobeyed x0.70), SR=ok share, HM",
        "  manifest: 75/75 route SHA-256 match; 16 town labels incl 4 *_Opt aggregate to paper 12 towns (8 Opt rows); manifest category counts 14/3/9/7/5/8/8/10/5/6 differ from paper Table 3 13/4/9/7/5/7/8/11/5/6 on 4 labels (Unusual vs Rare road users, Other mistakes, Rail, Signals; total 75 unchanged)",
        "  results (HTML v1, 未实测): Table 4 SR/DS/HM Tail2Drive (B2D DS/SR/HM): TF++ 1.3/37.9/2.6 (87.0†/72.0†/78.8†), TFv6 5.3/42.3/9.5 (95.2/86.8/90.8), BridgeDrive 8.0/43.6/13.5 (96.3/89.3/92.7), SimLingo 6.7/42.4/11.5 (85.1/67.3/75.1), BLUE 8.0/42.1/13.4 (90.6/76.2/82.8), MCL-VLA 9.3/43.8/15.4 (92.6/80.8/86.3); hit 48-60%, disobeyed 35-39%, police/workers/emergency disobeyed 46/48, 9 other collisions",
        "  CPU checks: 98 Python AST (33,625 lines), 77 YAML safe_load, 75 XML routes, 6 JSON, 1 shell bash -n, manifest 75/75 route SHA-256 pass; static README/release/scoring/Dockerfile checks; no unit tests; no CARLA 1.0/AdditionalMaps/Docker/GPU/content packs/policy checkpoints/weights -> gates/compile/benchmark/render not run; no GPU/CUDA/CARLA; no __pycache__/.pyc",
        "  caveats: paper CC BY-NC-ND 4.0 vs repo Apache-2.0, release content packs/CARLA 1.0+AdditionalMaps/policies external terms not downloaded; 75 first-gen scenarios in 12 towns, scripted oracles 38/37, 1 run/seed1, policies trained 0.9.15 not retrained; not CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; S7/S5 CARLA long-tail collaborative benchmark watchlist; not policy/teacher; does not change AlignDrive->SparseDriveV2->HiP-AD order, SafeDriveVLA fallback, or S5 LEAD/CaRL teacher route; 未实测",
    ]
    expected_out = "\n".join(lines) + "\n"
    print("\n".join(lines))
    assert cpu_out == expected_out, "cpu_check_output.txt must exactly match captured test stdout"


if __name__ == "__main__":
    main()
