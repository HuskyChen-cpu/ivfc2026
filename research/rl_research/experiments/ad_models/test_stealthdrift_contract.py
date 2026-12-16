#!/usr/bin/env python3
"""CPU-only StealthDrift paper/HTML metadata/license contract check."""
from __future__ import annotations

import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/stealthdrift")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "StealthDrift"
    assert d["title"] == "StealthDrift: Stealthy Physical Mislocation Attack against Vision-based Autonomous Driving Systems"
    assert d["arxiv"] == "2612.00358"
    assert "v1" in d["version"] and "2026-11-30" in d["version"] and "cs.CV primary + cs.CR" in d["version"]
    assert "no comments/journal reference" in d["version"]
    assert "7 numbered tables I-VII/17 figures" in d["version"]
    assert "PDF not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert "anonymous.4open.science code link in HTML returns HTTP 401 not_connected" in d["version"]
    assert "GitHub exact-title search 0" in d["version"]
    assert "no venue/journal reference/acceptance" in d["venue"]
    assert len(d["authors"]) == 4 and d["authors"][0] == "Jiarui Li" and d["authors"][-1] == "Z. Morley Mao"
    assert "University of Michigan" in d["affiliations"] and "The University of Arizona" in d["affiliations"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "no public GitHub repo/project page found" in d["license"]["repo"]
    assert "anonymous.4open.science/r/1-drift-atk-4764/" in d["license"]["repo"]
    assert "HTTP GET returned 401" in d["license"]["repo"] and "not cloned/downloaded/verified" in d["license"]["repo"]
    assert "no root LICENSE verified" in d["license"]["repo"]
    assert "Physical adversarial object-drifting attack" in d["license"]["deps"]
    assert "CARLA 0.9.15 + Apollo 11" in d["license"]["deps"]
    assert "nuScenes (43 move-in/37 move-out" in d["license"]["deps"]
    assert "no code/weights/data" in d["license"]["deps"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only HTML/abs metadata audit" in d["code"]["release_scope"]
    assert "HTTP 401 not_connected" in d["code"]["release_scope"]
    assert "snapshot 4 metadata files" in d["code"]["release_scope"]
    assert "no code to execute" in d["code"]["cpu_check"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "no public code/weights/checkpoints/data found" in d["weights"]["available"]
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["project_page"] is None and audit["repo_license"].startswith("no public GitHub repo/code/weights/data found")
    assert audit["paper_tables"] == 7 and audit["paper_figures"] == 17
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "2612.00358v1" in source and "7 numbered tables I–VII/17 figures" in source
    assert "未实测" in source and "未实测" in abstract
    assert "does not change" in abstract and "does not change" in source
    assert "watchlist" in abstract.lower() and "watchlist" in source.lower()
    assert "??" not in json.dumps(d, ensure_ascii=False)

    mr = d["metrics_results"]
    assert "73.2% on nuScenes, 89.8% in closed-loop CARLA-Apollo simulation, and 70% in physical driving experiments" in mr["abstract_summary"]
    assert "100% of attacks at 3% FPR" in mr["abstract_summary"]
    assert "combined 35/60=58.3%, not 70%" in mr["abstract_summary"]
    assert "StealthDrift 93.7+/-7.57 / 90.7+/-12.7 / 85.3+/-13.9 / 93.4+/-6.1" in mr["carla_table2"]
    assert "average of three defense-level values ~89.8%" in mr["carla_table2"]
    assert "average drift 0.685m" in mr["carla_table2"]
    assert "StealthDrift 1.420/100, VOGUES 0.813/DR2.3/ASR97.7, PhyScout 1.071/DR4.7/ASR90.7, Median Blur 0.810/ASR58.1" in mr["nuscenes_table3"]
    assert "StealthDrift 1.030/100, VOGUES 0.742/DR8.1/ASR83.8, PhyScout 0.807/DR2.7/ASR83.8, Median Blur 0.917/ASR100" in mr["nuscenes_table3"]
    assert "average ASR ~89%, BADE ~0.86m; average detection rate ~4.5%" in mr["nuscenes_table3"]
    assert "Carpool (3222 lux) VOGUES 0.480/0-of-10 DR/8-of-10 ASR, PhyScout 0.372/0/6-of-10" in mr["physical_table4"]
    assert "VOGUES 60%, PhyScout 56.7%" in mr["physical_table4"]
    assert "abstract physical 70% not matched by Table IV (58.3% combined)" in mr["physical_table4"]
    assert "StealthDrift .630/25.0/71.4; .610/34.7/58.1; .45/14.3" in mr["bev_table5"]
    assert "StealthDrift average 57.1% success rate against consistency defenses, ~17% alarm triggering" in mr["bev_table5"]
    assert "occupancy by ~48 cells (out of 64 cells occupied) and plans by 0.328m deviation" in mr["bev_table5"]
    assert "1 / Transfer / 0.15 / 0.12; 10 / Transfer / 1.00 / 0.03; 10 / White-box / 0.67 / 0.18" in mr["defense_table6"]
    assert "VOGUES YOLOX+PDG -> YOLOX+PDG BADE0.800 Succ8/10" in mr["transfer_table7"]
    assert "StealthDrift ORB 0.740/8/10; SIFT 0.720/7/10" in mr["transfer_table7"]
    assert "Vision-only scope: StealthDrift alone does not succeed against Apollo LiDAR-camera fusion" in mr["limits"]
    assert "abstract physical 70% vs Table IV 58.3% inconsistency" in mr["limits"]
    assert "anonymous repo inaccessible (HTTP 401)" in mr["limits"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["b2d_eval"] is False and comp["carla_eval"] is True
    assert "0.9.15" in comp["carla_version"] and "not B2D" in comp["carla_version"]
    assert comp["work_zone"] is False and comp["code_available"] is False
    assert comp["adversarial_attack"] is True and comp["physical_attack"] is True
    assert comp["spatiotemporal_defense_evasion"] is True and comp["prototype_diversified_defense"] is True
    assert comp["s7_candidate"] is False
    assert "Physical adversarial attack study" in comp["blockers"][0]
    assert "anonymous.4open.science link HTTP 401 not_connected" in comp["blockers"][1]
    assert "abstract 70% physical conflicts with Table IV 58.3% combined" in comp["blockers"][2]
    assert "Vision-only threat model fails against Apollo LiDAR-camera fusion" in comp["blockers"][3]
    assert "S7/S5 vision-perception security/robustness watchlist" in comp["s7_role"]
    assert "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: StealthDrift paper/HTML metadata/license contract check (CPU only).")
    print("  arXiv 2612.00358v1 (submitted 2026-11-30, cs.CV/cs.CR, no comments/journal ref; HTML 7 numbered tables I-VII/17 figures; PDF not downloaded; paper arXiv nonexclusive-distrib 1.0; University of Michigan/University of Arizona; 4 authors)")
    print("  paper-only: no GitHub repo found (exact-title search 0); paper HTML anonymous.4open.science/r/1-drift-atk-4764/ link HTTP 401 not_connected (unverified); snapshot 4 metadata files; no GPU/nuScenes/CARLA/Apollo/physical experiments")
    print("  method: physical adversarial object-drifting attack on vision-only AV perception with vehicle-mounted dynamic displays: benign 95th-percentile displacement rate (alpha=.05)+stability admission, range-bin maximum-deliverable-drift schedule, CAR/display saliency, defense-aware optimization (VOGUES IoU hinge, PhyScout similar-depth keypoints, VisionGuard no loss), range-conditioned online control with latency-compensated relative-range motion model, differentiable rigid patch rendering; prototype defense diversified YOLOX M=3 + temporal inconsistency monitor")
    print("  results (paper HTML, 未实测): abstract 73.2% nuScenes / 89.8% closed-loop CARLA-Apollo / 70% physical; closed-loop Table II ASR StealthDrift 93.7 no defense, 90.7 VOGUES, 85.3 PhyScout, 93.4 VisionGuard (~89.8 avg) vs AttrackZone 12.5/18.3/31 and ControlLoc 18.3/20/22 under defenses; nuScenes 43 move-in/37 move-out StealthDrift VOGUES/PhyScout ASR83.8-97.7 (~89% avg, BADE~0.86m, detection~4.5%); physical VOGUES 8/10,2/10,8/10=60% and PhyScout 6/10,2/10,9/10=56.7%, zero alarms, mean BADE .395/.367m (abstract 70% vs Table IV combined 58.3% discrepancy); BEV open-loop 57.1% avg/~17% alarm; UniAD occupancy ~48/64 cells & plan deviation .328m; prototype w=10 TPR1.00/FPR.03 transfer, white-box TPR.67/FPR.18; transfer mismatches 0/10, matched 8/10/7/10, ensemble 7/10")
    print("  caveats: vision-only attack fails Apollo LiDAR-camera fusion; BEV open-loop; physical low-speed webcam/monitors limited geometry/lighting, roadside 20% ASR; observational continuity; prototype alarm-only/no response policy, white-box TPR drop; range-error sensitivity (0.1m~90%/.5m~30%/1m=0); anonymous repo 401/no code/weights/data; CARLA0.9.15 custom Apollo bridge Town04 not S7 CARLA0.9.16/B2D0.0.4/fixed-rig6V/S5/LEAD; vision-perception security/robustness watchlist; 未实测")


if __name__ == "__main__":
    main()
