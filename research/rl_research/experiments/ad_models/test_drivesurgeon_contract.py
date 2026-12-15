#!/usr/bin/env python3
"""CPU-only DriveSurgeon paper/project-page/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/drivesurgeon")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "DriveSurgeon" and d["arxiv"] == "2612.16385"
    assert "v1" in d["version"] and "8 pages" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 9 and d["authors"][0] == "Zirui Li"
    assert "Nanyang Technological University" in d["affiliations"][0]
    assert "Chinese University of Hong Kong" in d["affiliations"][1]
    assert "nonexclusive" in d["license"]["paper"]
    assert "lzrbit/DriveSurgeon" in d["license"]["repo"] and "lzrbit/DriveSurgeon" in d["license"]["weights"]
    assert d["code"]["repo_verified"] is False and d["code"]["commit"] is None
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "265" in abstract and "83.3" in abstract and "42.9" in abstract and "98.8" in abstract
    assert "lzrbit.github.io/DriveSurgeon" in audit["project_page"]
    assert "github.com/lzrbit/DriveSurgeon" in audit["repo_link"]
    assert "huggingface.co/datasets/lzrbit/DriveSurgeon" in audit["dataset_link"]
    assert "unverified" in audit["notes"].lower() or "not verified" in audit["notes"].lower()
    assert "265" in source and "69M" in source and "3.1 h" in source and "gpt-6-astra" in source
    assert "3.9–6.6 h" in source or "3.9-6.6 h" in source

    m = d["metrics"]
    assert m["carla_cutin_pass1"]["original"] == "3/12 (25.0%)"
    assert m["carla_cutin_pass1"]["DriveSurgeon"] == "10/12 (83.3%)"
    assert m["carla_cutin_pass1"]["fixed_broken"] == "7/0"
    assert m["carla_cutin_pass1"]["p"] == 0.016
    assert m["carla_cutin_pass1"]["DS"] == {"original": 66.0, "DriveSurgeon": 93.3}
    assert m["carla_ordinary_141"]["DriveSurgeon"] == "132/141"
    assert m["carla_ordinary_141"]["DS"] == 96.2
    assert m["baselines_carla"]["WSP_scenario_only_stall_pct"] == 27.7
    assert m["baselines_carla"]["cheaper_editor_cutin"] == "7/12"
    assert m["metadrive_drift_clean_pct"]["DriveSurgeon_retention"] == [42.9, 98.8]
    assert m["metadrive_drift_clean_pct"]["WSP_no_retention"] == [56.0, 68.9]
    assert m["edited_weights_main"] == 265 and m["policy_params_m"] == 69
    assert m["budget"]["main_session_hours"] == 3.1 and m["budget"]["requests"] == 30
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["work_zone"] is False and comp["policy_repair_only"] is True
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: DriveSurgeon paper/project-page/license/contract check (CPU only).")
    print("  arXiv 2612.16385v1 (2026-12-10, 8 pages, arXiv nonexclusive-distrib 1.0, no venue; NTU/CUHK)")
    print("  project page links GitHub lzrbit/DriveSurgeon + HF dataset lzrbit/DriveSurgeon; repo/HF unverified (clone timeout)")
    print("  WSP: sandbox LLM editor -> closed-form weight edits, budget 30 requests, broker/ledger + regression + retention gate")
    print("  CARLA 0.9.15 B2D TFv6 69M params; 265 weights edited; cut-in 3/12 -> 10/12 (83.3%) pass1 / 9/12 pass2; DS 66.0 -> 93.3")
    print("  ordinary 132/141 (93.6%) DS 96.2; MetaDrive drift 21.0 -> 42.9 with retention (clean 98.8); main session 3.1h/12 req/20.4M tokens")
    print("  single failure class/two simulators/small sessions; no S7 6V/S5; policy-repair watchlist")


if __name__ == "__main__":
    main()
