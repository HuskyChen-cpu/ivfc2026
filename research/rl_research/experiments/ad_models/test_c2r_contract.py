#!/usr/bin/env python3
"""CPU-only Coarse-to-Refine (C2R) paper/repo/license/contract check.

Reads local snapshot of arXiv 2612.04922v1 and GitHub Mashiroln/Coarse2Refine
commit a5796bf. No CARLA/GPU/vLLM/HF call, no weights.
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/coarse2refine")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    agent = (REPO / "navsim_eval/navsim/agents/coarse2refine/agent.py").read_text()
    trajectory = (REPO / "navsim_eval/navsim/agents/coarse2refine/trajectory.py").read_text()
    prompt = (REPO / "navsim_eval/navsim/agents/coarse2refine/prompt.txt").read_text()
    stats = json.loads((REPO / "navsim_eval/navsim/agents/coarse2refine/navtrain_stats.json").read_text())
    eval_sh = (REPO / "navsim_eval/scripts/evaluation/run_c2r_pdm_score_evaluation.sh").read_text()
    sft1 = (REPO / "configs/c2r/sft_stage1.yaml").read_text()
    sft2 = (REPO / "configs/c2r/sft_stage2.yaml").read_text()
    rl = (REPO / "configs/c2r/train_rl.sh").read_text()
    quick = (REPO / "docs/quick_start.md").read_text()
    run_eval = (REPO / "scripts/run_eval.sh").read_text()
    serve = (REPO / "scripts/serve_c2r.sh").read_text()

    # Paper/repo/license metadata.
    assert d["model"] == "Coarse-to-Refine (C2R)"
    assert d["arxiv"] == "2612.04922"
    assert "v1" in d["version"] and "36 pages" in d["version"] and "NeurIPS 2026" in d["version"]
    assert "NeurIPS 2026" in d["venue"]
    assert len(d["authors"]) == 12 and d["authors"][0] == "Canyu Chen"
    assert any("Beihang" in x for x in d["affiliations"])
    assert "nonexclusive" in d["license"]["paper"] and "Apache-2.0" in d["license"]["repo"]
    assert "92.1" in abstract and "90.4" in abstract and "49.6" in abstract and "NeurIPS 2026" in abstract
    assert audit["repo"] == "Mashiroln/Coarse2Refine"
    assert audit["commit"] == "a5796bf1e1629805c372b57d9165185acb505967"
    assert d["code"]["commit"] == audit["commit"]
    assert audit["github_license"] == "Apache-2.0"
    assert audit["tree_blobs"] == 405 and audit["tree_blob_bytes"] == 235159
    assert "Apache License" in license_text and "Version 2.0" in license_text
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "MashiroLn/Coarse2Refine" in readme
    assert "Coarse2Refine" in source and "HF API" in source
    assert not list(REPO.rglob("*.pt")) and not list(REPO.rglob("*.pth")) and not list(REPO.rglob("*.ckpt"))

    # Sensor/input/output/parser contract.
    assert "SensorConfig(cam_f0=[3]" in agent
    for cam in ("cam_l0=False", "cam_l1=False", "cam_l2=False", "cam_r0=False", "cam_r1=False", "cam_r2=False", "cam_b0=False", "lidar_pc=False"):
        assert cam in agent
    assert "agent_input.ego_statuses[-4:]" in agent
    assert "history[-1].driving_command" in agent
    assert "turn left" in agent and "go straight" in agent and "turn right" in agent
    assert "variant" in agent and "navtrain" in agent and "simscale" in agent
    assert "constant_velocity" in agent and "np.arange(1, 9) * 0.5" in agent
    assert "requires_scene=True" in agent
    assert "max_tokens=3072" in agent
    assert 'rsplit("</think>", 1)' in trajectory
    assert 'rpartition(\'"future_trajectory"\')' in trajectory
    assert "poses.shape != (8, 3)" in trajectory
    assert "np.isfinite(poses)" in trajectory
    assert "poses * std + mean" in trajectory and "return poses" in trajectory
    assert "Expected four ego-frame history poses" in trajectory
    assert "Current high-level intent" in prompt and "future_trajectory" in prompt and "coarse_trajectory" in prompt
    assert len(stats["mean"]) == 8 and len(stats["std"]) == 8
    assert all(len(row) == 3 for row in stats["mean"] + stats["std"])
    assert "Coarse2RefineAgent" in eval_sh or "agent=coarse2refine" in eval_sh
    assert "c2r_$C2R_VARIANT" in eval_sh and "run_pdm_score_one_stage.py" in eval_sh

    # Training configs / stale docs / serving.
    assert "Qwen/Qwen3-VL-4B-Instruct" in sft1 and "finetuning_type: full" in sft1
    assert "freeze_vision_tower: false" in sft1 and "num_train_epochs: 3.0" in sft1
    assert "c2r_navtrain_annotations" in sft2 and "sft/ds_z2_config.json" in sft2
    assert "segment_sapo" in rl and "segment_weight_coarse=0.25" in rl
    assert "segment_weight_exp=0.70" in rl and "segment_weight_future=1.60" in rl
    assert "n_gpus_per_node=8" in rl and "compute_score_fast" in rl
    assert "Curious-VLA" in quick and "MashiroLn/Curious-VLA" in quick
    assert "AGENT_NAME=\"navsim_qwen_norm_cot_baseline_agent\"" in run_eval
    assert "TEMPLATE=\"qwen2_vl\"" in run_eval
    assert "vllm serve" in serve and "--served-model-name c2r" in serve
    assert "MAX_MODEL_LEN:-8192" in serve
    assert "docs/quick_start.md" in d["code_audit_findings"]["stale_docs"]

    # Metrics/compatibility.
    m = d["metrics"]
    assert m["navsim_v1_navtest_pdms"] == 92.1
    assert m["navsim_v2_navtest_epdms"] == 87.2 and m["navsim_v2_navtest_epdms_dagger"] == 90.4
    assert m["navhard_epdms_paper"] == 49.6
    assert m["navhard_epdms_non_scorer_navtrain"] == 34.0
    assert m["navhard_epdms_non_scorer_simscale"] == 42.8
    assert m["prefix_baseline_v1_pdms"] == 86.5
    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False
    assert comp["navsim_only"] is True
    assert any("single front camera" in x.lower() for x in comp["blockers"])
    assert "watchlist" in comp["s7_role"]
    assert "no work-zone" in comp["s5_relation"].lower()
    assert "未实测" in d["notes"][-1]

    print("OK: C2R paper/repo/license/contract check (CPU only).")
    print("  arXiv 2612.04922v1 (2026-12-03, 36 pages, NeurIPS 2026 Poster, arXiv nonexclusive-distrib 1.0)")
    print("  repo Mashiroln/Coarse2Refine a5796bf Apache-2.0; no weights in repo; HF MashiroLn/Coarse2Refine unverified")
    print("  single front cam_f0 + 4 ego poses + command -> 8x3 @2Hz (4s), single-pass coarse->reason->refined, constant-velocity fallback")
    print("  NAVSIM v1 92.1 PDMS; v2 87.2 EPDMS (90.4 dagger); NavHard 49.6 scorer / 34.0 navtrain non-scorer / 42.8 SimScale")
    print("  1x8xH100 training; H20 vLLM BF16 1.98s/scene; stale Curious-VLA docs/scripts; NAVSIM-only, not S7/S5; method watchlist")


if __name__ == "__main__":
    main()
