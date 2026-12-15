#!/usr/bin/env python3
"""CPU-only DriveWLA paper/code/license/contract check.

Paper-only snapshot (no public code/weights).
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/drivewla")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "DriveWLA"
    assert d["title"].startswith("DriveWLA: Unifying Future Dynamics and Scene Semantics")
    assert d["arxiv"] == "2610.17903" and "v2 (2026-11-30" in d["version"]
    assert "18 pages" in d["version"]
    assert "no venue/acceptance stated" in d["venue"]
    assert len(d["authors"]) == 8 and d["authors"][0] == "Shuzheng Wang"
    assert any("Huazhong" in a for a in d["affiliations"])
    assert any("Yinwang" in a for a in d["affiliations"])
    assert d["license"]["paper"] == "arXiv nonexclusive-distrib 1.0 (arXiv perpetual non-exclusive license)"
    assert "no public code repo" in d["license"]["repo"]
    assert "no public weights" in d["license"]["weights"]
    assert "2610.17903" in abstract and "92.3" in abstract and "90.1" in abstract and "zero-shot" in abstract

    assert audit["repo"] is None and audit["code_available"] is False
    assert audit["weights_available"] is False
    assert audit["github_license"] is None
    assert audit["paper_license"].startswith("arXiv nonexclusive")
    assert "no matching repo" in audit["search_note"]
    assert d["code"]["available"] is False
    assert d["code"]["repo"] is None and d["code"]["commit"] is None
    assert d["weights"]["available"] is False and d["weights"]["downloaded"] is False
    assert "no code/weights" in source.lower() or "no public code" in source.lower()

    m = d["method"]
    assert "Mixture-of-Transformers" in m["framework"]
    assert "LTX-Video-2B" in m["world_expert"] and "768x1344" in m["world_expert"]
    assert "28-block DiT" in m["world_expert"] and "32" not in m["world_expert"] or "2048" in m["world_expert"]
    assert "InternVL3-2B" in m["language_expert"] and "448x448" in m["language_expert"]
    assert "28-block DiT" in m["action_expert"] and "8 future" in m["action_expert"]
    assert "8 future (x,y,theta)" in m["action_expert"] or "8 future" in m["action_expert"]
    assert "W<->L bidirectional" in m["cross_expert_attention"]
    assert "30 epochs" in m["imitation_learning"] and "16 A100" in m["imitation_learning"]
    assert "LoRA" in m["flow_grpo"] and "rank16" in m["flow_grpo"]
    assert "factorized advantage" in m["flow_grpo"] and "tau=0.1" in m["flow_grpo"]
    assert "one current front-view camera" in m["inputs"] and "no LiDAR" in m["inputs"]
    assert "local ego-centric frame" in m["output"]

    met = d["metrics"]
    assert met["navsim_v1_pdms"] == 92.3
    assert met["navsim_v1_submetrics"] == {"NC": 99.1, "DAC": 98.8, "TTC": 97.0, "Comf": 100.0, "EP": 86.4}
    assert met["navsim_v2_epdms"] == 90.1
    assert met["navsim_v2_submetrics"] == {"NC": 98.8, "DAC": 97.8, "DDC": 99.7, "TLC": 99.9, "EP": 87.4, "TTC": 98.8, "LK": 97.8, "HC": 98.4, "EC": 82.5}
    h = met["hugsim_zero_shot"]
    assert h["scenarios"] == 436 and h["hd_score"]["Avg"] == 41.47
    assert h["hd_score"] == {"Easy": 73.87, "Medium": 47.91, "Hard": 31.41, "Extreme": 15.87, "Avg": 41.47}
    assert "non-CARLA" in h["note"] and "3DGS" in h["note"]
    ns = met["nuscenes_zero_shot"]
    assert ns["scenes"] == 150 and ns["l2_avg_m"] == 0.94 and ns["collision_avg_pct"] == 0.09
    b = met["bench2drive_zero_shot"]
    assert b["l2_avg_m"] == 1.61 and b["collision_avg_pct"] == 1.06
    assert "NOT interactive closed-loop DS/SR" in b["note"]
    ab = met["ablations_pdms"]
    assert ab["imitation_full"] == 90.8 and ab["without_world_expert"] == 86.2
    assert ab["without_language_expert"] == 89.1
    assert ab["plus_original_flow_grpo"] == 92.1 and ab["plus_improved_flow_grpo"] == 92.3
    sp = met["sampling_steps_ablation"]
    assert sp["1_step"] == {"pdms": 49.2, "latency_ms": 540}
    assert sp["10_steps"] == {"pdms": 90.8, "latency_ms": 970}
    assert "IL checkpoint" in sp["note"] and "hardware unspecified" in sp["note"]
    assert met["vram_reported"] is None
    assert "16x NVIDIA A100" in met["training_hardware"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_closed_loop_code"] is False and comp["work_zone"] is False
    assert any("no public code or weights" in x for x in comp["blockers"])
    assert any("open-loop recorded-observation" in x for x in comp["blockers"])
    assert any("970ms" in x for x in comp["blockers"])
    assert "not S7 deployable" in comp["s7_role"]
    assert "no work-zone/S5" in comp["s5_relation"]
    assert "CPU-only" in d["notes"][-1]
    assert "open-loop recorded observations" in source
    assert "non-CARLA" in source
    assert "No orientation" not in source

    print("OK: DriveWLA paper/license/contract check (CPU only).")
    print("  arXiv 2610.17903v2 (2026-11-30, 18 pages, no venue stated, arXiv nonexclusive); no code/weights repo")
    print("  MoT World LTX-Video-2B + Language InternVL3-2B + Action DiT; Cross-Expert Attention + Flow-GRPO")
    print("  NAVSIM v1 92.3 PDMS / v2 90.1 EPDMS; HUGSIM zero-shot HD 41.47; B2D open-loop L2 1.61/col 1.06%")
    print("  single front camera; not 6V/CARLA closed-loop/work-zone; method watchlist")


if __name__ == "__main__":
    main()
