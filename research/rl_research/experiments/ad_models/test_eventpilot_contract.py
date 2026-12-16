#!/usr/bin/env python3
"""CPU-only EventPilot code-level/metadata/license/scoring contract check."""
from __future__ import annotations
import ast
import importlib.util
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path
import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/eventpilot")
CODE = REPO / "code"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    commits = (REPO / "commits.txt").read_text()

    assert d["model"] == "EventPilot / EventPilot-VLM" and d["arxiv"] == "2612.13599"
    assert "v1" in d["version"] and "2026-12-08" in d["version"] and "cs.CV" in d["version"]
    assert "40 pages" in d["version"] and "21 figures" in d["version"] and "24 tables" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "Apache-2.0" in d["license"]["repo"] and "CC BY-NC-SA 4.0" in d["license"]["repo"]
    assert "not downloaded" in d["license"]["repo"] and "1.8 TB" in d["license"]["repo"]
    assert len(d["authors"]) == 7 and d["authors"][0] == "Dongyue Lu" and d["authors"][-1] == "Wei Tsang Ooi"
    assert any("National University of Singapore" in a for a in d["affiliations"])
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["commit"] == "9592bb21a79922b2b6c453db14c441c19b5b3d97"
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["commit"] == "9592bb21a79922b2b6c453db14c441c19b5b3d97"
    assert audit["paper_pages"] == 40 and audit["paper_tables"] == 24 and audit["paper_figures"] == 21
    assert "2612.13599v1" in source and "9592bb21a79922b2b6c453db14c441c19b5b3d97" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "9592bb21a79922b2b6c453db14c441c19b5b3d97" in commits and "Initial release of EventPilot" in commits

    mr = d["metrics_results"]
    assert "72.6/71.4/69.5/68.4" in mr["benchmark_table2"]
    assert "69.3/66.2/69.0/64.4" in mr["benchmark_table2"] and "70.7/65.7/61.6/64.8" in mr["benchmark_table2"]
    assert "+1.9 Clean" in mr["benchmark_table2"] and "+7.9 Degraded" in mr["benchmark_table2"]
    assert "93.9/27.1/74.2/79.1/1.62" in mr["eventdrive_table3"]
    assert "96.6/77.3/75.2/84.3/1.28" in mr["eventdrive_table3"] and "6.89" in mr["eventdrive_table3"]
    assert "0.73/–/0.87" in mr["planning_table5"] and "3.83/4.90/3.53" in mr["planning_table5"]
    assert "4.83/5.35/6.22" in mr["planning_table5"] and "??" not in mr["planning_table5"]
    assert "160.7 ms" in mr["latency"] and "113.3 ms" in mr["latency"]
    assert "Table S13" in mr["ablations_probes"] and "72.6/71.4/69.5" in mr["ablations_probes"]

    # CPU code-level checks
    files = [p for p in CODE.rglob("*") if p.is_file()]
    assert len(files) == 56, len(files)
    assert not any(p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".pt", ".pth", ".ckpt", ".h5", ".hdf5", ".pdf"} for p in files)
    py_files = sorted(CODE.rglob("*.py"))
    assert len(py_files) == 39, len(py_files)
    total_lines = 0
    for p in py_files:
        src = p.read_text(errors="ignore")
        total_lines += src.count("\n") + 1
        ast.parse(src, filename=str(p))
    assert total_lines == 6719, total_lines
    license_text = (CODE / "LICENSE").read_text()
    assert "Apache License" in license_text and "Version 2.0" in license_text
    req = (CODE / "requirements.txt").read_text()
    for token in ("transformers==5.5.0", "peft==0.19.1", "accelerate==1.14.0", "flash-attn==2.8.3.post1",
                  "flash-linear-attention==0.4.2", "causal-conv1d==1.5.2", "numpy==1.26.4", "h5py==3.16.0", "hdf5plugin==7.0.0"):
        assert token in req, token
    readme = (CODE / "README.md").read_text()
    assert "1.76M Q&A pairs, 21 types" in readme and "1.8 TB" in readme
    assert "CC BY-NC-SA 4.0" in (CODE / "docs/data.md").read_text()
    assert "1,763,327" in (CODE / "docs/data.md").read_text()
    assert "4,608" in (CODE / "docs/data.md").read_text() and "9,088" in (CODE / "docs/data.md").read_text()
    assert "dylanorange/EventPilot-models" in readme and "Qwen/Qwen3.5-9B" in readme

    cfg = {}
    for name in ("eventpilot.yaml", "eventpilot_events.yaml", "planning.yaml"):
        cfg[name] = yaml.safe_load((CODE / "configs" / name).read_text())
    assert cfg["eventpilot.yaml"]["rgb"] is True and cfg["eventpilot.yaml"]["plan_head"] is False
    assert cfg["eventpilot.yaml"]["steps"] == 12500 and cfg["eventpilot.yaml"]["batch_size"] == 64
    assert cfg["eventpilot.yaml"]["samples_per_gpu"] == 2 and cfg["eventpilot.yaml"]["lora_rank"] == 64
    assert cfg["eventpilot_events.yaml"]["rgb"] is False
    assert cfg["planning.yaml"]["plan_head"] is True and cfg["planning.yaml"]["steps"] == 6250
    assert cfg["planning.yaml"]["train_dir"] == "planning/train"
    for jf in sorted((CODE / "dataprep/data").glob("*.json")):
        json.loads(jf.read_text())

    spec = importlib.util.spec_from_file_location("eventpilot_scoring_contract", CODE / "eventpilot/scoring.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules["eventpilot_scoring_contract"] = mod
    spec.loader.exec_module(mod)
    assert mod.parse_number("16.0 meters") == 16.0 and mod.parse_number("not a number") is None
    assert mod.tolerance("distance", 20) == 5.0
    assert mod.tolerance("speed", 0.5) == 0.5 and mod.tolerance("speed", 10) == 2.0
    assert mod.tolerance("ttc", 5) == 1.0 and mod.tolerance("distance_change", 99) == 1.0
    assert mod.tolerance("angle", 0) == 10.0 and mod.tolerance("time", 2) == 0.1
    assert mod.score("A", {"metric": "choice", "truth": "A", "options": ["A", "B"]})["correct"] is True
    assert mod.score("C", {"metric": "choice", "truth": "A", "options": ["A", "B"]})["parse_ok"] is False
    assert mod.score("{\"a\": 1}", {"metric": "json", "truth": {"a": 1}})["correct"] is True
    assert mod.score("bad", {"metric": "json", "truth": {"a": 1}})["parse_ok"] is False
    assert mod.score("24.0", {"metric": "distance", "truth": 20})["correct"] is True
    assert mod.score("26.0", {"metric": "distance", "truth": 20})["correct"] is False
    assert mod.score("no collision", {"metric": "time", "truth": "no"})["correct"] is True
    assert mod.score("2.0", {"metric": "time", "truth": "no"})["correct"] is False
    traj_truth = [[1, 0], [2, 0], [3, 0], [4, 0], [5, 0], [6, 0]]
    traj_pred = "[[2,0],[3,0],[4,0],[5,0],[6,0],[7,0]]"
    st = mod.score(traj_pred, {"metric": "trajectory", "truth": traj_truth})
    assert st["parse_ok"] is True and st["correct"] is None and st["l2"]["avg"] == 1.0
    assert mod.score("[[1,2]]", {"metric": "trajectory", "truth": traj_truth})["parse_ok"] is False
    pairs = []
    for i, fam in enumerate("ABCDEF"):
        pairs.append(({"dataset": "ds", "task": fam + "1", "part": "clean", "metric": "choice",
                       "truth": "A", "options": ["A", "B"]}, "A"))
    pairs.append(({"dataset": "nuscenes", "task": "E1", "part": "clean", "metric": "trajectory", "truth": traj_truth}, traj_pred))
    summ = mod.summarize(pairs)
    assert summ["average"] == 1.0 and sorted(summ["families"]) == list("ABCDEF")
    assert summ["planning"]["nuscenes"]["clean"]["n"] == 1
    assert abs(summ["planning"]["nuscenes"]["clean"]["avg"] - 1.0) < 1e-12

    assert not list(CODE.rglob("*.pt")) and not list(CODE.rglob("*.pth")) and not list(CODE.rglob("*.h5"))
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is True and comp["s7_candidate"] is False
    assert comp["event_camera_benchmark"] is True and comp["dataset_downloaded"] is False
    assert comp["weights_downloaded"] is False and comp["event_cameras_in_s7_rig"] is False
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    print("OK: EventPilot code-level/metadata/license/scoring contract check (CPU only).")
    print("  arXiv 2612.13599v1 (2026-12-08, cs.CV, 40 pages/21 figures/24 tables; arXiv nonexclusive-distrib 1.0; NUS/CNRS/IPAL/CY Cergy; no venue)")
    print("  repo DylanOrange/EventPilot commit 9592bb21a79922b2b6c453db14c441c19b5b3d97 (2026-12-08); root LICENSE Apache-2.0; dataset annotations CC BY-NC-SA 4.0 + source media research licenses; dataset ~1.8TB and HF checkpoints NOT downloaded; Qwen3.5-9B/RVT terms independent")
    print("  CPU checks: snapshot code/ 56 files/0.53MB (repo 69 entries/59 blobs/3.6MB minus 3 PNG assets); 39 Python/6,719 lines AST-pass; 3 YAML configs parse; 6 dataprep JSON parse; scoring.py pure-Python tests pass (number/tolerance/choice/json/distance/time/trajectory/summarize planning L2); torch not installed so model/train/eval not run; no dataset/weights/GPU/CARLA")
    print("  results (paper/README): EventPilot V+E 72.6/71.4/69.5 test-avg68.4 vs RGB-only70.7/65.7/61.6/64.8 and events-only69.3/66.2/69.0/64.4 (+1.9 clean/+7.9 degraded); EventDrive events 93.9/27.1/74.2/79.1/1.62 vs EventDrive-VLM6.89; planning no-ego L2 nuScenes0.73/0.87, AV2 0.89/1.02, M3ED0.73/0.56/0.81, DDD20 3.83/4.90/3.53; median single-GPU planning latency160.7ms")
    print("  caveats event-camera front-view open-loop benchmark+VLM not CARLA closed-loop/planner/6x2; dataset CC BY-NC-SA4.0 ~1.8TB not downloaded, checkpoints not downloaded; no event camera in S7 fixed-rig6V; CUDA12.8/flash-attn/Qwen3.5-9B multi-GPU pipeline; event-VLM benchmark watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
