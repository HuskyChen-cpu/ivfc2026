#!/usr/bin/env python3
"""CPU-only CARLA/SUMO synthetic inertial data paper/repo/metrics check."""
from __future__ import annotations
import csv
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/carlasumo_inertial")
CODE = REPO / "code"
METRICS = CODE / "results/metrics"


def metric_means(name: str, col: str = "f1_score_mean") -> dict:
    with (METRICS / name).open() as f:
        return {r["key"]: float(r[col]) for r in csv.DictReader(f)}


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "CARLA/SUMO Inertial" and d["arxiv"] == "2612.19481"
    assert "v1" in d["version"] and "2026-12-11" in d["version"] and "13 pages" in d["version"]
    assert "3 figures" in d["version"] and "6 tables" in d["version"] and "cs.RO" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 3 and d["authors"][0] == "Renan Florencio" and d["authors"][2] == "Paula D. Paro Costa"
    assert any("UNICAMP" in a for a in d["affiliations"]) and any("UFERSA" in a for a in d["affiliations"])
    assert "CC BY 4.0" in d["license"]["paper"] and "LGPL-3.0" in d["license"]["repo"]
    assert d["code"]["available"] is True
    assert d["code"]["repo"] == "https://github.com/H-IAAC/simulated_driving_behavior"
    assert d["code"]["commit"] == audit["commit"] == "6a176c8e3f7428388d84f2948eee1526895a8b5f"
    assert d["code"]["files"] == 261 and audit["repo_files"] == 261
    assert d["code"]["bytes"] == 381712888 and audit["repo_bytes"] == 381712888
    assert d["code"]["verified"] is True and audit["repo_verified"] is True
    assert audit["repo_license"] == "LGPL-3.0" and d["weights"]["downloaded"] is False
    assert "0.54" in abstract and "0.43" in abstract and "1.00" in abstract and "0.79" in abstract
    assert "window_size=10" in source and "10-second windows" in source
    assert "no S5" in source or "not S5" in source
    assert "CC BY 4.0" in source and "LGPL-3.0" in source

    m = d["metrics"]
    assert m["durations"]["carla_fixed_min"] == 194 and m["durations"]["carla_llm_min"] == 201
    assert m["durations"]["sumo_fixed_min"] == 216 and m["durations"]["sumo_llm_min"] == 293
    assert m["trts_f1_rounded_table4"]["sumo_llm"] == 0.54
    assert m["trts_f1_rounded_table4"]["carla_fixed"] == 0.43
    assert all(m["ds_f1_table5"][k] == 1.0 for k in ("sumo_fixed", "sumo_llm", "carla_fixed", "carla_llm"))
    ps = m["ps_f1_rounded_table6"]
    assert ps["uah_real_only"] == 0.79 and ps["sumo_uah_fixed_20"] == 0.74
    assert ps["carla_uah_fixed_20"] == 0.66 and ps["carla_fixed_only"] == 0.38 and ps["sumo_fixed_only"] == 0.34
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["carla_data_generation"] is True
    assert comp["work_zone"] is False and comp["code_available"] is True
    assert comp["inertial_data_pipeline"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    # Snapshot/code checks and pure-Python reproduction of Tables 4/5/6
    tree = [l for l in (REPO / "repo_tree.txt").read_text().splitlines() if l.strip()]
    assert len(tree) == 261
    assert "6a176c8e3f7428388d84f2948eee1526895a8b5f" in (REPO / "commits.txt").read_text()
    assert "CPU metrics CSV matches paper Table 4/5/6" in (REPO / "cpu_metrics_check.txt").read_text()
    assert "GNU LESSER GENERAL PUBLIC LICENSE" in (CODE / "LICENSE").read_text()
    assert "carla==0.9.15" in (CODE / ".envs/carla-env_requirements.txt").read_text()
    assert "sumo==2.3.10" in (CODE / ".envs/sumo-env_requirements.txt").read_text()
    for rel in ["README.md", "src/data/loader.py", "src/data/preprocessor.py", "src/sim/carla_utils.py",
                "src/sim/llm_api.py", "src/sim/sumo_simulation.py", "configs/carla_fixed.json",
                "configs/carla_llm.json", "configs/sumo_fixed.json", "configs/sumo_llm.json",
                "notebooks/3_model_training.ipynb"]:
        assert (CODE / rel).is_file(), rel
    carla_fixed = json.loads((CODE / "configs/carla_fixed.json").read_text())
    assert carla_fixed["aggressive"]["distance_to_leading_vehicle"] == 1
    assert carla_fixed["normal"]["distance_to_leading_vehicle"] == 3
    sumo_fixed = json.loads((CODE / "configs/sumo_fixed.json").read_text())
    assert sumo_fixed["normal"]["minGap"] == 2.5 and sumo_fixed["aggressive"]["minGap"] == 1.0
    assert "window_size = 10" in (CODE / "notebooks/3_model_training.ipynb").read_text()
    assert "sliding_windows" in (CODE / "src/data/preprocessor.py").read_text()
    assert "set_freeze_traffic_lights" in (CODE / "src/sim/carla_utils.py").read_text()
    assert "gemma2-9b-it" in (CODE / "src/sim/llm_api.py").read_text()

    trts = {k: round(v, 2) for k, v in metric_means("TRTS_results.csv").items()}
    assert trts == {"sumo_llm": 0.54, "sumo_fixed": 0.50, "carla_llm": 0.50, "carla_fixed": 0.43}
    ds = {k: round(v, 2) for k, v in metric_means("DS_results.csv").items()}
    assert ds == {"sumo_fixed": 1.0, "sumo_llm": 1.0, "carla_fixed": 1.0, "carla_llm": 1.0}
    ps_csv = {k: round(v, 2) for k, v in metric_means("PS_results.csv").items()}
    assert ps_csv == {
        "uah": 0.79, "sumo_uah_fixed_20": 0.74, "sumo_uah_llm_20": 0.73,
        "sumo_uah_fixed_60": 0.73, "sumo_uah_llm_60": 0.73, "sumo_uah_fixed_100": 0.73,
        "sumo_uah_llm_100": 0.73, "carla_uah_fixed_20": 0.66, "carla_uah_llm_20": 0.66,
        "carla_uah_llm_60": 0.65, "carla_uah_fixed_100": 0.64, "carla_uah_llm_100": 0.63,
        "carla_uah_fixed_60": 0.61, "carla_llm": 0.44, "sumo_llm": 0.42,
        "carla_fixed": 0.38, "sumo_fixed": 0.34,
    }

    print("OK: CARLA/SUMO Inertial paper/repo/metrics check (CPU only).")
    print("  arXiv 2612.19481v1 (2026-12-11, 13 pages/3 figures/6 tables, cs.RO/eess.SP; CC BY 4.0; no venue; UNICAMP/UFERSA)")
    print("  code LGPL-3.0: H-IAAC/simulated_driving_behavior commit 6a176c8... (2025-09-17, 261 files/381,712,888 bytes; snapshot 39 files)")
    print("  CARLA 0.9.15 Town01/SUMO 2.3.10 Town01, 10 routes fixed vs LLM (Groq gemma2-9b-it); IMU/GNSS 10 Hz; UAH-DriveSet external")
    print("  CARLA 194/201 min, SUMO 216/293 min; TRTS F1 max 0.54; DS 1.00; PS real-only 0.79 vs augmented 0.34-0.74 -> synthetic not realistic/useful")
    print("  code window_size=10/step=5 at 10 Hz = 1s/0.5s windows vs paper text 10s/5s; metrics CSV rounded tables 4/5/6 reproduced (CPU)")
    print("  no S7 fixed-rig 6V+radar/planner/S5; inertial-data realism validation watchlist; 未实测 (except CPU CSV table check)")


if __name__ == "__main__":
    main()
