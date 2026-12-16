#!/usr/bin/env python3
"""CPU-only Taming Uncertainty paper-only metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/taming_uncertainty")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"].startswith("Sensitivity-based uncertainty taming") and d["arxiv"] == "2612.19361"
    assert "v1" in d["version"] and "2026-12-11" in d["version"] and "cs.SE" in d["version"]
    assert "12 pages" in d["version"] and "10 figures" in d["version"] and "1 table" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"] and "©2025 IEEE" in d["version"]
    assert "2025 IEEE Conference on Software Testing" in d["venue"]
    assert "10.1109/ICST62969.2025.10989034" in d["venue"]
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"] and "©2025 IEEE" in d["license"]["paper"]
    assert "paper-only" in d["license"]["repo"] and "0" in d["license"]["repo"]
    assert len(d["authors"]) == 5 and d["authors"][0] == "Selma Grosse" and d["authors"][-1] == "Cristinel Mateis"
    assert any("DENSO AUTOMOTIVE" in a for a in d["affiliations"])
    assert any("AIT Austrian Institute of Technology" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False and d["code"]["repo"] is None and d["code"]["commit"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] == 12 and audit["paper_tables"] == 1 and audit["paper_figures"] == 10
    assert "10.1109/ICST62969.2025.10989034" in audit["paper_venue"]
    assert "2612.19361v1" in source and "GitHub title search 0" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "only 2 are explicit" in mr["sensitivity_analysis"] and "8 are implicit" in mr["sensitivity_analysis"]
    assert "Constrained Imp&Exp" in mr["sensitivity_analysis"]
    assert "Halton ~16%" in mr["rq1_effectiveness"] and "GLIS Explore ~19%" in mr["rq1_effectiveness"]
    assert "CE ~24%" in mr["rq1_effectiveness"] and "p=0.437" in mr["rq1_effectiveness"]
    assert "GLIS Exploit ~34%" in mr["rq1_effectiveness"] and "p=0.10" in mr["rq1_effectiveness"]
    assert "Halton" in mr["rq1_diversity"] and "CE" in mr["rq1_diversity"]
    assert "34% to 17%" in mr["rq2_effectiveness"] and "p=0.23" in mr["rq2_effectiveness"]
    assert "p>0.65" in mr["rq2_effectiveness"] and "p=0.32" in mr["rq2_effectiveness"]
    assert "p<=0.006" in mr["rq2_effectiveness"]
    assert "single highway cut-out scenario" in mr["threats_limits"]
    assert "10 repetitions" in mr["threats_limits"] and "CARLA stochastic" in mr["threats_limits"]
    assert "emergency braking" in mr["threats_limits"]
    assert d["compatibility"]["code_available"] is False
    assert d["compatibility"]["scenario_testing_methodology"] is True
    assert d["compatibility"]["carla_sbt_research"] is True
    assert "watchlist" in d["compatibility"]["s7_role"] and "does not change" in d["compatibility"]["s7_role"]
    assert "no S5" in d["compatibility"]["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: Taming Uncertainty paper-only metadata/license contract check (CPU only).")
    print("  arXiv 2612.19361v1 (2026-12-11, cs.SE, 12 pages/10 figures/1 table; accepted 2025 IEEE ICST DOI 10.1109/ICST62969.2025.10989034; arXiv nonexclusive-distrib 1.0 + PDF footer ©2025 IEEE personal-use; DENSO AUTOMOTIVE/AIT)")
    print("  paper-only: no code/data URL on abs/HTML/PDF; GitHub title search 0 (2026-12-16); snapshot 4 files; no code/weights/data; no GPU/CARLA")
    print("  method: sensitivity-based uncertainty taming for SBT critical scenario generation (Scenic logical scenario + VerifAI sampler + CARLA + RTAMT RSS STL); explicit/implicit/simulator uncertainty; Halton exploration -> IG sensitivity analysis -> fix high-impact implicit params Constrained Imp -> explicit IG -> fix low-impact explicit params Constrained Imp&Exp; highway cut-out 3 vehicles; samplers Halton/CE/GLIS Explore(15,15)/GLIS Exploit(0.1,0.5); 4×3 variants×10 reps×100 sims=120 runs~33.3h RTX3080/i7/32GB")
    print("  results (paper): top-10 RSS-impact params only2 explicit/8 implicit; RQ1 Base vs Constrained Imp Halton~16% vs lower(p<0.05 large), GLIS Explore~19% vs lower(p<0.05 large), CE~24% vs marginal lower(p0.437 small), GLIS Exploit~34% Constrained Imp vs Base slightly higher(p0.10 large); diversity drops all samplers; RQ2 Imp&Exp GLIS Exploit drops34%→17%(p<0.05 large), CE/GLIS Explore unchanged(p>0.65 negligible), exploitative>explorative(p<=0.006 large); threats single highway cut-out/3 vehicles/RSS/10 reps/constant fixing/CARLA stochasticity")
    print("  caveats SBT/CSI methodology on single highway cut-out scenario, not AD planner/CARLA0.9.16 closed-loop/fixed-rig6V/6x2/B2D0.0.4/S5 work-zone/LEAD; no code/weights/data; scenario testing/critical-scenario watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
