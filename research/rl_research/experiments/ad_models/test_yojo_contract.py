#!/usr/bin/env python3
"""CPU-only YoJo paper/repo/map-attribute + planner CPU reproduction check."""
from __future__ import annotations
import ast
import csv
import gzip
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/yojo")
CODE = REPO / "code"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "YoJo (You Only Jev Once)" and d["arxiv"] == "2612.13112"
    assert "v1" in d["version"] and "2026-12-08" in d["version"]
    assert "28 pages" in d["version"] and "9 figures" in d["version"] and "16 tables" in d["version"]
    assert "cs.AI" in d["version"] and "cs.RO" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert d["authors"] == ["Tiago Caldeira", "Majid Khonji", "Jorge Dias", "Pedro U. Lima"]
    assert any("Lisbon" in a for a in d["affiliations"]) and any("Khalifa" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "MIT" in d["license"]["repo"] and "ODbL" in d["license"]["repo"]
    assert "jev-1.14.0" in d["license"]["deps"] and "TYPESAFE_API_KEY" in d["license"]["deps"]
    code = d["code"]
    assert code["available"] is True and code["repo"] == "https://github.com/docilio/yojo"
    assert code["commit"] == audit["commit"] == "76991fa80a99ae565b0c94197ffa8d792a42ff7f"
    assert code["files"] == audit["repo_files"] == 87 and code["verified"] is True
    assert "MIT" in audit["repo_license"] and "ODbL" in audit["repo_license"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "33 readings" in abstract and "13 real map errors" in abstract
    assert "946" in abstract and "18" in abstract and "4 of 300" in abstract and "10 of 150" in abstract
    assert "proprietary" in abstract.lower() and "does not change" in abstract and "未实测" in abstract
    assert "2612.13112v1" in source and "MIT" in source and "ODbL" in source
    assert "Jev" in source and "proprietary Jev API" in source
    assert "no GPU/CARLA" in source and "未实测" in source

    mr = d["metrics_results"]
    sa = mr["speed_limit_accuracy"]
    assert "33 readings" in sa["abstract"] and "0.00014" in sa["abstract"]
    assert "14/14" in sa["hand_labelled_54_events_45_readable_signs_table6"]
    assert "19/19" in sa["hand_labelled_54_events_45_readable_signs_table6"]
    assert "1/12" in sa["hand_labelled_54_events_45_readable_signs_table6"]
    assert "29 correct" in sa["hand_labelled_54_events_45_readable_signs_table6"]
    assert "30/30" in sa["OCR_agreement_table5"] and "8/9" in sa["OCR_agreement_table5"]
    assert "13 real errors" in sa["map_comparison"]
    pl = mr["planner_experiment_Table10_Yas_Island"]
    assert "946" in pl["graph"] and "18" in pl["graph"] and "5,290" in pl["graph"]
    assert "4 of300" in pl["routes"] and "10 of150" in pl["routes"]
    assert "0.44" in pl["service_comparison"] and "1.96" in pl["service_comparison"]
    assert "4 (1.3%)" in pl["local_CPU_reproduction"] and "10 (6.7%)" in pl["local_CPU_reproduction"]
    ct = mr["cost_timing"]
    assert "0.36" in ct["typed_call"] and "0.33/0.45/0.32" in ct["typed_call"]
    assert "Qwen2.5-VL7B" in ct["open_model_comparison"] and "40/45" in ct["open_model_comparison"]
    assert "70/km" in ct["night_day_same_route"] and "30 day vs5 night" in ct["night_day_same_route"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["map_attribute_tool"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    # Snapshot / license / static checks (no API/GPU/CARLA)
    all_files = sorted(p for p in CODE.rglob("*") if p.is_file())
    assert len(all_files) == 48, len(all_files)
    assert len([p for p in CODE.rglob("*") if p.is_dir() and p.name == "__pycache__"]) == 0
    pyfiles = sorted(CODE.rglob("*.py"))
    assert len(pyfiles) == 22, len(pyfiles)
    for p in pyfiles:
        ast.parse(p.read_text())
    lic = (CODE / "LICENSE").read_text()
    assert "MIT License" in lic and "Copyright (c) 2026 docilio" in lic
    readme = (CODE / "README.md").read_text()
    assert "TYPESAFE_API_KEY" in readme and "--mock" in readme
    assert "ODbL" in readme and "MIT" in readme and "Jev" in readme
    assert "No new model calls" in readme and "person confirms each one" in readme
    assert not any(p.suffix.lower() in {".mp4", ".mov", ".gpx", ".jpg", ".png"} for p in all_files)
    assert sorted(p.name for p in (CODE / "drives").iterdir() if p.is_file()) == ["README.md"]
    prompts = sorted((CODE / "questions").glob("*.json"))
    assert len(prompts) == 10, len(prompts)
    for p in prompts:
        json.loads(p.read_text())
    with (CODE / "maps/graph_naive_map1.csv").open() as f:
        graph_rows = list(csv.DictReader(f))
    assert len(graph_rows) == 946, len(graph_rows)
    with (CODE / "planner/corrections.csv").open() as f:
        corr = list(csv.DictReader(f))
    assert len(corr) == 13, len(corr)
    assert {k: sum(1 for r in corr if r["drive"] == k) for k in "CDE"} == {"C": 6, "D": 2, "E": 5}
    tex = (CODE / "paper/jev_video_v45.tex").read_text()
    assert tex.count("\\begin{figure") == 9 and tex.count("\\begin{table") == 16

    # CPU reproduction of released planner experiment (no Jev API, no --baseline/Google data)
    with tempfile.TemporaryDirectory() as td_s:
        td = Path(td_s)
        gz = td / "map_1_yas_island.graphml.gz"
        shutil.copy2(CODE / "maps/map_1_yas_island.graphml.gz", gz)
        out_graphml = td / "map_1_yas_island.graphml"
        with gzip.open(gz, "rb") as fi, out_graphml.open("wb") as fo:
            shutil.copyfileobj(fi, fo)
        (td / "out").mkdir()
        r = subprocess.run(
            [sys.executable, str(CODE / "planner/yojo_planner_exp.py"),
             "--map", "1", "--graphml", str(out_graphml),
             "--graph", str(CODE / "maps/graph_naive_map1.csv"),
             "--corrections", str(CODE / "planner/corrections.csv"),
             "--out", str(td / "out"), "--n-random", "300", "--n-forced", "150", "--seed", "3"],
            capture_output=True, text=True, timeout=120,
        )
        assert r.returncode == 0, (r.stdout, r.stderr)
        assert "946 supernode edges" in r.stdout and "18 use a corrected way" in r.stdout
        assert "route changes in 4 (1.3%)" in r.stdout
        assert "route changes in 10 (6.7%)" in r.stdout
        assert "no comparison with the service" in r.stdout
    cpu = (REPO / "cpu_check_output.txt").read_text()
    assert "YoJo snapshot static/planner CPU check OK" in cpu
    assert "files 48 py files AST-parsed 22" in cpu
    assert len((REPO / "repo_tree.txt").read_text().splitlines()) == 48

    print("OK: YoJo paper/repo/map-attribute + planner CPU reproduction contract check (CPU only).")
    print("  arXiv 2612.13112v1 (2026-12-08, 28 pages/9 figures/16 tables, cs.AI primary/cs.RO; arXiv nonexclusive-distrib 1.0; no venue; Univ Lisbon/Khalifa Univ)")
    print("  repo docilio/yojo commit 76991fa (2026-12-07, 87 files; code MIT, maps ODbL); snapshot 48 files/22 Python AST-parsed; Jev API not called")
    print("  method 46-question typed decision model (Jev API, no training) + OCR second reader/cascade tau0.9 + GPS/OSM map matching + human-confirmed edits")
    print("  results: 33/33 speed-limit sign readings >0.6 correct (extended options 14/14 >=0.9,19/19 0.6-0.9); 9/32 tagged ways agree, 13 real map errors confirmed")
    print("  released planner CPU-reproduced (no baseline/API): 946 edges, 18 affected (5290m,6/13 ways), routes 4/300 (1.3%) random + 10/150 (6.7%) through-corrected")
    print("  map-attribute tool not CARLA/planner/fixed-rig6V/S5; proprietary Jev API; drives/ledger not in git; single city/small non-blind labels/night loss; watchlist; 未实测")


if __name__ == "__main__":
    main()
