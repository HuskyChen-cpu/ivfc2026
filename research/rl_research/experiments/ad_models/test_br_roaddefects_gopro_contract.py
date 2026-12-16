#!/usr/bin/env python3
"""CPU-only BR-RoadDefects-GoPro code-level/metadata/license contract check."""
from __future__ import annotations
import ast
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/br_roaddefects_gopro")
CODE = REPO / "code"


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "BR-RoadDefects-GoPro / Road Condition Scoring" and d["arxiv"] == "2612.18544"
    assert "v1" in d["version"] and "2026-12-11" in d["version"] and "17 pages" in d["version"]
    assert "cs.CV" in d["version"] and "Transportation Research Record" in d["version"]
    assert len(d["authors"]) == 10 and d["authors"][0] == "Régis Désiré Philippe De Bel" and d["authors"][-1] == "Raoni Florentino da Silva Teixeira"
    assert any("Nova Rota do Oeste" in a for a in d["affiliations"]) and any("Mato Grosso" in a for a in d["affiliations"])
    assert "arXiv nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "MIT" in d["license"]["repo"] and "CC BY 4.0" in d["license"]["repo"]
    assert d["code"]["available"] is True and d["code"]["verified"] is True
    assert d["code"]["commit"] == "f0097dae34338f5edf4d3406ece3474948e09c7f"
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["commit"] == "f0097dae34338f5edf4d3406ece3474948e09c7f"
    assert "Code MIT" in audit["repo_license"] and "CC BY 4.0" in audit["repo_license"]
    assert "2612.18544v1" in source and "f0097dae34338f5edf4d3406ece3474948e09c7f" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    lc = mr["learning_curve_Table2"]
    assert "0.468" in lc and "0.651" in lc and "0.642" in lc and "0.496" in lc and "8,000" in lc
    ens = mr["ensemble_Table3"]
    assert "0.637" in ens and "0.678" in ens and "+0.043" in ens and "+0.023" in ens and "+0.072" in ens
    km = mr["kilometer_Table4"]
    assert "6.6 points" in km and "4.0–9.4" in km and "88%" in km and "0.75" in km
    assert "0.32 vs 0.17" in km and "4.88 vs 4.00" in km and "2.07% vs 1.63%" in km
    rt = mr["runtime_transfer"]
    assert "146 ms" in rt and "0.002" in rt and "0.008" in rt and "r=0.97" in km

    # CPU code-level checks
    py_files = sorted(CODE.rglob("*.py"))
    assert len(py_files) == 38, len(py_files)
    total_lines = 0
    for p in py_files:
        src = p.read_text(errors="ignore")
        total_lines += src.count("\n") + 1
        ast.parse(src, filename=str(p))
    assert total_lines == 3525, total_lines
    cfg_files = sorted(list(CODE.rglob("*.yaml")) + list(CODE.rglob("*.yml")))
    assert len(cfg_files) == 8, len(cfg_files)
    for p in cfg_files:
        assert yaml.safe_load(p.read_text()) is not None, p
    assert "MIT License" in (CODE / "LICENSE").read_text() or "Permission is hereby granted" in (CODE / "LICENSE").read_text()
    req = (CODE / "requirements.txt").read_text()
    assert "ultralytics==8.4.166" in req and "rfdetr==1.11.0" in req
    assert "icm" in (CODE / "README.md").read_text().lower()

    sys.path.insert(0, str(CODE))
    from icm.index import compute, load_config, nivel_quantidade, nivel_trincamento  # noqa: E402
    cfg = load_config()
    r = compute(0, 5.0, remendos_km=4, cfg=cfg, ic_levels={
        "rocada": "bom", "drenagem": "bom", "sinalizacao_vertical": "pessimo",
        "sinalizacao_horizontal": {"eixo": "ausente", "bordo": "ausente"}})
    assert r["IP"] == 20 and r["IC"] == 50 and round(r["ICM"], 6) == 29
    assert r["condicao"] == "Bom" and not r["parcial"]
    t = cfg["thresholds"]
    assert [nivel_quantidade(n, t["panelas"]) for n in (0, 1, 2, 3, 5, 6)] == ["bom", "regular", "regular", "ruim", "ruim", "pessimo"]
    assert [nivel_trincamento(p, t["trincamento"]) for p in (0, 9.9, 10, 49.9, 50)] == ["bom", "regular", "ruim", "ruim", "pessimo"]
    try:
        compute(0, 0, 0, cfg=cfg, ic_levels={"rocada": "regular", "drenagem": "bom",
                                               "sinalizacao_vertical": "bom", "sinalizacao_horizontal": "bom"})
        raise AssertionError("expected roçada regular ValueError")
    except ValueError:
        pass
    r2 = compute(7, 60, remendos_km=7, cfg=cfg)
    assert r2["IP"] == 100 and r2["IC"] is None and r2["ICM"] == 70 and r2["parcial"] and r2["condicao_IP"] == "Péssimo"

    assert not list(CODE.rglob("*.pt")) and not list(CODE.rglob("*.pth")) and not list(CODE.rglob("*.jpg"))
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is True and comp["s7_candidate"] is False
    assert comp["road_infrastructure_perception"] is True and comp["license_declared"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    print("OK: BR-RoadDefects-GoPro code-level/metadata/license contract check (CPU only).")
    print("  arXiv 2612.18544v1 (2026-12-11, 17 pages/4 figures/4 tables, cs.CV; arXiv nonexclusive-distrib 1.0; submitted TRR; Nova Rota do Oeste/UFMT)")
    print("  repo raoni-teixeira/br-roaddefects-gopro commit f0097dae34338f5edf4d3406ece3474948e09c7f (2026-12-14); code MIT; dataset BR-RoadDefects-GoPro Zenodo record24990106 CC BY4.0 not downloaded; no weights; no GPU/CARLA")
    print("  CPU checks: 38 Python files/3,525 lines AST-pass; 8 YAML configs parse; tests/test_index.py contract 4/4 pass (BR365 IP20/IC50/ICM29 Bom, Table1A thresholds, roçada regular ValueError, no-IC partial IP100/ICM70/parcial); requirements ultralytics8.4.166/rfdetr1.11.0 read")
    print("  paper results: detection mAP50 0.468@500→0.651@8,000 plateau0.645@34,316 (3-seed0.642 vs0.651); crack mask AP50 0.340→0.496@2,000 plateau~0.50; ensemble+flip 0.678 vs YOLO26m0.637 (+0.043 95%CI+0.023–0.072); 41 held-out km IP MAE6.6 points (CI4.0–9.4), class match88%/weighted kappa0.75 after post hoc mask correction; pothole0.32 vs0.17/km, patch4.88 vs4.00/km, crack2.07% vs1.63%; RTX5000 Ada laptop146ms/frame~29s/km; cross-camera DNIT pothole AP50 0.002/0.008")
    print("  caveats road/pavement action-camera inspection only not AD planner/CARLA; camera/mount-specific; one concession highway mostly good/few potholes; IC not addressed; dataset/weights not downloaded; road-infrastructure perception watchlist; not S7 fixed-rig6V/S5; 未实测")


if __name__ == "__main__":
    main()
