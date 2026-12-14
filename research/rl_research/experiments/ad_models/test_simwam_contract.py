#!/usr/bin/env python3
"""CPU-only SimWAM contract/compatibility check.

Reads local source/config snapshot (commit 1433ee7) and FACTS.json.
No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/simwam")


def load_yaml(rel: str) -> dict:
    path = REPO / rel
    assert path.exists(), path
    return yaml.safe_load(path.read_text())


def main() -> None:
    facts = json.loads((REPO / "FACTS.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    license_text = (REPO / "LICENSE").read_text()
    readme = (REPO / "README.md").read_text()

    # 1. Bibliographic / release facts.
    assert facts["model"] == "SimWAM"
    assert facts["arxiv"] == "2608.07468"
    assert "v5 (2026-09-29)" in facts["version"]
    assert any("Huazhong University" in a for a in facts["affiliations"])
    assert any("Dongfeng" in a for a in facts["affiliations"])
    assert facts["code"]["available"] is True
    assert facts["code"]["commit"].startswith("1433ee7")
    assert facts["weights"]["released_per_readme"] is True
    assert facts["weights"]["downloaded"] is False
    assert facts["weights"]["hf_metadata_verified"] is False
    assert "single front camera" in abstract.lower() or "91.9 PDMS" in abstract

    # 2. License discrepancy: LICENSE file = MIT; README badge = Apache-2.0.
    assert license_text.startswith("MIT License")
    assert "Except for third-party" in license_text
    assert "License-Apache%202.0" in readme
    assert facts["license"]["discrepancy"] is True
    assert "NOASSERTION" in facts["license"]["github_api_metadata"]
    assert "unverified" in facts["license"]["weights_license"]
    assert facts["license"]["repo_license_file"].startswith("MIT License")

    # 3. Model config: Wan2.2-5B video expert + 1024-dim action DiT; isolated mask.
    mcfg = load_yaml("configs/model/simwam_navsim.yaml")
    assert mcfg["model_id"] == "Wan-AI/Wan2.2-TI2V-5B"
    assert mcfg["load_text_encoder"] is False
    assert mcfg["mot_attention_mask_mode"] == "isolated"
    v = mcfg["video_dit_config"]
    a = mcfg["action_dit_config"]
    assert v["hidden_dim"] == 3072 and v["num_layers"] == 30 and v["num_heads"] == 24
    assert a["hidden_dim"] == 1024 and a["num_layers"] == 30 and a["num_heads"] == 24
    assert a["action_dim"] == 3 and v["action_dim"] == 3
    assert facts["architecture"]["total_params_b"] == 6.0
    assert facts["inference"]["still_runs_video_expert"] is True

    # 4. Data/task config: single front camera, 384x672, 8x3 @ 2Hz, 8-dim proprio.
    dcfg = load_yaml("configs/data/navsim.yaml")["train"]
    tcfg = load_yaml("configs/task/navsim_uncond_front_384x672_1e-4.yaml")
    trcfg = load_yaml("configs/train.yaml")
    gcfg = load_yaml("configs/task/navsim_grpo_action_pdm_384x672_flowgrpo_lora.yaml")
    assert dcfg["camera_layout"] == "front"
    assert tcfg["data"]["train"]["camera_layout"] == "front"
    assert tcfg["data"]["train"]["video_size"] == [384, 672]
    assert dcfg["future_action_horizon"] == 8
    assert dcfg["action_dim"] == 3 and dcfg["state_dim"] == 8
    assert dcfg["trajectory_mode"] == "absolute"
    assert dcfg["normalize_action"] is True
    assert dcfg["use_dynamic_prompt"] is False
    assert tcfg["num_epochs"] == 100
    assert trcfg["eval_num_inference_steps"] == 10
    assert trcfg["mixed_precision"] == "bf16"
    assert gcfg["data"]["train"]["video_size"] == [384, 672]
    assert gcfg["grpo"]["train"]["kl_dim_weights"] == [0.2, 1.0, 1.0]
    assert "SimWAM.pt" in gcfg["model"]["checkpoint_path"]

    # 5. Actual source checks: inference still prefills full video expert + VAE.
    simwam_src = (REPO / "src/simwam/models/wan22/simwam.py").read_text()
    ds_src = (REPO / "src/simwam/datasets/navsim/navsim_dataset.py").read_text()
    eval_src = (REPO / "experiments/navsim/eval_navsim.py").read_text()
    eval_sh = (REPO / "experiments/navsim/run_eval_navsim.sh").read_text()

    assert "def infer_action(" in simwam_src
    infer_body = simwam_src.split("def infer_action(", 1)[1].split("def infer(", 1)[0]
    assert "_encode_input_image_latents_tensor" in infer_body
    assert "self.video_expert.pre_dit(" in infer_body
    assert "self.mot.prefill_video_cache(" in infer_body
    assert "self._predict_action_noise_with_cache(" in infer_body
    assert "height % 16 != 0 or width % 16 != 0" in infer_body
    assert "if self.mot_attention_mask_mode == \"bidirectional\"" in infer_body
    assert "self.infer_joint(" not in infer_body
    # No future-video generation call in infer_action; future path lives in infer_joint.
    assert "pred_video" not in infer_body
    assert "self.video_expert.pre_dit(" in simwam_src

    assert "cam_f0=True" in ds_src
    assert "cam_l0=False" in ds_src and "lidar_pc=False" in ds_src
    assert "cameras.cam_f0.image" in ds_src
    assert "torch.cat([velocity, acceleration, driving_command], dim=0)" in ds_src
    for label in ("turn left", "go straight", "turn right", "unknown"):
        assert label in ds_src
    assert "Missing prompt cache" in ds_src
    assert "66.74" in ds_src and "42" in ds_src and "3.53" in ds_src

    assert "ckpt must not be None" in eval_src
    assert 'infer_mode = "action_only" if str(eval_cfg.split).strip().lower() == "navtest"' in eval_src
    assert "model.infer_action(**infer_kwargs)" in eval_src
    assert "CKPT:?" in eval_sh and "eval_navsim.py" in eval_sh
    assert "SimWAM.pt" in readme and "SimWAM-RL.pt" in readme
    assert "huggingface.co/H-EmbodVis/SimWAM" in readme

    # 6. FACTS metrics/contract consistency.
    nav = facts["metrics"]["navsim_navtest"]
    assert nav["pdms_il"] == 90.3 and nav["pdms_rl"] == 91.9
    assert nav["fvd_video_generation"] == 36.3
    assert nav["nc"] == 98.5 and nav["dac"] == 99.1
    assert nav["ep"] == 86.5 and nav["ttc"] == 96.1 and nav["comfort"] == 99.8
    assert facts["metrics"]["navsim_v2"]["navtest_epdms_no_rl"] == 90.2
    assert facts["metrics"]["navsim_v2"]["navhard_epdms_no_rl"] == 37.6
    assert facts["metrics"]["wod_e2e"]["val_rfs_il"] == 7.99
    assert facts["metrics"]["wod_e2e"]["test_rfs_rl"] == 7.84
    pai = facts["metrics"]["physicalai_av"]
    assert pai["params_b"] == 6.0 and pai["ade_3s"] == 0.40 and pai["fde_4s"] == 1.96
    ns = facts["metrics"]["nuscenes_zero_shot"]
    assert ns["avg_l2_m"] == 0.96 and ns["avg_collision_pct"] == 0.05
    lat = facts["metrics"]["latency_ms_a100"]
    assert lat["navsim_384x672_10steps"] == 518
    assert lat["navsim_384x672_5steps"] == 297
    assert lat["navsim_384x672_20steps"] == 968
    assert lat["s7_budget_ms"] == 100
    assert lat["navsim_384x672_10steps"] == lat["isolated_mask_10steps"]
    assert lat["navsim_384x672_10steps"] > 5 * lat["s7_budget_ms"]

    ic = facts["input_contract"]
    assert ic["camera_layout"] == "front"
    assert ic["cameras_used"] == ["cam_f0"]
    assert ic["lidar"] is False and ic["other_cameras_used"] is False
    assert ic["image_size_hw"] == [384, 672]
    assert ic["proprio_dim"] == 8
    oc = facts["output_contract"]
    assert oc["action_dim"] == 3 and oc["action_horizon"] == 8
    assert oc["frequency_hz"] == 2 and oc["horizon_s"] == 4.0
    assert "first 6 of 8 waypoints" in oc["s7_horizon_alignment"]
    assert oc["lateral_sign_verified"] is False
    compat = facts["compatibility"]
    assert compat["fixed_rig_6v"] is False and compat["single_front_camera"] is True
    assert compat["car_la_b2d_closed_loop"] is False
    assert compat["s7_direct_dropin"] is False
    assert "518 ms" in source and "6B" in source

    print("OK: SimWAM contract/license/source check (CPU only).")
    print("  single front camera 384x672; 8-dim proprio; 8x3 @2Hz (first 6 = S7 3s)")
    print("  NAVSIM PDMS 91.9 (IL 90.3 + RL); FVD 36.3; A100 518ms/10 steps")
    print("  inference still runs Wan2.2 5B video prefill + action DiT (~6B total)")
    print("  license discrepancy: LICENSE MIT vs README Apache-2.0; HF weights unverified")
    print("  fixed-rig 6V=False; CARLA/B2D=False; no weights/GPU/CARLA")


if __name__ == "__main__":
    main()
