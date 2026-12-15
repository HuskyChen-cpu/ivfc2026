#!/usr/bin/env python3
"""CPU-only WA-JEPA paper/code/license/contract check.

Reads local snapshot of AFARI-Research/WA-JEPA commit bec29660.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/wa_jepa")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    audit = json.loads((REPO / "repo_audit.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    readme = (REPO / "README.md").read_text()
    install = (REPO / "docs/installation.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    vjepa_license = (REPO / "third_party/vjepa2/LICENSE").read_text()
    reqs = (REPO / "requirements.txt").read_text()
    epdms = yaml.safe_load((REPO / "configs/wa_jepa_navsim_epdms.yaml").read_text())
    pdms = yaml.safe_load((REPO / "configs/wa_jepa_navsim_pdms.yaml").read_text())
    hug = yaml.safe_load((REPO / "configs/wa_jepa_hugsim.yaml").read_text())
    agent = (REPO / "eval/navsim_agent.py").read_text()
    planner = (REPO / "close_loop/hugsim_planner.py").read_text()
    model = (REPO / "models/multiview_causal_future_jepa.py").read_text()
    checkpoint = (REPO / "training/checkpoint.py").read_text()
    test_cfg = (REPO / "tests/test_inference_config.py").read_text()

    # Paper / metadata.
    assert d["model"] == "WA-JEPA"
    assert d["title"].startswith("WA-JEPA: Rethinking the Video JEPA Paradigm")
    assert d["arxiv"] == "2608.20974" and "v2 (2026-09-05" in d["version"]
    assert "no venue/acceptance stated" in d["venue"]
    assert len(d["authors"]) == 14 and d["authors"][0] == "Xinlin Wang"
    assert any("Afari" in a for a in d["affiliations"])
    assert d["license"]["paper"] == "CC BY 4.0"
    assert d["license"]["repo"].startswith("Apache-2.0")
    assert license_text.lstrip().startswith("Apache License")
    assert "MIT License" in vjepa_license and "Meta Platforms" in vjepa_license
    assert "91.7" in abstract and "0.4462" in abstract
    assert "WA-JEPA" in abstract and "flow matching" in abstract

    # Repo / release scope.
    assert audit["repo"] == "AFARI-Research/WA-JEPA"
    assert audit["commit"].startswith("bec29660f5ea")
    assert d["code"]["commit"].startswith("bec29660f5ea")
    assert audit["github_license"] == "Apache-2.0"
    assert audit["repo_size_kb"] == 8881 and audit["stargazers"] == 92
    assert audit["tree_file_count"] == 131
    assert "training" in audit["release_scope"]["code"].lower()
    assert "HUGSIM closed-loop" in audit["release_scope"]["code"]
    assert audit["release_scope"]["weights_in_repo"] is False
    assert d["weights"]["verified"] is False and d["weights"]["downloaded"] is False
    assert "AFARI-Research/WA-JEPA" in d["weights"]["available"]
    assert "AFARI-Research/WA-JEPA" in readme
    assert "91.7" in readme and "0.4462" in readme
    assert "four camera views and four historical frames" in readme
    assert "The public release includes training code" in readme
    assert "HUGSIM closed-loop" in readme

    # Config/input contract.
    m = epdms["model"]
    assert m["target"] == "models.multiview_causal_future_jepa:MultiViewCausalFutureMaskedJEPA"
    assert m["variant"] == "vjepa2_1_vit_large_384"
    assert m["camera_names"] == ["cam_l0", "cam_f0", "cam_r0", "cam_b0"]
    assert m["input_hw"] == [256, 512]
    assert m["num_history_frames"] == 4 and m["num_future_frames"] == 8
    assert m["flow_num_layers"] == 12 and m["flow_hidden_dim"] == 512 and m["flow_num_heads"] == 8
    assert m["num_inference_steps"] == 4
    assert m["flow_inference_seed"] == 1
    assert m["trajectory_horizon"] == 8 and m["ego_status_dim"] == 8
    assert m["require_pretrained"] is True
    assert m["allow_partial_load"] is False and m["min_checkpoint_load_ratio"] == 1.0
    assert m["vjepa2_ckpt"].startswith("${oc.env:VJEPA2_CKPT")
    assert epdms["data"]["camera_names"] == m["camera_names"]
    assert epdms["data"]["num_history_image_frames"] == 4
    assert epdms["data"]["frame_height"] == 256 and epdms["data"]["frame_width"] == 512
    assert epdms["data"]["trajectory_frame_rate_hz"] == 2.0
    assert pdms["model"]["camera_names"] == m["camera_names"]
    assert pdms["model"]["num_history_frames"] == 4 and pdms["model"]["flow_inference_seed"] == 0
    assert hug["model"]["require_pretrained"] is False
    assert hug["hugsim"]["camera_map"] == {
        "cam_l0": "CAM_FRONT_LEFT",
        "cam_f0": "CAM_FRONT",
        "cam_r0": "CAM_FRONT_RIGHT",
        "cam_b0": "CAM_BACK",
    }
    assert hug["hugsim"]["command_map"] == [2, 0, 1]
    assert hug["hugsim"]["sim_dt_s"] == 0.25
    assert hug["hugsim"]["step_limit"] == 400

    # Code contract / caveats.
    assert "camera_names" in agent and "cam_b0=\"cam_b0\" in names" in agent
    assert "lidar_pc=False" in agent
    assert "resize_to: tuple[int, int] = (256, 512)" in agent
    assert "agent_input.cameras" in agent
    assert "history_trajectory" in agent and "driving_command" in agent
    assert "num_history_image_frames" in agent
    builder_chunk = agent.split("class WorldModelFeatureBuilder", 1)[1].split("class WorldModelTargetBuilder", 1)[0]
    assert "cameras_list[-self.num_history_image_frames:]" in builder_chunk
    assert "future" not in builder_chunk.lower()
    assert "test_pdms_and_epdms_are_public_matching_presets" in test_cfg
    assert 'run_pdm_score.py"' in test_cfg.split("test_navsim_versions_use_their_matching_scorers", 1)[1]
    assert "run_pdm_score_one_stage.py" in test_cfg
    assert "class MultiViewCausalFutureMaskedJEPA" in model
    assert "def predict_trajectory" in model
    assert "class HugsimPlanner" in planner
    assert "DEFAULT_CAMERA_MAP" in planner and "CAM_FRONT_LEFT" in planner
    assert "DEFAULT_COMMAND_MAP = [2, 0, 1]" in planner
    assert "history_stride" in planner and "fp32 weights, bfloat16 comes from autocast" in planner
    assert "load_checkpoint(checkpoint_path, model" in planner and "strict by default" in planner
    assert "strict: bool = True" in checkpoint
    assert "strict and (missing or unexpected" in checkpoint
    hugsim_doc = (REPO / "docs/hugsim_closed_loop.md").read_text()
    assert "HUGSIM steps at 0.25 s (4 Hz)" in hugsim_doc
    assert "CAM_FRONT_LEFT" in hugsim_doc and "[2, 0, 1]" in hugsim_doc
    assert "NAVSIM pins `torch==2.0.1`" in install
    assert "distribution name `navsim`" in install
    assert "480.9M" in install and "787.7M" in install
    assert "4 historical frames at `256 x 512`" in install
    assert "8 future trajectory points at 2 Hz" in install
    assert "third_party/vjepa2" in install
    assert "numpy>=1.23.4" in reqs and "timm>=0.9.0,<1.0" in reqs
    assert "torch>=2.1.0" in reqs

    # Results.
    met = d["metrics"]
    assert met["navsim_v2_2_epdms"] == 91.7
    assert met["navsim_v2_2_submetrics"] == {"NC": 99.4, "DAC": 98.2, "DDC": 99.7, "TLC": 99.9, "EP": 87.8, "TTC": 98.9, "LK": 98.3, "HC": 98.3, "EC": 88.1, "EPDMS_pre_fix": 88.0}
    assert met["navsim_v1_1_pdms"] == 91.8
    assert met["navsim_v1_1_submetrics"] == {"NC": 99.5, "DAC": 98.3, "TTC": 97.7, "Comfort": 100.0, "EP": 85.0}
    h = met["hugsim_zero_shot"]
    assert h["scenarios"] == 436 and h["hd_score"] == 0.4462 and h["PDMS"] == 0.5717
    assert h["hd_by_difficulty"] == {"easy_80": 0.7977, "medium_157": 0.5563, "hard_96": 0.3060, "extreme_103": 0.1362}
    assert "non-CARLA" in h["note"] and "3DGS" in h["note"]
    assert met["seed_stability_epdms"]["seeds"] == 10 and met["seed_stability_epdms"]["mean"] == 91.7014
    ab = met["ablations_epdms"]
    assert ab["no_stage1_vjepa2_init"] == 89.5 and ab["patch_mask_only"] == 91.0
    assert ab["full_mask_only"] == 91.3 and ab["hybrid_masks"] == 91.7
    assert ab["action_only_stage2"] == 89.9 and ab["cascaded_future_predictor"] == 90.8
    assert ab["joint_without_future_latent_supervision"] == 91.1
    assert ab["joint_plus_regression"] == 90.7 and ab["joint_plus_flow"] == 91.7
    assert met["latency_vram_reported"] is None

    f = d["code_audit_findings"]
    assert "no future sensor" in f["future_leak_avoided_navsim"]
    assert "CAM_FRONT_LEFT" in f["hugsim_contract"] and "[2,0,1]" in f["hugsim_contract"]
    assert "require_pretrained" in f["pretrained_encoder_requirement"]
    assert "distribution name navsim" in f["two_navsim_envs"]
    assert "not accessed/downloaded/verified" in f["weight_verification"]
    assert "CPU environment" in f["local_runtime"]

    comp = d["compatibility"]
    assert comp["s7_direct_dropin"] is False and comp["fixed_rig_6v"] is False
    assert comp["carla_b2d_code"] is False and comp["work_zone"] is False
    assert any("four cameras" in x for x in comp["blockers"])
    assert any("V-JEPA 2.1" in x for x in comp["blockers"])
    assert any("non-CARLA 3DGS" in x for x in comp["blockers"])
    assert "not S7 deployable" in comp["s7_role"]
    assert "no work-zone/S5" in comp["s5_relation"]
    assert "method watchlist" in source.lower()
    assert "no local GPU/CARLA" in d["notes"][-1]

    print("OK: WA-JEPA paper/code/license/contract check (CPU only).")
    print("  arXiv 2608.20974v2 CC BY 4.0 (no venue stated); repo Apache-2.0 commit bec29660 (training/NAVSIM/HUGSIM)")
    print("  V-JEPA 2.1 ViT-L/16 + joint flow predictor 12x512; 4 cams 256x512 x4 history; 8 pts @2Hz; no LiDAR")
    print("  NAVSIM v2.2 EPDMS 91.7 / v1.1 PDMS 91.8; HUGSIM 436 zero-shot HD 0.4462 (non-CARLA 3DGS)")
    print("  HF WA-JEPA + Meta V-JEPA encoder unverified; 64+32 A800 training; 4 cams not 6V; method watchlist")


if __name__ == "__main__":
    main()
