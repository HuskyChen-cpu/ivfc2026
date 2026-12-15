#!/usr/bin/env python3
"""CPU-only Reflect-VLA paper/repo/license/contract check.

Paper + repo-metadata snapshot only (no public code/weights).
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/reflect_vla")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "repo_README.md").read_text()

    assert d["model"] == "Reflect-VLA"
    assert d["title"].startswith("Reflect-VLA: Internalizing Reflective Guidance")
    assert d["arxiv"] == "2610.13453" and "v1 (2026-10-09" in d["version"]
    assert "no venue/acceptance stated" in d["venue"]
    assert len(d["authors"]) == 10 and d["authors"][0] == "Yuechen Luo"
    assert any("Tsinghua" in x for x in d["affiliations"])
    assert any("Macau" in x for x in d["affiliations"])
    assert d["license"]["paper"] == "arXiv nonexclusive-distrib 1.0"
    assert "no LICENSE" in d["license"]["repo"]
    assert d["license"]["weights"] == "no public weights"
    assert "2610.13453" in abstract and "Dual-Path On-Policy Self-Distillation" in abstract and "single pass" in abstract

    c = d["code"]
    assert c["available"] is False
    assert audit["code_available"] is False and audit["weights_available"] is False
    assert audit["github_license"] is None
    assert audit["commit"].startswith("693a45ebd912")
    assert c["commit"].startswith("693a45ebd912")
    assert audit["repo_size_kb"] == 1284 and audit["stargazers"] == 4
    assert audit["tree_files"] == ["README.md", "main_fig.jpg", "visual.jpg"]
    assert c["tree_files"] == audit["tree_files"]
    assert all(v is False for v in c["release_checklist"].values())
    assert "release checklist" in c["status"].lower()
    assert d["weights"]["available"] is False and d["weights"]["downloaded"] is False

    # README visible statements / checklist.
    for item in ("Reflect-VLA Inference Code", "Reflect-VLA Checkpoint", "Reflect-VLA Training Code", "Training Dataset"):
        assert f"- [ ] {item}" in readme
    assert "- [x]" not in readme
    assert "arXiv (link forthcoming)" in readme
    assert "Code: coming soon" not in readme  # different repo; this one just has unchecked checklist
    assert "no code, no weights" in source.lower() and "no license" in source.lower()

    m = d["method"]
    assert m["base_models"] == ["Qwen3.5-0.8B", "Qwen3.5-2B", "Qwen3.5-4B"]
    assert "Dual-OPSD" in m["framework"]
    assert "single front-view camera" in m["inputs"]
    assert "0.01 m" in m["trajectory_tokens"] and "1,651 x 1,001 x 101" in m["trajectory_tokens"]
    assert len(m["teacher_stages"]) == 3
    assert "Trajectory Verdict" in m["reflective_guidance_components"]
    assert "s=0.85" in m["dual_opsd"] and "top-k=64" in m["dual_opsd"] and "reverse-KL" in m["dual_opsd"]
    assert "single-pass" in m["inference"]
    assert "H20" in m["training_hardware"]

    met = d["metrics"]
    assert met["navsim_v1_pdms"] == {"0.8B": 89.3, "2B": 90.0, "4B": 91.5}
    assert met["navsim_v1_4B_submetrics"] == {"NC": 98.9, "DAC": 98.0, "TTC": 96.7, "CF": 100.0, "EP": 86.0}
    assert met["navsim_v2_epdms"] == {"0.8B": 88.8, "2B": 89.5, "4B": 91.2}
    assert met["navsim_v1_student_teacher_dualopsd"]["4B"] == {"student": 88.4, "teacher": 93.2, "dual_opsd": 91.5}
    b = met["bench2drive"]
    assert b["0.8B"] == {"ds": 76.03, "sr_pct": 54.54, "efficiency": 183.47, "comfort": 28.06}
    assert b["2B"] == {"ds": 77.39, "sr_pct": 55.90, "efficiency": 174.15, "comfort": 27.89}
    assert b["4B"] == {"ds": 80.15, "sr_pct": 59.09, "efficiency": 212.20, "comfort": 21.92}
    assert met["nuscenes_openloop_4B"] == {"avg_l2_m": 0.41, "avg_collision_pct": 0.14}
    eff = met["training_hours_per_10k_samples"]
    assert eff["4B"] == {"sft": 0.43, "grpo": 33.4, "opsd": 2.4, "speedup_vs_grpo": 13.9}
    assert eff["0.8B"]["speedup_vs_grpo"] == 4.1 and eff["2B"]["speedup_vs_grpo"] == 13.1
    assert met["training_stage_ablation_4B_pdms"]["Pre+SFT+RS+OPSD"] == 91.5
    assert met["teacher_guidance_component_ablation_4B_pdms"]["full"] == 93.2
    assert met["distillation_ablations_4B_pdms"]["reverse_kl"] == 91.5
    assert met["distillation_ablations_4B_pdms"]["forward_kl"] == 91.0
    assert met["latency_vram_reported"] is None

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False
    assert any("no public code, weights or LICENSE" in x for x in comp["blockers"])
    assert any("single front-view camera" in x for x in comp["blockers"])
    assert any("80.15 DS / 59.09% SR" in x for x in comp["blockers"])
    assert "no work-zone/S5" in comp["s5_relation"]
    assert "not deployable on S7" in comp["s7_role"]

    assert "AAAI" not in d["venue"] and "CVPR" not in d["venue"]
    assert "no work-zone/S5" in d["notes"][-1]
    assert "no local GPU/CARLA" in d["notes"][-1]

    print("OK: Reflect-VLA paper/repo/license/contract check (CPU only).")
    print("  arXiv 2610.13453v1 (2026-10-09, arXiv nonexclusive, no venue stated); repo 693a45eb has README+2 images only")
    print("  no LICENSE, no code/weights; release checklist all unchecked")
    print("  Qwen3.5-0.8B/2B/4B Dual-OPSD single front image; NAVSIM v1 89.3/90.0/91.5, v2 88.8/89.5/91.2, B2D DS 76.03/77.39/80.15")
    print("  method watchlist; not S7 6V deployable; no local GPU/CARLA")


if __name__ == "__main__":
    main()
