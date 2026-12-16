#!/usr/bin/env python3
"""CPU-only FROG paper/HTML metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/frog")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["arxiv"] == "2612.24759" and d["model"].startswith("FROG")
    assert "v1" in d["version"] and "2026-12-15" in d["version"] and "cs.RO" in d["version"]
    assert "Under review" in d["version"] and "14 numbered tables/11 figures" in d["version"]
    assert "PDF 4,616KB not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "no public code repo/project page found" in d["license"]["repo"]
    assert "promised publicly available upon publication" in d["license"]["repo"]
    assert len(d["authors"]) == 5 and d["authors"][0] == "Cedric Le Gentil" and d["authors"][-1] == "Timothy D. Barfoot"
    assert any("University of Toronto" in a for a in d["affiliations"])
    assert any("ETH Zurich" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] is None and audit["paper_tables"] == 14 and audit["paper_figures"] == 11
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "2612.24759v1" in source and "FROG" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "OG (gyr+wheel) 0.26/0.05" in mr["boreas_table2"]
    assert "2Fast-2Lamaa (IMU+LiDAR) 0.27/0.10" in mr["boreas_table2"]
    assert "STEAM-ICP 0.45/0.15" in mr["boreas_table2"] and "LTR (LiDAR) 0.54/0.16" in mr["boreas_table2"]
    assert "OG 0.39/0.07 (CPU 0.003%)" in mr["boreas_rt_table4"]
    assert "2Fast-2Lamaa 0.30/0.10 (3.02%)" in mr["boreas_rt_table4"]
    assert "LTR 0.65/0.11 (15.16%)" in mr["boreas_rt_table4"]
    assert "Fast-LIO2 0.73/0.12 (5.20%)" in mr["boreas_rt_table4"]
    assert "DLIO 1.11/0.24 (28.39%)" in mr["boreas_rt_table4"]
    assert "KISS-ICP 1.72/0.26 (8.46%)" in mr["boreas_rt_table4"]
    assert "DMU41 yaw-only integration 1.47/0.65" in mr["gyro_tables5"]
    assert "Ouster gyroscope 0.58/0.17" in mr["gyro_tables5"]
    assert "RealSense gyroscope 0.44/0.10" in mr["gyro_tables5"]
    assert "OG 1.18/0.22, OGA 0.41/0.11" in mr["campus_table6"]
    assert "tunnel south succeeds 4/4 with prior vs 2/4 without" in mr["localization_tables7_14"]
    assert "farm 9/9 vs 2/9 without" in mr["localization_tables7_14"]
    assert "skyway 0/4 fails" in mr["localization_tables7_14"]
    assert "no code repo" in mr["limits"] and "deformable off-road" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False and comp["code_available"] is False
    assert comp["wheel_odometry"] is True and comp["se3_gyro_integration"] is True
    assert comp["odometry_gyro_accelerometer"] is True and comp["liDAR_localization_pipeline"] is True
    assert comp["s7_candidate"] is False
    assert "wheel encoder" in comp["blockers"][1] and "S7 fixed-rig" in comp["blockers"][1]
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: FROG paper/HTML metadata/license contract check (CPU only).")
    print("  arXiv 2612.24759v1 (2026-12-15, cs.RO, Under review; HTML 14 tables/11 figures; PDF 4,616KB not downloaded; paper arXiv nonexclusive-distrib 1.0; University of Toronto Institute for Aerospace Studies/ETH Zurich)")
    print("  paper-only: no code/project repo found; GitHub exact-title search 0; self-collected data promised public on publication not yet; snapshot 4 metadata files; no Boreas/Boreas-RT data/vehicle/GPU/CARLA")
    print("  method: wheel encoder (fixed-orientation rear wheel) + 3-axis gyroscope -> SE(3) OG direct integration; 5-DoF encoder-gyro calibration + static-stop gyro bias updates; OGA robust sliding-window accelerometer fusion; integrated into 2Fast-2Lamaa and LTR LiDAR localization")
    print("  results (paper HTML, 未实测): Boreas 13 test OG 0.26%/0.05deg/100m vs 2Fast-2Lamaa .27/.10, STEAM-ICP .45/.15, LTR .54/.16; Boreas-RT 60 seq OG 0.39/.07, CPU .003% vs 2Fast-2Lamaa .30/.10, 3.02%; LTR .65/.11, 15.16%; Fast-LIO2 .73/.12, 5.20%; DLIO 1.11/.24, 28.39%; KISS-ICP 1.72/.26, 8.46%; yaw-only 1.47/.65, low-cost Ouster .58/.17/RealSense .44/.10; campus nominal OG .27/.14 vs LIO .14/.07; campus drift OG 1.18/.22, OGA .41/.11; localization cm-level, prior double-edged (LTR tunnel south on4/4 vs off2/4, farm9/9 vs2/9, skyway0/4)")
    print("  caveats: Boreas GT uses same encoder, small campus data, standard rear-wheel platforms, low-speed slip only, OGA tuned/evaluated same campus drift, paved/gravel only, no code/self-collected data not yet public; wheel encoder absent from S7 6V/B2D sensor suite; ego-motion/odometry/localization watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
