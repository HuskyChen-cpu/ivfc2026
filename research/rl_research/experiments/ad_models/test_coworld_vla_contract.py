#!/usr/bin/env python3
"""CPU-only CoWorld-VLA paper/code/license/contract check.

Reads local snapshot of AFARI-Research/CoWorld-VLA commit 9fd2010d + paper facts.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/coworld_vla")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    install = (REPO / "docs/installation.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    reqs = (REPO / "requirements.txt").read_text()
    cfg = yaml.safe_load((REPO / "configs/coworld_inference.yaml").read_text())
    qwen = (REPO / "models/vlm/qwen3_vl.py").read_text()
    agent = (REPO / "eval/navsim_agent.py").read_text()
    eval_py = (REPO / "eval/eval_navsim_pdm.py").read_text()
    merge_py = (REPO / "scripts/evaluation/merge_pdm_eval_chunks.py").read_text()
    traj_model = (REPO / "models/trajectory_model.py").read_text()
    dataset_py = (REPO / "datasets/navsim_official_dataset.py").read_text()
    hmef_py = (REPO / "models/action_head/hmef/hmef_action_head.py").read_text()

    # Paper / metadata.
    assert d["model"] == "CoWorld-VLA"
    assert d["arxiv"] == "2605.10426" and "v3 (2026-08-25" in d["version"]
    assert "NeurIPS 2026" in d["venue"] and "accepted" in d["venue"]
    assert len(d["authors"]) == 11 and d["authors"][0] == "Minqing Huang"
    assert any("Afari" in x for x in d["affiliations"])
    assert d["license"]["paper"] == "arXiv nonexclusive-distrib 1.0"
    assert d["license"]["repo"] == "Apache-2.0 (root LICENSE)"
    assert license_text.lstrip().startswith("Apache License")
    assert audit["github_license"] == "Apache-2.0"
    assert "Meta/Facebook" in d["license"]["vendor_caveat"]
    assert "no third-party LICENSE/NOTICE" in d["license"]["vendor_caveat"]
    assert "NeurIPS 2026" in abstract and "four types of tokens" in abstract and "multi-expert" in abstract

    # Repo metadata / release scope.
    assert audit["commit"].startswith("9fd2010d5513")
    assert d["code"]["commit"].startswith("9fd2010d5513")
    assert audit["repo_size_kb"] == 13154 and audit["stargazers"] == 13
    assert audit["tree_file_count"] == 132
    assert audit["code_available"] is True
    assert audit["release_scope"]["inference_code"] is True
    assert audit["release_scope"]["vlm_feature_cache_builder"] is True
    assert audit["release_scope"]["training_code"] is False
    assert "training code will be released later" in audit["release_scope"]["training_code_status"].lower()
    assert "Training code will be released later" in readme
    assert "The current release includes inference code" in readme
    assert "VLM feature cache builder" in readme
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "hmq1211/CoWorld-VLA" in d["weights"]["available"]
    assert "hmq1211/CoWorld-VLA" in readme
    assert "timed out" in d["weights"]["reason"].lower()

    # Config contract.
    m = cfg["model"]
    assert m["name"] == "AeActtokenVla" and m["dtype"] == "bfloat16"
    assert m["freeze_vlm"] is True
    assert m["use_wan"] is False and m["use_jepa"] is False
    assert m["use_vggt"] is False and m["use_traj"] is False
    assert m["use_cached_features"] is True
    assert m["load_history_images_from_cache"] is True
    assert m["vlm_conditioning"] == {
        "non_action_tokens": True,
        "jepa_action_tokens": True,
        "vggt_action_tokens": True,
        "wan_action_tokens": True,
        "traj_action_tokens": True,
    }
    assert m["external_jepa_context"]["enabled"] is True
    assert m["external_jepa_context"]["teacher_variant"] == "vitG"
    assert m["external_jepa_context"]["teacher_input_hw"] == [384, 384]
    assert m["external_jepa_context"]["encoder_num_frames"] == 8
    assert m["external_jepa_context"]["tubelet_size"] == 2
    assert m["external_jepa_context"]["img_temporal_dim_size"] == 1
    assert "teacher_input_mode" not in m["external_jepa_context"]  # defaults to image in code
    assert m["external_vggt_context"]["enabled"] is True
    assert m["external_vggt_context"]["pool_size"] == [36, 72]
    assert m["vlm"]["num_jepa_action_tokens"] == 96 and m["vlm"]["num_jepa_token_steps"] == 4
    assert m["vlm"]["num_vggt_action_tokens"] == 108 and m["vlm"]["num_vggt_token_steps"] == 9
    assert m["vlm"]["num_wan_action_tokens"] == 96 and m["vlm"]["num_wan_token_steps"] == 8
    assert m["vlm"]["num_traj_action_tokens"] == 8
    ah = m["action_head"]
    assert ah["name"] == "hmef" and ah["action_horizon"] == 8
    assert ah["num_inference_steps"] == 10 and ah["fusion_mode"] == "per_step"
    assert ah["hmef_hidden_dim"] == 512 and ah["denoiser_num_layers"] == 10
    assert cfg["data"]["dataset"] == "NAVSIM_OFFICIAL"
    assert cfg["data"]["frame_height"] == 512 and cfg["data"]["frame_width"] == 1024
    assert cfg["data"]["num_history_image_frames"] == 1
    assert cfg["data"]["num_history_trajectory_steps"] == 4
    assert cfg["data"]["num_future_frames"] == 8
    assert cfg["data"]["trajectory_frame_rate_hz"] == 2.0
    assert cfg["data"]["camera_name"] == "cam_f0"
    assert m["vlm"]["model_path"].startswith("${oc.env:COWORLD_VLM_MODEL_PATH}")
    assert m["external_vggt_context"]["vggt_model_path"].startswith("${oc.env:COWORLD_VGGT_MODEL_PATH}")
    assert m["external_jepa_context"]["teacher_ckpt"].startswith("${oc.env:COWORLD_VJEPA_CKPT}")

    # Hardcoded flash-attn + loose transformers lower bound.
    assert 'attn_implementation="flash_attention_2"' in qwen
    assert "# pip install flash-attn --no-build-isolation" in reqs
    assert "flash_attention_2" in reqs.split("# pip install flash-attn", 1)[0] or "# pip install flash-attn" in reqs
    assert "transformers>=4.45.0" in reqs
    assert "Qwen3VLForConditionalGeneration" in qwen
    assert "flash_attn_hardcoded" in d["code_audit_findings"]
    assert "transformers_lower_bound_loose" in d["code_audit_findings"]

    # Input / agent contract.
    assert "cam_f0=True" in agent and "cam_l0=False" in agent and "cam_l1=False" in agent
    assert "cam_l2=False" in agent and "cam_r0=False" in agent and "cam_r1=False" in agent
    assert "cam_r2=False" in agent and "cam_b0=False" in agent and "lidar_pc=False" in agent
    assert "resize_to=(256, 512)" not in agent or "self._resize_to = (256, 512)" in agent
    assert "cv2.COLOR_BGR2RGB" in agent and "cv2.INTER_AREA" in agent
    assert "driving_command" in agent and "ego_velocity" in agent and "ego_acceleration" in agent
    assert "trajectory_interval_s" in agent and "torch.tensor(0.5)" in agent
    assert "skip_images" in agent
    assert "skip_images=True" not in agent.split("def get_feature_builders", 1)[1].split("def get_target_builders", 1)[0]
    assert "NAVSIM_INTERVAL_S = 0.5" in dataset_py
    assert "num_history_trajectory_steps" in dataset_py
    assert "num_future_frames" in dataset_py
    assert "cv2.COLOR_BGR2RGB" in dataset_py and "cv2.INTER_AREA" in dataset_py
    assert "NAVMED" not in dataset_py
    assert "class AeActtokenVla" in traj_model
    assert "def predict_trajectory" in traj_model
    assert "external_jepa_context" in traj_model and "external_vggt_context" in traj_model
    assert "requires inputs['history_images']" in traj_model
    assert "num_inference_steps" in hmef_py
    assert "def denorm_odo" in hmef_py and "66.74" in hmef_py and "42" in hmef_py

    # Code-level findings in docs/FACTS match source.
    f = d["code_audit_findings"]
    assert "only Qwen3-VL last_hidden" in f["cache_scope"]
    assert "load_qwen" not in f["cache_scope"].lower()
    assert "Qwen3-VL wrapper" in f["cache_scope"] and "VGGT" in f["cache_scope"] and "JEPA" in f["cache_scope"]
    assert "never enables it" in f["skip_images_unused"]
    assert "catch" in f["failure_handling"].lower() or "catches" in f["failure_handling"].lower()
    assert "valid" in f["failure_handling"] and "mean" in f["failure_handling"]
    assert "v1.1 PDM" in f["eval_scope_v1_only"]
    assert "no NAVSIM v2 EPDMS" in f["eval_scope_v1_only"]
    assert 'score_row["valid"] = False' in eval_py and "valid" in eval_py
    assert "scores = [r[\"score\"] for r in valid]" in eval_py
    assert "valid = [r for r in rows if r.get(\"valid\")]" in merge_py
    assert '"driving_direction_compliance"' in merge_py
    assert '"extended_comfort"' not in merge_py and '"lane_keeping"' not in merge_py
    assert "NAVSIM v1.1" in install
    assert "NAVSIM PDM evaluation" in install
    assert "COWORLD_VLM_MODEL_PATH" in install and "COWORLD_VGGT_MODEL_PATH" in install and "COWORLD_VJEPA_CKPT" in install
    assert "FlashAttention" in f["flash_attn_hardcoded"] or "flash" in f["flash_attn_hardcoded"].lower()
    assert "Meta/Facebook" in f["vendor_license"]
    assert "CPU Python 3.14" in f["local_runtime"]

    # Results.
    r = d["results"]["paper_reported"]
    assert r["navsim_v1_pdms"] == 90.0 and r["navsim_v1_recogdrive_action_expert_pdms"] == 89.1
    assert r["navsim_v1_submetrics"] == {"NC": 99.1, "DAC": 97.0, "TTC": 96.5, "Comf": 100.0, "EP": 84.0}
    assert r["navsim_v2_epdms"] == 90.0 and r["navsim_v2_epdms_before_bugfix"] == 86.2
    assert r["fvd"] == 32.7
    assert r["inference_seed_stability"]["pdms_mean"] == 89.980
    assert r["learned_expert_weights"]["dynamic"] == 0.35 and r["learned_expert_weights"]["trajectory"] == 0.31
    assert r["latency_vram_reported"] is None

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False
    assert any("single front camera 512x1024" in x for x in comp["blockers"])
    assert any("flash-attn" in x for x in comp["blockers"])
    assert any("training code unreleased" in x for x in comp["blockers"])
    assert "not S7 deployable" in comp["s7_role"]
    assert "no work-zone/S5" in comp["s5_relation"]
    assert "method watchlist" in source.lower()
    assert "no CARLA/B2D" in source
    assert "CPU-only" in d["notes"][-1]

    print("OK: CoWorld-VLA paper/code/license/contract check (CPU only).")
    print("  arXiv 2605.10426v3, NeurIPS 2026 accepted; repo Apache-2.0 commit 9fd2010d (inference/cache/eval; training unreleased)")
    print("  HF hmq1211/CoWorld-VLA unverified (timeout); vendored VGGT/V-JEPA Meta headers w/o bundled third-party license")
    print("  single cam_f0 512x1024 + 4 ego poses; Qwen3-VL-2B + online VGGT/V-JEPA2.1 ViT-G + HMEF 10-step 8x3")
    print("  hardcoded flash-attn; cache saves only Qwen hidden; eval only v1.1 PDM + valid-only mean; v2 EPDMS paper-only")
    print("  NAVSIM v1 90.0 / v2 90.0 / FVD 32.7 paper-reported; no 6V/CARLA/work-zone; method watchlist")


if __name__ == "__main__":
    main()
