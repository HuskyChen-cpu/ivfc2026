#!/usr/bin/env python3
"""CPU-only DriveVLA-W0 code/config/license check.

Reads the local snapshot of BraveGroup/DriveVLA-W0 (commit a55766ce) plus
FACTS.json. No model import, no weights, no GPU/CARLA.
"""
from __future__ import annotations

import json
from pathlib import Path

import yaml

REPO = Path("/home/husky/IdeaProjects/ivfc2026_data/reference/rl_research_repos/ad_models/drivevlaw0")


def main() -> None:
    d = json.loads((REPO / "FACTS.json").read_text())
    abstract = (REPO / "ABSTRACT.md").read_text()
    source = (REPO / "SOURCE.md").read_text()
    audit = json.loads((REPO / "repo_audit.json").read_text())
    readme = (REPO / "README.md").read_text()
    training = (REPO / "Training.md").read_text()
    reqs = (REPO / "requirements.txt").read_text()
    cfg_py = (REPO / "inference/vla/config.py").read_text()
    cfg_yml = yaml.safe_load((REPO / "inference/vla/config.yaml.example").read_text())
    flow_py = (REPO / "inference/vla/inference_action_navsim_flow_matching_vava.py").read_text()
    query_py = (REPO / "inference/vla/inference_action_navsim_query_based_vava.py").read_text()
    ar_py = (REPO / "inference/vla/inference_action_navsim_ar_vava.py").read_text()
    flow_sh = (REPO / "inference/vla/infer_navsim_flow_matching_PDMS_87.2.sh").read_text()
    anchor_sh = (REPO / "inference/vla/infer_navsim_query_based_with_anchor_PDMS_90.2.sh").read_text()
    fm_py = (REPO / "models/policy_head/flow_matching.py").read_text()
    norm = json.loads((REPO / "configs/normalizer_navsim_trainval/norm_stats.json").read_text())

    # 1. Repo audit / license / partial release.
    assert d["model"] == "DriveVLA-W0" and d["arxiv"] == "2510.12796"
    assert "ICLR 2026" in d["venue"]
    assert any("Chinese Academy of Sciences" in a for a in d["affiliations"])
    assert any("Yinwang" in a for a in d["affiliations"])
    assert "CC BY 4.0" in d["license"]["paper"]
    assert "no LICENSE file at repo root" in d["license"]["repo_root"]
    assert audit["github_license"] is None
    assert audit["root_license_file"] is False
    assert len(audit["embedded_license_files"]) == 4
    assert "reference/Emu3/LICENSE" in audit["embedded_license_files"]
    assert "inference/navsim/navsim/LICENSE" in audit["embedded_license_files"]
    assert audit["partial_code_statement"] == "Due to company policy, only the reviewed part of our codebase is available."
    assert d["code"]["partial"] is True
    assert audit["commit"].startswith("a55766ce")
    assert audit["emu3_package_present"] is True
    assert audit["train_dir_present"] is False
    assert "only the reviewed part" in readme
    assert "huggingface.co/liyingyan/DriveVLA-W0" in readme
    assert "Emu3_Flow_Matching_Action_Expert_PDMS_87.2" in readme
    assert "navsim_emu_vla_256_144_test_pre_1s.pkl" in readme
    assert "8x L20 GPUs (40GB memory each), ~16 hours" in readme
    assert d["weights"]["downloaded"] is False
    assert d["weights"]["hf_metadata_verified"] is False

    # 2. Dependencies and path setup.
    assert "transformers==4.44.0" in reqs
    assert "flash-attn==2.5.7" in reqs
    assert "emu3" not in reqs.lower()  # vendored under reference/Emu3 instead
    assert 'reference" / "Emu3"' in cfg_py
    assert "emu3_path" in cfg_py and "sys.path.insert" in cfg_py
    assert 'project_root / "train"' in cfg_py
    assert "DRIVEVLA_ROOT" in flow_sh and "torchrun --nproc_per_node=8" in flow_sh
    assert "/mnt/vdb1/" in flow_sh and "/mnt/nvme0n1p1/" in flow_sh
    assert "torchrun --nproc_per_node=8" in anchor_sh
    assert "VLA_ANCHOR_ENABLED" in anchor_sh

    # 3. Inference contract: 256x144 single front via pkl/name, 8x3 actions.
    assert cfg_yml["data"]["frames"] == 1
    assert cfg_yml["data"]["action_frames"] == 8
    assert cfg_yml["data"]["action_dim"] == 3
    assert cfg_yml["data"]["pre_action_frames"] == 3
    assert cfg_yml["data"]["cur_frame_idx"] == 3
    assert cfg_yml["inference"]["num_inference_steps"] == 10
    assert cfg_yml["model"]["torch_dtype"] == "bfloat16"
    assert cfg_yml["model"]["model_max_length"] == 1400
    assert "256_144" in readme
    assert "from emu3.mllm import Emu3Tokenizer, Emu3Pi0, Emu3Pi0Config" in flow_py
    assert "from emu3.mllm import Emu3Tokenizer, Emu3QFormer, Emu3Pi0Config" in query_py
    assert "from emu3.mllm import Emu3Tokenizer, Emu3AutoRegressive, Emu3Pi0Config" in ar_py
    assert "class ActionIDConstraintLogitsProcessor" in ar_py
    assert "--emu_hub" in flow_py and "--test_data_pkl" in flow_py
    assert 'config.get("data.action_frames", 8)' in flow_py
    assert 'config.get("data.action_dim", 3)' in flow_py
    assert "norm_cfg['norm_stats']['libero']['q01']" in flow_py
    assert "norm_cfg['norm_stats']['libero']['q99']" in flow_py
    assert "model.sample_actions(" in flow_py
    assert '"action": action_denorm.cpu().numpy().tolist()' in flow_py
    assert "action_tokenizer.decode(" in ar_py
    assert "action_tokenizer_path must be set" in flow_py
    assert "q01" in norm["norm_stats"]["libero"]
    assert len(norm["norm_stats"]["libero"]["q01"]) == 3
    assert len(norm["norm_stats"]["libero"]["q99"]) == 3
    assert "sample_steps" in fm_py and "def forward" in fm_py

    # 4. Paper facts and metrics.
    arch = d["architecture"]
    assert "Emu3 8B" in arch["vq_variant"] and "Qwen2.5-VL 7B" in arch["vit_variant"]
    assert "500M" in arch["action_expert"]
    assert "8x L20 40GB" in arch["training"]
    ic = d["input_contract"]
    assert ic["cameras"] == 1 and ic["resolution_hw"] == [256, 144]
    assert ic["frames"] == 1 and ic["action_frames"] == 8 and ic["action_dim"] == 3
    assert ic["lidar"] is False and ic["fixed_rig_6v"] is False
    oc = d["output_contract"]
    assert oc["shape"].startswith("8x3") and oc["s7_direct_dropin"] is False

    m = d["metrics"]
    assert m["navsim_v1"]["query_based_pdms"] == 88.4
    assert m["navsim_v1"]["query_anchor_pdms"] == 90.2
    assert m["navsim_v1"]["ar_best_of_6_pdms"] == 93.0
    assert m["navsim_v1"]["flow_matching_pdms"] == 87.2
    assert m["navsim_v2"]["epdms"] == 86.1
    lat = m["latency_h200_ms"]
    assert lat["baseline_no_moe"] == 117.8 and lat["baseline_no_moe_pdms"] == 85.6
    assert lat["query_moe"] == 74.3 and lat["query_moe_pdms"] == 88.4
    assert lat["query_moe_pct_of_baseline"] == 63.1
    assert lat["flow_matching_approx"] == 145
    assert m["action_expert_navsim_pdms"] == {"query": 88.4, "flow_matching": 87.2, "autoregressive": 85.3}
    assert m["inhouse_70m"]["vq_ade_m_world_model"] == 1.0563
    c = d["compatibility"]
    assert c["fixed_rig_6v"] is False and c["single_front_camera"] is True
    assert c["car_la_b2d_closed_loop"] is False and c["s7_direct_dropin"] is False
    assert any("root LICENSE missing" in x for x in c["blockers"])
    assert any("partial code release" in x for x in c["blockers"])
    assert "World Models Amplify" in abstract
    assert "500M" in source or "500M" in source.replace("**", "")
    assert "5" in training and "Navsim" in training

    print("OK: DriveVLA-W0 code/config/license check (CPU only).")
    print("  ICLR 2026; 1x front 256x144; config 8x3 actions; 8B/7B VLM + 500M MoE expert")
    print("  NAVSIM PDMS: query 88.4 / anchor 90.2 / AR best-of-6 93.0 / flow 87.2")
    print("  H200: query MoE 74.3ms (63.1% of 117.8ms baseline); flow ~145ms")
    print("  partial code; root LICENSE missing; embedded Apache-2.0; HF weights unverified")
    print("  not 6V/CARLA; no weights/GPU/CARLA")


if __name__ == "__main__":
    main()
