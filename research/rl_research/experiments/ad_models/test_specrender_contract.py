#!/usr/bin/env python3
"""CPU-only Speculative Rendering (SpecRender) paper/project-page/license/contract check."""
from __future__ import annotations
import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/speculativerendering")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()

    assert d["model"] == "SpecRender" and d["arxiv"] == "2612.13933"
    assert d["title"] == "Scalable Rollout Generation for Generative Driving Simulators"
    assert "v1" in d["version"] and "20 pages" in d["version"] and "cs.RO" in d["version"]
    assert "no venue" in d["venue"].lower()
    assert len(d["authors"]) == 4 and d["authors"][0] == "Shashanka Venkataramanan"
    assert d["affiliations"] == ["Qualcomm AI Research"]
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "coming soon" in d["license"]["repo"].lower()
    assert d["code"]["available"] is False and d["code"]["repo"] is None
    assert "coming soon" in d["code"]["release_scope"]
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert audit["repo_verified"] is False and audit["repo_link"] is None
    assert "CC BY 4.0" in audit["paper_license"]
    assert "coming-soon" in audit["license_file"]
    assert "364" in abstract and "488" in abstract and "71.33" in abstract
    assert "coming soon" in source.lower() and "World Engine" in source and "KERV" in source
    assert "not CARLA" in source or "not a driving policy" in source
    assert "CC BY 4.0" in source

    m = d["metrics"]
    eff = m["efficiency"]
    assert eff["mean_simulation_step_latency_ms"]["MTGS_reference"] == 364.48
    assert eff["mean_simulation_step_latency_ms"]["SpecRender_KERV_K3"] == 138.91
    assert eff["mean_simulation_step_latency_ms"]["speedup"] == "2.62x"
    assert eff["rollout_generation_H100_GPU_hours"]["standard"] == 840
    assert eff["rollout_generation_H100_GPU_hours"]["SpecRender"] == 488
    assert eff["rollout_generation_H100_GPU_hours"]["reduction_pct"] == 42
    assert eff["draft_hit_rates_VLA_trajectory_depths_1_2_3_pct"] == [96, 78, 54]
    t = m["closed_loop_navtest_failure_table1"]
    assert t["AutoVLA_RLFT_standard"]["PDMS"] == 72.13 and t["AutoVLA_RLFT_standard"]["GPU_h"] == 840
    assert t["AutoVLA_SpecRender_RLFT"]["PDMS"] == 71.33 and t["AutoVLA_SpecRender_RLFT"]["SR"] == 76.01
    assert t["AutoVLA_SpecRender_RLFT"]["EP"] == 69.31 and t["AutoVLA_SpecRender_RLFT"]["GPU_h"] == 488
    assert t["AutoVLA_supervised"]["PDMS"] == 58.67
    assert t["Hard_negative_subset_RLFT"]["PDMS"] == 67.92
    assert t["Fewer_rollouts_RLFT"]["PDMS"] == 63.09
    assert t["Short_horizon_RLFT"]["PDMS"] == 64.96
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_eval"] is False and comp["work_zone"] is False
    assert comp["training_infra_acceleration"] is True and comp["code_available"] is False
    assert "watchlist" in comp["s7_role"] and "no s5" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: Speculative Rendering paper/project-page/license/contract check (CPU only).")
    print("  arXiv 2612.13933v1 (2026-12-08, 20 pages, cs.RO; paper CC BY 4.0; Preprint no venue; Qualcomm AI Research)")
    print("  project page speculative-rendering coming soon placeholder; no GitHub/HF/code/weights; World Engine + AutoVLA + 8 H100 GPUs")
    print("  SpecRender: VLA trajectory drafter K=3, background batched render+cache, KERV verifier (eps_pos0.125-0.5m/eps_yaw=inf/actor0.5m/40m)")
    print("  efficiency: 364.48->138.91ms (2.62x), 105->61h / 840->488 H100 GPU-hours (42%), end-to-end 1.72x; hit rates 96/78/54%")
    print("  Table1 navtest-failure: AutoVLA standard 72.13/75.96/68.39/840 vs SpecRender 71.33/76.01/69.31/488; supervised 58.67; matched alternatives 67.92/63.09/64.96")
    print("  single simulator/policy, state-not-pixel verifier, abrupt maneuvers/fallback limits; not CARLA/6V/S5; no code/weights; rollout-acceleration watchlist")


if __name__ == "__main__":
    main()
