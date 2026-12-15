#!/usr/bin/env python3
"""CPU-only ACTA paper/repo/CARLA-controller snapshot check."""
from __future__ import annotations
import ast
import csv
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/acta")
CODE = REPO / "code"
CARLA = CODE / "carla_overtake"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "ACTA" and d["arxiv"] == "2612.22550"
    assert "v1" in d["version"] and "2026-12-14" in d["version"] and "32 pages" in d["version"]
    assert "10 figures" in d["version"] and "cs.RO" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 6 and d["authors"][0] == "Davide Risi" and d["authors"][-1] == "Dario Piga"
    assert any("SUPSI" in a for a in d["affiliations"])
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "README declares MIT" in d["license"]["repo"] and "no root LICENSE" in d["license"]["repo"]
    assert d["code"]["available"] is True
    assert d["code"]["repo"] == "https://github.com/my-rice/acta-agentic-control"
    assert d["code"]["commit"] == audit["commit"] == "7ff1281db9d8d8044e7b10451973fb125361d368"
    assert d["code"]["files"] == 328 and audit["repo_files"] == 328
    assert d["code"]["bytes"] == 104584865 and audit["repo_bytes"] == 104584865
    assert d["code"]["verified"] is True and audit["repo_verified"] is True
    assert d["weights"]["downloaded"] is False
    assert "30.8" in abstract and "44.9" in abstract and "CARLA 0.9.16" in abstract
    assert "no root LICENSE" in source and "CARLA 0.9.16" in source and ("no S5" in source or "not S5" in source)
    assert "CC BY 4.0" in source

    m = d["metrics"]
    fast = m["fast_driver_final_paper_table5"]
    assert fast["finish_s"] == 30.8 and fast["mean_speed_mps"] == 11.41 and fast["min_ttc_s"] == 3.78
    cautious = m["cautious_driver_final_paper_table5"]
    assert cautious["finish_s"] == 44.9 and cautious["mean_speed_mps"] == 7.84 and cautious["min_ttc_s"] == 4.63
    ho = m["held_out_routes_table6"]
    assert ho["fast"]["finish_s"] == 46.0 and ho["fast"]["overtakes"] == "3/4"
    assert ho["cautious"]["finish_s"] == 107.3 and ho["cautious"]["overtakes"] == "3/5"
    r = m["repo_master_baseline_check"]
    assert "21" in r["params"] and "18 >= 1.5*acc_safe_d 15" in r["params"]
    assert "39.6" in r["results_tsv_baseline"] and "0.1815" in r["results_tsv_baseline"]
    assert "39.5" in r["discrepancy"] and "0.1859" in r["discrepancy"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is True and comp["carla_controller_tuning"] is True
    assert comp["work_zone"] is False and comp["code_available"] is True
    assert comp["agentic_controller_tuning"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    # Snapshot/code/CPU check
    tree = [l for l in (REPO / "repo_tree.txt").read_text().splitlines() if l.strip()]
    assert len(tree) == 328
    assert "7ff1281db9d8d8044e7b10451973fb125361d368" in (REPO / "commits.txt").read_text()
    assert "ACTA CARLA snapshot CPU check OK" in (REPO / "cpu_check_output.txt").read_text()
    for rel in ["README.md", "carla_overtake/README.md", "carla_overtake/PROGRAM.md",
                "carla_overtake/agent.py", "carla_overtake/agent_prompt.md", "carla_overtake/model.py",
                "carla_overtake/prepare.py", "carla_overtake/train.py", "carla_overtake/test.py",
                "carla_overtake/params/planner_params.json", "carla_overtake/params/mpc_params.json",
                "carla_overtake/records/iter_000.json", "carla_overtake/records/test_01.json",
                "carla_overtake/results.tsv", "carla_overtake/test_results.tsv",
                "carla_overtake/stack/mpc_params.py", "carla_overtake/stack/mpc_controller.py",
                "carla_overtake/stack/path_planner.py", "carla_overtake/stack/carla_interface.py",
                "carla_overtake/stack/simulator.py", "paper/carla_overtake_data.py"]:
        assert (CODE / rel).is_file(), rel
    pyproject = (CARLA / "pyproject.toml").read_text()
    assert 'requires-python = ">=3.10,<3.13"' in pyproject and "carla==0.9.16" in pyproject
    assert "anthropic>=1.0" in pyproject and "scipy>=1.10" in pyproject
    readme = (CODE / "README.md").read_text()
    assert "## License" in readme and "MIT" in readme
    assert not (REPO / "code/LICENSE").exists()
    assert "claude-opus-5" in (CARLA / "agent.py").read_text()
    assert "ANTHROPIC_API_KEY" in (CARLA / "README.md").read_text()

    pp = json.loads((CARLA / "params/planner_params.json").read_text())
    mp = json.loads((CARLA / "params/mpc_params.json").read_text())
    assert len(pp) == 12 and len(mp) == 9
    assert pp["trigger_dist"] >= 1.5 * pp["acc_safe_d"]
    src = (CARLA / "stack/mpc_params.py").read_text()
    bounds = None
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "MPC_PARAM_BOUNDS" for t in node.targets):
            bounds = ast.literal_eval(node.value)
    assert bounds and len(bounds) == 9
    for k, v in mp.items():
        assert bounds[k][0] <= float(v) <= bounds[k][1]
    with (CARLA / "results.tsv").open() as f:
        rr = list(csv.DictReader(f, delimiter="\t"))
    with (CARLA / "test_results.tsv").open() as f:
        tr = list(csv.DictReader(f, delimiter="\t"))
    assert rr[0]["race_time_s"] == "39.6" and rr[0]["overtakes"] == "2" and rr[0]["collisions"] == "0"
    assert tr[0]["status"] == "pass" and tr[0]["collisions"] == "0"
    it = json.loads((CARLA / "records/iter_000.json").read_text())
    assert it["scenario"]["carla_map"] == "Town01" and it["scenario"]["n_slow_vehicles"] == 2
    assert abs(it["metrics"]["race_time_s"] - 39.6) < 0.05 and it["metrics"]["finish_reached"] == 1.0

    print("OK: ACTA paper/repo/CARLA-controller snapshot check (CPU only).")
    print("  arXiv 2612.22550v1 (2026-12-14, 32 pages/10 figures, cs.RO/cs.AI/eess.SY; CC BY 4.0; no venue; SUPSI/IDSIA/Politecnico di Milano)")
    print("  code: my-rice/acta-agentic-control commit 7ff1281... (328 files/104,584,865 bytes); README declares MIT, NO root LICENSE file")
    print("  32-file snapshot; carla_overtake Python>=3.10,<3.13 carla==0.9.16 anthropic>=1.0 scipy; default claude-opus-5 + ANTHROPIC_API_KEY")
    print("  CARLA Town01 spawn20->30, 2 slow cars, dt0.1, seed0; 21 bounded params (12 planner + 9 MPC), invariant trigger_dist18>=1.5*acc_safe15")
    print("  paper fast finish 39.5->30.8s(-22%)/mean11.41/TTC3.78/first pass4.2s; cautious 39.5->44.9s(+14%)/mean7.84/TTC4.63/first pass25.8s")
    print("  held-out fast 515m/4veh/3-of-4/finish46.0s/TTC3.26; cautious 836m/5veh/3-of-5/finish107.3s/TTC3.67; no contact")
    print("  CPU check: baseline record/results 39.6s/0.1815 vs paper 39.5s/0.185 (rerun 0.1859); final sessions on branches paper/fast, paper/cautious")
    print("  controller tuning not 6V planner; CARLA0.9.16 + Claude API needed; single campaigns; no S7 fixed-rig/S5; watchlist; 未实测")


if __name__ == "__main__":
    main()
