#!/usr/bin/env python3
"""CPU-only Tartan* paper/project-page metadata contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/tartanstar")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Tartan*" and d["arxiv"] == "2612.14077"
    assert "v1" in d["version"] and "2026-12-08" in d["version"]
    assert "28 pages" in d["version"] and "12 tables" in d["version"] and "22 figures" in d["version"]
    assert "cs.CV" in d["version"] and "CC BY 4.0" in d["version"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "HTTP 404" in d["license"]["repo"] and "SDK MIT" in d["license"]["repo"]
    assert len(d["authors"]) == 24 and d["authors"][0] == "Jui-Te Huang" and d["authors"][-1] == "Anthony Rowe"
    assert any("Carnegie Mellon" in a for a in d["affiliations"]) and any("KAIST" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False and d["code"]["commit"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] == "https://github.com/RadarML/tartanstar"
    assert "HTTP 404" in audit["repo_license"] and "CC-BY 4.0" in audit["repo_license"]
    assert "paper-only" in audit["notes"].lower() or "project-page" in audit["notes"].lower()

    mr = d["metrics_results"]
    assert "3.8x" in mr["scale_dataset"] and "23.1x" in mr["scale_dataset"] and "1.8x" in mr["scale_dataset"]
    assert "84.4h/77.5%" in mr["scale_dataset"] and "21.3h/19.6%" in mr["scale_dataset"]
    assert "indoor22.7%" in mr["scale_dataset"] and "outdoor42.8%" in mr["scale_dataset"]
    assert "5.8cm" in mr["odometry"] and "0.51deg" in mr["odometry"]
    assert "0.08 <= α < 0.16" in mr["dense_perception_scaling"] and "80ms" in mr["dense_perception_scaling"]
    assert "do not" not in mr["limitations"].lower() or "not suited for long-range" in mr["limitations"]
    assert "rain, snow, heavy fog" in mr["limitations"]
    assert "GitHub repo 404" in mr["limitations"]
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()
    assert "2612.14077v1" in source and "CC BY 4.0" in source and "HTTP 404" in source and "does not change" in source

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False
    assert comp["multimodal_perception_dataset"] is True and comp["license_declared"] is False
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()
    assert audit["paper_pages"] == 28 and audit["paper_tables"] == 12 and audit["paper_figures"] == 22

    print("OK: Tartan* paper/project-page metadata contract check (CPU only).")
    print("  arXiv 2612.14077v1 (2026-12-08, 28 pages/12 tables/22 figures, cs.CV/cs.RO; CC BY 4.0; no venue; CMU/KAIST/GIST/FieldAI/Bosch)")
    print("  project page https://tartanstar.github.io/; linked repo RadarML/tartanstar returns HTTP 404 and search 0 (2026-12-16); paper footnote claims dataset CC-BY 4.0 + SDK MIT; dataset not downloaded; no code/weights accessible; no GPU/CARLA")
    print("  dataset 109h handheld multimodal: stereo RGB ZED X + 128-beam OSDome lidar + TI AWR1843AOP raw time-domain continuous-chirp mmWave radar + stereo FLIR Boson+ thermal + stereo Prophesee EVK4 HD event + GQ7 IMU, hardware sync/calib, SLAM trajectories up to4.8km median ATE5.8cm/rot0.51deg; 22 operators ~9 months")
    print("  results/scaling 3.8x/23.1x/1.8x largest prior raw radar time/stereo thermal/stereo event datasets; train84.4h/test21.3h, indoor22.7/outdoor42.8/night19.6/offroad15.0; 41 test traces odometry; power law alpha0.08-0.16; dense perception 2%->100% improves especially radar; RGB/event depth degrade low light radar/thermal robust; radar aperture saturates80ms")
    print("  caveats handheld wide-angle short-range not long-range/planning/inclement weather (rain/snow/heavy fog); low-res single-chip radar; linked GitHub repo 404; dataset/perception dataset watchlist; not planner/CARLA/S7 fixed-rig6V/S5; 未实测")


if __name__ == "__main__":
    main()
