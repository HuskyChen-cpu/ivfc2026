#!/usr/bin/env python3
"""CPU-only ParkFlow paper/HTML metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/parkflow")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "ParkFlow" and d["arxiv"] == "2612.23959"
    assert "v1" in d["version"] and "2026-12-15" in d["version"] and "cs.RO" in d["version"]
    assert "3 numbered tables/3 figures" in d["version"] and "PDF 5,351KB not downloaded" in d["version"]
    assert "arXiv nonexclusive-distrib 1.0" in d["version"]
    assert "nonexclusive-distrib 1.0" in d["license"]["paper"]
    assert "no public repo/project-page/code/weights/data found" in d["license"]["repo"]
    assert "custom self-collected CARLA parking dataset not released" in d["license"]["repo"]
    assert len(d["authors"]) == 7 and d["authors"][0] == "Sai Li" and d["authors"][-1] == "Jianmin Ji"
    assert "University of Science and Technology of China" in d["affiliations"]
    assert "Hong Kong Polytechnic University" in d["affiliations"]
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only HTML/abs metadata audit" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] is None and audit["paper_tables"] == 3 and audit["paper_figures"] == 3
    assert audit["paper_license"] == "arXiv nonexclusive-distrib 1.0"
    assert "2612.23959v1" in source and "ParkFlow" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "ParkFlow 96.88/0.35/0.35/1.74/0.69/0.231/0.864/13.278/0.093" in mr["table1_closed_loop"]
    assert "Rectified Flow 92.71/3.13/3.13/1.04/0.00/0.219/1.016/15.010/0.103" in mr["table1_closed_loop"]
    assert "DDPM-100 92.36/3.47/2.08/1.74/0.35/0.171/1.002/15.029/0.300" in mr["table1_closed_loop"]
    assert "NOT lowest APE" in mr["table1_closed_loop"]
    assert "Base RF 92.71/3.13/3.13/1.04/0.219/4.67" in mr["table2_ablation"]
    assert "4.67->1.68 (-64.0%)" in mr["table2_ablation"]
    assert "ParkFlow 20=0.35/1.74/0.2310/0.0930/96.88" in mr["table3_sampling"]
    assert "25 steps improves APE/TR but TSR drops slightly to 95.83" in mr["table3_sampling"]
    assert "no public code/weights/checkpoints" in mr["limits"]
    assert "no CARLA 0.9.x version stated" in mr["limits"]
    assert "Self-collected CARLA autonomous parking dataset" in mr["setup"]
    assert "CARLA version not stated" in mr["setup"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["b2d_eval"] is False
    assert comp["carla_parking_closed_loop"] is True and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["end_to_end_parking"] is True
    assert comp["rectified_flow_policy"] is True and comp["gear_control"] is True and comp["s7_candidate"] is False
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: ParkFlow paper/HTML metadata/license contract check (CPU only).")
    print("  arXiv 2612.23959v1 (2026-12-15, cs.RO/cs.CV, no comments/journal reference; HTML 3 numbered tables/3 figures; PDF 5,351KB not downloaded; paper arXiv nonexclusive-distrib 1.0; USTC/Hefei Comprehensive National Science Center/University of Macau/HK PolyU)")
    print("  paper-only: no official repo/project page/code/weights/checkpoints/data found; GitHub exact-title search 0 relevant; snapshot 4 metadata files; no CARLA/GPU/model")
    print("  method: end-to-end autonomous parking in CARLA; 4 surround-view RGB + ego states + target parking goal -> BEV perception (shared 2D backbone + LSS depth lift) -> 8-layer flow decoder -> 4 future steps signed acceleration/steering + gear; conditional Rectified Flow + smoothness/gear-flip regularization; 20-step Euler ODE; CARLA sync 30Hz/replan 10Hz; custom 64-space lot (4x16), even train/odd test, Xbox controller 10Hz")
    print("  results (paper HTML, 未实测): Table1 ParkFlow TSR96.88/NTSR.35/CR.35/TR1.74/OR.69/APE.231/AOE.864/APT13.278/AIT.093s vs RectifiedFlow92.71/3.13/3.13/1.04/0/.219/1.016/15.010/.103, DDPM-10092.36/3.47/2.08/1.74/.35/.171/1.002/15.029/.300, ParkFormer89.58/2.08/3.13/5.21/0/.196/1.340/13.329/.089, E2E Parking86.46/1.04/7.29/4.17/1.04/.190/1.008/14.172/.088, DDIM-20 86.46/2.08/7.29/4.17/0/.253/1.047/14.276/.121, TransFuser85.42/2.08/9.38/3.13/0/.250/1.059/14.346/.118; Table2 ablate BaseRF92.71/.219/4.67 -> +Smooth93.75/.20/4.86 -> +Flip95.49/.24/1.68 -> both96.88/.231/1.73; Table3 ParkFlow5/10/20/25 TSR81.60/88.89/96.88/95.83")
    print("  caveats single custom 64-space CARLA lot, CARLA version not stated, 4 surround-view cameras not fixed-rig 6V, paper-only no code/data/weights, 20 NFE .093s/call, low-speed parking not B2D/S5; low-speed parking/control-stabilization watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
