#!/usr/bin/env python3
"""CPU-only cross-vehicle lateral path-tracking controller benchmark metadata check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/lateral_controllers")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Cross-Vehicle Lateral Path-Tracking Controller Benchmark" and d["arxiv"] == "2612.24035"
    assert "v1" in d["version"] and "2026-12-15" in d["version"] and "cs.RO" in d["version"] and "eess.SY" in d["version"]
    assert "11 pages" in d["version"] and "12 tables" in d["version"] and "4 figures" in d["version"]
    assert "CC BY-SA 4.0" in d["version"]
    assert "CC BY-SA 4.0" in d["license"]["paper"]
    assert "paper-only" in d["license"]["repo"] and "0" in d["license"]["repo"]
    assert "Unity" in d["license"]["deps"] and "NWH" in d["license"]["deps"]
    assert len(d["authors"]) == 3 and d["authors"][0] == "Le Yuan" and d["authors"][1] == "Liguo Zhou" and d["authors"][-1] == "Alois Knoll"
    assert any("Technical University of Munich" in a for a in d["affiliations"])
    assert any("Huaibei Normal University" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only metadata snapshot (4 files)" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] == 11 and audit["paper_tables"] == 12 and audit["paper_figures"] == 4
    assert audit["paper_license"] == "CC BY-SA 4.0"
    assert "2612.24035v1" in source and "Unity" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "pickup 508/840=60.5%" in mr["table6_speed_completion"]
    assert "sports 798/840=95.0%" in mr["table6_speed_completion"]
    assert "487 pickup/714 sports = 58.0%/85.0%" in mr["table6_speed_completion"]
    assert "Xu LQR 84/84, .119/.106, .02/.02, 0/0" in mr["table5_per_controller"]
    assert "Seiffer Stanley 84/84, .086/.066, .02/.02, 0/0" in mr["table5_per_controller"]
    assert "Honda SVG-MPPI 21/84, .067/.073, 250.42/255.59, 100/100" in mr["table5_per_controller"]
    assert "Falcone LTV-MPC 42/60, .072/.065, .47/.59, 0/0" in mr["table5_per_controller"]
    assert "Double loop 64/111" in mr["table7_route_completion"]
    assert "Samak PID 90km/h" in mr["table8_steering_oscillation"]
    assert "2.11" in mr["table8_steering_oscillation"] and "18.06" in mr["table8_steering_oscillation"]
    assert "0.50" in mr["table8_steering_oscillation"] and "6.63" in mr["table8_steering_oscillation"]
    assert "Yim LQR4 slip infeasibility 0/0/21/21 total42" in mr["table9_termination_events"]
    assert "Falcone QP Hessian symmetry exception 0/0/3/21 total24" in mr["table9_termination_events"]
    assert "Xu LQR 28/26/-10.3%" in mr["table10_paired_rmse"]
    assert "all 167/2/98/13" in mr["table11_paired_support"]
    assert "7.225-7.324m" in mr["table12_finish_gate_misses"] and "5.886-5.887m" in mr["table12_finish_gate_misses"]
    assert "Unity + NWH Vehicle Physics" in mr["limits"] and "no code/benchmark data release" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["s7_candidate"] is False
    assert comp["low_level_lateral_control_benchmark"] is True and comp["steering_oscillation_metric"] is True and comp["computation_budget_metric"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: Cross-Vehicle Lateral Path-Tracking Controller Benchmark paper-only metadata/license contract check (CPU only).")
    print("  arXiv 2612.24035v1 (2026-12-15, cs.RO/eess.SY; PDF 11 pages/12 tables/4 figures; CC BY-SA 4.0; TUM/Huaibei Normal University; no venue/comments)")
    print("  paper-only: no code/data/project URL; GitHub exact-title search 0 on 2026-12-16; snapshot 4 metadata files; no code/data/Unity/GPU/CARLA")
    print("  method: Unity+NWH Vehicle Physics lateral path-tracking benchmark; 10 controllers (Xu LQR/Seiffer Stanley/Matute STSMC/Emirler PID/Samak POP/Yim LQR2/Yim LQR4/Samak PID/Honda SVG-MPPI/Falcone LTV-MPC); pickup4200kg vs sports1485kg; 7 routes (Straight500m..Double loop10653.1m/S-bend R300m); 4 speeds 30/60/90/120km/h; 3 reps=1,680 trials; control period0.05s/physics0.01s; metrics completion/lateral RMSE/steering oscillation straight4-14s/T95 controller-call vs50ms/finish gate4.0m")
    print("  results (paper): completion pickup508/840=60.5% vs sports798/840=95.0%; 30km/h208/210 vs210; 12054 vs174; Xu LQR & Seiffer Stanley 84/84 both vehicles; double loop64/120 vs111/120; completed+T95<=50ms 487/714=58.0%/85.0%; TableV Xu LQR RMSE.119/.106m T95.02/.02ms, Seiffer.086/.066, Matute.446/.183, Emirler.078/.122, Samak POP.077/.087, Yim LQR2.071/.095, Yim LQR4.072/.077, Samak PID.156/.262, Honda.067/.073 T95250.42/255.59ms 100% miss, Falcone.072/.065; steering Samak PID90 2.11deg pickup vs18.06deg sports reversal~0.50 vs6.63/s; paired RMSE Xu26/28 -10.3% Seiffer28/28 -25.3% Samak PID4/21 +33.0%; 15 timed-out finish-gate misses 7.225-7.642m/4.099-5.887m")
    print("  caveats Unity/NWH planar roads prescribed path/simulated states; pickup fixed stiffness vs sports speed-specific; oscillation only straight 4-14s; timing Unity Editor host; 3 reps fixed config; 10 controllers/2 vehicles/7 routes/4 speeds; no code/data release; not planner/CARLA0.9.16 closed-loop/B2D/fixed-rig6V/S5/LEAD; low-level controller validation watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
