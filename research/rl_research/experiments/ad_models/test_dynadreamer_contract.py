#!/usr/bin/env python3
"""CPU-only DynaDreamer paper/metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/dynadreamer")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "DynaDreamer" and d["arxiv"] == "2607.13410"
    assert "v3" in d["version"] and "2026-12-13" in d["version"] and "v1 2026-07-15" in d["version"]
    assert "v2 2026-09-11" in d["version"] and "14 pages" in d["version"] and "cs.RO" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 6 and d["authors"][0] == "Zhidong Wang" and d["authors"][-1] == "Chen Lv"
    assert any("Nanyang Technological University" in a for a in d["affiliations"])
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "NO public DynaDreamer code" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None and d["code"]["verified"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert "No DynaDreamer code" in audit["repo_license"]
    assert "paper-only" in audit["notes"].lower()
    assert "42%" in abstract and "40%" in abstract and "64×64" in abstract
    assert "0.79" in abstract and "0.57" in abstract and "0.85" in abstract
    assert "does not change" in abstract and "未实测" in abstract
    assert "2607.13410v3" in source and "CarDreamer" in source and "noncommercial" in source.lower()
    assert "does not change" in source and "未实测" in source

    mr = d["metrics_results"]
    tp = mr["task_performance_TableIV"]
    assert "0.79±0.04" in tp and "0.20±0.05" in tp and "641±15" in tp
    assert "0.57±0.02" in tp and "0.85±0.06" in tp and "STORM0.26±0.11" in tp or "STORM0.26" in tp
    assert "0.54±0.11" in tp and "+42%" in tp and "p=0.12" in tp and "p=0.30" in tp
    tr = mr["tracking_TableV"]
    assert "0.25±0.01m" in tr and "0.16±0.03" in tr and "0.48m" in tr
    wm = mr["wm_quality_TableVI"]
    assert "8.1±0.5" in wm and "10.6±1.4" in wm and "12.8±0.9" in wm and "<1dB" in wm
    pid = mr["parameter_id_TableVIII"]
    assert "0.19±0.02/0.17±0.01" in pid and "2.77±0.57/0.56±0.07" in pid
    cost = mr["cost_TableIX"]
    assert "24.45M" in cost and "3.38M" in cost and "5.0ms" in cost and "19.92M" in cost
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["world_model_adaptation"] is True and comp["license_declared"] is False
    assert "uses_cardreamer_carla" in comp and "0.9.15" in comp["uses_cardreamer_carla"]
    assert "watchlist" in comp["s7_role"] and "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    # Paper-only snapshot: metadata docs only, no code/weights/data
    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()
    assert len(audit["authors"]) == 6 and audit["paper_pages"] == 14 and audit["paper_tables"] == 9
    assert "CarDreamer" in audit["notes"] and "fixed-rig6V" in audit["notes"]

    print("OK: DynaDreamer paper/metadata/license contract check (CPU only).")
    print("  arXiv 2607.13410v3 (v1 2026-07-15/v2 2026-09-11/v3 2026-12-13, 14 pages/9 tables/7 figures, cs.RO; arXiv nonexclusive-distrib 1.0; no venue; NTU Singapore)")
    print("  paper-only: no DynaDreamer repo/code/checkpoints/data (GitHub search 0); built on CarDreamer CARLA0.9.15 (separate noncommercial repo audited Round 214); no local execution")
    print("  method STORM WM + physics-informed neural-ODE encoder/tire model/7-param single-track chassis head context (training-only reference params) via AdaLN, ODE refresh in imagination, optional hazard shield")
    print("  results TableIV success S1 0.79/0.57(S2 Fusorosa bus)/0.85(S3 Microlino) vs STORM0.54/0.26/0.75 (avg +42%, 32% w/o shield); 24.45M params/5.0ms RTX5090")
    print("  caveats privileged 64x64 BEV+2D continuous action Town03 tasks, WM zero-shot KL not lower, Microlino seed overlap, no real-vehicle/B2D/fixed-rig6V/S5; cross-embodiment dynamics watchlist; 未实测")


if __name__ == "__main__":
    main()
