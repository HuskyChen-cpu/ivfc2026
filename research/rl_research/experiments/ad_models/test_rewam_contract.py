#!/usr/bin/env python3
"""CPU-only ReWAM paper/repo/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/rewam")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "ReWAM" and d["arxiv"] == "2612.22746"
    assert "v1" in d["version"] and "30 pages" in d["version"] and "cs.CV" in d["version"]
    assert "Under Review" in d["venue"] and "no acceptance" in d["venue"].lower()
    assert len(d["authors"]) == 7 and d["authors"][0] == "Dongxu Wei"
    assert "Westlake University" in d["affiliations"][0]
    assert "Afari Intelligent Drive" in d["affiliations"][1]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "no root LICENSE" in d["license"]["repo"] and "unclarified" in d["license"]["repo"]
    assert "tracywei/ReWAM" in d["license"]["weights"] and "unclarified" in d["license"]["weights"]
    assert d["code"]["available"] is True and d["code"]["repo"] == "https://github.com/AFARI-Research/ReWAM"
    assert d["code"]["commit"] == "918e405fc6e0b81fa01e4794857b6389e1168ccf3b669085c6ad6c50c2d47ae5"
    assert d["code"]["tree_entries"] == 314 and d["code"]["blobs"] == 249 and d["code"]["trees"] == 65
    assert d["code"]["repo_license"] is None and d["code"]["verified"] is True
    assert d["code"]["local_code_run"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "tracywei/ReWAM" in d["weights"]["available"] and "wam_dinov3_eti_cache.pt" in d["weights"]["available"]
    assert audit["repo_verified"] is True and audit["repo_link"] == "https://github.com/AFARI-Research/ReWAM"
    assert audit["commit"] == d["code"]["commit"] and audit["repo_license"] is None
    assert audit["weights_verified"] is False and audit["weights_downloaded"] is False
    assert "no root LICENSE" in audit["license_file"] or "HTTP 404" in audit["license_file"]
    assert "Under Review" in audit["paper_venue"]
    assert "91.6" in abstract and "39.3" in abstract and "59 ms" in abstract
    assert ("no root LICENSE" in source or "root LICENSE/LICENSE.md absent" in source) and "698M" in source and "ETI-cache" in source
    assert "NAVSIM" in source and "nuPlan" in source and "272×480" in source
    assert "open-loop" in source.lower() and "Bench2Drive" in source and "1.30" in source
    assert "no CARLA closed-loop code" in source or "no CARLA code" in source.lower()

    m = d["metrics"]
    h = m["headline"]
    assert h["params_m"] == 698
    assert h["ReWAM_IWE"]["navsim_v1_navtest_PDMS"] == 91.6
    assert h["ReWAM_IWE"]["navsim_v2_navtest_EPDMS"] == 91.7
    assert h["ReWAM_IWE"]["navhard_EPDMS"] == 39.3
    assert h["ReWAM_IWE"]["latency_ms_A100_bf16_bs1"] == 214
    assert h["ReWAM_ETI_cache"]["latency_ms_A100_bf16_bs1"] == 59
    assert h["ReWAM_ETI_cache"]["navsim_v1_navtest_PDMS"] == 91.6
    assert h["ReWAM_ETI_cache"]["navhard_EPDMS"] == 37.8
    assert h["ReWAM_ETI_cache"]["speedup_vs_IWE"] == 3.6
    t4 = m["interaction_table4"]
    assert t4["ITE"]["latency_ms"] == 286 and t4["DIE"]["PDMS_v1"] == 90.9
    assert t4["ETI_sync"]["latency_ms"] == 60 and t4["EO"]["EPDMS_navhard"] == 30.6
    t3 = m["representations_table3"]
    assert t3["DINOv3"] == [91.6, 91.7, 39.3] and t3["BEVFormer"] == [89.0, 88.8, 29.1]
    t6 = m["navhard_table6"]
    assert t6["ReWAM_IWE"]["EPDMS"] == 39.3 and t6["ReWAM_ETI_cache"]["EPDMS"] == 37.8
    assert t6["EponaV2"]["EPDMS"] == 36.1 and t6["DriveVA"]["params"] == "11.4B"
    t7 = m["zero_shot_transfer_table7"]
    assert t7["ReWAM_Bench2Drive_CARLA"]["L2_avg_m"] == 1.30
    assert t7["ReWAM_Bench2Drive_CARLA"]["collision_avg_pct"] == 1.64
    assert t7["ReWAM_nuScenes"]["L2_avg_m"] == 0.36
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_closed_loop"] is False and comp["work_zone"] is False
    assert comp["front_camera_only"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: ReWAM paper/repo/license/contract check (CPU only).")
    print("  arXiv 2612.22746v1 (2026-12-14, 30 pages, cs.CV; Under Review; paper CC BY 4.0; Westlake/Afari)")
    print("  GitHub AFARI-Research/ReWAM commit 918e405... (2026-12-15; 314 entries/249 blobs); root LICENSE missing (API None)")
    print("  HF tracywei/ReWAM + ModelScope despertracy/ReWAM weights unverified (HF timeout); NAVSIM/nuPlan/torch2.6; NPROC_PER_NODE=8 examples")
    print("  front-camera 272x480, 4 hist frames@2Hz, 8 future poses@0.5s; WAMAgent returns Trajectory; ETI-cache eval steps=3 fp32")
    print("  698M params: 91.6 PDMS v1 / 91.7 EPDMS v2 / 39.3 EPDMS navhard (214ms IWE); ETI-cache 59ms 91.6/91.7/37.8")
    print("  zero-shot Bench2Drive CARLA L2 1.30m/collision 1.64% is open-loop only; no CARLA closed-loop code/6V/S5; planner watchlist")


if __name__ == "__main__":
    main()
