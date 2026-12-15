#!/usr/bin/env python3
"""CPU-only WSP-AD paper/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/wsp_ad")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "WSP-AD" and d["arxiv"] == "2612.19363"
    assert "v1" in d["version"] and "2026-12-11" in d["version"]
    assert "8 pages" in d["version"] and "cs.RO" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 4 and d["authors"][0] == "Bhanuteja Vadlamudi" and d["authors"][-1] == "Andreas Look"
    assert any("Coburg University" in a for a in d["affiliations"])
    assert any("Robert Bosch" in a for a in d["affiliations"])
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "no public repo/code/weights" in d["license"]["repo"]
    assert "weight-space-programming" in d["license"]["repo"]
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "paper-only" in audit["notes"].lower()
    assert "9%" in abstract and "92%" in abstract and "17%" in abstract and "81%" in abstract and "79%" in abstract
    assert "Claude Opus 5.5" in source and "UniAD" in source and "Qwen-Drive" in source and "HUGSIM" in source
    assert "no S5" in source or "not S5" in source
    assert "CC BY 4.0" in source

    m = d["metrics"]
    ol = m["nuscenes_open_loop"]
    assert ol["original_error_m"] == 0.942 and ol["8h_chain_error_m"] == 0.858
    assert ol["error_reduction"] == "9%" and ol["collision_rate_original_pct"] == 0.29
    assert ol["collision_rate_edited_pct"] == 0.22
    h = m["hugsim_closed_loop_after_open_loop_edits"]
    assert h["original_driving_score"] == 30.0 and "none" in h["result"].lower()
    assert "2.3" in h["result"] and "1.0" in h["result"] and "2.4" in h["result"]
    t = m["hugsim_closed_loop_tuning_on_88_nuscenes_streets_tested_348_heldout"]
    assert t["1h_chain_change_points"] == -1.2 and t["2h_chain_change_points"] == -3.5
    assert t["4h_chain_change_points"] == 1.3 and t["8h_chain_change_points"] == 1.5
    assert "1.3" in t["noise_note"] and "1.2 m/s" in t["anti_stall_edit"]
    outcomes = t["outcomes_436_drives_pct"]
    assert outcomes["original"]["reaches_goal"] == 26.4 and outcomes["original"]["time_limit"] == 4.6
    assert outcomes["anti_stall"]["reaches_goal"] == 31.0 and outcomes["anti_stall"]["time_limit"] == 0.0
    assert outcomes["swerve"]["collides_static"] == 42.0
    tr = m["traffic_type_transfer_median_driving_score_change_points"]["table_tuned_rows_tested_easy_medium_hard_extreme"]
    assert tr["easy"] == [0.2, 0.9, -1.1, 0.0]
    assert tr["medium"] == [1.6, 5.8, 0.6, -3.2]
    assert tr["hard"] == [-0.3, -0.2, 4.1, 3.2]
    assert tr["extreme"] == [-3.1, -1.0, 0.7, 4.2]
    q = m["qwen_drive_real_1_6_car"]["replay_1402_heldout_frames"]
    assert q["starts_driving_from_standstill_clear_road_original_pct"] == 16.6
    assert q["starts_driving_edited_pct"] == 92.0
    assert q["stays_behind_stop_line_red_light_original_pct"] == 78.7
    assert q["stays_behind_stop_line_red_light_edited_pct"] == 81.3
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["code_available"] is False and comp["wsp_study"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: WSP-AD paper/license/contract check (CPU only).")
    print("  arXiv 2612.19363v1 (2026-12-11, 8 pages, cs.RO; CC BY 4.0; no venue; Coburg Univ/Robert Bosch)")
    print("  paper-only: no public code/weights/project URL (only ref [1] WSP blog); GitHub title search 0 matches; Claude Opus 5.5/Claude Code + A40")
    print("  WSP: LLM agent probes units/forward passes, edits weights directly without gradients; 1/2/4/8h sessions, 24h chains; max edit 0.06% UniAD weights; 374h UniAD editing")
    print("  nuScenes UniAD open-loop L2 0.942->0.858m (-9%), collision 0.29%->0.22%; HUGSIM 436-scenario closed-loop all four edited nets worse (-2.3 best)")
    print("  HUGSIM closed-loop tune on 88 nuScenes streets -> 348 held-out: 4h +1.3, 8h +1.5 (original variation 1.3); anti-stall edit time-limit 4.6%->0%, goal 26.4%->31.0%")
    print("  traffic transfer same-type +4.1 median; similar pairs gains, dissimilar mostly losses (extreme->easy -3.1, medium->extreme -3.2); swerve easy -16.6")
    print("  Qwen-Drive real 1:6 car replay 1,402 frames: standstill start 16.6->92.0%, red-light stop line 78.7->81.3%; live check qualitative only")
    print("  HUGSIM != CARLA; UniAD surround 6-cam != S7 fixed-rig 6V+radar; Qwen-Drive single front; no S5; closed-loop/watchlist; 未实测")


if __name__ == "__main__":
    main()
