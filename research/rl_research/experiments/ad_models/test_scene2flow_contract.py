#!/usr/bin/env python3
"""CPU-only Scene2Flow paper-only metadata/license contract check."""
from __future__ import annotations
import json
import sys

sys.dont_write_bytecode = True
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/scene2flow")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "Scene2Flow" and d["arxiv"] == "2612.24753"
    assert "v1" in d["version"] and "2026-12-15" in d["version"] and "cs.RO" in d["version"]
    assert "27 pages" in d["version"] and "34 table captions" in d["version"] and "21 figure captions" in d["version"]
    assert "CC BY 4.0" in d["version"]
    assert d["license"]["paper"] == "CC BY 4.0 (arXiv abs license + PDF)"
    assert "paper-only" in d["license"]["repo"] and "returns 0" in d["license"]["repo"]
    assert "supplement_code" in d["license"]["repo"] and "not downloaded" in d["license"]["repo"]
    assert len(d["authors"]) == 9 and d["authors"][0] == "Yuanbiao Cao" and d["authors"][-1] == "Haotian Shi"
    assert any("Tongji University" in a for a in d["affiliations"])
    assert any("Hong Kong Polytechnic University" in a for a in d["affiliations"])
    assert d["code"]["available"] is False and d["code"]["verified"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert "paper-only metadata snapshot (4 files)" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None and audit["commit"] is None
    assert audit["paper_pages"] == 27 and audit["paper_tables"] == 34 and audit["paper_figures"] == 21
    assert audit["paper_license"] == "CC BY 4.0"
    assert "2612.24753v1" in source and "supplement_code" in source and "未实测" in source
    assert "does not change" in abstract and "未实测" in abstract and "watchlist" in abstract.lower()

    mr = d["metrics_results"]
    assert "Collision: rule 0, E2E 703, total 703" in mr["table3_rollout_outcomes"]
    assert "total: rule 300, E2E 1,500, total 1,800" in mr["table3_rollout_outcomes"]
    assert "0.1128±0.0018" in mr["table4_fleet_dynamics"] and "2.3065±0.0012" in mr["table4_fleet_dynamics"]
    assert "UniAD +0.0191±0.0022" in mr["table4_fleet_dynamics"]
    assert "LTF +0.0755±0.0028" in mr["table4_fleet_dynamics"]
    assert "+25.80 to +75.01" in mr["following_response"] and "+2.50 to +11.66 pp IDM" in mr["following_response"]
    assert "UniAD 41/59.23/20.98/20.30" in mr["table5_post_collision_burden"]
    assert "LTF 224/337.48/19.03/17.54" in mr["table5_post_collision_burden"]
    assert "700 of 703" in mr["table5_post_collision_burden"]
    assert "UniAD -0.028/-0.029 / +0.024/+0.072" in mr["table6_lane_change"]
    assert "OneVL -0.021/-0.005 / +0.037/+0.084" in mr["table6_lane_change"]
    assert "146.24-229.78" in mr["speed_oscillations"] and "106.72" in mr["speed_oscillations"]
    assert "intrusion response 5/5 vs 0/5" in mr["table7_ablations"] and "rate +123.07" in mr["table7_ablations"]
    assert "3DGS" in mr["limits"] and "no CARLA 0.9.16" in mr["limits"]
    assert "??" not in json.dumps(d, ensure_ascii=False)

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False and comp["carla_eval"] is False
    assert comp["work_zone"] is False and comp["code_available"] is False and comp["s7_candidate"] is False
    assert comp["traffic_aware_closed_loop_eval"] is True
    assert "watchlist" in comp["s7_role"] and "does not change" in comp["s7_role"]
    assert "no S5" in comp["s5_relation"]
    assert "未实测" in d["notes"][-1]

    files = sorted(p.name for p in REPO.iterdir() if p.is_file())
    assert files == ["ABSTRACT.md", "FACTS.json", "SOURCE.md", "repo_audit.json"], files
    assert not (REPO / "code").exists()

    print("OK: Scene2Flow paper-only metadata/license contract check (CPU only).")
    print("  arXiv 2612.24753v1 (2026-12-15, cs.RO/cs.CV, 27 pages incl supplement, 34 table captions/21 figure captions; CC BY 4.0; Tongji University/Hong Kong Polytechnic University; no venue)")
    print("  paper-only: no code/project/archive URL in abs/HTML/PDF; GitHub search Scene2Flow 0 on 2026-12-16; supplementary numerical archive/supplement_code mentioned but not linked/downloaded; snapshot 4 metadata files; no weights/data; no GPU/CARLA")
    print("  method: HUGSIM-derived 3DGS simulator + reactive IDM/Krauss background (0.25s) + LimSim/IDM+MOBIL lane-change supplement; UniAD/WA-JEPA/LTF/DiffusionDrive/OneVL vs rule ref; 10 scenes 5 road classes x3 pressure x2 reactors x5 seeds x(1+5)=1,800 rollouts; matched following response/fleet accel-jerk/phase-wise CWT speed oscillation/post-collision burden metrics")
    print("  results (paper): Table3 collisions rule0/E2E703/total703, extended standstill5, other non-collision295/797/1092; Table4 rule accel RMS0.1128±0.0018 jerk0.1122±0.0022 speed2.3065±0.0012 low-speed1.41% stop1.07%, paired diffs UniAD +.0191/+.0292/+.0278/+.80/+.64, LTF +.0755/+.1218/+.0063/+1.05/+.55, DiffusionDrive +.0666/+.1064/-.0059/+1.04/+.85, WA-JEPA +.0152/+.0269/+.0312/+.91/+.59, OneVL +.0532/+.0998/+.0414/+.45/+.41; follow joint response +2.50-11.66 IDM/+5.38-13.37 Krauss pp; Table5 post-collision B_low19.03-21.94/B_stop17.54-20.36 veh-s/veh-min; oscill candidates146.24-229.78 vs rule106.72 per100 veh-min; Table6 lane-change; Table7 corridor 5/5 vs0/5, CWT LTF count-47 vs rate+123.07")
    print("  caveats 3DGS simulator/10 scenes/5 road classes/2 reactors+limited lane-change/5 policies/reactive background not full multi-agent/heterogeneous adapters; no CARLA0.9.16/B2D/fixed-rig6V/S5 work-zone/LEAD; paper-only no code; traffic-aware closed-loop evaluation watchlist; not S7/S5; 未实测")


if __name__ == "__main__":
    main()
