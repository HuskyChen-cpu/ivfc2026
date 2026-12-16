#!/usr/bin/env python3
"""CPU-only distributional neural CBF paper-only metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/neural_cbf")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Distributional Neural CBF Safety Filter" and d["arxiv"] == "2612.23407"
    assert "v1" in d["version"] and "2026-12-14" in d["version"] and "cs.RO" in d["version"] and "cs.LG" in d["version"]
    assert "31 pages" in d["version"] and "5 tables" in d["version"] and "6 figures" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "paper-only" in d["license"]["repo"] and "returns 0" in d["license"]["repo"]
    assert len(d["authors"]) == 4 and d["authors"][0] == "Gilbert Bahati" and d["authors"][-1] == "Eric M. Wolff"
    assert any("General Motors" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only metadata snapshot (4 files)" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] == 31 and audit["paper_tables"] == 5 and audit["paper_figures"] == 6
    assert "nonexclusive-distrib 1.0" in audit["paper_license"]
    assert "2612.23407v1" in source and "WOSAC" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "Unfiltered 56.8/132.2/7.654" in mr["table1_synthetic"]
    assert "Ours q=0.001 1372.7/35.1/3.413/0.73/155.7/565" in mr["table1_synthetic"]
    assert "Naive q=0.01 0.4/0.2/0.017/0.00/1.2/565" in mr["table1_synthetic"]
    assert "MC nominal 454.2/18.6/4.926/0.39/156.3/2732" in mr["table1_synthetic"]
    assert "Unfiltered SMART: realism .768" in mr["table2_wosac"]
    assert "collisions all 1.67% (-63.3%) / car-car 0.047% (-98.5%) / car 0.524% (-85.4%) / ped 19.78% (-0.41%) / bike 11.11% (-0.70%)" in mr["table2_wosac"]
    assert "zero-shot" in mr["table2_wosac"].lower() and "0.114" in mr["table2_wosac"]
    assert "Ours q=0.001 alpha0.2 232.1" in mr["table3_alpha_sweep"]
    assert "q=0.001 1530" in mr["table4_policy_transfer"] and "control" in mr["table4_policy_transfer"].lower()
    assert "R4 R3+map (Ours) 1.72" in mr["table5_ablation"]
    assert "vehicle-vehicle collisions" in mr["limits"] and "pedestrians/cyclists unfiltered" in mr["limits"]
    assert "no public code/weights/data" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["s7_candidate"] is False
    assert comp["safety_filter"] is True and comp["neural_cbf"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"] and "pedestrians/cyclists unfiltered" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: Distributional Neural CBF paper-only metadata/license contract check (CPU only).")
    print("  arXiv 2612.23407v1 (2026-12-14, cs.RO/cs.LG; PDF 31 pages/5 tables/6 figures; arXiv nonexclusive-distrib 1.0; General Motors/Caltech; no venue/comments)")
    print("  paper-only: no code/data/project URL; GitHub search 0 on 2026-12-16; snapshot 4 metadata files; no weights/data; no WOSAC/SMART/CAT-K/GPU/CARLA")
    print("  method: distributional neural CBF safety filter for stochastic IL driving policies via quantile regression (pinball loss) on q-quantile of future min safety margin; full quantile grid/categorical barrier + fair bootstrap; filtered rollout actions satisfying B(F(x,u),q)>=rho B(x,q); synthetic circular tracks + WOSAC validation (SMART/CAT-K); WOSAC barrier q=0.01 120 bins [-5,10]m, 0.5s/2Hz T=16, h min signed polygon distance to 16 nearest vehicles within 50m cap 10m, vehicle-vehicle pairs only/peds-cyclists unfiltered")
    print("  results (paper): Table1 synthetic unfiltered collisions56.8 km/event -> Ours q=0.001 1372.7 (24x), L2 667.6, MAP+L2 721.5, naive q=0.01 0.4 constant intervention, MC nominal454.2/2732ms/pessimistic1793.4/3533ms; Table2 WOSAC SMART all collisions4.56%->1.67% (-63.3%), car-car3.15%->0.047% (-98.5%), ped19.86->19.78%, bike11.18->11.11%, realism.768->.771, minADE1.307->1.328, interventions0.78%; zero-shot CAT-K all3.17->1.90/car-car1.50->0.114; Table4 transfer q0.001 1530 vs L2 668/fine-tune control428->3213; Table5 R4 Ours all1.72/car-car0.052/interventions0.77%")
    print("  caveats only related fine-tuned policy transfer; off-road/hard-brake tradeoffs; WOSAC component/minADE regressions; self-play all actors vs ego-only deployment gap; vehicle-only barrier (ped/bike unfiltered ~19.8%/11.1%), WOSAC validation only; paper-only no code/weights/data; not planner/CARLA0.9.16/B2D/fixed-rig6V/S5/LEAD; safety-filter/safe-control watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
