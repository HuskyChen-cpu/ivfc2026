#!/usr/bin/env python3
"""CPU-only OverDrive paper/repo/core-contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/overdrive")
CODE = REPO / "code"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "OverDrive" and d["arxiv"] == "2612.13518"
    assert "v1" in d["version"] and "2026-12-08" in d["version"] and "17 pages" in d["version"]
    assert "17 figures" in d["version"] and "4 tables" in d["version"] and "cs.LG" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 6 and d["authors"][0] == "Jianxin Zhao" and d["authors"][4] == "Jon Crowcroft"
    assert any("Karlsruhe Institute of Technology" in a for a in d["affiliations"])
    assert any("University of Cambridge" in a for a in d["affiliations"])
    assert "nonexclusive" in d["license"]["paper"] and "Apache-2.0" in d["license"]["repo"]
    assert d["code"]["available"] is True
    assert d["code"]["repo"] == "https://github.com/jzstark/OverDrive-Serving"
    assert d["code"]["commit"] == audit["commit"] == "04c547f1340378baaf5d73b31b051a353199381f47fa3be69bd29e4ee0096867"
    assert d["code"]["files"] == 489 and audit["repo_files"] == 489
    assert d["code"]["bytes"] == 10976031 and audit["repo_bytes"] == 10976031
    assert d["code"]["verified"] is True and audit["repo_verified"] is True
    assert d["weights"]["downloaded"] is False and d["weights"]["verified"] is False
    assert audit["repo_license"] == "Apache-2.0 (root LICENSE)"
    assert "19 passed" in audit["local_code_run"] and "19 passed" in d["code"]["local_code_run"]
    assert "1.5–1.9×" in abstract and "1.20×" in abstract and "1.41×" in abstract and "49–63%" in abstract
    assert "19 passed" in source and "Apache-2.0" in source and "CARLA 0.9.15" in source
    assert "no S5" in source or "not S5" in source

    m = d["metrics"]
    assert "1.5-1.9x" in m["single_frame_speedups"]["four_original_programs"]
    assert "1.20x" in m["single_frame_speedups"]["over_flashdrive_expert_alpamayo"]
    imp = m["single_frame_speedups"]["impromptu_engine_pairs_table2"]
    assert "849 ms -> 499 ms (1.70x)" in imp["vLLM_tuned_ngram"]
    assert "1268 ms -> 521 ms (2.44x)" in imp["TensorRT_LLM_1.2.1"]
    fr = m["freshness"]
    assert "3%" in fr["abstract"] and "49-63%" in fr["abstract"]
    assert "55-63%" in fr["minddrive_300ms_budget"] and "2-3%" in fr["minddrive_300ms_budget"]
    assert "11-13" in fr["alpamayo_5Hz"] and "2.03 cm" in fr["alpamayo_5Hz"]
    cl = m["closed_loop_motivation"]["minddrive_six_bench2drive_routes_carla"]
    assert "79->60" in cl and "2->5" in cl
    sr = m["search_and_overhead"]
    assert "5.69e18" in sr["safeauto_space"] and "9.2 h" in sr["safeauto_space"]
    assert "1074 ms" in sr["query_budget_comparison"] and "1604 ms" in sr["query_budget_comparison"]
    assert "29-38%" in sr["vs_smac"] and "1.41x" in sr["vs_smac"]
    assert "11-417 us/frame" in sr["online_overhead"]
    assert "1,894 lines" in sr["code_size_paper"]
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is True and comp["work_zone"] is False
    assert comp["code_available"] is True and comp["serving_efficiency"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    # Snapshot/code/CPU-test checks
    tree = [l for l in (REPO / "repo_tree.txt").read_text().splitlines() if l.strip()]
    assert len(tree) == 489
    assert "04c547f1340378baaf5d73b31b051a353199381f47fa3be69bd29e4ee0096867" in (REPO / "commits.txt").read_text()
    assert "19 passed" in (REPO / "cpu_test_output.txt").read_text()
    assert "Apache License" in (CODE / "LICENSE").read_text()
    pyproject = (CODE / "overdrive/pyproject.toml").read_text()
    assert 'requires-python = ">=3.8"' in pyproject and "dependencies = []" in pyproject
    for rel in [
        "overdrive/overdrive/analyzer.py", "overdrive/overdrive/planner.py",
        "overdrive/overdrive/qualifier.py", "overdrive/overdrive/executor.py",
        "overdrive/overdrive/runtime.py", "overdrive/overdrive/delivery.py",
        "overdrive/overdrive/worker.py", "overdrive/tests/test_core.py",
        "overdrive/examples/minddrive/container.json", "overdrive/examples/simlingo/spec.json",
        "scripts/streaming/program_descriptions/simlingo.json",
        "scripts/streaming/program_descriptions/minddrive.json",
        "adapters/simlingo/streaming.py", "adapters/minddrive/l1.py",
    ]:
        assert (CODE / rel).is_file(), rel
    assert "every-m" in (CODE / "overdrive/overdrive/planner.py").read_text()
    assert "upper_bound" in (CODE / "overdrive/overdrive/qualifier.py").read_text()
    assert len([p for p in CODE.rglob("*") if p.is_file()]) >= 60

    print("OK: OverDrive paper/repo/core-contract check (CPU only).")
    print("  arXiv 2612.13518v1 (2026-12-08, 17 pages/17 figures/4 tables, cs.LG; arXiv nonexclusive-distrib 1.0; no venue; KIT/Cambridge)")
    print("  code Apache-2.0: jzstark/OverDrive-Serving commit 04c547f... (2026-12-08, 489 files/10,976,031 bytes); snapshot 65 files + tree + CPU test")
    print("  core pytest overdrive/tests/test_core.py: 19 passed in 18.00s (CPU only); core Python>=3.8 zero third-party deps")
    print("  serving/search/runtime for 5 VLM driving programs (SimLingo/MindDrive/Impromptu/SafeAuto/Alpamayo) on one RTX 4090; per-program envs/checkpoints not downloaded")
    print("  single-frame 1.5-1.9x / 1.20x over FlashDrive / streams 1.6-2.4x; Impromptu vLLM 849->499ms, TRT 1268->521ms; freshness <=3%->49-63%")
    print("  CARLA stale-plan motivation: MindDrive six B2D routes age 0->500ms DS 79->60, collisions 2->5; CARLA 0.9.15 upstream, not S7 6V+radar/S5")
    print("  not planner; no S7 fixed-rig 6V+radar/CARLA0.9.16 integration; serving-freshness watchlist; 未实测 (except 19 CPU core tests)")


if __name__ == "__main__":
    main()
