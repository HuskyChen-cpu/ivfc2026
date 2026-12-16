#!/usr/bin/env python3
"""CPU-only R2V-LiDARGen paper/project-page-repo contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/r2v_lidargen")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "R2V-LiDARGen" and d["arxiv"] == "2612.14275"
    assert "v2" in d["version"] and "2026-12-10" in d["version"] and "v1" in d["version"] and "2026-12-09" in d["version"]
    assert "9 pages" in d["version"] and "cs.CV" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"] and "IEEE" in d["license"]["paper"]
    assert len(d["authors"]) == 6 and d["authors"][0] == "Runyi Huang" and d["authors"][-1] == "Keqiang Li"
    assert any("Tsinghua" in a for a in d["affiliations"])
    assert "NO LICENSE" in d["license"]["repo"] and "static" in d["license"]["repo"].lower()
    assert d["code"]["available"] is False and d["code"]["verified"] is True
    assert d["code"]["repo"] == "https://github.com/runyih/r2v_lidargen"
    assert d["code"]["commit"] == "87cab8c5d2952d2303985d8ac28e92edbf845ed2"
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is True and audit["repo_link"] == "https://github.com/runyih/r2v_lidargen"
    assert audit["commit"] == "87cab8c5d2952d2303985d8ac28e92edbf845ed2"
    assert "NO LICENSE" in audit["repo_license"] and "project page" in audit["repo_license"].lower()

    mr = d["metrics_results"]
    t1 = mr["main_TableI"]
    assert "1.7035" in t1 and "0.0546" in t1 and "2.4034e-5" in t1
    assert "1.7482" in t1 and "2.4456" in t1 and "2.56%" in t1 and "30.34%" in t1
    t2 = mr["view_wise_TableII"]
    assert "1.7448/1.0199/1.0439/2.0675/2.0671/2.3795/1.0239" in t2
    assert "2.0004/1.9591" in t2
    t3 = mr["ablation_TableIII"]
    assert "1.7935" in t3 and "2.5489" in t3 and "2.4398" in t3 and "1.7035/11.4176/0.4004" in t3
    assert "5.28%" in t3 and "49.63%" in t3 and "43.22%" in t3
    assert "PointPillars" in mr["downstream"] and "no quantitative" in mr["downstream"].lower()
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "2612.14275v2" in source and "87cab8c5d2952d2303985d8ac28e92edbf845ed2" in source and "does not change" in source

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False
    assert comp["lidar_generation_synthesis"] is True and comp["license_declared"] is False
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()
    assert audit["paper_pages"] == 9 and audit["paper_tables"] == 3 and audit["paper_figures"] == 5

    print("OK: R2V-LiDARGen paper/project-page repo contract check (CPU only).")
    print("  arXiv 2612.14275v2 (v2 2026-12-10/v1 2026-12-09, 9 pages/3 tables/5 figures, cs.CV; arXiv nonexclusive-distrib 1.0 + IEEE submission notice; Tsinghua)")
    print("  repo runyih/r2v_lidargen static project page only (README/index/assets paper+media), NO LICENSE, commit 87cab8c5d2952d2303985d8ac28e92edbf845ed2; no code/weights/data; R2V-Dataset not downloaded; no GPU/CARLA")
    print("  method roadside-to-vehicle generative LiDAR: geometry-aware pseudo-images + tracked foreground densification + P2C-Adapter latent alignment + vehicle-domain ImageToLidar prior fine-tuning; inference only roadside+target transform")
    print("  results TableI CD1.7035/JSD0.0546/MMD2.4034e-5 vs RS2AD-LiDAR1.7482/0.1430/3.14e-4 and adapted RangeLDM2.4456/0.0627/3.0947e-5; CD -2.56%/-30.34%; TableIII ablation no fg +5.28% CD, no P2C +49.63%, no prior +43.22%; PointPillars qualitative; 4xA100 80GB")
    print("  caveats static project-page repo no code/weights/LICENSE; 3-camera conditioning FOV not 360/FL-FR degrade vs RS2AD; R2V-Dataset self-collected not released; synthetic LiDAR data-generation watchlist; not planner/CARLA/S7 fixed-rig6V/S5; 未实测")


if __name__ == "__main__":
    main()
