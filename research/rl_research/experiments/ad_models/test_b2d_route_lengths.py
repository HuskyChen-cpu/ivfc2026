#!/usr/bin/env python3
"""CPU-only B2D route-length comparison (old 220 vs 0.0.4 val).

Length = sum of 3D Euclidean distances between XML waypoints; approximate
polyline, not CARLA arc length. Recomputes from the local XMLs and checks the
recorded stats.

No CARLA/GPU/model inference.
"""
from __future__ import annotations

import json
import math
import statistics
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path("/home/husky/IdeaProjects/ivfc2026/Open_Docker/rl_research")
XML_DIR = ROOT / "repos/ad_models/bench2drive_004"
META = ROOT / "experiments/ad_models/b2d_route_lengths.json"


def compute(name: str) -> list[float]:
    routes = []
    for r in ET.parse(XML_DIR / name).getroot().findall("route"):
        pts = [
            (float(p.attrib["x"]), float(p.attrib["y"]), float(p.attrib["z"]))
            for p in r.find("waypoints").findall("position")
        ]
        routes.append(sum(math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)))
    return routes


def main() -> None:
    d = json.loads(META.read_text())
    old = compute("bench2drive220.xml")
    new = compute("bench2drive_0.0.4_val.xml")

    assert len(old) == len(new) == 220
    assert abs(sum(old) / 1000 - 23.107) < 0.002
    assert abs(sum(new) / 1000 - 24.061) < 0.002
    assert abs(statistics.median(old) - 104.328) < 0.01
    assert abs(statistics.median(new) - 129.225) < 0.01
    assert abs(max(old) - 222.273) < 0.01
    assert abs(max(new) - 246.733) < 0.01

    s = d["sets"]
    assert s["old_220"]["routes"] == s["v004_val"]["routes"] == 220
    assert s["old_220"]["total_km"] == 23.107
    assert s["v004_val"]["total_km"] == 24.061
    assert s["old_220"]["median_m"] == 104.328
    assert s["v004_val"]["median_m"] == 129.225
    assert s["v004_val"]["town_total_km"]["Town12"] == 13.33
    assert s["v004_val"]["town_total_km"]["Town15"] == 1.227

    c = d["comparison"]
    assert c["total_km_delta_pct"] == 4.13
    assert c["median_m_delta_pct"] == 23.86
    assert c["max_m_delta"] == 24.46
    assert "approximate" in d["method"] or "not CARLA" in d["method"]

    top = s["v004_val"]["longest"][0]
    assert top["id"] == "37223" and top["town"] == "Town13"
    assert abs(top["length_m"] - 246.733) < 0.01

    print("OK: B2D route-length comparison (CPU only).")
    print("  old 220: total 23.107 km, median 104.328 m, max 222.273 m")
    print("  0.0.4 val: total 24.061 km, median 129.225 m, max 246.733 m")
    print("  total +4.13%; median +23.86%; max +24.46 m")
    print("  Town12 10.16 -> 13.33 km; Town15 0.797 -> 1.227 km")
    print("  approximate waypoint polyline, not CARLA arc length")


if __name__ == "__main__":
    main()
