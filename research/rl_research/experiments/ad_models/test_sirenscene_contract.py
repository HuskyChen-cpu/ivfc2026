#!/usr/bin/env python3
"""CPU-only SirenScene paper-only metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/sirenscene")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "SirenScene" and d["arxiv"] == "2612.06567"
    assert "v1" in d["version"] and "2026-12-03" in d["version"] and "cs.CV" in d["version"]
    assert "26 pages" in d["version"] and "6 figures" in d["version"] and "17 tables" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert d["license"]["paper"] == "arXiv nonexclusive-distrib 1.0"
    assert "paper-only" in d["license"]["repo"] and "0" in d["license"]["repo"]
    assert "released code" in d["license"]["repo"]
    assert len(d["authors"]) == 7 and d["authors"][0] == "Yang Chen" and d["authors"][-1] == "Zilin Bian"
    assert any("Rochester Institute of Technology" in a for a in d["affiliations"])
    assert any("University of Macau" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False and d["code"]["repo"] is None and d["code"]["commit"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] == 26 and audit["paper_tables"] == 17 and audit["paper_figures"] == 6
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "2612.06567v1" in source and "GitHub search 0" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "1,160" in mr["abstract_headline"] and "Delta_activation = -0.004" in mr["abstract_headline"]
    assert "[-0.026, 0.017]" in mr["abstract_headline"] and "0.30-0.72" in mr["abstract_headline"]
    assert "L0 0.082" in mr["yielding_results"] and "L3 0.084" in mr["yielding_results"]
    assert "0.33 [0.20,0.46]" in mr["yielding_results"] and "4-27%" in mr["yielding_results"]
    assert "7% (SkyReels-V2 1.3B) to 57% (LTX-2.5)" in mr["yielding_results"]
    assert "85%" in mr["visual_plausibility"] and "70%" in mr["visual_plausibility"]
    assert "14%" in mr["visual_plausibility"] and "100%" in mr["visual_plausibility"]
    assert "3 clips for collision" in mr["physical_consistency"] and "2 for interpenetration" in mr["physical_consistency"]
    assert "27/340=0.079" in mr["physical_consistency"]
    assert "-0.006" in mr["robustness"] and "-0.015" in mr["robustness"] and "-0.09" in mr["robustness"]
    assert "586 s" in mr["cost"] and "477 s" in mr["cost"] and "313 s" in mr["cost"]
    assert "4.5-57 min/clip" in mr["cost"] and "19-73 GB" in mr["cost"]
    assert "signal omission" in mr["failure_modes"] and "signal hallucination" in mr["failure_modes"]
    assert "emergency identity failure" in mr["failure_modes"] and "blocking slowdown" in mr["failure_modes"]
    assert d["compatibility"]["code_available"] is False and d["compatibility"]["video_world_model_eval"] is True
    assert "watchlist" in d["compatibility"]["s7_role"] and "does not change" in d["compatibility"]["s7_role"]
    assert "no S5" in d["compatibility"]["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: SirenScene paper-only metadata/license contract check (CPU only).")
    print("  arXiv 2612.06567v1 (2026-12-03, cs.CV, 26 pages/6 figures/17 tables; arXiv nonexclusive-distrib 1.0; RIT/CVS Health/NYU/Univ Macau/CityU HK; no venue)")
    print("  paper-only: no code/data/project URL on abs/HTML/PDF (PDF mentions released code without link); GitHub search 0 (2026-12-16); snapshot 4 files; no code/weights/data; no GPU/CARLA")
    print("  benchmark: 8 CARLA scenarios S1-S8, dashcam V1+chase V2, conditions L0 no EMV/L1 off/L2 lights/L3 lights+siren matched L1-L3 first frame/prompt only signal clause; 45 frames/58 prompts/10 open-weight I2V models×2 seeds=1,160 videos 4.0-7.9s; map-grounded reconstruction (SAM2/Metric3D/DROID-SLAM/CenterTrack/Kalman/SegFormer/CLIP+HSV); visual plausibility/traffic realism/physical consistency metrics; scripted CARLA78 clips/270 vehicles validation84% onset within0.75s, positive control15 pairs, SUMO-CARLA refs102+75")
    print("  results (paper): chase pooled strict yielding L0 0.082/L1 0.087/L2 0.097/L3 0.084 vs scripted CARLA ref0.33[0.20,0.46]; Delta_activation -0.004 95%CI[-0.026,0.017]; L3 response within0.5-3.0s 4-27% vs51%; lane clear final second 7-57% vs51%; presence>=85%, identity>=70%, L3 flashing14% LTX-2.5/Wan2.2 A14B vs100% Cosmos-Predict2, compliance0.30-0.72; 3 collision+2 interpenetration flags; third seed-0.006/dashcam-0.015/coverage lower bound27/340=0.079; evaluator586s/video RTX PRO 6000, generation4.5-57min/clip VRAM19-73GB")
    print("  caveats video world-model benchmark over external models on CARLA scenarios, not AD planner/CARLA closed-loop/fixed-rig6V/6x2/B2D/S5 work-zone; no code/data; silent videos siren only text; reconstruction/coverage caveats; world-model eval/safety-scenario watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
