#!/usr/bin/env python3
"""CPU-only AD as Physical AI Coach paper/metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/ad_coach")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "AD as Physical AI Coach" and d["arxiv"] == "2612.14212"
    assert "v1" in d["version"] and "2026-12-09" in d["version"] and "7 pages" in d["version"]
    assert "cs.HC" in d["version"] and "cs.RO" in d["version"]
    assert "SMC 2026" in d["venue"] and "10.1109/SMC63593.2026.11788824" in d["venue"]
    assert d["authors"] == ["Makoto Suminaka", "Hiroshi Yasuda", "Jonathan Y. Goh", "Michael Thompson", "John Subosits"]
    assert any("Toyota Research Institute" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"] and "IEEE" in d["license"]["paper"]
    assert "NO public repo/code/weights/data" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None and d["code"]["verified"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert "no public AD Coach code" in audit["repo_license"]
    assert "paper-only" in audit["notes"].lower()

    mr = d["metrics_results"]
    op = mr["overall_performance"]
    assert "11.95%" in op and "12.94" in op and "3.27%" in op and "20.25" in op
    assert "16.43%" in op and "19.70" in op and "8.21%" in op and "23.21" in op
    assert "20.79%" in op and "15.50" in op and "12.98%" in op and "19.09" in op
    vc = mr["vehicle_control"]
    assert "0.32 SD0.60" in vc and "0.42 SD0.67" in vc and "1.61 SD0.35" in vc and "1.88 SD0.39" in vc
    assert "1.71 SD0.17" in vc and "2.06 SD0.45" in vc and "300/400 m" in vc
    sub = mr["subjective"]
    assert "12.71 SD2.07" in sub and "9.79 SD3.03" in sub and "17.25±1.71" in sub and "5.00±8.00" in sub
    assert "1.44±0.52" in sub and "0.44±0.43" in sub
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "2612.14212v1" in source and "paper-only" in source and "does not change" in source

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False
    assert comp["human_factors_embodied_learning"] is True and comp["license_declared"] is False
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()
    assert audit["paper_pages"] == 7 and audit["paper_tables"] == 2 and audit["paper_figures"] == 10

    print("OK: AD as Physical AI Coach paper/metadata/license contract check (CPU only).")
    print("  arXiv 2612.14212v1 (2026-12-09, 7 pages/10 figures/2 tables, cs.HC/cs.RO; arXiv nonexclusive-distrib 1.0 + ©2026 IEEE; IEEE SMC 2026 DOI 10.1109/SMC63593.2026.11788824; Toyota Research Institute)")
    print("  paper-only: no public AD Coach repo/code/weights/data (GitHub title search 0; no code/data URL); N=8 human-subject pilot not released; no GPU/CARLA")
    print("  method Toyota GR Yaris AD race car nonlinear MPC Fiala tire near limits, Fuji Speedway skidpad 26.8s benchmark, N=8 (4/group) males intermediate skill, Target 10-min AD ride-along vs Control video, no inferential stats")
    print("  results gap closing immediate Eval Target11.95%±12.94 vs Control3.27%±20.25; Retention16.43%±19.70 vs8.21%±23.21; reverse transfer20.79%±15.50 vs12.98%±19.09; S1 peak lat accel+0.42 vs+0.06; trajectory exploration1.61/1.88 vs0.86/0.90; NASA-TLX overall12.71 vs9.79, physical17.25 vs5.00; satisfaction1.44 vs0.44")
    print("  caveats N=8 pilot/no statistical significance claims/all male intermediate skill/short retention/closed track; no code/data; human-factors/AD teaching watchlist; not planner/CARLA/S7 fixed-rig6V/S5; 未实测")


if __name__ == "__main__":
    main()
